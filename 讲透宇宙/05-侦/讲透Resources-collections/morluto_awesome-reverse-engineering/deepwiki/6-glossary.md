<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/awesome-reverse-engineering · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/priority-candidates.json](docs/priority-candidates.json)
- [examples/resource-intake/memprocfs_probe.py](examples/resource-intake/memprocfs_probe.py)
- [examples/resource-intake/verified.json](examples/resource-intake/verified.json)
- [tests/test_resource_prerequisites.py](tests/test_resource_prerequisites.py)

</details>



This leaf page defines domain terminology, reverse-engineering concepts, and codebase-specific jargon used across the `awesome-reverse-engineering` repository, complete with code pointers, data structures, and architectural relationships.

Sources: [README.md:1-30](), [docs/priority-candidates.json:1-41](), [examples/resource-intake/verified.json:1-70](), [tests/test_resource_prerequisites.py:25-31]()

---

## 1. Binary Analysis and Reverse Engineering Domain Terms

### Triage
The initial process of rapidly identifying file types, compiler toolchains, packed structures, and basic capabilities of an unknown binary before deep manual analysis or debugging. In the catalog, this corresponds to sections such as [README.md:35]().

### HBC (Hermes Bytecode)
The custom bytecode format executed by the Hermes JavaScript engine (used heavily in React Native applications). In the resource intake pipeline, Hermes bytecode versions 98 and 99 are parsed, disassembled, and tested for landmark extraction [examples/resource-intake/verified.json:41-45]().

### DTB (Directory Table Base)
The physical memory address of a CPU architecture's top-level page directory (e.g., CR3 register on x86). In memory forensics, knowing or searching for the correct DTB is mandatory to resolve virtual addresses to physical memory offsets. It is passed explicitly to memory analysis APIs [examples/resource-intake/memprocfs_probe.py:8]() and verified in manifests [examples/resource-intake/verified.json:161]().

### virt2phys
The operation of translating a virtual memory address within a process context to its corresponding physical RAM offset. This is performed via memory inspection APIs during memory forensics validation [examples/resource-intake/memprocfs_probe.py:14](), [examples/resource-intake/verified.json:56]().

### Golden Bytes
Known-good, invariant byte sequences or magic headers associated with a specific file format, protocol frame, or compiled artifact used by verification scripts to confirm correct parsing or building behavior [examples/resource-intake/verified.json:14, 105]().

### TRC1 Frame
A synthetic protocol frame structure used as a local fixture in testing fuzzing harnesses and packet parsers [examples/resource-intake/verified.json:50, 157]().

### Firmware Rehosting
The technique of executing or emulating firmware binaries (or components of them, such as bootloaders and peripheral drivers) outside of physical hardware, typically via system emulation or user-space emulation layers.

### Symbolic Execution
An advanced static analysis technique where programs are executed with symbolic inputs instead of concrete values, generating mathematical constraints on program paths to discover inputs that reach specific branches or trigger vulnerabilities.

### Instruction Lifting
The process of translating native machine instructions (e.g., x86, ARM) into an intermediate representation (IR) or higher-level semantic language to simplify analysis, decompilation, and automated reasoning.

Sources: [README.md:35](), [examples/resource-intake/verified.json:41-57, 105, 157](), [examples/resource-intake/memprocfs_probe.py:8-14]()

---

## 2. Codebase-Specific Architecture and Data Structures

### MCP (Model Context Protocol)
An open protocol enabling AI models to securely connect to external data sources and tools. In the catalog, MCP integrations provide structured context bridges for debuggers and reverse-engineering frameworks [README.md:29]().

### HOST_MATRIX
A dictionary mapping platform tuples (`sys_platform`, `platform_machine`) to the specific set of optional Python packages required for intake verification on that host [tests/test_resource_prerequisites.py:25-31]().

```
Diagram: HOST_MATRIX Resolution Flow
+------------------------------------+
| tests/test_resource_prerequisites.py|
| HOST_MATRIX configuration          |
+------------------------------------+
                  |
                  v
       [Evaluates sys_platform]
                  |
        +---------+---------+
        |                   |
        v                   v
  [Linux/x86_64]      [Darwin/ARM64]
        |                   |
        v                   v
+------------------+ +------------------+
| Add memprocfs,   | | Empty set (no    |
| keystone-engine, | | native extras    |
| capstone         | | required)        |
+------------------+ +------------------+
```

Sources: [tests/test_resource_prerequisites.py:25-31]()

### duckcfg
A self-authored malware configuration extraction module and YARA rule fixture evaluated by Malduck during resource intake validation [examples/resource-intake/verified.json:38, 85-90]().

### evidence_type
A provenance metadata field in priority ledger records describing the tier of verification backing a catalog entry (e.g., `reproduced` vs `documented`) [docs/priority-candidates.json:15, 50, 81]().

### reproduced_scope
A descriptive string within priority records and verification JSON manifests detailing the exact operational boundaries successfully tested for a tool fixture [docs/priority-candidates.json:36, 101](), [examples/resource-intake/verified.json:10-69]().

### research_priority
A triage classification tag (e.g., `A0`) assigned to candidate tools in the evaluation ledger to prioritize review cadence and integration depth [docs/priority-candidates.json:12, 47, 78]().

### link_exceptions
Known URL paths or domains exempt from standard automated link-checker validation (e.g., intentional 403 endpoints or transient authentication gates).

Sources: [docs/priority-candidates.json:12-50](), [examples/resource-intake/verified.json:35-90]()

---

## 3. Resource Intake Verification Jargon

### Bounded Example
A minimal, deterministic, self-contained test case designed to execute offline within strict timeout and resource limits, verifying a tool's core parser, decompiler, or extraction logic without external network dependencies.

### Resource Intake Evidence
The immutable collection of verification artifacts—including execution logs, dependency hashes, version outputs, and JSON manifests—generated by the intake runner to prove tool reproducibility [examples/resource-intake/verified.json:1-185]().

```
Diagram: Resource Intake Verification Data Flow
+-------------------------------------------------+
| examples/resource-intake/verify.py              |
| Execution Pipeline                              |
+-------------------------------------------------+
          |
          +---> [Check requirements.txt pins]
          |     [tests/test_resource_prerequisites.py]
          |
          +---> [Execute bounded tool fixtures]
          |     - Construct, Scapy, YARA-X, etc.
          |     - memprocfs_probe.py
          |
          v
+-------------------------------------------------+
| Generated Manifests                             |
| - examples/resource-intake/verified.json        |
| - Result logs & golden bytes validation         |
+-------------------------------------------------+
```

Sources: [examples/resource-intake/verified.json:1-185](), [tests/test_resource_prerequisites.py:25-31]()