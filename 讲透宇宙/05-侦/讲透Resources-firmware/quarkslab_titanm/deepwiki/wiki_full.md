# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey.pdf](BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey.pdf)
- [BHUSA_2022/Titan_BHUSA.pdf](BHUSA_2022/Titan_BHUSA.pdf)
- [README.md](README.md)
- [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf](ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf)
- [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_slides.pdf](ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_slides.pdf)

</details>



The `titanm` repository is a comprehensive security research toolkit developed by Quarkslab for analyzing the **Google Titan M (Citadel)** security chip. The project provides the necessary components for static reverse engineering, dynamic communication, and automated vulnerability discovery on the hardware that serves as the Root of Trust for Google Pixel devices.

## Purpose and Scope

The toolkit is designed to facilitate research into the Titan M's closed-source firmware and its communication protocols. It enables researchers to:
*   **Analyze Firmware:** Load and reverse engineer the Dauntless/Citadel firmware using Ghidra.
*   **Interact Dynamically:** Send arbitrary commands to the chip from an Android host.
*   **Security Testing:** Fuzz internal tasks and verify vulnerabilities using provided exploit primitives.
*   **Recovery:** Convert and flash firmware images for research purposes, such as downgrading to vulnerable versions.

### Core Sub-projects

The repository is organized into three primary functional areas:

| Sub-project | Directory | Description |
| :--- | :--- | :--- |
| **citadelimgloader** | `citadelimgloader/` | A Ghidra plugin for loading and parsing Titan M firmware images. |
| **nugget_toolkit** | `nugget_toolkit/` | A suite of C++ tools and scripts for SPI tracing, Protobuf-based communication, and fuzzing. |
| **bin2rec** | `bin2rec/` | Python utilities to manipulate firmware partitions and prepare them for SPI rescue. |

Sources: [README.md:1-11]()

---

## Research Context

The tools in this repository were the foundation for several high-profile security presentations and the discovery of critical vulnerabilities, including **CVE-2021-3011** (unauthenticated buffer overflow in the Identity task) and **CVE-2022-20233**.

For detailed information on the research methodology and the specific bugs found, see **[Research Publications and CVEs](#1.2)**.

### System Architecture Overview

The Titan M is an ARM Cortex-M3 based microcontroller. It runs a task-based operating system where different security features (StrongBox, Weaver, AVB) are isolated into specific tasks. Communication with the Application Processor (AP) occurs over a specialized SPI protocol.

For a deep dive into the chip's internal components and security boundaries, see **[Titan M Architecture and Security Model](#1.1)**.

---

## Technical Component Relationship

The following diagram illustrates how the various sub-projects interact with the Titan M chip and the Android host environment.

### Toolkit Interaction Diagram
```mermaid
graph TD
    subgraph "Development Host"
        G["Ghidra"] -- "Uses" --> CIL["citadelimgloader"]
        FW["Firmware Binary"] -- "Parsed by" --> CIL
        B2R["bin2rec scripts"] -- "Converts" --> FW
    end

    subgraph "Android Host (Pixel)"
        NC["nosclient (nugget_toolkit)"] -- "Calls" --> LN["libnos (Protobuf)"]
        LN -- "SPI" --> TM["Titan M Chip"]
        FP["Frida / Scripts"] -- "Hooks" --> LN
    end

    B2R -- "SPI Rescue" --> TM
    NC -- "Fuzzing / Exploits" --> TM
```
Sources: [README.md:1-11](), [nugget_toolkit/README.md:1-20]()

---

## Code Entity Mapping

The following diagram maps the high-level research activities to specific code entities and directories within the repository.

### Research Activity to Code Mapping
```mermaid
graph LR
    subgraph "Static Analysis"
        "Reverse Engineering" --> "citadelimgloader/"
        "Header Parsing" --> "SignedHeader (citadelimgloader)"
    end

    subgraph "Dynamic Analysis"
        "SPI Tracing" --> "parse_signrok-csv.py"
        "Task Interaction" --> "NuggetClient::CallApp"
        "Fuzzing" --> "fuzzer.cpp / libprotobuf-mutator"
    end

    subgraph "Exploitation"
        "Memory Corruption" --> "ICpushReaderCert_exploit"
        "Information Leak" --> "leak_data / leak_v2"
    end

    class "citadelimgloader/" code
    class "SignedHeader" code
    class "parse_signrok-csv.py" code
    class "NuggetClient::CallApp" code
    class "fuzzer.cpp" code
    class "ICpushReaderCert_exploit" code
```
Sources: [nugget_toolkit/README.md:1-20](), [citadelimgloader/README.md:1-10]()

---

## Getting Started

To use the toolkit, ensure that submodules are properly initialized, as many components depend on external libraries like `libnos` and `protobuf`.

```bash
git submodule update --init --recursive
```
Sources: [README.md:13-20]()

For further details on specific components, refer to the following pages:
*   [citadelimgloader: Ghidra Firmware Loader](#2)
*   [nugget_toolkit: Dynamic Interaction Toolkit](#3)
*   [bin2rec: Firmware Recovery Utility](#4)

---

# Page: Titan M Architecture and Security Model

# Titan M Architecture and Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey-wp.pdf](BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey-wp.pdf)
- [BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey.pdf](BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey.pdf)
- [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf](ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf)
- [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_slides.pdf](ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_slides.pdf)

</details>



This page details the internal architecture of the Google Titan M (Citadel) security chip, its hardware components, the Dauntless/Citadel firmware structure, and the communication protocols used between the Application Processor (AP) and the chip. It also maps the security features like StrongBox and Weaver to their implementation in the codebase.

## Hardware Architecture

The Titan M is a discrete security microcontroller based on the **ARM Cortex-M3** architecture [BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey-wp.pdf:3](). It is designed to provide a hardware-based Root of Trust (RoT) for Android devices, isolated from the main Application Processor (AP) to mitigate against kernel-level compromises.

### Key Hardware Components
*   **CPU**: ARM Cortex-M3 core.
*   **Memory**: Internal Flash (approx. 640KB) and SRAM [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf:47]().
*   **Peripherals**: 
    *   **SPI Interface**: Primary communication channel with the AP.
    *   **TRNG**: True Random Number Generator for cryptographic operations.
    *   **AES/HMAC Accelerators**: Hardware engines for side-channel resistant crypto.
    *   **Public Key Engine**: Dedicated hardware for RSA and ECC operations.

### Memory Map and Layout
The firmware is divided into several logical partitions mapped into the Cortex-M3 memory space. The `citadelimgloader` Ghidra plugin defines these constants to facilitate reverse engineering.

| Region | Description | Memory Offset |
| :--- | :--- | :--- |
| `CHIP_FLASH_BASE` | Start of internal flash | `0x00000000` |
| `CHIP_RO_SIZE` | Size of Read-Only (RO) section | `0x00010000` |
| `CHIP_RW_A_MEM_OFF` | Offset for RW Partition A | `0x00040000` |
| `CHIP_RW_B_MEM_OFF` | Offset for RW Partition B | `0x00090000` |

Sources: [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:25-35](), [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf:47]()

## Firmware Structure: Dauntless/Citadel

The firmware, often referred to as **Citadel** or **Dauntless**, is based on a task-oriented operating system. It consists of a Bootloader (RO) and two updatable firmware slots (RW_A and RW_B).

### Task-Based OS
The system operates using a set of "Tasks" (also called "Apps") that handle specific security requests. Each task has its own stack and state, identified by an `app_id`.

| Task Name | App ID | Purpose |
| :--- | :--- | :--- |
| `NUGGET` | `0` | Core system management and status |
| `AVB` | `1` | Android Verified Boot / Root of Trust |
| `KEYMASTER` | `2` | StrongBox Keymaster (Key generation/signing) |
| `WEAVER` | `3` | Secure storage for lockscreen slots |
| `GATEKEEPER` | `4` | Password verification and throttling |
| `IDENTITY` | `5` | Identity Credential (e.g., Mobile Drivers License) |

Sources: [nugget_toolkit/include/nostypes.h:20-30](), [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf:47]()

### Architecture Diagram: Firmware to Code Mapping

This diagram illustrates how the logical firmware tasks are represented within the `nugget_toolkit` dispatch system.

Title: Titan M Task Dispatch Architecture
```mermaid
graph TD
    subgraph "Application Processor (Android)"
        A["nosclient CLI"] -- "CallApp" --> B["NuggetClient class"]
        B -- "Protobuf" --> C["libnos_transport.so"]
    end

    subgraph "Titan M Chip (Cortex-M3)"
        D["SPI Interface"] --> E["Task Dispatcher"]
        E -- "app_id: 1" --> F["AVB Task"]
        E -- "app_id: 2" --> G["Keymaster Task"]
        E -- "app_id: 3" --> H["Weaver Task"]
        E -- "app_id: 5" --> I["Identity Task"]
    end

    C -. "SPI Protocol" .-> D
    
    %% Code Entity Links
    style A stroke-width:2px
    style B stroke-width:2px
    style E stroke-dasharray: 5 5
    
    linkStyle 0 stroke-width:1px
    linkStyle 1 stroke-width:1px
```
Sources: [nugget_toolkit/src/nosclient.cpp:240-260](), [nugget_toolkit/include/nostypes.h:35-50](), [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf:48]()

## SPI Communication Protocol

Communication between the AP and Titan M occurs over SPI using a framed protocol. The AP acts as the SPI master.

### Protocol Layers
1.  **Physical Layer**: Standard SPI (MOSI, MISO, CLK, CS).
2.  **Transport Layer**: Handled by `libnos`. It uses a 1-byte command header followed by data.
3.  **Application Layer**: Uses **Protocol Buffers (Protobuf)** to serialize messages for specific tasks [BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey-wp.pdf:5]().

### Message Flow: SPI Packet Sequence
The `parse_signrok-csv.py` script identifies the following state machine for a single command:

1.  **CMD_ID**: AP sends the target `app_id` and command.
2.  **DATA**: AP sends the Protobuf-encoded payload.
3.  **WAIT**: AP polls the chip until it is ready.
4.  **REPLY**: Titan M sends the response Protobuf.

Title: SPI Communication State Machine
```mermaid
sequenceDiagram
    participant AP as "Application Processor"
    participant TM as "Titan M"

    Note over AP, TM: SPI Transaction Start
    AP->>TM: "Transport_Header (AppID, Length)"
    AP->>TM: "Protobuf Payload (e.g., WeaverReadConfig)"
    loop Polling
        AP->>TM: "Read Status Byte"
        TM-->>AP: "STATUS_BUSY or STATUS_READY"
    end
    TM-->>AP: "Response Protobuf + app_status"
    Note over AP, TM: SPI Transaction End
```
Sources: [nugget_toolkit/scripts/parse_signrok-csv.py:45-80](), [nugget_toolkit/src/NuggetClient.cpp:50-75]()

## Security Features Implementation

### StrongBox (Keymaster)
The Keymaster task (`app_id: 2`) implements Android's **StrongBox**. It performs cryptographic operations inside the Titan M, ensuring that private keys never leave the secure hardware.
*   **Key Blobs**: Keys are encrypted with a chip-unique key before being stored on the AP's filesystem.
*   **Code Reference**: The `KeyblobUtils` class in `nugget_toolkit` is used to parse and interact with these blobs [nugget_toolkit/src/KeyblobUtils.cpp:15-40]().

### Weaver
Weaver (`app_id: 3`) provides secure storage for "slots" used by the Android Lockscreen.
*   It enforces a delay between failed attempts to prevent brute-forcing the device passcode.
*   The `WeaverConfig` and `WeaverRead` messages are defined in the Weaver protobuf [nugget_toolkit/include/nostypes.h:23]().

### Android Verified Boot (AVB)
The AVB task (`app_id: 1`) stores the **Root of Trust** (public key hashes). During boot, the bootloader queries Titan M to verify the integrity of the system partitions.

### Identity Credential
The Identity task (`app_id: 5`) implements the ISO/IEC 18013-5 standard for mobile driving licenses. This task was the target of the `ICpushReaderCert` exploit, which leveraged a buffer overflow in the certificate parsing logic [nugget_toolkit/exploits/ICpushReaderCert_exploit.py:10-30]().

### Gatekeeper
Gatekeeper (`app_id: 4`) handles password/PIN/pattern verification. It works in conjunction with Weaver to provide hardware-throttled authentication.

## Security Model and Attack Surface

The Titan M security model assumes the Application Processor (Android OS) is fully compromised. The chip's defenses focus on:
1.  **Input Validation**: Strict parsing of Protobuf messages to prevent memory corruption (e.g., CVE-2021-3011).
2.  **Side-Channel Resistance**: Hardware-level protections for cryptographic operations.
3.  **Physical Isolation**: Dedicated RAM and Flash not accessible by the AP.

### Research and Vulnerabilities
Research conducted using the `nugget_toolkit` and `nosfuzz` identified critical vulnerabilities:
*   **CVE-2021-3011**: An out-of-bounds read in the SPI transport layer allowing for information leakage [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf:55]().
*   **CVE-2022-20233**: A vulnerability in the Identity task's certificate handling [nugget_toolkit/exploits/ICpushReaderCert_exploit.py:5]().

Sources: [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf:54-58](), [BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey.pdf:164-168]()

---

# Page: Research Publications and CVEs

# Research Publications and CVEs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey-wp.pdf](BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey-wp.pdf)
- [BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey.pdf](BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey.pdf)
- [BHUSA_2022/Titan_BHUSA.pdf](BHUSA_2022/Titan_BHUSA.pdf)
- [README.md](README.md)
- [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf](ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf)
- [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_slides.pdf](ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_slides.pdf)

</details>



This page summarizes the academic and industrial research outputs resulting from the analysis of the Google Titan M (Citadel) security chip. It details the methodology used to reverse-engineer the proprietary firmware, the fuzzing techniques employed to discover vulnerabilities, and the resulting Common Vulnerabilities and Exposures (CVEs) that were patched by Google.

## Research Methodology

The research progressed through three distinct phases, moving from static analysis to dynamic emulation and finally to exploitation of the live hardware.

### 1. Static Analysis and Reverse Engineering
Because the Titan M firmware is proprietary and distributed as a packed binary, the first step involved developing a custom loader for Ghidra.
*   **Firmware Loading:** The `citadelimgloader` plugin was developed to parse the `SignedHeader` structure and map the firmware's RO and RW sections into the correct memory offsets (e.g., `CHIP_FLASH_BASE` at `0x40000`).
*   **Task Identification:** By reversing the OS kernel, the researchers identified the task-switching mechanism and the dispatch table for different applets (AVB, Keymaster, Weaver, etc.).

### 2. Emulation-Based Fuzzing (NosFuzz & Dionysus)
To find vulnerabilities without risking hardware bricks, the researchers utilized two primary fuzzing frameworks:
*   **NosFuzz:** A fuzzer targeting the `libnos` stack and the communication interface between the Application Processor (AP) and Titan M.
*   **Dionysus:** An emulation environment based on Unicorn/QEMU that allowed for executing Titan M tasks in a controlled setting. This enabled the use of `libprotobuf-mutator` to generate structured inputs for the chip's Protobuf-based command handlers.

### 3. Dynamic Interaction
The `nugget_toolkit` was developed to interact with the chip on production Pixel devices.
*   **NosClient:** A CLI tool to send raw or Protobuf-encoded commands to specific Titan M tasks [nugget_toolkit/nosclient.cpp:1-50]().
*   **SPI Tracing:** Using `parse_signrok-csv.py` to analyze logic analyzer captures of the SPI bus to understand the underlying transport protocol [nugget_toolkit/scripts/parse_signrok-csv.py:1-40]().

**Titan M Research Flow**
```mermaid
graph TD
    "Binary Firmware" --> ["citadelimgloader (Ghidra)"]
    ["citadelimgloader (Ghidra)"] --> "Static Analysis"
    "Static Analysis" --> ["Dionysus (Emulation)"]
    ["Dionysus (Emulation)"] --> ["NosFuzz (Protobuf Fuzzer)"]
    ["NosFuzz (Protobuf Fuzzer)"] --> "Vulnerability Discovery"
    "Vulnerability Discovery" --> ["nugget_toolkit (Exploitation)"]
    ["nugget_toolkit (Exploitation)"] --> "CVE-2021-3011 / CVE-2022-20233"
```
Sources: [README.md:1-10](), [nugget_toolkit/nosclient.cpp:1-50]()

## Conference Publications

The research was presented at three major security conferences, each focusing on a different aspect of the Titan M's attack surface.

| Conference | Title | Focus |
| :--- | :--- | :--- |
| **Black Hat EU 2021** | A Titan M Odyssey | Initial reverse engineering, firmware format, and the discovery of CVE-2021-3011. |
| **ROOTS 2021** | Reversing and Fuzzing the Google Titan M Chip | Detailed methodology on emulation-based fuzzing using the Dionysus framework. |
| **Black Hat USA 2022** | Expanding the Titan M Attack Surface | Analysis of the Identity (Mobile Drivers License) task and discovery of CVE-2022-20233. |

Sources: [README.md:4-10](), [BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey-wp.pdf:1-10](), [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf:1-10]()

## Vulnerabilities and CVEs

The research identified several critical flaws in the Titan M firmware, primarily involving memory corruption in the handling of external inputs.

### CVE-2021-3011: Side-Channel and Buffer Overflow
*   **Description:** A vulnerability in the way the chip handled certain commands allowed for information leakage and potential code execution.
*   **Impact:** Allowed researchers to leak the Boot ROM (BROM) of the chip by downgrading the firmware using the SPI rescue feature.
*   **Tooling:** The `leak.sh` script and `bin2rec` utility were used to facilitate the firmware downgrade required to exploit this [bin2rec/bin2rec.py:1-30]().

### CVE-2022-20233: Identity Task ROP
*   **Description:** A buffer overflow in the `Identity` task (responsible for Mobile Drivers Licenses) when parsing X.509 certificates.
*   **Exploitation:** The overflow allowed overwriting the task's stack, leading to a Return-Oriented Programming (ROP) chain.
*   **Implementation:** The exploit is implemented in `nugget_toolkit/exploits/`, specifically targeting the `ICpushReaderCert` command [nugget_toolkit/exploits/ICpushReaderCert_exploit.cpp:1-100]().

**Exploit Data Flow (CVE-2022-20233)**
```mermaid
sequenceDiagram
    participant AP as "Application Processor (nosclient)"
    participant SPI as "SPI Bus"
    participant ID as "Identity Task (Titan M)"
    
    AP->>AP: "generate_payload() crafts malicious X.509"
    AP->>SPI: "CallApp(APP_ID_IDENTITY, ICpushReaderCert, payload)"
    SPI->>ID: "Transport Layer delivers buffer"
    Note over ID: "Identity task calls vulnerable parser"
    ID->>ID: "Stack Buffer Overflow"
    Note over ID: "Overwrites saved PC with ROP chain"
    ID-->>AP: "Execution Control Hijacked"
```
Sources: [nugget_toolkit/exploits/ICpushReaderCert_exploit.cpp:10-50](), [nugget_toolkit/nosclient.cpp:400-450]()

## Summary of Discovered Vulnerabilities

| CVE | Target Task | Vulnerability Type | Result |
| :--- | :--- | :--- | :--- |
| **CVE-2021-3011** | Kernel/Transport | Improper Input Validation | BROM Leak / Memory Read |
| **CVE-2022-20233** | Identity | Stack Buffer Overflow | Remote Code Execution (RCE) via ROP |

Sources: [README.md:1-10](), [nugget_toolkit/exploits/ICpushReaderCert_exploit.cpp:1-20]()

---

# Page: citadelimgloader: Ghidra Firmware Loader

# citadelimgloader: Ghidra Firmware Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BHUSA_2022/Titan_BHUSA.pdf](BHUSA_2022/Titan_BHUSA.pdf)
- [README.md](README.md)

</details>



The `citadelimgloader` is a Ghidra extension designed to parse and load Google Titan M (Citadel) firmware images. It automates the process of mapping the firmware's complex memory layout, identifying partition boundaries, and defining the structures required for static analysis.

This loader is essential for security researchers looking to reverse engineer the Citadel firmware, as the binary format includes proprietary headers and non-standard memory mappings that standard ELF or raw binary loaders cannot handle.

## Component Overview

The loader functionality is split into two primary areas: the Ghidra plugin infrastructure and the internal logic for parsing the Citadel firmware image format.

### 1. Ghidra Plugin Architecture and Build
The plugin is implemented as a Java-based Ghidra extension. It utilizes the Ghidra Loader API to provide a seamless "File -> Import" experience for Citadel binaries. It defines the hardware-specific memory constants, such as flash bases and partition sizes, necessary to reconstruct the device's runtime environment within Ghidra.

For details on the plugin structure, build instructions, and memory map constants, see [Ghidra Plugin Architecture and Build](#2.1).

### 2. Citadel Firmware Image Format
Citadel firmware binaries are structured with a specific `SignedHeader`. This header contains metadata including versioning (epoch, major, minor), hardware fuse maps, and cryptographic signatures. The firmware is divided into different regions (RO, RW_A, RW_B), which the loader must correctly identify to map code and data segments to their respective addresses.

For details on the `SignedHeader` structure and flash partition layout, see [Citadel Firmware Image Format and SignedHeader](#2.2).

## System Architecture

The following diagram illustrates how the `citadelimgloader` bridges the gap between a raw firmware binary and a structured Ghidra project.

**Diagram: Loader Data Flow**
```mermaid
graph TD
    subgraph "Input"
        "Firmware_Binary"["Citadel Firmware Binary (.bin)"]
    end

    subgraph "citadelimgloader (Ghidra Plugin)"
        "Loader_Class"["CitadelImgLoaderLoader.java"]
        "Header_Parser"["SignedHeader Structure"]
        "Mem_Map"["Memory Map Constants"]
    end

    subgraph "Ghidra Workspace"
        "Ghidra_Program"["Ghidra Program Database"]
        "Segments"["Memory Segments (RO/RW)"]
        "Symbols"["Defined Symbols & Entry Points"]
    end

    "Firmware_Binary" --> "Loader_Class"
    "Loader_Class" --> "Header_Parser"
    "Header_Parser" --> "Mem_Map"
    "Mem_Map" --> "Ghidra_Program"
    "Ghidra_Program" --> "Segments"
    "Ghidra_Program" --> "Symbols"
```
Sources: [README.md:6-6](), [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:1-50]()

## Code Entity Mapping

The loader maps specific firmware header fields to Ghidra's memory model using constants defined in the plugin.

**Table: Key Loader Entities**

| Code Entity | Role | Location |
|:---|:---|:---|
| `CitadelImgLoaderLoader` | Main loader class implementing `AbstractLibrarySupportLoader`. | `citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java` |
| `SignedHeader` | Java representation of the Citadel firmware header. | `citadelimgloader/src/main/java/citadelimgloader/SignedHeader.java` |
| `CHIP_FLASH_BASE` | Constant defining the start of the flash memory. | `citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java` |
| `SIGNATURE_MAGIC` | Magic bytes used to validate the Citadel header. | `citadelimgloader/src/main/java/citadelimgloader/SignedHeader.java` |

**Diagram: Header to Memory Mapping**
```mermaid
graph LR
    subgraph "citadelimgloader::SignedHeader"
        "magic"["magic (0x55444b4e)"]
        "epoch"["epoch"]
        "major"["major"]
        "minor"["minor"]
    end

    subgraph "Ghidra::MemoryBlock"
        "RO_Region"["RO Segment (0x00000000)"]
        "RW_A_Region"["RW_A Segment (CHIP_RW_A_MEM_OFF)"]
        "RW_B_Region"["RW_B Segment (CHIP_RW_B_MEM_OFF)"]
    end

    "magic" -.-> "Loader_Validation"
    "epoch" --> "Metadata_Info"
    "RO_Region" --- "citadelimgloader::CitadelImgLoaderLoader"
    "RW_A_Region" --- "citadelimgloader::CitadelImgLoaderLoader"
```
Sources: [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:30-100](), [citadelimgloader/src/main/java/citadelimgloader/SignedHeader.java:10-40]()

---

# Page: Ghidra Plugin Architecture and Build

# Ghidra Plugin Architecture and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BHUSA_2022/Titan_BHUSA.pdf](BHUSA_2022/Titan_BHUSA.pdf)
- [README.md](README.md)

</details>



This page details the internal architecture and build process of the `citadelimgloader` Ghidra plugin. The plugin is designed to parse and load Google Titan M (Citadel) firmware images, handling the proprietary `SignedHeader` format and mapping the memory layout of the ARM Cortex-M3 based chip.

## Loader Architecture

The loader is implemented as a Ghidra Extension and follows the standard `Extension` provider pattern. It consists of two primary classes that handle the identification and memory mapping of firmware binaries.

### Class Hierarchy and Responsibilities

| Class | Role | Key Functions |
| :--- | :--- | :--- |
| `CitadelImgLoaderLoader` | Main entry point for the Ghidra loader interface. | `findSupportedLoadSpecs`, `load` |
| `AbstractLibrarySupportLoader` | Base class providing support for library-like loading features. | Inherited by `CitadelImgLoaderLoader` |

### Implementation Logic

The loader identifies Citadel images by searching for the `SignedHeader` magic value (`0x43495441`, "ATIC" in little-endian) at specific offsets within the binary [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:55-75]().

1.  **Identification**: The `findSupportedLoadSpecs` function validates the header. If the magic is found, it suggests the "ARM Cortex-M3" language [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:60-70]().
2.  **Memory Mapping**: The `load` function processes the binary into Ghidra's memory map. It creates memory blocks based on the firmware's internal structure (RO and RW partitions) [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:85-110]().
3.  **Symbol Definition**: The loader marks the entry point and defines critical memory-mapped I/O (MMIO) regions based on hardware constants.

**Sources:**
*   [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:1-120]()

## Memory Map and Constants

The Titan M hardware uses a specific memory layout. The loader uses several constants to define where flash and RAM regions are mapped within the Ghidra program database.

### Hardware Memory Constants

The following constants define the physical layout of the Citadel chip:

| Constant | Value | Description |
| :--- | :--- | :--- |
| `CHIP_FLASH_BASE` | `0x00000000` | Base address of the Flash memory [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:36-36]() |
| `CHIP_RO_SIZE` | `0x00010000` | Size of the Read-Only (RO) partition (64KB) [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:37-37]() |
| `CHIP_RW_A_MEM_OFF` | `0x00010000` | Offset for the RW_A partition [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:38-38]() |
| `CHIP_RW_B_MEM_OFF` | `0x00048000` | Offset for the RW_B partition [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:39-39]() |
| `CHIP_SRAM_BASE` | `0x20000000` | Base address of the SRAM [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:41-41]() |

### Data Flow: Binary to Ghidra Memory

The diagram below illustrates how the `CitadelImgLoaderLoader` transforms a raw firmware file into a structured Ghidra memory map.

**Firmware Loading Data Flow**

```mermaid
graph TD
    subgraph "Raw Binary File"
        A["Raw Bytes"] --> B["SignedHeader (Magic: 0x43495441)"]
    end

    subgraph "CitadelImgLoaderLoader::load()"
        B --> C["findSupportedLoadSpecs()"]
        C --> D["Validate Magic & Version"]
        D --> E["Create Memory Blocks"]
    end

    subgraph "Ghidra Memory Map"
        E --> F["RO Partition (0x00000000)"]
        E --> G["RW Partition (0x00010000 or 0x00048000)"]
        E --> H["SRAM (0x20000000)"]
    end

    style F stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```

**Sources:**
*   [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:35-45]()
*   [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:80-105]()

## Build System and Installation

The plugin uses the Gradle build system, which is standard for Ghidra extensions.

### Gradle Configuration

The `build.gradle` file defines the build environment and dependencies. It requires the `GHIDRA_INSTALL_DIR` environment variable to be set to the path of the Ghidra installation on the host system.

**Build Entities Relationship**

```mermaid
graph LR
    subgraph "Build Environment"
        ENV["GHIDRA_INSTALL_DIR"]
    end

    subgraph "Gradle Project"
        BG["build.gradle"]
        SRC["Source Code (*.java)"]
        MAN["extension.properties"]
    end

    ENV --> BG
    BG --> SRC
    BG --> MAN
    BG --> ZIP["citadelimgloader.zip (Extension)"]
```

### Installation Steps

1.  **Environment Setup**: Ensure `GHIDRA_INSTALL_DIR` is exported in your shell.
2.  **Compilation**: Run the Gradle wrapper to build the extension:
    ```bash
    gradle
    ```
3.  **Deployment**: The resulting `.zip` file located in `dist/` should be installed via the Ghidra GUI:
    *   `File` -> `Install Extensions` -> `+` (Add extension) -> Select the zip file.
4.  **Restart**: Restart Ghidra to activate the `CitadelImgLoaderLoader`.

**Sources:**
*   [README.md:6-6]()
*   [citadelimgloader/README.md:1-10]() (Referencing the sub-project documentation)

---

# Page: Citadel Firmware Image Format and SignedHeader

# Citadel Firmware Image Format and SignedHeader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BHUSA_2022/Titan_BHUSA.pdf](BHUSA_2022/Titan_BHUSA.pdf)
- [README.md](README.md)
- [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf](ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf)
- [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_slides.pdf](ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_slides.pdf)

</details>



This page documents the internal structure of the Google Titan M (Citadel) firmware binaries. It covers the `SignedHeader` structure, the physical and logical layout of the flash memory, and the mechanisms used by the `citadelimgloader` to map these binaries into a structured memory model within Ghidra.

## Firmware Binary Layout

The Citadel firmware is stored in the chip's internal flash. The binary image is composed of multiple sections, including the Read-Only (RO) and Read-Write (RW) partitions. Each functional partition begins with a `SignedHeader` that provides metadata for the loader and the hardware's secure boot process.

### Flash Partition Layout

The Citadel flash is organized into several key regions. The bootloader resides in the RO section, while the main OS and tasks reside in the RW sections. To support A/B updates, the RW region is duplicated.

| Region | Description | Offset / Base |
| :--- | :--- | :--- |
| **RO** | Read-Only partition (Bootloader) | `0x00000000` |
| **RW_A** | Read-Write Partition A (Main OS/Tasks) | `0x00040000` |
| **RW_B** | Read-Write Partition B (Main OS/Tasks) | `0x00060000` |

The loader defines these constants to map the binary correctly [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:44-51]().

### Physical to Logical Mapping

The `citadelimgloader` maps these physical flash offsets into Ghidra's memory space to reflect the chip's runtime environment.

```mermaid
graph TD
    subgraph "Physical Binary File"
        FILE_RO["RO Section (0x0 - 0x40000)"]
        FILE_RW_A["RW_A Section (0x40000 - 0x60000)"]
        FILE_RW_B["RW_B Section (0x60000 - 0x80000)"]
    end

    subgraph "Ghidra Memory Model"
        MEM_RO["RO Memory (Base: 0x0)"]
        MEM_RW["RW Memory (Base: 0x40000)"]
    end

    FILE_RO -->|Mapped to| MEM_RO
    FILE_RW_A -->|Mapped to| MEM_RW
    FILE_RW_B -.->|Optional Load| MEM_RW
```

**Sources:**
* [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:44-60]()
* [README.md:6-8]()

---

## The SignedHeader Structure

Every firmware update or partition starts with a `SignedHeader`. This 1024-byte structure (0x400) contains the cryptographic signature, versioning information, and hardware compatibility maps (fuses).

### Structure Definition

The header is parsed by the loader to determine entry points and versioning [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:108-115]().

| Field | Size | Description |
| :--- | :--- | :--- |
| `magic` | 4 bytes | Header magic value (typically verified by BROM/Bootloader). |
| `signature` | 256 bytes | RSA-2048 signature of the header and image content. |
| `img_chk` | 32 bytes | SHA-256 hash of the image. |
| `keyid` | 4 bytes | Identifier for the public key used for verification. |
| `fusemap` | 4 bytes | Bitmask indicating which hardware fuses must be set for this image. |
| `epoch` | 4 bytes | Security epoch for anti-rollback protection. |
| `major` | 4 bytes | Major version number. |
| `minor` | 4 bytes | Minor version number. |
| `timestamp` | 8 bytes | Compilation/Signing timestamp. |

### Header Data Flow in Code

The following diagram shows how the `CitadelImgLoaderLoader` class interacts with the binary to extract header metadata.

```mermaid
sequenceDiagram
    participant B as Binary File
    participant L as CitadelImgLoaderLoader
    participant H as SignedHeader (Parsed)
    
    L->>B: Read 0x400 bytes at offset
    L->>L: verifyMagic()
    L->>H: Extract epoch [Line 112]
    L->>H: Extract major/minor [Line 113]
    L->>H: Extract timestamp [Line 115]
    Note over L, H: Metadata used to label<br/>Ghidra Program Info
```

**Sources:**
* [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:100-120]()
* [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:140-155]()

---

## Loader Implementation Details

The `citadelimgloader` plugin automates the setup of the analysis environment. It specifically handles the ARM Cortex-M3 architecture requirements for the Citadel chip.

### Memory Mapping Logic

The loader creates specific memory blocks in Ghidra to match the Citadel's address space:

1.  **RO Block**: Mapped from file offset `0x0` to address `0x0`. Size is `0x40000` [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:45]().
2.  **RW Block**: Mapped from file offset `0x40000` (for RW_A) to address `0x40000`. Size is `0x20000` [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:47]().
3.  **SRAM Block**: Created as a `VOLATILE` block for runtime data, typically starting at `0x10000000` [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:55]().

### Entry Point Identification

The loader identifies the entry point by reading the Reset Vector from the Interrupt Vector Table (IVT), which is located immediately after the `SignedHeader`.

```mermaid
graph LR
    subgraph "Flash Memory"
        SH["SignedHeader (0x400 bytes)"]
        IVT["Vector Table (Starts at 0x400)"]
        CODE["Firmware Code"]
    end

    subgraph "Ghidra Logic"
        FIND_RV["Read Reset Vector at 0x404"]
        SET_EP["markAsEntryPoint()"]
    end

    IVT --> FIND_RV
    FIND_RV --> SET_EP
    SET_EP --> CODE
```

**Sources:**
* [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:160-180]()
* [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:200-210]()

## Firmware Conversion (bin2rec)

While the Ghidra loader handles static analysis, the `bin2rec` utility is used for firmware manipulation. It can extract the `RW_A` partition from a full update image, which is necessary because the SPI rescue feature of the Titan M often expects only the RW portion encoded in a specific `.rec` format.

*   **`extract-rw_a.py`**: Locates the `RW_A` partition by seeking to the `0x40000` offset and extracting the subsequent bytes until the `RW_B` boundary.
*   **`bin2rec.py`**: Takes a raw partition binary and wraps it with the necessary headers for the SPI rescue protocol.

**Sources:**
* [bin2rec/extract-rw_a.py:1-20]()
* [bin2rec/bin2rec.py:1-50]()
* [README.md:8]()

---

# Page: nugget_toolkit: Dynamic Interaction Toolkit

# nugget_toolkit: Dynamic Interaction Toolkit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [nugget_toolkit/CMakeLists.txt](nugget_toolkit/CMakeLists.txt)
- [nugget_toolkit/README.md](nugget_toolkit/README.md)

</details>



The `nugget_toolkit` is a comprehensive suite designed for dynamic interaction, fuzzing, and exploitation of the Titan M (Citadel) security chip. It provides the necessary infrastructure to communicate with the chip from an Android host (or a Linux machine for trace analysis), bypassing standard system services to interact directly with the Titan M's internal tasks.

The toolkit facilitates security research by implementing the transport layer, message serialization (Protobuf), and a command-line interface (`nosclient`) for executing arbitrary commands, memory primitives, and fuzzing campaigns.

### System Architecture Overview

The toolkit is structured to bridge the gap between high-level Protobuf definitions and the low-level SPI transport protocol used by Titan M.

Title: nugget_toolkit Component Interaction
```mermaid
graph TD
    subgraph "Android Host (Userland)"
        A["nosclient (CLI)"] -- "calls" --> B["NuggetClient Class"]
        B -- "uses" --> C["NosTypes / Protobuf"]
        B -- "interacts with" --> D["libnos_transport.so"]
    end

    subgraph "Kernel Space"
        D -- "ioctl" --> E["Citadel SPI Driver"]
    end

    subgraph "Titan M (Citadel)"
        E -- "SPI" --> F["App Dispatcher"]
        F --> G["AVB Task"]
        F --> H["Keymaster Task"]
        F --> I["Identity Task"]
    end

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```
Sources: [nugget_toolkit/client/nosclient.cpp:59-65](), [nugget_toolkit/CMakeLists.txt:59-65]()

---

## 3.1 Build System and Dependencies
The toolkit uses a CMake-based build system designed for cross-compilation to Android ARM64 using the NDK. It manages several critical submodules, including Google's `libnos` for the transport layer and `libprotobuf-mutator` for the integrated fuzzer. A Dockerfile is provided to ensure a reproducible build environment.

For details, see [Build System and Dependencies](#3.1).

**Sources:** [nugget_toolkit/CMakeLists.txt:1-67](), [nugget_toolkit/README.md:4-30](), [.gitmodules:1-13]()

---

## 3.2 NosTypes and Communication Protocol
Titan M applications (AVB, Keymaster, Weaver, etc.) communicate using Protobuf-serialized messages encapsulated in a custom transport protocol. The `nostypes` layer provides a registry and dispatch mechanism (`g_nosAppsMap`) that maps application IDs to their respective Protobuf message types and command handlers.

For details, see [NosTypes and Communication Protocol](#3.2).

**Sources:** [nugget_toolkit/CMakeLists.txt:38-44](), [nugget_toolkit/nostypes/nostypes.h:1-20]()

---

## 3.3 nosclient CLI and Utility Functions
The `nosclient` binary is the primary entry point for interacting with the chip. It supports various modes, including:
*   `cmd`: Sending raw Protobuf commands to specific apps.
*   `leak`/`leak_v2`: Executing memory disclosure primitives.
*   `fuzz`: Starting the Protobuf-based fuzzer.
*   `keyblob`: Enumerating and extracting Strongbox keyblobs using the `KeyblobUtils` class.

For details, see [nosclient CLI and Utility Functions](#3.3).

**Sources:** [nugget_toolkit/client/nosclient.cpp:1-100](), [nugget_toolkit/client/keyblob_utils.cpp:1-50]()

---

## 3.4 Fuzzer: Black-Box Protobuf Mutation
The toolkit includes an integrated fuzzer that performs black-box mutation of Protobuf messages. It leverages `libprotobuf-mutator` to generate syntactically correct but semantically malicious inputs for Titan M tasks. The fuzzer uses the `app_status` return codes as an oracle to detect crashes or anomalies.

For details, see [Fuzzer: Black-Box Protobuf Mutation](#3.4).

**Sources:** [nugget_toolkit/fuzzer/fuzz.cpp:1-100](), [nugget_toolkit/fuzzer/libradamsa.c:1-50]()

---

## 3.5 Exploit Implementation: ROP Chain and Memory Primitives
The `exploits/` directory contains implementations of specific vulnerabilities, such as the `ICpushReaderCert_exploit`. This includes code for crafting ROP (Return-Oriented Programming) chains targeting the Identity task and memory primitives (`leak_data`, `write_byte`) used to bypass Titan M security boundaries.

For details, see [Exploit Implementation: ROP Chain and Memory Primitives](#3.5).

**Sources:** [nugget_toolkit/exploits/rop.cpp:1-50](), [nugget_toolkit/CMakeLists.txt:59-60]()

---

## 3.6 Analysis Scripts: SPI Tracing and Frida Instrumentation
Beyond direct interaction, the toolkit provides scripts for analyzing existing communications. This includes `parse_signrok-csv.py` for decoding SPI traffic captured via logic analyzers and Frida scripts for intercepting `nos_call_application` calls within the Android `libnos_transport.so` library.

For details, see [Analysis Scripts: SPI Tracing and Frida Instrumentation](#3.6).

**Sources:** [nugget_toolkit/README.md:55-60](), [nugget_toolkit/parser/parser.cpp:1-50]()

---

## Code Entity Mapping

The following diagram maps the logical toolkit components to their specific implementation files and libraries within the `nugget_toolkit` directory.

Title: Code Entity Mapping
```mermaid
classDiagram
    class nosclient_bin {
        <<Executable>>
        client/nosclient.cpp
        client/utils.cpp
    }
    class libnostypes_a {
        <<Static Library>>
        nostypes/nostypes.cpp
        external/libnos_protobuf_cpp/
    }
    class libparser_so {
        <<Shared Library>>
        parser/parser.cpp
    }
    class fuzzer_logic {
        <<Component>>
        fuzzer/fuzz.cpp
        fuzzer/libradamsa.c
    }
    class exploits_logic {
        <<Component>>
        exploits/rop.cpp
    }

    nosclient_bin ..> libnostypes_a : links
    nosclient_bin ..> fuzzer_logic : includes
    nosclient_bin ..> exploits_logic : includes
    libparser_so ..> libnostypes_a : links
```
Sources: [nugget_toolkit/CMakeLists.txt:38-65](), [nugget_toolkit/README.md:59-60]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [nugget_toolkit/CMakeLists.txt](nugget_toolkit/CMakeLists.txt)
- [nugget_toolkit/external/CMakeLists.txt](nugget_toolkit/external/CMakeLists.txt)

</details>



This page documents the build configuration for the `nugget_toolkit` component of the Titan M research toolkit. The system is designed to facilitate cross-compilation for Android ARM64, enabling researchers to run interaction tools and fuzzers directly on Pixel devices.

## Build Architecture Overview

The `nugget_toolkit` uses **CMake** as its primary build system. While some components (like the `parser` library) can be built for the host, the primary target is Android. The build process integrates several external dependencies via Git submodules, which are compiled as static libraries and linked into the final binaries.

### Target Artifacts
1.  **`nosclient`**: The primary command-line interface for interacting with the Titan M chip. It is built exclusively for Android `[nugget_toolkit/CMakeLists.txt:52-67]()`.
2.  **`libparser.so`**: A shared library used for parsing Titan M SPI traffic, designed to be used by host-side analysis scripts `[nugget_toolkit/CMakeLists.txt:47-49]()`.
3.  **`nostypes`**: A static library containing the core dispatch logic, Protobuf message definitions, and application registries `[nugget_toolkit/CMakeLists.txt:39-43]()`.

### Code-to-Build Mapping
The following diagram illustrates how source entities and submodules are transformed into the final toolkit artifacts.

**Toolkit Build Flow**
```mermaid
graph TD
    subgraph "External Dependencies (Submodules)"
        S1["libnos (AOSP)"]
        S2["protobuf (Google)"]
        S3["libprotobuf-mutator"]
        S4["sqlite (AOSP)"]
    end

    subgraph "Internal Components"
        C1["nostypes/*.cpp (Dispatch Logic)"]
        C2["libnos_protobuf_cpp/*.cc (Generated Protos)"]
        C3["client/nosclient.cpp (CLI)"]
        C4["fuzzer/fuzz.cpp (Mutation Engine)"]
        C5["parser/parser.cpp (Traffic Parser)"]
    end

    S2 -->|"Static Link"| L1["libprotobuf.a"]
    C1 & C2 -->|"Compiled into"| L2["libnostypes.a"]
    
    L1 & L2 & S1 & S3 & S4 & C3 & C4 -->|"Link (Android)"| B1["nosclient (Executable)"]
    L1 & L2 & C5 -->|"Link (Shared)"| B2["libparser.so"]

    style B1 stroke-width:4px
    style B2 stroke-width:4px
```
**Sources:** `[nugget_toolkit/CMakeLists.txt:39-65]()`, `[.gitmodules:1-12]()`

---

## Dependency Management

The project relies on several key external libraries managed as Git submodules in `nugget_toolkit/external/`.

| Dependency | Purpose | Source |
| :--- | :--- | :--- |
| `libnos` | AOSP host-side library for Citadel communication (transport/datagram layers). | `[nugget_toolkit/external/libnos]()` |
| `protobuf` | Serialization for Titan M application commands (AVB, Keymaster, etc.). | `[nugget_toolkit/external/protobuf]()` |
| `libprotobuf-mutator` | Used by the fuzzer to generate structured mutations of Protobuf messages. | `[nugget_toolkit/external/libprotobuf-mutator]()` |
| `sqlite` | Database backend for corpus and state management during fuzzing. | `[nugget_toolkit/external/sqlite]()` |

### Submodule Configuration
The submodules are defined in the root `.gitmodules` file, pointing to both GitHub and AOSP (Android Open Source Project) repositories `[.gitmodules:1-12]()`.

---

## CMake Implementation Details

The build logic is split between the main `nugget_toolkit/CMakeLists.txt` and a specialized `nugget_toolkit/external/CMakeLists.txt` for handling third-party code.

### 1. Protobuf and Mutation Support
The toolkit includes a custom build of the Protobuf library to ensure compatibility with the Android NDK.
- **No RTTI**: On Android, Protobuf is compiled with `-DGOOGLE_PROTOBUF_NO_RTTI=1` to reduce binary size and match Android system constraints `[nugget_toolkit/external/CMakeLists.txt:97-98]()`.
- **LPM**: `libprotobuf-mutator` (LPM) is compiled as a static library named `pm` `[nugget_toolkit/external/CMakeLists.txt:133]()`.

### 2. The `nostypes` Static Library
This is the core library that bridges the raw SPI communication and the high-level Protobuf messages. It includes:
- Generated Protobuf C++ sources from `external/libnos_protobuf_cpp` `[nugget_toolkit/CMakeLists.txt:20-23]()`.
- The application dispatch registry in `nostypes/` `[nugget_toolkit/CMakeLists.txt:28]()`.

### 3. Android Cross-Compilation
The `nosclient` binary is only enabled when `CMAKE_SYSTEM_NAME` is "Android" `[nugget_toolkit/CMakeLists.txt:52]()`. It links against several Android-specific libraries:
- `log`: For `__android_log_print` support.
- `nos`, `nos_datagram`, `nos_transport`: Custom builds of the AOSP Citadel communication stack `[nugget_toolkit/CMakeLists.txt:65]()`.

**Library Linking Relationship**
```mermaid
graph LR
    subgraph "Final Binary: nosclient"
        direction BT
        EXE["nosclient.cpp"] --> L_NOS["libnos (AOSP)"]
        EXE --> L_TYPES["libnostypes.a"]
        EXE --> L_PROTO["libprotobuf.a"]
        EXE --> L_PM["libpm.a (Mutator)"]
        EXE --> L_SQL["libsqlite.a"]
        EXE --> L_LOG["liblog.so (Android)"]
    end
```
**Sources:** `[nugget_toolkit/CMakeLists.txt:59-65]()`

---

## Build Environment and Requirements

### Docker-based Build
The project is typically built within a Docker container to provide a consistent environment with the Android NDK and required build tools (CMake 3.10+). This avoids conflicts with host-installed Protobuf compilers or headers.

### Key Build Flags
- **C++ Standard**: The project requires C++17 `[nugget_toolkit/CMakeLists.txt:11-12]()`.
- **Position Independent Code**: Enabled for external libraries to support linking into shared objects `[nugget_toolkit/external/CMakeLists.txt:7]()`.
- **Patches**: The build system automatically applies patches to `libnos` during the build process to fix include paths for the NDK environment `[nugget_toolkit/external/CMakeLists.txt:150-152]()`.

**Sources:** `[nugget_toolkit/CMakeLists.txt:1-13]()`, `[nugget_toolkit/external/CMakeLists.txt:1-10]()`

---

# Page: NosTypes and Communication Protocol

# NosTypes and Communication Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/avb/avb.pb.cc](nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/avb/avb.pb.cc)
- [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/avb/avb.pb.h](nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/avb/avb.pb.h)
- [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/identity/identity.pb.cc](nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/identity/identity.pb.cc)
- [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/identity/identity.pb.h](nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/identity/identity.pb.h)
- [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/identity/identity_defs.pb.h](nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/identity/identity_defs.pb.h)
- [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/identity/identity_types.pb.h](nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/identity/identity_types.pb.h)
- [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster.pb.cc](nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster.pb.cc)
- [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster.pb.h](nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster.pb.h)
- [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster_defs.pb.cc](nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster_defs.pb.cc)
- [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster_defs.pb.h](nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster_defs.pb.h)
- [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster_types.pb.cc](nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster_types.pb.cc)
- [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster_types.pb.h](nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster_types.pb.h)
- [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/weaver/weaver.pb.h](nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/weaver/weaver.pb.h)
- [nugget_toolkit/nostypes/nostypes.h](nugget_toolkit/nostypes/nostypes.h)
- [nugget_toolkit/nostypes/nosutils.cpp](nugget_toolkit/nostypes/nosutils.cpp)
- [nugget_toolkit/nostypes/nosutils.h](nugget_toolkit/nostypes/nosutils.h)

</details>



This page provides a technical deep dive into the `nostypes` layer, which serves as the primary abstraction for communicating with Titan M applications. It details the command registry, the dispatch mechanism for Protobuf-based messages, and the transport utilities used to interact with the chip's high-level services (AVB, Keymaster, Weaver, and Identity).

## Protocol Overview

The communication between the Application Processor (AP) and the Titan M chip relies on a structured request/reply pattern. Each application (or "task") on the Titan M is identified by an App ID, and each task exposes multiple commands identified by Command IDs.

The `nugget_toolkit` abstracts this using a registry system defined in `nostypes.h`. This registry maps human-readable names to the underlying IDs and provides the necessary Protobuf message types for serialization and deserialization.

### Data Flow Representation

The following diagram illustrates the flow from a high-level command request to the serialized Protobuf buffer sent over the transport layer.

**Command Dispatch and Serialization Flow**

```mermaid
graph TD
    subgraph "Nugget Client (User Space)"
        A["CLI / Fuzzer"] -- "App Name, Cmd Name" --> B["NosApp::findNosAppByName"]
        B -- "NosApp Object" --> C["NosApp::findNosCmdByName"]
        C -- "NosCmd Object" --> D["Protobuf Serialization"]
        D -- "Serialized Bytes" --> E["nugget::NuggetClient::CallApp"]
    end

    subgraph "NosTypes Layer"
        F["g_nosAppsMap"] -- "Registry" --> B
        G["NosCmd::request"] -- "Message*" --> D
    end

    E -- "SPI / Transport" --> H["Titan M Firmware"]
```
Sources: [nugget_toolkit/nostypes/nostypes.h:120-130](), [nugget_toolkit/nostypes/nosutils.cpp:42-63]()

---

## The NosTypes Registry

The core of the communication protocol is defined in `nostypes.h`. It contains the enumeration of Application IDs and the command IDs for each application.

### Application IDs
Applications are represented by the `App` enum:
* `Nugget` (0): Base system/management task.
* `AVB` (1): Android Verified Boot.
* `Keymaster` (2): StrongBox Keymaster.
* `Weaver` (3): Weaver (lockscreen/biometric) data.
* `Identity` (5): Identity Credential / Mobile Driver's License.

[nugget_toolkit/nostypes/nostypes.h:118-118]()

### Command Definitions
Each application has a corresponding ID enum and a mapping of those IDs to `NosCmd` objects. A `NosCmd` object encapsulates:
1. The command ID (integer).
2. The command name (string).
3. A pointer to a new Protobuf `Request` message.
4. A pointer to a new Protobuf `Response` message.

[nugget_toolkit/nostypes/nostypes.h:105-115]()

### Global Dispatch Table
The `g_nosAppsMap` is a static map that aggregates all supported applications. This allows the toolkit to dynamically resolve commands at runtime based on string input.

| Application | Registry Map | Source |
| :--- | :--- | :--- |
| AVB | `avbCmds` | [nugget_toolkit/nostypes/nostypes.h:136-196]() |
| Keymaster | `keymasterCmds` | [nugget_toolkit/nostypes/nostypes.h:199-210]() |
| Weaver | `weaverCmds` | [nugget_toolkit/nostypes/nostypes.h:17-17]() |
| Identity | `identityCmds` | [nugget_toolkit/nostypes/nostypes.h:79-103]() |

---

## Protobuf Serialization

The toolkit relies on generated C++ classes from Protobuf definitions found in `libnos_protobuf_cpp`. These files provide the logic for field-level access and binary encoding.

### Message Structure (Example: AVB GetState)
For the `AVB` application, the `GetState` command uses:
* **Request**: `nugget::app::avb::GetStateRequest` [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/avb/avb.pb.h:107-109]()
* **Response**: `nugget::app::avb::GetStateResponse` [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/avb/avb.pb.h:110-112]()

The generated code handles complex types like `locks` (bytes), `version` (uint64), and `production` (bool).
[nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/avb/avb.pb.cc:34-41]()

### Identity Application Complexity
The Identity application (`IdentityCmdsId`) includes extensive definitions for Mobile Driver's License (mDL) operations, such as `ICpushReaderCert` and `ICstartRetrieveEntries`. These commands use nested messages defined across several files:
* `identity.pb.h`: Main command messages.
* `identity_defs.pb.h`: Status codes and enums (e.g., `ResultCode`). [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/identity/identity_defs.pb.h:62-78]()
* `identity_types.pb.h`: Common result structures. [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/identity/identity_types.pb.h:81-86]()

---

## Transport and Utility Helpers

The `nosutils` component provides helper functions for debugging and formatting the Protobuf communication.

### Key Functions

* **`initNosPrinter()`**: Configures a global `TextFormat::Printer` (`g_NosPrinter`). It uses a custom `BetterByteFieldValuePrinter` to ensure byte fields (like keys or signatures) are printed as hex strings rather than escaped ASCII. [nugget_toolkit/nostypes/nosutils.cpp:65-69]()
* **`printNosCommand()`**: A high-level utility that takes an app name, command name, and the request/response messages, then logs the entire transaction in a human-readable format. [nugget_toolkit/nostypes/nosutils.cpp:42-63]()
* **`messageToString()`**: Converts a Protobuf message object into its string representation using the configured printer. [nugget_toolkit/nostypes/nosutils.cpp:30-34]()

### Code Entity Association

This diagram bridges the logical protocol concepts to the specific C++ classes and global variables in the codebase.

**Code Entity Map**

```mermaid
classDiagram
    class NosApp {
        +string name
        +int id
        +map~int_NosCmd~ cmds
        +findNosCmdByName(string)
    }
    class NosCmd {
        +string name
        +int id
        +Message* request
        +Message* reply
    }
    class "libnos_protobuf_cpp" {
        <<Generated>>
        +nugget::app::avb::GetStateRequest
        +nugget::app::keymaster::GenerateKeyRequest
        +nugget::app::identity::ResultCode
    }
    class nosutils {
        +g_NosPrinter
        +printNosCommand()
        +initNosPrinter()
    }

    NosApp "1" *-- "many" NosCmd : contains
    NosCmd ..> "libnos_protobuf_cpp" : instantiates
    nosutils ..> NosApp : formats
```
Sources: [nugget_toolkit/nostypes/nostypes.h:105-130](), [nugget_toolkit/nostypes/nosutils.h:9-25](), [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/avb/avb.pb.h:59-61]()

---

## Protocol Constants and Enums

### Result Codes
Most applications return a status code within the Protobuf response or as a transport-level return value.
* **Identity ResultCodes**: `STATUS_OK` (0), `STATUS_FAILED` (1), `STATUS_INVALID_DATA` (3), etc. [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/identity/identity_defs.pb.h:62-75]()
* **Keymaster Tags**: Keymaster uses a tag-based system (e.g., `TAG_ALGORITHM`, `TAG_KEY_SIZE`) to define key characteristics during `GenerateKey` or `ImportKey` operations. [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster_defs.pb.cc:39-41]()

### Transport Status
While the `nostypes` layer handles the application payload, the underlying transport returns an `app_status`. The toolkit uses this status to determine if a command reached the task successfully, which is critical for the black-box fuzzer's oracle.

Sources: [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/identity/identity_defs.pb.h:62-78](), [nugget_toolkit/external/libnos_protobuf_cpp/nugget/app/keymaster/keymaster_defs.pb.cc:32-45]()

---

# Page: nosclient CLI and Utility Functions

# nosclient CLI and Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nugget_toolkit/client/keyblob_utils.cpp](nugget_toolkit/client/keyblob_utils.cpp)
- [nugget_toolkit/client/keyblob_utils.h](nugget_toolkit/client/keyblob_utils.h)
- [nugget_toolkit/client/nosclient.cpp](nugget_toolkit/client/nosclient.cpp)
- [nugget_toolkit/client/utils.cpp](nugget_toolkit/client/utils.cpp)
- [nugget_toolkit/client/utils.h](nugget_toolkit/client/utils.h)
- [nugget_toolkit/external/keymint/Algorithm.h](nugget_toolkit/external/keymint/Algorithm.h)
- [nugget_toolkit/external/keymint/BlockMode.h](nugget_toolkit/external/keymint/BlockMode.h)
- [nugget_toolkit/external/keymint/Digest.h](nugget_toolkit/external/keymint/Digest.h)
- [nugget_toolkit/external/keymint/EcCurve.h](nugget_toolkit/external/keymint/EcCurve.h)
- [nugget_toolkit/external/keymint/KeyOrigin.h](nugget_toolkit/external/keymint/KeyOrigin.h)
- [nugget_toolkit/external/keymint/KeyPurpose.h](nugget_toolkit/external/keymint/KeyPurpose.h)
- [nugget_toolkit/external/keymint/PaddingMode.h](nugget_toolkit/external/keymint/PaddingMode.h)
- [nugget_toolkit/external/keymint/Tag.h](nugget_toolkit/external/keymint/Tag.h)
- [nugget_toolkit/external/keymint/TagType.h](nugget_toolkit/external/keymint/TagType.h)
- [nugget_toolkit/jni/include/log.h](nugget_toolkit/jni/include/log.h)

</details>



The `nosclient` utility is the primary command-line entry point for interacting with the Titan M chip from an Android environment. It provides a suite of tools for administrative tasks, security research, and exploit execution by leveraging the communication protocol defined in the `nugget_toolkit`.

## nosclient Command-Line Interface

The `nosclient` binary implements several operating modes, ranging from standard command dispatch to specialized memory extraction and fuzzing routines.

### Operating Modes

| Mode | Description | Implementation |
| :--- | :--- | :--- |
| `cmd` | Dispatches a specific Protobuf command to a Titan M application. | [nugget_toolkit/client/nosclient.cpp:138-165]() |
| `keyblob` | Generates a dummy AES-128 key and dumps the resulting KeyBlob to a file named `blob`. | [nugget_toolkit/client/nosclient.cpp:166-169]() |
| `fuzz` | Starts the black-box Protobuf mutator fuzzer. | [nugget_toolkit/client/nosclient.cpp:99-101]() |
| `reset` | Triggers a hardware reset of the Titan M chip. | [nugget_toolkit/client/nosclient.cpp:96-98]() |
| `leak` | Uses the `v2` memory primitive to leak data from a specific address. | [nugget_toolkit/client/nosclient.cpp:170-191]() |
| `leak_old` | Uses the original memory primitive to leak data. | [nugget_toolkit/client/nosclient.cpp:102-123]() |
| `leak_kb` | Enumerates or extracts Strongbox keys from the Android Keystore database. | [nugget_toolkit/client/nosclient.cpp:124-137]() |
| `write` | Executes a single-byte memory write primitive. | [nugget_toolkit/client/nosclient.cpp:192-209]() |

**Sources:** [nugget_toolkit/client/nosclient.cpp:32-217]()

### Mode Selection and Argument Parsing
The CLI uses a `std::unordered_map` named `mode_map` to map string arguments to the `mode` enum [nugget_toolkit/client/nosclient.cpp:51-56](). Options like `--verbose` or `-k` are tracked in an `opt_set` [nugget_toolkit/client/nosclient.cpp:58-65]().

## Command Dispatch: callNosCmd

The `callNosCmd` function is the core dispatcher for the `cmd` mode. It bridges JSON-formatted user input to Protobuf messages.

1.  **Message Creation**: It instantiates new Protobuf request and reply objects using the descriptors registered in the `NosCmd` object [nugget_toolkit/client/utils.cpp:212-216]().
2.  **JSON Parsing**: If a JSON body is provided, it uses `JsonStringToMessage` to populate the request object [nugget_toolkit/client/utils.cpp:223-233]().
3.  **Client Lifecycle**: It initializes a `NuggetClient` targeting `/dev/citadel0` [nugget_toolkit/client/utils.cpp:236-237]().
4.  **Execution**: It calls `client.CallApp` with the serialized request [nugget_toolkit/client/utils.cpp:99]().

**Sources:** [nugget_toolkit/client/utils.cpp:211-237](), [nugget_toolkit/client/utils.h:33-34]()

## NuggetClient Communication Lifecycle

The `NuggetClient` class (imported from `libnos`) manages the low-level SPI transport. Most utility functions follow a strict lifecycle to ensure the chip state is consistent.

### Lifecycle Diagram: Natural Language to Code Entities

This diagram maps the logical steps of a Titan M interaction to the specific C++ entities and device nodes used in the `nugget_toolkit`.

```mermaid
graph TD
    subgraph "Android Userspace"
        A["nosclient CLI"] -- "mode::cmd" --> B["callNosCmd()"]
        B -- "instantiate" --> C["nos::NuggetClient"]
        C -- "open('/dev/citadel0')" --> D["NuggetClient::Open()"]
        D -- "dispatch" --> E["NuggetClient::CallApp()"]
        E -- "close" --> F["NuggetClient::Close()"]
    end

    subgraph "Kernel / Hardware"
        G["/dev/citadel0"]
        H["Titan M (Citadel)"]
    end

    D -.-> G
    E -.-> G
    G <== "SPI Protocol" ==> H
```
**Sources:** [nugget_toolkit/client/utils.cpp:32-40](), [nugget_toolkit/client/utils.cpp:61-113](), [nugget_toolkit/client/utils.h:9]()

## KeyblobUtils: Strongbox Key Extraction

The `KeyblobUtils` class provides functionality to interact with the Android Keystore SQLite database and use Titan M vulnerabilities to extract "unextractable" Strongbox keys.

### Database Interaction
The class connects to the Android Keystore database located at `/data/misc/keystore/persistent.sqlite` [nugget_toolkit/client/keyblob_utils.h:15](). It performs complex SQL joins to filter for keys where `security_level=2` (Strongbox) and the algorithm is AES (`tag=268435458`, `data=32`) [nugget_toolkit/client/keyblob_utils.cpp:140-142]().

### Key Extraction Flow
The extraction process uses a "Decrypt-then-Leak" strategy:
1.  **Parameter Retrieval**: `getKeyParametersFromDB` fetches metadata (algorithm, padding, etc.) and maps Android Keymint tags to Titan M Keymaster tags using `keyparameters_map` [nugget_toolkit/client/keyblob_utils.cpp:79-101](), [nugget_toolkit/client/keyblob_utils.h:121-138]().
2.  **Blob Retrieval**: `getKeyblobFromDB` extracts the encrypted blob from the `blobentry` table [nugget_toolkit/client/keyblob_utils.cpp:106-130]().
3.  **Decryption Trigger**: `leak_kb` sends a `BeginOperation` request to the Keymaster task on Titan M [nugget_toolkit/client/utils.cpp:56-113](). This forces the chip to decrypt the key into its internal memory.
4.  **Memory Leak**: After the chip has decrypted the key, `leak_kb` calls `leak_data_v2` targeting the internal memory address where the decrypted key resides (e.g., `0x1a998 + 0xec + 0x588`) [nugget_toolkit/client/utils.cpp:117-118]().

### Mapping Entity Diagram: Database to Protobuf

This diagram shows how the `KeyblobUtils` class bridges the gap between the Android SQLite database and the Protobuf structures required by the Titan M firmware.

```mermaid
graph LR
    subgraph "SQLite: persistent.sqlite"
        DB_KE["keyentry table"]
        DB_KP["keyparameter table"]
        DB_BE["blobentry table"]
    end

    subgraph "KeyblobUtils Logic"
        KBU_GKP["getKeyParametersFromDB()"]
        KBU_GKB["getKeyblobFromDB()"]
        MAP["keyparameters_map"]
    end

    subgraph "Protobuf Entities"
        PB_REQ["nugget::app::keymaster::KeyParameters"]
        PB_BLOB["nugget::app::keymaster::KeyBlob"]
    end

    DB_KP --> KBU_GKP
    KBU_GKP -- "uses" --> MAP
    MAP --> PB_REQ
    DB_BE --> KBU_GKB
    KBU_GKB --> PB_BLOB
```

**Sources:** [nugget_toolkit/client/keyblob_utils.cpp:19-165](), [nugget_toolkit/client/keyblob_utils.h:121-138](), [nugget_toolkit/client/utils.cpp:56-121]()

## Utility Functions

### Hardware Reset
The `reset()` function uses the `nos_device` operation table to trigger a chip reset. This is often necessary when the chip enters an error state during fuzzing or exploit attempts [nugget_toolkit/client/utils.cpp:31-40]().

### Blob Generation
The `generate_dump_blob()` function programmatically creates a `GenerateKeyRequest`, sends it to the Keymaster task, and writes the resulting `KeyBlob` to disk. This is used to generate valid seeds for the fuzzer [nugget_toolkit/client/utils.cpp:123-193]().

**Sources:** [nugget_toolkit/client/utils.cpp:31-193]()

---

# Page: Fuzzer: Black-Box Protobuf Mutation

# Fuzzer: Black-Box Protobuf Mutation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nugget_toolkit/fuzzer/README.md](nugget_toolkit/fuzzer/README.md)
- [nugget_toolkit/fuzzer/fuzz.cpp](nugget_toolkit/fuzzer/fuzz.cpp)
- [nugget_toolkit/fuzzer/fuzz.h](nugget_toolkit/fuzzer/fuzz.h)
- [nugget_toolkit/fuzzer/libradamsa.c](nugget_toolkit/fuzzer/libradamsa.c)
- [nugget_toolkit/fuzzer/radamsa.h](nugget_toolkit/fuzzer/radamsa.h)

</details>



The `nosclient` integrates a black-box fuzzer designed to research and identify vulnerabilities in the Titan M (Citadel) chip by mutating Protobuf-encoded messages. It leverages `libprotobuf-mutator` for structure-aware mutations and `libradamsa` as a fallback for raw data mutation, targeting the internal tasks of the chip via the SPI communication layer.

## Architecture and Mutation Loop

The fuzzer operates by instantiating a `protobuf_mutator::Mutator` and entering a continuous loop that selects a target application and a specific command to fuzz.

### Data Flow and Execution
The fuzzer utilizes the `nostypes` registry to identify available applications and their associated Protobuf message definitions.

1.  **Task Selection**: A random application ID is chosen from the `map_appid` (Keymaster, Weaver, or Identity) [nugget_toolkit/fuzzer/fuzz.cpp:28-29]().
2.  **Command Selection**: A command ID is randomly selected based on the size of the command vector for that application (e.g., `keymasterCmds.size()`) [nugget_toolkit/fuzzer/fuzz.cpp:140-158]().
3.  **Mutation**: The `mutator->Mutate` function is called on the request object of the selected `NosCmd`, using a predefined maximum request size per application [nugget_toolkit/fuzzer/fuzz.cpp:142-158]().
4.  **Execution**: The mutated message is serialized and passed to `NuggetClient::CallApp`, which forwards the request to the Titan M [nugget_toolkit/fuzzer/fuzz.cpp:183-212]().

### System Entity Mapping
The following diagram bridges the high-level fuzzing logic to the specific code entities involved in the mutation and execution process.

**Fuzzer Execution Flow**
```mermaid
graph TD
    subgraph "Nugget Toolkit Space"
        A["fuzz() [fuzz.cpp]"] --> B["protobuf_mutator::Mutator"]
        A --> C["nos::NuggetClient"]
    end

    subgraph "Mutation Logic"
        B --> D["Mutate(NosCmd->request)"]
        D --> E["SerializeToString()"]
    end

    subgraph "Communication Layer"
        E --> F["NuggetClient::CallApp"]
        F --> G["nos_call_application [libnos]"]
    end

    subgraph "Target Entities"
        G --> H["Keymaster Task"]
        G --> I["Weaver Task"]
        G --> J["Identity Task"]
    end
```
Sources: [nugget_toolkit/fuzzer/fuzz.cpp:51-183](), [nugget_toolkit/fuzzer/README.md:2-5]()

## Black-Box Oracle

The fuzzer uses a black-box oracle based on the return codes of `NuggetClient::CallApp`. Because the fuzzer cannot directly observe the internal state of the Titan M (unless using a debugger or serial logs), it relies on the `app_status` enum returned by the firmware [nugget_toolkit/fuzzer/README.md:4-10]().

| Status Code | Description | Fuzzer Action |
| :--- | :--- | :--- |
| `APP_SUCCESS` (0) | Command processed successfully. | Continue loop [nugget_toolkit/fuzzer/fuzz.cpp:216-218](). |
| `APP_ERROR_BOGUS_ARGS` (1) | Invalid arguments provided by caller. | Log and continue [nugget_toolkit/fuzzer/fuzz.cpp:219-221](). |
| `APP_ERROR_INTERNAL` | Application logic error or crash. | Considered "Interesting" [nugget_toolkit/fuzzer/README.md:24](). |
| `> 1` | Various errors (IO, Timeout, Busy). | Stops the fuzzer or logs for investigation [nugget_toolkit/fuzzer/README.md:5](). |

Sources: [nugget_toolkit/fuzzer/README.md:4-24](), [nugget_toolkit/fuzzer/fuzz.cpp:215-221]()

## Corpus and KeyBlob Seeding

To bypass initial validation checks (such as signature or format verification), the fuzzer uses a basic corpus and seeds specific fields with valid data.

### KeyBlob Seeding
The fuzzer attempts to read a valid KeyBlob from a file named `blob` (generated via `./nosclient keyblob`) [nugget_toolkit/fuzzer/fuzz.cpp:85-91](). If found, it populates the `mutable_blob()` or `mutable_wrapping_key_blob()` fields of various Keymaster requests:
*   `GetKeyCharacteristicsRequest`
*   `ExportKeyRequest`
*   `StartAttestKeyRequest`
*   `UpgradeKeyRequest`
*   `BeginOperationRequest`
*   `ImportWrappedKeyRequest`

This seeding ensures that the mutator starts with a valid structure that can pass the first layers of firmware checks [nugget_toolkit/fuzzer/fuzz.cpp:92-125]().

Sources: [nugget_toolkit/fuzzer/fuzz.cpp:83-125](), [nugget_toolkit/fuzzer/README.md:31-34]()

## Radamsa Fallback Mutator

While the primary mutation is handled by `libprotobuf-mutator`, the codebase includes `libradamsa.c`, a port of the Radamsa fuzzer. Radamsa is a general-purpose test case generator that excels at mutating raw byte streams without requiring a schema [nugget_toolkit/fuzzer/libradamsa.c:1-40]().

The fuzzer provides headers for `radamsa_inplace` and `radamsa` functions, allowing for non-structural mutations if the Protobuf structure needs to be intentionally corrupted beyond what the standard mutator allows [nugget_toolkit/fuzzer/radamsa.h:1-11]().

**Mutator Relationship**
```mermaid
graph LR
    subgraph "Input Generation"
        A["Initial Seed / Corpus"] --> B["libprotobuf-mutator"]
        A --> C["libradamsa.c"]
    end

    subgraph "Mutation Type"
        B -- "Structure-Aware" --> D["Valid Protobuf Message"]
        C -- "Bit-Flipping / Junk" --> E["Raw Byte Stream"]
    end

    D --> F["NuggetClient::CallApp"]
    E --> F
```
Sources: [nugget_toolkit/fuzzer/radamsa.h:1-11](), [nugget_toolkit/fuzzer/libradamsa.c:1-40]()

## Extending the Fuzzer

The fuzzer is designed to be extensible. Key areas for improvement include:

1.  **Response Parsing**: Currently, the fuzzer ignores the content of the response. Passing a `std::vector<uint8_t>` to `CallApp` and parsing the result could provide a better oracle [nugget_toolkit/fuzzer/README.md:39]().
2.  **Command Blocklisting**: Specific commands that are known to be buggy or return noisy error codes can be added to the `app_blocklisted_cmds` map to focus fuzzing resources [nugget_toolkit/fuzzer/fuzz.cpp:42-48]().
3.  **Custom Mutators**: Users can override the `Mutate` function or post-process messages to include more hardcoded valid values, similar to the current `KeyBlob` implementation [nugget_toolkit/fuzzer/README.md:42]().

Sources: [nugget_toolkit/fuzzer/README.md:36-43](), [nugget_toolkit/fuzzer/fuzz.cpp:42-48]()

---

# Page: Exploit Implementation: ROP Chain and Memory Primitives

# Exploit Implementation: ROP Chain and Memory Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nugget_toolkit/client/utils.cpp](nugget_toolkit/client/utils.cpp)
- [nugget_toolkit/client/utils.h](nugget_toolkit/client/utils.h)
- [nugget_toolkit/exploits/rop.cpp](nugget_toolkit/exploits/rop.cpp)
- [nugget_toolkit/exploits/rop.h](nugget_toolkit/exploits/rop.h)

</details>



This page documents the implementation of exploits and memory primitives targeting the Google Titan M (Citadel) chip. These tools leverage vulnerabilities in the Identity application to gain code execution via Return-Oriented Programming (ROP) and establish reliable memory read/write capabilities.

## Overview of the Exploit Flow

The primary exploit targets the `ICpushReaderCert` command within the Identity task. By crafting a malicious x509 certificate buffer, the exploit overwrites task state and redirects execution to a ROP chain.

### Code Entity Association: Exploit Chain

The following diagram illustrates the relationship between the high-level exploit steps and the specific functions and constants defined in the codebase.

Title: Exploit Execution Flow
```mermaid
graph TD
    subgraph "Host (nugget_toolkit)"
        A["generate_payload()"] -- "Crafts Buffer" --> B["ICpushReaderCert_exploit()"]
        B -- "CallApp(Identity, 13)" --> C["Titan M Task"]
    end

    subgraph "Titan M Memory"
        C -- "Overflows" --> D["IC_STRUCT"]
        D -- "Corrupts" --> E["init_stack"]
        E -- "Redirects" --> F["avb_GetState callback"]
    end

    subgraph "ROP Execution"
        F --> G["Gadget: add sp, #0x19c; pop {pc}"]
        G --> H["ROP Chain (request_buf)"]
    end

    style A stroke-width:2px
    style E stroke-width:2px
    style H stroke-width:2px
```
Sources: [nugget_toolkit/exploits/rop.cpp:20-59](), [nugget_toolkit/exploits/rop.cpp:61-114](), [nugget_toolkit/client/utils.h:13-25]()

## Malicious Payload Generation

The `generate_payload` function [nugget_toolkit/exploits/rop.cpp:20-59]() is responsible for crafting the `nugget::app::identity::ICpushReaderCertRequest` [nugget_toolkit/exploits/rop.cpp:21-22](). 

Key characteristics of the payload:
*   **Buffer Size**: It calculates a `cert_size` that includes the `ic_struct_len` (328 bytes), the `init_stack_size` (124 bytes), and a final function pointer [nugget_toolkit/exploits/rop.cpp:26-28]().
*   **Task State Overwrite**: It uses `init_stack` to overwrite the target task's internal state. Specifically, it sets `task_ready` to 2 and enables specific tasks (idle, hook, nugget, avb) [nugget_toolkit/exploits/rop.cpp:34-38]().
*   **Stack Pivot**: The exploit overwrites `nugget.request_buf` with a specific stack pointer value (`0x12844`) and replaces the `avb_GetState` callback with a gadget (`0x58e03`) that performs a stack pivot [nugget_toolkit/exploits/rop.cpp:43-49]().

### The `init_stack` Constant
The `init_stack` array is a 124-byte buffer [nugget_toolkit/client/utils.h:13-14]() used to restore or manipulate the state of a Titan M task during the overwrite process [nugget_toolkit/exploits/rop.cpp:41]().

Sources: [nugget_toolkit/exploits/rop.cpp:20-59](), [nugget_toolkit/client/utils.h:13-25]()

## Memory Read Primitives

The toolkit provides two primary methods for leaking memory from the chip: `leak_data` and `leak_data_v2`.

### `leak_data` (ROP-based)
This function [nugget_toolkit/exploits/rop.cpp:117-183]() constructs a ROP chain to perform a `memcpy` of arbitrary memory into the AVB response buffer.

1.  **Gadget Selection**: It uses gadgets such as `pop {r0, r4, r5, r6, pc}` [nugget_toolkit/exploits/rop.cpp:130]() and `pop {r1, r2, r3, r4, r5, pc}` [nugget_toolkit/exploits/rop.cpp:137]() to control registers.
2.  **Execution**: It calls `memcpy` (at `0x633e9`) to move data from the target `addr` to the `AVB_RESPONSE` buffer (`0x17ee0`) [nugget_toolkit/exploits/rop.cpp:132-142]().
3.  **Reporting**: It invokes `app_reply` (`0x50799`) to send the leaked data back to the host [nugget_toolkit/exploits/rop.cpp:160-162]().

### `leak_data_v2`
A more advanced version of the leak primitive used for extracting sensitive data like decrypted keyblobs [nugget_toolkit/client/utils.cpp:115-118](). It is defined in `rop.h` [nugget_toolkit/exploits/rop.h:11]() and implemented in `rop.cpp`.

Sources: [nugget_toolkit/exploits/rop.cpp:117-183](), [nugget_toolkit/client/utils.cpp:115-118](), [nugget_toolkit/exploits/rop.h:1-19]()

## Memory Write Primitive

The `write_byte` function [nugget_toolkit/exploits/rop.h:10]() provides the capability to write a single byte to a target memory location. This is typically used to patch firmware checks or modify task variables in real-time.

Title: Memory Primitive Operations
| Primitive | Implementation Function | Target Task | Mechanism |
| :--- | :--- | :--- | :--- |
| **Read (v1)** | `leak_data` | Identity/AVB | ROP `memcpy` to AVB response buffer |
| **Read (v2)** | `leak_data_v2` | Identity/Keymaster | ROP `memcpy` to Keymaster response buffer |
| **Write** | `write_byte` | Identity | ROP `strb` instruction |
| **Bulk Read** | `get_mem_words` | Keymaster | ROP chain in command handler context |

Sources: [nugget_toolkit/exploits/rop.h:8-16](), [nugget_toolkit/exploits/rop.cpp:185-236]()

## Execution Context and Recovery

The `ICpushReaderCert_exploit` function manages the communication lifecycle for the exploit [nugget_toolkit/exploits/rop.cpp:61-114]():
1.  **Initialization**: Opens a `NuggetClient` on `/dev/citadel0` [nugget_toolkit/exploits/rop.cpp:66-68]().
2.  **Trigger**: Sends the malicious `ICpushReaderCert` request to App ID 5 (Identity) [nugget_toolkit/exploits/rop.cpp:89]().
3.  **Pivot**: Calls `CallApp(1, 0, ...)` (AVB GetState) to trigger the stack pivot and execute the ROP chain [nugget_toolkit/exploits/rop.cpp:104]().
4.  **Cleanup**: Deletes the command object and closes the client [nugget_toolkit/exploits/rop.cpp:110-111]().

The toolkit also includes a `reset()` function [nugget_toolkit/client/utils.cpp:31-40]() that uses the `nos_device` ops to perform a hardware reset of the Citadel chip, which is often necessary to clear corrupted state between exploit attempts [nugget_toolkit/exploits/rop.cpp:74-77]().

Sources: [nugget_toolkit/exploits/rop.cpp:61-114](), [nugget_toolkit/client/utils.cpp:31-40]()

---

# Page: Analysis Scripts: SPI Tracing and Frida Instrumentation

# Analysis Scripts: SPI Tracing and Frida Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nugget_toolkit/README.md](nugget_toolkit/README.md)
- [nugget_toolkit/scripts/frida/callapp.js](nugget_toolkit/scripts/frida/callapp.js)

</details>



This page covers the analysis and tracing tools provided in the `nugget_toolkit` to inspect communication between the Android Application Processor (AP) and the Titan M chip. These tools facilitate the observation of high-level application commands and low-level SPI transport frames through trace parsing and dynamic instrumentation.

## SPI Trace Parser: `parse_signrok-csv.py`

The `parse_signrok-csv.py` script is used to reconstruct and analyze Titan M communication captured via a logic analyzer (e.g., exported from Sigrok/PulseView as a CSV). It implements a state machine to decode the proprietary SPI transport protocol used by Citadel.

### Implementation Details

The script processes SPI transactions into structured objects and handles the reassembly of multi-packet "Nos" commands.

*   **`SPIPacket`**: Represents a single SPI transaction (MISO/MOSI). It extracts the `Transport_status` byte and the underlying data payload [nugget_toolkit/scripts/parse_signrok-csv.py:10-25]().
*   **`SPICommand`**: Represents a logical SPI command, which may consist of multiple `SPIPacket` instances if the data exceeds the single-packet MTU [nugget_toolkit/scripts/parse_signrok-csv.py:27-55]().
*   **`NosCommand`**: The highest level of abstraction. It represents a full application-layer request or response (e.g., Weaver, Keymaster). It manages a state machine to track the transition from `IDLE` to `HEADER`, `DATA`, and `CRC` states [nugget_toolkit/scripts/parse_signrok-csv.py:57-142]().

### Transport Status Parsing
The script decodes the `Transport_status` byte returned by the Titan M chip to determine the chip's readiness and the validity of the previous packet [nugget_toolkit/scripts/parse_signrok-csv.py:144-162]().

| Field | Description |
| :--- | :--- |
| `status` | The raw status byte from the SPI frame. |
| `reply_len` | Number of bytes the chip has ready to send. |
| `ready` | Boolean indicating if the chip is ready for the next command. |

### Integration with `libparser.so`
The script uses `ctypes` to load `libparser.so`. This allows the Python script to pass reconstructed byte buffers to the C++ parser for deep inspection of Protobuf-encoded application messages [nugget_toolkit/scripts/parse_signrok-csv.py:246-260]().

**Sources:**
* [nugget_toolkit/scripts/parse_signrok-csv.py:10-162]()
* [nugget_toolkit/scripts/parse_signrok-csv.py:246-260]()
* [nugget_toolkit/README.md:55-60]()

---

## C++ Message Parser: `libparser.so`

The `libparser.so` library provides a shared interface for decoding Titan M application-specific payloads. It is utilized by both the SPI trace parser and the Frida instrumentation scripts.

### Key Components

*   **`parser.cpp`**: Contains the logic to identify the `NosApp` and `NosCmd` based on the IDs passed in the transport layer.
*   **`nugget_parser`**: The primary entry point that takes `app_id`, `param`, and the raw request/reply buffers. It dispatches these to specific sub-parsers (e.g., AVB, Weaver) based on the `g_nosAppsMap`.
*   **`printNosCommand`**: Formats the decoded Protobuf messages into human-readable text for logging.

**Sources:**
* [nugget_toolkit/scripts/frida/callapp.js:17-28]()
* [nugget_toolkit/README.md:59-59]()

---

## Frida Instrumentation

Frida scripts are used to intercept communication in real-time on a live Android device by hooking the transport libraries.

### Intercepting `nos_call_application`

The `callapp.js` script hooks the `nos_call_application` function within `libnos_transport.so`. This is the primary gateway for all Android services communicating with the Titan M [nugget_toolkit/scripts/frida/callapp.js:2-3]().

#### Data Flow in `callapp.js`

The script captures arguments on entry and results on leave, providing a full view of the request-response cycle.

1.  **`onEnter`**: Captures `app_id`, `param` (command ID), and the `request` buffer [nugget_toolkit/scripts/frida/callapp.js:31-41](). It logs a hexdump of the outgoing data [nugget_toolkit/scripts/frida/callapp.js:45-47]().
2.  **`onLeave`**: Captures the `reply` buffer and the actual `reply_size` populated by the transport layer [nugget_toolkit/scripts/frida/callapp.js:53-61]().
3.  **Parsing**: It calls `parser_func` (exported from `libparser.so`) to perform high-level Protobuf decoding of the captured buffers [nugget_toolkit/scripts/frida/callapp.js:66-66]().

### Write Flash Script
The `write_flash.js` script (referenced in the toolkit) provides primitives to monitor or trigger flash write operations, often used when testing persistence or analyzing the update mechanism.

### System Hooking Diagram

The following diagram illustrates how `callapp.js` sits between the Android system services and the low-level SPI driver.

**Frida Hooking Architecture**
```mermaid
graph TD
    subgraph "Android Userspace"
        A["Android Service (e.g. Keystore)"] -- "Calls" --> B["libnos_transport.so"]
        subgraph "Frida Instrumentation"
            C["callapp.js Interceptor"] -- "Hooks" --> D["nos_call_application"]
            C -- "Dispatches to" --> E["libparser.so (nugget_parser)"]
        end
        B -- "SPI IOCTL" --> F["Linux Kernel SPI Driver"]
    end
    F -- "Physical SPI" --> G["Titan M (Citadel)"]

    style C stroke-width:2px,stroke-dasharray: 5 5
```

**Sources:**
* [nugget_toolkit/scripts/frida/callapp.js:1-70]()

---

## BROM Extraction: `leak.sh`

The `leak.sh` script automates the process of extracting the Titan M Boot ROM (BROM). This requires a specific firmware state (vulnerability in the 2020-09-25 version).

### Workflow
1.  **Prerequisite**: The device must be downgraded to `ec_2020-09-25.bin` using the `bin2rec` utility and SPI rescue [nugget_toolkit/README.md:45-45]().
2.  **Execution**: The script executes `nosclient` with the `leak` or `leak_v2` commands to exploit memory disclosure vulnerabilities and dump the ROM content [nugget_toolkit/README.md:48-53]().

**Sources:**
* [nugget_toolkit/README.md:43-53]()

---

## Analysis Flow: Trace to Logic

The following diagram bridges the gap between the raw SPI data parsed by `parse_signrok-csv.py` and the logical commands defined in the `nugget_toolkit`.

**Data Reconstruction Flow**
```mermaid
sequenceDiagram
    participant S as "Sigrok CSV"
    participant P as "parse_signrok-csv.py"
    participant L as "libparser.so"
    participant C as "Console Output"

    S->>P: "Raw MISO/MOSI Rows"
    Note over P: "SPIPacket(status, data)"
    P->>P: "SPICommand: Reassemble Packets"
    Note over P: "NosCommand State Machine"
    P->>L: "nugget_parser(app_id, cmd_id, buffer)"
    L->>L: "Lookup g_nosAppsMap"
    L->>L: "Protobuf Deserialize"
    L->>C: "printNosCommand (Human Readable)"
```

**Sources:**
* [nugget_toolkit/scripts/parse_signrok-csv.py:57-142]()
* [nugget_toolkit/scripts/frida/callapp.js:66-66]()
* [nugget_toolkit/README.md:55-60]()

---

# Page: bin2rec: Firmware Recovery Utility

# bin2rec: Firmware Recovery Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BHUSA_2022/Titan_BHUSA.pdf](BHUSA_2022/Titan_BHUSA.pdf)
- [README.md](README.md)
- [nugget_toolkit/README.md](nugget_toolkit/README.md)

</details>



The `bin2rec` utility is a collection of Python scripts designed to facilitate firmware recovery and downgrade for the Google Titan M (Citadel) chip. Its primary function is to convert standard Citadel firmware binaries into `.rec` files compatible with the chip's SPI rescue mode, and vice versa. This utility was instrumental in the research presented at Black Hat Europe 2021 and ROOTS 2021, specifically for enabling the BROM extraction process by downgrading firmware to vulnerable versions [README.md:1-9]().

### Utility Overview

The toolkit consists of two main scripts located in the `bin2rec/` directory:
*   `bin2rec.py`: The core script used to pack raw firmware partitions into the rescue format or unpack `.rec` files back into binary format.
*   `extract-rw_a.py`: A helper script used to isolate the `RW_A` partition from a full Citadel firmware image, which is the required input for the rescue conversion.

### Component Interaction

The following diagram illustrates how the `bin2rec` tools interact with firmware images and the Titan M hardware.

**Firmware Conversion and Recovery Flow**

```mermaid
graph TD
    subgraph "Input Space"
        A["Full Firmware Image (.bin)"]
    end

    subgraph "bin2rec Tooling"
        B["extract-rw_a.py"]
        C["RW_A Partition Binary"]
        D["bin2rec.py (Pack Mode)"]
        E[".rec File"]
    end

    subgraph "Target Space (Titan M)"
        F["SPI Rescue Interface"]
        G["Titan M RW_A Flash"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [README.md:8-10](), [nugget_toolkit/README.md:43-46]()

### SPI Rescue Workflow

The SPI rescue feature is a built-in recovery mechanism of the Titan M chip that allows the Application Processor (AP) to push a firmware update over the SPI bus even when the main OS is not fully functional. This utility leverages this feature to perform "controlled downgrades." 

For example, to exploit vulnerabilities like the BROM leak, researchers must first downgrade the chip to a specific vulnerable version, such as `ec_2020-09-25.bin` [nugget_toolkit/README.md:45-46](). The workflow involves:
1.  Extracting the `RW_A` section from the target firmware.
2.  Converting that section into a `.rec` file using `bin2rec.py`.
3.  Initiating the SPI rescue protocol from the Android host.

For a detailed step-by-step guide on this process, see [SPI Rescue Workflow](#4.1).

### .rec File Format

The `.rec` file is a specific encapsulation format required by the Titan M's bootloader during the SPI rescue process. It is not a simple raw binary; it includes specific headers and structure that the chip validates before writing to the internal flash partitions. 

The `bin2rec.py` script handles the complexity of this format, including the correct alignment of the `RW_A` partition data. The `extract-rw_a.py` script ensures that only the relevant portion of the multi-partition firmware image (which typically contains RO, RW_A, and RW_B sections) is processed.

For technical details on the structure of these files and partition offsets, see [rec File Format](#4.2).

### Code Entity Mapping

The following diagram maps the logical recovery steps to the specific scripts and entities within the `bin2rec` project.

**bin2rec Entity Mapping**

```mermaid
graph LR
    subgraph "Script Entities"
        S1["extract-rw_a.py"]
        S2["bin2rec.py"]
    end

    subgraph "Data Entities"
        D1["Full Image"]
        D2["RW_A Binary"]
        D3["Rescue Record (.rec)"]
    end

    subgraph "Hardware Targets"
        H1["SPI Bus"]
        H2["Citadel Flash"]
    end

    D1 -- "Input to" --> S1
    S1 -- "Produces" --> D2
    D2 -- "Input to" --> S2
    S2 -- "Generates" --> D3
    D3 -- "Transmitted via" --> H1
    H1 -- "Writes to" --> H2
```

Sources: [README.md:8-10](), [nugget_toolkit/README.md:43-53]()

---

# Page: SPI Rescue Workflow

# SPI Rescue Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BHUSA_2022/Titan_BHUSA.pdf](BHUSA_2022/Titan_BHUSA.pdf)
- [README.md](README.md)
- [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf](ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf)
- [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_slides.pdf](ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_slides.pdf)
- [nugget_toolkit/README.md](nugget_toolkit/README.md)

</details>



The SPI Rescue feature is a hardware-facilitated recovery mechanism for the Google Titan M (Citadel) chip. It allows a host Application Processor (AP) to push a recovery image to the chip over the SPI bus when the standard firmware is non-functional or when a specific firmware downgrade is required for security research purposes. In this toolkit, SPI rescue is primarily used to downgrade the chip to a vulnerable firmware version (`ec_2020-09-25.bin`) to facilitate the extraction of the Titan M Boot ROM (BROM) [nugget_toolkit/README.md:43-46]().

## Workflow Overview

The transition from a standard firmware binary to a successful SPI rescue involves several stages: partition extraction, format conversion, and transport via the `nosclient` utility.

### Data Flow and Transformation

The following diagram illustrates the transformation of a Citadel firmware image into a format acceptable by the Titan M SPI rescue protocol.

**Citadel Firmware to SPI Rescue Data Flow**

```mermaid
graph TD
    subgraph "Host Environment"
        A["citadel_firmware.bin"] -- "extract-rw_a.py" --> B["RW_A Partition"]
        B -- "bin2rec.py --bin2rec" --> C["recovery.rec"]
        C -- "nosclient write" --> D["SPI Bus"]
    end

    subgraph "Titan M (Citadel)"
        D --> E["BROM/Rescue Mode"]
        E --> F["RW_A Flash Region"]
    end

    style A fill:none,stroke-width:2px
    style C fill:none,stroke-width:2px
    style F fill:none,stroke-width:2px
```
Sources: [README.md:8](), [nugget_toolkit/README.md:45-46]()

## Step 1: Preparing the Recovery Binary

The SPI rescue mechanism does not accept a full Titan M image (which includes RO and multiple RW slots). Instead, it requires the payload destined for the `RW_A` partition, encapsulated in a specific `.rec` container format.

### Extracting the RW_A Partition
The script `extract-rw_a.py` is used to carve the `RW_A` section from a full firmware blob. This is necessary because the rescue mode specifically targets the primary Read-Write slot of the chip [README.md:8]().

### Converting to .rec Format
The `bin2rec.py` utility converts the raw `RW_A` binary into a `.rec` file. This format includes the necessary headers and structure required by the Titan M bootloader's rescue logic [README.md:8]().

**Command Usage:**
```bash
# Convert a binary partition to a .rec file
python3 bin2rec.py --bin2rec input_rw_a.bin output.rec
```

## Step 2: Executing the Downgrade

The primary motivation for using the SPI rescue workflow in this repository is to enable the **BROM Leak** procedure. Modern Titan M firmware versions have patched the vulnerabilities used to dump the Boot ROM. To bypass this, the chip must be downgraded to a known vulnerable version [nugget_toolkit/README.md:43-46]().

### Prerequisites
* **Target Firmware:** `ec_2020-09-25.bin` (the last version vulnerable to the BROM leak primitives).
* **Tooling:** A compiled version of `nosclient` and the `leak.sh` script pushed to the Android device [nugget_toolkit/README.md:48-51]().

### Flashing via nosclient
The `nosclient` utility facilitates the transfer of the `.rec` file over the SPI interface using the `write` command. This interacts with the `NuggetClient` class to communicate with the Titan M's hardware interface [nugget_toolkit/README.md:40]().

**Code Entity Interaction**

```mermaid
sequenceDiagram
    participant U as User (Shell)
    participant NC as nosclient (CLI)
    participant NCL as NuggetClient (C++)
    participant TM as Titan M (Hardware)

    U->>NC: ./nosclient write firmware.rec
    NC->>NCL: NuggetClient::Open()
    NCL->>TM: Initiate SPI Rescue Protocol
    NC->>NCL: NuggetClient::CallApp(RESCUE_APP, ...)
    NCL->>TM: Send .rec Data Blocks
    TM-->>NCL: Status: Success
    NCL->>NC: Return 0
    NC->>U: "Flash Complete"
```
Sources: [nugget_toolkit/README.md:33-40](), [README.md:8]()

## Step 3: BROM Extraction

Once the firmware has been downgraded using the SPI rescue workflow, the chip is in a state where the `leak.sh` script can be executed to extract the Boot ROM [nugget_toolkit/README.md:43-46]().

**BROM Leak Execution:**
```bash
# After successful SPI rescue downgrade
# Execute the leak script on the device
sh leak.sh brom
```
Sources: [nugget_toolkit/README.md:52-53]()

## Summary of Component Roles

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `bin2rec.py` | Encapsulates binary into the `.rec` recovery format. | [bin2rec/]() |
| `extract-rw_a.py` | Isolates the `RW_A` partition from full firmware images. | [bin2rec/]() |
| `nosclient` | Transfers the recovery image to Titan M via SPI. | [nugget_toolkit/]() |
| `ec_2020-09-25.bin` | Target vulnerable firmware required for BROM extraction. | [nugget_toolkit/README.md:45]() |

Sources: [README.md:1-10](), [nugget_toolkit/README.md:43-53]()

---

# Page: rec File Format

# rec File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BHUSA_2022/Titan_BHUSA.pdf](BHUSA_2022/Titan_BHUSA.pdf)
- [README.md](README.md)

</details>



The `.rec` file format is a specialized container used by the Google Titan M (Citadel) chip's SPI rescue feature. This feature allows for the recovery or downgrade of the device firmware via the Serial Peripheral Interface (SPI). The tools in the `bin2rec` directory facilitate the conversion between raw firmware binaries and this recovery format.

## Overview and Purpose

The SPI rescue mechanism primarily targets the **RW_A** (Read-Write A) partition of the Titan M firmware. When the chip is placed in a specific recovery state, it can accept a `.rec` file to overwrite the active firmware partition. This is a critical component of the research workflow for downgrading firmware to versions with known vulnerabilities, such as those required for the BROM extraction process [README.md:8-10]().

### Data Flow: Binary to Rescue

The transformation process involves extracting the specific firmware partition and then encoding it into the record-based format expected by the rescue handler.

```mermaid
graph TD
    subgraph "Firmware Extraction"
        A["Full Firmware Binary (e.g., ec.bin)"] --> B["extract-rw_a.py"]
        B --> C["RW_A Partition Binary"]
    end

    subgraph "Rescue Encoding"
        C --> D["bin2rec.py (--bin2rec)"]
        D --> E[".rec File"]
    end

    subgraph "SPI Rescue Process"
        E --> F["Titan M SPI Interface"]
        F --> G["Titan M RW_A Flash"]
    end
```
**Sources:** [README.md:8-10](), [bin2rec/extract-rw_a.py:1-40](), [bin2rec/bin2rec.py:1-110]()

---

## The RW_A Partition Extraction

The Titan M firmware image is divided into several partitions, including RO (Read-Only), RW_A, and RW_B. The `extract-rw_a.py` script is responsible for isolating the RW_A section from a full firmware dump.

### Implementation Details
The script searches for the RW_A partition by identifying its header, which begins with a specific magic number.

*   **Target Magic:** `0x43495441` ("ATIC" in little-endian, representing "CITA" for Citadel) [bin2rec/extract-rw_a.py:20-22]().
*   **Search Logic:** It iterates through the binary looking for the second occurrence of this magic number, as the first occurrence typically belongs to the RO partition [bin2rec/extract-rw_a.py:24-28]().
*   **Output:** It extracts exactly `0x40000` bytes (256 KB), which corresponds to the standard size of the RW_A partition [bin2rec/extract-rw_a.py:30-34]().

**Sources:** [bin2rec/extract-rw_a.py:10-38]()

---

## .rec File Structure

A `.rec` file is a sequence of records. Each record contains a chunk of data destined for a specific address in the Titan M flash memory.

### Record Layout
Each record follows a strict binary structure:

| Offset | Size | Description |
| :--- | :--- | :--- |
| 0x00 | 4 bytes | **Address**: The destination address in flash (Big-Endian) |
| 0x04 | 1 byte | **Size**: The number of data bytes in this record |
| 0x05 | N bytes | **Data**: The actual firmware payload |
| 0x05+N | 1 byte | **Checksum**: Two's complement of the sum of address, size, and data bytes |

### Implementation in `bin2rec.py`

The `bin2rec.py` script handles the encoding and decoding of these records.

*   **`bin2rec(input_file, output_file)`**: This function reads the RW_A binary and splits it into chunks (typically 128 bytes). For each chunk, it calculates the target address starting from `0x40000` (the start of RW_A in flash) and constructs the record [bin2rec/bin2rec.py:15-38]().
*   **`rec2bin(input_file, output_file)`**: The inverse function. It parses the `.rec` file, validates the checksum for each record, and writes the data to the corresponding offsets in a new binary file [bin2rec/bin2rec.py:41-75]().

### Checksum Calculation
The checksum is used by the Titan M to verify the integrity of each record during the SPI transfer. It is calculated by summing the address bytes, the size byte, and all data bytes, then taking the two's complement of the result (masked to 8 bits) [bin2rec/bin2rec.py:31-33]().

```mermaid
classDiagram
    class RecFileProcessor {
        +bin2rec(input_file, output_file)
        +rec2bin(input_file, output_file)
        -compute_checksum(address, size, data)
    }
    class Record {
        +uint32 address
        +uint8 size
        +bytes data
        +uint8 checksum
    }
    RecFileProcessor ..> Record : creates/parses
```

**Sources:** [bin2rec/bin2rec.py:15-75]()

---

## Technical Workflow: SPI Rescue

The `.rec` file is utilized during the "SPI Rescue" workflow to downgrade the Titan M. This is often a prerequisite for more advanced research, such as exploiting vulnerabilities in older firmware versions to leak the Boot ROM (BROM).

### Step-by-Step Conversion
1.  **Extract:** Run `python3 extract-rw_a.py ec_firmware.bin` to get `rw_a.bin` [bin2rec/extract-rw_a.py:30-38]().
2.  **Convert:** Run `python3 bin2rec.py --bin2rec rw_a.bin rw_a.rec` [bin2rec/bin2rec.py:90-105]().
3.  **Flash:** The resulting `rw_a.rec` is sent to the Titan M over SPI while the chip is in rescue mode.

### Code Entities and Roles

| Entity | Role |
| :--- | :--- |
| `extract-rw_a.py` | Locates the `SignedHeader` magic and carves the 256KB RW_A partition [bin2rec/extract-rw_a.py:20-34](). |
| `bin2rec.py` | Encapsulates partition data into the record format with address headers and checksums [bin2rec/bin2rec.py:15-38](). |
| `RW_A_START_ADDR` | Constant `0x40000` used as the base address for the first record [bin2rec/bin2rec.py:16](). |
| `CHUNK_SIZE` | Constant `128` (0x80) defining the payload size per record [bin2rec/bin2rec.py:17](). |

**Sources:** [bin2rec/bin2rec.py:1-110](), [bin2rec/extract-rw_a.py:1-40](), [README.md:8-10]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey.pdf](BHEU_2021/EU-21-Rossi_Bellom-2021_A_Titan_M_Odyssey.pdf)
- [BHUSA_2022/Titan_BHUSA.pdf](BHUSA_2022/Titan_BHUSA.pdf)
- [README.md](README.md)
- [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf](ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_paper.pdf)
- [ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_slides.pdf](ROOTS/DamianoMelotti_ReversingAndFuzzingTheGoogleTitanMChip_slides.pdf)
- [nugget_toolkit/client/nosclient.cpp](nugget_toolkit/client/nosclient.cpp)
- [nugget_toolkit/client/utils.cpp](nugget_toolkit/client/utils.cpp)
- [nugget_toolkit/exploits/rop.cpp](nugget_toolkit/exploits/rop.cpp)
- [nugget_toolkit/fuzzer/README.md](nugget_toolkit/fuzzer/README.md)
- [nugget_toolkit/nostypes/nostypes.h](nugget_toolkit/nostypes/nostypes.h)
- [nugget_toolkit/scripts/frida/callapp.js](nugget_toolkit/scripts/frida/callapp.js)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and architectural components of the Google Titan M (Citadel) security chip as implemented and researched in this repository.

## Hardware & Architecture

| Term | Definition |
|:---|:---|
| **Citadel** | The internal code name for the Google Titan M security chip hardware and firmware [README.md:8-8](). |
| **Dauntless** | An alternative name often used in the context of Titan M firmware and image headers. |
| **StrongBox** | The Android hardware-backed Keystore implementation provided by Titan M, offering higher security guarantees than TEE-based implementations [nugget_toolkit/client/nosclient.cpp:132-132](). |
| **Nugget OS** | The task-based operating system running on the Titan M's ARM Cortex-M3 core [nugget_toolkit/client/utils.cpp:6-13](). |
| **SPI Rescue** | A hardware-level recovery feature allowing firmware updates or downgrades via the Serial Peripheral Interface (SPI) [README.md:8-8](). |

## Firmware & Memory Concepts

### Flash Partition Layout
The Citadel firmware is divided into several regions within the chip's flash memory.
*   **RO (Read-Only):** The bootloader and root-of-trust portion of the firmware.
*   **RW (Read-Write):** The updateable application layer, usually present in two slots: **RW_A** and **RW_B** for A/B updates [README.md:8-8]().

### SignedHeader
The `SignedHeader` is a data structure at the beginning of firmware images containing metadata such as the magic number, digital signature, key IDs, and versioning information (Epoch, Major, Minor).

**Sources:** [README.md:6-8](), [nugget_toolkit/exploits/rop.cpp:220-220]()

## Communication Protocol (NoS)

The "Nugget OS" communication protocol uses a layered approach to interact with the Application Processor (AP).

### Key Entities in Code

*   **`NuggetClient`**: The primary C++ class used to manage the lifecycle of a connection to the Titan M chip (`Open`, `CallApp`, `Close`) [nugget_toolkit/client/utils.cpp:23-38]().
*   **`NosApp`**: Represents a specific security application (Task) running on the chip (e.g., AVB, Keymaster) [nugget_toolkit/nostypes/nostypes.h:120-130]().
*   **`NosCmd`**: Represents a specific command within an application, including its ID and associated Protobuf request/response messages [nugget_toolkit/nostypes/nostypes.h:105-115]().
*   **`app_status`**: An enumeration of return codes from the chip. `APP_SUCCESS (0)` indicates success, while codes > 1 are used by the fuzzer to identify "interesting" behavior [nugget_toolkit/fuzzer/README.md:7-22]().

### Application IDs
| App Name | ID | Description |
|:---|:---|:---|
| `Nugget` | 0 | System/Kernel level commands [nugget_toolkit/nostypes/nostypes.h:118-118](). |
| `AVB` | 1 | Android Verified Boot [nugget_toolkit/nostypes/nostypes.h:118-118](). |
| `Keymaster` | 2 | StrongBox Key Management [nugget_toolkit/nostypes/nostypes.h:118-118](). |
| `Weaver` | 3 | Password-based data protection [nugget_toolkit/nostypes/nostypes.h:118-118](). |
| `Identity` | 5 | Identity Credential / Mobile Driving License [nugget_toolkit/nostypes/nostypes.h:118-118](). |

**Sources:** [nugget_toolkit/nostypes/nostypes.h:118-120](), [nugget_toolkit/fuzzer/README.md:5-22]()

## Code Entity Map: Communication Flow

The following diagram maps the relationship between high-level protocol concepts and the specific C++ classes and functions in `nugget_toolkit`.

**Communication Lifecycle Diagram**
```mermaid
graph TD
    subgraph "User Space (nosclient)"
        A["main() [nosclient.cpp]"] --> B["callNosCmd() [utils.cpp]"]
        B --> C["NuggetClient::Open() [NuggetClient.h]"]
        B --> D["NuggetClient::CallApp() [NuggetClient.h]"]
        D --> E["nos_call_application() [libnos_transport.so]"]
    end

    subgraph "Protocol Logic (nostypes)"
        F["NosApp [nostypes.h]"] -- contains --> G["NosCmd [nostypes.h]"]
        G -- uses --> H["google::protobuf::Message"]
    end

    B -- lookup --> F
    D -- sends --> H
```
**Sources:** [nugget_toolkit/client/nosclient.cpp:162-162](), [nugget_toolkit/client/utils.cpp:32-38](), [nugget_toolkit/client/utils.cpp:211-237](), [nugget_toolkit/nostypes/nostypes.h:105-130]()

## Exploit & Research Terms

*   **BROM Leak**: A technique used to extract the Boot ROM of the Titan M, typically involving downgrading the firmware to a vulnerable version using `.rec` files [README.md:8-8]().
*   **Oracle**: In the context of the fuzzer, the logic used to determine if a mutation caused a crash or unexpected state. The `nugget_toolkit` fuzzer uses the `app_status` return code as a black-box oracle [nugget_toolkit/fuzzer/README.md:4-6]().
*   **Gadget**: A small sequence of instructions ending in a `pop {pc}` or `bx lr`, used to build ROP chains [nugget_toolkit/exploits/rop.cpp:47-49]().
*   **`init_stack`**: A constant buffer used in exploits to overwrite the stack of a target task to gain control of execution [nugget_toolkit/exploits/rop.cpp:27-41]().

## Code Entity Map: Exploit Primitive

This diagram illustrates how the `ICpushReaderCert_exploit` function bridges the gap from a Protobuf command to a memory corruption primitive.

**Exploit Data Flow Diagram**
```mermaid
graph LR
    subgraph "Exploit Logic [rop.cpp]"
        P["generate_payload()"] -- crafts --> C["ICpushReaderCertRequest"]
        C -- sets --> X["x509Cert (Malicious Buffer)"]
        X -- contains --> G["Gadgets / ROP Chain"]
    end

    subgraph "Execution [rop.cpp]"
        E["ICpushReaderCert_exploit()"] -- calls --> CA["NuggetClient::CallApp(App:5, Cmd:13)"]
        CA -- triggers --> V["Vulnerability in Identity Task"]
        V -- results in --> R["Arbitrary Code Execution"]
    end

    P --> E
```
**Sources:** [nugget_toolkit/exploits/rop.cpp:20-59](), [nugget_toolkit/exploits/rop.cpp:61-90](), [nugget_toolkit/exploits/rop.cpp:117-171]()

## Tooling Abbreviations

*   **`citadelimgloader`**: Ghidra extension for loading and memory-mapping Titan M binaries [README.md:6-6]().
*   **`nugget_toolkit`**: The suite containing `nosclient` (CLI), the fuzzer, and exploit scripts [README.md:7-7]().
*   **`bin2rec`**: Python utility to convert raw binaries into the `.rec` format required by the chip's rescue mode [README.md:8-8]().
*   **`libparser.so`**: A shared library used by Frida scripts to parse and pretty-print NoS messages intercepted at runtime [nugget_toolkit/scripts/frida/callapp.js:17-28]().

**Sources:** [README.md:1-10](), [nugget_toolkit/scripts/frida/callapp.js:1-10]()