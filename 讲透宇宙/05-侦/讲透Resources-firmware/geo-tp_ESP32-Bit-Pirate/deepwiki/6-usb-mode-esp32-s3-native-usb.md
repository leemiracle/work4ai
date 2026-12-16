<!-- source: DeepWiki mcp.deepwiki.com · repo geo-tp/ESP32-Bit-Pirate · page 6 USB Mode (ESP32-S3 Native USB) · fetched 2026-11-16 -->

# USB Mode (ESP32-S3 Native USB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controllers/UsbS3Controller.cpp](src/Controllers/UsbS3Controller.cpp)
- [src/Services/UsbS3Service.cpp](src/Services/UsbS3Service.cpp)
- [src/Services/UsbS3Service.h](src/Services/UsbS3Service.h)
- [src/Shells/UsbAdapterShell.cpp](src/Shells/UsbAdapterShell.cpp)
- [src/Shells/UsbAdapterShell.h](src/Shells/UsbAdapterShell.h)

</details>



The ESP32-S3 features a native USB OTG peripheral that the ESP32 Bit Pirate leverages to provide advanced device emulation and hardware adapter capabilities. This module is managed by the `UsbS3Controller` [src/Controllers/UsbS3Controller.cpp:6-25](), which coordinates between user commands and the underlying `UsbS3Service` [src/Services/UsbS3Service.cpp:22-23]().

The USB subsystem operates in two primary modes:
1.  **Composite Device Emulation**: The firmware acts as a multi-interface USB device (HID, Mass Storage) while maintaining the active CLI session.
2.  **One-Shot Adapter Reboot**: The device reconfigures its entire USB stack and reboots into a dedicated hardware bridge mode (e.g., Flashrom, OpenOCD) [src/Shells/UsbAdapterShell.cpp:53-64]().

### System Architecture

The following diagram illustrates how the USB controllers and services interact with the native hardware and the CLI.

**USB Subsystem Entity Map**
```mermaid
graph TD
    subgraph "Command Layer"
        "UsbS3Controller"["UsbS3Controller"]
        "UsbAdapterShell"["UsbAdapterShell"]
        "MouseShell"["MouseShell"]
    end

    subgraph "Service Layer"
        "UsbS3Service"["UsbS3Service"]
        "NvsService"["NvsService"]
    end

    subgraph "Hardware Abstraction (TinyUSB)"
        "USBHIDKeyboard"["USBHIDKeyboard"]
        "USBHIDMouse"["USBHIDMouse"]
        "USBMSC"["USBMSC"]
        "USBHost"["usb_host.h"]
    end

    "UsbS3Controller" -->|"handleCommand()"| "UsbS3Service"
    "UsbS3Controller" -->|"run()"| "UsbAdapterShell"
    "UsbS3Controller" -->|"run()"| "MouseShell"
    "UsbAdapterShell" -->|"saveOneShotBootMode()"| "NvsService"
    "UsbS3Service" --> "USBHIDKeyboard"
    "UsbS3Service" --> "USBHIDMouse"
    "UsbS3Service" --> "USBMSC"
    "UsbS3Service" --> "USBHost"
```
Sources: [src/Controllers/UsbS3Controller.cpp:30-41](), [src/Services/UsbS3Service.h:20-68](), [src/Shells/UsbAdapterShell.h:9-24]()

---

### USB HID Emulation
The firmware can emulate a variety of Human Interface Devices. The `UsbS3Service` manages global instances of `USBHIDKeyboard`, `USBHIDMouse`, `USBHIDGamepad`, and `USBHIDSystemControl` [src/Services/UsbS3Service.cpp:12-20](). 

*   **Keyboard**: Supports string injection [src/Services/UsbS3Service.cpp:43-55]() and a "Bridge Mode" where terminal input is forwarded directly to the target host [src/Controllers/UsbS3Controller.cpp:72-112]().
*   **Mouse**: Provides movement, clicking, and a "jiggle" mode to prevent host sleep [src/Controllers/UsbS3Controller.cpp:187-201]().
*   **Gamepad**: Emulates a standard controller with buttons and HAT switch support [src/Services/UsbS3Service.cpp:129-155]().

For details, see [USB HID Emulation](#6.1).

### USB Mass Storage (SD Card)
The `storage` command allows the ESP32-S3 to act as a USB flash drive, exposing the onboard SD card to the host computer [src/Controllers/UsbS3Controller.cpp:31](). The `UsbS3Service::storageBegin` method initializes the `USBMSC` (Mass Storage Class) and maps SD card sectors to USB requests via `storageReadCallback` and `storageWriteCallback` [src/Services/UsbS3Service.cpp:179-207]().

Sources: [src/Services/UsbS3Service.cpp:209-239]()

### USB Host Mode
The ESP32-S3 can switch from a device to a host to inspect other USB peripherals. The `handleHost()` method [src/Controllers/UsbS3Controller.cpp:36]() utilizes the ESP-IDF USB Host stack to detect connected devices and dump their descriptors (VID, PID, and configuration strings) [src/Services/UsbS3Service.h:50-54]().

### USB Adapter Modes
The `UsbAdapterShell` provides a menu to reboot the device into specialized "One-Shot" modes [src/Shells/UsbAdapterShell.cpp:14-51](). These modes transform the Bit Pirate into a dedicated hardware tool that interfaces with standard PC software:

*   **Flashrom (serprog)**: For SPI flash programming.
*   **OpenOCD**: For JTAG/SWD debugging via the Bus Pirate protocol.
*   **AVRdude**: For AVR chip programming.
*   **SUMP**: For logic analysis using PulseView/sigrok.

**Adapter Selection Logic**
```mermaid
sequenceDiagram
    participant U as User
    participant C as UsbS3Controller
    participant S as UsbAdapterShell
    participant N as NvsService
    participant E as ESP.restart()

    U->>C: "adapter" command
    C->>S: run()
    S->>U: Display Adapter Menu
    U->>S: Select (e.g., OpenOCD)
    S->>N: saveOneShotBootMode(OpenOcdBusPirate)
    S->>N: saveOneShotOpenOcdBusPirateConfig(pins...)
    S->>E: Trigger System Reset
    Note over E: Device reboots into Adapter Mode
```
Sources: [src/Shells/UsbAdapterShell.cpp:136-171](), [src/Controllers/UsbS3Controller.cpp:37]()

For details, see [USB Adapter Modes (Flashrom, OpenOCD, AVRdude, SUMP)](#6.2).

---
**Sources:**
- [src/Controllers/UsbS3Controller.cpp:1-41]()
- [src/Services/UsbS3Service.h:20-68]()
- [src/Services/UsbS3Service.cpp:12-55](), [src/Services/UsbS3Service.cpp:179-239]()
- [src/Shells/UsbAdapterShell.h:37-48]()
- [src/Shells/UsbAdapterShell.cpp:14-64]()

---

