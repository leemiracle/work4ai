<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/titanm · page 3 nugget_toolkit: Dynamic Interaction Toolkit · fetched 2026-11-16 -->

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

