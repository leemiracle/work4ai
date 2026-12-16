<!-- source: DeepWiki mcp.deepwiki.com · repo libimobiledevice/libimobiledevice · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/userpref.c](common/userpref.c)
- [common/userpref.h](common/userpref.h)
- [include/libimobiledevice/afc.h](include/libimobiledevice/afc.h)
- [include/libimobiledevice/libimobiledevice.h](include/libimobiledevice/libimobiledevice.h)
- [include/libimobiledevice/lockdown.h](include/libimobiledevice/lockdown.h)
- [src/afc.c](src/afc.c)
- [src/idevice.c](src/idevice.c)
- [src/idevice.h](src/idevice.h)
- [src/lockdown-cu.c](src/lockdown-cu.c)
- [src/lockdown.c](src/lockdown.c)
- [src/lockdown.h](src/lockdown.h)
- [tools/idevicebackup.c](tools/idevicebackup.c)
- [tools/idevicebackup2.c](tools/idevicebackup2.c)

</details>



This page defines key terms, jargon, abbreviations, and domain concepts specific to the `libimobiledevice` codebase. Understanding these terms is crucial for navigating the project's architecture, code, and documentation. Where applicable, code pointers are provided to illustrate their implementation or usage.

## UDID (Unique Device Identifier)

The UDID is a 40-character hexadecimal string that uniquely identifies an iOS device. It's a fundamental identifier used throughout `libimobiledevice` to target specific devices for communication and operations.

In the codebase, the UDID is often passed as a `char*` parameter to functions that interact with a specific device. For example, when subscribing to device events, the `idevice_event_t` structure contains the UDID of the device involved in the event [include/libimobiledevice/libimobiledevice.h:103](). Similarly, pairing records are stored and retrieved based on the device's UDID [common/userpref.h:67-68]().

Sources:
- [include/libimobiledevice/libimobiledevice.h:103]()
- [common/userpref.h:67-68]()

## lockdownd

`lockdownd` is a central service running on iOS devices that acts as a broker for all other services. It handles device pairing, authentication, session management, and service discovery. `libimobiledevice` communicates with `lockdownd` to establish secure connections and initiate other device services.

The `lockdownd` service is represented by the `lockdownd_client_t` type in `libimobiledevice` [include/libimobiledevice/lockdown.h:83](). The `lockdownd_client_new` function [include/libimobiledevice/lockdown.h:133-133]() creates a new client connection to this service. Error codes related to `lockdownd` operations are defined in `lockdownd_error_t` [include/libimobiledevice/lockdown.h:36-79](). The `lockdown_check_result` function [src/lockdown.c:159-181]() is used internally to parse responses from the `lockdownd` service.

```mermaid
graph TD
    A[Host Application] --> B{libimobiledevice API}
    B --> C[lockdownd_client_new()]
    C --> D[lockdownd_client_private]
    D -- "Establishes connection" --> E[iOS Device]
    E -- "Runs lockdownd service" --> F[lockdownd]
    F -- "Manages services" --> G[Other iOS Services (e.g., AFC, MobileBackup)]
    G -- "Returns service descriptor" --> D
    D -- "Uses service descriptor" --> B
```
**Diagram: `lockdownd` Interaction Flow**

Sources:
- [include/libimobiledevice/lockdown.h:36-79]()
- [include/libimobiledevice/lockdown.h:83]()
- [include/libimobiledevice/lockdown.h:133-133]()
- [src/lockdown.c:159-181]()

## AFC (Apple File Conduit)

AFC is a protocol used for accessing the file system on iOS devices. `libimobiledevice` provides an AFC client (`afc_client_t`) to perform operations like reading, writing, listing directories, and managing files on the device.

The AFC service is identified by the name `"com.apple.afc"` [include/libimobiledevice/afc.h:35](). The `afc_client_t` type [include/libimobiledevice/afc.h:95]() represents a client connection to this service. Functions like `afc_client_new` [include/libimobiledevice/afc.h:111]() and `afc_client_start_service` [include/libimobiledevice/afc.h:124]() are used to establish and manage AFC connections. The `afc_dispatch_packet` function [src/afc.c:175-212]() is a core internal function for sending AFC commands.

```mermaid
graph TD
    A[Host Application] --> B{libimobiledevice API}
    B --> C[afc_client_start_service()]
    C -- "Starts service via lockdownd" --> D[lockdownd]
    D -- "Returns service descriptor" --> C
    C --> E[afc_client_t]
    E -- "Sends AFC commands" --> F[iOS Device]
    F -- "Runs AFC service" --> G[AFC]
    G -- "File System Operations" --> H[Device File System]
```
**Diagram: AFC Service Interaction**

Sources:
- [include/libimobiledevice/afc.h:35]()
- [include/libimobiledevice/afc.h:95]()
- [include/libimobiledevice/afc.h:111]()
- [include/libimobiledevice/afc.h:124]()
- [src/afc.c:175-212]()

## Pair Record

A pair record is a collection of cryptographic keys and certificates exchanged between a host computer and an iOS device during the pairing process. This record allows the host to securely communicate with the device without requiring re-authentication for every connection. It typically includes the device's certificate, the host's certificate, a root certificate, a unique HostID, and a SystemBUID.

The `lockdownd_pair_record` structure [include/libimobiledevice/lockdown.h:85-91]() defines the components of a pair record. These records are managed by the `userpref` subsystem, with functions like `userpref_read_pair_record` [common/userpref.h:67]() and `userpref_save_pair_record` [common/userpref.h:68]() handling their persistence. The `pair_record_generate_keys_and_certs` function [common/userpref.h:71]() is responsible for generating the necessary cryptographic material.

Sources:
- [include/libimobiledevice/lockdown.h:85-91]()
- [common/userpref.h:67]()
- [common/userpref.h:68]()
- [common/userpref.h:71]()

## Escrow Bag

The escrow bag is a secure container used by iOS devices to store sensitive pairing information, particularly when a device is paired with a host. It's part of the secure pairing mechanism, ensuring that only authorized hosts can access the device's services. The `USERPREF_ESCROW_BAG_KEY` [common/userpref.h:44]() is a key used to identify the escrow bag within a pair record.

Sources:
- [common/userpref.h:44]()

## SystemBUID (System Build Unique Identifier)

The SystemBUID is a unique identifier for the host system. It's used in conjunction with the HostID as part of the pairing process to identify the host computer to the iOS device.

The `USERPREF_SYSTEM_BUID_KEY` [common/userpref.h:50]() defines the key for this identifier. The `userpref_read_system_buid` function [common/userpref.c:204-212]() is responsible for reading the SystemBUID from the host's configuration.

Sources:
- [common/userpref.h:50]()
- [common/userpref.c:204-212]()

## usbmuxd

`usbmuxd` (USB Multiplex Daemon) is a daemon running on the host computer that multiplexes connections to iOS devices over USB. It allows multiple applications to connect to different services on an iOS device simultaneously. `libimobiledevice` relies on `usbmuxd` for USB connectivity to devices.

The `idevice_events_subscribe` function [include/libimobiledevice/libimobiledevice.h:135]() uses `usbmuxd` to subscribe to device add/remove events. The `usbmux_event_cb` function [src/idevice.c:228-240]() is the callback that processes events received from `usbmuxd`.

Sources:
- [include/libimobiledevice/libimobiledevice.h:135]()
- [src/idevice.c:228-240]()

## DLMessage (DeviceLink Message)

While not explicitly defined as "DLMessage" in the provided snippets, the concept refers to the messages exchanged over the DeviceLink protocol, which is a low-level communication protocol used by Apple devices. In `libimobiledevice`, communication with services often involves sending and receiving property lists (plists) over a connection established via `lockdownd`. These plists encapsulate the commands and data for various services.

The `property_list_service` module handles the sending and receiving of these plist-based messages. For example, `lockdownd` operations involve sending requests and receiving responses as plists, which are then checked for errors using `lockdown_check_result` [src/lockdown.c:159-181]().

Sources:
- [src/lockdown.c:159-181]()

## ostrace

`ostrace` is a service on iOS devices that provides unified logging. It's a more modern logging system compared to `syslog_relay`. `libimobiledevice` can connect to this service to retrieve detailed system logs from the device.

This term is mentioned in the context of system monitoring tools, specifically `idevicesyslog`, which can select between `syslog_relay` and `ostrace` for log streaming.

Sources:
- No direct code citations for `ostrace` implementation were provided in the given snippets, but its mention in the context of `idevicesyslog` implies its role.

## OPACK (Open Packet)

OPACK is a custom binary serialization format used by some Apple services, particularly older ones. It's a compact way to represent data, often used for efficiency in low-level communication.

While not explicitly detailed in the provided snippets, the presence of `endianness.h` [src/afc.c:38]() and functions like `AFCPacket_to_LE` and `AFCPacket_from_LE` [src/afc.c:195-199]() in the AFC implementation suggests that AFC packets, which are a form of structured binary data, might be related to or inspired by such custom packet formats. These functions handle byte order conversions, which are critical for cross-platform binary communication.

Sources:
- [src/afc.c:38]()
- [src/afc.c:195-199]()

## TLV (Type-Length-Value)

TLV is a common encoding scheme for optional information elements in a protocol. Each data element is described by its type, length, and value. This allows for flexible and extensible protocols where new data elements can be added without breaking compatibility with older implementations.

Similar to OPACK, while not explicitly named "TLV" in the provided code, the structure of many low-level protocols on iOS devices, including AFC, often implicitly follows a TLV-like pattern for its data fields. The `AFCPacket` structure and its associated data handling in `src/afc.c` demonstrate a fixed header followed by variable-length data, which is a common characteristic of TLV-encoded messages.

Sources:
- No direct code citations for "TLV" were provided, but the concept is inherent in many binary protocol designs.

## SRP-6a (Secure Remote Password Protocol version 6a)

SRP-6a is a secure password-authenticated key exchange protocol. It allows a client and server to establish a shared secret key over an insecure channel without transmitting the password in plaintext, and it resists dictionary attacks. In `libimobiledevice`, SRP-6a is used for wireless pairing (Wi-Fi pairing) with iOS devices to establish a secure connection.

The `libimobiledevice` project bundles `libsrp6a-sha512` as a third-party dependency, indicating its use for cryptographic operations related to secure pairing.

Sources:
- Mentioned as a bundled 3rd_party code in the overall project description.

## Developer Disk Image

A developer disk image is a disk image (`.dmg`) file that contains developer tools and resources necessary for debugging and developing applications on an iOS device. When an iOS device is connected to Xcode, it mounts a developer disk image to enable advanced debugging features.

`libimobiledevice` provides the `ideviceimagemounter` tool to mount and unmount these developer disk images on a device. This functionality is crucial for developers who use `libimobiledevice` in their development workflows.

Sources:
- Mentioned in the context of `ideviceimagemounter` tool in the overall project description.