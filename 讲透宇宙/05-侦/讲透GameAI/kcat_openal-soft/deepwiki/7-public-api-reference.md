<!-- source: DeepWiki mcp.deepwiki.com · repo kcat/openal-soft · page 7 Public API Reference · fetched 2026-11-12 -->

# Public API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- al/eax/api.cpp
- al/eax/api.h
- al/eax/call.cpp
- al/eax/call.h
- al/eax/fx_slot_index.cpp
- al/eax/fx_slot_index.h
- alc/events.cpp
- alc/events.h
- alc/export_list.h
- alc/inprogext.h
- include/AL/al.h
- include/AL/alc.h
- include/AL/alext.h
- include/AL/efx.h
- modules/al.cppm
- modules/alc.cppm
- modules/alext.cppm
- modules/efx.cppm
- registry/scripts/genheaders.py
- registry/xml/al.xml

</details>



The OpenAL Soft public API surface provides a comprehensive interface for 3D spatial audio, environmental effects, and device management. While it maintains strict compatibility with the OpenAL 1.1 specification, it extends the standard with numerous "SOFT" extensions, EFX (Effects Extension), and a compatibility layer for EAX.

The API is exposed primarily through C-style headers, though modern C++20 module interfaces are also provided for streamlined integration in modern toolchains.

### API Surface Overview

The public surface is divided into three primary categories:
1.  **Core AL (Audio Library)**: Handles sound sources, buffers, and listener properties [include/AL/al.h:33-35]().
2.  **Core ALC (Audio Library Context)**: Manages device enumeration, context creation, and error state [include/AL/alc.h:33-35]().
3.  **Extensions**: Includes EFX for environmental audio [include/AL/efx.h:33-35](), and `alext.h` for OpenAL Soft-specific features like HRTF control and multi-channel formats [include/AL/alext.h:33-35]().

### Header Generation and Registry
The headers `al.h`, `alc.h`, `alext.h`, and `efx.h` are auto-generated from an XML registry [registry/xml/al.xml:1-10]() using a Python-based generation script [registry/scripts/genheaders.py:1-10](). This ensures consistency between the internal implementation and the public definitions.

For details on the core functions and the registry system, see **[AL and ALC Core API](#7.1)**.

### Extension System and EAX
OpenAL Soft utilizes a robust extension mechanism to provide features beyond the 1.1 specification. Extensions are typically accessed via `alGetProcAddress` or `alcGetProcAddress` [alc/export_list.h:35-80]().

*   **SOFT Extensions**: Defined in `alext.h`, these cover modern requirements like float32 formats, deferred updates, and device event notifications [include/AL/alext.h:84-200]().
*   **EAX Compatibility**: A specialized layer that emulates Creative EAX 2.0 through 5.0 by mapping EAX calls to equivalent EFX parameters [al/eax/api.h:48-118]().

For details on specific extensions and the EAX emulation layer, see **[Extensions and EAX](#7.2)**.

### Modern C++20 Interface
OpenAL Soft provides a C++20 module interface, allowing developers to `import` the API rather than using `#include`. These modules wrap the standard C declarations into named modules.

| Module Name | Corresponding Header | Purpose |
| :--- | :--- | :--- |
| `openal.al` | `al.h` | Core Audio Library [modules/al.cppm:98]() |
| `openal.alc` | `alc.h` | Context/Device Management [modules/alc.cppm:98]() |
| `openal.ext` | `alext.h` | Public Extensions [modules/alext.cppm:68]() |
| `openal.efx` | `efx.h` | Environmental Effects [modules/efx.cppm:62]() |

### API Entry Point Mapping
The following diagram illustrates how public API calls are routed through the export layer to the internal implementation.

**API Export Architecture**
```mermaid
graph TD
    subgraph "Public API Space"
        A["alSourcePlay"]
        B["alcOpenDevice"]
        C["alBufferDataStatic"]
    end

    subgraph "Export Layer (alc/export_list.h)"
        D["DeclareFuncAlias(alSourcePlay)"]
        E["DeclareFuncAlias(alcOpenDevice)"]
        F["DeclareFuncAlias(alBufferDataStatic)"]
    end

    subgraph "Implementation Space"
        G["al::Source::play"]
        H["alc::OpenDevice"]
        I["alBufferDataStatic (inprogext.h)"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
```
Sources: [alc/export_list.h:31-212](), [alc/inprogext.h:81-100]()

### Event System
OpenAL Soft includes an asynchronous event system (via `ALC_SOFT_events`) that allows applications to receive callbacks for device changes, such as when a device is disconnected or a new default device is available [alc/events.cpp:33-67]().

**Event Dispatch Logic**
```mermaid
graph LR
    subgraph "Code Entities"
        EC["alcEventControlSOFT"]
        ECB["alcEventCallbackSOFT"]
        GE["gEventsEnabled"]
        EV["alc::Event"]
    end

    EC -->|"Sets bits in"| GE
    ECB -->|"Registers"| EV
    EV -->|"Checks"| GE
    EV -->|"Invokes"| AppCallback["Application Callback"]
```
Sources: [alc/events.cpp:31-122](), [alc/events.h:1-20]()

---

### Related Pages
*   **[AL and ALC Core API](#7.1)**: Deep dive into standard headers and the XML registry.
*   **[Extensions and EAX](#7.2)**: Detailed reference for `alext.h` and EAX 2-5 compatibility.

Sources: [include/AL/al.h:1-100](), [include/AL/alc.h:1-100](), [include/AL/alext.h:1-150](), [include/AL/efx.h:1-100](), [modules/al.cppm:1-100](), [modules/alc.cppm:1-100](), [al/eax/api.h:1-120]()

---

