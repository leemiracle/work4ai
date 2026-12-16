<!-- source: DeepWiki mcp.deepwiki.com · repo seemoo-lab/internalblue · page 8 Platform-Specific Guides · fetched 2026-11-16 -->

# Platform-Specific Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd](android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd)
- [android/samsung_s8_2020-06_vendor_firmware_rng-patched_rw-ram-unpatched.zip](android/samsung_s8_2020-06_vendor_firmware_rng-patched_rw-ram-unpatched.zip)
- [doc/android.md](doc/android.md)
- [doc/ios.md](doc/ios.md)
- [doc/keychange.md](doc/keychange.md)
- [doc/linux_bluez.md](doc/linux_bluez.md)
- [doc/macos.md](doc/macos.md)
- [doc/publications.md](doc/publications.md)
- [doc/setup.md](doc/setup.md)
- [examples/keychange/android_keychange.js](examples/keychange/android_keychange.js)
- [examples/keychange/ios_keychange.js](examples/keychange/ios_keychange.js)
- [internalblue/fw/fw_0x3032.py](internalblue/fw/fw_0x3032.py)
- [internalblue/fw/fw_0x3040.py](internalblue/fw/fw_0x3040.py)
- [ios-pcie/firmware/BCM4387C2_19.3.384.3994_PCIE_Hazelnut_CLPC_OS_USI_20211011_rw.bin](ios-pcie/firmware/BCM4387C2_19.3.384.3994_PCIE_Hazelnut_CLPC_OS_USI_20211011_rw.bin)
- [ios-pcie/firmware/Hazelnut_iPhone12+13_iOS15.2.bin](ios-pcie/firmware/Hazelnut_iPhone12+13_iOS15.2.bin)
- [ios-pcie/firmware/Moana_iPhone11+SE2_iOS15.bin](ios-pcie/firmware/Moana_iPhone11+SE2_iOS15.bin)
- [ios/firmware/BlueTool_iPhone7+8_iOS14.3](ios/firmware/BlueTool_iPhone7+8_iOS14.3)
- [ios/firmware/BlueTool_iPhone7+8_iOS14.7](ios/firmware/BlueTool_iPhone7+8_iOS14.7)
- [ios/firmware/BlueTool_iPhone8_iOS13.6](ios/firmware/BlueTool_iPhone8_iOS13.6)
- [linux/bias_linux-4.14.111.diff](linux/bias_linux-4.14.111.diff)

</details>



This document provides detailed setup and usage guides for InternalBlue across all supported platforms. Each platform has unique requirements, transport mechanisms, and configuration procedures that must be followed for successful operation.

For general installation instructions, see [Installation](#2.1). For basic platform setup overview, see [Platform Setup Guides](#2.2). For architecture details of platform cores, see [Platform Cores](#3.2).

## Platform Architecture Overview

InternalBlue supports four major platforms through dedicated core implementations, each handling platform-specific transport layers and communication protocols.

```mermaid
graph TB
    subgraph "Platform Core Implementations"
        ADB["adbcore.py<br/>Android Debug Bridge"]
        MACOS["macoscore.py<br/>IOBluetooth Framework"]
        IOS["ioscore.py<br/>internalblued Daemon"]
        LINUX["hcicore.py<br/>BlueZ HCI Sockets"]
    end
    
    subgraph "Transport Mechanisms"
        ADB_TRANS["ADB TCP/USB<br/>bluetooth.default.so"]
        IOB_TRANS["IOBluetooth APIs<br/>Private Framework"]
        USB_MUX["usbmuxd<br/>TCP Socket Proxy"]
        HCI_SOCK["HCI Sockets<br/>Direct BlueZ Access"]
    end
    
    subgraph "Target Hardware"
        ANDROID_HW["Android Devices<br/>BCM4339, BCM4375"]
        APPLE_HW["Apple Devices<br/>BCM20703, BCM4387"]
        LINUX_HW["Linux Systems<br/>Pi3/4, Eval Boards"]
    end
    
    subgraph "Special Requirements"
        ROOT_REQ["Root Access<br/>Modified Bluetooth Stack"]
        JAIL_REQ["Jailbreak Required<br/>System Daemon Access"]
        SUDO_REQ["Privileged Access<br/>HCI Device Control"]
        XCODE_REQ["Xcode Required<br/>Framework Compilation"]
    end
    
    ADB --> ADB_TRANS
    MACOS --> IOB_TRANS
    IOS --> USB_MUX
    LINUX --> HCI_SOCK
    
    ADB_TRANS --> ANDROID_HW
    IOB_TRANS --> APPLE_HW
    USB_MUX --> APPLE_HW
    HCI_SOCK --> LINUX_HW
    
    ANDROID_HW --> ROOT_REQ
    APPLE_HW --> JAIL_REQ
    APPLE_HW --> XCODE_REQ
    LINUX_HW --> SUDO_REQ
```

Sources: [internalblue/adbcore.py](), [internalblue/macoscore.py](), [internalblue/ioscore.py](), [internalblue/hcicore.py](), [doc/setup.md:13-41]()

## Platform-Specific Core Classes

Each platform implements the InternalBlue core interface through specialized classes that handle transport-layer communication and platform-specific operations.

```mermaid
graph TB
    subgraph "Core Class Hierarchy"
        IBLUE["InternalBlue<br/>Base Class"]
        
        ADBCORE["AdbInternalBlue<br/>Android ADB Transport"]
        MACCORE["macOSInternalBlue<br/>IOBluetooth Framework"]
        IOSCORE["iOSInternalBlue<br/>USB Multiplexing"]
        HCICORE["HCIInternalBlue<br/>BlueZ HCI Sockets"]
    end
    
    subgraph "Key Methods per Platform"
        ADB_METHODS["device_list()<br/>setupSerial()<br/>_setupSerialSu()"]
        MAC_METHODS["_setupSocket()<br/>IOBluetoothExtended"]
        IOS_METHODS["_setupSocket()<br/>internalblued daemon"]
        HCI_METHODS["_setupSocket()<br/>vendor_diag enable"]
    end
    
    subgraph "Platform Detection"
        ADB_DETECT["adb devices<br/>USB Debug Bridge"]
        MAC_DETECT["IOBluetooth.framework<br/>System Framework"]
        IOS_DETECT["usbmuxd<br/>libimobiledevice"]
        HCI_DETECT["/dev/rfcomm<br/>/sys/kernel/debug"]
    end
    
    IBLUE --> ADBCORE
    IBLUE --> MACCORE
    IBLUE --> IOSCORE
    IBLUE --> HCICORE
    
    ADBCORE --> ADB_METHODS
    MACCORE --> MAC_METHODS
    IOSCORE --> IOS_METHODS
    HCICORE --> HCI_METHODS
    
    ADBCORE --> ADB_DETECT
    MACCORE --> MAC_DETECT
    IOSCORE --> IOS_DETECT
    HCICORE --> HCI_DETECT
```

Sources: [internalblue/core.py](), [internalblue/adbcore.py](), [internalblue/macoscore.py](), [internalblue/ioscore.py](), [internalblue/hcicore.py]()

## iOS Development Environment

iOS development requires the most complex setup due to jailbreak requirements and device-specific considerations for UART vs PCIe hardware interfaces.

### Device Categories and Requirements

| Device Type | Example Models | Transport | Daemon Package |
|-------------|----------------|-----------|----------------|
| UART Devices | iPhone 6, 7, 8, SE | Serial UART | `internalblued_iphoneos-arm.deb` |
| PCIe Devices | iPhone 11, 12, 13, SE2 | PCIe Interface | `internalblued_0.0.1-54+debug_iphoneos-arm.deb` |

```mermaid
graph LR
    subgraph "iOS Device Categories"
        UART_DEV["UART Devices<br/>iPhone 6/7/8/SE"]
        PCIE_DEV["PCIe Devices<br/>iPhone 11/12/13/SE2"]
    end
    
    subgraph "Daemon Packages"
        UART_PKG["ios/packages/<br/>internalblued_iphoneos-arm.deb"]
        PCIE_PKG["ios-pcie/packages/<br/>internalblued_0.0.1-54+debug.deb"]
    end
    
    subgraph "Firmware Modifications"
        UART_FW["BlueTool Patches<br/>WriteRAM Bypass"]
        PCIE_FW["Hazelnut/Moana Firmware<br/>fpibro.py Checksums"]
    end
    
    subgraph "Installation Tools"
        JTOOL["jtool2<br/>Binary Analysis"]
        DPKG["dpkg -i<br/>Package Installation"]
        USBMUX["usbmuxd<br/>TCP Port Forwarding"]
    end
    
    UART_DEV --> UART_PKG
    PCIE_DEV --> PCIE_PKG
    
    UART_PKG --> UART_FW
    PCIE_PKG --> PCIE_FW
    
    UART_PKG --> JTOOL
    PCIE_PKG --> JTOOL
    JTOOL --> DPKG
    DPKG --> USBMUX
```

Sources: [doc/ios.md:1-44](), [ios/packages/](), [ios-pcie/packages/](), [ios/firmware/](), [ios-pcie/firmware/]()

### iOS WriteRAM Bypass Methods

Different iPhone generations require different approaches to bypass WriteRAM restrictions introduced in iOS security mitigations.

```mermaid
graph TB
    subgraph "Bypass Methods by Device"
        CHECKM8["checkm8 Devices<br/>iPhone 6/7/8/SE<br/>UART Interface"]
        UNC0VER["unc0ver Devices<br/>iPhone 11/12/13/SE2<br/>PCIe Interface"]
    end
    
    subgraph "UART Bypass Process"
        UART_MODIFY["Modify BlueTool<br/>Replace 0x4C with 0x42"]
        UART_REPLACE["Copy to /usr/sbin/<br/>BlueTool + BlueTool.sbin"]
        UART_RESTART["killall bluetoothd<br/>internalblued BlueTool"]
    end
    
    subgraph "PCIe Bypass Process"
        PCIE_COPY["Copy firmware to /tmp/<br/>fpibro.py checksum fix"]
        PCIE_LOAD["BlueTool load command<br/>bcm -w /tmp/firmware.bin"]
        PCIE_VERIFY["Verify no errors<br/>No 'bcm returned -1'"]
    end
    
    subgraph "Firmware Files"
        HAZELNUT["Hazelnut_iPhone12+13_iOS15.2.bin<br/>iPhone 12/13 Compatible"]
        MOANA["Moana_iPhone11+SE2_iOS15.bin<br/>iPhone 11/SE2 Compatible"]
        BLUETOOL_13["BlueTool_iPhone8_iOS13.6<br/>Pre-A12 Devices"]
        BLUETOOL_14["BlueTool_iPhone7+8_iOS14.3<br/>iPhone 7/8 Compatible"]
    end
    
    CHECKM8 --> UART_MODIFY
    UNC0VER --> PCIE_COPY
    
    UART_MODIFY --> UART_REPLACE
    UART_REPLACE --> UART_RESTART
    
    PCIE_COPY --> PCIE_LOAD
    PCIE_LOAD --> PCIE_VERIFY
    
    UNC0VER --> HAZELNUT
    UNC0VER --> MOANA
    CHECKM8 --> BLUETOOL_13
    CHECKM8 --> BLUETOOL_14
```

Sources: [doc/ios.md:47-123](), [ios/firmware/BlueTool_iPhone8_iOS13.6](), [ios/firmware/BlueTool_iPhone7+8_iOS14.3](), [ios-pcie/firmware/Hazelnut_iPhone12+13_iOS15.2.bin](), [ios-pcie/firmware/Moana_iPhone11+SE2_iOS15.bin]()

## macOS Development Environment

macOS setup requires framework compilation and proper SDK configuration for IOBluetooth private API access.

```mermaid
graph TB
    subgraph "macOS Requirements"
        HOMEBREW["Homebrew Package Manager<br/>python3, cmake, git"]
        XCODE["Xcode 10.2.1+<br/>macOS Mojave and newer"]
        SWIFT_RT["Swift 5 Runtime Support<br/>High Sierra compatibility"]
    end
    
    subgraph "Framework Options"
        PRECOMPILED["IOBluetoothExtended.framework.zip<br/>High Sierra and older"]
        SELF_BUILD["Compile from source<br/>IOBluetoothExtended.xcodeproj"]
    end
    
    subgraph "Installation Paths"
        FRAMEWORK_PATH["macos/IOBluetoothExtended/<br/>Framework location"]
        CORE_PATH["macoscore.py<br/>Framework loading"]
    end
    
    subgraph "Compatibility Matrix"
        HIGH_SIERRA["macOS High Sierra<br/>Precompiled framework only"]
        CATALINA["macOS Catalina<br/>Best support + WriteRAM"]
        BIG_SUR["macOS Big Sur<br/>WriteRAM blocked"]
    end
    
    HOMEBREW --> XCODE
    XCODE --> SELF_BUILD
    SWIFT_RT --> PRECOMPILED
    
    PRECOMPILED --> FRAMEWORK_PATH
    SELF_BUILD --> FRAMEWORK_PATH
    FRAMEWORK_PATH --> CORE_PATH
    
    HIGH_SIERRA --> PRECOMPILED
    CATALINA --> SELF_BUILD
    BIG_SUR --> SELF_BUILD
```

Sources: [doc/macos.md:1-112](), [macos/IOBluetoothExtended.framework.zip](), [macos/IOBluetoothExtended/IOBluetoothExtended.xcodeproj/]()

## Android Development Environment

Android setup involves either using pre-built bluetooth.default.so libraries or compiling custom versions with debugging features enabled.

### Android Bluetooth Stack Modifications

```mermaid
graph TB
    subgraph "Android Versions"
        ANDROID_5["Android 5.1.1<br/>HCI sniffing only"]
        ANDROID_6["Android 6.0.1<br/>Full H4 diagnostics"]
        ANDROID_7["Android 7.1.2<br/>Full H4 diagnostics"]
        ANDROID_8["Android 8.1.0<br/>No H4 support"]
        ANDROID_9["Android 9/10<br/>Serial forwarding"]
    end
    
    subgraph "Build Configurations"
        AOSP_BUILD["AOSP Build<br/>bdroid_CFLAGS='-DBT_NET_DEBUG=TRUE'"]
        LINEAGE_BUILD["LineageOS Build<br/>bluetooth_CFLAGS='-DBT_NET_DEBUG=TRUE'"]
        PREBUILT["Prebuilt Libraries<br/>bluetooth.default.so"]
    end
    
    subgraph "Installation Process"
        ADB_PUSH["adb push bluetooth.default.so<br/>/sdcard/"]
        REMOUNT["mount -o remount,rw /system<br/>Root access required"]
        INSTALL["cp to /system/lib/hw/<br/>chmod 644, chown root:root"]
        HCI_SNOOP["Enable HCI snoop log<br/>Developer settings"]
    end
    
    subgraph "Fallback Methods"
        SERIAL_FWD["Serial Forwarding<br/>_setupSerialSu()"]
        NETCAT["nc -l -p 8872/8873<br/>btsnoop_hci.log tail"]
        BUSYBOX["busybox app<br/>netcat implementation"]
    end
    
    ANDROID_6 --> AOSP_BUILD
    ANDROID_7 --> LINEAGE_BUILD
    ANDROID_8 --> PREBUILT
    ANDROID_9 --> SERIAL_FWD
    
    AOSP_BUILD --> ADB_PUSH
    LINEAGE_BUILD --> ADB_PUSH
    PREBUILT --> ADB_PUSH
    
    ADB_PUSH --> REMOUNT
    REMOUNT --> INSTALL
    INSTALL --> HCI_SNOOP
    
    SERIAL_FWD --> NETCAT
    NETCAT --> BUSYBOX
```

Sources: [doc/android.md:1-282](), [android/android6_0_1/](), [android/android7_1_2/](), [android/android8_1_0/]()

### Samsung Device Firmware Bypasses

Samsung devices require specific firmware modifications to restore read/write RAM capabilities.

```mermaid
graph TB
    subgraph "Samsung Device Support"
        S8_SERIES["Galaxy S8/S8+/Note 8<br/>bcm4361B0_semco.hcd"]
        S10_SERIES["Galaxy S10/S10e/S10+<br/>bcm4375B1_semco.hcd"]
        S20_SERIES["Galaxy S20/Note 20<br/>bcm4375B1_semco.hcd"]
    end
    
    subgraph "Firmware Modifications"
        S8_FW["samsung_s8_2020-06_vendor_firmware<br/>RNG patched, RW-RAM unpatched"]
        S10_FW["samsung_s10e_2019-06-04_vendor_firmware<br/>Pre-restriction patches"]
        NOTE20_FW["samsung_s10e_note20-5g_2021-01-21<br/>bcm4375B1_semco.hcd"]
    end
    
    subgraph "Installation Process"
        REMOUNT_VENDOR["mount -o remount,rw /vendor<br/>Vendor partition access"]
        REPLACE_HCD["Replace .hcd files<br/>/vendor/firmware/"]
        VERIFY_WRITEASM["writeasm 0x17A210 b.w 0x5E980<br/>Re-enable blocked commands"]
    end
    
    subgraph "HCI Command Changes"
        OLD_WRITE["VSC_Write_RAM = 0xFC4C<br/>Original command"]
        NEW_WRITE["VSC_Write_RAM = 0xC6F<br/>Modified handler"]
        ENABLE_ALL["Re-enable all blocked commands<br/>writeasm command"]
    end
    
    S8_SERIES --> S8_FW
    S10_SERIES --> S10_FW
    S20_SERIES --> NOTE20_FW
    
    S8_FW --> REMOUNT_VENDOR
    S10_FW --> REMOUNT_VENDOR
    NOTE20_FW --> REMOUNT_VENDOR
    
    REMOUNT_VENDOR --> REPLACE_HCD
    REPLACE_HCD --> VERIFY_WRITEASM
    
    NOTE20_FW --> OLD_WRITE
    OLD_WRITE --> NEW_WRITE
    NEW_WRITE --> ENABLE_ALL
```

Sources: [doc/android.md:48-83](), [android/samsung_s8_2020-06_vendor_firmware_rng-patched_rw-ram-unpatched.zip](), [android/samsung_s10e_2019-06-04_vendor_firmware.zip](), [android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd]()

## Linux and BlueZ Environment

Linux setup provides the most straightforward installation but requires privileged access for most operations.

### BlueZ Integration and Device Setup

```mermaid
graph TB
    subgraph "Supported Hardware"
        RPI["Raspberry Pi 3/3+/4<br/>BCM43438/BCM4345C0"]
        EVAL_20819["CYW20819A Eval Board<br/>115200 baud, Broadcom driver"]
        EVAL_20735["CYW20735B1 Eval Board<br/>3000000 baud rate"]
        EXT_DONGLES["External USB Dongles<br/>Various Broadcom chips"]
    end
    
    subgraph "Device Attachment"
        BTATTACH_819["btattach -P bcm --speed 115200<br/>-B /dev/ttyUSB0"]
        BTATTACH_735["btattach -B /dev/ttyUSB0<br/>-S 3000000"]
        STTY_CONFIG["stty -F /dev/ttyUSB0 3000000<br/>Manual baud rate"]
    end
    
    subgraph "HCI Configuration"
        HCI_UP["hciconfig hci1 up<br/>Enable HCI interface"]
        HCI_LIST["hcitool dev<br/>List available devices"]
        HCI_SCAN["hcitool scan/lescan<br/>Device discovery"]
    end
    
    subgraph "Diagnostics Enable"
        VENDOR_DIAG["echo 1 > /sys/kernel/debug/<br/>bluetooth/hci0/vendor_diag"]
        BTMON["btmon<br/>Monitor diagnostic traffic"]
        WIRESHARK["Wireshark bluetooth-monitor<br/>Packet analysis"]
    end
    
    subgraph "Firmware Issues"
        SPECTRA_BUG["Spectra Bug Fixes<br/>Patchram read timeout"]
        FW_DOWNGRADE["Firmware Downgrade<br/>BCM4345C0.hcd replacement"]
        RPI_DISTRO["RPi-Distro/bluez-firmware<br/>GitHub repository"]
    end
    
    EVAL_20819 --> BTATTACH_819
    EVAL_20735 --> BTATTACH_735
    EVAL_20735 --> STTY_CONFIG
    
    BTATTACH_819 --> HCI_UP
    BTATTACH_735 --> HCI_UP
    STTY_CONFIG --> HCI_UP
    
    HCI_UP --> HCI_LIST
    HCI_LIST --> HCI_SCAN
    
    HCI_UP --> VENDOR_DIAG
    VENDOR_DIAG --> BTMON
    BTMON --> WIRESHARK
    
    RPI --> SPECTRA_BUG
    SPECTRA_BUG --> FW_DOWNGRADE
    FW_DOWNGRADE --> RPI_DISTRO
```

Sources: [doc/linux_bluez.md:1-118](), [linux/bias_linux-4.14.111.diff]()

## Cross-Platform Considerations

### Firmware Definition System

InternalBlue uses a firmware definition system to handle chip-specific configurations across all platforms.

```mermaid
graph LR
    subgraph "Firmware Definition Files"
        FW_0x3040["fw_0x3040.py<br/>BCM4375B1 definitions"]
        FW_GENERIC["fw.py<br/>Base firmware class"]
        FW_OTHER["fw_*.py<br/>Chip-specific configs"]
    end
    
    subgraph "Chip Detection"
        VERSION_CMD["HCI Read Local Version<br/>Controller identification"]
        CHIP_MAP["Chip ID to fw_*.py<br/>Automatic selection"]
        FALLBACK["Generic firmware<br/>Minimal functionality"]
    end
    
    subgraph "Platform Usage"
        ANDROID_CHIPS["BCM4339, BCM4375<br/>Samsung, Nexus devices"]
        IOS_CHIPS["BCM20703, BCM4387<br/>iPhone generations"]
        MACOS_CHIPS["BCM20703A2<br/>MacBook internal"]
        LINUX_CHIPS["BCM43438, CYW20735<br/>Pi3/4, eval boards"]
    end
    
    VERSION_CMD --> CHIP_MAP
    CHIP_MAP --> FW_0x3040
    CHIP_MAP --> FW_OTHER
    CHIP_MAP --> FALLBACK
    
    FW_0x3040 --> ANDROID_CHIPS
    FW_OTHER --> IOS_CHIPS
    FW_OTHER --> MACOS_CHIPS
    FW_OTHER --> LINUX_CHIPS
```

Sources: [internalblue/fw/fw_0x3040.py](), [internalblue/fw/fw.py](), [examples/keychange/ios_keychange.js:19-36]()

### Security Research Examples

All platforms support the same core security research capabilities, with platform-specific implementation details handled by the respective core classes.

| Research Area | iOS Support | macOS Support | Android Support | Linux Support |
|---------------|-------------|---------------|-----------------|---------------|
| KNOB Attack | ✓ | ✓ | ✓ | ✓ |
| MagicPairing | ✓ | ✓ | ✗ | ✗ |
| RNG Analysis | ✓ | ✓ | ✓ | ✓ |
| Key Change Detection | ✓ | ✓ | ✓ | ✓ |
| LMP Injection | ✓ | ✓ | ✓ | ✓ |
| Memory Read/Write | Platform-dependent | Platform-dependent | Platform-dependent | Platform-dependent |

Sources: [examples/knob/](), [examples/magicpairing/](), [examples/rng/](), [examples/keychange/ios_keychange.js](), [doc/keychange.md]()

This guide provides the foundation for platform-specific InternalBlue development. Each platform section contains detailed setup instructions, troubleshooting guides, and platform-specific considerations for successful operation.

---

