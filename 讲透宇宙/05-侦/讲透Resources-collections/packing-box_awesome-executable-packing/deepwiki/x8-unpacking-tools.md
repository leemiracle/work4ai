<!-- source: DeepWiki mcp.deepwiki.com · repo packing-box/awesome-executable-packing · extra page Unpacking Tools · fetched 2026-11-16 -->

# Unpacking Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents tools from [README.md:714-834]() that **unpack, decompress, decrypt, or deobfuscate** packed executables to recover the original code or payload. These tools are used after a packed sample is identified and before deeper static or dynamic analysis of the recovered binary.

For tools that *identify* which packer was used without performing extraction (PEiD, DIE, APKiD, Capa, PyPackerDetect), see [Detection and Identification Tools (1.5.1)](). For general-purpose binary analysis frameworks that many unpacking tools build on (Angr, DynamoRIO, LIEF, Intel Pin), see [Analysis Frameworks (1.5.3)](). For definitions of OEP, unpacking stub, and related packing operations, see [Executable Packing Concepts (1.1)]().

---

## Unpacking Approaches

All unpacking tools must solve the same core problem: detecting when the unpacking stub has finished recovering the original code in memory, and capturing that code. Tools differ in *how* the stub is executed and *how* the stub-to-original-code boundary is detected.

| Approach | Execution Method | Detection Signal | Limitations |
|---|---|---|---|
| **Emulation** | Software CPU emulator (Unicorn Engine, Bochs) | Code execution in a previously-written region | May not simulate all OS API calls |
| **DBI** | Instrumented native execution (Intel PIN, DynamoRIO) | Write-then-execute memory access pattern | Overhead; vulnerable to anti-instrumentation |
| **Memory monitoring** | Native execution with OS/VM hooks | Write-then-execute memory access pattern | Vulnerable to anti-hooking and anti-dumping |
| **OEP detection** | Native or emulated execution | Control transfer outside the stub region | Requires identifying stub boundaries |
| **Static analysis** | No execution; binary parsing and heuristics | N/A | Only feasible for known, simple packer formats |
| **Format-specific** | Varies | Format or packer-specific signals | Narrow applicability |

Sources: [README.md:714-834]()

### Figure 1: Generic Unpacking Pipeline

**The generic unpacking workflow from packed binary to reconstructed executable**

```mermaid
flowchart LR
    DET["Packer Detection\n(see 1.5.1)"] -.-> PACKED["Packed Executable"]
    PACKED --> STUB["Unpacking Stub Executes"]
    STUB --> DECRP["Original Code\nDecrypted in Memory"]
    DECRP --> OEP_R["OEP Reached"]
    OEP_R --> MDUMP["Memory Dump"]
    MDUMP --> IATFIX["IAT Reconstruction"]
    IATFIX --> RESULT["Reconstructed Executable"]
    RESULT -.-> ANAL["Binary Analysis\n(see 1.5.3)"]
```

Sources: [README.md:714-834]()

---

## Tool Categories

### Emulation-Based Unpackers

Emulation-based tools run the unpacking stub inside a software CPU emulator. No native malware code executes on the host, making this approach safe for live samples.

**`unipacker`** [README.md:823]()
Automatic and platform-independent unpacker for Windows PE binaries. Uses the Unicorn Engine to emulate execution of the unpacking stub. Supports common packers including UPX, MPRESS, FSG, and PEtite. Maintained at `github.com/unipacker/unipacker`.

**`PackerBreaker`** [README.md:770]()
Unpack, decompress, and decrypt programs using advanced emulation technology. Applies multiple heuristics during emulation to detect when the original code is available.

**`VMUnpacker`** [README.md:831]()
Unpacker based on virtual machine technology. Targets executables packed with VM-based protectors by running an internal virtual machine during the unpacking phase.

**`Pandora's Bochs`** [README.md:777]()
Extension to the Bochs PC emulator that monitors execution of unpacking stubs and extracts the original code by observing memory state at stub completion. Available at `0x0badc0.de/gitweb?p=bochs/.git`.

Sources: [README.md:770](), [README.md:777](), [README.md:823](), [README.md:831]()

---

### DBI-Based Unpackers

Dynamic Binary Instrumentation (DBI) tools instrument native execution at the instruction level using frameworks such as Intel PIN or DynamoRIO. They monitor for write-then-execute memory patterns with high fidelity.

**`PINdemonium`** [README.md:796]()
Unpacker for PE files built on Intel PIN. Uses PIN's instrumentation API to trace memory writes and detect when written regions become executed, then dumps the unpacked payload. Available at `github.com/Phat3/PINdemonium`.

**`OmniUnpack`** [README.md:768]()
Fast, generic, and safe unpacking by monitoring execution in real-time and detecting removed layers of packing. Referenced at `doi.org/10.1109/ACSAC.2007.15`.

Sources: [README.md:768](), [README.md:796]()

---

### Generic Memory-Monitoring Unpackers

These tools execute the binary natively (or in a controlled environment) and monitor for the characteristic write-then-execute memory access pattern that signals unpacking completion.

**`MalUnpack`** [README.md:760]()
Dynamic unpacker based on `PE-sieve`. Monitors PE-mapped memory for execution of newly written code and dumps the unpacked payload. Available at `github.com/hasherezade/mal_unpack`.

**`EtherUnpack`** [README.md:743]()
Precision universal automated unpacker, described as the successor of PolyUnpack. Uses hardware virtualization extensions for transparent monitoring without modifying the target process. Available at `ether.gtisc.gatech.edu/web_unpack`.

**`BinUnpack`** [README.md:724]()
Unpacking approach free from tedious memory access monitoring, introducing very small runtime overhead. Referenced at `dl.acm.org/doi/10.1145/3243734.3243771`.

**`Renovo`** [README.md:809]()
Built on TEMU, the dynamic analysis component of BitBlaze. Detects execution of newly-generated code by monitoring memory writes after the program starts. Referenced at `dl.acm.org/doi/10.1145/1314389.1314399`.

**`Justin`** [README.md:754]()
Just-In-Time AV scanning; a generic unpacking solution. Described at `doi.org/10.1007/978-3-540-87403-4_6`.

**`PolyUnpack`** [README.md:797]()
Implementation of the general approach for extracting the original hidden code of PE files without any heuristic assumptions. Available at `github.com/PlatonovIvan/PolyUnpack`.

**Other generic unpackers:**

| Tool | Description | Notes |
|---|---|---|
| `FUU` [README.md:748]() | Fast Universal Unpacker | `github.com/crackinglandia/fuu` |
| `Quick Unpack` [README.md:804]() | Generic unpacker that facilitates the unpacking process | |
| `UU` [README.md:826]() | Universal Unpacker | SAC archive |
| `UUP` [README.md:829]() | Universal exe-file UnPacker | SAC archive |
| `Uundo` [README.md:827]() | Universal Undo — Universal Unpacker | SAC archive |

Sources: [README.md:724](), [README.md:743](), [README.md:748](), [README.md:754](), [README.md:760](), [README.md:797](), [README.md:804](), [README.md:826](), [README.md:827](), [README.md:829]()

---

### OEP Detection Tools

These tools focus on identifying the Original Entry Point (OEP) — the address where control transfers once the unpacking stub finishes. OEP detection is typically combined with a memory dump to extract the reconstructed binary.

**`OEPdet`** [README.md:766]()
Automated original-entry-point detector. Referenced at `ieeexplore.ieee.org/abstract/document/7782073`.

**`GUnpacker`** [README.md:750]()
Shell tool that performs OEP positioning and dumps decrypted code interactively. Available at `qunpack.ahteam.org`.

**`Uunp (IDA Pro plugin)`** [README.md:828]()
IDA Pro debugger plug-in module that automates analysis and unpacking of packed binaries by using IDA Pro's debugger to detect the OEP and produce a clean dump. Referenced at `hex-rays.com/blog/unpacking-mpressed-pe-dlls-with-the-bochs-plugin/`.

Sources: [README.md:750](), [README.md:766](), [README.md:828]()

---

### Virtualization-Specific Unpackers

Virtualizing packers (e.g., VMProtect, Themida, Code Virtualizer) translate original instructions into custom VM bytecode executed by an embedded interpreter. These tools specifically target that class of protection.

**`VMHunt`** [README.md:830]()
Set of tools for analyzing virtualized binary code. Identifies and extracts the virtualized regions by analyzing execution traces. Currently supports 32-bit traces only. Available at `github.com/s3team/VMHunt`.

**`Eureka`** [README.md:744]()
Binary static analysis preparation framework implementing a binary unpacking strategy based on statistical bigram analysis and coarse-grained execution tracing. Available at `eureka.cyber-ta.org`.

Sources: [README.md:744](), [README.md:830]()

---

### Format-Specific Unpackers

Format-specific tools apply knowledge of a particular runtime environment, binary format, or packer's internals to perform targeted extraction.

#### .NET Executables

**`de4dot`** [README.md:734]()
.NET deobfuscator and unpacker. Supports a large number of known .NET obfuscators and packers (ConfuserEx, SmartAssembly, Dotfuscator, and others). Operates both statically and dynamically. Available at `github.com/0xd4d/de4dot`.

**`.NET Deobfuscator`** [README.md:763]()
Curated list of .NET deobfuscators and unpackers maintained at `github.com/NotPrab/.NET-Deobfuscator`.

#### ELF (Linux) Executables

**`Gunpack`** [README.md:68](), [README.md:749]()
A generic unpacking tool for malware, specifically targeting ELF binaries. Described in the documentation as a generic unpacking tool for malware. Available at `github.com/v-p-b/gunpack`.

**`upx-linux-unpacker`** [README.md:825]()
A generic unpacker for UPX-packed Linux executables. Available at `github.com/v-p-b/upx-linux-unpacker`.

### Figure 2: Format-Specific Entity Mapping

**Mapping of format-specific tools to their code-level target environments**

```mermaid
graph TD
    subgraph ".NET Environment"
        D4D["de4dot"]
        NET_LIST[".NET Deobfuscator"]
    end

    subgraph "Linux ELF Environment"
        GUN["Gunpack"]
        UPX_L["upx-linux-unpacker"]
    end

    subgraph "Windows PE Environment"
        UNIP["unipacker"]
        MALU["MalUnpack"]
        PIND["PINdemonium"]
    end

    D4D -- "targets" --> CONFUSER["ConfuserEx"]
    D4D -- "targets" --> DOTF["Dotfuscator"]
    UNIP -- "targets" --> UPX_W["UPX (Windows)"]
    UNIP -- "targets" --> FSG["FSG"]
    GUN -- "targets" --> ELF_M["ELF Malware"]
```

Sources: [README.md:68](), [README.md:734](), [README.md:749](), [README.md:760](), [README.md:763](), [README.md:796](), [README.md:823](), [README.md:825]()

---

