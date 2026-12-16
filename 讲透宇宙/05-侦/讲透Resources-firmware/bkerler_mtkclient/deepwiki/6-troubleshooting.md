<!-- source: DeepWiki mcp.deepwiki.com · repo bkerler/mtkclient · page 6 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-USAGE.md](README-USAGE.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [mtkclient/Library/Connection/usblib.py](mtkclient/Library/Connection/usblib.py)
- [mtkclient/Library/Port.py](mtkclient/Library/Port.py)

</details>



This page provides systematic approaches to diagnose and resolve common issues when using MTKClient. The solutions cover device detection failures, platform-specific driver problems, permission errors, and operation-specific issues.

## Diagnostic Approach

MTKClient includes a debug mode that provides detailed logging for diagnosing issues. When this mode is enabled, the tool captures comprehensive communication traces between the host and the MediaTek device.

```bash
python mtk.py --debugmode [command]
```

This writes logs to `log.txt` [README.md:50-51](). The logging system is initialized in `Port.py` [mtkclient/Library/Port.py:25-26](), where it sets up the `logsetup` utility to handle both console output and file logging [mtkclient/Library/Port.py:44-50](). Internally, the `UsbClass` and `SerialClass` verify data transfers and log hexadecimal representations of RX/TX packets [mtkclient/Library/Connection/usblib.py:149-179]().

**Sources:** [README.md:49-51](), [mtkclient/Library/Port.py:25-50](), [mtkclient/Library/Connection/usblib.py:149-179]()

---

## Device Detection Issues

### Symptom: Device Not Detected

The handshake process is the primary point of failure for device detection. MTKClient attempts to sync with the Bootrom (BROM) or Preloader by sending a specific sequence `0xa0 0x0a 0x50 0x05` and waiting for an inverted echo [mtkclient/Library/Port.py:136-137]().

#### Handshake Logic and Code Entities

```mermaid
flowchart TD
    subgraph "Handshake_Logic (Port.py)"
        Start["handshake()"] --> Connect["cdc.connect()"]
        Connect --> RunHS["run_handshake()"]
        RunHS --> SendCmd["Write 0xa0 0x0a 0x50 0x05"]
        SendCmd --> WaitEcho["Read Inverted Echo"]
        WaitEcho --> Success["Device detected :)"]
    end

    subgraph "Code_Entities"
        PortClass["Port"]
        UsbClass["UsbClass"]
        SerialClass["SerialClass"]
        RunHSFunc["run_handshake()"]
        RunSerialHSFunc["run_serial_handshake()"]
    end

    PortClass -- "uses" --> UsbClass
    PortClass -- "uses" --> SerialClass
    PortClass -- "implements" --> RunHSFunc
    PortClass -- "implements" --> RunSerialHSFunc
```

**Sources:** [mtkclient/Library/Port.py:128-173](), [mtkclient/Library/Port.py:52-85]()

### V6 Protocol Chipsets (MT6781, MT6789, etc.)

**Issue:** Newer chipsets (MT6781, MT6789, MT6855, MT6886, MT6895, MT6983, MT8985) have patched Bootroms and use the V6 protocol [README.md:18-19]().

**Solution:**
1. **Preloader Mode:** Do not press any hardware buttons; just connect the USB cable [README.md:21]().
2. **Loader Option:** Use the `--loader` argument with a binary from the `Loaders/V6` directory [README.md:20]().
3. **ADB Force:** If the preloader is deactivated, use `adb reboot edl` to force the device into a connectable state [README.md:22]().

```bash
python mtk.py --loader Loaders/V6/MTK_AllInOne.bin [command]
```

**Sources:** [README.md:18-22](), [README-USAGE.md:28-31]()

### Legacy Chipsets - Button Combinations

**Issue:** Device fails to enter BROM mode.

**Solution:**
1. Power off the device.
2. Hold **Vol Up + Power** or **Vol Down + Power** [README.md:14-15]().
3. Connect USB and release buttons once detected [README.md:15-16]().

**Sources:** [README.md:14-16]()

---

## Platform-Specific Issues

### Windows Driver Problems

MTKClient on Windows relies on `UsbDk` for low-level USB access and the standard MTK Port drivers for serial communication [README.md:11](). The `UsbClass` attempts to load necessary DLLs from the `Windows` directory [mtkclient/Library/Connection/usblib.py:100-112]().

#### Windows Driver Diagnostic Flow

```mermaid
flowchart TD
    Start["Device_not_found_on_Windows"]
    CheckUsbDk["Check UsbDk installation"]
    CheckDriver["Check MTK Serial Port in Device Manager"]
    CheckVIDPID["Verify VID:0E8D PID:0003"]
    
    UsbDkFail["Install UsbDk (daynix/UsbDk)"]
    DriverFail["Install Stock MTK Port Driver"]
    
    Start --> CheckUsbDk
    CheckUsbDk -- "Not Installed" --> UsbDkFail
    CheckUsbDk -- "Installed" --> CheckDriver
    CheckDriver -- "Error/Missing" --> DriverFail
    CheckDriver -- "OK" --> CheckVIDPID
```

**Sources:** [README.md:11](), [mtkclient/Library/Connection/usblib.py:100-112]()

### Linux Permission and Driver Issues

**Issue:** `Permission denied` or device not appearing despite being connected.

**Solution:**
1. **udev Rules:** Ensure your user has access to the USB device.
2. **Group Membership:** Common groups include `plugdev` and `dialout`.
3. **Modprobe Blacklist:** For certain devices, specific kernel modules might interfere with the USB handshake.

**Sources:** [mtkclient/Library/Port.py:122-123](), [README.md:12]()

---

## Common Error Messages and Code Context

### "Handshake failed after retries"

This error is raised in `Port.run_handshake` [mtkclient/Library/Port.py:172]() when the tool fails to receive the expected echo from the device after the defined number of attempts.

**Causes:**
- **Cable/Port:** Faulty USB cable or port.
- **Timing:** The MediaTek bootloader is often only active for ~0.3 seconds [mtkclient/Library/Port.py:75]().
- **Wrong Mode:** Device is in charging mode instead of BROM/Preloader.

### "Write failed" or "Echo mismatch"

These occur during the `run_handshake` loop [mtkclient/Library/Port.py:149-154]().
- **Echo mismatch:** Indicates the device responded, but not with the expected inverted byte. This often happens if the device is in a different protocol state (e.g., already in DA mode).

### "No device detected. Is it connected?"

This error originates from `UsbClass.get_interface_count` [mtkclient/Library/Connection/usblib.py:196]() when `usb.core.find` returns `None` for the specified VID/PID [mtkclient/Library/Connection/usblib.py:183-186]().

**Sources:** [mtkclient/Library/Port.py:75-173](), [mtkclient/Library/Connection/usblib.py:183-197]()

---

## Debugging Techniques

### Using the Console for Live Feedback

When the tool is in a handshake loop, it provides visual feedback in the console. If you see repeated dots (`.`), the tool is successfully opening the port but failing the serial handshake [mtkclient/Library/Port.py:112-118]().

### Verification of Data

The `UsbClass.verify_data` method [mtkclient/Library/Connection/usblib.py:149-179]() is a key debugging hook. If the log level is set to `DEBUG`, it prints every byte sent (TX) and received (RX). It also attempts to decode XML responses used in the `DAXML` protocol [mtkclient/Library/Connection/usblib.py:160-170]().

### USB Backend Selection

MTKClient automatically selects the appropriate `libusb` backend based on the platform [mtkclient/Library/Connection/usblib.py:132-138](). On Windows, it specifically looks for `libusb-1.0.dll` (64-bit) or `libusb32-1.0.dll` (32-bit) [mtkclient/Library/Connection/usblib.py:136-138](). If the backend fails to load, the `self.backend` will be `None`, leading to detection failures.

**Sources:** [mtkclient/Library/Port.py:112-118](), [mtkclient/Library/Connection/usblib.py:132-179]()

---

## Operation Failures

### Flash Write Failures
- **Symptom:** `mtk.py w` or `wf` fails.
- **Check:** Ensure you are in DA mode. Full flash writes (`wf`) currently only work in DA mode [README-USAGE.md:246-249]().
- **Check:** For IoT devices (MT6261/MT2301), ensure the `--iot` flag is used [README-USAGE.md:206-210]().

### Bootloader Unlock Failures
- **Symptom:** `da seccfg unlock` fails.
- **Check:** Ensure partitions like `userdata`, `metadata`, and `md_udc` are erased first [README-USAGE.md:153-156]().
- **Check:** Verify if the device requires `vbmeta` verification to be disabled (`da vbmeta 3`) [README-USAGE.md:120-123]().

**Sources:** [README-USAGE.md:120-249]()

---

