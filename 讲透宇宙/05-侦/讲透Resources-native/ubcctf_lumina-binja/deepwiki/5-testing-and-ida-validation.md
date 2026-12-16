<!-- source: DeepWiki mcp.deepwiki.com · repo ubcctf/lumina-binja · page 5 Testing and IDA Validation · fetched 2026-11-16 -->

# Testing and IDA Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-calc-all-metadata.py](ida-calc-all-metadata.py)
- [test.py](test.py)

</details>



The testing and validation subsystem provides accuracy-verification tooling designed to compare Binary Ninja signature generation and metadata calculation against IDA Pro's internal Lumina implementation. Because Lumina hashes must align precisely with IDA Pro to ensure metadata interoperability, the test harness automates running IDA Pro headlessly via Frida to intercept ground-truth hashes, while concurrently executing the Binary Ninja `sig/` subsystem to measure accuracy, catch instruction mismatches, and debug mask discrepancies.

For details on the specific child components, see [check_against_ida Harness](#5.1) and [Frida Instrumentation and IDA Script](#5.2).

```mermaid
graph TD
    A["ValidationPipeline"] --> B["check_against_ida"]
    A --> C["ida-calc-all-metadata.py"]
    B --> D["ARCH_MAPPING"]
    C --> E["idat64.exe"]
    
    sub: "Code Entity Space"
    style A stroke:#000,fill:none
    style B stroke:#000,fill:none
    style C stroke:#000,fill:none
    style D stroke:#000,fill:none
    style E stroke:#000,fill:none
```
Sources: [test.py:18-182](), [ida-calc-all-metadata.py:1-55]()

---

## 5.1. check_against_ida Harness

The validation harness coordinates a dual-execution pipeline where a target binary is analyzed simultaneously by a headless instance of IDA Pro and a Binary Ninja `BinaryView`. The `check_against_ida` function [test.py:18-182] spawns IDA Pro with an automation script, attaches a Frida instrumentation session to capture expected cryptographic hashes and metadata buffers, and then computes equivalent metadata using Binary Ninja's architecture mapping modules (`ARCH_MAPPING`) [test.py:8-10, 100].

For comprehensive technical details on the test execution loop, Capstone disassembly diffing, mask comparisons, and accuracy metrics reporting, see [check_against_ida Harness](#5.1).

```mermaid
graph TD
    F["BinaryNinjaView"] --> G["ARCH_MAPPING"]
    G --> H["calc_func_metadata"]
    H --> I["ActualHashes"]
    
    sub: "Code Entity Space"
    style F stroke:#000,fill:none
    style G stroke:#000,fill:none
    style H stroke:#000,fill:none
    style I stroke:#000,fill:none
```
Sources: [test.py:18-182]()

---

## 5.2. Frida Instrumentation and IDA Script

To extract ground-truth signatures without relying on an external network server, the validation framework pairs IDA Pro with the driver script `ida-calc-all-metadata.py` [ida-calc-all-metadata.py:1-56] and a Frida script injected into `ida64.dll` [test.py:34-87]. The helper script waits for auto-analysis to complete [ida-calc-all-metadata.py:17], iterates through all non-external functions [ida-calc-all-metadata.py:44-46], and programmatically triggers IDA's Lumina pull action (`LuminaIDAViewPullMd`) [ida-calc-all-metadata.py:48]. Concurrently, Frida intercepts key internal symbols (`calc_func_metadata`, `MD5Update`, `MD5Final`) to record exact function boundaries and MD5 inputs directly from memory [test.py:51-78].

For further details regarding memory address resolution, hook installation logic, and message payload construction, see [Frida Instrumentation and IDA Script](#5.2).

```mermaid
graph TD
    J["ida-calc-all-metadata.py"] --> K["LuminaIDAViewPullMd"]
    K --> L["calc_func_metadata"]
    L --> M["MD5Update"]
    M --> N["MD5Final"]
    
    sub: "Code Entity Space"
    style J stroke:#000,fill:none
    style K stroke:#000,fill:none
    style L stroke:#000,fill:none
    style M stroke:#000,fill:none
    style N stroke:#000,fill:none
```
Sources: [test.py:18-87](), [ida-calc-all-metadata.py:1-55]()

---

