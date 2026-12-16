<!-- source: DeepWiki mcp.deepwiki.com · repo libimobiledevice/libimobiledevice · page 2 Core Library · fetched 2026-11-16 -->

# Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libimobiledevice/libimobiledevice.h](include/libimobiledevice/libimobiledevice.h)
- [include/libimobiledevice/lockdown.h](include/libimobiledevice/lockdown.h)
- [src/idevice.c](src/idevice.c)
- [src/idevice.h](src/idevice.h)
- [src/lockdown.c](src/lockdown.c)
- [src/lockdown.h](src/lockdown.h)

</details>



## Purpose and Scope

The Core Library provides the foundational components for all device communication in `libimobiledevice`. It handles device discovery, connection establishment across USB and network transports, service brokerage via `lockdownd`, property list (plist) communication, and cryptographic pairing/preferences management. 

Because this is a parent overview page, it summarizes the core subsystems and their interrelationships. For in-depth technical documentation, please refer to the child pages:
- **Device Discovery and Connections:** [Device Connectivity](#2.1)
- **Service Brokerage and Authentication:** [Lockdown Service](#2.2)
- **Serialization and Messaging Layer:** [Property List Communication](#2.3)
- **Pairing Records and Cryptography:** [User Preferences and Pairing](#2.4)

---

## 2.1 Device Connectivity

The device connectivity layer manages physical discovery and session transports for iOS devices. It defines core opaque handles such as `idevice_t` (representing a device) and `idevice_connection_t` (representing an active connection socket), along with multi-backend SSL/TLS support (`OpenSSL`, `GnuTLS`, and `MbedTLS`).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A["DeviceDiscovery"]
        B["ConnectionManagement"]
        C["SecureTransport"]
    end

    subgraph "CodeEntitySpace"
        D["idevice_get_device_list_extended()"]
        E["idevice_new_with_options()"]
        F["idevice_connect()"]
        G["idevice_connection_enable_ssl()"]
    end

    A --> D
    A --> E
    B --> F
    C --> G

    style A fill:#ffffff
    style B fill:#ffffff
    style C fill:#ffffff
    style D fill:#ffffff
    style E fill:#ffffff
    style F fill:#ffffff
    style G fill:#ffffff
```

Title: Device Connectivity Architecture

The subsystem supports asynchronous event subscriptions (`idevice_events_subscribe`) and synchronous enumeration, bridging USB (`usbmuxd`) and network connection types (`enum idevice_connection_type`) [include/libimobiledevice/libimobiledevice.h:76-146](). 

For full details on device discovery, connection flags, socket descriptors, and multi-backend SSL implementations, see [Device Connectivity](#2.1).

Sources: `include/libimobiledevice/libimobiledevice.h:63-146()`, `src/idevice.c:200-405()`, `src/idevice.h:62-100()`

---

## 2.2 Lockdown Service

The `lockdownd` service acts as the central service broker for iOS devices. Running on port 62078, it manages the initial handshake, pairing validation, session activation, and dynamic service discovery (launching specialized daemons like AFC or debugserver on-demand).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        H["ServiceBroker"]
        I["PairingHandshake"]
        J["SessionActivation"]
    end

    subgraph "CodeEntitySpace"
        K["lockdownd_client_new()"]
        L["lockdownd_client_new_with_handshake()"]
        M["lockdownd_start_service()"]
        N["lockdownd_pair()"]
    end

    H --> K
    H --> M
    I --> L
    I --> N

    style H fill:#ffffff
    style J fill:#ffffff
    style I fill:#ffffff
    style K fill:#ffffff
    style L fill:#ffffff
    style M fill:#ffffff
    style N fill:#ffffff
```

Title: Lockdown Service Client Operations

The `lockdownd_client_t` structure encapsulates property list communication over an active `idevice_t` handle [src/lockdown.h:32-40](). It handles error code mapping from native device responses (`lockdownd_error_t`) [include/libimobiledevice/lockdown.h:35-80]() and supports both legacy and wireless pairing protocols.

For details on pairing dialogs, escrow bags, session IDs, and service descriptors, see [Lockdown Service](#2.2).

Sources: `src/lockdown.c:55-145()`, `src/lockdown.h:32-40()`, `include/libimobiledevice/lockdown.h:35-103()`

---

## 2.3 Property List Communication

Higher-level communication across `libimobiledevice` relies heavily on structured property lists (`plist_t`). The property list service layer provides utility wrappers around raw socket clients to send and receive binary or XML plists seamlessly.

This subsystem provides raw service clients (`property_list_service_client_t`), device link service helpers, and formatting utilities used by all service daemons to transmit command dictionaries and parse responses.

For detailed documentation on serialization helpers, packet length framing, and debug logging functions, see [Property List Communication](#2.3).

Sources: `src/property_list_service.c:1-150()`, `src/property_list_service.h:1-50()`

---

## 2.4 User Preferences and Pairing

The `userpref` subsystem handles local persistence of pairing records, cryptographic keys, and X.509 certificates. Each paired host maintains a unique `HostID` and system-wide `SystemBUID` alongside generated root and host certificates.

Key responsibilities include:
- Storing pairing records in platform-specific configuration directories.
- Generating RSA/ECC certificates used during SSL handshakes.
- Managing modern wireless pairing mechanisms involving SRP-6a authentication, Ed25519 keys, and ChaCha20 encryption.

For storage paths, certificate generation workflows, and cryptographic routines, see [User Preferences and Pairing](#2.4).

Sources: `src/common/userpref.c:1-200()`, `src/common/userpref.h:1-60()`

---

