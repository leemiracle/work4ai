<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/openpilot · page 3 Hardware Components · fetched 2026-11-19 -->

# Hardware Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/cereal/services.py](openpilot/cereal/services.py)
- [openpilot/common/hardware/__init__.py](openpilot/common/hardware/__init__.py)
- [openpilot/common/hardware/base.h](openpilot/common/hardware/base.h)
- [openpilot/common/hardware/comma/hardware.h](openpilot/common/hardware/comma/hardware.h)
- [openpilot/common/hardware/comma/hardware.py](openpilot/common/hardware/comma/hardware.py)
- [openpilot/common/hardware/comma/tests/test_amplifier.py](openpilot/common/hardware/comma/tests/test_amplifier.py)
- [openpilot/common/hardware/hw.h](openpilot/common/hardware/hw.h)
- [openpilot/common/hardware/usb.py](openpilot/common/hardware/usb.py)
- [openpilot/system/hardware/chestnut/firmware_wrapped.bin](openpilot/system/hardware/chestnut/firmware_wrapped.bin)
- [openpilot/system/hardware/chestnut/flash.py](openpilot/system/hardware/chestnut/flash.py)
- [openpilot/system/hardware/chestnut/monitoring.py](openpilot/system/hardware/chestnut/monitoring.py)
- [openpilot/system/hardware/chestnut/status.py](openpilot/system/hardware/chestnut/status.py)
- [openpilot/system/hardware/hardwared.py](openpilot/system/hardware/hardwared.py)
- [openpilot/system/loggerd/logger.cc](openpilot/system/loggerd/logger.cc)
- [openpilot/system/loggerd/logger.h](openpilot/system/loggerd/logger.h)

</details>



This page provides an overview of the physical hardware layer in openpilot, including the comma device line (comma 3, 3X, and 4), camera systems, the Panda CAN gateway, sensor suites, power/thermal management, and the AGNOS operating system. The hardware abstraction layer allows openpilot to run across different platforms while presenting a consistent interface for high-level daemons.

## Hardware Platform Architecture

The openpilot hardware platform consists of a Qualcomm System on a Chip (SoC) interfacing with vehicle buses, external accelerators, and specialized sensors. System management is handled via the `HardwareBase` abstract class [openpilot/common/hardware/base.py:10-25](), with platform-specific implementations like `HardwareComma` for comma devices [openpilot/common/hardware/comma/hardware.py:60-70]() and `Pc` for development environments.

The codebase supports several device codenames representing physical products:
*   **tici**: comma three
*   **tizi**: comma 3X
*   **mici**: comma four [openpilot/common/hardware/comma/hardware.py:63-65]()

### Hardware Interface to Code Entity Mapping

The following diagram maps physical hardware components to the specific Python and C++ classes that manage them.

```mermaid
graph TD
    subgraph "Hardware Abstraction [Code Space]"
        HB["HardwareBase (ABC)"]
        HC_PY["HardwareComma openpilot/common/hardware/comma/hardware.py"]
        HC_H["HardwareComma openpilot/common/hardware/comma/hardware.h"]
        HD_PY["hardwared.py openpilot/system/hardware/hardwared.py"]
    end

    subgraph "Physical Components [Hardware Space]"
        MODEM["Qualcomm Modem"]
        AMP["Speaker Amplifier"]
        THERMAL["Thermal Zones & HWMON"]
        CHESTNUT["ASM2464 Chestnut PCIe Bridge"]
        USB_BUS["USB Topology openpilot/common/hardware/usb.py"]
    end

    HB -- "Defines Interface" --> HC_PY
    HC_PY -- "get_modem_state()" --> MODEM
    HC_PY -- "amplifier property" --> AMP
    HC_H -- "get_voltage() /sys/class/hwmon" --> THERMAL
    
    HD_PY -- "manages" --> HC_PY
    HD_PY -- "Chestnut.flash()" --> CHESTNUT
    HD_PY -- "get_usb_topology()" --> USB_BUS
```

**Sources:** [openpilot/common/hardware/comma/hardware.py:60-82](), [openpilot/system/hardware/hardwared.py:40-85](), [openpilot/common/hardware/usb.py:12-23]()

### Device Specifications and Types

The hardware layer detects the specific device variant by reading the device tree model from `/sys/firmware/devicetree/base/model` [openpilot/common/hardware/comma/hardware.py:34-38]().

| Component | Specification | Purpose |
|-----------|--------------|---------|
| **SoC** | Qualcomm Snapdragon | Main processor running AGNOS and openpilot daemons. |
| **Network** | `wpa_supplicant` / Modem | Manages WiFi, Ethernet, and cellular connectivity [openpilot/common/hardware/comma/hardware.py:122-143](). |
| **Audio** | `Amplifier` Class | Controls audio routing and alerts (disabled on `mici` hardware) [openpilot/common/hardware/comma/hardware.py:73-75](). |
| **PCIe Bridge** | `Chestnut` (ASM2464) | External AMD GPU module managed by `hardwared` and `chestnut_state_thread` [openpilot/system/hardware/hardwared.py:43-84](), [openpilot/system/hardware/chestnut/monitoring.py:26-53](). |
| **Power/Thermal** | `ThermalBand` | Logic in `hardwared` defining `ok`, `overheated`, and `critical` thermal thresholds [openpilot/system/hardware/hardwared.py:92-106](). |

**Sources:** [openpilot/common/hardware/comma/hardware.py:34-143](), [openpilot/system/hardware/hardwared.py:86-107](), [openpilot/common/hardware/usb.py:4-10]()

---

## 3.1. Camera System

openpilot utilizes a multi-camera setup for road sensing and driver monitoring. Infrared (IR) LEDs provide driver monitoring illumination in low-light conditions, managed via sysfs brightness nodes through `set_ir_power` [openpilot/common/hardware/comma/hardware.py:110-120]().

For detailed information on the Spectra ISP pipeline, sensor drivers (OS04C10, OX03C10), VisionIPC frame distribution, and video encoding in `loggerd`, see [Camera System](#3.1).

**Sources:** [openpilot/common/hardware/comma/hardware.py:110-120]()

---

## 3.2. Hardware Communication and Panda

The Panda is the safety-critical microcontroller gateway between the SoC and the vehicle's CAN networks. Communication is handled via the `pandad` daemon, using USB/SPI protocols and Cap'n Proto serialization.

For detailed information on the Panda firmware, USB protocol, flashing utilities, and Cython bindings, see [Hardware Communication and Panda](#3.2).

**Sources:** [openpilot/system/manager/process_config.py:105-105]()

---

## 3.3. Firmware and System Updates

AGNOS is the custom Ubuntu-based operating system powering comma devices. It relies on an A/B partition redundancy scheme managed via `agnos.py` and manifest files to ensure safe over-the-air (OTA) updates.

For detailed information on the partition layout, `agnos.json` configurations, update daemons, and recovery mechanisms, see [Firmware and System Updates](#3.3).

**Sources:** [openpilot/system/hardware/tici/agnos.json:1-84]()

---

## 3.4. Sensors and GPS

The hardware suite includes an onboard IMU (gyroscope and accelerometer) managed by `sensord`, alongside GNSS sub-systems (`ubloxd`, `pigeond`, or `qcomgpsd`) for precise positioning and location fusion.

### Sensor Data Flow

The following diagram illustrates the path from physical sensors to openpilot messaging services.

```mermaid
graph LR
    subgraph "Hardware [Device Space]"
        MODEM_HW["Qualcomm Modem"]
        IMU_HW["I2C/SPI IMU"]
        UBLOX_HW["Ublox GNSS"]
        INPUT_HW["/dev/input/ (Touch)"]
    end

    subgraph "Daemons [Software Space]"
        QGPSD["qcomgpsd"]
        UBLOXD["ubloxd"]
        SENSORD["sensord"]
        HARDWARED["hardwared openpilot/system/hardware/hardwared.py"]
    end

    subgraph "Messaging [cereal Space]"
        GPS_MSG["gpsLocationExternal"]
        IMU_MSG["sensorEvents"]
        TOUCH_MSG["touch openpilot/cereal/services.py"]
    end
    
    MODEM_HW -- "Raw Data" --> QGPSD
    UBLOX_HW -- "Raw Data" --> UBLOXD
    IMU_HW -- "Raw Data" --> SENSORD
    INPUT_HW -- "Read Events" --> HARDWARED
    
    QGPSD --> GPS_MSG
    UBLOXD --> GPS_MSG
    SENSORD --> IMU_MSG
    HARDWARED -- "touch_thread" --> TOUCH_MSG
```

For detailed information on sensor stacks, IMU calibration, and GPS fusion, see [Sensors and GPS](#3.4).

**Sources:** [openpilot/system/manager/process_config.py:91-109](), [openpilot/system/hardware/hardwared.py:118-151](), [openpilot/cereal/services.py:24-30]()

---

## 3.5. Power, Thermal and Chestnut eGPU Hardware

`hardwared` governs system power, thermal bands, fan controls, and external hardware modules. For devices equipped with the Chestnut external AMD GPU module (ASM2464 bridge), `hardwared` and its sub-modules (`Chestnut`, `ChestnutStatus`, and `chestnut_state_thread`) monitor PCIe link health, power supply faults, and GPU temperatures [openpilot/system/hardware/hardwared.py:43-84](), [openpilot/system/hardware/chestnut/status.py:14-96](), [openpilot/system/hardware/chestnut/monitoring.py:26-53]().

For detailed information on thermal configurations, power monitoring, amplifier initialization, and Chestnut firmware flashing/monitoring scripts, see [Power, Thermal and Chestnut eGPU Hardware](#3.5).

**Sources:** [openpilot/system/hardware/hardwared.py:43-107](), [openpilot/system/hardware/chestnut/status.py:14-96](), [openpilot/system/hardware/chestnut/monitoring.py:26-53]()

---

## Child Pages
*   [Camera System](#3.1) — ISP processing, sensor drivers, and VisionIPC frame distribution.
*   [Hardware Communication and Panda](#3.2) — CAN interface, Panda firmware, and transport protocols.
*   [Firmware and System Updates](#3.3) — AGNOS operating system and A/B partition updates.
*   [Sensors and GPS](#3.4) — IMU stack, positioning, and GNSS daemons.
*   [Power, Thermal and Chestnut eGPU Hardware](#3.5) — Thermal management, power monitoring, and external GPU modules.

---

