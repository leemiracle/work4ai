<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/awesome-reverse-engineering · extra page Per-Tool Verification Cases · fetched 2026-11-16 -->

# Per-Tool Verification Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/resource-examples.yml](.github/workflows/resource-examples.yml)
- [.gitignore](.gitignore)
- [examples/resource-intake/BranchDemo.java](examples/resource-intake/BranchDemo.java)
- [examples/resource-intake/Probe.java](examples/resource-intake/Probe.java)
- [examples/resource-intake/hbc_fixture.js](examples/resource-intake/hbc_fixture.js)
- [examples/resource-intake/malduck_modules/duckcfg/__init__.py](examples/resource-intake/malduck_modules/duckcfg/__init__.py)
- [examples/resource-intake/malduck_modules/duckcfg/duckcfg.yar](examples/resource-intake/malduck_modules/duckcfg/duckcfg.yar)
- [examples/resource-intake/verified.json](examples/resource-intake/verified.json)
- [examples/resource-intake/verify.py](examples/resource-intake/verify.py)
- [lychee.toml](lychee.toml)

</details>



## Purpose and Scope

This page provides a detailed technical walkthrough of the ten bounded verification fixtures implemented in `examples/resource-intake/verify.py` [examples/resource-intake/verify.py:1-136]() and supported by auxiliary test assets. Each verification case executes an isolated, deterministic check against a pinned library version to assert correct parsing, generation, emulation, disassembly, or manipulation capabilities without relying on external network access or live target infrastructure. The verification manifest is recorded in `examples/resource-intake/verified.json` [examples/resource-intake/verified.json:1-185]().

---

## Tool-by-Tool Architecture and Verification Walkthrough

```mermaid
graph TD
    subgraph "Verification Runner Space"
    CLI["verify.py CLI Entrypoint"] --> Runner["verify.py:run()"]
    end

    subgraph "Fixture Execution Space"
    Runner --> Construct["Construct Binary Structs"]
    Runner --> Scapy["Scapy Packet Processing"]
    Runner --> YaraX["YARA-X Rule Matching"]
    Runner --> Vineflower["Vineflower Decompilation"]
    Runner --> Malduck["Malduck Extractor"]
    Runner --> HermesDec["hermes-dec & hermesc"]
    Runner --> Boofuzz["boofuzz TRC1 Protocol"]
    Runner --> MemProcFS["MemProcFS Synthetic Probe"]
    Runner --> Keystone["Keystone/Capstone Assembler"]
    Runner --> EspTool["esptool Image Header Check"]
    end

    subgraph "Code Entity Space"
    Construct -.-> GoldenBytes["verify.py:GOLDEN"]
    Vineflower -.-> BranchDemo["BranchDemo.java"]
    Malduck -.-> DuckExtractor["malduck_modules/duckcfg/__init__.py"]
    HermesDec -.-> HBCFixture["hbc_fixture.js"]
    MemProcFS -.-> MemProbe["memprocfs_probe.py"]
    end
```
*Sources: [examples/resource-intake/verify.py:1-64](), [examples/resource-intake/verified.json:9-70](), [examples/resource-intake/BranchDemo.java:1-16]()*

---

### 1. Construct (`Construct`)
* **Version**: `2.10.70` [examples/resource-intake/verified.json:12]()
* **Scope**: Golden bytes parsing/building, magic validation, truncation handling, and trailing-data rejection [examples/resource-intake/verified.json:14]().
* **Implementation**: The Construct fixture defines a declarative binary structure matching the golden byte sequence `534d4b310500017472616365` (`SMK1` magic header followed by version and string payload) [examples/resource-intake/verify.py:28](). It asserts that building the model reproduces the exact byte sequence, and parsing invalid buffers raises explicit container or parsing exceptions when magic bytes are mismatched or trailing data is present.

*Sources: [examples/resource-intake/verify.py:28](), [examples/resource-intake/verified.json:10-15]()

---

### 2. Scapy (`Scapy`)
* **Version**: `2.8.0` [examples/resource-intake/verified.json:18]()
* **Scope**: Offline packet/PCAP round-trip construction and independent IP/UDP checksum calculation without network transmission [examples/resource-intake/verified.json:20]().
* **Implementation**: Uses Scapy packet layers (`IP`, `UDP`) to build synthetic datagrams, serializes them to raw byte strings, parses them back, and verifies independent checksum utilities like RFC 1071-style algorithms implemented in `verify.py` (`checksum()`) [examples/resource-intake/verify.py:69-76]().

*Sources: [examples/resource-intake/verify.py:69-76](), [examples/resource-intake/verified.json:16-21]()

---

### 3. YARA-X (`YARA-X`)
* **Version**: `1.21.0` [examples/resource-intake/verified.json:24]()
* **Scope**: Python API positive/negative rule matching and strict-regex compilation error enforcement [examples/resource-intake/verified.json:26]().
* **Implementation**: Compiles YARA-X rules via its Python bindings against synthetic byte arrays. It verifies that matching rules successfully identify target signatures, non-matching byte streams yield empty results, and malformed regular expressions correctly throw compilation exceptions (`CompileError`).

*Sources: [examples/resource-intake/verified.json:22-27]()

---

### 4. Vineflower (`Vineflower`)
* **Version**: `1.12.0` [examples/resource-intake/verified.json:30]()
* **Scope**: Java 17 record and switch expression decompilation, bytecode rebuild, main output, and five branch vectors [examples/resource-intake/verified.json:32]().
* **Implementation**: Compiles `BranchDemo.java` [examples/resource-intake/BranchDemo.java:1-16]() and `Probe.java` [examples/resource-intake/Probe.java:1-7]() using `javac 17`, executes Vineflower JAR to decompile the classes, and validates branch evaluation outcomes against expected outputs (`-1:-1`, `0:11`, `1:22`, `2:22`, `9:-1`) [examples/resource-intake/verify.py:29]().

```mermaid
graph LR
    JavaSrc["BranchDemo.java & Probe.java"] --> Javac["javac 17"]
    Javac --> ClassFiles["Compiled .class Bytecode"]
    ClassFiles --> Vineflower["Vineflower JAR (1.12.0)"]
    Vineflower --> Decompiled["Decompiled Java Source"]
    Decompiled --> Exec["Execution Verification"]
    Exec --> Expected["Expected Branch Vectors"]
```
*Sources: [examples/resource-intake/verify.py:29](), [examples/resource-intake/verified.json:28-34](), [examples/resource-intake/BranchDemo.java:1-16](), [examples/resource-intake/Probe.java:1-7]*

---

### 5. Malduck (`Malduck`)
* **Version**: `4.4.1` [examples/resource-intake/verified.json:36]()
* **Scope**: Self-authored YARA-triggered extractor (`duckcfg`) and RC4 configuration decryption; validation against wrong keys and missing markers [examples/resource-intake/verified.json:38]().
* **Implementation**: Utilizes a custom Malduck extractor class `DuckCfg` defined in `malduck_modules/duckcfg/__init__.py` [examples/resource-intake/malduck_modules/duckcfg/__init__.py:5-25]() paired with `duckcfg.yar` [examples/resource-intake/malduck_modules/duckcfg/duckcfg.yar:1-7](). The extractor reads an 8-byte RC4 key, decrypts a size-prefixed configuration payload, and parses command-and-control URLs, campaign identifiers, and sleep timers.

*Sources: [examples/resource-intake/malduck_modules/duckcfg/__init__.py:1-25](), [examples/resource-intake/malduck_modules/duckcfg/duckcfg.yar:1-7](), [examples/resource-intake/verified.json:35-39]()

---

### 6. hermes-dec (`hermes-dec`)
* **Version**: `0.1.8` [examples/resource-intake/verified.json:42]()
* **Scope**: Hermes Bytecode (HBC) versions 98 and 99 compilation at `-g0`/`-g1` optimization levels, header validation, disassembly, pseudo-code landmark verification, and debug-info parsing error handling [examples/resource-intake/verified.json:44]().
* **Implementation**: `verify_hermes_dec(work)` [examples/resource-intake/verify.py:106-136]() fetches pinned Hermes compiler packages (`hermesc`), compiles `hbc_fixture.js` [examples/resource-intake/examples/resource-intake/hbc_fixture.js:1-11](), and runs `hbc-file-parser`, `hbc-disassembler`, and `hbc-decompiler`. It asserts that `-g1` debug info parsing triggers expected type errors while disassembly retains structural landmarks like `Function #1 "classify"`.

```mermaid
graph TD
    JS["hbc_fixture.js"] --> Hermesc["hermesc Compiler (v98/v99)"]
    Hermesc --> HBC["HBC Binary (-g0 / -g1)"]
    HBC --> Parser["hbc-file-parser"]
    HBC --> Disasm["hbc-disassembler (.hasm)"]
    HBC --> Decomp["hbc-decompiler (.js)"]
    Parser --> AssertVersion["Verify Bytecode Version"]
    Disasm --> AssertLandmarks["Verify Function Landmarks"]
    Decomp --> NodeExec["Node.js Execution & Output Check"]
```
*Sources: [examples/resource-intake/verify.py:106-136](), [examples/resource-intake/hbc_fixture.js:1-10](), [examples/resource-intake/verified.json:40-45]()

---

### 7. boofuzz (`boofuzz`)
* **Version**: `0.4.2` [examples/resource-intake/verified.json:48]()
* **Scope**: Localhouse TRC1 protocol verification, default frame generation, 575 payload mutations with correct length/CRC checks, and session termination handling [examples/resource-intake/verified.json:50]().
* **Implementation**: Stands up a local loopback server session to test mutation generation for the TRC1 protocol. Asserts that 575 mutations maintain structural integrity, correct checksums, and that unread replies or stopped targets complete gracefully without runner crashes.

*Sources: [examples/resource-intake/verified.json:46-51]()

---

### 8. MemProcFS (`MemProcFS`)
* **Version**: `5.19.0` [examples/resource-intake/verified.json:54]()
* **Scope**: Synthetic raw memory image physical read, user-supplied DTB fallback process lookup, virtual memory read, `virt2phys` translation, and `/memory.pmem` extraction without Windows OS analysis [examples/resource-intake/verified.json:56]().
* **Implementation**: Executed via `memprocfs_probe.py`, constructing synthetic raw memory images containing PML4/PDPT/PD/PT paging structures to test page-table walks and virtual-to-physical address translation (`virt2phys`).

*Sources: [examples/resource-intake/verify.py:44-46](), [examples/resource-intake/verified.json:52-57]()

---

### 9. Keystone / Capstone (`Keystone`)
* **Versions**: Keystone `0.9.2`, Capstone `5.0.9` [examples/resource-intake/verified.json:60]()
* **Scope**: x86-64 and ARM64 instruction assembly and disassembly, hand-encoded byte validation, base-relative branches vs literal RIP displacement, and error code verification for unencodable immediates [examples/resource-intake/verified.json:62]().
* **Implementation**: Assembles strings like `push rbp; mov rbp, rsp` [examples/resource-intake/verify.py:50]() and ARM64 branch instructions using Keystone [examples/resource-intake/verify.py:52-55](), cross-validating the generated byte sequences against manually derived opcodes from architecture reference manuals.

*Sources: [examples/resource-intake/verify.py:47-55](), [examples/resource-intake/verified.json:58-63]()

---

### 10. esptool (`esptool`)
* **Version**: `5.6.0` [examples/resource-intake/verified.json:66]()
* **Scope**: Offline image information extraction on synthetic ESP32 memory images (headers, segments, checksums, and SHA-256 digests), chip ID auto-detection, and corruption handling [examples/resource-intake/verified.json:68]().
* **Implementation**: Constructs synthetic ESP32 bootloader/app binary images with header magic, segment descriptors, and checksum bytes. Asserts that checksum or hash mismatches, truncated segments, and chip overrides behave according to expected CLI exit codes and validation output.

*Sources: [examples/resource-intake/verify.py:56-63](), [examples/resource-intake/verified.json:64-69]()

---

Sources: [examples/resource-intake/verify.py:1-136](), [examples/resource-intake/verified.json:1-185](), [.github/workflows/resource-examples.yml:1-57]()

---

