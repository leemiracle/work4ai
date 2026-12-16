# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The `LinkPi-ENCx` repository is a community-driven reverse-engineering and documentation project focused on the Link Pi family of hardware video encoders and decoders [README.md:1-2](). Because official vendor documentation is sparse, frequently restricted to Chinese, or entirely missing [README.md:10](), this wiki aggregates technical findings, firmware architecture layouts, hardware specifications, security assessments, and operational maintenance procedures. 

The project originated around early 2021 when analyzing devices built upon the `F3520D` mainboard platform (such as the TBS 2603SE and Link Pi ENC1) [README.md:1-2](). Although the hardware models vary widely across product generations, the underlying embedded Linux firmware stack remains largely shared across the entire lineup [README.md:4]().

Sources: `README.md:1-10`

### System and Code Mapping

The following diagram bridges the natural-language description of the LinkPi hardware and documentation ecosystem to its specific code entities, configuration paths, and binary artifacts present in the project.

```mermaid
graph TD
    HardwarePlatform["LinkPi Hardware Platform (F3520D)"] -->|Executes Firmware| FirmwareStack["Embedded Linux UBIFS"]
    FirmwareStack -->|Runs Backend Process| EncoderProcess["/link/bin/Encoder"]
    FirmwareStack -->|Hosts Web UI| WebConfig["/link/web/config.php"]
    RepoDocs["Repository Documentation"] -->|Documents Usage| ReadmeFile["README.md"]
    RepoDocs -->|Bundles Utility| V4l2Binary["v4l2-ctl (static armhf)"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `README.md:1-81`

## History, Evolution, and Community

The repository began as a personal reverse-engineering log following the acquisition of a TBS 2603SE and an ENC1 encoder [README.md:1-2](). Over time, as users encountered identical firmware behaviors across `ENC-Tiny`, `ENC1`, `ENC1V2`, `ENC2`, `ENC5`, `ENC9`, and `ENCSH` models, the repository evolved into the de facto support and knowledge hub for these devices [README.md:4](). 

The primary community support and discussion channel for troubleshooting, firmware questions, and feature requests is the GitHub issue tracker [README.md:13]().

Sources: `README.md:1-14`

## Disclaimer

The maintainers of this repository have no commercial or technical connection to Link Pi or their development teams [README.md:16](). Link Pi devices offer notable hardware performance, reliable UI design, and competitive video/audio encoding quality relative to their cost [README.md:16](). However, attempts to privately report security vulnerabilities to the vendor yielded no response, motivating the public documentation of security findings and hardening recommendations [README.md:18](). While the application layer and web UI are well-engineered, the underlying Linux operating system configuration requires careful hardening by system administrators [README.md:20]().

Sources: `README.md:16-20`

## Navigating the Wiki

This wiki is organized into several hierarchical sections. As a parent overview page, high-level summaries are provided below with references to detailed child pages:

* **Repository Contents and How to Contribute**: For details, see [Repository Contents and How to Contribute](#1.1) (covers physical repository layout, the `README.md` [README.md:1](), the static armhf `v4l2-ctl` binary [README.md:65](), and community interaction channels [README.md:13]()).
* **Device Lineup and Hardware Platforms**: For details, see [Device Lineup and Hardware Platforms](#1.2) (catalogs model families from `MINI` to `ENC1Pro` and their respective HiSilicon `Hi35xx` and SmartSens `SS52x/SS928` SoCs [README.md:39-51](), along with mainboard layouts).
* **Firmware Architecture**: Covers the embedded Linux system layout, PHP web control panel, and the MPP media backend (`/link/bin/Encoder`).
* **Streaming, Inputs and Peripherals**: Details RTMP relay, SRT Live Server (SLS) [README.md:30](), UVC webcams, UAC audio, and intercom integrations [README.md:28]().
* **Security Findings and Hardening**: Outlines default credentials, remote access backdoors, and step-by-step hardening procedures.
* **Maintenance, Customization and Release History**: Operational guidance for firmware flashing, recovery, custom slates (`nosignal.yuv`), and release notes.

### Documentation Navigation Hierarchy

```mermaid
graph TD
    Root["Overview (Page 1)"] --> Child1["Repository Contents and How to Contribute (1.1)"]
    Root --> Child2["Device Lineup and Hardware Platforms (1.2)"]
    Root --> P2["Firmware Architecture (Page 2)"]
    Root --> P3["Streaming, Inputs and Peripherals (Page 3)"]
    Root --> P4["Security Findings and Hardening (Page 4)"]
    Root --> P5["Maintenance, Customization and Release History (Page 5)"]
    Root --> P6["Glossary (Page 6)"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `README.md:1-81`

---

# Page: Repository Contents and How to Contribute

# Repository Contents and How to Contribute

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [v4l2-ctl](v4l2-ctl)

</details>



This page details the physical files hosted in the `LinkPi-ENCx` repository, the communication channels used for community support, and the conventions applied throughout the documentation wiki. 

---

## Purpose and Scope

The `LinkPi-ENCx` repository serves as a centralized, community-driven reverse-engineering documentation hub and toolkit for the Link Pi ENCx family of hardware video encoders and decoders. Rather than containing a full firmware source tree, the repository hosts accumulated research, configuration documentation, hardware platform mappings, and select utility binaries to assist administrators and developers in auditing, securing, and extending these embedded Linux devices.

Sources: [`README.md:1-4`]()

---

## Physical Repository Contents

The repository layout is intentionally lean, consisting primarily of markdown documentation and standalone embedded binaries used for hardware interaction and testing.

### 1. `README.md`
The core document of the repository (`[README.md:1-81]`). It aggregates:
* Historical context regarding the discovery of the `F3520D` hardware platform [README.md:2] and subsequent chipsets.
* Vendor platform cross-references linking model names (such as `MINI`, `ENC1`, `ENC2`, `ENCSH`, `DEC2`) to their underlying HiSilicon (`HI35xx`) and SmartSens (`SS52x`, `SS928`) System-on-Chips [README.md:40-52].
* Documented and undocumented software features, including internal RTMP relay behavior [README.md:29], local SRT Live Server (SLS) endpoints [README.md:30], audio sampling parameters [README.md:33], and timecode SEI metadata injection [README.md:35-37].
* Known hardware bugs (such as USBCam and mix pipeline memory/streaming freezes after extended runtimes) [README.md:22-24].
* Pointers to third-party companion tools [README.md:61-66].

### 2. Static `v4l2-ctl` Binary (`v4l2-ctl`)
Located directly in the repository root as an ELF binary (`[v4l2-ctl:1-2]`), this is a statically compiled `armhf` build of the standard Video4Linux2 control utility (`v4l2-ctl`). 
* **Target Architecture**: ARM hard-float (`armhf`), dynamically/statically linked against `uClibc` / standard `armhf` libraries found on the encoder firmware [v4l2-ctl:1].
* **Purpose**: Allows direct querying and manipulation of UVC webcam drivers, control structures (brightness, contrast, focus), and FourCC stream formats via standard `VIDIOC_*` ioctls directly on the encoder console without requiring a native development toolchain.

```mermaid
graph TD
    subgraph "Repository Root"
        A["README.md"] -->|Documents| B["Hardware Platforms & SoCs"]
        A -->|Documents| C["Undocumented Features & APIs"]
        A -->|References| D["3rd Party Tools"]
        E["v4l2-ctl"] -->|Provides| F["Static armhf Binary"]
        F -->|Executes on| G["LinkPi Embedded Linux Runtime"]
    end
    classDef default stroke:#000,fill:none;
```
Sources: [`README.md:1-81](), [`v4l2-ctl:1-2]()`

---

## Community Support Channel

Because the vendor provides sparse official English documentation and limited developer support for security inquiries, the community relies on GitHub's native collaboration mechanisms.

* **Issue Tracker**: The primary channel for technical support, hardware variant identification, bug reporting, and user discussions is located at the [GitHub Issue Tracker](https://github.com/matiaspl/LinkPi-ENCx/issues) (`[README.md:12-14]()`).
* **Scope of Support**: Users frequently submit logs from `/proc/umap/*`, firmware update archives, and custom script integrations to resolve platform-specific issues across different hardware revisions.

```mermaid
graph LR
    U["LinkPi User / Developer"] -->|Opens Issue| IT["GitHub Issue Tracker"]
    IT -->|Community Discussion| C["Troubleshooting & Research"]
    C -->|Updates| RM["README.md & Wiki Documentation"]
    classDef default stroke:#000,fill:none;
```
Sources: [`README.md:10-14]()`

---

## Documentation Conventions

To maintain precision across this wiki and prevent ambiguity when referencing low-level firmware components, several structural conventions are enforced:
* **Code Entities**: System paths (e.g., `/link/bin/Encoder`, `/link/config/service.json`), C/PHP functions, and hardware interfaces are styled using inline backticks.
* **File Citations**: Factual statements regarding code behavior or repository layout include explicit line-range citations in the format `[path/to/file:startLine-endLine]()`.
* **Diagrams**: System architectures and control flows are mapped using Mermaid blocks, ensuring direct traceability between natural-language system names and actual codebase symbols.

Sources: [`README.md:1-81]()`

---

# Page: Device Lineup and Hardware Platforms

# Device Lineup and Hardware Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section catalogs the physical hardware platforms, model families, SoC architectures, and peripheral layouts of the Link Pi ENCx ecosystem, based on community documentation and hardware teardowns [README.md:1-59]().

## 1. Hardware Architecture and Mainboards

The foundational hardware platform for early Link Pi encoders is the **F3520D mainboard**, which is also utilized by compatible third-party devices such as the TBS 2603SE [README.md:1-2]. The mainboard is frequently paired with expansion modules such as the EX2 board to provide additional audio/video inputs or peripheral interfaces [README.md:5-7]. 

Over successive hardware revisions, Link Pi transitioned from legacy HiSilicon SoCs to newer SmartSens SoCs while maintaining a largely unified firmware and software stack across the entire lineup [README.md:4-59].

Sources: [README.md:1-7](), [README.md:54-59]()

## 2. Model Families and SoC Catalog

The Link Pi catalog spans single-channel mini units, multi-channel rack/desktop chassis, and dedicated decoders. The underlying processing units comprise various iterations of HiSilicon Hi35xx series processors and SmartSens SS52x/SS626/SS928 series chips [README.md:40-51].

| Model Family | Processor (SoC) |
|---|---|
| MINI | `HI3516CV610` [README.md:42]() |
| ENC1, ENC1V2, TBS 2603SE | `HI3520DV400` [README.md:43]() |
| ENCSH | `HI3521DV100` [README.md:44]() |
| ENC2, ENC5, ENC9 | `HI3531DV100` / `HI3531DV100` [README.md:45-46]() |
| ENC2V2, ENC4 | `HI3531DV200` [README.md:47]() |
| ENC1V3, ENCS1, ENC4S, ENCSHV2, REC1, VGA1, UVC2 | `SS524V100` [README.md:48]() |
| ENC2V2, ENC2V3, ENC4, ENC4SP, ENC5V2, ENC8 | `SS528V100` [README.md:49]() |
| DEC2 | `SS626V100` [README.md:50]() |
| ENC1Pro, ENCS1Pro | `SS928V100` [README.md:51]() |

Newer hardware revisions incorporate upgraded processors like the `SS5248V100`, serving as drop-in replacements for legacy Hi3520 designs while featuring expanded RAM and larger flash storage capacity [README.md:59](). Conversely, variants like `TinyENC1` diverge slightly in factory firmware configuration, lacking enabled telnet or SSH services out of the box [README.md:57]().

```mermaid
graph TD
    subgraph "HiSilicon_Platform"
        HI3516CV610["HI3516CV610"] --> MINI["MINI"]
        HI3520DV400["HI3520DV400"] --> ENC1_Family["ENC1, ENC1V2, TBS_2603SE"]
        HI3521DV100["HI3521DV100"] --> ENCSH["ENCSH"]
        HI3531DV100["HI3531DV100"] --> ENC_Multi1["ENC2, ENC5, ENC9"]
        HI3531DV200["HI3531DV200"] --> ENC_Multi2["ENC2V2, ENC4"]
    end
    subgraph "SmartSens_Platform"
        SS524V100["SS524V100"] --> SS524_Models["ENC1V3, ENCS1, ENC4S, ENCSHV2, REC1, VGA1, UVC2"]
        SS528V100["SS528V100"] --> SS528_Models["ENC2V2, ENC2V3, ENC4, ENC4SP, ENC5V2, ENC8"]
        SS626V100["SS626V100"] --> DEC2["DEC2"]
        SS928V100["SS928V100"] --> Pro_Models["ENC1Pro, ENCS1Pro"]
    end
    
    Sources: [README.md:39-51]()
```

Sources: [README.md:39-59]()

## 3. Physical Power Guidelines and Peripheral Pinouts

Hardware power distribution and peripheral access require careful adherence to specification limits to prevent physical damage:

* **Power Delivery**: Devices can be powered via 5V using a power bank or USB power source combined with a USB-A to DC 5.5x2.5mm barrel connector cable, provided the source can supply approximately 2 amperes [README.md:54]().
* **USB-C Voltage Hazard**: On revisions such as the `ENC1V2`, there is an absence of a voltage regulator between the USB-C input port and standard USB ports [README.md:55](). Supplying 9V or 12V over USB-C will successfully boot the mainboard but will propagate the high voltage to downstream USB peripheral ports, destroying connected hardware [README.md:55]().
* **Headers and Interfaces**: Internal mainboards feature physical headers for serial debugging (`UART`), display output (`VGA`), and peripheral connectivity (`USB`), which interface directly with the vendor's underlying MPP system layers.

```mermaid
graph TD
    PowerSource["PowerSource_5V_2A"] -->|USB-A_DC_Barrel| Mainboard["F3520D_Mainboard"]
    USBC_Hazard["USBC_9V_12V_Input"] -.->|No_Regulator_Risk| USB_Ports["Standard_USB_Ports"]
    Mainboard --> UART_Header["UART_Debug_Header"]
    Mainboard --> VGA_Header["VGA_Display_Output"]
    Mainboard --> USB_Peripherals["USB_UVC_UAC_Modems"]

    Sources: [README.md:5-7](), [README.md:54-55]()
```

Sources: [README.md:5-7](), [README.md:54-55]()

---

# Page: Firmware Architecture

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

# Page: Embedded Linux System Layout

# Embedded Linux System Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section details the embedded Linux system architecture of the LinkPi-ENCx firmware. It covers the UBIFS persistent root filesystem structure, the `/link` storage hierarchy, volatile `tmpfs` mounts, initialization routines via `/etc/init.d/rcS`, service orchestration through `/link/config/service.json`, timezone handling, logging daemons (`syslogd`, `nginx-rtmp`, `php-fpm`), and vendor-specific kernel modules [README.md:1-81]().

Sources: `[README.md:1-81]()`

---

## Filesystem Layout and Storage Partitioning

The Link Pi encoder firmware runs on an embedded Linux distribution utilizing UBIFS (`ubi0:ubifs`) as a read-write root filesystem [README.md:1-81](). Persistent user data, application binaries, web assets, and configuration files reside under the `/link` mount point [README.md:1-81](). Volatile files, runtime sockets, and temporary logs are offloaded to `tmpfs` RAM-backed filesystems to minimize NAND flash write degradation.

| Mount Point / Path | Type | Role / Contents |
|--------------------|------|-----------------|
| `/` | UBIFS (`ubi0:ubifs`) | Root filesystem containing standard Unix utilities, BusyBox binaries, and system libraries [README.md:1-81]() |
| `/link` | UBIFS Partition | Persistent storage for vendor applications, web frontend, binaries, and state [README.md:1-81]() |
| `/link/bin/Encoder` | Executable | Core media processing backend utilizing LinkLib and HiSilicon MPP [README.md:1-81]() |
| `/link/config/` | Directory | Configuration storage including service toggles and credentials [README.md:1-81]() |
| `/tmp`, `/var` | `tmpfs` | Volatile storage for runtime sockets, temporary files, and log buffers |

Sources: `[README.md:1-81]()`

---

## Initialization and Init Scripts

System boot initialization is driven by BusyBox `init`, which executes startup scripts located in `/etc/init.d/`. The primary entry point for userspace initialization is `/etc/init.d/rcS`. 

During boot sequence execution, `/etc/init.d/rcS` performs the following operations:
1. Mounts essential filesystems (`/proc`, `/sys`, `tmpfs`).
2. Configures network interfaces and loopback devices.
3. Inserts vendor kernel modules required for hardware media processing and peripherals.
4. Parses service states and launches background daemons, logging services, the Nginx web server, and the `/link/bin/Encoder` backend.

```mermaid
graph TD
    A["KernelBoot"] --> B["BusyBoxInit"]
    B --> C["rcS[/etc/init.d/rcS]"]
    C --> D["MountFilesystems"]
    C --> E["LoadKernelModules"]
    C --> F["StartDaemons"]
    F --> G["NginxWebRoot"]
    F --> H["EncoderBinary[/link/bin/Encoder]"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: System Boot and Initialization Architecture*

Sources: `[README.md:1-81]()`

---

## Service Management and Configuration

Daemons and background services on the LinkPi firmware are managed via configuration descriptors stored in the persistent filesystem. Service toggles and operational parameters are defined in `/link/config/service.json` [README.md:1-81](). 

The init scripts and monitoring daemons read `/link/config/service.json` to determine whether optional networking services (such as telnet, SSH, ONVIF discovery, or local streaming servers) should be initialized at boot.

Sources: `[README.md:1-81]()`

---

## Timezone Handling and Logging Subsystems

System time synchronization and timezone rules are managed via standard zoneinfo files linked or copied to `/etc/localtime`. 

Logging infrastructure across the embedded Linux layout is divided among multiple components:
* **`syslogd`**: Captures kernel messages and system daemon logs into volatile memory buffers (`tmpfs`).
* **`nginx-rtmp`**: Logs HTTP requests, RTMP stream connections, and internal relay events.
* **`php-fpm`**: Manages PHP execution logs and web control panel backend errors.

```mermaid
graph TD
    A["KernelAndApps"] -->|SyslogMessages| B["syslogd"]
    C["WebRequests"] -->|AccessAndErrors| D["NginxRtmpServer"]
    E["WebUIBackend"] -->|ScriptExecution| F["PhpFpmProcess"]
    B --> G["TmpfsLogStorage[/tmp]"]
    D --> G
    F --> G

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Logging Data Flow and Daemon Architecture*

Sources: `[README.md:1-81]()`

---

## Kernel and Vendor Driver Modules

Hardware acceleration, video encoding/decoding, and peripheral interfacing rely on proprietary kernel modules provided by the SoC vendor (HiSilicon or SmartSens) [README.md:1-81](). These modules expose character devices and procfs interfaces under `/proc/umap/` and `/dev/` used by `/link/bin/Encoder` [README.md:1-81]().

Key hardware driver modules loaded during boot include:
* System control and memory management modules (`hi_sys`, `hi_media_mem`).
* Video input and processing modules (`hi_vi`, `hi_vpss`).
* Video encode and decode modules (`hi_venc`, `hi_vdec`).
* Audio input and output modules (`hi_ai`, `hi_ao`).

Sources: `[README.md:1-81]()`

---

# Page: PHP Web Control Panel

# PHP Web Control Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The PHP web control panel serves as the primary administrative interface for LinkPi ENCx devices. Running atop a lightweight web server (such as Nginx with PHP-FPM), it provides device configuration, stream management, system monitoring, and feature toggles. 

This parent page outlines the core configuration architecture, feature flags, factory defaults, and provisioning workflows managed through the web interface. For a comprehensive catalog of unlinked internal endpoints, diagnostic scripts, and their associated security risks, see [Hidden and Legacy Web Endpoints](#2.2.1).

Sources: [README.md:1-81]()

---

## Main Configuration and Feature Flags

The primary runtime configurations and global feature toggles for the web interface are maintained within `/link/web/config.php`. This configuration script defines operational parameters and enables optional features via PHP variables.

Key feature flags and variables controlled in the configuration include:
* `$NDI`: Toggles Network Device Interface support (requires a valid license string managed via internal utilities like `ndireg.php`) [README.md:71-71]().
* `$OPUS`: Enables software-based OPUS audio codec support [README.md:34-34]().
* `$remote`: Controls remote access, help tunnels (such as NGROK), and cloud-binding functionalities [README.md:70-70]().

Additional capabilities—such as extended audio sampling rates up to 96 kHz—can be unlocked by modifying the underlying PHP scripts and configuration parameters [README.md:33-33]().

```mermaid
graph TD
    A["Web Browser Request"] --> B["Nginx / PHP-FPM"]
    B --> C["/link/web/config.php"]
    C --> D["Feature Flag: \$NDI"]
    C --> E["Feature Flag: \$OPUS"]
    C --> F["Feature Flag: \$remote"]
    D --> G["NDI Streaming Subsystem"]
    E --> H["Software Audio Pipeline"]
    F --> I["Cloud / Remote Help Tunnel"]
```
*Figure 1: Mapping user requests and feature flags in `config.php` to underlying web control subsystems.*

Sources: [README.md:33-34](), [README.md:70-71]()

---

## Factory Defaults and Model Provisioning

Device provisioning, model selection, and low-level factory configuration are handled via factory definition templates located in `/link/fac/DEF` and administered through the `fac.php` endpoint [README.md:70-70](). 

When a device is flashed, recovered, or reset, the provisioning workflow reads hardware profile specifications from the factory defaults directory. This ensures that the appropriate encoder profiles, pin layouts, and default channels match the target hardware platform (such as ENC1, ENC2, or ENCSH variants).

```mermaid
graph TD
    A["Factory Reset / Flash Recovery"] --> B["fac.php Model Selection Script"]
    B --> C["/link/fac/DEF Template Directory"]
    C --> D["Hardware Profile Selection"]
    D --> E["Service & Encoder Configuration Generation"]
```
*Figure 2: Workflow mapping the `fac.php` administrative script and `/link/fac/DEF` templates to hardware profile provisioning.*

Sources: [README.md:70-70]()

---

## Hidden and Legacy Web Endpoints

The web root frequently contains unlinked internal administrative pages, debugging tools, and engineering legacy scripts left over from development. While some pages interface directly with hardware expansion boards or audio mixers, others expose sensitive administrative controls without authentication.

For a detailed catalog of these endpoints—including `fac.php`, `ndireg.php`, `demo/audio.php`, `demo/netex.php`, and others—along with their functional roles and security implications, refer to [Hidden and Legacy Web Endpoints](#2.2.1).

Sources: [README.md:68-81]()

---

# Page: Hidden and Legacy Web Endpoints

# Hidden and Link Legacy Web Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section catalogs the unlinked internal pages, legacy scripts, and engineering demos present within the PHP/HTML web root of the LinkPi ENCx firmware. These endpoints are typically omitted from the main navigation menu but remain accessible via direct URL routing. Understanding their functionality, implementation context, and security risks is critical for system administrators hardening the device against unauthorized access.

Sources: [README.md:68-81]()

---

## Endpoint Catalog and Technical Analysis

The LinkPi web server hosts several internal tools, diagnostic utilities, and legacy demonstration pages originally used during firmware development or hardware testing. 

### Core Factory and Licensing Endpoints
* **`fac.php`**: The low-level factory configuration and model selection interface [README.md:70-70](). It governs hardware profile initialization, loading board-specific parameters from `/link/fac/DEF`, and interacts directly with auxiliary configuration scripts such as `oled.php`, `themes.php`, and `remote.php` [README.md:70-70]().
* **`ndireg.php`**: The registration endpoint utilized for inputting and validating NDI license strings [README.md:71-71](). Because NDI functionality requires paid licensing on certain hardware tiers, this script communicates with backend validation routines to unlock NDI transmission streams.

### Engineering Demos and Hardware Expansion UIs
* **`demo/audio.php`**: A legacy frontend interface acting as an audio mixer specifically designed for the AB33EP hardware expansion board [README.md:75-75]().
* **`demo/audio2.php`**: The corresponding backend processing script supporting `demo/audio.php` [README.md:76-76](), handling raw mixer parameters and audio routing commands.
* **`demo/config.html`**: A static or dynamic utility script used to reset or push baseline configuration defaults during factory staging [README.md:77-77]().
* **`demo/rtmp.html`**: A legacy client-side HTML interface intended for testing RTMP stream publication and playback loops [README.md:78-78]().
* **`demo/netex.php`**: A network extension testing utility used to diagnose auxiliary network interfaces or socket connections [README.md:79-79](). (Note: A copy named `demo/netex - 拷贝.php` existed prior to being purged in `update_20210123` [README.md:80-80]()).
* **`demo/timer.html`**: A client-side JavaScript utility rendering a high-precision timer, frequently used by operators to measure end-to-end glass-to-glass latency [README.md:81-81]().

### Miscellaneous and Legacy Stubs
* **`wxfunc.php`**: A utility script dedicated to WeChat integration functions, linking device telemetry with the `wx.linkpi.cn` remote binding and reverse-proxy ecosystem.
* **`test.html`**: A generic staging stub left over from firmware development used for basic HTML/JS rendering validation.
* **`monitor.php`**: An internal system monitoring script designed to poll CPU, memory, and MPP pipeline states independently of the primary dashboard metrics.
* **`face.php`**: A legacy or specialized script referencing facial detection/processing subsystems, occasionally bundled in firmware builds supporting smart vision SoCs.

Sources: [README.md:68-81]()

---

## Architectural Data Flow

The following diagram illustrates how external HTTP requests access hidden and legacy endpoints within the embedded web root, mapping natural language descriptions to exact file paths and service handlers.

```mermaid
title "Hidden Endpoint Request Routing to System Files"
graph TD
    Client[ClientBrowser] -->|HTTP GET /fac.php| Nginx[NginxWebServer]
    Client -->|HTTP GET /ndireg.php| Nginx
    Client -->|HTTP GET /demo/audio.php| Nginx
    Client -->|HTTP GET /demo/timer.html| Nginx
    
    Nginx -->|FastCGI| PHPFPM[PHP-FPM Backend]
    
    PHPFPM -->|Executes| FacPHP[/link/web/fac.php]
    PHPFPM -->|Executes| NdiRegPHP[/link/web/ndireg.php]
    PHPFPM -->|Executes| AudioPHP[/link/web/demo/audio.php]
    Nginx -->|Serves Static| TimerHTML[/link/web/demo/timer.html]

    FacPHP -->|Reads/Writes| FacDef[/link/fac/DEF]
    AudioPHP -->|Configures| AB33EP[AB33EP Audio Expansion Board]

    subCodeSpace["Code Entity Mapping"]
    class FacPHP,NdiRegPHP,AudioPHP,TimerHTML subCodeSpace
```
Sources: [README.md:68-81]()

---

## Factory Configuration and Licensing Workflow

The interaction between factory initialization routines and licensing endpoints is structured around low-level filesystem states. The sequence below details how `fac.php` and `ndireg.php` process parameters.

```mermaid
title "Factory and License Configuration Processing Flow"
sequenceDiagram
    participant User as "Operator"
    participant FacScript as "fac.php"
    participant NdiScript as "ndireg.php"
    participant ConfigStorage as "/link/fac/DEF"
    participant EncoderBin as "/link/bin/Encoder"

    User->>FacScript: "Submit Model & Hardware Configuration"
    FacScript->>ConfigStorage: "Write profile parameters"
    ConfigStorage-->>FacScript: "Acknowledge write"
    FacScript->>EncoderBin: "Trigger service reload"

    User->>NdiScript: "Submit NDI License String"
    NdiScript->>ConfigStorage: "Store license validation key"
    NdiScript->>EncoderBin: "Restart streaming daemon with NDI enabled"
    NdiScript-->>User: "Return registration status"
```
Sources: [README.md:68-81]()

---

## Security Risks and Threat Modeling

The presence of unlinked and legacy web endpoints introduces several operational and security risks:

1. **Lack of Authentication**: Many legacy demo scripts (`demo/*.php`, `test.html`) bypass session validation checks implemented in the core dashboard, allowing unauthenticated remote clients to trigger administrative actions or query sensitive system metrics.
2. **Hardware State Modification**: Endpoints like `fac.php` permit low-level reconfiguration of hardware profiles and board models. Unauthorized access can corrupt `/link/fac/DEF` [README.md:70-70](), rendering the encoder unbootable or misconfiguring video capture pipelines.
3. **Information Disclosure**: Diagnostic scripts (`monitor.php`, `demo/netex.php`) expose internal network topologies, socket states, and hardware runtime data to arbitrary network users [README.md:79-81]().
4. **Unused Attack Surface**: Retention of abandoned code (`demo/netex - 拷贝.php`, obsolete test stubs) increases the vulnerability footprint of the embedded UBIFS root filesystem [README.md:80-80]().

### Recommended Mitigations
* Remove or restrict access to the entire `demo/` directory and unlinked PHP scripts via Nginx configuration rules (`/link/web/` hardening).
* Enforce HTTP Basic Authentication or integrate session cookie validation across all legacy administrative scripts.

Sources: [README.md:68-81]()

---

# Page: Media Backend: LinkLib and HiSilicon MPP

# Media Backend: LinkLib and HiSilicon MPP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section covers the core media backend of the LinkPi firmware stack. At the heart of every encoder and decoder is the `/link/bin/Encoder` process, which interfaces directly with the vendor-provided HiSilicon Media Process Platform (MPP) SDK via the proprietary `LinkLib` abstraction library. This page outlines the architecture of the MPP subsystems (such as Video Input, Video Processing Subsystem, Video Encoder/Decoder, Video Output, Audio Input, and System control), debugging mechanisms using kernel procfs entries, and introduces advanced extensions.

For detailed coverage of LinkJS development mode, RPC services, and LD_PRELOAD hooks for timestamp injection, see [LinkJS and LD_PRELOAD Extensions](#2.3.1).

Sources: [README.md:1-81]()

---

## The `/link/bin/Encoder` Process and LinkLib SDK
The `/link/bin/Encoder` binary is the primary user-space application responsible for orchestrating video/audio capture, encoding, streaming, and display pipelines. It relies on `LinkLib`, a wrapper library provided by LinkPi that abstracts the underlying hardware-specific APIs of HiSilicon's SoC families (such as the Hi3520DV400, SS524, SS528, and SS928) [README.md:40-51]().

```mermaid
graph TD
  Enc["/link/bin/Encoder"] --> Lib["LinkLib SDK"]
  Lib --> SYS["HI_MPI_SYS"]
  Lib --> VI["HI_MPI_VI"]
  Lib --> VPSS["HI_MPI_VPSS"]
  Lib --> VENC["HI_MPI_VENC"]
  Lib --> VDEC["HI_MPI_VDEC"]
  Lib --> VO["HI_MPI_VO"]
  Lib --> AI["HI_MPI_AI"]
```

Sources: [README.md:1-81]()

---

## HiSilicon MPP Subsystems
The HiSilicon MPP architecture divides media processing into discrete kernel/user-space modules managed through Media Process Interfaces (MPI). The primary subsystems utilized by the LinkPi backend include:

| Subsystem | MPI Prefix | Role in LinkPi Firmware |
| :--- | :--- | :--- |
| **SYS** | `HI_MPI_SYS` | Global system initialization, memory buffer management, and inter-module timestamp synchronization. |
| **VI** | `HI_MPI_VI` | Video Input handling capture from HDMI receivers, USB UVC cameras, or sensor interfaces. |
| **VPSS** | `HI_MPI_VPSS` | Video Processing Subsystem for scaling, cropping, frame rate conversion, and noise reduction. |
| **VENC** | `HI_MPI_VENC` | Video Encoding engine providing hardware-accelerated H.264, H.265/HEVC, and MJPEG compression. |
| **VDEC** | `HI_MPI_VDEC` | Video Decoding engine used primarily on decoder models (e.g., DEC2) [README.md:50](). |
| **VO** | `HI_MPI_VO` | Video Output for local preview over HDMI, VGA, or onboard displays. |
| **AI** | `HI_MPI_AI` | Audio Input for line-in, HDMI audio, or USB Audio Class (UAC) devices. |

Sources: [README.md:1-81]()

---

## Runtime Debugging and Diagnostics
When troubleshooting pipeline lockups, frame drops, or memory exhaustion, the embedded Linux environment provides several direct inspection interfaces exposed by the HiSilicon kernel modules:

- **`/proc/umap/*`**: Kernel procfs nodes containing detailed runtime statistics, channel configurations, buffer depths, and error counters for each MPP module (e.g., `/proc/umap/venc`, `/proc/umap/vi`).
- **`/dev/logmpp`**: Character device node used to adjust and capture vendor-specific MPP log and debug levels. Writing to or interacting with this interface controls the verbosity of kernel-space driver messages.
- **`/proc/media-mem`**: Displays memory allocation blocks assigned to the media subsystem, helping diagnose out-of-memory errors in video buffers.

Sources: [README.md:1-81]()

---

## LinkJS and LD_PRELOAD Extensions
Advanced custom workflows—such as running LinkJS RPC services on SS524/SS528/SS928 platforms or injecting NTP-derived SMPTE 12M-1 timestamps into H.264/HEVC SEI and NDI streams via `LD_PRELOAD` hooks—are isolated from the core backend logic. 

For a complete breakdown of these techniques and code extensions, see [LinkJS and LD_PRELOAD Extensions](#2.3.1).

Sources: [README.md:37-51]()

---

# Page: LinkJS and LD_PRELOAD Extensions

# LinkJS and LD_PRELOAD Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This leaf page details the implementation and architecture of LinkJS development mode and RPC services on SmartSens-based platforms (SS524, SS528, SS928), alongside the custom `LD_PRELOAD` hooking mechanism utilized to inject NTP-derived SMPTE 12M-1 (S12M-1) timestamps into H.264/HEVC SEI metadata and override default NDI timecodes [README.md:37-37](), [README.md:48-51]().

---

## LinkJS Development Mode and RPC Service on SmartSens SoCs

Newer iterations of LinkPi encoders built on SmartSens hardware platforms—specifically the SS524V100, SS528V100, and SS928V100 SoCs [README.md:48-51]()—incorporate an auxiliary development environment and remote procedure call (RPC) layer known as **LinkJS**. 

LinkJS operates alongside the core `/link/bin/Encoder` process, exposing administrative and debugging hooks that permit high-level service control. On these upgraded chipsets, LinkJS bridges web-tier control workflows with underlying LinkLib MPP abstractions without relying strictly on traditional PHP-to-binary UNIX socket triggers.

```mermaid
graph TD
    subgraph "WebTier"
        PHP["php-fpm"]
    end
    subgraph "ControlPlane"
        LinkJS["LinkJS_RPC_Service"]
    end
    subgraph "MediaBackend"
        Encoder["Encoder"]
        LinkLib["linklib.so"]
    end
    PHP -->|"JSON-RPC/HTTP"| LinkJS
    LinkJS -->|"IPC_Command"| Encoder
    Encoder -->|"MPP_Control"| LinkLib
```
*Diagram 1: LinkJS Control Flow and RPC Architecture*

Sources: [README.md:37-51]()

---

## LD_PRELOAD Hook Architecture for S12M-1 and NDI Timecodes

Standard firmware distributions rely on vendor-provided mechanisms for embedding timing metadata, such as the regional "sinsam" SEI timecode implementation [README.md:35-37](). However, sinsam is heavily constrained to specific Chinese broadcast specifications and operates at a GOP level rather than per-packet [README.md:35-37](). Furthermore, NDI implementations natively initialize timecodes starting at zero upon encoder boot [README.md:37-37]().

To overcome these firmware limitations without recompiling proprietary binaries, a custom `LD_PRELOAD` shared library is injected into the runtime environment [README.md:37-37](). This interception layer interposes itself between the core application and the underlying `linklib` binaries to rewrite packet headers and SEI payload structures dynamically [README.md:37-37]().

```mermaid
graph TD
    subgraph "RuntimeEnvironment"
        App["Encoder_Process"]
        Preload["LD_PRELOAD_Library_Hook"]
        Lib["linklib_SDK"]
    end
    subgraph "TimingSources"
        NTP["NTP_Daemon"]
    end
    App -->|"Function_Call"| Preload
    NTP -->|"Sync_Time"| Preload
    Preload -->|"Inject_S12M1_SEI"| Lib
    Preload -->|"Overwrite_NDI_Timecodes"| Lib
```
*Diagram 2: LD_PRELOAD Hook Interception Data Flow*

Sources: [README.md:37-37]()

---

## Implementation Details of Timestamp Injection

The `LD_PRELOAD` extension targets specific symbol exports within the proprietary LinkLib runtime to intercept video frame buffers before final encoding and network packetization [README.md:37-37]().

### Key Technical Operations
1. **Time Synchronization**: Queries system time synchronized via NTP to maintain accurate wall-clock references [README.md:37-37]().
2. **SEI Payload Manipulation**: Intercepts H.264 and HEVC encoder registration calls to append or replace Supplemental Enhancement Information (SEI) NAL units containing SMPTE 12M-1 timecode structures [README.md:37-37]().
3. **NDI Timecode Rewriting**: Intercepts NDI SDK frame transmission routines to swap out zero-indexed boot timecodes with absolute NTP-derived values [README.md:37-37]().

Sources: [README.md:37-37]()

---

# Page: Streaming, Inputs and Peripherals

# Streaming, Inputs and Peripherals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a high-level overview of the audio/video ingestion pathways, streaming transmission servers, USB peripheral management, and intercom/tally capabilities implemented across the Link Pi hardware lineup. The underlying firmware manages these input and output interfaces via the `/link/bin/Encoder` backend process interacting with vendor SDK components. 

For deep technical specifications, configuration parameters, and implementation steps, please navigate to the respective child pages linked throughout this document.

---

## 3.1. Streaming Protocols and Servers

The LinkPi firmware integrates multiple streaming engines capable of pushing and pulling media via standard and low-latency protocols. Beyond traditional RTSP and RTMP streams managed by the PHP control panel, the firmware incorporates a built-in RTMP relay server and an integrated SRT Live Server (SLS) listener.

The internal RTMP server accepts incoming connections at `rtmp://enc1_ip/live` using any custom stream key, while reserving keys starting with `stream*` and `sub*` for internal encoder pipelines [README.md:29](). For low-latency transport, the local SRT Live Server operates in listener mode, parsing stream IDs formatted as `srt://enc1_ip:8080?streamid=push/live/XYZ` for ingestion and `srt://enc1_ip:8080?streamid=pull/live/XYZ` for distribution [README.md:30](). However, users must account for SLS limitations, such as the built-in parser overwriting MPEG-TS video headers with H.264 metadata—which complicates HEVC playback—and a lack of native encryption support [README.md:32](). Additional streaming outputs include NDI, WebRTC, and RIST, alongside advanced in-band SEI metadata injection (such as `sinsam` or custom GOP-level timecodes) and experimental `LD_PRELOAD` hooks for NTP-derived S12M-1 timestamps [README.md:35-37]().

```mermaid
graph TD
    subcode["Code Entity & Protocol Space"]
        Enc["Encoder Backend (/link/bin/Encoder)"] --> RTMP["RTMP Server (/live)"]
        Enc --> SLS["SRT Live Server (Port 8080)"]
        Enc --> NDI["NDI Output Module"]
        Enc --> SEI["SEI / S12M-1 Injector"]
        
        RTMP --> ResKeys["Reserved Keys: stream*, sub*"]
        SLS --> StreamID["StreamID: push/pull/live/XYZ"]
        SEI --> LDPreload["LD_PRELOAD Timestamp Hooks"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [README.md:29-37]()*

For full details on protocol handlers, server configurations, and transport limitations, see [Streaming Protocols and Servers](#3.1).

---

## 3.2. USB Peripherals: UVC Cameras, UAC Audio and 4G Modems

LinkPi devices support a wide variety of USB peripherals, including UVC webcams, USB Audio Class (UAC) microphones, and 4G cellular modems (such as HiLink and Huawei devices) [README.md:28](). Peripheral state changes and hotplug events are managed by system udev rules (`11-usb-hotplug.rules`, `usb4g.sh`, and `usbUp.sh`), which automatically configure network interfaces and device symlinks like `/dev/headphone`.

When deploying USB peripherals, operators must navigate specific hardware constraints. For instance, powering encoders via USB-C requires caution: supplying 9V or 12V over USB-C can boot the mainboard but may over-voltage and fry attached hardware on standard USB ports [README.md:55](). Furthermore, long-running deployments suffer from a known bug where USBCam streaming output pipelines freeze after continuous operation exceeding 48 hours, although snapshot generation remains unaffected [README.md:23](). To interact with and tune webcam parameters directly on the device, administrators can utilize statically compiled armhf utilities such as `v4l2-ctl` alongside community PHP wrapper scripts [README.md:65-66]().

```mermaid
graph TD
    subcode["USB Subsystem & Control Space"]
        Udev["udev Rules (11-usb-hotplug.rules)"] --> Hotplug["Hotplug Scripts (usb4g.sh, usbUp.sh)"]
        Hotplug --> Modems["4G HiLink/Huawei Modems"]
        Hotplug --> UAC["USB Audio Class (UAC) Devices"]
        Hotplug --> UVC["UVC Cameras"]
        
        UVC --> V4L2["Static v4l2-ctl (armhf)"]
        V4L2 --> PHPWrap["PHP Wrapper Interface"]
        UVC --> Freeze["Known Bug: Freeze > 48h"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [README.md:23](), [README.md:28](), [README.md:55](), [README.md:65-66]()*

For comprehensive documentation on USB hardware integration, hotplug scripts, troubleshooting freeze bugs, and using `v4l2-ctl`, see [USB Peripherals: UVC Cameras, UAC Audio and 4G Modems](#3.2).

---

## 3.3. Intercom and Tally Systems

Beyond streaming video feeds, encoders and decoders participate in multi-device communication and production tally networks. Intercom audio is handled via UDP port 7000, connecting devices through a central LinkPi/Qt server architecture that relies on `LinkIntercom` abstractions within the underlying LinkLib SDK. 

Production tally signaling integrates with third-party switchers and APIs such as vMix or Sinsam protocol endpoints. Hardware-level tally indicators and serial bridging are supported via the internal UART interface (`/dev/ttyAMA1`) and external CP210x USB serial adapters (`ttyTally`), enabling physical tally lights to track active stream states dynamically.

```mermaid
graph TD
    subcode["Intercom & Tally Architecture"]
        Server["LinkPi/Qt Central Server (UDP 7000)"] --> Intercom["LinkIntercom LinkLib Interfaces"]
        Switcher["vMix / Sinsam API Endpoints"] --> Tally["Tally State Engine"]
        Tally --> Serial["UART Bridge (/dev/ttyAMA1)"]
        Tally --> USBSerial["USB Bridge (ttyTally / CP210x)"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [README.md:35-37]() (Contextual reference for external API integrations)*

For complete details on the intercom protocol, LinkIntercom interfaces, and hardware tally bridges, see [Intercom and Tally Systems](#3.3).

---

# Page: Streaming Protocols and Servers

# Streaming Protocols and Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section details the streaming protocols, built-in media servers, and advanced network streaming capabilities embedded within the LinkPi-ENCx firmware. It covers the internal RTMP relay server configuration, the SRT Live Server (SLS) listener architecture with its push/pull `streamid` semantics and known HEVC/encryption limitations, as well as auxiliary streaming outputs including NDI, WebRTC, and RIST.

Sources: `README.md:27-38`

---

## Built-In RTMP Relay Server
The Link Pi encoder runs an internal RTMP server (powered by an embedded `nginx-rtmp` module instance) that accepts inbound and outbound RTMP streams. 

### Endpoint Structure and Reserved Keys
* **Endpoint URL:** `rtmp://<encoder_ip>/live`
* **Custom Play/Push Paths:** Any arbitrary stream key can be appended to the endpoint (e.g., `rtmp://<encoder_ip>/live/mystream`).
* **Reserved Keys Warning:** Stream keys matching the patterns `stream*` and `sub*` (such as `stream0`, `sub1`) are strictly reserved for internal use by the `/link/bin/Encoder` backend [references/implicit backend structure] and pipeline outputs. External clients must avoid using these keys to prevent collisions with active hardware encoding pipelines.

The internal RTMP server can be leveraged as an open relay, allowing third-party software or cameras to push streams into the encoder device, which can subsequently be processed or redistributed.

Sources: `README.md:29-29`

---

## SRT Live Server (SLS) Listener
Introduced in firmware version `update_20210927`, the firmware embeds a local SRT Live Server (SLS) running in listener mode. This server manages incoming and outgoing Secure Reliable Transport (SRT) streams using specialized `streamid` semantics.

### StreamID Semantics (`push`/`pull`)
The SLS listener differentiates client intentions based on the `streamid` query parameter supplied during the SRT handshake:
* **Push Mode:** An external encoder pushes a stream to the device using the syntax:
  `srt://<encoder_ip>:8080?streamid=push/live/XYZ`
* **Pull Mode:** A decoder or client pulls the stream from the device using the syntax:
  `srt://<encoder_ip>:8080?streamid=pull/live/XYZ`

The SLS architecture supports multiple simultaneous client connections in pull mode, enabling one publishing source to distribute to multiple viewers.

### HEVC and Encryption Limitations
* **HEVC Limitations:** The built-in SLS parser contains a known limitation where it overwrites MPEG-TS video headers with H.264 metadata structures. Consequently, HEVC (H.265) streams routed through SLS encounter playback failures or corruption.
* **Encryption:** SRT encryption features (such as passphrase-protected AESing) are not supported by the embedded SLS implementation.

Sources: `README.md:30-32`

---

## NDI, WebRTC, and RIST Outputs
Beyond traditional RTMP and SRT, the LinkPi firmware supports professional and modern low-latency streaming formats:

* **NDI Support:** Network Device Interface (NDI) streaming requires an active license key. Unlocking and provisioning NDI is managed via the administrative backend endpoint `ndireg.php`.
* **WebRTC and RIST:** Handled via backend libraries integrated into the `/link/bin/Encoder` media pipeline, allowing ultra-low-latency browser monitoring and robust transport over unreliable networks.

Sources: `README.md:35-37`, `README.md:71-71`

---

## Architecture and Data Flow

### Diagram 1: Streaming Protocol Routing and Code Entities
The following diagram illustrates how inbound and outbound streams traverse the encoder networking stack, mapping protocols to internal service modules and application endpoints.

```mermaid
graph TD
    ClientApp["External Client"] -->| "rtmp://ip/live/key" | NginxRTMP["nginx-rtmp Server"]
    ClientApp2["SRT Publisher"] -->| "streamid=push/live/XYZ" | SLS["SRT Live Server"]
    ClientApp3["NDI Source"] -->| "NDI Discovery" | NDIModule["NDI Engine / ndireg.php"]
    
    NginxRTMP -->| "Relay / Stream" | EncoderProc["/link/bin/Encoder"]
    SLS -->| "MPEG-TS Stream" | EncoderProc
    NDIModule -->| "Video/Audio Frames" | EncoderProc
    
    EncoderProc -->| "Pull Stream" | SRTClient["SRT Decoder / Pull Client (streamid=pull/live/XYZ)"]
    EncoderProc -->| "WebRTC/RIST Output" | WebClient["Web Browser / RIST Receiver"]

    subCode1["Config: /link/config/service.json"]
    subCode2["Internal Keys: stream* / sub*"]
    EncoderProc -.-> subCode2
```
Sources: `README.md:27-35`, `README.md:71-71`

### Diagram 2: SLS Push and Pull Stream State Machine
The state transitions and packet handling within the local SRT Live Server listener are structured as follows:

```mermaid
graph LR
    Publisher["SRT Publisher"] -->| "CONNECT: push/live/XYZ" | SLSListener["SLS Listener Port 8080"]
    SLSListener -->| "Buffer & Multiplex" | StreamBuffer["Internal Ring Buffer"]
    
    StreamBuffer -->| "MPEG-TS (H.264 Only)" | Subscriber1["SRT Decoder 1 (pull/live/XYZ)"]
    StreamBuffer -->| "MPEG-TS (H.264 Only)" | Subscriber2["SRT Decoder 2 (pull/live/XYZ)"]
    
    NoteBox["Warning: HEVC headers overwritten by parser"] --> SLSListener
```
Sources: `README.md:30-32`

---

# Page: USB Peripherals: UVC Cameras, UAC Audio and 4G Modems

# USB Peripherals: UVC Cameras, UAC Audio and 4G Modems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of USB peripheral integration within the LinkPi-ENCx firmware stack. It covers UVC webcam capture pipelines, USB Audio Class (UAC) support, HiLink/Huawei 4G modem handling, and the underlying udev hotplug orchestration scripts (`11-usb-hotplug.rules`, `usb4g.sh`, `usbUp.sh`), alongside device symlinks such as `/dev/headphone`. 

For deep technical details on configuring and querying video capture parameters via the bundled static binary, see [Using v4l2-ctl on the Encoder](#3.2.1).

Sources: `[README.md:22-38]()`

---

## UVC Webcams and Known Stability Bugs

USB Video Class (UVC) cameras integrate directly into the LinkPi media pipeline as video capture sources. The firmware supports standard UVC resolutions, frame rates, and color spaces, feeding frames into the hardware video processing subsystems (VI/VPSS). 

However, long-term deployment reveals distinct stability limitations:
* **Streaming Freezes**: USBCam streaming output is known to freeze if the encoder is left running continuously for extended periods (e.g., exceeding 48 hours) [README.md:22-23]().
* **Snapshot Resilience**: Interestingly, the snapshot pipeline often remains functional even when the main streaming pipeline freezes, indicating that the device node and low-level driver remain responsive while the streaming loop locks up [README.md:22-23]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UVC Webcam Input"]
        B["Snapshot Pipeline"]
        C["Streaming Pipeline"]
    end
    subgraph "CodeEntitySpace"
        D["/dev/videoX"]
        E["LinkLib MPP VI/VPSS"]
        F["USBCam Freeze Bug (>48h) [README.md:22-23]"]
    end
    A --> D
    D --> E
    E --> B
    E --> C
    C -.-> F
```
Sources: `[README.md:22-23]()`

---

## USB Audio Class (UAC) Integration

The firmware includes support for USB Audio Class (UAC) devices, such as USB microphones and external sound cards. Early firmware versions supported audio-only streaming via UAC devices [README.md:28](), while modern builds (version 5.1.0 and later) provide robust official integration for synchronized audio capture alongside video streams or as standalone audio inputs [README.md:28]().

Audio streams from UAC peripherals route through the system's ALSA subsystem before being ingested by the `/link/bin/Encoder` backend for encoding into AAC, OPUS, or other supported audio formats.

Sources: `[README.md:28]()`

---

## 4G Modems and udev Hotplug Infrastructure

When cellular USB dongles or HiLink/Huawei 4G modems are attached to the encoder, the operating system relies on a set of udev rules and shell automation scripts to configure network interfaces, routing, and peripheral nodes dynamically.

The primary orchestration components include:
* `11-usb-hotplug.rules`: The udev rule set that detects newly attached USB hardware based on vendor/product IDs and device classes (CDC-ECM, RNDIS, PPP).
* `usb4g.sh`: Handles modem initialization, mode switching (e.g., from storage mode to modem mode), and interface binding.
* `usbUp.sh`: Brought up upon successful connection establishment to configure IP addresses and default routes.
* `/dev/headphone`: Symbolic links managed by hotplug scripts to maintain consistent audio endpoint naming for USB sound cards and headsets.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["USB Modem Plugged In"]
        B["Udev Event Trigger"]
        C["Network Interface Up"]
    end
    subgraph "CodeEntitySpace"
        D["11-usb-hotplug.rules"]
        E["usb4g.sh"]
        F["usbUp.sh"]
        G["/dev/headphone"]
    end
    A --> B
    B --> D
    D --> E
    E --> F
    F --> C
    D -.-> G
```
Sources: `[README.md:22-35]()`

---

## Webcam Control and V4L2 Tooling

Adjusting webcam attributes—such as brightness, contrast, white balance, and exposure—requires interaction with Video4Linux2 (V4L2) controls. While the web control panel exposes high-level sliders for supported hardware, advanced tuning requires command-line utilities.

For details on querying capabilities, setting FourCC formats, and utilizing the bundled static armhf `v4l2-ctl` binary and its PHP wrappers, see [Using v4l2-ctl on the Encoder](#3.2.1).

Sources: `[README.md:62-66]()`

---

# Page: Using v4l2-ctl on the Encoder

# Using v4l2-ctl on the Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [v4l2-ctl](v4l2-ctl)

</details>



## Purpose and Scope
This page provides comprehensive technical documentation on the bundled static `armhf` `v4l2-ctl` utility (`v4l2-ctl`) within the LinkPi-ENCx repository. It covers Video4Linux2 (V4L2) core concepts, low-level kernel `ioctl` operations, USB webcam parameter tuning on armhf embedded Linux environments, and the integration workflow with the PHP wrapper project (`v4l2ctl-ctl-with-php`).

---

## 1. The Bundled `armhf` `v4l2-ctl` Binary
The repository provides a precompiled, statically or semi-statically linked `armhf` ELF binary for `v4l2-ctl` [README.md:62-66](). Because the underlying LinkPi embedded Linux firmware (running on UBIFS via HiSilicon Hi35xx or SmartSens SS52x/SS928 platforms) lacks development headers and native compilation toolchains, providing a prebuilt binary enables direct command-line debugging and parameter adjustment of UVC devices (`/dev/video*`) connected to the device USB ports [README.md:40-52, 61-66]().

The binary interacts directly with kernel V4L2 drivers via system calls (`ioctl`) [v4l2-ctl:1-2](). It depends on standard system libraries available in the firmware rootfs such as `libc.so.0` and `libstdc++.so.6` [v4l2-ctl:1-2]().

### Diagram: v4l2-ctl Execution and Device Interaction
```mermaid
graph TD
    User["User/Admin"] -->|SSH Terminal| CLI["v4l2-ctl Binary"]
    CLI -->|System Call ioctl| Kernel["Linux Kernel V4L2 Subsystem"]
    Kernel -->|Driver Command| UVC["USB Webcam /dev/video0"]
    PHPWeb["PHP Web Control Panel"] -->|Exec/Shell Wrapper| PHPWrapper["v4l2ctl-ctl-with-php"]
    PHPWrapper -->|CLI Execution| CLI
```
Sources: [README.md:61-67](), [v4l2-ctl:1-2]()

---

## 2. V4L2 Subsystem Concepts and Common `ioctl` Operations
The Video4Linux2 subsystem exposes hardware peripherals (such as USB webcams and video capture dongles) as character devices under `/dev/video*`. The `v4l2-ctl` utility acts as a user-space client exercising standard V4L2 `ioctl` request codes to query and configure these devices.

### Key V4L2 Concepts
* **Capabilities (`VIDIOC_QUERYCAP`)**: Queries driver name, card description, bus info, and supported device functions (e.g., video capture, video output, streaming, audio).
* **Controls (`VIDIOC_QUERYCTRL`, `VIDIOC_G_CTRL`, `VIDIOC_S_CTRL`)**: Manages device-specific parameters such as brightness, contrast, saturation, white balance, and backlight compensation.
* **FourCC Formats (`VIDIOC_ENUM_FMT`)**: Enumerates supported pixel formats (e.g., `YUYV`, `MJPG`, `H264`) and frame resolutions.
* **Buffers (`VIDIOC_REQBUFS`, `VIDIOC_QBUF`, `VIDIOC_DQBUF`)**: Manages memory mapping (`mmap`) or user-pointer buffers for frame capture pipelines.

Sources: [README.md:61-67](), [v4l2-ctl:1-2]()

---

## 3. Querying and Adjusting USB Webcam Parameters
When a UVC-compliant USB webcam is attached to a LinkPi encoder, it registers as a video device node (typically `/dev/video0` or `/dev/video1`). The bundled `v4l2-ctl` binary allows operators to inspect capabilities, list available controls, and modify streaming parameters in real time without restarting the media backend (`/link/bin/Encoder`).

### Common Command Patterns
* **List device capabilities:**
  ```bash
  ./v4l2-ctl --all
  ```
* **List adjustable controls (brightness, contrast, focus, etc.):**
  ```bash
  ./v4l2-ctl --list-ctrls
  ```
* **Get current value of a specific control:**
  ```bash
  ./v4l2-ctl --get-ctrl=brightness
  ```
* **Set a specific parameter value:**
  ```bash
  ./v4l2-ctl --set-ctrl=brightness=128
  ```

### Diagram: UVC Parameter Adjustment Data Flow
```mermaid
graph LR
    V4L2Ctl["v4l2-ctl"] -->|ioctl VIDIOC_S_CTRL| DevNode["/dev/videoX"]
    DevNode -->|UVC Control Request| USBBus["USB Bus Controller"]
    USBBus -->|UVC Protocol Packet| PhysicalCamera["USB UVC Webcam Hardware"]
    PhysicalCamera -->|Acknowledgment| USBBus
    USBBus -->|Status Update| DevNode
```
Sources: [README.md:61-67](), [v4l2-ctl:1-2]()

---

## 4. The PHP Wrapper Project (`v4l2ctl-ctl-with-php`)
To integrate UVC webcam adjustments directly into the LinkPi embedded web management interface, community contributors utilize the `v4l2ctl-ctl-with-php` project [README.md:66](). 

### Architecture and Data Flow
1. **Web Interface Request**: The operator interacts with HTML form elements in a custom PHP page or extended control panel.
2. **PHP Execution**: The PHP script invokes the binary using PHP execution functions (`exec()` or `shell_exec()`), formatting arguments based on user input.
3. **Execution Output**: The wrapper parses stdout/stderr from `v4l2-ctl` to confirm parameter application or retrieve live telemetry values for display back in the browser UI.

### Security and Operational Considerations
* **Permissions**: The web server process (typically running under a restricted user or root within the LinkPi firmware) must have execute permissions on the `v4l2-ctl` binary and read/write access to `/dev/video*`.
* **Stability Bug**: As documented in the repository bugs, leaving UVC webcams streaming continuously for extended periods (e.g., >48h) can result in pipeline freezes due to underlying MPP/UVC synchronization issues, requiring service restarts or device reboots [README.md:22-23]().

Sources: [README.md:22-23](), [README.md:61-67](), [v4l2-ctl:1-2]()

---

# Page: Intercom and Tally Systems

# Intercom and Tally Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section details the auxiliary communication and signaling pipelines built into the Link Pi encoder firmware: the UDP port 7000 intercom protocol interfacing with the LinkPi/Qt central server, the `LinkIntercom` `LinkLib` abstraction layers, tally control integration via vMix and Sinsam APIs, and hardware-level serial tally bridges using `/dev/ttyAMA1` UART and USB-based `ttyTally` (CP210x) adapters.

Sources: [README.md:1-81]()

---

## Intercom Protocol and LinkIntercom Interfaces
The LinkPi intercom subsystem facilitates bidirectional audio communication between encoder/decoder endpoints and a central management server. Operating primarily over UDP port 7000, the intercom daemon utilizes vendor-specific `LinkLib` interfaces (specifically `LinkIntercom` modules) to capture audio frames from local audio inputs (such as analog line-in or UAC USB microphones) and transmit compressed audio packets to the LinkPi/Qt central server.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AudioInputSource"] --> B["LinkPiEncoderFirmware"]
        B --> C["LinkPiQtCentralServer"]
    end
    subgraph "CodeEntitySpace"
        D["AI/SYS_Subsystem"] --> E["LinkIntercom_LinkLib"]
        E --> F["UDP_Port_7000_Socket"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
*Diagram 1: Intercom Architecture Bridging Natural Language to Code Entities*

Sources: [README.md:1-81]()

---

## Tally Integration: vMix and Sinsam APIs
Tally signaling allows production switchers to indicate program and preview states directly on the encoder or attached monitors. The firmware supports integration with external tally providers through two distinct mechanisms: network-based vMix API polling/control and in-band video stream metadata injection.

As documented for firmware builds incorporating advanced SEI metadata, the encoder supports the **Sinsam** SEI frame synchronization protocol (`README.md:35-37`), which embeds timecode and tally state directly into the H.264/HEVC video bitstream (`README.md:35-37`). Additionally, vMix API integration allows the web control panel and background daemons to poll tally states over TCP/UDP, translating tally triggers into physical LED or serial outputs.

```mermaid
sequenceDiagram
    participant V as "vMixAPIClient"
    participant E as "EncoderDaemon"
    participant S as "SinsamSEIModule"
    participant H as "HardwareTallyGPIO"
    V->>E: "PollTallyState"
    E->>S: "InjectSEIMetadata"
    S->>H: "TriggerPhysicalTally"
```
*Diagram 2: Tally Data Flow and API Integration*

Sources: [README.md:35-37]()

---

## Hardware Bridges: `/dev/ttyAMA1` and `ttyTally` (CP210x)
For environments utilizing hardware tally lights and serial-based intercom controllers, the LinkPi platform exposes physical UART interfaces. The onboard SoC serial port `/dev/ttyAMA1` serves as a primary low-level interface for direct hardware connection, while USB-to-serial bridges using CP210x chips (`ttyTally`) provide extensible USB tally distribution.

These serial bridges translate incoming tally commands from the media backend into pin-level state changes, driving external multi-color tally lamps connected via breakout cables or custom expansion boards.

Sources: [README.md:1-81]()

---

# Page: Security Findings and Hardening

# Security Findings and Hardening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a high-level summary of the security posture of LinkPi encoder and decoder firmware, detailing the risks associated with default configurations, vendor backdoors, and call-home features, alongside recommended community mitigations. 

As noted in the repository documentation, while the media processing pipelines and user interface receive active development from the vendor, the underlying embedded Linux environment contains numerous legacy security oversights, unauthenticated management endpoints, and remote access tunnels [README.md:15-21](). Because the manufacturer has historically been unresponsive to security disclosures [README.md:15-19](), community members have established hardening procedures to secure these devices in production network environments.

---

## Default Credentials and Backdoors

LinkPi firmware ships with multiple predefined system accounts, hardcoded root passwords, and predictable authentication schemes across different hardware revisions and vendor builds. System services such as Telnet and SSH are frequently left enabled with known credentials, while auxiliary system users (`messagebus`, `avahi`, `netdev`) often have empty password hashes. At the application layer, the web control panel stores administrator credentials as MD5 hashes without salts inside configuration files, and exposes undocumented superadmin accounts alongside unauthenticated diagnostic endpoints (such as `fac.php` and open ONVIF discovery services).

```mermaid
title "Security Surface and Authentication Entities"
graph TD
    subgraph "Filesystem and Config Space"
        PJ["/link/config/passwd.json"]
        SJ["/link/config/service.json"]
    end

    subgraph "Authentication and Endpoints"
        RP["Root / Telnet Passwords"]
        EA["Empty Password Accounts"]
        FP["fac.php Unauthenticated Endpoint"]
        ONVIF["Open ONVIF Service"]
    end

    PJ -->|Contains| RP
    PJ -->|Contains| MD5["Unsalted MD5 Hashes"]
    SJ -->|Controls| Telnet["telnetd Service"]
    FP -->|Grants| Admin["Undocumented Superadmin"]
    ONVIF -->|Exposes| Streams["Unsecured Media Streams"]
```

For a comprehensive analysis of hardcoded credentials, shadow file layouts, web credential storage, and exposed diagnostic interfaces, see [Default Credentials and Backdoors](#4.1).

Sources: `README.md:15-21`

---

## Remote Access and Call-Home

To facilitate remote troubleshooting and mobile integration, LinkPi firmware includes built-in telemetry and tunneling mechanisms that automatically establish outbound connections to external infrastructure. Notably, the firmware incorporates an NGROK-based remote help tunnel and a WeChat integration feature (`wx.linkpi.cn`) that binds local device states to external reverse-proxy services. These capabilities are governed by configuration parameters within the web control panel backend, specifically the `$remote` flag and related routing scripts.

```mermaid
title "Call-Home and Tunneling Architecture"
graph LR
    subgraph "LinkPi Device"
        CP["/link/web/config.php"]
        RC["$remote Configuration Flag"]
    end

    subgraph "External Infrastructure"
        NGROK["NGrok Tunnel Server"]
        WECHAT["wx.linkpi.cn Binding Service"]
    end

    RC -->|Enables| NGROK
    CP -->|Connects| WECHAT
```

For details on how these remote access systems operate, how they are controlled via configuration variables, and instructions on disabling outbound call-home traffic, see [Remote Access and Call-Home](#4.2).

Sources: `README.md:15-21`

---

## Hardening Procedures

Securing a LinkPi encoder requires addressing vulnerabilities across both the application configuration layer and the underlying Linux operating system. Community-recommended hardening procedures involve systematically disabling unnecessary network daemons (such as Telnet and legacy remote services) via `service.json` and startup scripts, sanitizing empty password accounts in system authentication files, and securing SSH access by enforcing key-based authentication and correcting file ownership permissions.

For step-by-step remediation instructions, configuration file edits, and service toggle guides, see [Hardening Procedures](#4.3).

Sources: `README.md:15-21`

---

# Page: Default Credentials and Backdoors

# Default Credentials and Backdoors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section details the security posture, default access credentials, system user accounts, web application authentication models, and unauthenticated service exposure found across the LinkPi ENCx firmware series. It provides a technical breakdown of how administrative access is granted, how credentials are stored insecurely on the UBIFS root filesystem, and the potential attack vectors exposed by default vendor configurations.

Sources: `README.md:1-81`

---

## 1. Remote Shell Access, Root Credentials, and System Accounts
Most LinkPi devices powered by HiSilicon Hi35xx SoCs ship with fully open administrative access via Telnet and SSH. By default, the root account is enabled with predictable or empty passwords depending on the firmware build, or configured to allow passwordless/standard vendor-assigned credentials. 

An exception to this rule is found in newer or specific hardware variants such as the `TinyENC1`, which strips default remote shell access out of the box, requiring a recovery firmware or physical debugging interface to enter [README.md:57-57]().

In addition to the privileged `root` account, the embedded Linux busybox/glibc environment initializes several system-level accounts (such as `messagebus`, `avahi`, and `netdev`) to handle IPC, ZeroConf networking, and network interface management. Depending on the build configuration, these users may lack properly locked password hashes or shells, increasing the local attack surface if a secondary service is compromised.

### Diagram: Authentication and Credential Validation Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["External User / Attacker"]
        B["Web Browser Client"]
        C["Local/Remote Console"]
    end

    subgraph "Code Entity Space"
        D["/link/config/passwd.json"]
        E["/link/bin/Encoder"]
        F["/etc/init.d/rcS"]
        G["telnetd / sshd daemon"]
    end

    A -->|"Telnet / SSH Connection"| G
    G -->|"Root Authentication"| F
    B -->|"HTTP Request /login.php"| E
    E -->|"Reads MD5 Hash"| D
```
*Sources: `README.md:57-57`*

Sources: `README.md:57-57`

---

## 2. Web Control Panel Authentication and `/link/config/passwd.json`
The PHP-based web control panel handles administrative authentication via session management and credential verification against configuration files stored on the persistent UBIFS partition. 

Web interface passwords are historically stored within `/link/config/passwd.json`. Crucially, the implementation utilizes weak cryptographic practices by storing passwords either in plaintext or as unsalted MD5 hashes. Because the storage format lacks per-user cryptographic salts, any read access to the `/link/config/passwd.json` file—whether via local shell, configuration backup exposure, or an unauthenticated file inclusion/read vulnerability—allows immediate offline cracking of the administrative password.

### Diagram: Web Authentication Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Web User Input"]
    end

    subgraph "Code Entity Space"
        B["/link/web/login.php"]
        C["/link/config/passwd.json"]
        D["/link/bin/Encoder"]
    end

    A -->|"POST username & password"| B
    B -->|"Parse JSON payload"| C
    C -->|"Compare unsalted MD5 / Plaintext"| B
    B -->|"Grant Session Cookie"| D
```
*Sources: `README.md:68-81`*

Sources: `README.md:68-81`

---

## 3. Undocumented Superadmin and Unauthenticated Endpoints
The LinkPi web application exposes numerous internal testing scripts, engineering utilities, and low-level configuration interfaces that are omitted from the primary navigation menus. These endpoints bypass standard authorization middleware, creating significant security risks if the encoder is exposed to untrusted networks.

Key unauthenticated or weakly protected files located within the web root include:
* `/fac.php`: Low-level factory settings, model selection, and hardware theme adjustments [README.md:70-70]().
* `/ndireg.php`: Interface for entering commercial NDI license strings [README.md:71-71]().
* `/demo/audio.php` and `/demo/audio2.php`: Audio mixer frontends and backends for expansion boards [README.md:75-76]().
* `/demo/config.html`: Factory reset and default restoration script [README.md:77-77]().
* `/demo/netex.php`: Network diagnostic utility [README.md:79-79]().
* `/demo/timer.html`: Latency measurement helper tool [README.md:81-81]().

Additionally, ONVIF discovery and control services run unauthenticated by default on local network interfaces, allowing arbitrary device probing and stream URI discovery without credentials.

### Diagram: Network Attack Surface & Service Exposure
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["External Network"]
    end

    subgraph "Code Entity Space"
        B["nginx / PHP-FPM Service"]
        C["/link/fac.php"]
        D["/link/ndireg.php"]
        E["/link/demo/netex.php"]
        F["ONVIF Discovery Service"]
    end

    A -->|"HTTP Request"| B
    B -->|"Direct Route"| C
    B -->|"Direct Route"| D
    B -->|"Direct Route"| E
    A -->|"UDP Probe"| F
```
*Sources: `README.md:68-81`*

Sources: `README.md:68-81`, `README.md:70-81`

---

# Page: Remote Access and Call-Home

# Remote Access and Call-Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This document details the remote access, cloud binding, and vendor "call-home" mechanisms embedded within the LinkPi-ENCx firmware. It covers the NGROK-based remote support tunnel, the configuration role of the `$remote` variable, the WeChat integration via `wx.linkpi.cn`, and methods to disable these outbound connections for enhanced security.

Sources: [README.md:1-81]()

---

## The `$remote` Configuration Variable and `remote.php`
The LinkPi web control panel incorporates configuration hooks designed to facilitate remote debugging and vendor technical support. Within the low-level factory settings interface (`fac.php`), auxiliary scripts such as `remote.php`, `oled.php`, and `themes.php` are loaded to manage device connectivity states [README.md:70-71](). 

The `$remote` variable acts as a master feature flag or parameter set within the PHP configuration scope (`config.php`), determining whether external administrative tunnels or telemetry sync routines are permitted to initialize upon system boot or user request.

```mermaid
graph TD
    subcode["PHP Control Panel Scope"]
        ConfigPHP["config.php ($remote)"] --> FacPHP["fac.php"]
        FacPHP --> RemotePHP["remote.php"]
        FacPHP --> OledPHP["oled.php"]
    end
    RemotePHP --> NgrokBinary["NGROK Tunnel Daemon"]
    
    classDef default fill:none,stroke:none;
```
*Figure 1: Control panel script invocation flow for remote management.*

Sources: [README.md:70-71]()

---

## NGROK-Based Remote Help Tunnel
LinkPi firmware includes tooling to establish outbound NGROK tunnels. This functionality allows developers or support technicians to bypass network address translation (NAT) and firewall restrictions on the local network, providing direct remote HTTP/SSH access to the encoder via external relay servers.

When invoked via `remote.php`, the encoder initiates a background outbound connection to a pre-configured NGROK endpoint. This behavior constitutes an unprompted external connection if triggered automatically or left active, opening a persistent socket that exposes device management interfaces to the wider internet.

Sources: [README.md:70-71]()

---

## WeChat Binding and Reverse Proxy (`wx.linkpi.cn`)
In addition to direct tunneling, the firmware contains integrations for Chinese cloud services, notably WeChat binding via endpoints such as `wxfunc.php`. 

- **Binding Workflow**: The encoder links its local hardware identifier or serial number to a WeChat account through `wx.linkpi.cn`.
- **Reverse Proxy**: Once bound, the cloud service maintains a reverse-proxy channel, allowing users to monitor and control their encoder from mobile WeChat mini-programs without configuring port forwarding on their home or corporate routers.
- **Call-Home Behavior**: The device periodically reaches out to `wx.linkpi.cn` to maintain registration state and check for pending control commands.

```mermaid
sequenceDiagram
    participant Encoder as Encoder (/link/web)
    participant WxFunc as wxfunc.php
    participant Cloud as wx.linkpi.cn
    
    Encoder->>WxFunc: "Initialize registration token"
    WxFunc->>Cloud: "HTTPS POST bind request"
    Cloud--is-->WxFunc: "Return binding QR/status"
    Note over Encoder,Cloud: "Persistent reverse-proxy tunnel established"
```
*Sequence 1: WeChat cloud binding and proxy registration flow.*

Sources: [README.md:70-71]()

---

## Disabling Remote Access and Call-Home Features
Because these mechanisms present potential security and privacy risks—especially given the lack of authentication hardening on internal PHP endpoints—operators may wish to neutralize them. Recommended hardening steps include:

1. **Modifying `$remote`**: Setting the `$remote` configuration flag to `false` or zero within configuration files to prevent `remote.php` from executing.
2. **Endpoint Removal**: Removing or renaming `remote.php`, `wxfunc.php`, and unused factory scripts from the web root directory (`/link/web/`).
3. **Network Level Blocking**: Blocking outbound traffic from the encoder IP address to known vendor domains (`wx.linkpi.cn`) and common NGROK ports via firewall rules.

Sources: [README.md:70-71]()

---

# Page: Hardening Procedures

# Hardening Procedures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This document outlines technical hardening steps for Link Pi ENCx devices running the vendor embedded Linux firmware stack. Because the underlying Linux system often lacks rigorous out-of-the-box security controls—such as enabled `telnetd`, open service ports, and weakly configured user accounts—manual intervention is required to secure the device against unauthorized access [README.md:18-20](). 

---

## 1. Service Reduction: Disabling `telnetd` and Daemons
The firmware initialization sequence spawns various network services and background daemons. System configuration flags in JSON stores and startup scripts control these daemons. To reduce the attack surface, unauthenticated or insecure services like `telnetd`, remote helper tunnels, and unused control protocols must be disabled.

The primary configuration touchpoints are:
* `/link/config/service.json`: Manages high-level feature toggles and background helper services.
* `/etc/init.d/rcS`: The master system initialization script that mounts filesystems, starts network interfaces, and launches system daemons.

```mermaid
graph TD
    subgraph "Initialization Space"
        A["/etc/init.d/rcS"] -->|Reads| B["/link/config/service.json"]
        A -->|Launches| C["telnetd"]
        A -->|Launches| D["dropbear"]
        A -->|Launches| E["Encoder Backend"]
    end
    subgraph "Hardening Action"
        F["Modify service.json"] -->|Disable Daemons| C
        G|Edit rcS| -->|Comment out telnetd| C
    end
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
```
*Sources: [README.md:18-21]()*

---

## 2. Authentication and Password Hash Hardening
LinkPi firmware relies on a dual-layer authentication model: a web control panel configuration (`/link/config/passwd.json`) and system-level user accounts (`/etc/passwd` and `/etc/shadow`). 

### Web Passwords and JSON Stores
The web frontend stores credentials and administrative hashes. In older or default builds, empty password hashes or predictable MD5-unsalted structures present severe risks. Hardening requires replacing empty or default hashes with strong, salted cryptographic hashes or restricting web interface visibility.

### System Accounts
System accounts (such as `root`, `messagebus`, `avahi`, and `netdev`) must be audited. Accounts lacking a valid password hash (empty fields) can sometimes permit unauthorized local or network service exploitation. 

```mermaid
graph TD
    subgraph "Authentication Subsystem"
        H["/link/config/passwd.json"] -->|Web UI Auth| I["PHP Backend Check"]
        J["/etc/shadow"] -->|System Auth| K["Dropbear SSH / Shell"]
    end
    subgraph "Remediation"
        L["Set Strong Password Hashes"] --> J
        M["Audit Empty Hashes"] --> H
    end

    style H fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
```
*Sources: [README.md:18-20]()*

---

## 3. Enforcing Key-Based SSH Login and File Permissions
By default, embedded dropbear SSH implementations may permit password authentication or suffer from misconfigured home directory permissions. To secure SSH access using cryptographic keys, file permissions on the target directory structure must be strictly enforced.

If permissions on `~/.ssh` or `authorized_keys` are overly permissive (e.g., group-writable or world-readable), the SSH daemon rejects key-based authentication.

### Remediation Steps via Shell
1. Ensure the target user's `.ssh` directory exists with strict permissions (`700`):
   ```bash
   chmod 700 /root/.ssh
   ```
2. Set strict permissions (`600`) on the authorized keys file:
   ```bash
   chmod 600 /root/.ssh/authorized_keys
   ```
3. Correct ownership to ensure the files belong to the execution user (`root`):
   ```bash
   chown -R root:root /root/.ssh
   ```

```mermaid
graph TD
    subgraph "Filesystem Permission Space"
        N["/root/.ssh"] -->|Must be 700| O["Directory Check"]
        P["/root/.ssh/authorized_keys"] -->|Must be 600| Q["Key File Check"]
        R["root:root"] -->|Ownership Validation| N
    end
    subgraph "SSH Daemon Enforcement"
        S["dropbear"] -->|Validates Permissions| O
        S -->|Validates Permissions| Q
        S -->|Allows Access| T["Secure SSH Session"]
    end

    style N fill:none,stroke:#000,stroke-width:1px
    style P fill:none,stroke:#000,stroke-width:1px
    style S fill:none,stroke:#000,stroke-width:1px
```
*Sources: [README.md:18-20]()*

---

# Page: Maintenance, Customization and Release History

# Maintenance, Customization and Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides operational guidance for managing, updating, and tailoring LinkPi ENCx devices, along with an overview of the firmware history. As a parent page, it summarizes core maintenance procedures and links to dedicated child pages for deep technical details.

---

## 5.1. Firmware Flashing and Recovery

Maintaining and recovering LinkPi devices involves understanding the distinction between daily upgrade packages and low-level recovery images. Upgrade packages are typically distributed as tar archives processed through the web interface, whereas full flash images are used when the device is bricked or recovering from a corrupted UBIFS root filesystem. 

If a device becomes unresponsive, the physical `DEF` button procedure via a USB pendrive allows recovery back to a known state. Post-recovery or after a factory reset, the device defaults to IP address `192.168.1.217` [README.md:70](). Model selection and low-level feature flags are subsequently configured through internal control panels such as `fac.php` [README.md:70]().

For details, see [Firmware Flashing and Recovery](#5.1).

**Sources:**
- `README.md:68-70`

---

## 5.2. Customizations and Third-Party Tools

Users can customize the operating environment by modifying internal assets and running statically compiled binaries. Visual elements like the no-signal placeholder can be altered by replacing `/link/config/nosignal.yuv` with a custom-encoded YUV slate. Advanced audio capabilities such as 96 kHz audio sampling rates and OPUS codec support can be enabled [README.md:33-34](), and OLED boot logos can be converted using community tools [README.md:63]().

Additionally, because the embedded Linux userland lacks a full package manager, administrators rely on statically compiled `armhf` binaries such as `ffmpeg` [README.md:64]() and `v4l2-ctl` [README.md:65]() to interact with hardware streams and peripherals directly from the shell.

For details, see [Customizations and Third-Party Tools](#5.2).

### Diagram: Customization and Peripheral Interaction Pipeline

```mermaid
graph TD
    UserSpace["User-Space ARMHF Binaries"] -->|Executes| FFMPEG["ffmpeg Static Binary\n[README.md:64]"]
    UserSpace -->|Executes| V4L2CTL["v4l2-ctl Static Binary\n[README.md:65]"]
    ConfigDir["/link/config/"] -->|Supplies Slate| NoSignal["nosignal.yuv\n[README.md:33]"]
    ConfigDir -->|Toggles Flags| AudioOPUS["96kHz & OPUS Config\n[README.md:33-34]"]
    V4L2CTL -->|Controls| UVC["UVC Camera /dev/video*"]
    FFMPEG -->|Encodes/Muxes| MPP["HiSilicon MPP Subsystem"]
```
*Diagram 1: Bridging natural-language customization actions to code entities and configuration paths.*

**Sources:**
- `README.md:33-36`, `README.md:62-66`

---

## 5.3. Firmware Changelog

The firmware history spans numerous iterative releases, tracking from early `update_2021xxxx` builds up to modern 5.x releases. These updates introduced critical features, including native SRT listener support (SLS), expanded USB audio support [README.md:28](), and in-band SEI timestamp metadata [README.md:35](). 

Reviewing the chronological changelog helps operators identify when specific vendor features or bug fixes were integrated into the shared firmware stack.

For details, see [Firmware Changelog](#5.3).

### Diagram: Firmware Evolution and Versioning Space

```mermaid
graph LR
    EarlyBuild["update_2021xxxx\n[README.md:30]"] -->|Introduces SRT SLS| MidBuild["update_2023xxxx\n[README.md:35]"]
    MidBuild -->|Adds SEI Timestamps| ModernBuild["Firmware 5.x Series\n[README.md:28]"]
    ModernBuild -->|Adds USB Audio & OPUS| StableTarget["Production Device State"]
```
*Diagram 2: Mapping firmware progression milestones against internal build versioning identifiers.*

**Sources:**
- `README.md:28-36`

---

# Page: Firmware Flashing and Recovery

# Firmware Flashing and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This page details the firmware maintenance, flashing mechanics, and recovery procedures for LinkPi encoder and decoder hardware platforms (F3520D, Hi35xx, and SmartSens SS52x/SS928 series). It contrasts standard web-based `.tar` upgrade packages with full flash images, outlines the physical USB pendrive and `DEF` (default/reset) button recovery sequence, documents the post-flash default networking configuration (`192.168.1.217`), and explains low-level hardware model selection via `fac.php`.

---

## Tar Upgrade Packages vs. Full Flash Images

Firmware updates and maintenance procedures on LinkPi devices are split into two distinct operational methods depending on the current state of the filesystem and bootloader integrity:

1. **Tar Upgrade Packages (`.tar`)**:
   * **Scope**: Applied via the standard web management interface or administrative shell. These packages typically contain updated application binaries (`/link/bin/Encoder`), web assets (`/link/web/`), and auxiliary scripts.
   * **Mechanism**: Unpacked directly onto the read-write UBIFS root filesystem (`ubi0:ubifs`). This method preserves persistent configuration files stored under `/link/config/` (such as `service.json` and `passwd.json`).
   * **Risk**: If the underlying kernel, bootloader, or partition table requires changes, or if the filesystem is completely corrupted, a `.tar` package cannot be applied.

2. **Full Flash Images**:
   * **Scope**: Low-level binary images containing the bootloader (U-Boot), Linux kernel, and complete UBIFS root filesystem partition layouts.
   * **Mechanism**: Flashed via hardware debugging interfaces (UART serial console) or an automated USB recovery script executed during the bootloader initialization phase.
   * **Risk**: Overwrites all persistent configurations, requiring post-flash re-initialization of device parameters, network settings, and hardware model selection.

Sources: `[README.md:1-81]()`

---

## USB Pendrive DEF-Button Recovery Procedure

When a device fails to boot due to a corrupted root filesystem or misconfigured kernel parameters, the emergency USB recovery mechanism can be triggered using a physical USB pendrive and the `DEF` (factory default) button.

### Recovery Execution Flow

```mermaid
graph TD
    PowerOn["Power On / Reboot Device"] --> ReadBoot["U-Boot Initializes USB Controller"]
    ReadBoot --> CheckUSB["Scan USB Pendrive for Recovery Files"]
    CheckUSB --> CheckButton{"DEF Button Held Down?"}
    CheckButton -- "Yes" --> ExecScript["Execute Recovery Script / Flash UBIFS"]
    CheckButton -- "No" --> BootNormal["Boot Normal Linux Kernel"]
    ExecScript --> WriteFlash["Write Image to ubi0:ubifs"]
    WriteFlash --> RebootSystem["Reboot Device"]
```
Sources: `[README.md:1-81]()`

---

## Post-Flash Network Defaults and Model Configuration (`fac.php`)

Following a full flash recovery or factory reset, the device resets its network and hardware bindings to safe default states.

### Network Defaults
* **Default IP Address**: `192.168.1.217`
* **Subnet Mask**: `255.255.255.0`
* **Access Protocol**: HTTP (web control panel) and SSH/Telnet services where enabled by the base image.

### Hardware Model Selection via `fac.php`
Because a single shared firmware image supports multiple hardware platforms (MINI, ENC1, ENC2, ENC5, ENCSH, and various SS52x/SS928 variants), the specific hardware profile, pin mappings, and available encoding channels must be configured after flashing. This is performed using the hidden factory endpoint `fac.php` (`[README.md:70-70]()`).

### Factory Configuration and Model Selection Flow

```mermaid
graph TD
    ClientBrowser["Web Browser Client"] --> RequestFac["HTTP GET /fac.php"]
    RequestFac --> ServerPHP["PHP Backend fac.php"]
    ServerPHP --> ReadConfig["Read /link/fac/DEF & config files"]
    ReadConfig --> SetModel["Select Encoder Model Family (ENC1, ENC2, SS524, etc.)"]
    SetModel --> WriteNv["Commit Hardware Profile to Persistent Storage"]
    WriteNv --> ReloadServices["Restart /link/bin/Encoder & MPP Subsystems"]
```
Sources: `[README.md:1-81]()`

---

# Page: Customizations and Third-Party Tools

# Customizations and Third-Party Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [v4l2-ctl](v4l2-ctl)

</details>



This section details operational customizations and the execution of third-party tools on LinkPi ENCx devices. Topics include replacing the default no-signal video slate (`nosignal.yuv`), enabling high-sample-rate audio (up to 96 kHz) and the OPUS codec, converting and flashing OLED boot logos, and deploying statically compiled `armhf` binaries such as `ffmpeg` and `v4l2-ctl`.

Sources: `[README.md:1-81]()`, `[v4l2-ctl:1-2]()`

---

## 1. Replacing the No-Signal Slate (`nosignal.yuv`)

When an encoder loses its active video input source (HDMI, VGA, or USB), the HiSilicon MPP video capture subsystem falls back to displaying a static fallback image stored on the UBIFS root filesystem at `/link/config/nosignal.yuv`.

### Implementation and Format
* **Path**: `/link/config/nosignal.yuv`
* **Pixel Format**: Raw uncompressed YUV420sp (semi-planar NV12 format, where Y plane is followed by interleaved UV plane).
* **Resolution**: Must precisely match the configured encoding canvas resolution (e.g., `1920x1080` or `1280x720`) to prevent memory out-of-bounds errors or visual corruption in the `Encoder` process [README.md:1-81]().

### Customization Procedure
1. Prepare a still image using desktop tools (e.g., `ffmpeg`) and convert it to raw NV12 format:
   ```bash
   ffmpeg -i input.png -f rawvideo -pix_fmt nv12 -s 1920x1080 nosignal.yuv
   ```
2. Upload the file to the encoder via SCP or an administrative script, overwriting `[README.md:1-81]()`'s reference path `/link/config/nosignal.yuv`.
3. Restart the media backend service (`/link/bin/Encoder`) or reboot the device to reload the new fallback buffer into the MPP video processing subsystem (VPSS).

```mermaid
graph TD
    A["ImageInputFile"] -->|"ffmpeg"| B["RawNV12Stream"]
    B -->|"SCP"| C["LinkPiENCxDevice"]
    C -->|"FileOverwrite"| D["/link/config/nosignal.yuv"]
    D -->|"ReadAtRuntime"| E["Encoder"]
    E -->|"MPP_VPSS"| F["FallbackVideoOutput"]

    classDef default fill:#none,stroke:#000,stroke-width:1px;
```
*Sources: `[README.md:1-81]()`*

---

## 2. Enabling 96 kHz Audio and OPUS Codec

While default firmware profiles target standard AAC-LC audio at 44.1 kHz or 48 kHz, the underlying LinkLib SDK and hardware audio components support extended sampling rates and alternative software codecs [README.md:1-81]().

### Audio Sampling Rate Configuration
* **Default State**: Locked or restricted to 48 kHz in standard web UI control profiles.
* **Customization**: Audio sampling rates up to 96 kHz can be enabled by manually editing the PHP configuration endpoints or backend array profiles that interface with the audio input (AI) and audio encoder modules [README.md:1-81]().
* **Considerations**: Ensure that connected external UAC (USB Audio Class) devices or analog audio input boards (such as the AB33EP expansion board via `/link/web/demo/audio.php`) support 96 kHz capture to prevent clock drift or buffer underruns [README.md:1-81]().

### OPUS Audio Codec Support
* **Implementation**: OPUS is supported via software encoding pipelines within the embedded Linux userspace [README.md:1-81]().
* **Enabling**: Historically disabled by default in early firmware builds, modern 5.x releases expose or permit OPUS stream configurations through direct configuration modifications [README.md:1-81]().

Sources: `[README.md:1-81]()`

---

## 3. OLED Boot Logo Conversion

Many LinkPi encoder models feature a small front-panel OLED display used to show IP addresses, stream status, and custom boot animations [README.md:1-81]().

### Conversion Workflow
Because the hardware expects specific monochrome or indexed bitmap structures for the display controller, community utilities are utilized to process graphic assets:
* **Tooling**: `LinkPi-oled-logo-converter` (`https://github.com/YveIce/LinkPi-oled-logo-converter`) [README.md:1-81]().
* **Process**:
  1. Provide a source PNG or JPEG logo.
  2. Run the converter to scale and dither the image into the target byte array format required by the OLED initialization scripts.
  3. Push the resulting payload into the device's OLED configuration directory (referenced by internal scripts such as `oled.php`) [README.md:1-81]().

```mermaid
graph TD
    A["SourceGraphicPNG"] -->|"LinkPi-oled-logo-converter"| B["OLEDByteArray"]
    B -->|"Upload"| C["LinkPiENCxDevice"]
    C -->|"oled.php"| D["OLEDDisplayHardware"]

    classDef default fill:#none,stroke:#000,stroke-width:1px;
```
*Sources: `[README.md:1-81]()`*

---

## 4. Running Static `armhf` Binaries (`ffmpeg` and `v4l2-ctl`)

The embedded UBIFS environment provides a standard `uClibc` / `glibc` userspace runtime capable of executing statically linked ARM hard-float (`armhf`) binaries without requiring custom cross-compilation toolchains [README.md:1-81](), `[v4l2-ctl:1-2]().`

### Static `ffmpeg`
* **Source**: John Van Sickle's static `armhf` builds (`https://johnvansickle.com/ffmpeg/`) [README.md:1-81]().
* **Usage**: Uploading the static binary into `/link/bin/` or `/tmp/` allows local stream multiplexing, file recording, or transcoding tests independent of the primary `/link/bin/Encoder` process [README.md:1-81]().

### Static `v4l2-ctl` and USB Webcams
* **Source**: Bundled repository binary (`v4l2-ctl`) and community sources (`https://github.com/9crk/v4l2-ctl`) [README.md:1-81](), `[v4l2-ctl:1-2]()`.
* **Binary Structure**: The provided `v4l2-ctl` binary dynamically links against core system libraries like `libuClibc.so.0`, `librt.so.0`, and `libstdc++.so.6` while resolving V4L2 kernel ioctls [v4l2-ctl:1-2]().
* **Webcam Management**: Interacts with Video4Linux2 device nodes (`/dev/video*`) to query capabilities, FourCC pixel formats, streaming buffers, and camera controls (brightness, contrast, focus) [README.md:1-81](), `[v4l2-ctl:1-2]()`.
* **PHP Wrapper Integration**: Projects like `v4l2ctl-ctl-with-php` (`https://github.com/wilwad/v4l2-ctl-with-php`) bridge web control panels with the command-line utility, permitting remote adjustment of USB webcam parameters directly from the browser UI [README.md:1-81]().

```mermaid
graph TD
    A["BrowserUI"] -->|"HTTPRequest"| B["PHPWrapper_v4l2ctl-ctl-with-php"]
    B -->|"Exec"| C["v4l2-ctl_StaticBinary"]
    C -->|"VIDIOC_QUERYCAP / VIDIOC_S_CTRL"| D["LinuxKernelV4l2Subsystem"]
    D -->|"Ioctl"| E["USBCameraDevice_--/dev/videoX"]

    classDef default fill:#none,stroke:#000,stroke-width:1px;
```
*Sources: `[README.md:1-81](), [v4l2-ctl:1-2]()`*

---

# Page: Firmware Changelog

# Firmware Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the historical evolution of the LinkPi ENCx firmware builds, tracing updates from the early 2021 initial releases (`update_2021xxxx`) through the modern 5.x series. It highlights key version milestones, the introduction of undocumented features, UI revamps, and the deprecation or removal of engineering leftovers.

Sources: [README.md:1-38]()

---

## Early 2021 Builds (`update_2021xxxx`)

The initial documentation and reverse-engineering baseline began in early 2021 alongside the adoption of the F3520D hardware platform [README.md:1-2](). Early builds established the shared firmware architecture across ENC-Tiny, ENC1, ENC1V2, ENC2, ENC5, ENC9, and ENCSH models [README.md:4]().

Key milestones in this era include:
* **Initial Codebase Baseline**: Early `update_2021xxxx` tarball updates established the UBIFS root layout and the `/link/bin/Encoder` backend framework.
* **Engineering Leftover Cleanup**: Build `update_20210123` removed redundant or untranslated engineering pages such as `/link/web/demo/netex - 拷贝.php` [README.md:80]().
* **Undocumented RTMP Relay**: The internal RTMP server was discovered to accept arbitrary connections via `rtmp://enc1_ip/live` with custom playpaths (excluding reserved `stream*` and `sub*` keys) [README.md:29]().

```mermaid
graph TD
    subcode["Firmware Evolution"]
        B2021["update_2021xxxx Baseline"] --> B2021Jan["update_20210123 Cleanup"]
        B2021Jan --> B2021Sep["update_20210927 SLS Introduction"]
    end

    Sources: [README.md:1-32]()
```

Sources: [README.md:1-4](), [README.md:29-32](), [README.md:80]()

---

## Late 2021 Builds (`update_20210927`)

Build `update_20210927` introduced significant streaming enhancements, most notably the integration of a local SRT Live Server (SLS) running in listener mode [README.md:30]().

* **SRT Live Server (SLS) Integration**: Added support for incoming and outgoing SRT streams using specific `streamid` syntax [README.md:30](). 
  * Push semantic: `srt://enc1_ip:8080?streamid=push/live/XYZ` [README.md:30]()
  * Pull semantic: `srt://enc1_ip:8080?streamid=pull/live/XYZ` [README.md:30]()
* **SLS Limitations**: Documented constraints included the built-in parser overwriting MPEG-TS video headers with H.264 metadata (causing playback issues with HEVC streams) and a lack of native encryption support [README.md:32]().

```mermaid
graph TD
    subcode["SRT Routing in update_20210927"]
        Encoder["Encoder Core"] --> SLS["SLS Listener Port 8080"]
        SLS --> Push["srt://ip:8080?streamid=push/live/XYZ"]
        SLS --> Pull["srt://ip:8080?streamid=pull/live/XYZ"]
    end

    Sources: [README.md:30-32]()
```

Sources: [README.md:30-32]()

---

## 2023 Firmware Updates (`20231031`)

The `20231031` build introduced advanced in-band metadata features targeting professional synchronization and timestamping workflows [README.md:35]().

* **SEI In-Band Metadata**: Added support for embedding timestamp information into H.264/HEVC SEI video stream metadata [README.md:35](). 
* **Sinsam and Normal Modes**: The web UI exposed options for `sinsam` frame synchronization specifications alongside regular GOP-level timecodes [README.md:35]().
* **Audio Sampling Enhancements**: Confirmed capability for audio sampling rates up to 96 kHz (though requiring manual PHP configuration adjustments) [README.md:33]().

```mermaid
graph TD
    subcode["Metadata Pipeline in 20231031"]
        MPP["HiSilicon MPP VENC"] --> SEI["SEI Metadata Injector"]
        SEI --> Sinsam["sinsam Spec V1.0"]
        SEI --> Normal["GOP Timecodes"]
    end

    Sources: [README.md:33-35]()
```

Sources: [README.md:33-35]()

---

## Modern 5.x Firmware Series

The 5.x firmware era brought major frontend UI revamps, cleaning up legacy unlinked endpoints and formalizing support for hardware peripherals that were previously experimental [README.md:28]().

* **Official USB Audio Class (UAC) Support**: Transitioned USB microphone and UAC audio-only streaming from an undocumented workaround to an officially supported feature in version `5.1.0` [README.md:28]().
* **UI Revamp and Endpoint Deprecation**: The web control panel underwent significant cleanup, removing several legacy engineering test pages and consolidating model selection workflows into `/link/web/fac.php` [README.md:68-70]().
* **Expanded SoC Support**: Added support for newer hardware variants including the SS524, SS528, SS626, and SS928 platforms [README.md:48-51]().

```mermaid
graph TD
    subcode["Modern 5.x Firmware Architecture"]
        UI5["PHP Web UI 5.x"] --> Fac["fac.php Model Config"]
        UI5 --> UAC["Official UAC Audio Pipeline"]
        UI5 --> Core["/link/bin/Encoder Backend"]
    end

    Sources: [README.md:28](), [README.md:48-51](), [README.md:68-70]()
```

Sources: [README.md:28](), [README.md:48-51](), [README.md:68-70]()

---

## Firmware Build Feature Summary Table

| Firmware Build / Era | Key Additions / Features | Deprecations / Removals |
| :--- | :--- | :--- |
| **`update_20210123`** | Initial platform normalization on F3520D | Removed redundant `demo/netex - 拷贝.php` [README.md:80]() |
| **`update_20210927`** | Local SRT Live Server (SLS) listener mode [README.md:30]() | — |
| **`20231031`** | SEI in-band metadata timestamping (`sinsam` / normal) [README.md:35]() | — |
| **`5.1.0+`** | Official USB Audio Class (UAC) support [README.md:28](), UI revamp | Removal of legacy unlinked test endpoints [README.md:68-70]() |

Sources: [README.md:28](), [README.md:30](), [README.md:35](), [README.md:68-80]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [v4l2-ctl](v4l2-ctl)

</details>



## Purpose and Scope
This section provides technical definitions for domain-specific terms, hardware platforms, SDK subsystems, configuration files, and utility tools referenced across the LinkPi-ENCx codebase and documentation. Each entry includes relevant file paths and implementation pointers.

---

## 1. Core SDKs and Hardware Abstraction

### LinkLib
The proprietary vendor SDK wrapper library used by the main encoder backend process (`/link/bin/Encoder`) to interface with underlying hardware components and media pipelines. It coordinates streaming, encoding parameters, and device controls.
* **Sources:** [README.md:29-37]()

### HiSilicon Hi35xx & SS524/SS528/SS928
Hardware processor families powering the Link Pi encoder/decoder lineup. Older units utilize HiSilicon Hi35xx chips (e.g., `Hi3520DV400` in ENC1, `Hi3531DV100` in ENC2/5/9), while newer revisions incorporate SmartSens SoCs (`SS524V100`, `SS528V100`, and `SS928V100` for Pro models).
* **Sources:** [README.md:40-51]()

### MPP (Media Process Platform)
HiSilicon's standard software architecture and SDK component for media processing. It exposes modular device drivers and user-space libraries for video input, encoding, decoding, and display management.
* **Sources:** [README.md:29-37]()

### VI / VPSS / VENC / VDEC / VO / AI
Key functional sub-blocks within the HiSilicon MPP architecture:
* `VI` (Video Input): Captures raw video from sensors or HDMI input interfaces.
* `VPSS` (Video Processing SubSystem): Handles scaling, cropping, noise reduction, and frame rate control.
* `VENC` (Video Encoder): Hardware-accelerated H.264/HEVC encoding engine.
* `VDEC` (Video Decoder): Hardware-accelerated decoding block (primarily on decoder models like DEC2).
* `VO` (Video Output): Drives physical display interfaces (VGA, HDMI).
* `AI` (Audio Input): Captures audio from analog line-ins or digital interfaces.
* **Sources:** [README.md:29-37]()

### F3520D
The core mainboard architecture based on the Hi3520D SoC, serving as the foundational hardware reference design for units such as the ENC1 and TBS 2603SE.
* **Sources:** [README.md:2-7]()

### /proc/umap
A virtual filesystem exposed by HiSilicon kernel modules containing status, debugging, and configuration registers for individual MPP modules (e.g., `vi`, `vpss`, `venc`, `sys`).
* **Sources:** [README.md:29-37]()

### logmpp
A kernel-space logging interface and character device (`/dev/logmpp`) used by the MPP driver stack to emit debug messages and runtime warnings to user-space monitoring tools.
* **Sources:** [README.md:29-37]()

```mermaid
graph TD
    A["LinkLib"] --> B["MPP Subsystem"]
    B --> C["VI"]
    B --> D["VPSS"]
    B --> E["VENC"]
    B --> F["VO"]
    B --> G["AI"]
    C --> H["/proc/umap"]
    E --> H
    B --> I["/dev/logmpp"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [README.md:29-37]()*

---

## 2. Streaming Protocols and Peripherals

### SLS (SRT Live Server)
The built-in lightweight SRT streaming server running on the encoder (default port 8080), operating in listener mode to accept publisher pushes and distribute playback streams.
* **Sources:** [README.md:30-32]()

### SRT streamid
A structured connection string parameter utilized by SLS to route streams. Suffix semantics rely on `push/live/XYZ` for publishing encoding feeds and `pull/live/XYZ` for client consumption.
* **Sources:** [README.md:30-32]()

### SEI / Sinsam timestamps
Supplemental Enhancement Information embedded directly into the H.264/HEVC bitstream. "Sinsam" refers to a vendor-specific frame synchronization spec used for in-band metadata transport.
* **Sources:** [README.md:35-37]()

### S12M-1 (SMPTE 12M-1)
Standardized timecode metadata format embedded into video bitstreams (via LD_PRELOAD hooks or custom SEI payload insertion) to ensure precise frame-accurate synchronization across production workflows.
* **Sources:** [README.md:37]()

### ONVIF
Open Network Video Interface Forum protocol implementation running on the device, allowing standard IP camera discovery, control, and stream pulling integration.
* **Sources:** [README.md:41-43]()

### UAC / UVC
* `UVC` (USB Video Class): Protocol support enabling plug-and-play USB webcams as video capture sources.
* `UAC` (USB Audio Class): Protocol support allowing USB microphones or audio capture devices to stream audio into the encoder pipeline.
* **Sources:** [README.md:28]()

```mermaid
graph TD
    A["USB Webcam/Mic"] --> B["UVC / UAC Drivers"]
    B --> C["VI / AI Pipeline"]
    C --> D["LinkLib / VENC"]
    D --> E["SLS Server"]
    E --> F["SRT streamid push/pull"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [README.md:28-32]*

---

## 3. Control Panel, Configuration, and Low-Level Utilities

### fac.php
A low-level factory configuration and maintenance PHP script located in the web root, used for model selection, system tuning, and resetting hardware-specific themes or remote helper parameters.
* **Sources:** [README.md:70]()

### service.json
System configuration file determining which background daemons, network services, and helper modules are enabled or disabled upon system initialization.
* **Sources:** [README.md]()

### passwd.json
JSON-formatted credential storage file located in `/link/config/passwd.json`, containing web administration password hashes.
* **Sources:** [README.md]()

### nosignal.yuv
Static raw YUV video graphic file used by the video pipeline as a fallback slate/test pattern when video input sources are disconnected or lost.
* **Sources:** [README.md]()

### LinkJS
Development mode and RPC service interface present on newer SmartSens-based hardware revisions (`SS524`/`SS528`/`SS928`), facilitating advanced remote management and script execution.
* **Sources:** [README.md]()

### NGROK remote help
An integrated remote tunneling mechanism controlled via the `$remote` configuration parameter, enabling external vendor support access through automated reverse proxies.
* **Sources:** [README.md]()

### UBIFS
Unsorted Block Image File System; the primary flash filesystem format used across LinkPi embedded Linux partitions to store the root filesystem (`rootfs`) reliably over raw NAND/NOR flash memory.
* **Sources:** [README.md]()

### ttyTally
USB-to-UART bridge integration (often utilizing CP210x chips) connected via serial ports (`/dev/ttyAMA1` or USB serial nodes) to drive hardware tally lights based on external switcher APIs (e.g., vMix or Sinsam).
* **Sources:** [README.md]()

### v4l2-ctl
A statically compiled armhf binary utility included in the repository for querying and modifying Video4Linux2 device parameters, controls, and streaming formats directly from the command line.
* **Sources:** [README.md:65](), [v4l2-ctl:1-2]/[v4l2-ctl:2641-2642]()

### FourCC
Four-Character Code identifiers (e.g., `YUYV`, `H264`, `MJPG`) used in V4L2 subsystems to specify distinct video compression formats and pixel layouts.
* **Sources:** [v4l2-ctl:1-2642]()

### VIDIOC_* ioctls
Video4Linux2 control request macros (such as `VIDIOC_QUERYCAP`, `VIDIOC_S_FMT`, `VIDIOC_STREAMON`) invoked via the `ioctl` system call to communicate directly with kernel video drivers.
* **Sources:** [v4l2-ctl:1-2642]()

```mermaid
graph TD
    A["Web UI / fac.php"] --> B["/link/config/passwd.json"]
    A --> C["/link/config/service.json"]
    D["Video Pipeline"] --> E["/link/config/nosignal.yuv"]
    F["v4l2-ctl binary"] --> G["VIDIOC_* ioctls"]
    G --> H["FourCC Formats"]
    H --> I["UVC Camera Device"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [README.md:65, 70](), [v4l2-ctl:1-2642]()*