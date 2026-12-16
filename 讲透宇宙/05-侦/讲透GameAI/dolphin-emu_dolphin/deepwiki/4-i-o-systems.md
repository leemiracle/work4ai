<!-- source: DeepWiki mcp.deepwiki.com · repo dolphin-emu/dolphin · page 4 I/O Systems · fetched 2026-11-12 -->

# I/O Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/Crypto/bn.cpp
- Source/Core/Common/Crypto/bn.h
- Source/Core/Common/Crypto/ec.cpp
- Source/Core/Common/Crypto/ec.h
- Source/Core/Core/IOS/ES/ES.cpp
- Source/Core/Core/IOS/ES/ES.h
- Source/Core/Core/IOS/ES/Formats.cpp
- Source/Core/Core/IOS/ES/Formats.h
- Source/Core/Core/IOS/ES/Identity.cpp
- Source/Core/Core/IOS/ES/NandUtils.cpp
- Source/Core/Core/IOS/ES/TitleContents.cpp
- Source/Core/Core/IOS/ES/TitleInformation.cpp
- Source/Core/Core/IOS/ES/TitleManagement.cpp
- Source/Core/Core/IOS/ES/Views.cpp
- Source/Core/Core/IOS/FS/FileSystemProxy.cpp
- Source/Core/Core/IOS/FS/FileSystemProxy.h
- Source/Core/Core/IOS/IOS.cpp
- Source/Core/Core/IOS/IOS.h
- Source/Core/Core/IOS/IOSC.cpp
- Source/Core/Core/IOS/IOSC.h
- Source/Core/Core/IOS/MIOS.cpp
- Source/Core/DiscIO/Volume.cpp
- Source/Core/DiscIO/Volume.h
- Source/Core/DiscIO/VolumeGC.cpp
- Source/Core/DiscIO/VolumeGC.h
- Source/Core/DiscIO/VolumeWad.cpp
- Source/Core/DiscIO/VolumeWad.h
- Source/Core/DiscIO/VolumeWii.cpp
- Source/Core/DiscIO/VolumeWii.h
- Source/UnitTests/Common/Crypto/EcTest.cpp

</details>



This page documents the input/output systems in Dolphin that emulate the hardware and operating system layer of the Nintendo Wii and GameCube. It covers IOS (Wii's Input/Output System), the device emulation layer, content management systems, and the hardware emulation components that enable Dolphin to interact with game media and peripherals.

## Overview of I/O Systems in Dolphin

Dolphin emulates several key I/O systems from both the Wii and GameCube:

1.  **IOS (Input/Output System)** - The Wii's operating system that runs on the ARM processor.
2.  **Device Emulation Layer** - Virtual devices like ES (Electronic Shop), FS (File System), and DI (Disc Interface).
3.  **Content Management** - Handling game titles, tickets, TMDs, and other content formats.
4.  **Disc I/O** - Interfaces for reading game media (discs, WAD files, etc.).
5.  **Cryptography** - Security systems for decrypting and verifying content.

These systems work together to provide the necessary infrastructure for games to run in the emulator environment.

## IOS Architecture

On a real Wii, IOS is a custom operating system that runs on the Starlet (ARM) coprocessor, providing hardware abstraction and system services for the main PowerPC processor. Dolphin emulates IOS through a high-level emulation (HLE) approach.

### Kernel and Device Management
The kernel is the core of IOS emulation, represented by `IOS::HLE::Kernel` and `IOS::HLE::EmulationKernel` classes. It manages the device map, which associates device paths (like `/dev/es`, `/dev/fs`) with device instances.

For details, see [IOS Emulation](#4.2).

```mermaid
graph TD
    subgraph "Code Entity Space"
        EK["IOS::HLE::EmulationKernel"]
        ED["IOS::HLE::EmulationDevice"]
        ES_D["IOS::HLE::ESDevice"]
        FS_D["IOS::HLE::FSDevice"]
        DI_D["IOS::HLE::DIDevice"]
    end

    subgraph "Natural Language Space"
        PPC["PowerPC CPU (Games)"]
        IPC["IPC Interface"]
        Devices["Device System"]
    end

    PPC -->|"IPC Commands"| IPC
    IPC --> EK
    EK -->|"Manages"| Devices
    Devices --> ED
    ED <|-- ES_D
    ED <|-- FS_D
    ED <|-- DI_D
    
    ES_D -->|"Path"| P1["/dev/es"]
    FS_D -->|"Path"| P2["/dev/fs"]
    DI_D -->|"Path"| P3["/dev/di"]
```
Sources:
- [Source/Core/Core/IOS/IOS.h:303-426]()
- [Source/Core/Core/IOS/IOS.cpp:542-624]()
- [Source/Core/Core/IOS/Device.h:20-50]()

## Content Management

Dolphin emulates the Wii's content management system, handling titles, tickets, TMDs (Title Metadata), and content files.

### Key Data Structures
- **TMD (Title Metadata)**: Contains information about the title, including its ID, required IOS version, and content records with SHA1 hashes.
- **Ticket**: Contains the encrypted Title Key and access rights.
- **Content**: The actual data files (e.g., apploader, main DOL, assets).

| Structure | Code Entity | Purpose |
| :--- | :--- | :--- |
| TMD Header | `IOS::ES::TMDHeader` | Metadata including Title ID and IOS version |
| Ticket | `IOS::ES::Ticket` | Security container for Title Keys |
| Content Record | `IOS::ES::Content` | Describes individual data files and their hashes |

Sources:
- [Source/Core/Core/IOS/ES/Formats.h:65-101]()
- [Source/Core/Core/IOS/ES/Formats.h:131-152]()

## ES Device (Electronic Shop)

The ES device is responsible for managing titles and handling digital rights. In Dolphin, it is implemented by `IOS::HLE::ESDevice` and `IOS::HLE::ESCore`.

```mermaid
classDiagram
    class ESCore {
        +ImportTicket()
        +ImportTmd()
        +DeleteTitle()
        +FindInstalledTMD()
    }
    class ESDevice {
        +LaunchTitle()
        +GetTitleDirectory()
        +FinishInit()
    }
    ESDevice *-- ESCore : uses
```
The `ESCore` handles the logic for title installation and management [Source/Core/Core/IOS/ES/ES.h:46-152](), while `ESDevice` handles the IPC interface and title launching [Source/Core/Core/IOS/ES/ES.cpp:111-143]().

Sources:
- [Source/Core/Core/IOS/ES/ES.h:46-152]()
- [Source/Core/Core/IOS/ES/ES.cpp:87-174]()

## Disc I/O System

Dolphin provides a unified interface for reading different types of game media through the `DiscIO` namespace. The `DiscIO::Volume` abstraction allows the emulator to treat GameCube discs, Wii discs, and WAD files through a common interface.

For details, see [Disc I/O](#4.1).

```mermaid
graph LR
    subgraph "DiscIO::Volume Hierarchy"
        V["DiscIO::Volume"]
        VGC["DiscIO::VolumeGC"]
        VWii["DiscIO::VolumeWii"]
        VWad["DiscIO::VolumeWAD"]
    end

    V <|-- VGC
    V <|-- VWii
    V <|-- VWad

    VGC -->|"Reads"| GCM["GameCube Image (.iso, .gcm)"]
    VWii -->|"Reads"| WII["Wii Image (.iso, .rvz, .wbfs)"]
    VWad -->|"Reads"| WAD["Wii Archive (.wad)"]
```
Sources:
- [Source/Core/DiscIO/Volume.h:40-164]()
- [Source/Core/DiscIO/VolumeGC.cpp:29-55]()
- [Source/Core/DiscIO/VolumeWii.cpp:37-159]()
- [Source/Core/DiscIO/VolumeWad.cpp:30-64]()

## Security and Cryptography

Dolphin implements the Wii's security system through the `IOSC` (IOS Crypto) class. This system is critical for verifying signatures on TMDs and tickets, as well as decrypting title content.

- **Common Keys**: Hardcoded keys used to decrypt tickets.
- **Title Keys**: Found in tickets, used to decrypt game content.
- **Signatures**: RSA and ECC signatures used to verify the authenticity of system files.

Sources:
- [Source/Core/Core/IOS/IOSC.h:20-100]()
- [Source/Core/Core/IOS/IOSC.cpp:98-133]()

## MIOS (GameCube Mode)

When a GameCube game is launched on a Wii, the system boots into MIOS, which resets hardware and remaps memory to match the GameCube configuration. Dolphin emulates this process through the `IOS::HLE::MIOS` implementation, ensuring the environment is correctly transitioned from Wii mode to GameCube mode.

Sources:
- [Source/Core/Core/IOS/MIOS.cpp:33-46]()
- [Source/Core/Core/IOS/ES/ES.cpp:354-391]()

---

