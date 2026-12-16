<!-- source: DeepWiki mcp.deepwiki.com · repo bkerler/mtkclient · page 5 Device Setup and Access · fetched 2026-11-16 -->

# Device Setup and Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-INSTALL.md](README-INSTALL.md)
- [README-INSTALL.zh-CN.md](README-INSTALL.zh-CN.md)
- [Setup/Linux/50-android.rules](Setup/Linux/50-android.rules)
- [Setup/Linux/52-mtk.rules](Setup/Linux/52-mtk.rules)
- [mtkclient/Library/Connection/usblib.py](mtkclient/Library/Connection/usblib.py)
- [mtkclient/Library/Port.py](mtkclient/Library/Port.py)

</details>



This page explains the platform-specific configurations required for **mtkclient** to establish low-level USB communication with MediaTek devices. Accessing devices in BROM, Preloader, or DA modes necessitates specific driver stacks, permission configurations, and occasionally kernel modifications to bypass standard OS USB restrictions.

## USB Communication Architecture

The communication stack is built upon `UsbClass` [mtkclient/Library/Connection/usblib.py:97]() and `SerialClass` [mtkclient/Library/Connection/seriallib.py:12](), which are unified by the `Port` class [mtkclient/Library/Port.py:15](). The system dynamically selects the appropriate backend based on the connection mode (USB or COM port).

### Communication Stack and Entity Mapping

The following diagram maps high-level system requirements to specific code entities and platform libraries.

```mermaid
graph TB
    subgraph "Application Layer"
        CLI["mtk.py CLI"]
        GUI["mtk_gui.py GUI"]
    end
    
    subgraph "Port Abstraction [Library/Port.py]"
        Port["class Port"]
        PortInit["Port.__init__(): selects backend"]
        Handshake["Port.run_handshake(): 0xA0 0x0A 0x50 0x05"]
    end
    
    subgraph "Transport Backends"
        UsbClass["class UsbClass [Connection/usblib.py]"]
        SerialClass["class SerialClass [Connection/seriallib.py]"]
    end
    
    subgraph "USB Backend Selection"
        BackendInit["UsbClass.__init__(): libusb backend setup"]
        Libusb1["usb.backend.libusb1"]
    end
    
    subgraph "Platform Implementation"
        LinuxUSB["Linux: libusb-1.0.so"]
        WinUSB["Windows: libusb-1.0.dll"]
        MacUSB["macOS: libusb (Homebrew)"]
    end
    
    subgraph "System Requirements"
        UdevRules["Linux: 52-mtk.rules / plugdev group"]
        UsbDk["Windows: UsbDk Filter Driver"]
        MacPerm["macOS: macFUSE / libusb"]
    end
    
    CLI --> Port
    GUI --> Port
    Port --> PortInit
    PortInit --> UsbClass
    PortInit --> SerialClass
    
    UsbClass --> BackendInit
    BackendInit --> Libusb1
    
    Libusb1 --> LinuxUSB
    Libusb1 --> WinUSB
    Libusb1 --> MacUSB
    
    LinuxUSB --> UdevRules
    WinUSB --> UsbDk
    MacUSB --> MacPerm
```

**Sources:** [mtkclient/Library/Port.py:15-43](), [mtkclient/Library/Connection/usblib.py:97-145]()

## Linux Configuration

Linux requires explicit permission via `udev` rules to allow non-root users to access the raw USB device nodes.

### Permissions and Groups
Users must be members of the `plugdev` and `dialout` groups to interact with USB and Serial interfaces [README-INSTALL.md:38-39]().

```bash
sudo usermod -aG dialout $USER
sudo usermod -aG plugdev $USER
```

### udev Rules
The `52-mtk.rules` file [Setup/Linux/52-mtk.rules:1-5]() identifies MediaTek devices by Vendor ID (VID) and sets the access mode to `0666` (read/write for all).

| Vendor | IDVendor | Rule Purpose |
| :--- | :--- | :--- |
| MediaTek | `0e8d` | Standard BROM/Preloader access |
| LG | `1004` | Support for MTK-based LG devices |
| OPPO | `22d9` | Support for MTK-based OPPO devices |
| Sony | `0fce` | Support for MTK-based Sony devices |

**Installation:**
```bash
sudo cp mtkclient/Setup/Linux/*.rules /etc/udev/rules.d/
sudo udevadm control -R && sudo udevadm trigger
```
**Sources:** [Setup/Linux/52-mtk.rules:1-5](), [README-INSTALL.md:36-39](), [README-INSTALL.zh-CN.md:46-52]()

### Kernel Conflicts
On Linux, the `qcaux` module may conflict with devices using vendor interface `0xFF`. This module must be blacklisted in `/etc/modprobe.d/blacklist.conf` [README-INSTALL.md:99-101]().

## Windows Configuration

Windows requires a specific driver stack to allow `pyusb` (libusb) to bypass the default Windows HID/Serial drivers.

### DLL Loading
The `UsbClass` automatically handles DLL pathing for Windows [mtkclient/Library/Connection/usblib.py:100-112](). It adds the `Windows` subdirectory to the DLL search path [mtkclient/Library/Connection/usblib.py:106-109]() and selects the appropriate version (64-bit vs 32-bit) [mtkclient/Library/Connection/usblib.py:134-138]().

### Required Drivers
1.  **UsbDk**: A USB Development Kit filter driver that allows `mtkclient` to "steal" the device from other Windows drivers.
2.  **MediaTek VCOM Drivers**: Required for DA mode communication via `SerialClass`.

**Sources:** [mtkclient/Library/Connection/usblib.py:100-112](), [mtkclient/Library/Connection/usblib.py:134-138]()

## macOS Configuration

macOS requires `libusb` and `macfuse` installed via Homebrew [README-INSTALL.md:109-111]().

```bash
brew install macfuse openssl libusb
```

Because macOS restricts low-level USB access, `mtkclient` dependencies like `capstone` must be installed with specific flags [README-INSTALL.md:127]().

**Sources:** [README-INSTALL.md:109-129]()

## Connection Handshake Logic

Once the OS allows access, `mtkclient` performs a handshake to synchronize with the device's Boot ROM (BROM).

### Handshake Sequence Diagram

This diagram illustrates the `run_handshake` [mtkclient/Library/Port.py:128]() logic which is the first interaction with any MTK device.

```mermaid
sequenceDiagram
    participant P as "Port.run_handshake()"
    participant U as "UsbClass (CDC)"
    participant D as "MediaTek Device (BROM)"

    Note over P, D: Start Command: 0xA0 0x0A 0x50 0x05
    
    P->>U: ep_out.write(0xA0)
    U->>D: USB Bulk Write
    D-->>U: USB Bulk Read (Echo)
    U-->>P: ep_in.read(1)
    
    Note over P: Verify: Echo == (~0xA0 & 0xFF)
    
    rect loop [For each byte in 0x0A, 0x50, 0x05]
        P->>U: Write Byte
        U->>D: Send to Device
        D-->>U: Return Bitwise NOT
        U-->>P: Return Echo
    end

    alt Handshake Success
        P->>P: log("Device detected :)")
    else Echo Mismatch
        P->>P: raise ValueError("Echo mismatch")
    end
```

### Handshake Implementation Details
- **Timing**: The handshake uses an explicit timeout of 500ms per byte [mtkclient/Library/Port.py:147-152]().
- **BROM Detection**: Specific PIDs (e.g., `0x0003`, `0xF200`, `0xD1E9`, `0xD1E2`, `0xD1EC`, `0xD1DD`) are identified as BROM mode targets [mtkclient/Library/Port.py:139-140]().
- **Serial Fallback**: If a USB connection is not possible, `serial_handshake` [mtkclient/Library/Port.py:87]() performs the same sequence over a COM port interface using `run_serial_handshake` [mtkclient/Library/Port.py:52-85]().

**Sources:** [mtkclient/Library/Port.py:52-85](), [mtkclient/Library/Port.py:128-173]()

## Legacy Support (Kamakiri)

For older chipsets (e.g., MT6260), the `kamakiri` exploit requires a patched Linux kernel to disable standard USB descriptor checks [README-INSTALL.md:132-134]().

### Kernel Patching
Standard kernels reject the malformed USB packets used by `kamakiri`. Users must apply `disable-usb-checks-5.10.patch` [README-INSTALL.md:146]() and recompile the kernel to allow these raw transactions.

**Sources:** [README-INSTALL.md:132-152](), [README-INSTALL.zh-CN.md:84-104]()

---

