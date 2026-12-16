<!-- source: DeepWiki mcp.deepwiki.com · repo miunasu/IDA-Skill · page 4 Analysis Methodologies · fetched 2026-11-16 -->

# Analysis Methodologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [analysis/common-techniques.md](analysis/common-techniques.md)

</details>



## Purpose and Scope

This section documents the domain-specific analysis guides that provide structured approaches for different reverse engineering scenarios. Each methodology defines focused analysis techniques, key indicators, and recommended workflows for specific target types.

Analysis Methodologies serve as decision-making guides for AI Agents and analysts, helping them:
- Select appropriate investigation strategies based on binary characteristics
- Identify relevant indicators and patterns for specific domains
- Choose optimal tool combinations from the Core Tools ([section 2](#2)) and Integrated Analysis Tools ([section 3](#3))
- Apply domain-specific IDAPython APIs documented in the API Reference ([section 5](#5))

For basic IDA Pro operations applicable across all domains, see Common Techniques ([section 4.11](#4.11)).

Sources: [SKILL.md:27-42](), [SKILL.md:115-129]()

## Available Methodologies

IDA-Skill includes ten domain-specific methodologies plus a general techniques reference:

| Methodology | Target Type | Documentation File | Primary Focus Areas |
|-------------|-------------|-------------------|---------------------|
| Malware Analysis | Malicious executables | `analysis/malware-analysis.md` | Process injection, persistence, anti-debug, C2 communication |
| Vulnerability Analysis | Software with potential flaws | `analysis/vulnerability-analysis.md` | Memory corruption, authentication bypass, race conditions |
| Protocol Reverse Engineering | Network/file format handlers | `analysis/protocol-reverse.md` | Packet structures, parsers, state machines |
| Algorithm Recovery | Cryptographic implementations | `analysis/algorithm-recovery.md` | Cipher identification, key extraction, custom crypto |
| Deobfuscation | Packed/obfuscated code | `analysis/deobfuscation.md` | Control flow flattening, string encryption, virtualization |
| Driver Analysis | Kernel-mode components | `analysis/driver-analysis.md` | SSDT hooks, DKOM, device communication |
| Firmware Analysis | Embedded system images | `analysis/firmware-analysis.md` | Architecture detection, MMIO, bootloader analysis |
| Game Reverse Engineering | Gaming software | `analysis/game-reverse.md` | Anti-cheat mechanisms, player data structures, game logic |
| Mobile Application Analysis | Android/iOS apps | `analysis/mobile-analysis.md` | JNI interfaces, Objective-C methods, platform APIs |
| Library Analysis | Static/dynamic libraries | `analysis/library-analysis.md` | FLIRT signatures, SDK identification, API mapping |
| Common Techniques | Universal operations | `analysis/common-techniques.md` | String search, cross-references, type system |

Sources: [SKILL.md:115-129]()

## Methodology Selection Decision Tree

```mermaid
flowchart TD
    Start["Binary Analysis Request"] --> Identify{"Identify Target<br/>Characteristics"}
    
    Identify --> |"Network activity,<br/>persistence,<br/>anti-analysis"| Malware["malware-analysis.md"]
    Identify --> |"Crash patterns,<br/>input validation,<br/>privilege elevation"| Vuln["vulnerability-analysis.md"]
    Identify --> |"Network packets,<br/>file parsing,<br/>IPC"| Protocol["protocol-reverse.md"]
    Identify --> |"Crypto constants,<br/>encoding routines"| Algo["algorithm-recovery.md"]
    Identify --> |"Packed sections,<br/>virtualized code,<br/>junk instructions"| Deobf["deobfuscation.md"]
    Identify --> |"Kernel mode,<br/>IOCTL handlers"| Driver["driver-analysis.md"]
    Identify --> |"ARM/MIPS code,<br/>embedded strings,<br/>no standard libs"| Firmware["firmware-analysis.md"]
    Identify --> |"Game engine imports,<br/>player data,<br/>anti-cheat"| Game["game-reverse.md"]
    Identify --> |"JNI exports,<br/>Objective-C methods"| Mobile["mobile-analysis.md"]
    Identify --> |"Multiple exports,<br/>no main function,<br/>SDK patterns"| Library["library-analysis.md"]
    
    Malware --> InitPhase["Run init_analysis.py"]
    Vuln --> InitPhase
    Protocol --> InitPhase
    Algo --> InitPhase
    Deobf --> InitPhase
    Driver --> InitPhase
    Firmware --> InitPhase
    Game --> InitPhase
    Mobile --> InitPhase
    Library --> InitPhase
    
    InitPhase --> Review["Review Generated Files:<br/>analysis.txt<br/>imports.txt<br/>strings_use_subagent_to_analyse.txt"]
    
    Review --> ApplyMethod["Apply Methodology-Specific<br/>Investigation Techniques"]
    
    ApplyMethod --> SelectTools["Select Analysis Tools"]
    
    SelectTools --> Report["Generate Domain-Specific Report"]
```

Sources: [SKILL.md:29-42](), [SKILL.md:115-129]()

## Top-Down Analysis Strategy

All methodologies follow a consistent hierarchical investigation pattern defined in [SKILL.md:29-33]():

```mermaid
flowchart LR
    OEP["1. Entry Point Analysis<br/>(OEP/TLS Callbacks)"] --> Main["2. Main Function Location<br/>(main/WinMain/DllMain)"]
    Main --> Key["3. Key Function Tracing<br/>(Domain-specific targets)"]
    Key --> Deep["4. Deep Dive<br/>(Critical routines)"]
```

### Analysis Phase Breakdown

| Phase | Objective | IDAPython APIs | Output |
|-------|-----------|----------------|--------|
| **Entry Point Analysis** | Identify program initialization | `idc.get_inf_attr(idc.INF_START_EA)` | Entry point address, TLS callback list |
| **Main Function Location** | Find primary logic entry | `ida_entry.get_entry_qty()`, `ida_entry.get_entry()` | Main function address, startup code flow |
| **Key Function Tracing** | Identify domain-specific targets | `idautils.XrefsTo()`, `idautils.XrefsFrom()` | Call graph, function relationships |
| **Deep Dive** | Detailed analysis of critical routines | `ida_hexrays.decompile()`, `idautils.Heads()` | Decompiled pseudocode, algorithm logic |

Sources: [SKILL.md:29-33]()

## Locating Key Functions: Multi-Source Analysis

Methodologies guide analysts to leverage multiple information sources for identifying critical functions:

```mermaid
graph TB
    Target["Target Binary<br/>(target.exe/target.i64)"]
    
    subgraph "Information Sources"
        Imports["imports.txt<br/>System API Calls"]
        Exports["analysis.txt<br/>Export Table"]
        Strings["strings_use_subagent_to_analyse.txt<br/>String Constants"]
        Xrefs["Cross-References<br/>(idautils.XrefsTo)"]
        Custom["Custom IDAPython Queries"]
    end
    
    Target --> InitAnalysis["init_analysis.py"]
    InitAnalysis --> Imports
    InitAnalysis --> Exports
    InitAnalysis --> Strings
    
    Target --> XrefAnalysis["exec_ida.py<br/>--code idautils.XrefsTo"]
    XrefAnalysis --> Xrefs
    
    Target --> CustomAnalysis["exec_ida.py<br/>--file custom_script.py"]
    CustomAnalysis --> Custom
    
    Imports --> Inference["Functional Inference"]
    Exports --> Inference
    Strings --> Inference
    Xrefs --> Inference
    Custom --> Inference
    
    Inference --> KeyFunctions["Identified Key Functions<br/>(with addresses)"]
    
    KeyFunctions --> DeepAnalysis["ida_hexrays.decompile<br/>Detailed Analysis"]
```

### Key Function Discovery Techniques

| Information Source | Analysis Method | Example Use Case | Relevant APIs |
|-------------------|-----------------|------------------|---------------|
| **Import Table** | Map API calls to functionality | Network APIs → C2 communication | `idc.get_import_module_qty()`, `idc.enum_import_names()` |
| **Export Table** | Analyze exposed interfaces | DLL exports → core functionality | `idautils.Entries()` |
| **String References** | Reverse-lookup string usage | Error messages → error handlers | `idautils.Strings()`, `idautils.XrefsTo()` |
| **Cross-References** | Trace calling relationships | Find callers of suspicious API | `idautils.XrefsTo(ea)`, `idautils.XrefsFrom(ea)` |
| **Custom Queries** | Domain-specific patterns | Find crypto initialization | `ida_search.find_imm()`, `ida_bytes.bin_search()` |

Sources: [SKILL.md:35-41](), [analysis/common-techniques.md:1-50]()

## Methodology-Guided Tool Selection

Each methodology recommends specific tool combinations based on analysis objectives:

```mermaid
graph LR
    subgraph "Methodologies"
        M1["malware-analysis.md"]
        M2["vulnerability-analysis.md"]
        M3["protocol-reverse.md"]
        M4["algorithm-recovery.md"]
        M5["deobfuscation.md"]
    end
    
    subgraph "Core Tools (Section 2)"
        Init["init_analysis.py<br/>Database creation"]
        Exec["exec_ida.py<br/>Script execution"]
    end
    
    subgraph "Integrated Tools (Section 3)"
        REAI["reai.py<br/>Semantic analysis"]
        FindCrypt["findcrypt.py<br/>Crypto detection"]
        mkYARA["mkyara.py<br/>Signature generation"]
        Dump["dump.py<br/>Memory export"]
        ExportCheck["export_check.py<br/>Export analysis"]
    end
    
    M1 --> Init
    M1 --> REAI
    M1 --> mkYARA
    M1 --> ExportCheck
    
    M2 --> Init
    M2 --> REAI
    M2 --> Dump
    
    M3 --> Init
    M3 --> REAI
    M3 --> Dump
    
    M4 --> Init
    M4 --> FindCrypt
    M4 --> Dump
    
    M5 --> Init
    M5 --> Exec
    M5 --> REAI
    
    Init --> IDADatabase["IDA Database<br/>(.i64)"]
    Exec --> IDADatabase
    
    REAI --> IDADatabase
    FindCrypt --> IDADatabase
    mkYARA --> IDADatabase
    Dump --> IDADatabase
    ExportCheck --> IDADatabase
```

### Tool Selection Matrix

| Methodology | Recommended Tools | Rationale |
|-------------|------------------|-----------|
| **Malware Analysis** | `init_analysis.py`, `reai.py`, `mkyara.py`, `export_check.py` | Behavioral understanding (REAI), signature generation (mkYARA), DLL export analysis |
| **Vulnerability Analysis** | `init_analysis.py`, `reai.py`, `dump.py` | Semantic analysis of input validation, memory dump for exploit development |
| **Protocol Reverse** | `init_analysis.py`, `reai.py`, `dump.py` | Parser logic understanding, packet structure extraction |
| **Algorithm Recovery** | `init_analysis.py`, `findcrypt.py`, `dump.py` | Crypto constant detection, algorithm byte extraction |
| **Deobfuscation** | `init_analysis.py`, `exec_ida.py`, `reai.py` | Custom deobfuscation scripts, semantic understanding of recovered code |
| **Driver Analysis** | `init_analysis.py`, `reai.py`, `dump.py` | Kernel function analysis, IOCTL structure extraction |
| **Firmware Analysis** | `init_analysis.py`, `findcrypt.py`, `dump.py` | Bootloader crypto detection, memory region extraction |
| **Game Reverse** | `init_analysis.py`, `reai.py`, `dump.py` | Game logic understanding, data structure extraction |
| **Mobile Analysis** | `init_analysis.py`, `reai.py`, `export_check.py` | JNI/ObjC function analysis, native library exports |
| **Library Analysis** | `init_analysis.py`, `export_check.py`, `mkyara.py` | API surface analysis, library identification signatures |

Sources: [SKILL.md:106-113](), [SKILL.md:115-129]()

## Integrated Analysis Workflow

The following diagram shows how methodologies orchestrate the complete analysis workflow from initialization to reporting:

```mermaid
sequenceDiagram
    participant Analyst as "Analyst/AI Agent"
    participant Methodology as "Methodology Document<br/>(analysis/*.md)"
    participant Init as "init_analysis.py"
    participant IDA as "IDA Pro<br/>(idat64.exe)"
    participant DB as "IDA Database<br/>(.i64)"
    participant Exec as "exec_ida.py"
    participant Tools as "Analysis Tools<br/>(reai/findcrypt/etc)"
    
    Analyst->>Methodology: 1. Select methodology based on binary characteristics
    Methodology-->>Analyst: Return recommended workflow
    
    Analyst->>Init: 2. Initialize analysis<br/>python init_analysis.py target.exe
    Init->>IDA: Launch IDA Pro
    IDA->>DB: Create database with auto-analysis
    IDA-->>Init: Analysis complete
    Init-->>Analyst: Generate analysis.txt,<br/>imports.txt,<br/>strings_use_subagent_to_analyse.txt
    
    Analyst->>Analyst: 3. Review baseline information
    Analyst->>Methodology: Query domain-specific indicators
    Methodology-->>Analyst: Recommend investigation targets
    
    Analyst->>Exec: 4. Execute deep analysis<br/>python exec_ida.py target.i64 --code "..."
    Exec->>IDA: Launch IDA with script
    IDA->>DB: Read database
    Exec->>Tools: Invoke analysis tools
    Tools->>DB: Query/modify data
    Tools-->>Exec: Return results
    Exec-->>Analyst: Output analysis findings
    
    Analyst->>Analyst: 5. Apply methodology-specific techniques
    
    loop Iterative Analysis
        Analyst->>Exec: Execute targeted queries
        Exec->>Tools: Run specialized analysis
        Tools-->>Analyst: Return incremental findings
    end
    
    Analyst->>Analyst: 6. Synthesize domain-specific report
```

Sources: [SKILL.md:12-25](), [SKILL.md:29-42](), [SKILL.md:69-81]()

## Working with String Analysis

Methodologies include critical guidelines for handling string data, which is essential across all analysis domains:

### String Analysis Rules (from SKILL.md)

**Critical Constraint**: [SKILL.md:51-56]() explicitly prohibits directly reading `strings_use_subagent_to_analyse.txt` due to:
- Excessive token consumption (thousands of lines)
- Context window limitations
- Poor information extraction efficiency

### Approved String Analysis Methods

| Method | Use Case | Implementation |
|--------|----------|----------------|
| **Sub-Agent Analysis** | Large-scale string triage | Delegate to specialized agent with targeted context |
| **Grep Search** | Keyword-based filtering | `grep "keyword" strings_use_subagent_to_analyse.txt` |
| **IDAPython Query** | Programmatic string investigation | `exec_ida.py --code "for s in idautils.Strings(): ..."` |

### String-Based Function Location

```python
# Example: Locate function using specific error message
# Execute via: python exec_ida.py target.i64 --file find_by_string.py

import idautils
import idc

target_string = "Connection failed"
for s in idautils.Strings():
    if target_string in str(s):
        string_ea = s.ea
        for xref in idautils.XrefsTo(string_ea):
            func_ea = xref.frm
            func_name = idc.get_func_name(func_ea)
            print(f"String used in: {func_name} at {hex(func_ea)}")
```

Sources: [SKILL.md:50-61](), [analysis/common-techniques.md:7-9]()

## IDAPython API Usage in Methodologies

Methodologies frequently reference specific IDAPython APIs for domain-specific analysis:

### Core API Patterns by Methodology Domain

| Domain | Primary APIs | Typical Usage Pattern |
|--------|-------------|----------------------|
| **Malware** | `idautils.XrefsTo()`, `ida_funcs.get_func()`, `ida_hexrays.decompile()` | Trace API call chains to identify malicious behavior |
| **Vulnerability** | `ida_bytes.get_bytes()`, `ida_typeinf.apply_tinfo()`, `idautils.Heads()` | Analyze buffer operations and type constraints |
| **Protocol** | `ida_struct.get_struc()`, `ida_bytes.get_bytes()`, `idautils.DataRefsFrom()` | Parse structure layouts and data flows |
| **Algorithm** | `ida_bytes.bin_search()`, `ida_search.find_imm()`, `idautils.Functions()` | Search for crypto constants and transformation loops |
| **Deobfuscation** | `ida_bytes.patch_bytes()`, `idc.set_cmt()`, `ida_funcs.add_func()` | Modify code and annotate recovered logic |
| **Driver** | `ida_segment.get_segm_by_name()`, `ida_name.get_name()`, `idautils.XrefsTo()` | Locate IOCTL handlers and dispatch tables |
| **Firmware** | `ida_segment.getseg()`, `ida_bytes.get_bytes()`, `idc.get_inf_attr()` | Identify architecture and extract memory regions |
| **Game** | `ida_struct.add_struc_member()`, `ida_hexrays.decompile()`, `idautils.DataRefsTo()` | Define player structures and locate game loops |
| **Mobile** | `idautils.Names()`, `ida_name.get_name()`, `ida_typeinf.parse_decls()` | Parse JNI signatures and Objective-C method names |
| **Library** | `ida_entry.get_entry_qty()`, `ida_funcs.get_func_name()`, `ida_typeinf.tinfo_t` | Enumerate exports and match FLIRT signatures |

### Quick Reference: Common Operations

From [analysis/common-techniques.md:1-50](), these operations are applicable across all methodologies:

| Operation | API Function | Methodology Relevance |
|-----------|--------------|----------------------|
| String search | `ida_strlist`, `idc.get_strlit_contents()` | All domains - keyword indicators |
| Constant search | `ida_bytes.bin_search()` | Algorithm recovery, crypto detection |
| Batch rename | `idautils.Functions()`, `idc.set_name()` | All domains - code organization |
| Export reports | `idautils.Functions()`, `ida_funcs.get_func()` + JSON | Documentation and automation |
| Traverse instructions | `idautils.Heads()`, `idc.GetDisasm()` | Vulnerability, deobfuscation |
| Cross-references | `idautils.XrefsTo()`, `idautils.XrefsFrom()` | All domains - call graph analysis |
| Instruction pattern search | `ida_search.find_code()` | Deobfuscation, vulnerability |
| Immediate value search | `ida_search.find_imm()` | Algorithm recovery |
| Text search | `ida_search.find_text()` | String-based function location |
| Define structures | `ida_typeinf.tinfo_t` | Protocol, game, mobile analysis |
| Apply types | `ida_typeinf.apply_tinfo()` | Vulnerability, protocol analysis |
| Add comments | `idc.set_cmt()`, `idc.set_func_cmt()` | All domains - annotation |

Sources: [SKILL.md:83-104](), [analysis/common-techniques.md:1-50]()

## Methodology Output Requirements

All methodologies share consistent output expectations defined in [SKILL.md:63-67]():

### Required Documentation Elements

| Element | Description | Format |
|---------|-------------|--------|
| **Function Inventory** | List of key functions with addresses and names | `0x401000: connect_to_server` |
| **Call Relationships** | Documented calling hierarchies | Call graph or text description |
| **Critical Logic** | Annotated suspicious or important code patterns | Pseudocode with explanations |
| **Cryptographic Analysis** | Algorithm identification and key extraction (if applicable) | Algorithm name, key location |

### Example Output Structure

```
## Analysis Summary

### Key Functions Identified
- 0x401000 (network_init): Initializes WinSock, establishes C2 connection
- 0x401250 (decrypt_config): RC4 decryption of embedded configuration
- 0x401500 (inject_payload): Process hollowing implementation

### Call Hierarchy
network_init (0x401000)
  └─> dns_resolve (0x401180)
  └─> tcp_connect (0x4011F0)
      └─> send_beacon (0x401300)

### Critical Logic
Function decrypt_config (0x401250):
- Uses RC4 with 16-byte key at 0x405000
- Decrypts 256 bytes at 0x405100
- Output contains C2 domain: "malicious[.]example[.]com"

### Cryptographic Details
- Algorithm: RC4
- Key: 0x405000 [4A 6F 68 6E ... ]
- Encrypted data: 0x405100-0x405200
```

Sources: [SKILL.md:63-67]()

## Methodology File Locations

All methodology documents are located in the `analysis/` directory at the repository root:

```
analysis/
├── malware-analysis.md        # Section 4.1
├── vulnerability-analysis.md  # Section 4.2
├── protocol-reverse.md        # Section 4.3
├── algorithm-recovery.md      # Section 4.4
├── deobfuscation.md          # Section 4.5
├── driver-analysis.md        # Section 4.6
├── firmware-analysis.md      # Section 4.7
├── game-reverse.md           # Section 4.8
├── mobile-analysis.md        # Section 4.9
├── library-analysis.md       # Section 4.10
└── common-techniques.md      # Section 4.11
```

Each methodology document provides:
- Domain-specific indicators and patterns
- Recommended analysis workflows
- Tool selection guidance
- IDAPython code examples
- Common pitfalls and mitigations

For tool-specific documentation, see [TOOLS.md](). For comprehensive IDAPython API reference, see [API.md]() and the [docs/]() directory.

Sources: [SKILL.md:115-135]()

---

