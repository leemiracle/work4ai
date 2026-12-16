<!-- source: DeepWiki mcp.deepwiki.com · repo DerekSelander/mobdevim · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mobdevim/misc/ExternalDeclarations.h](mobdevim/misc/ExternalDeclarations.h)
- [mobdevim/misc/helpers.h](mobdevim/misc/helpers.h)
- [mobdevim/process/ios_instruments_client.mm](mobdevim/process/ios_instruments_client.mm)
- [mobdevim/process/process.mm](mobdevim/process/process.mm)

</details>



## Purpose and Scope

This page provides a comprehensive technical glossary of key terms, data structures, macros, protocols, and subsystem identifiers used throughout the `mobdevim` codebase. Each entry maps high-level iOS engineering and jailbreak/developer concepts directly to their concrete implementations and code pointers within the repository.

---

## Core Device & Connection Terms

* **`AMDeviceRef`**  
  Opaque pointer to the primary device representation struct (`AMDevice`), encapsulating session state, USB/WiFi connection handles, lockdown connections, and device identifiers. Defined in `[mobdevim/misc/ExternalDeclarations.h:37-57]()`.

* **`InterfaceType`**  
  An enumeration defining the transport medium preference (`InterfaceTypeUSB`, `InterfaceTypeWIFI`, or `InterfaceTypeYOLODontCare`) used during device selection and discovery filtering. Defined in `[mobdevim/misc/ExternalDeclarations.h:102-106]()`.

* **`UDID`**  
  The unique device identifier string associated with an iOS device. In `mobdevim`, partial UDID matching is supported via `expectedPartialUDID` to filter devices during discovery. Defined in `[mobdevim/misc/helpers.h:133]()`.

* **`lockdownd`**  
  The system daemon running on iOS devices (`lockdownd`) responsible for device pairing, validation, session establishment, and spawning secure services via `AMDeviceSecureStartService`. Referenced across process connection flows in `[mobdevim/process/process.mm:23]()`.

* **`escrow bag`**  
  An encrypted data archive sent to `lockdownd` during secure service startup to authenticate and unlock device capabilities. Activated via the `@"UnlockEscrowBag": @YES` dictionary key. Defined in `[mobdevim/misc/helpers.h:71]()`.

* **`DDI` (Developer Disk Image)**  
  The developer disk image (`DeveloperDiskImage.dmg` and its signature file) that must be mounted on the device (`-I`) to unlock developer services like instruments (`com.apple.instruments.remoteserver`), process control, and location simulation. Handled in `[mobdevim/process/ios_instruments_client.mm:131]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["Device Discovery"]
        B["Secure Service Launch"]
        C["Transport Preference"]
    end
    subgraph CodeEntitySpace
        D["AMDCreateDeviceList"]
        E["AMDeviceSecureStartService"]
        F["InterfaceType"]
        G["AMDeviceRef"]
    end
    A --> D
    A --> G
    B --> E
    C --> F
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: `[mobdevim/misc/ExternalDeclarations.h:37-106]()`, `[mobdevim/misc/helpers.h:70-77]()`, `[mobdevim/process/ios_instruments_client.mm:114-137]()`*

---

## Services & Communication Subsystems

* **`AFC` (Apple File Connection)**  
  Protocol and file-transfer subsystem used to interact with application sandboxes and the device filesystem. Declared via `AFCConnectionRef`, `AFCFileDescriptorRef`, and related low-level file I/O APIs. Defined in `[mobdevim/misc/ExternalDeclarations.h:62-168]()`.

* **`House Arrest`**  
  A specialized lockdown service (`com.apple.afc.eatmydata` or similar proxy) that brokers AFC connections specifically into an installed application's container sandbox (used for `-y` yoink and `-s` send operations).

* **`DTX` (Developer Tools Transport)**  
  The binary protocol used by Xcode instruments to communicate with devices over `com.apple.instruments.remoteserver`. Implemented in `[mobdevim/process/ios_instruments_client.mm]()`.

* **`channel`**  
  An independent communication stream within the DTX protocol multiplexed over a single instruments service connection. Tracked via `cur_channel`. Defined in `[mobdevim/process/ios_instruments_client.mm:11]()`.

* **`message_aux_t`**  
  A serialization helper class used to construct argument payloads (integers, longs, objects, dictionaries) for DTX messages sent to the instruments server. Defined in `[mobdevim/process/ios_instruments_client.mm:26-78]()`.

* **`instruments remoteserver`**  
  The primary device service (`com.apple.instruments.remoteserver`) responsible for process listing, app launching, and performance monitoring. Connected in `[mobdevim/process/process.mm:23]()`.

* **`DVTSecureSocketProxy`**  
  An SSL-wrapped fallback service (`com.apple.instruments.remoteserver.DVTSecureSocketProxy`) used for instruments communication on newer iOS versions (iOS 14+). Implemented in `[mobdevim/process/process.mm:26]()`.

* **`debugserver`**  
  The remote debugging daemon (`com.apple.debugserver`) launched on the device to handle LLDB debugging sessions via socket proxying.

* **`AMS backup`**  
  Apple Mobile Sync backup subsystem providing programmatic device backups via `AMSInitialize` and `AMSBackupWithOptions`. Declared in `[mobdevim/misc/ExternalDeclarations.h:116-119]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["Instruments Protocol"]
        B["Payload Serialization"]
        C["File Transfer"]
    end
    subgraph CodeEntitySpace
        D["com.apple.instruments.remoteserver"]
        E["message_aux_t"]
        F["AFCConnectionRef"]
    end
    A --> D
    B --> E
    C --> F
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: `[mobdevim/misc/ExternalDeclarations.h:62-168]()`, `[mobdevim/process/process.mm:20-35]()`, `[mobdevim/process/ios_instruments_client.mm:26-78]()`*

---

## Architecture & CLI Runtime

* **`global_options`**  
  Global configuration structure (`option_params`) holding runtime state, CLI flag values, bundle identifiers, paths, and device selection criteria. Defined in `[mobdevim/misc/helpers.h:106-137]()`.

* **`actionFunc`**  
  Function pointer signature used in dispatch tables to map parsed command-line flags to their corresponding subsystem implementation functions.

* **`derror`**  
  A variadic logging macro that formats error messages to `stderr` with file and line annotations when verbose mode (`DSDEBUG`) is enabled. Defined in `[mobdevim/misc/helpers.h:59-68]()`.

* **`AMDStartService`**  
  A convenience macro wrapping `AMDeviceSecureStartService` with standard input dictionaries (`InvalidateOnDetach`, `CloseOnInvalidate`, `UnlockEscrowBag`) and error-checking. Defined in `[mobdevim/misc/helpers.h:70-77]()`.

* **`DSCOLOR / DSDEBUG / DSPLIST`**  
  Environment variables that control runtime output formatting: ANSI colorization (`DSCOLOR`), verbose debugging output (`DSDEBUG`), and property list formatting (`DSPLIST`). Documented in `[README.md:125-131]()`.

* **`wireless buddy flags`**  
  Configuration keys and authorization state markers (`WirelessHosts`, host UUIDs) used when pairing and connecting devices over Wi-Fi debugging (`-w`). Implemented in `[mobdevim/device/wifi_connect.m]()`.

---
*Sources: `[README.md:125-131]()`, `[mobdevim/misc/helpers.h:59-137]()`*

---

## Application & Device State Features

* **`SpringBoard`**  
  The iOS graphical home screen manager. Icon layout backup, restoration, and custom layouts (`-S asshole`) are managed via SpringBoard services. Implemented in `[mobdevim/springboard/springboardservices.m]()`.

* **`yoink`**  
  The feature (`-y`) that extracts an application's container sandbox contents to the local host machine using House Arrest and AFC traversal.

* **`WOMP.app / SBDummyTarget`**  
  Embedded dummy target applications extracted and installed transiently during LLDB debugging sessions to bootstrap the `debugserver` proxy workflow. Implemented in `[mobdevim/application/debug_application.m]()`.

* **`provisioning profile`**  
  Developer provisioning profiles installed on the device, queried and inspected via the `-P` command line option. Implemented in `[mobdevim/device/device_info.m]()`.

---
*Sources: `[README.md:82-95]()`, `[mobdevim/application/debug_application.m]()`, `[mobdevim/springboard/springboardservices.m]()`*