<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/titanm · page 1 Overview · fetched 2026-11-16 -->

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

