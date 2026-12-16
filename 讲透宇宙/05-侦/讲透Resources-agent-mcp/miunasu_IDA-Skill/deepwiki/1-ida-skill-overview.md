<!-- source: DeepWiki mcp.deepwiki.com · repo miunasu/IDA-Skill · page 1 IDA-Skill Overview · fetched 2026-11-16 -->

# IDA-Skill Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SKILL.md](SKILL.md)

</details>



## Purpose and Scope

This document provides a high-level overview of IDA-Skill, an AI Agent skill package that enables automated reverse engineering and malware analysis using IDA Pro. It covers the system's purpose, architecture, core components, and how AI agents interact with the tool suite.

For detailed information about specific components, see:
- **Installation and configuration**: [Getting Started](#1.1)
- **Detailed architecture and workflow**: [Architecture and Workflow](#1.2)
- **Entry point tools**: [Core Tools](#2)
- **Specialized analysis tools**: [Integrated Analysis Tools](#3)
- **Domain-specific analysis guides**: [Analysis Methodologies](#4)
- **IDAPython programming reference**: [IDAPython API Reference](#5)

---

## What is IDA-Skill

IDA-Skill is an AI Agent skill package that enables AI systems to perform reverse engineering and malware analysis tasks using IDA Pro, mimicking the workflow of human security analysts. The system operates entirely through static analysis—no code execution or debugging is performed.

**Core Capabilities:**

| Capability | Description |
|------------|-------------|
| Automated Malicious Behavior Detection | Analyze C2 communication, process injection, persistence mechanisms |
| Code Functionality Understanding | Identify function purposes, encryption algorithms, data flows |
| Key Information Extraction | Import tables, strings, opcode features, YARA rules |
| Threat Indicator Location | IP addresses, domains, file paths, registry keys |
| AI-Assisted Semantic Analysis | LLM-based function analysis and automatic renaming |

**Sources:** [SKILL.md:1-136](), [README.md:1-132](), [README_EN.md:1-131]()

---

## System Architecture

```mermaid
graph TB
    subgraph "User_Interaction"
        User["Security Analyst/<br/>Researcher"]
        AIAgent["AI Agent"]
    end
    
    subgraph "Configuration"
        ConfigJSON["config.json"]
        REAIConfig["tools/reai.py<br/>API_KEY, API_URL, MODEL"]
    end
    
    subgraph "Entry_Point_Tools"
        InitAnalysis["init_analysis.py"]
        ExecIDA["exec_ida.py"]
    end
    
    subgraph "External_Dependencies"
        IDAProBinary["IDA Pro<br/>idat64.exe"]
        LLMService["LLM API<br/>OpenAI/Azure/DeepSeek"]
    end
    
    subgraph "Integrated_Tools"
        REAI["tools/reai.py<br/>AI Function Analysis"]
        FindCrypt["tools/findcrypt.py<br/>Crypto Detection"]
        mkYARA["tools/mkyara.py<br/>YARA Generation"]
        Dump["tools/dump.py<br/>Memory Export"]
        ExportCheck["tools/export_check.py<br/>Export Analysis"]
    end
    
    subgraph "Analysis_Guides"
        MalwareDoc["analysis/malware-analysis.md"]
        VulnDoc["analysis/vulnerability-analysis.md"]
        ProtocolDoc["analysis/protocol-reverse.md"]
        AlgoDoc["analysis/algorithm-recovery.md"]
        DeobfDoc["analysis/deobfuscation.md"]
        OtherDocs["analysis/driver-analysis.md<br/>analysis/firmware-analysis.md<br/>analysis/game-reverse.md<br/>analysis/mobile-analysis.md<br/>analysis/library-analysis.md"]
    end
    
    subgraph "Data_Artifacts"
        IDADatabase[".i64 Database"]
        AnalysisTxt["analysis.txt"]
        ImportsTxt["imports.txt"]
        StringsTxt["strings_use_subagent_to_analyse.txt"]
        YaraRules["YARA Rules .yar"]
        MemDumps["Memory Dumps .bin"]
    end
    
    User -->|"configures"| ConfigJSON
    User -->|"configures"| REAIConfig
    AIAgent -->|"reads"| MalwareDoc
    AIAgent -->|"reads"| VulnDoc
    AIAgent -->|"reads"| ProtocolDoc
    AIAgent -->|"invokes"| InitAnalysis
    AIAgent -->|"invokes"| ExecIDA
    
    ConfigJSON -->|"specifies path"| IDAProBinary
    REAIConfig -->|"connects to"| LLMService
    
    InitAnalysis -->|"launches"| IDAProBinary
    ExecIDA -->|"launches"| IDAProBinary
    
    IDAProBinary -->|"creates/modifies"| IDADatabase
    
    InitAnalysis -->|"generates"| AnalysisTxt
    InitAnalysis -->|"generates"| ImportsTxt
    InitAnalysis -->|"generates"| StringsTxt
    
    ExecIDA -->|"invokes"| REAI
    ExecIDA -->|"invokes"| FindCrypt
    ExecIDA -->|"invokes"| mkYARA
    ExecIDA -->|"invokes"| Dump
    ExecIDA -->|"invokes"| ExportCheck
    
    REAI -->|"queries"| LLMService
    REAI -->|"reads/writes"| IDADatabase
    FindCrypt -->|"reads"| IDADatabase
    mkYARA -->|"reads"| IDADatabase
    mkYARA -->|"generates"| YaraRules
    Dump -->|"reads"| IDADatabase
    Dump -->|"generates"| MemDumps
    ExportCheck -->|"reads"| IDADatabase
```

**Architecture Summary:**

The system follows a three-tier architecture:

1. **Entry Layer**: `init_analysis.py` and `exec_ida.py` serve as the primary interfaces for AI agents
2. **Processing Layer**: IDA Pro (`idat64.exe`) performs disassembly, decompilation, and stores results in `.i64` databases
3. **Analysis Layer**: Five specialized tools (`reai.py`, `findcrypt.py`, `mkyara.py`, `dump.py`, `export_check.py`) provide focused capabilities

All tools operate on the IDA database created by `init_analysis.py`, enabling modular and iterative analysis workflows.

**Sources:** [SKILL.md:1-136](), [README.md:1-132]()

---

## Core Entry Point Tools

### init_analysis.py

**Purpose:** Initialize analysis of a new binary sample by creating an IDA database and extracting baseline information.

**Invocation:**
```bash
python skills/ida/tools/init_analysis.py target.exe
python skills/ida/tools/init_analysis.py target.exe ./result
```

**Generated Artifacts:**

| File | Content |
|------|---------|
| `analysis.txt` | Basic information + Export table + OEP decompilation |
| `imports.txt` | Import table (DLLs and API functions) |
| `strings_use_subagent_to_analyse.txt` | Strings categorized by encoding, filtered for noise |
| `.i64` | IDA Pro database file |

**Key Characteristics:**
- Automatically launches IDA Pro in batch mode
- Performs initial auto-analysis
- Extracts all fundamental information in one pass
- Creates the database that all subsequent tools operate on

**Sources:** [SKILL.md:12-26]()

### exec_ida.py

**Purpose:** Execute IDAPython code or scripts against an existing IDA database for deep analysis.

**Invocation Modes:**

```bash
# Execute inline code
python skills/ida/tools/exec_ida.py target.i64 --code "print('Entry Point:', hex(idc.get_inf_attr(idc.INF_START_EA)))"

# Execute script file
python skills/ida/tools/exec_ida.py target.i64 --file analyze.py
```

**Key Characteristics:**
- Operates on pre-existing `.i64` databases
- Provides access to full IDAPython API
- Used to invoke specialized tools (`reai.py`, `findcrypt.py`, etc.)
- Enables custom analysis scripts

**Sources:** [SKILL.md:69-81]()

---

## Analysis Workflow

```mermaid
sequenceDiagram
    participant AIAgent as "AI Agent"
    participant SKILLMD as "SKILL.md"
    participant InitAnalysis as "init_analysis.py"
    participant IDA as "idat64.exe"
    participant Database as ".i64 Database"
    participant ExecIDA as "exec_ida.py"
    participant Tools as "Analysis Tools"
    participant LLM as "LLM API"
    
    AIAgent->>SKILLMD: Read documentation
    SKILLMD-->>AIAgent: Return capabilities & workflow
    
    AIAgent->>InitAnalysis: Initialize analysis for target.exe
    InitAnalysis->>IDA: Launch with target.exe
    IDA->>Database: Create & populate .i64
    IDA-->>InitAnalysis: Complete auto-analysis
    InitAnalysis-->>AIAgent: Return analysis.txt, imports.txt, strings.txt
    
    AIAgent->>AIAgent: Review baseline information
    AIAgent->>AIAgent: Identify functions of interest
    
    AIAgent->>ExecIDA: Execute IDAPython analysis
    ExecIDA->>IDA: Launch with .i64
    ExecIDA->>Tools: Invoke specific tool
    
    alt REAI Analysis
        Tools->>Database: Read function decompilation
        Tools->>LLM: Send for semantic analysis
        LLM-->>Tools: Return function purpose
        Tools->>Database: Update with names/comments
    else FindCrypt
        Tools->>Database: Scan for crypto constants
        Tools-->>ExecIDA: Return algorithm list
    else mkYARA
        Tools->>Database: Extract code patterns
        Tools-->>ExecIDA: Generate YARA rules
    else Dump
        Tools->>Database: Read memory regions
        Tools-->>ExecIDA: Export binary data
    else Export Check
        Tools->>Database: Analyze export table
        Tools-->>ExecIDA: Return anomaly report
    end
    
    ExecIDA-->>AIAgent: Return analysis results
    AIAgent->>AIAgent: Synthesize findings
    AIAgent-->>AIAgent: Generate comprehensive report
```

**Workflow Phases:**

1. **Initialization** ([init_analysis.py:all]()): Create database and extract baseline data
2. **Review** (AI Agent): Analyze initial reports to identify areas of interest
3. **Deep Analysis** ([exec_ida.py:all]()): Execute targeted analysis using specialized tools
4. **Synthesis** (AI Agent): Combine results and generate findings

**Sources:** [SKILL.md:29-67]()

---

## Integrated Analysis Tools

IDA-Skill includes five specialized tools accessible via `exec_ida.py`. Each tool addresses a specific analysis need:

### Tool Matrix

| Tool | File | Primary Function | External Dependency |
|------|------|------------------|---------------------|
| **REAI** | `tools/reai.py` | LLM-based semantic function analysis | LLM API (OpenAI/Azure/DeepSeek) |
| **FindCrypt** | `tools/findcrypt.py` | Cryptographic constant detection | None |
| **mkYARA** | `tools/mkyara.py` | YARA signature generation | None |
| **Dump** | `tools/dump.py` | Memory region export | None |
| **Export Check** | `tools/export_check.py` | DLL export anomaly detection | None |

### REAI - AI Function Analysis

**Capabilities:**
- Automatically identify function purposes using LLM
- Rename functions with semantic names (`sub_401000` → `AI_decrypt_config`)
- Add comments explaining sub-function calls
- Support recursive call chain analysis

**Configuration:** Set API credentials in [tools/reai.py]():
```python
API_KEY = "sk-..."           # API key
API_URL = "https://..."      # Endpoint (supports multiple providers)
MODEL = "gpt-4"              # Model name
```

**Analysis Modes:**
- `check`: Analyze single function
- `analyze`: Recursively analyze call chain
- `topology`: Visualize function relationships

For detailed usage, see [REAI - AI Function Analysis](#3.1).

**Sources:** [README.md:55-70](), [README_EN.md:54-69](), [SKILL.md:108]()

### FindCrypt - Cryptographic Detection

**Capabilities:**
- Detect cryptographic constants in binary code
- Identify standard algorithms: AES, DES, RC4, Blowfish, TEA
- Identify hash functions: MD5, SHA1, SHA256
- Identify encoding schemes: Base64, CRC32

For detailed usage, see [FindCrypt - Cryptographic Detection](#3.2).

**Sources:** [README.md:74-81](), [README_EN.md:73-81](), [SKILL.md:109]()

### mkYARA - YARA Rule Generation

**Capabilities:**
- Generate YARA detection rules from code ranges
- Support multiple matching modes (strict/normal/loose)
- Extract opcode signatures
- Generate rules for malware detection

For detailed usage, see [mkYARA - YARA Rule Generation](#3.3).

**Sources:** [README.md:85-92](), [README_EN.md:84-92](), [SKILL.md:110]()

### Dump - Memory Export

**Capabilities:**
- Export address ranges, segments, or functions
- Support multiple output formats: raw, hex, c_array, python
- Extract code or data for external analysis

For detailed usage, see [Dump - Memory Export](#3.4).

**Sources:** [README.md:96-100](), [README_EN.md:95-100](), [SKILL.md:111]()

### Export Check - DLL Analysis

**Capabilities:**
- Analyze DLL export function sizes
- Detect anomalous export patterns
- Identify small functions in export sequences that may indicate hooks

For detailed usage, see [Export Check - DLL Analysis](#3.5).

**Sources:** [README.md:104-108](), [README_EN.md:103-108](), [SKILL.md:112]()

---

## Analysis Methodologies

IDA-Skill provides domain-specific analysis guides that instruct AI agents on how to approach different reverse engineering scenarios. Each methodology is documented in the `analysis/` directory:

### Methodology Overview

| Analysis Target | Documentation | Key Focus Areas |
|----------------|---------------|-----------------|
| Malicious software | [analysis/malware-analysis.md]() | Process injection, persistence, anti-debug |
| Security vulnerabilities | [analysis/vulnerability-analysis.md]() | Buffer overflows, UAF, authentication bypass |
| Network protocols | [analysis/protocol-reverse.md]() | Packet structures, file parsing |
| Cryptographic algorithms | [analysis/algorithm-recovery.md]() | Crypto constants, custom algorithms |
| Obfuscated code | [analysis/deobfuscation.md]() | Control flow flattening, string decryption |
| Kernel drivers | [analysis/driver-analysis.md]() | SSDT hooks, DKOM techniques |
| Embedded firmware | [analysis/firmware-analysis.md]() | Architecture analysis, MMIO |
| Gaming software | [analysis/game-reverse.md]() | Anti-cheat, player data structures |
| Mobile applications | [analysis/mobile-analysis.md]() | JNI functions, ObjC methods |
| Static libraries | [analysis/library-analysis.md]() | FLIRT signatures, third-party SDKs |

### Common Analysis Workflow

All methodologies follow the top-down analysis strategy documented in [SKILL.md:29-48]():

1. **Entry Point Analysis** - Start from OEP (Original Entry Point)
2. **Main Function Location** - Identify program entry (main/WinMain/DllMain)
3. **Function Tracing** - Deep dive into key functionality

**Key Analysis Techniques:**
- **Import table analysis** ([imports.txt]()): Identify used system APIs
- **Export table analysis** ([analysis.txt]()): Identify DLL interfaces
- **String reference tracking** ([strings_use_subagent_to_analyse.txt]()): Locate string usage
- **Cross-reference analysis**: Use `idautils.XrefsTo()` and `idautils.XrefsFrom()`
- **Decompilation review**: Use `ida_hexrays.decompile(ea)`

For comprehensive technique reference, see [Common Techniques](#4.11).

**Sources:** [SKILL.md:117-130]()

---

## AI Agent Integration

### How AI Agents Use IDA-Skill

AI agents interact with IDA-Skill by reading documentation and invoking tools. The primary documentation file is [SKILL.md](), which provides:

1. **Security rules** - Static analysis only, no code execution
2. **Quick start guide** - Using `init_analysis.py`
3. **Analysis methodology** - Top-down workflow
4. **API reference** - Quick IDAPython function lookup
5. **Tool documentation** - Integrated tool capabilities

### Agent Workflow Example

```mermaid
graph TD
    Start["AI Agent receives<br/>analysis request"] --> ReadDocs["Read SKILL.md"]
    ReadDocs --> SelectMethod["Select methodology<br/>from analysis/"]
    
    SelectMethod -->|Malware| Malware["Read malware-analysis.md"]
    SelectMethod -->|Vulnerability| Vuln["Read vulnerability-analysis.md"]
    SelectMethod -->|Protocol| Proto["Read protocol-reverse.md"]
    SelectMethod -->|Other| Other["Read relevant methodology"]
    
    Malware --> Init["Invoke init_analysis.py"]
    Vuln --> Init
    Proto --> Init
    Other --> Init
    
    Init --> Review["Review generated reports:<br/>analysis.txt, imports.txt, strings.txt"]
    
    Review --> IDAPython["Execute IDAPython via exec_ida.py<br/>to explore functions of interest"]
    
    IDAPython --> NeedSemantic{"Need semantic<br/>understanding?"}
    NeedSemantic -->|Yes| UseREAI["Use REAI tool"]
    NeedSemantic -->|No| OtherTools["Use other tools:<br/>FindCrypt, mkYARA,<br/>Dump, Export Check"]
    
    UseREAI --> Synthesize["Synthesize findings"]
    OtherTools --> Synthesize
    
    Synthesize --> Report["Generate analysis report"]
```

### String Analysis Rules

**Critical:** The file [strings_use_subagent_to_analyse.txt]() typically contains thousands of strings. AI agents **must not** read this file directly, as documented in [SKILL.md:50-62]().

**Prohibited:**
```python
# DON'T: Read entire strings file
with open("strings_use_subagent_to_analyse.txt") as f:
    strings = f.read()  # May exceed token limits
```

**Recommended Approaches:**
1. Use sub-agents for analysis
2. Use `grep` for targeted searches
3. Use IDAPython `idautils.Strings()` for programmatic queries

### IDAPython Quick Reference

AI agents can use these common IDAPython patterns via `exec_ida.py`:

| Operation | API Function |
|-----------|--------------|
| Iterate functions | `idautils.Functions()` |
| Get function name | `idc.get_func_name(ea)` |
| Get function object | `ida_funcs.get_func(ea)` |
| Rename entity | `idc.set_name(ea, name)` |
| Decompile function | `ida_hexrays.decompile(ea)` |
| Iterate strings | `idautils.Strings()` |
| Get string content | `idc.get_strlit_contents(ea)` |
| Find references to | `idautils.XrefsTo(ea)` |
| Find references from | `idautils.XrefsFrom(ea)` |
| Read bytes | `ida_bytes.get_bytes(ea, size)` |
| Write bytes | `ida_bytes.patch_bytes(ea, data)` |

For comprehensive API documentation, see [IDAPython API Reference](#5).

**Sources:** [SKILL.md:43-105]()

---

## Configuration Requirements

### Mandatory Configuration

**config.json** - IDA Pro path specification:

```json
{
  "idat_path": "C:/Program Files/IDA Pro 9.0/idat64.exe"
}
```

This configuration is required for all operations as both `init_analysis.py` and `exec_ida.py` need to locate the IDA Pro executable.

### Optional Configuration

**tools/reai.py** - LLM API credentials (only required for REAI tool):

```python
API_KEY = "sk-..."           # LLM API key
API_URL = "https://..."      # API endpoint URL
MODEL = "gpt-4"              # Model identifier
```

**Supported LLM Providers:**
- OpenAI (GPT-3.5, GPT-4)
- Azure OpenAI
- DeepSeek
- Local models (compatible APIs)

For complete configuration details, see [Configuration Reference](#6).

**Sources:** [README.md:25-33](), [README_EN.md:24-32](), [SKILL.md:1-136]()

---

## License and Usage

**License:** GNU Affero General Public License v3 (AGPL-3.0)

**Permitted Use:**
- ✅ Educational and research purposes
- ✅ Modification and distribution (must remain open-source)
- ✅ Derivative works (must use AGPL-3.0)

**Prohibited Use:**
- ❌ Commercial use without authorization
- ❌ Closed-source derivatives

**Legal Compliance:** Users must comply with all applicable laws, regulations, and software license agreements when performing reverse engineering activities.

For complete license text, see [License](#7).

**Sources:** [README.md:120-132](), [README_EN.md:119-131]()

---

## Related Documentation

| Topic | Page Reference |
|-------|----------------|
| Installation and first-time setup | [Getting Started](#1.1) |
| System architecture details | [Architecture and Workflow](#1.2) |
| Entry point tool documentation | [Core Tools](#2) |
| Specialized tool documentation | [Integrated Analysis Tools](#3) |
| Domain-specific analysis guides | [Analysis Methodologies](#4) |
| IDAPython programming reference | [IDAPython API Reference](#5) |
| Configuration file reference | [Configuration Reference](#6) |

**Sources:** [SKILL.md:131-136]()

---

