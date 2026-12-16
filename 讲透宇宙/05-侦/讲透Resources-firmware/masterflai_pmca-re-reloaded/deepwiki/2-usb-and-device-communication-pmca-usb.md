<!-- source: DeepWiki mcp.deepwiki.com · repo masterflai/pmca-re-reloaded · page 2 USB and Device Communication (pmca-usb) · fetched 2026-11-16 -->

# USB and Device Communication (pmca-usb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/macos-probe.yml](.github/workflows/macos-probe.yml)
- [crates/pmca-usb/Cargo.toml](crates/pmca-usb/Cargo.toml)
- [crates/pmca-usb/examples/macos_probe.rs](crates/pmca-usb/examples/macos_probe.rs)
- [crates/pmca-usb/src/discovery.rs](crates/pmca-usb/src/discovery.rs)
- [crates/pmca-usb/src/lib.rs](crates/pmca-usb/src/lib.rs)
- [crates/pmca-usb/src/mtp.rs](crates/pmca-usb/src/mtp.rs)

</details>



## Purpose and Scope

The `pmca-usb` crate serves as the hardware-integration and transport layer for PMCA-RE RELOADED, sitting directly on top of the hardware-independent `pmca-core` [crates/pmca-usb/Cargo.toml:10-10]. It handles low-level USB communication, device discovery, protocol framing (Mass-Storage, PTP/MTP, SCSI pass-through, and vendor-specific service protocols), and platform-specific driver binding (such as `winusb` on Windows and `IOUSBHost` captures on macOS).

As a parent page, this section outlines the high-level architecture of device communication. For in-depth technical specifications, implementation internals, and troubleshooting guides, refer to the individual child pages linked below.

```mermaid
graph TD
    A["FrontendClient"] --> B["CameraDiscovery"]
    B --> C["CameraMode"]
    C -->|MassStorage| D["MscDevice"]
    C -->|Mtp| E["MtpDevice"]
    C -->|Updater| F["SonyUpdaterCamera"]
    C -->|AppInstall| G["AppInstallCamera"]
    C -->|Senser| H["SenserDevice"]

    subcode["Code Entities"]
    style subcode fill:none,stroke:none
    classDef file fill:#f9f,stroke:#333,stroke-width:1px;
    
    B:::file
    D:::file
    E:::file
    F:::file
    G:::file
    H:::file
```
*Sources: [crates/pmca-usb/src/discovery.rs:11-23](), [crates/pmca-usb/src/lib.rs:55-88]()*

---

## 2.1. Device Discovery and Modes

Sony cameras expose distinct operating states depending on user actions, camera menus, or connection triggers. The discovery subsystem identifies attached hardware by querying USB vendor/product IDs and inspecting interface classes or OS driver bindings [crates/pmca-usb/src/discovery.rs:115-132].

The detected state is mapped to the `CameraMode` enum, which distinguishes between Mass-Storage, MTP, Firmware Updater, Application Install, and Vendor-Specific Senser modes [crates/pmca-usb/src/discovery.rs:27-40]. Discovery routines continuously poll or enumerate available USB devices to establish a session, handling timeout buffers and waiting states when a camera rests at its USB connection prompt [crates/pmca-usb/src/discovery.rs:105-109].

For comprehensive details on enumeration algorithms, candidate filtering, and mode-switching logic, see [Device Discovery and Modes](#2.1).

*Sources: [crates/pmca-usb/src/discovery.rs:1-158]()*

---

## 2.2. nusb Backend and macOS Capture

Low-level communication relies on the pure-Rust cross-platform `nusb` library, encapsulated behind the `UsbBackend` trait [crates/pmca-usb/Cargo.toml:17-17, crates/pmca-usb/src/lib.rs:11-14]. This abstraction allows protocol code to execute identically against physical endpoints or in-memory mock structures (`MockBackend`) during test cycles [crates/pmca-usb/src/lib.rs:11-14].

On macOS, standard mass-storage cameras are claimed automatically by the operating system's disk drivers, blocking direct userspace bulk endpoint access. The `macos_capture` module leverages `IOUSBHost` and `IOUSBLib` frameworks to capture the device from system drivers (requiring root elevation) and expose raw interfaces [crates/pmca-usb/src/lib.rs:37-39].

```mermaid
graph TD
    subgraph PlatformLayer["Platform Layer"]
        A["NusbBackend"] -->|CrossPlatform| B["nusb"]
        C["MacOSCapture"] -->|IOKit| D["IOUSBHost"]
    end
    
    subgraph Abstraction["Transport Abstraction"]
        B --> E["UsbBackend"]
        D --> E
    end

    classDef default stroke:#333,stroke-width:1px;
```
*Sources: [crates/pmca-usb/src/lib.rs:11-39](), [crates/pmca-usb/src/nusb_backend.rs:1-50]*

For deep dives into backend initialization, bulk transfer queues, `Link` abstractions, and macOS diagnostics, see [nusb Backend and macOS Capture](#2.2).

*Sources: [crates/pmca-usb/src/lib.rs:11-50](), [crates/pmca-usb/Cargo.toml:14-57]()*

---

## 2.3. Protocols: MSC, SCSI, Senser and Updater

Once a transport backend is bound, data is framed according to device mode specifications. Mass-storage devices use Bulk-Only Transport (CBW/CSW framing) via `msc` [crates/pmca-usb/src/lib.rs:15-16], while firmware updater routines and windows environments utilize SCSI pass-through direct commands to bypass OS storage restrictions [crates/pmca-usb/src/lib.rs:23-27].

PTP/MTP protocols coordinate container headers and parameters for session management [crates/pmca-usb/src/mtp.rs:1-5], tunneling application-installation handshakes and vendor-specific "senser" service payloads [crates/pmca-usb/src/lib.rs:18-20,75-76].

For detailed protocol structures, command codes, byte packing schemas, and payload handlers, see [Protocols: MSC, SCSI, Senser and Updater](#2.3).

*Sources: [crates/pmca-usb/src/lib.rs:15-32](), [crates/pmca-usb/src/mtp.rs:1-74]*

---

## 2.4. Windows Driver Handling (WinUSB)

Windows natively binds camera storage interfaces to `USBSTOR` and MTP interfaces to `WUDFWpdMtp`, which deny raw endpoint access required by service and updater modes [crates/pmca-usb/src/lib.rs:28-36]. 

The `winusb_install` module automates the temporary binding of WinUSB drivers to target interfaces [crates/pmca-usb/src/lib.rs:33-36]. It deploys temporary signed driver packages, manages registry bindings, executes sweeps, and cleans up configurations post-operation (substituting legacy manual tools like Zadig) [crates/pmca-usb/src/lib.rs:33-36]. Additionally, `wpd` facilitates alternative MTP operations without altering system drivers [crates/pmca-usb/src/lib.rs:28-32].

```mermaid
graph TD
    A["WindowsDevice"] -->|CheckDriver| B{"Is Usbstor / Wpd?"}
    B -->|Yes| C["winusb_install"]
    C -->|InstallPackage| D["WinUSB Driver Binding"]
    D --> E["Service / Updater Execution"]
    E --> F["Cleanup & Restore Original Driver"]

    classDef default stroke:#333,stroke-width:1px;
```
*Sources: [crates/pmca-usb/src/lib.rs:28-36](), [crates/pmca-usb/src/winusb_install.rs:1-50]*

For implementation specifics on driver installation helpers, catalog verification, unbinding logic, and WPD integration, see [Windows Driver Handling (WinUSB)](#2.4).

*Sources: [crates/pmca-usb/src/lib.rs:28-44](), [crates/pmca-usb/Cargo.toml:19-45]*

---

