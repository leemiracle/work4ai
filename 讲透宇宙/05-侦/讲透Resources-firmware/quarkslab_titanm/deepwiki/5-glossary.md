<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/titanm · page 5 Glossary · fetched 2026-11-16 -->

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