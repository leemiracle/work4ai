<!-- source: DeepWiki mcp.deepwiki.com · repo matiaspl/LinkPi-ENCx · page 6 Glossary · fetched 2026-11-16 -->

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