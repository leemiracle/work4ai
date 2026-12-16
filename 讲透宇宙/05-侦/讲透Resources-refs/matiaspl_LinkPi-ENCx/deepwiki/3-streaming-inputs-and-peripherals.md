<!-- source: DeepWiki mcp.deepwiki.com · repo matiaspl/LinkPi-ENCx · page 3 Streaming, Inputs and Peripherals · fetched 2026-11-16 -->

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

