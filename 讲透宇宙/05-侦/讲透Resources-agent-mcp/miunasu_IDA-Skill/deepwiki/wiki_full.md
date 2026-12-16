# Page: IDA-Skill Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_EN.md](README_EN.md)
- [SKILL.md](SKILL.md)
- [config.json](config.json)

</details>



This document guides you through installing, configuring, and running your first analysis with IDA-Skill. By the end of this guide, you will have IDA-Skill configured and will have performed an initial binary analysis.

For information about the overall system architecture and how components interact, see [Architecture and Workflow](#1.2). For detailed documentation of the analysis tools themselves, see [Core Tools](#2) and [Integrated Analysis Tools](#3).

---

## Prerequisites

IDA-Skill requires the following software to be installed on your system:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **IDA Pro** | Version 7.0 or higher | Core disassembly and decompilation engine |
| `idat64.exe` | Must be accessible on filesystem | Headless analysis binary |
| **Python** | Version 3.6+ | For running entry point scripts |
| **AI Agent Framework** | Any framework supporting skill loading | Orchestrates IDA-Skill invocation |

**Note:** The IDA Pro installation must include IDAPython support, which is included by default in standard IDA Pro installations.

Sources: [README_EN.md:23-32](), [SKILL.md:8-10]()

---

## Configuration

### Basic Configuration: IDA Pro Path

The only mandatory configuration is specifying the path to your IDA Pro installation. This is done by editing the `config.json` file in the IDA-Skill root directory.

#### Configuration File Structure

[config.json:1-4]() contains the following structure:

```json
{
  "idat_path": "",
  "description": "IDA Pro configuration for Spore AI Agent"
}
```

#### Setting the IDA Path

Replace the empty `idat_path` value with the full path to your `idat64.exe` executable:

**Windows Example:**
```json
{
  "idat_path": "C:/Program Files/IDA Pro 9.0/idat64.exe"
}
```

**Linux/macOS Example:**
```json
{
  "idat_path": "/opt/ida-pro/idat64"
}
```

**Important:** Use forward slashes (`/`) even on Windows, or escape backslashes (`\\`) to avoid JSON parsing errors.

#### Configuration Diagram

```mermaid
graph TB
    User["User/Administrator"]
    ConfigFile["config.json"]
    IdatPath["idat_path field"]
    IdaExe["idat64.exe"]
    InitTool["init_analysis.py"]
    ExecTool["exec_ida.py"]
    
    User -->|"1. Edit"| ConfigFile
    ConfigFile -->|"Contains"| IdatPath
    IdatPath -->|"Points to"| IdaExe
    
    InitTool -->|"Reads"| ConfigFile
    ExecTool -->|"Reads"| ConfigFile
    
    InitTool -->|"Launches"| IdaExe
    ExecTool -->|"Launches"| IdaExe
```

Sources: [config.json:1-4](), [README_EN.md:24-32]()

---

### Optional Configuration: REAI LLM Integration

If you plan to use the REAI tool for AI-powered function analysis, you need to configure LLM API credentials. This is **optional** and only required for the REAI tool; all other tools work without LLM configuration.

#### REAI Configuration Location

Edit the following variables in [tools/reai.py]():

```python
API_KEY = "sk-..."           # Your API key
API_URL = "https://..."      # API endpoint
MODEL = "gpt-4"              # Model name
```

#### Supported LLM Providers

| Provider | API_URL Format | Notes |
|----------|----------------|-------|
| **OpenAI** | `https://api.openai.com/v1` | Official OpenAI API |
| **Azure OpenAI** | `https://<resource>.openai.azure.com` | Enterprise deployment |
| **DeepSeek** | `https://api.deepseek.com` | Cost-effective alternative |
| **Local Models** | `http://localhost:<port>/v1` | Self-hosted LLM servers |

Sources: [README_EN.md:63-69](), [SKILL.md:108-109]()

---

## Running Your First Analysis

### Step 1: Prepare Your Target Binary

Place the binary file you want to analyze in an accessible location. For this example, we'll use `target.exe`.

### Step 2: Run Initial Analysis

The `init_analysis.py` tool performs the first-pass analysis of a binary. It creates an IDA database (`.i64` file) and extracts baseline information.

#### Basic Usage

```bash
python skills/ida/tools/init_analysis.py target.exe
```

#### Specify Output Directory

```bash
python skills/ida/tools/init_analysis.py target.exe ./output_folder
```

#### What Happens During Initialization

```mermaid
sequenceDiagram
    participant User
    participant InitScript as "init_analysis.py"
    participant Config as "config.json"
    participant IDA as "idat64.exe"
    participant Binary as "target.exe"
    participant DB as "target.i64"
    participant Outputs as "Output Files"
    
    User->>InitScript: "python init_analysis.py target.exe"
    InitScript->>Config: "Read idat_path"
    Config-->>InitScript: "Return IDA executable path"
    
    InitScript->>IDA: "Launch with target.exe"
    IDA->>Binary: "Load and disassemble"
    IDA->>DB: "Create .i64 database"
    IDA-->>InitScript: "Analysis complete"
    
    InitScript->>DB: "Query for data"
    DB-->>InitScript: "Return functions, imports, strings"
    
    InitScript->>Outputs: "Write analysis.txt"
    InitScript->>Outputs: "Write imports.txt"
    InitScript->>Outputs: "Write strings_use_subagent_to_analyse.txt"
    InitScript-->>User: "Analysis complete"
```

Sources: [SKILL.md:12-26](), [README_EN.md:40-46]()

---

### Step 3: Review Generated Outputs

The initialization process generates three key output files:

| File | Content | Purpose |
|------|---------|---------|
| `analysis.txt` | Basic information, export table, OEP decompilation | Entry point analysis |
| `imports.txt` | Imported functions from DLLs | Identify API usage patterns |
| `strings_use_subagent_to_analyse.txt` | Extracted strings (categorized by encoding, filtered) | Locate hardcoded data |

#### Output File Locations

```mermaid
graph LR
    InitAnalysis["init_analysis.py"]
    TargetBinary["target.exe"]
    IDB["target.i64"]
    
    subgraph "Output Files"
        Analysis["analysis.txt"]
        Imports["imports.txt"]
        Strings["strings_use_subagent_to_analyse.txt"]
    end
    
    TargetBinary -->|"Input"| InitAnalysis
    InitAnalysis -->|"Creates"| IDB
    InitAnalysis -->|"Generates"| Analysis
    InitAnalysis -->|"Generates"| Imports
    InitAnalysis -->|"Generates"| Strings
```

#### Understanding analysis.txt

This file contains:
- **Basic Information**: File type, architecture, entry point address
- **Export Table**: Functions exported by DLLs (empty for EXEs)
- **OEP Decompilation**: Decompiled pseudocode of the Original Entry Point

#### Understanding imports.txt

This file lists all imported functions, organized by DLL. Example entries:
```
KERNEL32.DLL:
  - CreateFileA
  - ReadFile
  - WriteFile

WS2_32.DLL:
  - socket
  - connect
  - send
```

Use this to infer functionality (e.g., file operations, network communication).

#### Understanding strings_use_subagent_to_analyse.txt

This file contains strings extracted from the binary, categorized by encoding (ASCII, UTF-16, etc.) with noise filtered out.

**Warning:** [SKILL.md:50-62]() explicitly states **never directly read this file** as it may contain thousands of lines and consume excessive tokens. Instead:
- Use sub-agents for analysis
- Use `grep` for targeted searches
- Use IDAPython `idautils.Strings()` for programmatic queries

Sources: [SKILL.md:22-26](), [SKILL.md:50-62]()

---

## Verifying Installation

To verify IDA-Skill is correctly configured, follow these steps:

### 1. Check Configuration

Verify `config.json` contains a valid path:

```bash
# On Windows
dir "C:\Program Files\IDA Pro 9.0\idat64.exe"

# On Linux/macOS
ls -la /opt/ida-pro/idat64
```

### 2. Test Basic Analysis

Run initialization on a simple executable:

```bash
python skills/ida/tools/init_analysis.py <test_binary>
```

Expected behavior:
- ✅ IDA Pro launches in headless mode
- ✅ `.i64` database file is created
- ✅ Three output text files are generated
- ✅ Process completes without errors

### 3. Test Script Execution (Optional)

Verify the script execution tool works:

```bash
python skills/ida/tools/exec_ida.py target.i64 --code "print('Entry Point:', hex(idc.get_inf_attr(idc.INF_START_EA)))"
```

Expected output: The entry point address in hexadecimal format.

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `FileNotFoundError: idat64.exe` | Incorrect path in config.json | Verify path and use forward slashes |
| `Permission denied` | Insufficient file permissions | Run with administrator/sudo privileges |
| `IDAPython not found` | Incomplete IDA installation | Reinstall IDA Pro with full components |
| `Import error: ida_*` | Wrong Python version | Ensure using Python 3.6+ |

Sources: [README_EN.md:21-48](), [SKILL.md:12-26]()

---

## Next Steps

### For AI Agents

If you are an AI Agent, you should:

1. **Read the methodology documents** ([Analysis Methodologies](#4)) to understand domain-specific analysis approaches
2. **Use `exec_ida.py`** to run IDAPython code for deeper analysis (see [exec_ida.py](#2.2))
3. **Invoke integrated tools** as needed:
   - [REAI](#3.1) for semantic function analysis
   - [FindCrypt](#3.2) for cryptographic algorithm detection
   - [mkYARA](#3.3) for signature generation
   - [Dump](#3.4) for memory extraction
   - [Export Check](#3.5) for DLL export analysis

### For Human Users

If you are setting up IDA-Skill manually:

1. **Understand the workflow** by reading [Architecture and Workflow](#1.2)
2. **Learn the core tools** by reading [Core Tools](#2)
3. **Explore the API** by reviewing [IDAPython API Reference](#5)
4. **Select a methodology** from [Analysis Methodologies](#4) based on your analysis target

### Development Workflow Reference

```mermaid
graph TD
    Start["Start: New Binary"]
    Init["Run init_analysis.py"]
    Review["Review Outputs"]
    
    Decision{"Need Deeper Analysis?"}
    
    ExecCode["Execute IDAPython Code"]
    UseTools["Invoke Integrated Tools"]
    
    Synthesize["Synthesize Findings"]
    Report["Generate Report"]
    
    Start --> Init
    Init --> Review
    Review --> Decision
    
    Decision -->|"Yes"| ExecCode
    Decision -->|"Yes"| UseTools
    Decision -->|"No"| Synthesize
    
    ExecCode --> Decision
    UseTools --> Decision
    
    Synthesize --> Report
```

Sources: [SKILL.md:29-67](), [README_EN.md:40-48]()

---

## Summary

You have now:
- ✅ Configured `config.json` with your IDA Pro path
- ✅ (Optional) Configured REAI LLM credentials
- ✅ Run your first analysis using `init_analysis.py`
- ✅ Understood the output files generated
- ✅ Verified your installation works correctly

You are ready to perform advanced binary analysis. For detailed workflow guidance, proceed to [Architecture and Workflow](#1.2).

Sources: [SKILL.md:1-136](), [README_EN.md:1-131](), [config.json:1-4]()

---

# Page: Architecture and Workflow

# Architecture and Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_EN.md](README_EN.md)
- [SKILL.md](SKILL.md)
- [TOOLS.md](TOOLS.md)

</details>



This document describes the system architecture of IDA-Skill and the analysis workflow from initialization to report generation. It explains how the core components interact, how data flows through the system, and how the AI Agent orchestrates the various tools to perform automated binary analysis.

For installation and configuration details, see [Getting Started](#1.1). For detailed documentation of individual tools, see [Core Tools](#2) and [Integrated Analysis Tools](#3).

---

## System Architecture Overview

IDA-Skill is structured as a **layered orchestration framework** that enables AI Agents to perform automated binary analysis. The architecture consists of four primary layers: the AI Agent layer, the orchestration layer, the analysis engine layer, and the data persistence layer.

### High-Level Architecture

```mermaid
graph TB
    subgraph AILayer["AI Agent Layer"]
        Agent["AI Agent"]
        Docs["Documentation<br/>(SKILL.md, analysis/*.md)"]
    end
    
    subgraph OrchestrationLayer["Orchestration Layer"]
        InitAnalysis["init_analysis.py"]
        ExecIDA["exec_ida.py"]
        ConfigJSON["config.json"]
    end
    
    subgraph AnalysisEngine["Analysis Engine Layer"]
        IDA["IDA Pro<br/>(idat64.exe)"]
        
        subgraph Tools["Analysis Tools"]
            REAI["reai.py"]
            FindCrypt["findcrypt.py"]
            mkYARA["mkyara.py"]
            Dump["dump.py"]
            ExportCheck["export_check.py"]
        end
    end
    
    subgraph DataLayer["Data Persistence Layer"]
        IDB["IDA Database<br/>(.i64 file)"]
        Reports["Analysis Reports<br/>(analysis.txt, imports.txt)"]
        Strings["strings_use_subagent_to_analyse.txt"]
        Artifacts["Generated Artifacts<br/>(YARA rules, dumps)"]
    end
    
    subgraph External["External Dependencies"]
        Binary["Target Binary<br/>(EXE/DLL/Driver)"]
        LLM["LLM API<br/>(OpenAI/Azure/DeepSeek)"]
    end
    
    Agent -->|"reads guidance from"| Docs
    Agent -->|"invokes"| InitAnalysis
    Agent -->|"invokes"| ExecIDA
    
    InitAnalysis -->|"reads path from"| ConfigJSON
    ExecIDA -->|"reads path from"| ConfigJSON
    
    InitAnalysis -->|"launches"| IDA
    ExecIDA -->|"launches with --script"| IDA
    
    IDA -->|"disassembles"| Binary
    IDA -->|"creates/modifies"| IDB
    
    ExecIDA -->|"loads and executes"| REAI
    ExecIDA -->|"loads and executes"| FindCrypt
    ExecIDA -->|"loads and executes"| mkYARA
    ExecIDA -->|"loads and executes"| Dump
    ExecIDA -->|"loads and executes"| ExportCheck
    
    REAI -->|"queries for analysis"| LLM
    REAI -->|"reads/writes"| IDB
    FindCrypt -->|"reads"| IDB
    mkYARA -->|"reads"| IDB
    Dump -->|"reads"| IDB
    ExportCheck -->|"reads"| IDB
    
    InitAnalysis -->|"generates"| Reports
    InitAnalysis -->|"generates"| Strings
    InitAnalysis -->|"creates"| IDB
    
    mkYARA -->|"generates"| Artifacts
    Dump -->|"generates"| Artifacts
```

**Sources:** [SKILL.md:1-136](), [README_EN.md:1-131]()

### Component Responsibilities

| Layer | Component | Responsibility | Key Files |
|-------|-----------|----------------|-----------|
| **AI Agent** | AI Agent | Orchestrates analysis workflow, interprets results | N/A (external) |
| | Documentation | Provides guidance for tool selection and usage | [SKILL.md](), [analysis/*.md]() |
| **Orchestration** | `init_analysis.py` | Database initialization, baseline extraction | [tools/init_analysis.py]() |
| | `exec_ida.py` | Script execution, tool invocation | [tools/exec_ida.py]() |
| | `config.json` | IDA Pro path configuration | [config.json]() |
| **Analysis Engine** | IDA Pro | Disassembly, decompilation, binary analysis | External (idat64.exe) |
| | Analysis Tools | Specialized analysis capabilities | [tools/*.py]() |
| **Data Persistence** | IDA Database | Binary metadata, analysis state | *.i64 (generated) |
| | Reports | Structured analysis output | *.txt (generated) |

**Sources:** [SKILL.md:12-25](), [SKILL.md:69-113]()

---

## Core Components

### Entry Point Tools

IDA-Skill provides two primary entry points that interface with IDA Pro:

#### init_analysis.py - Database Initialization

The initialization tool creates IDA databases and extracts baseline information for new binaries. It operates in batch mode, launching IDA Pro with the `-A` flag to perform automatic analysis.

**Command Pattern:**
```
python skills/ida/tools/init_analysis.py <target_binary> [output_directory]
```

**Output Files:**
- `analysis.txt` - Basic information, export table, OEP decompilation
- `imports.txt` - Complete import table
- `strings_use_subagent_to_analyse.txt` - Categorized strings (filtered for noise)

**Sources:** [SKILL.md:12-25]()

#### exec_ida.py - Script Executor

The execution tool runs IDAPython scripts against existing IDA databases. It supports two modes: inline code execution and script file execution.

**Command Patterns:**
```
# Inline code execution
python tools/exec_ida.py target.i64 --code "<idapython_code>"

# Script file execution
python tools/exec_ida.py target.i64 --file <script.py>

# Tool invocation
python tools/exec_ida.py target.i64 --tool <tool.py> [arguments]
```

**Sources:** [SKILL.md:69-81](), [SKILL.md:106-113]()

### Configuration System

The configuration system uses a single JSON file to specify the IDA Pro installation path:

```json
{
  "idat_path": "C:/Program Files/IDA Pro 9.0/idat64.exe"
}
```

Both `init_analysis.py` and `exec_ida.py` read this configuration to locate the IDA Pro executable. Additional tool-specific configuration (e.g., REAI's LLM settings) is embedded within the tool scripts themselves.

**Sources:** [README_EN.md:24-32](), [README_EN.md:63-69]()

---

## Analysis Workflow

IDA-Skill implements a **two-phase analysis workflow**: initialization and deep analysis. This separation allows the AI Agent to first gather baseline information, then selectively invoke specialized tools based on the analysis requirements.

### Two-Phase Workflow Diagram

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Docs as "SKILL.md"
    participant Init as "init_analysis.py"
    participant Config as "config.json"
    participant IDA as "IDA Pro<br/>(idat64.exe)"
    participant DB as "IDA Database<br/>(.i64)"
    participant Exec as "exec_ida.py"
    participant Tool as "Analysis Tool<br/>(reai.py, etc.)"
    participant LLM as "LLM API"
    
    rect rgb(240, 240, 240)
        note over Agent,DB: Phase 1: Initialization
        Agent->>Docs: Read workflow guidance
        Docs-->>Agent: Analysis methodology
        Agent->>Init: Invoke with target binary
        Init->>Config: Read idat_path
        Config-->>Init: Path to idat64.exe
        Init->>IDA: Launch: idat64.exe -A -Sscript.py binary.exe
        IDA->>DB: Create database, perform auto-analysis
        IDA-->>Init: Analysis complete
        Init-->>Agent: Return: analysis.txt, imports.txt, strings.txt
        Agent->>Agent: Review baseline results
    end
    
    rect rgb(250, 250, 250)
        note over Agent,LLM: Phase 2: Deep Analysis (Iterative)
        Agent->>Docs: Select appropriate tool
        Docs-->>Agent: Tool usage guidance
        Agent->>Exec: Invoke with tool and arguments
        Exec->>Config: Read idat_path
        Config-->>Exec: Path to idat64.exe
        Exec->>IDA: Launch: idat64.exe -A -Stool_script.py database.i64
        IDA->>Tool: Load and execute tool
        
        alt REAI Tool
            Tool->>DB: Read function decompilation
            Tool->>LLM: Send for semantic analysis
            LLM-->>Tool: Return function purpose
            Tool->>DB: Write comments and rename functions
        else Other Tools
            Tool->>DB: Read analysis data
            Tool->>Tool: Process data locally
        end
        
        Tool-->>IDA: Return results
        IDA-->>Exec: Output to stdout/files
        Exec-->>Agent: Return tool output
        Agent->>Agent: Synthesize findings
        Agent->>Agent: Decide if additional analysis needed
    end
    
    Agent-->>Agent: Generate final report
```

**Sources:** [SKILL.md:29-41](), [SKILL.md:44-49]()

### Phase 1: Initialization

The initialization phase creates the IDA database and extracts baseline information:

1. **Agent Preparation**: The AI Agent reads [SKILL.md]() to understand available capabilities
2. **Tool Invocation**: Agent invokes `init_analysis.py` with the target binary
3. **IDA Execution**: The tool launches IDA Pro in batch mode with the `-A` flag (automatic analysis)
4. **Database Creation**: IDA creates a `.i64` database file containing disassembly, function boundaries, and cross-references
5. **Information Extraction**: The initialization script extracts:
   - Basic binary information (architecture, entry point, sections)
   - Export table entries
   - Import table with library dependencies
   - String constants categorized by encoding
   - OEP (Original Entry Point) decompilation
6. **Result Return**: The agent receives structured text files for review

**Critical Design Decision**: String extraction outputs to `strings_use_subagent_to_analyse.txt` rather than being returned directly. This prevents token exhaustion, as binaries often contain thousands of strings. The filename explicitly instructs agents to use sub-agents or targeted queries rather than reading the entire file.

**Sources:** [SKILL.md:12-25](), [SKILL.md:50-62]()

### Phase 2: Deep Analysis

The deep analysis phase uses specialized tools based on the agent's objectives:

1. **Methodology Selection**: Agent consults domain-specific guides ([analysis/*.md]()) to determine appropriate analysis strategies
2. **Tool Selection**: Agent selects tools based on analysis needs:
   - **REAI** for semantic understanding and function naming
   - **FindCrypt** for cryptographic algorithm detection
   - **mkYARA** for signature generation
   - **Dump** for code/data extraction
   - **Export Check** for DLL export anomaly detection
3. **Tool Execution**: Agent invokes `exec_ida.py` with tool-specific arguments
4. **Iterative Analysis**: Agent may invoke multiple tools or repeat analysis with different parameters
5. **Result Synthesis**: Agent combines outputs from all tools into a comprehensive report

**Sources:** [SKILL.md:29-67](), [SKILL.md:106-113]()

---

## Data Flow and Dependencies

### IDA Database as Central Repository

The `.i64` database file serves as the **central data repository** for all analysis operations. Understanding its role is critical to understanding IDA-Skill's architecture.

```mermaid
graph TB
    subgraph Input["Input Sources"]
        Binary["Target Binary"]
        AnalysisState["IDA Auto-Analysis<br/>(functions, xrefs, names)"]
    end
    
    subgraph CentralRepo["Central Repository"]
        IDB["IDA Database (.i64)"]
        
        subgraph DBContents["Database Contents"]
            Disasm["Disassembly"]
            Functions["Function Boundaries"]
            XRefs["Cross-References"]
            Names["Symbol Names"]
            Comments["User Comments"]
            Types["Type Information"]
            Segments["Segment Definitions"]
        end
    end
    
    subgraph ReadOnlyConsumers["Read-Only Consumers"]
        FindCrypt["findcrypt.py<br/>(scan for crypto constants)"]
        mkYARA["mkyara.py<br/>(extract code patterns)"]
        Dump["dump.py<br/>(export bytes)"]
        ExportCheck["export_check.py<br/>(analyze exports)"]
    end
    
    subgraph ReadWriteConsumer["Read-Write Consumer"]
        REAI["reai.py<br/>(semantic analysis)"]
    end
    
    subgraph ExternalDeps["External Dependencies"]
        LLM["LLM API"]
    end
    
    subgraph Outputs["Generated Outputs"]
        CryptoReport["Crypto Detection Results"]
        YARARules["YARA Rules (.yar)"]
        Dumps["Binary Dumps (.bin)"]
        ExportReport["Export Analysis Report"]
        EnhancedDB["Enhanced Database<br/>(renamed functions, comments)"]
    end
    
    Binary --> AnalysisState
    AnalysisState --> IDB
    
    IDB --> Disasm
    IDB --> Functions
    IDB --> XRefs
    IDB --> Names
    IDB --> Comments
    IDB --> Types
    IDB --> Segments
    
    Disasm --> FindCrypt
    Disasm --> mkYARA
    Segments --> Dump
    Functions --> ExportCheck
    
    Functions --> REAI
    Disasm --> REAI
    REAI --> LLM
    LLM --> REAI
    REAI --> Comments
    REAI --> Names
    
    FindCrypt --> CryptoReport
    mkYARA --> YARARules
    Dump --> Dumps
    ExportCheck --> ExportReport
    REAI --> EnhancedDB
```

**Sources:** [SKILL.md:44-49](), [TOOLS.md:1-67]()

### Dependency Matrix

| Component | Depends On | Provides To | Access Pattern |
|-----------|-----------|-------------|----------------|
| `init_analysis.py` | IDA Pro, config.json | .i64 database, reports | Creates database |
| `exec_ida.py` | IDA Pro, config.json, .i64 | Tool execution context | Launches IDA with database |
| `reai.py` | .i64 database, LLM API | Enhanced database | Read-Write |
| `findcrypt.py` | .i64 database | Crypto detection report | Read-Only |
| `mkyara.py` | .i64 database | YARA rules | Read-Only |
| `dump.py` | .i64 database | Binary dumps | Read-Only |
| `export_check.py` | .i64 database | Export analysis report | Read-Only |

**Key Insight**: Only REAI modifies the database. All other tools are read-only consumers, enabling parallel execution and preventing data corruption.

**Sources:** [SKILL.md:83-113](), [TOOLS.md:3-67]()

---

## AI Agent Orchestration

The AI Agent serves as the **intelligent orchestrator** that decides which tools to use and in what sequence, based on the analysis objectives and intermediate results.

### Orchestration Decision Flow

```mermaid
graph TD
    Start["Agent receives analysis request"] --> ReadSkill["Read SKILL.md"]
    ReadSkill --> ClassifyTarget{"Classify target type"}
    
    ClassifyTarget -->|"Malware"| ReadMalware["Read malware-analysis.md"]
    ClassifyTarget -->|"Vulnerability"| ReadVuln["Read vulnerability-analysis.md"]
    ClassifyTarget -->|"Protocol"| ReadProtocol["Read protocol-reverse.md"]
    ClassifyTarget -->|"Crypto"| ReadAlgo["Read algorithm-recovery.md"]
    ClassifyTarget -->|"Obfuscated"| ReadDeobf["Read deobfuscation.md"]
    ClassifyTarget -->|"Driver"| ReadDriver["Read driver-analysis.md"]
    ClassifyTarget -->|"Firmware"| ReadFirmware["Read firmware-analysis.md"]
    ClassifyTarget -->|"Game"| ReadGame["Read game-reverse.md"]
    ClassifyTarget -->|"Mobile"| ReadMobile["Read mobile-analysis.md"]
    ClassifyTarget -->|"Library"| ReadLibrary["Read library-analysis.md"]
    
    ReadMalware --> InitPhase
    ReadVuln --> InitPhase
    ReadProtocol --> InitPhase
    ReadAlgo --> InitPhase
    ReadDeobf --> InitPhase
    ReadDriver --> InitPhase
    ReadFirmware --> InitPhase
    ReadGame --> InitPhase
    ReadMobile --> InitPhase
    ReadLibrary --> InitPhase
    
    InitPhase["Execute init_analysis.py"] --> ReviewInit["Review analysis.txt, imports.txt"]
    
    ReviewInit --> SelectStrategy{"Determine analysis strategy"}
    
    SelectStrategy -->|"Need semantic understanding"| InvokeREAI["exec_ida.py --tool reai.py<br/>check → analyze → topology"]
    SelectStrategy -->|"Detect crypto algorithms"| InvokeFindCrypt["exec_ida.py --tool findcrypt.py"]
    SelectStrategy -->|"Generate signatures"| InvokeMkYARA["exec_ida.py --tool mkyara.py"]
    SelectStrategy -->|"Extract code/data"| InvokeDump["exec_ida.py --tool dump.py"]
    SelectStrategy -->|"Analyze DLL exports"| InvokeExportCheck["exec_ida.py --tool export_check.py"]
    SelectStrategy -->|"Custom analysis"| InvokeCustom["exec_ida.py --code or --file"]
    
    InvokeREAI --> CollectResults
    InvokeFindCrypt --> CollectResults
    InvokeMkYARA --> CollectResults
    InvokeDump --> CollectResults
    InvokeExportCheck --> CollectResults
    InvokeCustom --> CollectResults
    
    CollectResults["Collect tool outputs"] --> NeedMore{"Additional analysis needed?"}
    
    NeedMore -->|"Yes"| SelectStrategy
    NeedMore -->|"No"| Synthesize["Synthesize findings"]
    
    Synthesize --> GenerateReport["Generate comprehensive report"]
```

**Sources:** [SKILL.md:27-130](), [README_EN.md:39-48]()

### Recommended Analysis Patterns

Based on the methodology documents, common orchestration patterns include:

#### Pattern 1: Top-Down Analysis (Malware/General)

```
1. init_analysis.py → Get baseline
2. Review OEP decompilation
3. exec_ida.py --code → Trace from entry point to main function
4. exec_ida.py --tool reai.py → Understand key functions
5. exec_ida.py --tool findcrypt.py → Detect encryption
6. exec_ida.py --tool dump.py → Extract decryption routines
7. Synthesize C2 indicators and behavior
```

**Sources:** [SKILL.md:29-41]()

#### Pattern 2: Import-Driven Analysis (Vulnerability Research)

```
1. init_analysis.py → Get imports and exports
2. Search imports.txt for dangerous APIs (strcpy, memcpy, CreateProcess)
3. exec_ida.py --code → Find xrefs to dangerous APIs
4. exec_ida.py --tool reai.py → Analyze calling contexts
5. Identify potential vulnerabilities
```

**Sources:** [SKILL.md:36-41]()

#### Pattern 3: String-Driven Analysis (Protocol Reversal)

```
1. init_analysis.py → Extract strings
2. Use grep/subagent to find protocol-related strings
3. exec_ida.py --code → Get xrefs to string addresses
4. exec_ida.py --tool reai.py → Analyze parsing functions
5. exec_ida.py --tool dump.py → Extract protocol handlers
6. Document protocol structure
```

**Sources:** [SKILL.md:36-41](), [SKILL.md:50-62]()

---

## Key Architectural Decisions

### Design Decision 1: Batch Mode Execution

IDA-Skill uses IDA Pro's batch mode (`-A` flag) exclusively, never the interactive GUI. This enables:
- **Automation**: Tools run without user interaction
- **Reproducibility**: Same analysis produces same results
- **Parallelization**: Multiple analyses can run simultaneously
- **Agent Integration**: AI Agents can invoke tools programmatically

**Constraint**: Static analysis only - no debugging or dynamic execution.

**Sources:** [SKILL.md:8-10]()

### Design Decision 2: Two-Phase Workflow

Separating initialization from deep analysis provides:
- **Efficiency**: Baseline information generated once, reused multiple times
- **Flexibility**: Agent can review baseline before committing to expensive operations
- **Resource Management**: LLM API calls only when necessary

**Trade-off**: Requires two separate invocations, but enables better decision-making.

**Sources:** [SKILL.md:12-25](), [SKILL.md:44-49]()

### Design Decision 3: Database-Centric Architecture

Using the `.i64` database as the central repository provides:
- **State Persistence**: Analysis state survives across tool invocations
- **Tool Isolation**: Tools don't need to communicate directly
- **Incremental Enhancement**: REAI can enhance the database for later use

**Trade-off**: All tools must work within IDA Pro's runtime environment.

**Sources:** [SKILL.md:44-49]()

### Design Decision 4: Documentation-Driven Orchestration

Providing extensive documentation ([SKILL.md](), [analysis/*.md]()) enables:
- **AI Agent Autonomy**: Agent makes intelligent decisions without hardcoded workflows
- **Extensibility**: New tools can be added by updating documentation
- **Domain Adaptation**: Different analysis methodologies for different targets

**Trade-off**: Requires sophisticated AI Agent capable of reading and applying guidance.

**Sources:** [SKILL.md:1-136](), [README_EN.md:1-131]()

---

## Workflow Summary

The complete IDA-Skill workflow can be summarized in this table:

| Stage | Actor | Action | Input | Output | Tools Used |
|-------|-------|--------|-------|--------|------------|
| **Setup** | User | Configure IDA path | config.json | Valid configuration | N/A |
| **Initialization** | AI Agent | Initialize database | Target binary | .i64, analysis.txt, imports.txt, strings.txt | init_analysis.py |
| **Baseline Review** | AI Agent | Analyze initial results | Text reports | Analysis strategy | N/A |
| **Tool Selection** | AI Agent | Choose tools | Methodology docs | Tool invocation plan | N/A |
| **Deep Analysis** | AI Agent | Execute tools | .i64 database | Tool-specific outputs | exec_ida.py + tools |
| **Synthesis** | AI Agent | Combine findings | All outputs | Comprehensive report | N/A |

**Sources:** [README_EN.md:22-48](), [SKILL.md:12-67]()

---

This architecture enables IDA-Skill to function as a **skill module** for AI Agents, providing programmatic access to professional-grade binary analysis capabilities through a simple, well-documented interface. The two-phase workflow, database-centric design, and documentation-driven orchestration combine to create a flexible, extensible system that adapts to diverse analysis requirements.

---

# Page: Demo Video

# Demo Video

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_EN.md](README_EN.md)
- [movie.mp4](movie.mp4)

</details>



**Purpose**: This page references the demonstration video that shows IDA-Skill in action, providing a visual walkthrough of the complete analysis workflow from initialization to reporting. For detailed usage instructions, see [Getting Started](#1.1). For architecture details, see [Architecture and Workflow](#1.2).

## Video Location

The demonstration video is located at the root of the repository:

**File**: `movie.mp4`

Due to file size limitations in the README, the video must be downloaded directly from the repository rather than embedded inline.

**Sources**: [README_EN.md:16-18]()

## Demonstration Platform

The demo showcases IDA-Skill integrated with the **Spore** multi-agent framework, demonstrating how AI Agents can orchestrate the various analysis tools to perform automated malware analysis. The video illustrates the practical application of IDA-Skill in a real AI Agent environment.

**Sources**: [README_EN.md:18]()

## Demo Workflow

The demonstration video shows the complete analysis pipeline from user request to final report:

```mermaid
graph TB
    subgraph "Demo Environment"
        Spore["Spore Multi-Agent Framework"]
        User["Security Analyst"]
        Sample["Target Binary<br/>(malware.exe)"]
    end
    
    subgraph "IDA-Skill Configuration"
        Config["config.json<br/>idat_path configured"]
        SkillDoc["SKILL.md<br/>Tool documentation"]
    end
    
    subgraph "Phase 1: Initialization"
        InitTool["init_analysis.py"]
        IDA1["IDA Pro idat64.exe"]
        DB["IDA Database<br/>malware.i64"]
        InitOutput["Initial Reports<br/>analysis.txt<br/>imports.txt<br/>strings.txt"]
    end
    
    subgraph "Phase 2: Deep Analysis"
        ExecTool["exec_ida.py"]
        IDA2["IDA Pro idat64.exe"]
        
        REAI["REAI Tool<br/>AI function analysis"]
        FindCrypt["FindCrypt Tool<br/>Crypto detection"]
        mkYARA["mkYARA Tool<br/>Rule generation"]
    end
    
    subgraph "Phase 3: Synthesis"
        AgentAnalysis["AI Agent synthesizes findings"]
        FinalReport["Comprehensive Analysis Report"]
    end
    
    User -->|"Analyze this malware"| Spore
    Spore -->|"Reads capabilities"| SkillDoc
    Spore -->|"Invokes"| InitTool
    
    Config -->|"Provides IDA path"| InitTool
    InitTool -->|"Launches"| IDA1
    IDA1 -->|"Processes"| Sample
    IDA1 -->|"Creates"| DB
    InitTool -->|"Generates"| InitOutput
    
    InitOutput -->|"Reviews results"| Spore
    Spore -->|"Invokes specific tools"| ExecTool
    
    ExecTool -->|"Launches with script"| IDA2
    IDA2 -->|"Reads"| DB
    ExecTool -->|"Executes"| REAI
    ExecTool -->|"Executes"| FindCrypt
    ExecTool -->|"Executes"| mkYARA
    
    REAI -->|"Results"| AgentAnalysis
    FindCrypt -->|"Results"| AgentAnalysis
    mkYARA -->|"Results"| AgentAnalysis
    
    AgentAnalysis -->|"Generates"| FinalReport
    FinalReport -->|"Delivers"| User
```

**Sources**: [README_EN.md:39-46](), Diagrams 1, 2 from high-level architecture

## Key Demonstrations

The video illustrates the following capabilities in action:

### Automatic Tool Orchestration

| Demonstration Point | Tool/File Involved | What the Demo Shows |
|---------------------|-------------------|---------------------|
| **Configuration** | `config.json` | AI Agent verifies IDA Pro path before execution |
| **Database Creation** | `init_analysis.py`, `idat64.exe` | Automated creation of `.i64` database from binary |
| **Baseline Extraction** | `analysis.txt`, `imports.txt`, `strings.txt` | Initial reconnaissance data generated automatically |
| **Semantic Analysis** | `tools/reai.py` | AI-powered function renaming and commenting |
| **Crypto Detection** | `tools/findcrypt.py` | Automatic identification of cryptographic constants |
| **Signature Generation** | `tools/mkyara.py` | YARA rule creation from malicious code patterns |

**Sources**: [README_EN.md:39-46](), [README_EN.md:52-108]()

### Analysis Workflow Sequence

```mermaid
sequenceDiagram
    participant User
    participant Spore as "Spore AI Agent"
    participant Init as "init_analysis.py"
    participant Exec as "exec_ida.py"
    participant IDA as "idat64.exe"
    participant Tools as "Analysis Tools"
    
    Note over User,Tools: Demo begins with malware sample
    
    User->>Spore: "Analyze this malware sample"
    Spore->>Spore: Read SKILL.md documentation
    
    Note over Spore: Phase 1: Initialization
    Spore->>Init: Initialize analysis
    Init->>IDA: Launch with binary
    IDA-->>Init: Database created
    Init-->>Spore: analysis.txt, imports.txt, strings.txt
    
    Note over Spore: AI reviews initial results
    Spore->>Spore: Determine next steps
    
    Note over Spore: Phase 2: Deep Analysis
    Spore->>Exec: Execute REAI for function analysis
    Exec->>IDA: Launch with reai.py script
    IDA->>Tools: Run REAI analysis
    Tools-->>Spore: Function purposes identified
    
    Spore->>Exec: Execute FindCrypt for crypto detection
    Exec->>IDA: Launch with findcrypt.py script
    IDA->>Tools: Run FindCrypt scan
    Tools-->>Spore: AES/RC4 constants found
    
    Spore->>Exec: Execute mkYARA for signatures
    Exec->>IDA: Launch with mkyara.py script
    IDA->>Tools: Generate YARA rules
    Tools-->>Spore: .yar file created
    
    Note over Spore: Phase 3: Synthesis
    Spore->>Spore: Synthesize all findings
    Spore-->>User: Comprehensive malware report
```

**Sources**: [README_EN.md:39-46](), Diagram 2 from high-level architecture

## What Viewers Learn

By watching the demonstration video, users can observe:

### 1. AI Agent Integration Pattern

The video shows how an AI Agent:
- Reads `SKILL.md` to understand available capabilities
- Selects appropriate tools based on analysis needs
- Orchestrates multiple tools in sequence
- Synthesizes results from different tools into cohesive findings

**Sources**: [README_EN.md:113](), Diagram 5 from high-level architecture

### 2. Automated Analysis Flow

The demonstration illustrates the complete automation of tasks that would typically require manual effort:

```mermaid
graph LR
    Manual["Manual Analysis<br/>(Hours of work)"] 
    Auto["Automated Analysis<br/>(Minutes)"]
    
    subgraph "Manual Steps"
        M1["Load binary in IDA"]
        M2["Review imports/strings"]
        M3["Analyze functions"]
        M4["Identify crypto"]
        M5["Create signatures"]
        M6["Write report"]
    end
    
    subgraph "Automated Steps"
        A1["init_analysis.py<br/>runs automatically"]
        A2["AI reviews outputs"]
        A3["exec_ida.py with REAI<br/>analyzes functions"]
        A4["exec_ida.py with FindCrypt<br/>detects crypto"]
        A5["exec_ida.py with mkYARA<br/>generates rules"]
        A6["AI synthesizes report"]
    end
    
    M1 --> M2 --> M3 --> M4 --> M5 --> M6
    A1 --> A2 --> A3 --> A4 --> A5 --> A6
```

**Sources**: [README_EN.md:10-14](), [README_EN.md:39-46]()

### 3. Tool Output Examples

The demo provides visual examples of:

| Output Type | Example Shown | Generated By |
|-------------|---------------|--------------|
| **Function Names** | `sub_401000` → `AI_decrypt_config` | REAI automatic renaming |
| **Code Comments** | Call site annotations explaining sub-function purposes | REAI recursive analysis |
| **Crypto Constants** | AES S-box, SHA256 constants identified | FindCrypt pattern matching |
| **YARA Rules** | Malware family signature patterns | mkYARA code extraction |
| **Import Analysis** | Suspicious API combinations flagged | Initial analysis output |
| **String Extraction** | Encoded C2 URLs, registry paths | Initial analysis output |

**Sources**: [README_EN.md:58-61](), [README_EN.md:74-80](), [README_EN.md:85-91]()

## Prerequisites for Replication

To replicate the demonstration workflow shown in the video:

### Required Configuration

1. **IDA Pro Installation**: Valid `idat64.exe` path in `config.json`
2. **AI Agent Framework**: Spore or equivalent multi-agent system
3. **REAI LLM Access**: API credentials configured in `tools/reai.py` (lines 66-68)

### File References

| Component | File Path | Configuration Required |
|-----------|-----------|------------------------|
| IDA Path | `config.json` | `idat_path` must point to valid IDA Pro installation |
| LLM API | `tools/reai.py` | `API_KEY`, `API_URL`, `MODEL` must be set |
| Skill Documentation | `SKILL.md` | Must be accessible to AI Agent |

**Sources**: [README_EN.md:24-32](), [README_EN.md:64-69]()

## Next Steps After Viewing

After watching the demo video:

- **To try it yourself**: See [Getting Started](#1.1) for installation and configuration
- **To understand the architecture**: See [Architecture and Workflow](#1.2) for system design details
- **To learn individual tools**: See [Core Tools](#2) and [Integrated Analysis Tools](#3)
- **To apply to specific scenarios**: See [Analysis Methodologies](#4) for domain-specific guides

**Sources**: Table of contents structure

---

# Page: Core Tools

# Core Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [TOOLS.md](TOOLS.md)

</details>



## Purpose and Scope

This document describes the two entry point tools that provide the primary interface for interacting with IDA Pro through IDA-Skill. These tools serve as command-line wrappers that launch IDA Pro in headless mode and execute IDAPython code against binary targets.

The core tools are:
- `init_analysis.py` - Creates IDA databases and extracts baseline information from new binary targets
- `exec_ida.py` - Executes custom IDAPython scripts or invokes built-in analysis tools against existing databases

For detailed documentation of individual tools, see [init_analysis.py](#2.1) and [exec_ida.py](#2.2). For information about the specialized analysis tools invoked via `exec_ida.py`, see [Integrated Analysis Tools](#3).

**Sources:** [SKILL.md:1-136]()

## System Role

The core tools act as the orchestration layer between AI agents (or human analysts) and IDA Pro. They abstract away the complexity of IDA Pro's command-line interface and provide a consistent, scriptable interface for automated analysis workflows.

```mermaid
graph TB
    subgraph "User/AI Agent Layer"
        Agent["AI Agent / Analyst"]
    end
    
    subgraph "IDA-Skill Core Tools (skills/ida/tools/)"
        InitTool["init_analysis.py"]
        ExecTool["exec_ida.py"]
    end
    
    subgraph "Configuration"
        Config["config.json<br/>idat_path setting"]
    end
    
    subgraph "IDA Pro Engine"
        IDAT["idat64.exe<br/>(Headless IDA Pro)"]
    end
    
    subgraph "Data Layer"
        Binary["Target Binary<br/>.exe/.dll/.sys"]
        Database["IDA Database<br/>.i64/.idb"]
    end
    
    subgraph "Outputs"
        Reports["Baseline Reports<br/>analysis.txt<br/>imports.txt<br/>strings.txt"]
        Results["Script Results<br/>stdout/files"]
    end
    
    Agent -->|"Invokes with binary path"| InitTool
    Agent -->|"Invokes with database + script"| ExecTool
    
    InitTool -->|"Reads idat_path"| Config
    ExecTool -->|"Reads idat_path"| Config
    
    Config -->|"Points to"| IDAT
    
    InitTool -->|"Launches with -A -S flags"| IDAT
    ExecTool -->|"Launches with -S flag"| IDAT
    
    Binary -->|"Input to"| InitTool
    IDAT -->|"Creates/modifies"| Database
    
    InitTool -->|"Generates"| Reports
    ExecTool -->|"Produces"| Results
    
    Database -->|"Input to"| ExecTool
```

**Sources:** [SKILL.md:12-26](), [SKILL.md:69-81]()

## Architecture Overview

Both core tools follow a common architectural pattern:

| Component | init_analysis.py | exec_ida.py |
|-----------|-----------------|-------------|
| **Primary Purpose** | Database creation and baseline extraction | Script execution and tool invocation |
| **IDA Pro Mode** | Automatic analysis (`-A` flag) | Script-only mode (`-S` flag) |
| **Input** | Binary file path | IDA database path + script/code |
| **Output** | `.i64` database + text reports | Script-dependent (stdout/files) |
| **Execution Model** | Subprocess launch, wait for completion | Subprocess launch, wait for completion |
| **Configuration** | Reads `config.json` for `idat_path` | Reads `config.json` for `idat_path` |

### Common Execution Pattern

```mermaid
sequenceDiagram
    participant Tool as "init_analysis.py<br/>or exec_ida.py"
    participant Config as "config.json"
    participant Process as "subprocess.run()"
    participant IDAT as "idat64.exe"
    participant Output as "Output Files"
    
    Tool->>Config: "Read idat_path setting"
    Config-->>Tool: "Return path to idat64.exe"
    
    Tool->>Tool: "Build command-line arguments"
    Note over Tool: "IDA flags: -A (auto), -S (script), etc."
    
    Tool->>Process: "Launch IDA Pro subprocess"
    Process->>IDAT: "Execute with arguments"
    
    IDAT->>IDAT: "Load binary/database"
    IDAT->>IDAT: "Execute IDAPython code"
    
    IDAT->>Output: "Write results"
    IDAT-->>Process: "Exit with return code"
    
    Process-->>Tool: "Return execution status"
    Tool->>Tool: "Process results"
```

**Sources:** [SKILL.md:12-26](), [SKILL.md:69-81]()

## init_analysis.py - Database Initialization

The `init_analysis.py` tool performs initial automated analysis of binary files. It launches IDA Pro in automatic analysis mode (`-A` flag), which triggers IDA's built-in disassembly and analysis passes, then executes an embedded IDAPython script to extract baseline information.

### Key Responsibilities

1. **Database Creation** - Generates `.i64` or `.idb` database files from binary targets
2. **Automatic Analysis** - Triggers IDA's full analysis pipeline (function detection, code flow analysis, etc.)
3. **Baseline Extraction** - Runs embedded script to extract:
   - Binary metadata (architecture, entry point, image base)
   - Export table (for DLLs)
   - Import table (API dependencies)
   - String literals (categorized by encoding, filtered for noise)
   - Original Entry Point (OEP) decompilation

### Command-Line Interface

```bash
# Basic usage - outputs to current directory
python skills/ida/tools/init_analysis.py target.exe

# Specify output directory
python skills/ida/tools/init_analysis.py target.exe ./output_dir
```

### Output Files

| File | Content | Purpose |
|------|---------|---------|
| `analysis.txt` | Basic metadata + Export table + OEP decompiled code | Initial reconnaissance |
| `imports.txt` | Import Address Table (IAT) | API usage analysis |
| `strings_use_subagent_to_analyse.txt` | Categorized string literals (UTF-8, UTF-16, ASCII) | String-based function location |

### Workflow Diagram

```mermaid
graph LR
    Binary["target.exe"]
    Init["init_analysis.py"]
    Config["config.json"]
    IDAT["idat64.exe -A"]
    DB["target.i64"]
    Script["Embedded<br/>IDAPython<br/>Script"]
    
    subgraph "Output Reports"
        AnalysisTxt["analysis.txt"]
        ImportsTxt["imports.txt"]
        StringsTxt["strings_use_subagent_to_analyse.txt"]
    end
    
    Binary -->|"Argument 1"| Init
    Init -->|"Reads idat_path"| Config
    Init -->|"Launches"| IDAT
    IDAT -->|"Analyzes"| Binary
    IDAT -->|"Creates"| DB
    IDAT -->|"Executes"| Script
    Script -->|"Reads"| DB
    Script -->|"Writes"| AnalysisTxt
    Script -->|"Writes"| ImportsTxt
    Script -->|"Writes"| StringsTxt
```

For complete documentation of command-line arguments, output format, and embedded script details, see [init_analysis.py](#2.1).

**Sources:** [SKILL.md:12-26]()

## exec_ida.py - Script Execution Engine

The `exec_ida.py` tool executes arbitrary IDAPython code against existing IDA databases. It supports two execution modes: inline code execution and script file execution. This tool serves as the primary interface for invoking specialized analysis tools and custom analysis logic.

### Key Responsibilities

1. **Code Execution** - Runs IDAPython code snippets via `--code` argument
2. **Script Invocation** - Executes IDAPython script files via `--file` argument
3. **Tool Orchestration** - Invokes built-in analysis tools via `--tool` argument
4. **Parameter Passing** - Forwards additional arguments to invoked scripts

### Command-Line Interface

```bash
# Execute inline code
python tools/exec_ida.py target.i64 --code "print('Entry Point:', hex(idc.get_inf_attr(idc.INF_START_EA)))"

# Execute script file
python tools/exec_ida.py target.i64 --file custom_analysis.py

# Invoke built-in tool with arguments
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze

# Tool invocation with flags
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze --skip-error
```

### Execution Modes

```mermaid
graph TB
    ExecIDA["exec_ida.py"]
    
    subgraph "Mode Selection"
        CodeMode["--code MODE"]
        FileMode["--file MODE"]
        ToolMode["--tool MODE"]
    end
    
    subgraph "Code Sources"
        InlineCode["Inline Python<br/>Code String"]
        ScriptFile["Custom Script<br/>File (.py)"]
        BuiltInTool["Built-in Tool<br/>(tools/*.py)"]
    end
    
    subgraph "IDAPython Execution Context"
        IDAT["idat64.exe -S<script>"]
        Database["target.i64"]
        IDAPythonAPI["IDAPython API<br/>(ida_*, idc, idautils)"]
    end
    
    ExecIDA -->|"Selects"| CodeMode
    ExecIDA -->|"Selects"| FileMode
    ExecIDA -->|"Selects"| ToolMode
    
    CodeMode -->|"Wraps in temp script"| InlineCode
    FileMode -->|"Passes path"| ScriptFile
    ToolMode -->|"Resolves path"| BuiltInTool
    
    InlineCode -->|"Executed by"| IDAT
    ScriptFile -->|"Executed by"| IDAT
    BuiltInTool -->|"Executed by"| IDAT
    
    IDAT -->|"Loads"| Database
    IDAT -->|"Provides"| IDAPythonAPI
```

### Built-in Tool Integration

When invoked with `--tool`, `exec_ida.py` automatically resolves tool paths from the `tools/` directory and forwards all additional positional arguments and flags to the tool script. This enables seamless integration with specialized analysis tools:

| Tool | Primary Function | Typical Arguments |
|------|-----------------|-------------------|
| `reai.py` | LLM-based semantic analysis | `<address> <mode> [--skip-error]` |
| `findcrypt.py` | Cryptographic constant detection | None |
| `mkyara.py` | YARA rule generation | `<start> <end> <mode> <output>` |
| `dump.py` | Memory region export | `<address> <size> <output>` or `--seg <name>` |
| `export_check.py` | Export table anomaly detection | None |

### Argument Forwarding Example

```bash
# Command
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze --skip-error

# Arguments forwarded to reai.py
sys.argv = ['reai.py', '0x401000', 'analyze', '--skip-error']
```

For detailed documentation of command-line parsing, temporary script generation, and error handling, see [exec_ida.py](#2.2).

**Sources:** [SKILL.md:69-81](), [TOOLS.md:1-67]()

## Execution Flow Comparison

The following diagram illustrates the distinct execution patterns of the two core tools:

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant InitPy as "init_analysis.py"
    participant ExecPy as "exec_ida.py"
    participant ConfigJson as "config.json"
    participant IDAT as "idat64.exe"
    participant Binary as "target.exe"
    participant DB as "target.i64"
    participant Tool as "reai.py"
    
    rect rgb(240, 240, 240)
        Note over Agent,Tool: Initialization Workflow
        Agent->>InitPy: "python init_analysis.py target.exe"
        InitPy->>ConfigJson: "Read idat_path"
        InitPy->>IDAT: "Launch: idat64.exe -A -Sscript.py target.exe"
        IDAT->>Binary: "Load and auto-analyze"
        IDAT->>DB: "Create database"
        IDAT->>IDAT: "Execute embedded extraction script"
        IDAT-->>InitPy: "Exit with status 0"
        InitPy-->>Agent: "Generated: analysis.txt, imports.txt, strings.txt"
    end
    
    rect rgb(240, 240, 240)
        Note over Agent,Tool: Script Execution Workflow
        Agent->>ExecPy: "python exec_ida.py target.i64 --tool reai.py 0x401000 analyze"
        ExecPy->>ConfigJson: "Read idat_path"
        ExecPy->>ExecPy: "Resolve tool path: tools/reai.py"
        ExecPy->>IDAT: "Launch: idat64.exe -Sreai.py target.i64"
        Note over IDAT: "sys.argv = ['reai.py', '0x401000', 'analyze']"
        IDAT->>DB: "Load existing database"
        IDAT->>Tool: "Import and execute tool"
        Tool->>DB: "Read function data"
        Tool->>Tool: "Perform analysis"
        Tool->>DB: "Write analysis results"
        Tool-->>IDAT: "Return"
        IDAT-->>ExecPy: "Exit with status 0"
        ExecPy-->>Agent: "stdout/stderr + modified database"
    end
```

**Sources:** [SKILL.md:12-26](), [SKILL.md:69-81](), [TOOLS.md:8-19]()

## Configuration Dependencies

Both core tools rely on a shared configuration file to locate the IDA Pro installation:

### config.json Structure

```json
{
  "idat_path": "C:\\Program Files\\IDA Pro 8.4\\idat64.exe"
}
```

The `idat_path` setting must point to the IDA Pro headless executable (`idat64.exe` on Windows, `idat64` on Linux/macOS). Both `init_analysis.py` and `exec_ida.py` read this configuration at runtime to construct the subprocess command.

### Path Resolution Flow

```mermaid
graph LR
    Tool["init_analysis.py<br/>or<br/>exec_ida.py"]
    ConfigFile["skills/ida/config.json"]
    IDATPath["idat_path value"]
    Validation["Path Validation"]
    IDAT["idat64.exe"]
    Error["ConfigurationError"]
    
    Tool -->|"Opens and parses"| ConfigFile
    ConfigFile -->|"Extract"| IDATPath
    IDATPath -->|"Check exists"| Validation
    Validation -->|"Valid"| IDAT
    Validation -->|"Invalid"| Error
    
    Error -->|"Raises exception"| Tool
```

For complete configuration documentation, see [Configuration Reference](#6).

**Sources:** [SKILL.md:12-81]()

## Integration with Analysis Workflow

The core tools implement a two-stage analysis pattern that AI agents and analysts follow:

### Stage 1: Initialization
- **Tool:** `init_analysis.py`
- **Input:** Raw binary
- **Output:** Database + baseline reports
- **Purpose:** Establish foundation for further analysis

### Stage 2: Deep Analysis
- **Tool:** `exec_ida.py`
- **Input:** Database + analysis objectives
- **Output:** Domain-specific results
- **Purpose:** Execute targeted analysis using specialized tools or custom scripts

### Typical Analysis Session

```mermaid
graph TB
    Start["Receive Binary Target"]
    
    Init["Run init_analysis.py"]
    ReviewReports["Review Baseline Reports"]
    
    Decision{"Analysis<br/>Strategy"}
    
    Crypto["Detect Crypto<br/>findcrypt.py"]
    Semantic["Analyze Functions<br/>reai.py"]
    Signature["Generate Rules<br/>mkyara.py"]
    Export["Check Exports<br/>export_check.py"]
    Custom["Custom Script<br/>--file or --code"]
    
    Synthesize["Synthesize Findings"]
    Report["Generate Final Report"]
    
    Start --> Init
    Init --> ReviewReports
    ReviewReports --> Decision
    
    Decision -->|"Suspected encryption"| Crypto
    Decision -->|"Need semantic understanding"| Semantic
    Decision -->|"Create detection rules"| Signature
    Decision -->|"DLL analysis"| Export
    Decision -->|"Specialized analysis"| Custom
    
    Crypto --> Synthesize
    Semantic --> Synthesize
    Signature --> Synthesize
    Export --> Synthesize
    Custom --> Synthesize
    
    Synthesize --> Report
```

This pattern allows the AI agent to first gather context (imports, strings, exports, OEP code) via `init_analysis.py`, then make informed decisions about which specialized tools to invoke via `exec_ida.py`.

**Sources:** [SKILL.md:29-48](), [SKILL.md:106-113]()

## Summary

The core tools provide a stable, scriptable interface layer between analysis logic and IDA Pro:

- **init_analysis.py** handles the computationally expensive automatic analysis phase and extracts baseline intelligence
- **exec_ida.py** provides a flexible execution environment for targeted analysis using built-in tools or custom scripts
- Both tools abstract IDA Pro's command-line complexity and provide consistent error handling
- The two-stage workflow (initialize → analyze) enables efficient, context-aware analysis by AI agents

For implementation details of each tool, see their respective documentation pages: [init_analysis.py](#2.1) and [exec_ida.py](#2.2).

**Sources:** [SKILL.md:1-136](), [TOOLS.md:1-67]()

---

# Page: init_analysis.py

# init_analysis.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_EN.md](README_EN.md)
- [SKILL.md](SKILL.md)

</details>



## Purpose and Scope

`init_analysis.py` is the **initialization tool** that creates IDA Pro database files and extracts baseline information from binary executables. This tool serves as the entry point for all analysis workflows in IDA-Skill, automatically launching IDA Pro in batch mode to disassemble a target binary and extract fundamental reverse engineering data.

This page documents the initialization tool's command-line interface, execution flow, output artifacts, and integration with IDA Pro. For information about executing custom IDAPython scripts on existing databases, see [exec_ida.py](#2.2). For overall system architecture, see [Architecture and Workflow](#1.2).

**Sources:** [SKILL.md:12-26](), [README_EN.md:40-45]()

---

## Overview

`init_analysis.py` performs **automated static analysis initialization** by:

1. Launching IDA Pro (`idat64.exe`) in non-interactive batch mode
2. Automatically analyzing the target binary to create an IDA database (`.i64` or `.idb` file)
3. Extracting and organizing baseline information into structured text files
4. Generating three essential output artifacts for AI Agent consumption

This tool eliminates the need for manual IDA Pro interaction during the initialization phase, enabling fully automated analysis workflows suitable for AI Agent orchestration.

**Key characteristics:**
- **Non-interactive**: Runs IDA Pro in batch mode without GUI
- **Fully automated**: No human intervention required
- **Standardized output**: Produces consistent, parseable text files
- **Database creation**: Generates persistent `.i64` files for subsequent analysis

**Sources:** [SKILL.md:12-26](), [README_EN.md:40-44]()

---

## Command-Line Interface

### Syntax

```bash
python tools/init_analysis.py <binary_path> [output_directory]
```

### Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `binary_path` | string | Yes | Path to the target executable (EXE, DLL, SYS, etc.) |
| `output_directory` | string | No | Directory for output files (default: same as binary location) |

### Usage Examples

**Example 1: Basic initialization (output to binary directory)**
```bash
python skills/ida/tools/init_analysis.py target.exe
```
Creates `target.i64`, `analysis.txt`, `imports.txt`, and `strings_use_subagent_to_analyse.txt` in the same directory as `target.exe`.

**Example 2: Specify output directory**
```bash
python skills/ida/tools/init_analysis.py target.exe ./result
```
Creates all output files in the `./result` directory.

**Example 3: Analyze DLL**
```bash
python skills/ida/tools/init_analysis.py malicious.dll ./analysis_output
```

**Example 4: Analyze driver**
```bash
python skills/ida/tools/init_analysis.py rootkit.sys ./driver_analysis
```

**Sources:** [SKILL.md:16-20]()

---

## Execution Flow

The following diagram illustrates the step-by-step execution process when `init_analysis.py` is invoked.

### Execution Sequence Diagram

```mermaid
sequenceDiagram
    participant User as "User/AI Agent"
    participant InitScript as "init_analysis.py"
    participant Config as "config.json"
    participant IDA as "idat64.exe"
    participant Binary as "Target Binary"
    participant DB as ".i64 Database"
    participant Output as "Output Files"
    
    User->>InitScript: "python init_analysis.py target.exe"
    
    InitScript->>Config: "Read idat_path"
    Config-->>InitScript: "C:/Program Files/IDA Pro 9.0/idat64.exe"
    
    InitScript->>InitScript: "Validate binary exists"
    InitScript->>InitScript: "Create output directory"
    
    InitScript->>IDA: "Launch: idat64.exe -A -Sscript.py target.exe"
    Note over IDA: "Non-interactive batch mode<br/>-A: Auto-analysis<br/>-S: Run script"
    
    IDA->>Binary: "Load and disassemble"
    Binary-->>IDA: "Binary data"
    
    IDA->>IDA: "Automatic analysis:<br/>- Identify functions<br/>- Analyze strings<br/>- Build cross-references"
    
    IDA->>DB: "Create .i64 database"
    DB-->>IDA: "Database handle"
    
    IDA->>IDA: "Execute extraction script:<br/>- Get basic info<br/>- Extract imports<br/>- Extract strings<br/>- Decompile OEP"
    
    IDA->>Output: "Write analysis.txt"
    IDA->>Output: "Write imports.txt"
    IDA->>Output: "Write strings_use_subagent_to_analyse.txt"
    
    IDA-->>InitScript: "Exit code 0 (success)"
    
    InitScript->>InitScript: "Verify output files created"
    InitScript-->>User: "Initialization complete"
    
    Note over Output: "Three output files ready"
    Note over DB: ".i64 database persisted"
```

### Processing Stages

The execution flow consists of four distinct stages:

1. **Configuration Loading** - Reads `config.json` to locate IDA Pro executable
2. **Environment Setup** - Validates input, creates directories, prepares execution context
3. **IDA Pro Invocation** - Launches `idat64.exe` with batch mode flags and embedded extraction script
4. **Output Generation** - IDA Pro's embedded script extracts data and writes structured files

**Sources:** [SKILL.md:12-26](), Diagram 2 in high-level architecture

---

## Output Files

`init_analysis.py` generates three structured text files and one binary database file. These artifacts are designed for both AI Agent consumption and human review.

### Output Artifacts Table

| File Name | Format | Purpose | Typical Size |
|-----------|--------|---------|--------------|
| `target.i64` | Binary | IDA Pro database with disassembly, functions, xrefs | 10-100 MB |
| `analysis.txt` | Text | Basic info, export table, OEP decompilation | 1-50 KB |
| `imports.txt` | Text | Complete import table with DLL/API listings | 1-10 KB |
| `strings_use_subagent_to_analyse.txt` | Text | Strings classified by encoding, noise-filtered | 10-1000 KB |

### File Structure Diagram

```mermaid
graph TB
    Binary["target.exe"]
    InitScript["init_analysis.py"]
    
    subgraph "Output Artifacts"
        DB["target.i64<br/>(IDA Database)"]
        Analysis["analysis.txt"]
        Imports["imports.txt"]
        Strings["strings_use_subagent_to_analyse.txt"]
    end
    
    subgraph "analysis.txt Contents"
        BasicInfo["Basic Information:<br/>- File path<br/>- Architecture<br/>- Entry point<br/>- Image base"]
        ExportTable["Export Table:<br/>- Exported functions<br/>- Ordinals<br/>- RVAs"]
        OEPDecomp["OEP Decompilation:<br/>- Entry point pseudocode<br/>- Initial execution flow"]
    end
    
    subgraph "imports.txt Contents"
        DLLList["Imported DLLs:<br/>- kernel32.dll<br/>- ntdll.dll<br/>- ws2_32.dll<br/>..."]
        APIList["API Functions:<br/>- CreateFileW<br/>- VirtualAlloc<br/>- send<br/>..."]
    end
    
    subgraph "strings_use_subagent_to_analyse.txt Contents"
        ASCIIStrings["ASCII Strings:<br/>- Error messages<br/>- File paths<br/>- URLs"]
        UnicodeStrings["Unicode Strings:<br/>- Wide char strings<br/>- Localized text"]
        FilterNote["(Noise filtered:<br/>Compiler artifacts removed)"]
    end
    
    Binary-->InitScript
    InitScript-->DB
    InitScript-->Analysis
    InitScript-->Imports
    InitScript-->Strings
    
    Analysis-->BasicInfo
    Analysis-->ExportTable
    Analysis-->OEPDecomp
    
    Imports-->DLLList
    Imports-->APIList
    
    Strings-->ASCIIStrings
    Strings-->UnicodeStrings
    Strings-->FilterNote
```

**Sources:** [SKILL.md:22-26]()

---

## Detailed Output File Specifications

### 1. target.i64 (IDA Database)

The `.i64` file is a binary database containing IDA Pro's complete analysis state. This file is the **central data repository** for all subsequent analysis operations.

**Database contents:**
- Disassembled instructions and operands
- Identified functions with boundaries
- Cross-references (code and data)
- String definitions and encodings
- Type information and structures
- User annotations (empty after initialization)
- Metadata (architecture, compiler, entry points)

**Usage:** This database is consumed by [`exec_ida.py`](#2.2) and all integrated analysis tools ([REAI](#3.1), [FindCrypt](#3.2), [mkYARA](#3.3), [Dump](#3.4), [Export Check](#3.5)).

**Sources:** Diagram 3 in high-level architecture, [SKILL.md:14]()

---

### 2. analysis.txt

Contains **structured basic information** extracted from the binary and IDA's initial analysis.

**Content sections:**

**Section 1: Basic Information**
- File path and name
- Architecture (x86, x64, ARM, etc.)
- Entry point address (OEP)
- Image base address
- File format (PE, ELF, Mach-O)
- Compiler signatures (if detected)

**Section 2: Export Table**
- Exported function names
- Ordinal numbers
- Relative Virtual Addresses (RVAs)
- Export function counts

**Section 3: OEP Decompilation**
- Pseudocode of the entry point function
- Decompiled using `ida_hexrays.decompile()`
- Shows initial execution flow
- Useful for identifying packers, loaders, or main function calls

**AI Agent usage:** This file provides high-level context for analysis strategy selection. AI Agents read this to understand the binary type (EXE vs DLL), architecture, and initial behavior before diving into detailed analysis.

**Sources:** [SKILL.md:23]()

---

### 3. imports.txt

Contains the **complete import address table (IAT)** extracted from the binary.

**Format structure:**
```
DLL: kernel32.dll
  - CreateFileW
  - ReadFile
  - WriteFile
  - CloseHandle
  
DLL: ws2_32.dll
  - WSAStartup
  - socket
  - connect
  - send
  - recv
```

**Analysis value:**
- **Functionality inference:** Network APIs suggest C2 communication, crypto APIs suggest encryption
- **Behavioral classification:** File operations, registry operations, process injection APIs
- **Threat indicators:** Suspicious API combinations (e.g., VirtualAllocEx + WriteProcessMemory + CreateRemoteThread)
- **Library identification:** Third-party library usage patterns

**AI Agent usage:** AI Agents use this to identify suspicious API usage patterns and guide deeper analysis. For example, detecting anti-debugging APIs like `IsDebuggerPresent` or process manipulation APIs like `CreateRemoteThread`.

**Sources:** [SKILL.md:24](), [SKILL.md:37]()

---

### 4. strings_use_subagent_to_analyse.txt

Contains **extracted strings classified by encoding** with noise filtering applied.

**Content organization:**

**ASCII Strings Section:**
```
[ASCII Strings]
http://malicious-c2.com/gate.php
C:\Windows\System32\cmd.exe
GET /beacon HTTP/1.1
Error: Connection failed
```

**Unicode Strings Section:**
```
[Unicode Strings]
软件注册成功
Configuration loaded
User-Agent: Mozilla/5.0
```

**Filtering applied:**
- Compiler-generated strings removed (e.g., "This program cannot be run in DOS mode")
- Debug symbols and PDB paths filtered
- Repeated strings deduplicated
- Minimum length thresholds applied

**File size warning:** This file can contain thousands of lines. The SKILL.md documentation explicitly warns against direct reading:

> **禁止直接读取 strings_use_subagent_to_analyse.txt！**
> 
> strings_use_subagent_to_analyse.txt 文件通常包含数千行字符串，直接读取会：
> - 消耗大量 token（可能超过上下文限制）
> - 导致响应缓慢
> - 无法有效提取有价值信息

**Recommended usage patterns:**
1. Use sub-agent analysis for selective processing
2. Use `grep` for targeted searches (e.g., `grep -i "http" strings_use_subagent_to_analyse.txt`)
3. Use [`exec_ida.py`](#2.2) with IDAPython to query strings programmatically

**Sources:** [SKILL.md:25](), [SKILL.md:50-62]()

---

## Integration with IDA Pro

### IDA Pro Invocation Mechanism

`init_analysis.py` launches IDA Pro in **batch mode** using command-line arguments that suppress the GUI and enable automated analysis.

```mermaid
graph LR
    InitScript["init_analysis.py"]
    Config["config.json"]
    IDAPath["idat_path:<br/>C:/Program Files/IDA Pro 9.0/idat64.exe"]
    
    InitScript-->|"1. Read configuration"|Config
    Config-->|"2. Resolve path"|IDAPath
    
    subgraph "IDA Pro Launch"
        CmdLine["Command Line:<br/>idat64.exe -A -Sextract.py target.exe"]
        FlagA["-A flag:<br/>Automatic analysis"]
        FlagS["-S flag:<br/>Execute script"]
        ScriptEmbed["extract.py:<br/>Embedded extraction script"]
    end
    
    IDAPath-->|"3. Execute"|CmdLine
    CmdLine-->FlagA
    CmdLine-->FlagS
    FlagS-->ScriptEmbed
    
    subgraph "IDA Processing"
        AutoAnalysis["Automatic Analysis:<br/>- Function identification<br/>- Code flow analysis<br/>- String detection<br/>- Xref building"]
        ScriptExec["Script Execution:<br/>- Extract basic info<br/>- Dump imports<br/>- Dump strings<br/>- Decompile OEP"]
    end
    
    FlagA-->AutoAnalysis
    ScriptEmbed-->ScriptExec
    
    AutoAnalysis-->Output1["target.i64"]
    ScriptExec-->Output2["analysis.txt"]
    ScriptExec-->Output3["imports.txt"]
    ScriptExec-->Output4["strings_use_subagent_to_analyse.txt"]
```

**Command-line flags:**
- `-A`: Enables automatic analysis (function discovery, xref building, type inference)
- `-S<script>`: Executes the specified IDAPython script after analysis completes
- Non-interactive mode: No GUI windows, suitable for headless servers

**Sources:** [SKILL.md:12-20](), [config.json referenced in SKILL.md:1-4]()

---

### IDAPython Extraction Script

The embedded extraction script uses the **IDAPython API** to query IDA's database and generate output files. While the exact script code is not provided in the repository files, the functionality can be inferred from the outputs.

**Likely IDAPython API usage:**

| Output File | IDAPython APIs Used |
|-------------|---------------------|
| `analysis.txt` | `idc.get_inf_attr()`, `idaapi.get_input_file_path()`, `ida_entry.get_entry()`, Export enumeration APIs |
| `imports.txt` | `idautils.Entries()` for IAT, Import enumeration, DLL name extraction |
| `strings_use_subagent_to_analyse.txt` | `idautils.Strings()`, `idc.get_strlit_contents()`, Encoding detection |
| OEP decompilation | `ida_hexrays.decompile()`, Entry point EA retrieval |

**For detailed IDAPython API documentation, see [IDAPython API Reference](#5).**

**Sources:** [SKILL.md:83-105](), [API.md referenced in SKILL.md:134]()

---

## Configuration Dependencies

### config.json Structure

`init_analysis.py` depends on a single configuration file that specifies the IDA Pro executable path.

```json
{
  "idat_path": "C:/Program Files/IDA Pro 9.0/idat64.exe"
}
```

**Configuration fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `idat_path` | string | Yes | Absolute path to `idat64.exe` (64-bit) or `idat.exe` (32-bit) |

**Path resolution:**
- Supports both forward slashes (`/`) and backslashes (`\`)
- Must point to the executable, not the installation directory
- Both `idat64.exe` (64-bit IDA) and `idat.exe` (32-bit IDA) are supported

**Common paths:**
- Windows: `C:/Program Files/IDA Pro 9.0/idat64.exe`
- Linux: `/opt/ida/idat64`
- macOS: `/Applications/IDA Pro 9.0/idat64.app/Contents/MacOS/idat64`

**Sources:** [SKILL.md:1-4](), [README_EN.md:26-32]()

---

### Configuration Loading Flow

```mermaid
graph TD
    Start["init_analysis.py execution"]
    LoadConfig["Load config.json"]
    ParseJSON["Parse JSON"]
    
    CheckPath{"idat_path<br/>exists?"}
    ValidPath{"Executable<br/>valid?"}
    
    Success["Proceed with<br/>IDA invocation"]
    ErrorMissing["Error: config.json<br/>not found"]
    ErrorField["Error: idat_path<br/>field missing"]
    ErrorInvalid["Error: IDA executable<br/>not found or invalid"]
    
    Start-->LoadConfig
    LoadConfig-->|"File not found"|ErrorMissing
    LoadConfig-->|"File exists"|ParseJSON
    
    ParseJSON-->CheckPath
    CheckPath-->|"No"|ErrorField
    CheckPath-->|"Yes"|ValidPath
    
    ValidPath-->|"Invalid"|ErrorInvalid
    ValidPath-->|"Valid"|Success
    
    ErrorMissing-->End["Exit with error"]
    ErrorField-->End
    ErrorInvalid-->End
    Success-->IDA["Launch idat64.exe"]
```

**Sources:** [SKILL.md:1-4](), [README_EN.md:24-32]()

---

## Workflow Integration

### Position in Analysis Pipeline

`init_analysis.py` serves as the **first step** in the IDA-Skill analysis workflow, creating the foundational artifacts for all subsequent operations.

```mermaid
graph TB
    User["Security Analyst or<br/>AI Agent"]
    Binary["Target Binary:<br/>malware.exe"]
    
    subgraph "Phase 1: Initialization (init_analysis.py)"
        InitTool["init_analysis.py"]
        IDA1["IDA Pro<br/>(Batch Mode)"]
    end
    
    subgraph "Phase 1 Outputs"
        DB["malware.i64<br/>(IDA Database)"]
        AnalysisTxt["analysis.txt"]
        ImportsTxt["imports.txt"]
        StringsTxt["strings_use_subagent_to_analyse.txt"]
    end
    
    subgraph "Phase 2: Deep Analysis (exec_ida.py)"
        ExecTool["exec_ida.py"]
        IDA2["IDA Pro<br/>(Script Execution)"]
    end
    
    subgraph "Specialized Tools"
        REAI["REAI:<br/>LLM function analysis"]
        FindCrypt["FindCrypt:<br/>Crypto detection"]
        mkYARA["mkYARA:<br/>Rule generation"]
        Dump["Dump:<br/>Memory export"]
        ExportCheck["Export Check:<br/>DLL analysis"]
    end
    
    subgraph "Phase 2 Outputs"
        EnhancedDB["Enhanced Database:<br/>Renamed functions, comments"]
        CryptoReport["Crypto algorithms found"]
        YaraRules["YARA rules"]
        MemDumps["Binary dumps"]
        ExportReport["Export analysis"]
    end
    
    User-->|"1. Provide"|Binary
    User-->|"2. Run"|InitTool
    Binary-->InitTool
    InitTool-->IDA1
    
    IDA1-->DB
    IDA1-->AnalysisTxt
    IDA1-->ImportsTxt
    IDA1-->StringsTxt
    
    User-->|"3. Review initial findings"|AnalysisTxt
    User-->|"4. Run deep analysis"|ExecTool
    
    DB-->ExecTool
    ExecTool-->IDA2
    
    IDA2-->REAI
    IDA2-->FindCrypt
    IDA2-->mkYARA
    IDA2-->Dump
    IDA2-->ExportCheck
    
    REAI-->EnhancedDB
    FindCrypt-->CryptoReport
    mkYARA-->YaraRules
    Dump-->MemDumps
    ExportCheck-->ExportReport
    
    User-->|"5. Synthesize findings"|FinalReport["Comprehensive<br/>Analysis Report"]
    
    EnhancedDB-.->FinalReport
    CryptoReport-.->FinalReport
    YaraRules-.->FinalReport
    MemDumps-.->FinalReport
    ExportReport-.->FinalReport
```

**Workflow stages:**

1. **Initialization** (this tool): Creates database and baseline data
2. **Review**: AI Agent or analyst examines initial findings
3. **Deep Analysis**: Invoke specialized tools via [`exec_ida.py`](#2.2)
4. **Synthesis**: Combine findings into comprehensive report

**Sources:** [SKILL.md:29-67](), Diagram 2 in high-level architecture

---

## Common Usage Patterns

### Pattern 1: AI Agent Automated Analysis

AI Agents typically follow this sequence:

1. **Read documentation**: Review [SKILL.md](#1) to understand capabilities
2. **Initialize analysis**: Execute `init_analysis.py` on target binary
3. **Parse outputs**: Read `analysis.txt` and `imports.txt` for context
4. **Strategy selection**: Choose analysis methodology based on binary type (see [Analysis Methodologies](#4))
5. **Deep dive**: Invoke specialized tools using [`exec_ida.py`](#2.2)

**Example AI Agent prompt flow:**

```
Agent: "I need to analyze suspicious.exe"
→ Executes: python skills/ida/tools/init_analysis.py suspicious.exe
→ Reads: analysis.txt (discovers it's a DLL with exports)
→ Reads: imports.txt (finds socket APIs)
→ Decision: "Possible C2 backdoor DLL"
→ Executes: python skills/ida/tools/exec_ida.py suspicious.i64 --file tools/reai.py
→ Generates: Enhanced analysis with function semantics
```

**Sources:** [SKILL.md:29-48](), [README_EN.md:40-46]()

---

### Pattern 2: Malware Analysis Workflow

When analyzing malicious samples, the initialization phase focuses on extracting **threat indicators** and **behavioral signatures**.

**Key focus areas after initialization:**

| Initial Output | Analysis Focus | Next Steps |
|----------------|----------------|------------|
| **imports.txt** | Identify suspicious API patterns | Search for: Process injection, anti-debugging, persistence |
| **strings_use_subagent_to_analyse.txt** | Extract IOCs | Search for: URLs, IPs, file paths, registry keys |
| **analysis.txt** (OEP) | Detect packers/protectors | Check for obfuscation, decryption stubs |
| **analysis.txt** (exports) | Identify backdoor interfaces | Analyze exported function purposes |

**Recommended methodology: [Malware Analysis](#4.1)**

**Sources:** [SKILL.md:117-119](), [README_EN.md:11-14]()

---

### Pattern 3: Vulnerability Research Workflow

When searching for vulnerabilities, initialization provides the foundation for **attack surface analysis**.

**Key focus areas:**

| Initial Output | Analysis Focus | Next Steps |
|----------------|----------------|-------------|
| **analysis.txt** (exports) | Public API surface | Fuzz test candidates, input validation |
| **imports.txt** | Memory operations | Search for: malloc, strcpy, memcpy (buffer overflow risks) |
| **strings_use_subagent_to_analyse.txt** | Input validation | Search for: SQL queries, format strings, command templates |

**Recommended methodology: [Vulnerability Analysis](#4.2)**

**Sources:** [SKILL.md:117-121]()

---

### Pattern 4: Protocol Reverse Engineering

For network protocol or file format analysis, initialization reveals **data structure hints**.

**Key focus areas:**

| Initial Output | Analysis Focus | Next Steps |
|----------------|----------------|-------------|
| **imports.txt** | Network APIs | Identify: send, recv, WSASend, InternetReadFile |
| **strings_use_subagent_to_analyse.txt** | Protocol keywords | Search for: HTTP headers, magic bytes, version strings |
| **analysis.txt** (OEP) | Parsing entry points | Locate message handlers, format validators |

**Recommended methodology: [Protocol Reverse Engineering](#4.3)**

**Sources:** [SKILL.md:117-121]()

---

## Error Handling

### Common Error Scenarios

```mermaid
graph TD
    Start["Execute init_analysis.py"]
    
    Error1{"config.json<br/>exists?"}
    Error2{"idat_path<br/>valid?"}
    Error3{"Binary file<br/>exists?"}
    Error4{"Binary format<br/>supported?"}
    Error5{"IDA analysis<br/>successful?"}
    Error6{"Output directory<br/>writable?"}
    
    Start-->Error1
    Error1-->|"No"|Fail1["Error: config.json not found<br/>Solution: Create config.json with idat_path"]
    Error1-->|"Yes"|Error2
    
    Error2-->|"No"|Fail2["Error: IDA Pro executable not found<br/>Solution: Verify idat_path in config.json"]
    Error2-->|"Yes"|Error3
    
    Error3-->|"No"|Fail3["Error: Target binary not found<br/>Solution: Verify file path"]
    Error3-->|"Yes"|Error4
    
    Error4-->|"No"|Fail4["Error: Unsupported file format<br/>Solution: Use PE, ELF, or Mach-O format"]
    Error4-->|"Yes"|Error5
    
    Error5-->|"No"|Fail5["Error: IDA analysis failed<br/>Solution: Check IDA error log, binary may be corrupted"]
    Error5-->|"Yes"|Error6
    
    Error6-->|"No"|Fail6["Error: Cannot write output files<br/>Solution: Check directory permissions"]
    Error6-->|"Yes"|Success["Initialization<br/>complete"]
```

**Error messages and resolutions:**

| Error | Cause | Resolution |
|-------|-------|------------|
| `config.json not found` | Missing configuration file | Create `config.json` in repository root |
| `idat_path not configured` | Missing or invalid `idat_path` field | Set `idat_path` to IDA Pro executable |
| `IDA executable not found` | Incorrect path in config | Verify IDA Pro installation path |
| `Binary file not found` | Invalid binary path argument | Check file path and permissions |
| `Unsupported file format` | Non-executable file provided | Use PE/ELF/Mach-O executables |
| `IDA analysis failed` | Corrupted binary or IDA crash | Check IDA error logs, try with IDA GUI manually |
| `Permission denied` | Cannot write to output directory | Check directory permissions, try different output path |

**Sources:** [SKILL.md:1-4](), [README_EN.md:24-32]()

---

## Performance Considerations

### Analysis Time

Initialization time varies based on binary characteristics:

| Binary Size | Complexity | Typical Time | Database Size |
|-------------|------------|--------------|---------------|
| < 1 MB | Simple executable | 5-30 seconds | 5-20 MB |
| 1-10 MB | Standard application | 30 seconds - 3 minutes | 20-100 MB |
| 10-50 MB | Large application | 3-10 minutes | 100-500 MB |
| > 50 MB | Very large binary | 10-60 minutes | 500 MB - 2 GB |

**Performance factors:**
- **Function count**: More functions = longer analysis
- **Code complexity**: Obfuscated code slows analysis
- **Cross-references**: Dense xref graphs increase processing time
- **String count**: Large string tables extend extraction time

**Optimization tips:**
- Use SSD storage for `.i64` database files
- Close other IDA Pro instances to avoid resource contention
- Increase system RAM for large binaries (8+ GB recommended)

**Sources:** Inferred from typical IDA Pro behavior

---

## Comparison with exec_ida.py

Understanding the differences between `init_analysis.py` and [`exec_ida.py`](#2.2) clarifies their distinct roles:

| Aspect | init_analysis.py | exec_ida.py |
|--------|------------------|-------------|
| **Purpose** | Create database and extract baseline data | Execute custom analysis on existing database |
| **Input** | Binary executable (EXE, DLL, SYS) | IDA database (.i64, .idb) |
| **IDA Mode** | Full auto-analysis | Script execution only |
| **Outputs** | Database + 3 text files | Script-dependent outputs |
| **Duration** | Minutes (full analysis) | Seconds to minutes (script-dependent) |
| **When to use** | First time analyzing a binary | After initialization, for deep analysis |
| **Can run multiple times** | Creates new database each time | Can run many scripts on same database |

**Typical workflow:**
1. **First**: Run `init_analysis.py` to create database
2. **Then**: Run `exec_ida.py` multiple times with different tools/scripts

**Sources:** [SKILL.md:12-81](), Diagram 2 in high-level architecture

---

## Best Practices

### For AI Agents

1. **Always initialize first**: Before any deep analysis, run `init_analysis.py` to create the database
2. **Read selectively**: Parse `analysis.txt` and `imports.txt` fully, but use targeted queries for `strings_use_subagent_to_analyse.txt`
3. **Strategy selection**: Use initial outputs to choose appropriate [analysis methodology](#4)
4. **Database reuse**: Preserve `.i64` files for multiple analysis iterations with [`exec_ida.py`](#2.2)

**Sources:** [SKILL.md:50-62](), [SKILL.md:29-48]()

---

### For Human Analysts

1. **Verify configuration**: Check `config.json` before first use
2. **Organize outputs**: Use output directory argument to keep results organized
3. **Review systematically**: Start with `analysis.txt`, then `imports.txt`, then targeted string searches
4. **Preserve databases**: Keep `.i64` files as they contain full analysis state and annotations

**Sources:** [README_EN.md:22-32]()

---

### For System Integration

1. **Batch processing**: Run `init_analysis.py` in parallel for multiple samples
2. **Error handling**: Implement retry logic for IDA crashes (rare but possible)
3. **Storage planning**: Budget ~100 MB per analyzed binary for database storage
4. **Path management**: Use absolute paths for binary arguments to avoid ambiguity

**Sources:** Inferred from system design

---

## Related Tools and Documentation

### Companion Tools

- **[exec_ida.py](#2.2)** - Execute custom IDAPython scripts on databases created by this tool
- **[REAI](#3.1)** - AI-powered semantic analysis of functions
- **[FindCrypt](#3.2)** - Detect cryptographic algorithms in the created database
- **[mkYARA](#3.3)** - Generate YARA rules from analyzed code
- **[Dump](#3.4)** - Export memory regions from the database
- **[Export Check](#3.5)** - Analyze DLL export tables

**Sources:** [SKILL.md:107-113]()

---

### Analysis Methodologies

After initialization, select an appropriate analysis approach:

- **[Malware Analysis](#4.1)** - For malicious software analysis
- **[Vulnerability Analysis](#4.2)** - For security flaw detection
- **[Protocol Reverse Engineering](#4.3)** - For protocol/format analysis
- **[Algorithm Recovery](#4.4)** - For cryptography identification
- **[Deobfuscation](#4.5)** - For handling obfuscated code

**Sources:** [SKILL.md:115-130]()

---

### API References

- **[IDAPython API Reference](#5)** - Complete API documentation
- **[Core Modules](#5.1)** - Core IDAPython modules used by extraction scripts
- **[API Function Index](#5.2)** - Quick reference for common operations

**Sources:** [SKILL.md:83-105](), [SKILL.md:131-136]()

---

## Summary

`init_analysis.py` is the **entry point tool** for IDA-Skill that:

1. ✅ Launches IDA Pro in batch mode for automated analysis
2. ✅ Creates persistent `.i64` databases containing full disassembly
3. ✅ Extracts structured baseline data (basic info, imports, strings, OEP decompilation)
4. ✅ Provides standardized outputs for AI Agent consumption
5. ✅ Serves as the foundation for subsequent deep analysis with [`exec_ida.py`](#2.2)

**Key characteristics:**
- **Non-interactive**: Fully automated, no GUI required
- **Comprehensive**: Performs full IDA Pro analysis
- **Standardized**: Consistent output format across all binaries
- **Foundation**: Creates artifacts for all downstream analysis tools

**Sources:** [SKILL.md:1-26](), [README_EN.md:1-48](), High-level architecture diagrams

---

# Page: exec_ida.py

# exec_ida.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [TOOLS.md](TOOLS.md)

</details>



## Purpose and Scope

`exec_ida.py` is a core entry point tool that executes custom IDAPython code and invokes specialized analysis tools on existing IDA database (.i64) files. It serves as the primary interface for deep analysis after initial database creation. This tool enables both ad-hoc code execution and structured tool invocation within the IDA Pro environment.

For initial database creation and baseline information extraction, see [init_analysis.py](#2.1). For documentation of the integrated tools that can be invoked via `exec_ida.py`, see sections [3.1](#3.1) through [3.5](#3.5).

**Sources:** [SKILL.md:44-81](), [TOOLS.md:1-67]()

---

## Overview

`exec_ida.py` operates on pre-existing IDA databases and provides three distinct execution modes:

1. **Direct Code Execution** - Execute arbitrary IDAPython code snippets from the command line
2. **Script File Execution** - Run complete IDAPython scripts from files
3. **Tool Invocation** - Execute integrated analysis tools with standardized interfaces

Unlike `init_analysis.py` which creates new databases, `exec_ida.py` requires an existing `.i64` file and focuses on performing targeted analysis operations.

```mermaid
graph TB
    subgraph Input
        I64["IDA Database (.i64)"]
        UserCommand["Command-line Arguments"]
    end
    
    subgraph exec_ida.py
        CLI["CLI Parser"]
        ConfigReader["Config Reader"]
        IDALauncher["IDA Pro Launcher"]
        
        subgraph "Execution Modes"
            CodeMode["--code: Direct Code"]
            FileMode["--file: Script File"]
            ToolMode["--tool: Tool Invocation"]
        end
    end
    
    subgraph "External Systems"
        ConfigJSON["config.json"]
        IDA["IDA Pro (idat64.exe)"]
        ToolScripts["tools/*.py<br/>(reai, findcrypt, mkyara, dump, export_check)"]
    end
    
    subgraph Output
        StdOut["Standard Output"]
        ModifiedDB["Modified .i64 (if applicable)"]
        Files["Generated Files"]
    end
    
    UserCommand --> CLI
    I64 --> IDALauncher
    CLI --> CodeMode
    CLI --> FileMode
    CLI --> ToolMode
    
    ConfigReader --> ConfigJSON
    ConfigJSON --> IDALauncher
    
    CodeMode --> IDALauncher
    FileMode --> IDALauncher
    ToolMode --> ToolScripts
    ToolScripts --> IDALauncher
    
    IDALauncher --> IDA
    IDA --> I64
    
    IDA --> StdOut
    IDA --> ModifiedDB
    IDA --> Files
```

**Diagram: exec_ida.py System Architecture**

**Sources:** [SKILL.md:44-48, 69-81](), [TOOLS.md:1-67]()

---

## Command-Line Interface

### Basic Syntax

```bash
python tools/exec_ida.py <database.i64> [execution_mode] [arguments...]
```

### Execution Modes

| Mode | Flag | Purpose | Additional Arguments |
|------|------|---------|---------------------|
| Direct Code | `--code` | Execute single IDAPython statement | Python code string |
| Script File | `--file` | Execute IDAPython script from file | Script file path |
| Tool Invocation | `--tool` | Run integrated analysis tool | Tool name, tool-specific args |

### Arguments Structure by Mode

```mermaid
graph LR
    subgraph "Direct Code Mode"
        DC1["exec_ida.py"] --> DC2["target.i64"]
        DC2 --> DC3["--code"]
        DC3 --> DC4["Python Code String"]
    end
    
    subgraph "Script File Mode"
        SF1["exec_ida.py"] --> SF2["target.i64"]
        SF2 --> SF3["--file"]
        SF3 --> SF4["script.py"]
    end
    
    subgraph "Tool Invocation Mode"
        TI1["exec_ida.py"] --> TI2["target.i64"]
        TI2 --> TI3["--tool"]
        TI3 --> TI4["toolname.py"]
        TI4 --> TI5["Tool Args"]
        TI5 --> TI6["Tool Flags"]
    end
```

**Diagram: Command-Line Argument Structure**

**Sources:** [SKILL.md:76-81](), [TOOLS.md:8-66]()

---

## Usage Modes

### Mode 1: Direct Code Execution

Execute single-line or simple IDAPython expressions directly from the command line. Useful for quick queries and exploratory analysis.

**Syntax:**
```bash
python tools/exec_ida.py <database.i64> --code "<python_code>"
```

**Example:**
```bash
python tools/exec_ida.py target.i64 --code "print('Entry Point:', hex(idc.get_inf_attr(idc.INF_START_EA)))"
```

**Common Use Cases:**
- Query basic information (entry points, segment addresses)
- Quick function lookups
- Simple iteration over database elements
- Testing IDAPython expressions

**Sources:** [SKILL.md:76-77]()

---

### Mode 2: Script File Execution

Execute complete IDAPython scripts from files. Suitable for complex analysis logic, reusable workflows, and multi-step operations.

**Syntax:**
```bash
python tools/exec_ida.py <database.i64> --file <script.py>
```

**Example:**
```bash
python tools/exec_ida.py target.i64 --file analyze.py
```

**Common Use Cases:**
- Complex analysis workflows
- Custom tool development
- Batch processing operations
- Reusable analysis templates

**Script Requirements:**
- Must be valid IDAPython code
- Has access to full IDAPython API (see [IDAPython API Reference](#5))
- Can import standard Python libraries
- Can read/write files in the working directory

**Sources:** [SKILL.md:79-81]()

---

### Mode 3: Tool Invocation

Execute integrated analysis tools with standardized interfaces. This mode provides access to the five specialized tools included in IDA-Skill.

**Syntax:**
```bash
python tools/exec_ida.py <database.i64> --tool <toolname.py> [tool_args...]
```

**Integrated Tools:**

| Tool | File | Primary Function | Documentation |
|------|------|------------------|---------------|
| REAI | reai.py | LLM-based semantic function analysis | [3.1](#3.1) |
| FindCrypt | findcrypt.py | Cryptographic algorithm detection | [3.2](#3.2) |
| mkYARA | mkyara.py | YARA rule generation | [3.3](#3.3) |
| Dump | dump.py | Memory/code dumping | [3.4](#3.4) |
| Export Check | export_check.py | DLL export anomaly detection | [3.5](#3.5) |

**Sources:** [SKILL.md:107-113](), [TOOLS.md:1-67]()

---

## Tool Invocation Examples

### REAI (AI Function Analysis)

```bash
# Check call chain function count (mandatory before analyze)
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 check

# Analyze function with recursive sub-function processing
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze

# Analyze with error skipping
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze --skip-error

# Print call topology graph
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 topology
```

**Tool Arguments:**
- `<address>` - Function address in hexadecimal (e.g., 0x401000)
- `<mode>` - Operation mode: `check`, `analyze`, or `topology`
- `--skip-error` - Optional flag to continue on errors

**Sources:** [TOOLS.md:3-19]()

---

### FindCrypt (Cryptographic Detection)

```bash
python tools/exec_ida.py target.i64 --tool findcrypt.py
```

**Tool Arguments:** None required (scans entire database)

**Sources:** [TOOLS.md:21-29]()

---

### mkYARA (YARA Rule Generation)

```bash
python tools/exec_ida.py target.i64 --tool mkyara.py 0x401000 0x402000 auto output.yar
```

**Tool Arguments:**
- `<start_address>` - Beginning of code range
- `<end_address>` - End of code range
- `<mode>` - Matching mode (typically `auto`)
- `<output_file>` - Output YARA rule file path

**Sources:** [TOOLS.md:31-39]()

---

### Dump (Memory Export)

```bash
# Export address range
python tools/exec_ida.py target.i64 --tool dump.py 0x401000 0x1000 output.bin

# Export segment
python tools/exec_ida.py target.i64 --tool dump.py --seg .text dump.bin

# Export function
python tools/exec_ida.py target.i64 --tool dump.py --func 0x401000 func.bin
```

**Tool Arguments (Mode 1 - Address Range):**
- `<address>` - Start address
- `<size>` - Size in bytes (hexadecimal)
- `<output_file>` - Output binary file

**Tool Arguments (Mode 2 - Segment):**
- `--seg <segment_name>` - Segment to export (e.g., .text, .data)
- `<output_file>` - Output binary file

**Tool Arguments (Mode 3 - Function):**
- `--func <address>` - Function address
- `<output_file>` - Output binary file

**Sources:** [TOOLS.md:41-56]()

---

### Export Check (DLL Analysis)

```bash
python tools/exec_ida.py target.i64 --tool export_check.py
```

**Tool Arguments:** None required

**Purpose:** Identifies anomalous export functions in DLLs where small-byte exports appear in sequences, followed by large-byte exports (potential indicators of malicious behavior or code injection).

**Sources:** [TOOLS.md:58-66]()

---

## Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant exec_ida as exec_ida.py
    participant Config as config.json
    participant IDA as IDA Pro (idat64.exe)
    participant DB as .i64 Database
    participant Tool as Tool Script (optional)
    
    User->>exec_ida: Execute with arguments
    exec_ida->>Config: Read idat_path
    
    alt Mode: --code
        exec_ida->>exec_ida: Prepare code string
    else Mode: --file
        exec_ida->>exec_ida: Read script file
    else Mode: --tool
        exec_ida->>Tool: Load tool script
        Tool->>exec_ida: Return execution code
    end
    
    exec_ida->>IDA: Launch with prepared code
    IDA->>DB: Open database
    IDA->>IDA: Execute IDAPython code
    
    alt Tool modifies database
        IDA->>DB: Write changes
    end
    
    alt Tool generates files
        IDA->>IDA: Write output files
    end
    
    IDA->>exec_ida: Return execution results
    exec_ida->>User: Display output
```

**Diagram: exec_ida.py Execution Sequence**

**Sources:** [SKILL.md:44-48, 69-81]()

---

## Integration with Analysis Workflow

`exec_ida.py` operates within a two-phase analysis workflow:

```mermaid
graph TB
    subgraph "Phase 1: Initialization"
        Binary["Target Binary<br/>(EXE/DLL/SYS)"]
        InitTool["init_analysis.py"]
        DB["IDA Database<br/>(target.i64)"]
        BaseReports["Baseline Reports<br/>analysis.txt<br/>imports.txt<br/>strings.txt"]
    end
    
    subgraph "Phase 2: Deep Analysis (exec_ida.py)"
        ExecTool["exec_ida.py"]
        
        subgraph "Analysis Actions"
            Query["Query Information<br/>(--code mode)"]
            CustomAnalysis["Custom Analysis<br/>(--file mode)"]
            ToolAnalysis["Specialized Tools<br/>(--tool mode)"]
        end
        
        subgraph "Tools Available"
            REAI["REAI<br/>LLM Analysis"]
            FindCrypt["FindCrypt<br/>Crypto Detection"]
            mkYARA["mkYARA<br/>Rule Gen"]
            Dump["Dump<br/>Export"]
            ExportChk["Export Check<br/>DLL Analysis"]
        end
    end
    
    subgraph "Outputs"
        Enhanced["Enhanced Database<br/>(renamed functions, comments)"]
        ToolOutputs["Tool-Specific Outputs<br/>YARA rules, dumps, reports"]
    end
    
    Binary --> InitTool
    InitTool --> DB
    InitTool --> BaseReports
    
    DB --> ExecTool
    BaseReports -.->|"Informs analysis strategy"| ExecTool
    
    ExecTool --> Query
    ExecTool --> CustomAnalysis
    ExecTool --> ToolAnalysis
    
    ToolAnalysis --> REAI
    ToolAnalysis --> FindCrypt
    ToolAnalysis --> mkYARA
    ToolAnalysis --> Dump
    ToolAnalysis --> ExportChk
    
    Query --> Enhanced
    CustomAnalysis --> Enhanced
    REAI --> Enhanced
    FindCrypt --> ToolOutputs
    mkYARA --> ToolOutputs
    Dump --> ToolOutputs
    ExportChk --> ToolOutputs
```

**Diagram: exec_ida.py in Analysis Workflow Context**

**Sources:** [SKILL.md:12-26, 44-48]()

---

## Relationship to Other Components

### Complementary to init_analysis.py

| Aspect | init_analysis.py | exec_ida.py |
|--------|------------------|-------------|
| **Input** | Binary file (EXE/DLL/SYS) | IDA database (.i64) |
| **Purpose** | Create database, extract baseline info | Deep analysis, tool execution |
| **Output** | .i64 database + baseline reports | Enhanced database + tool outputs |
| **Execution Time** | First step, one-time per binary | Multiple executions, iterative |
| **Analysis Depth** | Broad, surface-level | Targeted, in-depth |

**Sources:** [SKILL.md:12-26, 44-48]()

---

### Integration with Analysis Methodologies

The analysis methodology documents guide when and how to use `exec_ida.py`:

```mermaid
graph LR
    subgraph "Methodology Documents"
        Malware["malware-analysis.md"]
        Vuln["vulnerability-analysis.md"]
        Protocol["protocol-reverse.md"]
        Algo["algorithm-recovery.md"]
        Deobf["deobfuscation.md"]
        Driver["driver-analysis.md"]
        Firmware["firmware-analysis.md"]
        Game["game-reverse.md"]
        Mobile["mobile-analysis.md"]
        Library["library-analysis.md"]
    end
    
    subgraph "exec_ida.py Usage Patterns"
        CodeQueries["Quick Queries<br/>(--code)"]
        CustomScripts["Domain Scripts<br/>(--file)"]
        SpecializedTools["Tool Selection<br/>(--tool)"]
    end
    
    Malware --> CodeQueries
    Malware --> SpecializedTools
    Vuln --> CodeQueries
    Vuln --> CustomScripts
    Protocol --> CustomScripts
    Algo --> SpecializedTools
    Deobf --> CustomScripts
    Driver --> CodeQueries
    Firmware --> CodeQueries
    Game --> CustomScripts
    Mobile --> CodeQueries
    Library --> SpecializedTools
```

**Diagram: Methodology Document Guidance for exec_ida.py Usage**

**Sources:** [SKILL.md:115-130]()

---

## IDAPython API Access

When executing code via `exec_ida.py`, the full IDAPython API is available. Common API usage patterns include:

### Function Analysis APIs

```python
# Iterate all functions
for ea in idautils.Functions():
    name = idc.get_func_name(ea)
    func = ida_funcs.get_func(ea)
    # Analysis logic...

# Decompile function
decompiled = ida_hexrays.decompile(ea)
print(str(decompiled))
```

### Cross-Reference Analysis

```python
# Find who calls this function
for xref in idautils.XrefsTo(ea):
    caller = xref.frm
    # Analysis logic...

# Find what this function calls
for xref in idautils.XrefsFrom(ea):
    callee = xref.to
    # Analysis logic...
```

### String Operations

```python
# Iterate all strings
for s in idautils.Strings():
    content = idc.get_strlit_contents(s.ea)
    # Analysis logic...
```

### Byte Operations

```python
# Read bytes from address
data = ida_bytes.get_bytes(ea, size)

# Patch bytes (if needed)
ida_bytes.patch_bytes(ea, new_data)
```

For complete API documentation, see [IDAPython API Reference](#5).

**Sources:** [SKILL.md:83-105]()

---

## Practical Usage Patterns

### Pattern 1: Exploratory Analysis

```bash
# Query entry point
python tools/exec_ida.py target.i64 --code "print(hex(idc.get_inf_attr(idc.INF_START_EA)))"

# List all functions
python tools/exec_ida.py target.i64 --code "for ea in idautils.Functions(): print(hex(ea), idc.get_func_name(ea))"

# Find function by name
python tools/exec_ida.py target.i64 --code "print(hex(idc.get_name_ea_simple('main')))"
```

### Pattern 2: Targeted Deep Analysis

```bash
# Step 1: Check if REAI analysis is feasible
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 check

# Step 2: If call chain < 40 functions, analyze with LLM
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze

# Step 3: Detect cryptographic routines
python tools/exec_ida.py target.i64 --tool findcrypt.py
```

### Pattern 3: Artifact Generation

```bash
# Generate YARA rule for suspicious function
python tools/exec_ida.py target.i64 --tool mkyara.py 0x401000 0x401500 auto malware.yar

# Dump decrypted payload
python tools/exec_ida.py target.i64 --tool dump.py 0x500000 0x10000 payload.bin
```

**Sources:** [SKILL.md:76-81](), [TOOLS.md:8-66]()

---

## Configuration Dependencies

`exec_ida.py` requires the `config.json` file to locate the IDA Pro installation:

```json
{
  "idat_path": "C:\\Program Files\\IDA Pro 8.4\\idat64.exe"
}
```

The `idat_path` must point to a valid IDA Pro executable (typically `idat64.exe` for 64-bit analysis).

For tool-specific configuration (e.g., REAI's LLM API settings), see the individual tool documentation pages [3.1](#3.1) through [3.5](#3.5).

**Sources:** [SKILL.md:1-4]()

---

## Output and Return Behavior

### Standard Output

All `print()` statements and IDAPython console output are displayed on the standard output stream. This includes:
- Direct output from `--code` or `--file` mode
- Tool execution logs and results
- IDA Pro warnings and messages

### Database Modifications

Tools may modify the IDA database:
- **REAI**: Renames functions, adds comments
- **Other tools**: Typically read-only

Database changes are automatically saved by IDA Pro upon successful execution.

### File Generation

Tools may generate output files in the working directory or specified paths:
- **mkYARA**: `.yar` rule files
- **Dump**: `.bin` binary dumps
- **FindCrypt**: Console output (no files)
- **Export Check**: Console output (no files)

**Sources:** [SKILL.md:107-113](), [TOOLS.md:1-67]()

---

## Error Handling

### Common Error Scenarios

| Error Type | Cause | Solution |
|-----------|-------|----------|
| Database not found | Invalid .i64 path | Verify file path and run `init_analysis.py` first |
| IDA Pro not found | Missing/invalid `config.json` | Update `idat_path` in `config.json` |
| Tool script error | Invalid tool arguments | Check tool documentation and argument syntax |
| IDAPython syntax error | Invalid code in `--code` mode | Validate Python syntax |
| Call chain too large | REAI analyze on >40 functions | Use `check` mode first, consider smaller scope |

### REAI-Specific Error Handling

REAI provides a `--skip-error` flag to continue analysis even when encountering problematic functions:

```bash
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze --skip-error
```

This is useful when dealing with obfuscated or malformed code that may cause decompilation failures.

**Sources:** [TOOLS.md:6-15]()

---

## Best Practices

### 1. Pre-Analysis Verification

Always run `init_analysis.py` before using `exec_ida.py`:

```bash
# First: Initialize
python tools/init_analysis.py target.exe

# Then: Deep analysis
python tools/exec_ida.py target.i64 --tool findcrypt.py
```

### 2. REAI Call Chain Check

For REAI analysis, always check the call chain size before running `analyze`:

```bash
# REQUIRED: Check first
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 check

# If < 40 functions, proceed
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze
```

### 3. Iterative Analysis Workflow

Use `exec_ida.py` iteratively based on findings:

1. Review baseline reports from `init_analysis.py`
2. Use `--code` mode for quick exploration
3. Identify key functions requiring deep analysis
4. Apply appropriate tools (`--tool` mode)
5. Generate artifacts (YARA rules, dumps) as needed

### 4. String Analysis Strategy

**Never** directly read `strings_use_subagent_to_analyse.txt` (thousands of lines, excessive tokens). Instead:

- Use grep for targeted string searches
- Use `--code` mode with IDAPython string queries
- Leverage cross-references to find string usage

```bash
# Good: Targeted string search
python tools/exec_ida.py target.i64 --code "
for s in idautils.Strings():
    if 'http' in str(s):
        print(hex(s.ea), str(s))
"
```

**Sources:** [SKILL.md:50-62]()

---

## Limitations

1. **Requires Pre-Existing Database**: Cannot operate on raw binaries (use `init_analysis.py` first)
2. **Static Analysis Only**: No debugging or dynamic execution capabilities
3. **Single Database per Execution**: Processes one .i64 file per invocation
4. **Tool Argument Validation**: Limited validation of tool-specific arguments (syntax errors may not be caught until execution)
5. **REAI Call Chain Limit**: Analysis of functions with >40 callees is not recommended (see TOOLS.md)

**Sources:** [SKILL.md:8-10](), [TOOLS.md:6]()

---

## Related Documentation

- [2.1 - init_analysis.py](#2.1) - Database initialization and baseline extraction
- [3.1 - REAI](#3.1) - AI-powered function analysis tool
- [3.2 - FindCrypt](#3.2) - Cryptographic algorithm detection
- [3.3 - mkYARA](#3.3) - YARA rule generation
- [3.4 - Dump](#3.4) - Memory and code dumping
- [3.5 - Export Check](#3.5) - DLL export anomaly detection
- [5 - IDAPython API Reference](#5) - Complete IDAPython API documentation
- [4 - Analysis Methodologies](#4) - Domain-specific analysis guides

**Sources:** [SKILL.md:131-136]()

---

# Page: Integrated Analysis Tools

# Integrated Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_EN.md](README_EN.md)
- [TOOLS.md](TOOLS.md)

</details>



## Purpose and Scope

This document provides an overview of the five specialized analysis tools integrated into IDA-Skill. These tools extend IDA Pro's capabilities with focused analysis functions that can be invoked by AI Agents or users through the `exec_ida.py` execution framework.

For information about initializing IDA databases, see [init_analysis.py](#2.1). For details on executing these tools, see [exec_ida.py](#2.2). For comprehensive documentation of individual tools, see their respective subsections: [REAI](#3.1), [FindCrypt](#3.2), [mkYARA](#3.3), [Dump](#3.4), and [Export Check](#3.5).

Sources: [README_EN.md:50-108](), [TOOLS.md:1-67]()

---

## Tool Invocation Architecture

The integrated tools operate as IDAPython scripts executed within the IDA Pro environment. All tools are invoked through the `exec_ida.py` entry point, which loads the IDA database and executes the specified tool script with provided arguments.

```mermaid
graph TB
    subgraph "Execution Layer"
        ExecIDA["exec_ida.py<br/>Entry Point"]
    end
    
    subgraph "Tool Scripts (tools/)"
        REAI["reai.py<br/>LLM Analysis"]
        FindCrypt["findcrypt.py<br/>Crypto Detection"]
        MkYARA["mkyara.py<br/>YARA Generation"]
        Dump["dump.py<br/>Memory Export"]
        ExportCheck["export_check.py<br/>Export Analysis"]
    end
    
    subgraph "IDA Pro Environment"
        IDB[("IDA Database<br/>.i64 file")]
        IDAPython["IDAPython API<br/>ida_funcs, ida_bytes,<br/>ida_hexrays, etc."]
    end
    
    subgraph "External Dependencies"
        LLMAPI["LLM API Service<br/>OpenAI/Azure/DeepSeek"]
    end
    
    subgraph "Tool Outputs"
        Enhanced["Enhanced Database<br/>Comments/Names"]
        CryptoList["Crypto Constants<br/>Algorithm List"]
        YARARules["YARA Rules<br/>.yar files"]
        BinDumps["Binary Dumps<br/>.bin files"]
        ExportReport["Export Analysis<br/>Size Reports"]
    end
    
    ExecIDA --> REAI
    ExecIDA --> FindCrypt
    ExecIDA --> MkYARA
    ExecIDA --> Dump
    ExecIDA --> ExportCheck
    
    REAI --> IDAPython
    FindCrypt --> IDAPython
    MkYARA --> IDAPython
    Dump --> IDAPython
    ExportCheck --> IDAPython
    
    IDAPython --> IDB
    
    REAI --> LLMAPI
    
    REAI --> Enhanced
    FindCrypt --> CryptoList
    MkYARA --> YARARules
    Dump --> BinDumps
    ExportCheck --> ExportReport
```

**Tool Invocation Pattern**

All tools follow the standardized invocation pattern:
```bash
python tools/exec_ida.py <database.i64> --tool <tool_name> [tool_arguments]
```

Sources: [README_EN.md:50-108](), [TOOLS.md:1-67]()

---

## Tool Overview and Capabilities

The following table summarizes the five integrated analysis tools, their primary functions, and typical use cases:

| Tool | Primary Function | Key Capabilities | Typical Use Cases | External Dependencies |
|------|------------------|------------------|-------------------|----------------------|
| **REAI** | LLM-based semantic analysis | • Automatic function renaming<br/>• Recursive call chain analysis<br/>• Comment generation<br/>• Topology visualization | • Understanding complex algorithms<br/>• Analyzing obfuscated code<br/>• Identifying C2 communication logic<br/>• Mapping data flow | LLM API service |
| **FindCrypt** | Cryptographic algorithm detection | • Constant pattern matching<br/>• Algorithm identification (AES, DES, RC4, etc.)<br/>• Hash function detection (MD5, SHA1, SHA256)<br/>• Encoding detection (Base64, CRC32) | • Identifying encryption routines<br/>• Detecting hash implementations<br/>• Locating encoding functions<br/>• Cryptanalysis preparation | None |
| **mkYARA** | Signature generation | • Code pattern extraction<br/>• YARA rule generation<br/>• Multiple matching modes (strict/normal/loose)<br/>• Wildcard insertion | • Creating malware signatures<br/>• Building detection rules<br/>• Threat hunting<br/>• Family clustering | None |
| **Dump** | Memory/code extraction | • Address range export<br/>• Segment export<br/>• Function body export<br/>• Multiple format support (raw, hex, c_array, python) | • Extracting shellcode<br/>• Exporting configuration data<br/>• External tool analysis<br/>• Backup/documentation | None |
| **Export Check** | DLL export analysis | • Export function size analysis<br/>• Anomaly detection<br/>• Size pattern identification | • Detecting export forwarding<br/>• Identifying hooking mechanisms<br/>• Finding abnormal DLL behavior | None |

Sources: [README_EN.md:54-108](), [TOOLS.md:3-66]()

---

## Detailed Tool Descriptions

### REAI - AI Function Analysis

**Script Location**: `tools/reai.py`

REAI leverages Large Language Models to provide semantic understanding of binary code. It analyzes function logic by examining decompiled code and recursively processes call chains to build comprehensive understanding of code behavior.

**Configuration Requirements**: 
- `API_KEY`: LLM service authentication key [tools/reai.py:66]()
- `API_URL`: API endpoint supporting OpenAI-compatible interface [tools/reai.py:67]()
- `MODEL`: Model identifier (e.g., "gpt-4", "deepseek-chat") [tools/reai.py:68]()

**Operating Modes**:
- `check`: Analyzes call chain depth without modifications [TOOLS.md:9]()
- `analyze`: Performs semantic analysis and renames functions/adds comments [TOOLS.md:12]()
- `topology`: Generates call graph visualization [TOOLS.md:18]()

**Output**: Modified IDA database with renamed functions (`AI_` prefix) and inline comments explaining sub-function purposes [README_EN.md:60-61]()

**Limitation**: Call chains exceeding 40 functions should not use `analyze` mode due to LLM token limitations [TOOLS.md:6-7]()

For detailed documentation, see [REAI - AI Function Analysis](#3.1).

Sources: [README_EN.md:54-70](), [TOOLS.md:3-19]()

---

### FindCrypt - Cryptographic Detection

**Script Location**: `tools/findcrypt.py`

FindCrypt identifies cryptographic implementations by scanning for known constant patterns used in standard algorithms. It searches the binary's data sections for signature byte sequences associated with specific cryptographic primitives.

**Supported Algorithms**:
- **Symmetric Ciphers**: AES, DES, RC4, Blowfish, TEA [README_EN.md:78]()
- **Hash Functions**: MD5, SHA1, SHA256 [README_EN.md:79]()
- **Encodings**: Base64, CRC32 [README_EN.md:80]()

**Invocation**:
```bash
python tools/exec_ida.py target.i64 --tool findcrypt.py
```

**Output**: List of identified cryptographic constants with addresses and algorithm names [TOOLS.md:28]()

For detailed documentation, see [FindCrypt - Cryptographic Detection](#3.2).

Sources: [README_EN.md:73-80](), [TOOLS.md:23-29]()

---

### mkYARA - YARA Rule Generation

**Script Location**: `tools/mkyara.py`

mkYARA generates YARA detection rules from specified code ranges. It extracts instruction byte patterns and creates rules with configurable wildcard insertion to balance detection accuracy and resilience to code modifications.

**Matching Modes**:
- **auto**: Automatic mode selection [TOOLS.md:38]()
- **strict**: Minimal wildcards, high precision
- **normal**: Balanced wildcards for operational use
- **loose**: Maximum wildcards for variant detection

**Invocation**:
```bash
python tools/exec_ida.py target.i64 --tool mkyara.py <start_addr> <end_addr> <mode> <output.yar>
```

**Output**: YARA rule file (`.yar`) containing hex pattern signatures [README_EN.md:91]()

For detailed documentation, see [mkYARA - YARA Rule Generation](#3.3).

Sources: [README_EN.md:84-92](), [TOOLS.md:33-39]()

---

### Dump - Memory Export

**Script Location**: `tools/dump.py`

Dump extracts binary data from the IDA database for external analysis or documentation. It supports exporting arbitrary address ranges, entire segments, or individual function bodies in multiple formats.

**Export Modes**:
- **Address range**: `--tool dump.py <addr> <size> <output>` [TOOLS.md:49]()
- **Segment**: `--tool dump.py --seg <segment_name> <output>` [TOOLS.md:52]()
- **Function**: `--tool dump.py --func <func_addr> <output>` [TOOLS.md:55]()

**Supported Formats**:
- `raw`: Binary data [README_EN.md:99]()
- `hex`: Hexadecimal text
- `c_array`: C language byte array
- `python`: Python bytes literal

**Output**: File containing exported data in specified format [TOOLS.md:45-56]()

For detailed documentation, see [Dump - Memory Export](#3.4).

Sources: [README_EN.md:95-99](), [TOOLS.md:43-56]()

---

### Export Check - DLL Analysis

**Script Location**: `tools/export_check.py`

Export Check analyzes DLL export tables to identify anomalous patterns. It calculates function sizes and detects sequences where small exports are followed by large exports, which may indicate export forwarding, API hooking, or other abnormal behavior.

**Detection Pattern**: Identifies sequences where small-byte export functions are followed by large-byte export functions, requiring focused analysis [TOOLS.md:62]()

**Invocation**:
```bash
python tools/exec_ida.py target.i64 --tool export_check.py
```

**Output**: Report listing export function sizes and flagging anomalous patterns [README_EN.md:107]()

For detailed documentation, see [Export Check - DLL Analysis](#3.5).

Sources: [README_EN.md:103-107](), [TOOLS.md:60-66]()

---

## Tool Selection Decision Tree

The following diagram illustrates how to select appropriate tools based on analysis objectives:

```mermaid
graph TD
    Start["Analysis Task"] --> Question1{"Need to understand<br/>function semantics?"}
    
    Question1 -->|Yes| CheckChain{"Call chain<br/>depth < 40?"}
    CheckChain -->|Yes| UseREAI["Use REAI<br/>tools/reai.py<br/>analyze mode"]
    CheckChain -->|No| UseREAITopo["Use REAI<br/>tools/reai.py<br/>check/topology modes"]
    CheckChain -->|Unknown| UseREAICheck["Use REAI<br/>tools/reai.py<br/>check mode first"]
    
    Question1 -->|No| Question2{"Looking for<br/>cryptographic code?"}
    
    Question2 -->|Yes| UseFindCrypt["Use FindCrypt<br/>tools/findcrypt.py"]
    
    Question2 -->|No| Question3{"Need to create<br/>detection signatures?"}
    
    Question3 -->|Yes| UseMkYARA["Use mkYARA<br/>tools/mkyara.py"]
    
    Question3 -->|No| Question4{"Need to export<br/>binary data?"}
    
    Question4 -->|Yes| UseDump["Use Dump<br/>tools/dump.py"]
    
    Question4 -->|No| Question5{"Analyzing DLL<br/>exports?"}
    
    Question5 -->|Yes| UseExportCheck["Use Export Check<br/>tools/export_check.py"]
    
    Question5 -->|No| End["Use standard<br/>IDA analysis or<br/>combine multiple tools"]
```

**Tool Combination Strategies**:
- **Malware Analysis Workflow**: FindCrypt → REAI → mkYARA
- **Vulnerability Research**: REAI → Dump (for proof-of-concept)
- **DLL Investigation**: Export Check → REAI (on suspicious exports)
- **Algorithm Recovery**: FindCrypt → REAI → Dump (for reimplementation)

Sources: [README_EN.md:10-14](), [TOOLS.md:1-67]()

---

## Dependency and Configuration Matrix

```mermaid
graph LR
    subgraph "Configuration Files"
        ConfigJSON["config.json<br/>idat_path"]
        REAIConfig["tools/reai.py<br/>API_KEY, API_URL, MODEL"]
    end
    
    subgraph "External Systems"
        IDAPath["IDA Pro Installation<br/>idat64.exe"]
        LLMService["LLM API Service"]
    end
    
    subgraph "Tools by Dependency Type"
        subgraph "IDA-Only Tools"
            FC["FindCrypt"]
            MY["mkYARA"]
            DMP["Dump"]
            EC["Export Check"]
        end
        
        subgraph "IDA + LLM Tools"
            REAI["REAI"]
        end
    end
    
    ConfigJSON -.->|"required by all"| IDAPath
    REAIConfig -.->|"required by REAI only"| LLMService
    
    IDAPath -->|"mandatory"| FC
    IDAPath -->|"mandatory"| MY
    IDAPath -->|"mandatory"| DMP
    IDAPath -->|"mandatory"| EC
    IDAPath -->|"mandatory"| REAI
    
    LLMService -->|"optional"| REAI
```

**Dependency Summary**:

| Tool | Requires IDA Pro | Requires LLM API | Configuration File | Can Run Offline |
|------|------------------|------------------|-------------------|-----------------|
| **REAI** | Yes | Yes | `tools/reai.py` | No |
| **FindCrypt** | Yes | No | None | Yes |
| **mkYARA** | Yes | No | None | Yes |
| **Dump** | Yes | No | None | Yes |
| **Export Check** | Yes | No | None | Yes |

**Configuration Requirements**:
- **Universal**: `config.json` with valid `idat_path` pointing to `idat64.exe` [README_EN.md:26-32]()
- **REAI-Specific**: `API_KEY`, `API_URL`, and `MODEL` variables in `tools/reai.py` [README_EN.md:64-69]()

Sources: [README_EN.md:24-32](), [README_EN.md:64-69]()

---

## Common Tool Usage Patterns

### Pattern 1: Initial Reconnaissance
```bash
# Step 1: Initialize database (see init_analysis.py documentation)
python tools/init_analysis.py malware.exe

# Step 2: Detect cryptographic algorithms
python tools/exec_ida.py malware.i64 --tool findcrypt.py

# Step 3: Check export anomalies (if DLL)
python tools/exec_ida.py malware.i64 --tool export_check.py
```

### Pattern 2: Deep Semantic Analysis
```bash
# Step 1: Check function call chain depth
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 check

# Step 2: If depth acceptable, analyze function
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze

# Step 3: Generate call topology for documentation
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 topology
```

### Pattern 3: Signature Development
```bash
# Step 1: Identify malicious function with REAI
python tools/exec_ida.py sample.i64 --tool reai.py 0x403000 analyze

# Step 2: Generate YARA rule from function range
python tools/exec_ida.py sample.i64 --tool mkyara.py 0x403000 0x403500 auto malware.yar

# Step 3: Export function for external validation
python tools/exec_ida.py sample.i64 --tool dump.py --func 0x403000 malicious_func.bin
```

### Pattern 4: Algorithm Extraction
```bash
# Step 1: Locate crypto constants
python tools/exec_ida.py target.i64 --tool findcrypt.py

# Step 2: Analyze encryption function logic
python tools/exec_ida.py target.i64 --tool reai.py 0x405000 analyze

# Step 3: Export implementation for reimplementation
python tools/exec_ida.py target.i64 --tool dump.py --func 0x405000 crypto_impl.bin
```

Sources: [TOOLS.md:3-66](), [README_EN.md:40-46]()

---

## Tool Output Integration

The tools produce complementary outputs that can be combined for comprehensive analysis:

```mermaid
graph TB
    subgraph "Input"
        IDB[("IDA Database<br/>.i64 file")]
    end
    
    subgraph "Tool Execution"
        REAI["REAI"]
        FC["FindCrypt"]
        MY["mkYARA"]
        DMP["Dump"]
        EC["Export Check"]
    end
    
    subgraph "Output Categories"
        subgraph "Enhanced Understanding"
            DBMod["Modified Database<br/>• Renamed functions<br/>• Added comments<br/>• Function descriptions"]
            Topo["Call Topology<br/>• Visual call graphs<br/>• Function relationships"]
        end
        
        subgraph "Detection Artifacts"
            CryptoList["Crypto Identifications<br/>• Algorithm names<br/>• Constant addresses<br/>• Implementation locations"]
            YARARules["YARA Rules<br/>• Hex patterns<br/>• Detection logic<br/>• Metadata"]
        end
        
        subgraph "Extracted Data"
            Bins["Binary Dumps<br/>• Raw code/data<br/>• Function bodies<br/>• Memory regions"]
            Reports["Analysis Reports<br/>• Export sizes<br/>• Anomaly flags<br/>• Size patterns"]
        end
    end
    
    IDB --> REAI
    IDB --> FC
    IDB --> MY
    IDB --> DMP
    IDB --> EC
    
    REAI --> DBMod
    REAI --> Topo
    
    FC --> CryptoList
    
    MY --> YARARules
    
    DMP --> Bins
    
    EC --> Reports
```

**Output Type Summary**:

1. **In-Database Modifications** (REAI only)
   - Function names updated with `AI_` prefix
   - Comments inserted at call sites
   - Enhanced navigation through renamed symbols

2. **Standalone Analysis Files**
   - Cryptographic algorithm lists from FindCrypt
   - YARA rule files from mkYARA
   - Export analysis reports from Export Check

3. **Binary Artifacts**
   - Memory dumps in various formats from Dump
   - Extractable for external tools or documentation

4. **Visualization Data**
   - Call topology graphs from REAI
   - Function relationship mappings

Sources: [README_EN.md:54-108](), [TOOLS.md:1-67]()

---

## Performance and Limitations

### REAI
- **Limitation**: Call chain depth should not exceed 40 functions in `analyze` mode [TOOLS.md:6]()
- **Mitigation**: Use `check` mode first to assess feasibility [TOOLS.md:9]()
- **Error Handling**: `--skip-error` flag continues analysis past decompilation failures [TOOLS.md:15]()

### FindCrypt
- **Scope**: Detects only known algorithm constants; custom implementations may be missed
- **False Positives**: Random data may occasionally match constant patterns
- **Coverage**: Limited to algorithms with distinctive constant patterns

### mkYARA
- **Balance**: Strict rules may miss variants; loose rules may produce false positives [README_EN.md:89]()
- **Selection**: `auto` mode provides reasonable defaults for most use cases [TOOLS.md:38]()

### Dump
- **Size**: Large exports may consume significant disk space
- **Format**: Choose appropriate format based on intended use (raw for binary tools, c_array for code integration)

### Export Check
- **Applicability**: Only useful for DLL/EXE files with export tables
- **Context**: Size anomalies require manual investigation to determine significance [TOOLS.md:62]()

Sources: [TOOLS.md:6-15](), [README_EN.md:89-92]()

---

## Integration with AI Agents

AI Agents automatically select and invoke these tools based on analysis requirements. The agent decision process follows this pattern:

1. **Read Documentation**: Agent consults `SKILL.md` and methodology guides [README_EN.md:113]()
2. **Initialize Analysis**: Agent runs `init_analysis.py` to create database and extract baseline data [README_EN.md:41]()
3. **Tool Selection**: Agent chooses tools based on:
   - Identified patterns in initial data (e.g., strings suggesting crypto → FindCrypt)
   - Analysis objectives (e.g., understanding behavior → REAI)
   - Target characteristics (e.g., DLL → Export Check)
4. **Tool Invocation**: Agent constructs appropriate `exec_ida.py` commands [README_EN.md:43-45]()
5. **Result Synthesis**: Agent combines tool outputs into comprehensive report [README_EN.md:46]()

**Agent Benefits**:
- No IDAPython knowledge required [README_EN.md:113]()
- Automatic tool orchestration
- Natural language interface to technical capabilities
- Context-aware tool selection

Sources: [README_EN.md:40-46](), [README_EN.md:111-113]()

---

## Next Steps

For detailed documentation of individual tools, including command-line syntax, configuration options, and output formats, refer to their dedicated pages:

- [REAI - AI Function Analysis](#3.1)
- [FindCrypt - Cryptographic Detection](#3.2)
- [mkYARA - YARA Rule Generation](#3.3)
- [Dump - Memory Export](#3.4)
- [Export Check - DLL Analysis](#3.5)

For information about IDAPython APIs used by these tools, see [IDAPython API Reference](#5).

For guidance on applying these tools to specific analysis scenarios, see [Analysis Methodologies](#4).

Sources: [README_EN.md:1-131](), [TOOLS.md:1-67]()

---

# Page: REAI - AI Function Analysis

# REAI - AI Function Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_EN.md](README_EN.md)
- [SKILL.md](SKILL.md)
- [TOOLS.md](TOOLS.md)

</details>



REAI is an LLM-based semantic analysis tool that automatically understands function purposes, renames functions with descriptive names, and recursively analyzes call chains. It integrates Large Language Models with IDA Pro's reverse engineering capabilities to provide human-like understanding of binary code functionality.

**Purpose**: Enable AI-assisted semantic analysis of binary functions through LLM integration, automatically identifying function purposes, renaming functions, and adding explanatory comments throughout the call chain.

**Scope**: This page covers REAI's configuration, architecture, usage modes (`check`, `analyze`, `topology`), and integration with the IDA-Skill system. For general IDAPython script execution, see [exec_ida.py](#2.2). For other analysis tools, see [Integrated Analysis Tools](#3).

Sources: [SKILL.md:108-109](), [README_EN.md:54-70](), [TOOLS.md:3-19]()

---

## Overview

REAI (Reverse Engineering AI) distinguishes itself from other IDA-Skill tools through its **bidirectional database interaction** and **external LLM dependency**. While tools like FindCrypt and mkYARA perform pattern-based analysis locally, REAI sends decompiled code to an LLM for semantic understanding and writes the results back to the IDA database.

### Key Capabilities

| Capability | Description | Example |
|------------|-------------|---------|
| **Function Purpose Identification** | Analyzes decompiled code to determine function intent | Identifies `sub_401000` as decryption routine |
| **Automatic Renaming** | Renames functions with descriptive names | `sub_401000` → `AI_decrypt_config` |
| **Call Chain Analysis** | Recursively analyzes called functions | Traces decryption → config parsing → C2 connection |
| **Inline Commentary** | Adds comments at call sites explaining sub-functions | Annotates `call sub_402000` with "// connects to C2 server" |
| **Topology Visualization** | Displays call relationship graphs | Maps function dependencies |

Sources: [README_EN.md:59-61](), [TOOLS.md:5]()

---

## Configuration

REAI requires LLM API configuration before use. Unlike other tools that only require IDA Pro, REAI depends on external LLM services for semantic analysis.

### Configuration Location

Edit the configuration variables at the top of `tools/reai.py`:

```python
API_KEY = "sk-..."           # Your API key
API_URL = "https://..."      # API endpoint
MODEL = "gpt-4"              # Model name
```

### Configuration Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `API_KEY` | Authentication key for LLM service | `"sk-proj-abc123..."` |
| `API_URL` | API endpoint URL | `"https://api.openai.com/v1"` |
| `MODEL` | Model identifier | `"gpt-4"`, `"gpt-4o"`, `"deepseek-coder"` |

### Supported LLM Providers

REAI supports multiple LLM providers through OpenAI-compatible API interfaces:

- **OpenAI** - GPT-4, GPT-4o, GPT-3.5-turbo
- **Azure OpenAI** - Azure-hosted OpenAI models
- **DeepSeek** - DeepSeek-coder and other models
- **Local Models** - Any OpenAI-compatible local deployment (e.g., llama.cpp, vLLM)

Sources: [README_EN.md:64-69](), [TOOLS.md:3-5]()

---

## Architecture

### System Integration

REAI integrates into the IDA-Skill ecosystem as a specialized tool invoked through `exec_ida.py`. The following diagram shows how REAI fits into the broader analysis pipeline:

```mermaid
graph TB
    subgraph "User/Agent Layer"
        User["AI Agent/Security Analyst"]
    end
    
    subgraph "Entry Point"
        ExecIDA["exec_ida.py"]
    end
    
    subgraph "IDA Pro Environment"
        IDA["IDA Pro idat64.exe"]
        DB[("IDA Database (.i64)")]
        IDAPython["IDAPython Interpreter"]
    end
    
    subgraph "REAI Components"
        REAIScript["tools/reai.py"]
        CheckMode["check mode"]
        AnalyzeMode["analyze mode"]
        TopologyMode["topology mode"]
    end
    
    subgraph "External Services"
        LLM["LLM API<br/>(OpenAI/Azure/DeepSeek)"]
    end
    
    subgraph "Output"
        ModifiedDB[("Modified .i64<br/>Renamed Functions<br/>Added Comments")]
        TopologyOutput["Call Chain Visualization"]
    end
    
    User -->|"invoke with address"| ExecIDA
    ExecIDA -->|"launch with --tool reai.py"| IDA
    IDA -->|"load"| DB
    IDA -->|"execute"| IDAPython
    IDAPython -->|"run"| REAIScript
    
    REAIScript -->|"select mode"| CheckMode
    REAIScript -->|"select mode"| AnalyzeMode
    REAIScript -->|"select mode"| TopologyMode
    
    CheckMode -->|"scan call chain"| DB
    AnalyzeMode -->|"read decompiled code"| DB
    AnalyzeMode -->|"send code"| LLM
    LLM -->|"return analysis"| AnalyzeMode
    AnalyzeMode -->|"write names/comments"| ModifiedDB
    TopologyMode -->|"read call graph"| DB
    TopologyMode -->|"generate"| TopologyOutput
    
    CheckMode -.->|"validate before analyze"| User
    TopologyOutput -.->|"visualize"| User
```

**Diagram: REAI System Integration and Data Flow**

This diagram illustrates REAI's unique position as the only tool with bidirectional database access and external API dependency.

Sources: [SKILL.md:108-109](), [README_EN.md:54-70](), Architecture diagrams from context

### Data Flow

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant ExecIDA as "exec_ida.py"
    participant IDA as "IDA Pro"
    participant REAI as "reai.py"
    participant DB as ".i64 Database"
    participant Hexrays as "ida_hexrays"
    participant LLM as "LLM API"
    
    Agent->>ExecIDA: Execute with target function address
    ExecIDA->>IDA: Launch idat64.exe with .i64
    IDA->>REAI: Load and execute script
    
    alt Check Mode
        REAI->>DB: Enumerate call chain
        REAI->>DB: Count total functions
        DB-->>REAI: Return function count
        REAI-->>Agent: Report: "Call chain: N functions"
    else Analyze Mode
        REAI->>DB: Get function at address
        REAI->>Hexrays: decompile(function_ea)
        Hexrays-->>REAI: Return pseudo-code
        REAI->>LLM: Send: "Analyze this function: <code>"
        LLM-->>REAI: Return: "Purpose: decrypt config"
        REAI->>DB: set_name(ea, "AI_decrypt_config")
        REAI->>DB: set_cmt(ea, "AI analysis: ...")
        
        loop For each called function
            REAI->>REAI: Recursively analyze sub-function
            REAI->>DB: Add comment at call site
        end
        
        REAI-->>Agent: Report: "Analysis complete"
    else Topology Mode
        REAI->>DB: Build call graph
        REAI->>REAI: Generate visualization
        REAI-->>Agent: Output: Call chain diagram
    end
```

**Diagram: REAI Execution Sequence**

Sources: [TOOLS.md:7-19](), [SKILL.md:92]()

---

## Usage Modes

REAI provides three distinct operational modes, each serving a different analysis purpose.

### Mode 1: `check` - Call Chain Validation

**Purpose**: Validate the size of the call chain before performing expensive LLM analysis.

**Syntax**:
```bash
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 check
```

**Behavior**:
- Recursively scans the target function's call chain
- Counts total number of functions that would be analyzed
- Does **not** invoke the LLM
- Does **not** modify the database

**Output Example**:
```
Analyzing call chain for function at 0x401000...
Total functions in call chain: 15
Safe to proceed with analyze mode.
```

**Best Practice**: Always run `check` before `analyze` to avoid excessive LLM API costs and timeouts when dealing with large call chains.

| Call Chain Size | Recommendation |
|-----------------|----------------|
| < 10 functions | Safe to analyze |
| 10-40 functions | Proceed with caution, monitor costs |
| > 40 functions | **DO NOT USE** `analyze` mode - use targeted analysis instead |

Sources: [TOOLS.md:6-9]()

---

### Mode 2: `analyze` - LLM-Based Semantic Analysis

**Purpose**: Perform deep semantic analysis of a function and its entire call chain, automatically renaming functions and adding comments.

**Syntax**:
```bash
# Standard analysis
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze

# Analysis with error handling
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze --skip-error
```

**Workflow**:

```mermaid
graph TD
    Start["analyze mode invoked<br/>with function address"] --> GetFunc["Get function at address"]
    GetFunc --> Decompile["ida_hexrays.decompile(ea)"]
    Decompile --> ExtractCode["Extract pseudo-code"]
    ExtractCode --> SendLLM["Send to LLM:<br/>Analyze this function"]
    SendLLM --> ReceiveAnalysis["Receive analysis:<br/>function purpose, behavior"]
    ReceiveAnalysis --> Rename["idc.set_name(ea, 'AI_<purpose>')"]
    Rename --> Comment["idc.set_cmt(ea, analysis_result)"]
    Comment --> GetCallees["idautils.XrefsFrom(ea)<br/>Get called functions"]
    GetCallees --> HasCallees{Has<br/>callees?}
    
    HasCallees -->|Yes| RecurseLoop["For each called function"]
    RecurseLoop --> Recurse["Recursively analyze sub-function"]
    Recurse --> AddCallComment["Add comment at call site:<br/>Explain sub-function purpose"]
    AddCallComment --> RecurseLoop
    
    HasCallees -->|No| Complete["Analysis complete"]
    RecurseLoop -->|All processed| Complete
    
    Decompile -.->|Error| ErrorCheck{skip-error<br/>flag?}
    ErrorCheck -->|Yes| Skip["Log error, continue"]
    ErrorCheck -->|No| Abort["Abort analysis"]
    Skip --> Complete
```

**Diagram: analyze Mode Workflow**

**Database Modifications**:
- **Function Names**: Renames functions using prefix `AI_<descriptive_name>`
- **Function Comments**: Adds detailed analysis as function header comments
- **Call Site Comments**: Adds inline comments explaining what called functions do

**Example Transformation**:

Before `analyze`:
```c
int __cdecl sub_401000(char *a1)
{
  return sub_401200(sub_401100(a1), 16);
}
```

After `analyze`:
```c
// AI Analysis: This function decrypts configuration data using XOR algorithm
int __cdecl AI_decrypt_config(char *encrypted_data)
{
  // AI: Performs base64 decoding
  return AI_xor_decrypt(AI_base64_decode(encrypted_data), 16);
}
```

**Flags**:
- `--skip-error`: Continue analysis even if decompilation fails for some functions

Sources: [TOOLS.md:11-15](), [README_EN.md:59-61]()

---

### Mode 3: `topology` - Call Graph Visualization

**Purpose**: Generate a visualization of the function call hierarchy without performing LLM analysis.

**Syntax**:
```bash
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 topology
```

**Behavior**:
- Recursively traces function calls starting from the specified address
- Builds a call graph structure
- Outputs a textual or graphical representation
- Does **not** invoke the LLM
- Does **not** modify the database

**Output Example**:
```
Function Call Topology for 0x401000:

sub_401000
├── sub_401100 (called at 0x401010)
│   ├── sub_401150 (called at 0x401110)
│   └── sub_401180 (called at 0x401120)
├── sub_401200 (called at 0x401018)
│   └── sub_401250 (called at 0x401210)
└── sub_401300 (called at 0x401020)

Total functions: 7
```

**Use Cases**:
- Understanding function relationships before analysis
- Documenting analysis results
- Identifying entry points for targeted analysis

Sources: [TOOLS.md:18-19]()

---

## Integration with exec_ida.py

REAI is invoked through the `exec_ida.py` tool executor, which handles IDA Pro initialization and script parameter passing.

### Command Structure

```
python tools/exec_ida.py <database> --tool reai.py <address> <mode> [options]
```

### Parameter Mapping

| Position | Parameter | Description | Example |
|----------|-----------|-------------|---------|
| 1 | `<database>` | Path to IDA database | `target.i64` |
| 2 | `--tool reai.py` | Specifies REAI tool | Fixed value |
| 3 | `<address>` | Target function address | `0x401000` |
| 4 | `<mode>` | Operation mode | `check`, `analyze`, `topology` |
| 5 | `[options]` | Mode-specific flags | `--skip-error` |

### Integration Flow

```mermaid
graph LR
    Command["Command Line"] --> ExecIDA["exec_ida.py"]
    ExecIDA --> ParseArgs["Parse arguments"]
    ParseArgs --> ReadConfig["Read config.json"]
    ReadConfig --> LaunchIDA["Launch idat64.exe"]
    LaunchIDA --> LoadDB["Load .i64 database"]
    LoadDB --> ExecuteScript["Execute reai.py in<br/>IDAPython context"]
    ExecuteScript --> ParseScriptArgs["reai.py parses<br/>address, mode, options"]
    ParseScriptArgs --> ExecuteMode["Execute selected mode"]
    ExecuteMode --> ExitIDA["IDA exits, return results"]
```

**Diagram: exec_ida.py Integration with REAI**

Sources: [SKILL.md:76-81](), [TOOLS.md:7-19]()

---

## Database Modifications

REAI makes persistent changes to the IDA database through the following IDAPython API calls:

### Function Renaming

```python
idc.set_name(function_ea, "AI_<descriptive_name>")
```

**Example**:
- Address: `0x401000`
- Original name: `sub_401000`
- New name: `AI_decrypt_config`

### Function Comments

```python
idc.set_func_cmt(function_ea, "AI Analysis: <detailed_description>", repeatable=False)
```

**Example**:
```
AI Analysis: This function decrypts the embedded configuration block using a
custom XOR algorithm with a 16-byte key derived from the binary's timestamp.
Returns pointer to decrypted config structure.
```

### Call Site Comments

```python
idc.set_cmt(call_site_ea, "AI: <sub_function_purpose>", repeatable=False)
```

**Example**:
```c
v3 = AI_base64_decode(input);  // AI: Decodes base64-encoded string
result = AI_xor_decrypt(v3);   // AI: XOR decrypts with hardcoded key
```

### IDAPython API Usage

| API Function | Purpose | Module |
|--------------|---------|--------|
| `ida_hexrays.decompile(ea)` | Get pseudo-code for LLM analysis | `ida_hexrays` |
| `idc.set_name(ea, name)` | Rename function | `idc` |
| `idc.set_func_cmt(ea, cmt, repeatable)` | Add function comment | `idc` |
| `idc.set_cmt(ea, cmt, repeatable)` | Add line comment | `idc` |
| `idautils.XrefsFrom(ea)` | Get called functions for recursion | `idautils` |
| `ida_funcs.get_func(ea)` | Validate function existence | `ida_funcs` |

Sources: [SKILL.md:86-100](), [README_EN.md:59-61]()

---

## Best Practices and Limitations

### Best Practices

1. **Always Check First**: Run `check` mode before `analyze` to validate call chain size
   ```bash
   # Step 1: Check
   python tools/exec_ida.py target.i64 --tool reai.py 0x401000 check
   # Step 2: If call chain < 40 functions, analyze
   python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze
   ```

2. **Target Key Functions**: Don't analyze every function; focus on:
   - Entry points (OEP, main, WinMain, DllMain)
   - Functions referenced by suspicious strings
   - Functions importing sensitive APIs (crypto, network, file)
   - Functions identified by other tools (FindCrypt hits, etc.)

3. **Use Topology for Planning**: Generate topology first to understand call relationships
   ```bash
   python tools/exec_ida.py target.i64 --tool reai.py 0x401000 topology
   ```

4. **Iterate Incrementally**: Analyze small call chains first, then expand to larger functions

5. **Review LLM Output**: LLM analysis is not always correct; verify findings against decompiled code

### Limitations

| Limitation | Description | Mitigation |
|------------|-------------|------------|
| **Call Chain Size Limit** | Cannot analyze functions with > 40 callees | Use `check` mode first; analyze sub-functions individually |
| **LLM API Dependency** | Requires external API access and API key | Configure `API_KEY` and `API_URL` correctly |
| **API Costs** | Large call chains incur significant LLM costs | Use `check` mode to estimate costs |
| **Analysis Accuracy** | LLM may misinterpret obfuscated code | Verify results manually |
| **Network Dependency** | Requires internet access for cloud LLMs | Use local models for offline analysis |
| **Decompilation Failures** | Some functions cannot be decompiled | Use `--skip-error` flag |
| **Performance** | Recursive analysis can be slow for large chains | Target specific functions |

### Error Handling

REAI provides the `--skip-error` flag to handle decompilation failures gracefully:

```bash
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze --skip-error
```

**Behavior with `--skip-error`**:
- Logs the error
- Skips the problematic function
- Continues analyzing remaining functions in the call chain

**Behavior without `--skip-error`**:
- Aborts the entire analysis on first error
- Returns error to the caller

Sources: [TOOLS.md:6-19](), [SKILL.md:108-109]()

---

## Comparison with Other Tools

REAI's unique characteristics compared to other IDA-Skill tools:

| Feature | REAI | FindCrypt | mkYARA | Dump | Export Check |
|---------|------|-----------|--------|------|--------------|
| **LLM Dependency** | ✅ Required | ❌ No | ❌ No | ❌ No | ❌ No |
| **Database Writes** | ✅ Yes (names, comments) | ❌ Read-only | ❌ Read-only | ❌ Read-only | ❌ Read-only |
| **External API** | ✅ LLM API | ❌ None | ❌ None | ❌ None | ❌ None |
| **Network Required** | ✅ For cloud LLMs | ❌ No | ❌ No | ❌ No | ❌ No |
| **Analysis Type** | Semantic understanding | Pattern matching | Signature generation | Data extraction | Anomaly detection |
| **Configuration** | `API_KEY`, `API_URL`, `MODEL` | None | None | None | None |
| **Cost** | API usage costs | Free | Free | Free | Free |

REAI is the **only tool** that:
- Modifies the IDA database persistently
- Requires external service configuration
- Provides semantic understanding rather than pattern matching
- Has usage costs (for cloud LLM APIs)

Sources: [README_EN.md:54-108](), [SKILL.md:108-112]()

---

## References

For detailed information on related topics, see:
- [exec_ida.py](#2.2) - Script execution tool that invokes REAI
- [IDAPython API Reference](#5) - Complete API documentation
- [Malware Analysis](#4.1) - Using REAI for malware reverse engineering
- [Configuration Reference](#6) - Complete configuration documentation

External documentation:
- REAI source project: [https://github.com/miunasu/REAI_IDA](https://github.com/miunasu/REAI_IDA)
- IDAPython `ida_hexrays` module documentation: [docs/](docs/) directory

Sources: [SKILL.md:131-136](), [README_EN.md:56]()

---

# Page: FindCrypt - Cryptographic Detection

# FindCrypt - Cryptographic Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_EN.md](README_EN.md)
- [TOOLS.md](TOOLS.md)

</details>



## Purpose and Scope

This document describes the FindCrypt tool (`tools/findcrypt.py`), which automatically detects cryptographic algorithms in binary code by identifying known cryptographic constants (magic values, S-boxes, lookup tables, and initialization vectors). FindCrypt enables rapid identification of encryption, hashing, and encoding implementations without requiring manual pattern analysis.

For AI-based semantic analysis of cryptographic functions, see [REAI - AI Function Analysis](#3.1). For recovering custom cryptographic algorithms, see [Algorithm Recovery](#4.4).

**Sources:** [README_EN.md:73-81](), [TOOLS.md:23-29]()

## Overview

FindCrypt operates by scanning the IDA Pro database for byte patterns that match known cryptographic constants. When a match is found, the tool annotates the database with comments identifying the detected algorithm. This approach is effective because most cryptographic implementations use standardized mathematical constants (e.g., AES S-boxes, SHA initialization vectors) that serve as fingerprints.

The tool is based on the open-source FindCrypt project and has been integrated into IDA-Skill as an automated analysis component that can be invoked by AI agents or executed directly via `exec_ida.py`.

**Sources:** [README_EN.md:73-81](), [TOOLS.md:23-29]()

## Supported Cryptographic Primitives

FindCrypt detects three categories of cryptographic primitives:

| Category | Algorithms | Detection Method |
|----------|------------|------------------|
| **Block/Stream Ciphers** | AES, DES, RC4, Blowfish, TEA | S-box tables, round constants, key schedules |
| **Hash Functions** | MD5, SHA-1, SHA-256 | Initialization vectors (IV), round constants |
| **Encoding/Checksum** | Base64, CRC32 | Lookup tables, polynomial constants |

### Detection Signatures

```mermaid
graph TB
    subgraph "Cipher Detection"
        AES["AES<br/>S-box: 0x63, 0x7C, 0x77, 0x7B...<br/>Rcon: 0x01, 0x02, 0x04, 0x08..."]
        DES["DES<br/>IP/FP permutation tables<br/>S-box values"]
        RC4["RC4<br/>KSA initialization patterns"]
        Blowfish["Blowfish<br/>P-array: 0x243F6A88...<br/>S-boxes"]
        TEA["TEA<br/>Delta constant: 0x9E3779B9"]
    end
    
    subgraph "Hash Detection"
        MD5["MD5<br/>IV: 0x67452301, 0xEFCDAB89,<br/>0x98BADCFE, 0x10325476"]
        SHA1["SHA-1<br/>IV: 0x67452301, 0xEFCDAB89,<br/>0x98BADCFE, 0x10325476,<br/>0xC3D2E1F0"]
        SHA256["SHA-256<br/>IV: 0x6A09E667, 0xBB67AE85...<br/>K constants: 0x428A2F98..."]
    end
    
    subgraph "Encoding Detection"
        Base64["Base64<br/>Alphabet tables:<br/>ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef..."]
        CRC32["CRC32<br/>Polynomial lookup tables<br/>0xEDB88320 polynomial"]
    end
```

**Sources:** [README_EN.md:77-80](), [TOOLS.md:25]()

## Detection Mechanism

### Workflow Architecture

```mermaid
sequenceDiagram
    participant User as "AI Agent / User"
    participant ExecIDA as "exec_ida.py"
    participant IDA as "IDA Pro (idat64.exe)"
    participant FindCrypt as "tools/findcrypt.py"
    participant DB as ".i64 Database"
    
    User->>ExecIDA: "Execute findcrypt.py on target.i64"
    ExecIDA->>IDA: "Launch IDA with database"
    IDA->>FindCrypt: "Load script in IDAPython environment"
    
    FindCrypt->>DB: "Read binary segments via ida_bytes"
    
    loop "For each cryptographic signature"
        FindCrypt->>DB: "Search pattern using ida_search"
        DB-->>FindCrypt: "Return match addresses"
        FindCrypt->>DB: "Add comment via idc.set_cmt()"
        FindCrypt->>FindCrypt: "Record detection in results list"
    end
    
    FindCrypt-->>IDA: "Return detection summary"
    IDA-->>ExecIDA: "Analysis complete"
    ExecIDA-->>User: "Display detected algorithms and locations"
```

### Pattern Matching Process

1. **Signature Loading**: Load pre-defined byte patterns for cryptographic constants
2. **Binary Scanning**: Iterate through executable segments (`.text`, `.data`, `.rdata`)
3. **Pattern Comparison**: Compare segment bytes against signature database
4. **Match Verification**: Validate pattern alignment and context
5. **Annotation**: Add comments to IDA database at detection locations
6. **Reporting**: Generate summary of all detected algorithms

**Sources:** [README_EN.md:73-81](), [TOOLS.md:23-29]()

## Usage

### Command-Line Invocation

FindCrypt is invoked through the `exec_ida.py` wrapper:

```bash
python tools/exec_ida.py target.i64 --tool findcrypt.py
```

**Parameters:**
- `target.i64`: Path to IDA database file
- `--tool findcrypt.py`: Specifies FindCrypt tool

**No additional arguments required** - FindCrypt automatically scans the entire database.

### Example Execution Flow

```mermaid
graph LR
    Start["User executes command"] --> ReadConfig["exec_ida.py reads config.json"]
    ReadConfig --> LaunchIDA["Launch IDA Pro with target.i64"]
    LaunchIDA --> LoadScript["Load findcrypt.py in IDAPython"]
    LoadScript --> Scan["Scan for crypto constants"]
    Scan --> Annotate["Annotate database with findings"]
    Annotate --> Report["Output detection summary"]
    Report --> Exit["IDA exits, return to shell"]
```

### Integration with AI Agent Workflow

When an AI agent needs to identify cryptographic implementations:

1. Agent reads analysis requirements from user
2. Agent reviews `SKILL.md` and identifies FindCrypt as appropriate tool
3. Agent invokes FindCrypt via `exec_ida.py`
4. Agent receives detection results
5. Agent synthesizes findings with other analysis (e.g., REAI for semantic understanding)
6. Agent generates comprehensive report

**Sources:** [TOOLS.md:27-29](), [README_EN.md:51-108]()

## Integration with IDA Database

### IDAPython API Usage

FindCrypt interacts with the IDA database through several IDAPython modules:

```mermaid
graph TB
    subgraph "FindCrypt Script"
        FindCryptMain["findcrypt.py<br/>Main detection logic"]
    end
    
    subgraph "IDAPython API Modules"
        ida_search["ida_search<br/>Pattern search functions"]
        ida_bytes["ida_bytes<br/>Byte access: get_bytes()"]
        idc["idc<br/>set_cmt() for annotations"]
        idautils["idautils<br/>Segments() iterator"]
        ida_segment["ida_segment<br/>Segment information"]
    end
    
    subgraph "IDA Database"
        Segments["Binary Segments<br/>.text, .data, .rdata"]
        Comments["Comment Annotations<br/>Crypto algorithm labels"]
    end
    
    FindCryptMain --> ida_search
    FindCryptMain --> ida_bytes
    FindCryptMain --> idc
    FindCryptMain --> idautils
    FindCryptMain --> ida_segment
    
    ida_search --> Segments
    ida_bytes --> Segments
    idc --> Comments
    idautils --> Segments
    ida_segment --> Segments
```

### Key IDAPython Functions

| Function | Module | Purpose |
|----------|--------|---------|
| `ida_search.find_binary()` | `ida_search` | Search for byte patterns in database |
| `ida_bytes.get_bytes(ea, size)` | `ida_bytes` | Read bytes from address |
| `idc.set_cmt(ea, comment, rptble)` | `idc` | Add comment at address |
| `idautils.Segments()` | `idautils` | Iterate over all segments |
| `ida_segment.getseg(ea)` | `ida_segment` | Get segment information |

For detailed IDAPython API documentation, see [IDAPython API Reference](#5).

**Sources:** Based on standard IDAPython patterns and [README_EN.md:73-81]()

## Output Format

### Console Output

FindCrypt prints detected algorithms to the console with the following format:

```
[FindCrypt] Scanning for cryptographic constants...
[FindCrypt] Found AES S-box at 0x00401234
[FindCrypt] Found SHA-256 IV at 0x00402000
[FindCrypt] Found Base64 table at 0x00403500
[FindCrypt] Detection complete: 3 algorithms found
```

### Database Annotations

For each detection, FindCrypt adds a comment in the IDA database:

```
Address     Comment
----------  ----------------------------------
0x00401234  FindCrypt: AES S-box
0x00402000  FindCrypt: SHA-256 initialization vector
0x00403500  FindCrypt: Base64 encoding table
```

These annotations persist in the `.i64` file and are visible in IDA's disassembly view.

### Detection Summary Table

| Address | Algorithm | Constant Type | Confidence |
|---------|-----------|---------------|------------|
| 0x401234 | AES | S-box | High |
| 0x402000 | SHA-256 | IV | High |
| 0x403500 | Base64 | Lookup table | High |

**Sources:** [TOOLS.md:23-29]()

## Technical Architecture

### Component Integration

```mermaid
graph TB
    subgraph "IDA-Skill Execution Layer"
        ExecIDA["exec_ida.py<br/>Tool launcher"]
        ConfigJSON["config.json<br/>IDA path configuration"]
    end
    
    subgraph "IDA Pro Environment"
        IDA["idat64.exe<br/>IDA Pro engine"]
        IDAPython["IDAPython Runtime<br/>Python 3.x"]
    end
    
    subgraph "FindCrypt Tool"
        FindCryptScript["tools/findcrypt.py<br/>Main script"]
        SignatureDB["Signature Database<br/>Crypto constant patterns"]
        MatchEngine["Pattern Matching Engine<br/>Binary search & compare"]
    end
    
    subgraph "Data Layer"
        I64DB["target.i64<br/>IDA database"]
        BinarySegments["Binary Segments<br/>Executable code & data"]
        Annotations["Comment Annotations<br/>Detection results"]
    end
    
    ExecIDA --> ConfigJSON
    ConfigJSON --> IDA
    ExecIDA --> IDA
    IDA --> IDAPython
    IDAPython --> FindCryptScript
    
    FindCryptScript --> SignatureDB
    FindCryptScript --> MatchEngine
    
    MatchEngine --> I64DB
    I64DB --> BinarySegments
    MatchEngine --> Annotations
    Annotations --> I64DB
```

### Detection Algorithm Pseudocode

The core detection logic follows this pattern:

```python
# Pseudocode representation of findcrypt.py logic

def detect_crypto_constants():
    signatures = load_crypto_signatures()  # Load known patterns
    results = []
    
    for segment in idautils.Segments():
        seg_start = ida_segment.getseg(segment).start_ea
        seg_end = ida_segment.getseg(segment).end_ea
        
        for signature in signatures:
            address = seg_start
            while address < seg_end:
                # Search for pattern
                address = ida_search.find_binary(
                    address, 
                    SEARCH_DOWN, 
                    signature.pattern
                )
                
                if address == BADADDR:
                    break
                    
                # Validate match
                if validate_crypto_constant(address, signature):
                    # Annotate database
                    idc.set_cmt(
                        address,
                        f"FindCrypt: {signature.name}",
                        False
                    )
                    results.append({
                        'address': address,
                        'algorithm': signature.name,
                        'type': signature.constant_type
                    })
                
                address += signature.pattern_length
    
    return results
```

**Note:** This is illustrative pseudocode. The actual implementation is in [tools/findcrypt.py]().

**Sources:** Based on standard FindCrypt implementation patterns and [README_EN.md:73-81]()

## Use Cases

### Malware Analysis

FindCrypt is particularly valuable in malware analysis for:

1. **Rapid Triage**: Identify encryption/encoding used for C2 communication
2. **Configuration Decryption**: Locate decryption routines by finding crypto constants near encrypted config data
3. **Packer Detection**: Identify compression/encryption algorithms in unpacking stubs
4. **Ransomware Analysis**: Quickly identify encryption algorithms used for file encryption

For comprehensive malware analysis workflows, see [Malware Analysis](#4.1).

### Vulnerability Research

In vulnerability analysis:

1. **Authentication Bypass**: Identify hash functions used in password verification
2. **Cryptographic Weaknesses**: Detect deprecated algorithms (DES, MD5)
3. **Implementation Flaws**: Locate cryptographic primitives for manual review

For vulnerability-focused techniques, see [Vulnerability Analysis](#4.2).

### Algorithm Recovery

FindCrypt serves as the first step in algorithm recovery:

1. **Standard Algorithm Detection**: Identify known implementations
2. **Custom Algorithm Isolation**: Find standard crypto near custom implementations
3. **Hybrid Systems**: Detect combinations of standard and proprietary algorithms

For complete algorithm recovery methodology, see [Algorithm Recovery](#4.4).

**Sources:** [README_EN.md:73-81](), [TOOLS.md:23-29]()

## Limitations

### False Positives

FindCrypt may produce false positives when:
- Random data coincidentally matches signature patterns
- Non-cryptographic lookup tables resemble crypto constants
- Compressed or encrypted data contains pattern collisions

**Mitigation**: Validate detections by examining surrounding code context using REAI or manual analysis.

### Coverage Gaps

FindCrypt cannot detect:
- **Custom/Proprietary Algorithms**: Algorithms without known constants
- **Modified Implementations**: Variants with altered constants
- **Dynamically Generated Tables**: Runtime-computed S-boxes or lookup tables
- **Inline Algorithms**: Implementations without table lookups

For analyzing custom algorithms, combine FindCrypt with [REAI](#3.1) for semantic analysis or use [Algorithm Recovery](#4.4) methodologies.

### Performance Considerations

- Scanning large binaries (>100MB) may take several minutes
- Pattern matching complexity is O(n*m) where n = binary size, m = signature count
- No performance impact on the `.i64` database size (only comments added)

**Sources:** Based on standard cryptographic detection limitations

## Related Tools and Workflows

### Tool Combination Strategies

| Analysis Goal | Tool Chain | Workflow |
|---------------|-----------|----------|
| **Decrypt Config** | FindCrypt → REAI → Dump | 1. FindCrypt: Locate decryption algorithm<br/>2. REAI: Understand decryption logic<br/>3. Dump: Extract encrypted data |
| **Create YARA Rule** | FindCrypt → mkYARA | 1. FindCrypt: Identify crypto routine<br/>2. mkYARA: Generate signature from routine |
| **Export Analysis** | Export Check → FindCrypt | 1. Export Check: Find suspicious exports<br/>2. FindCrypt: Check for crypto in export functions |

### Integration Points

```mermaid
graph LR
    subgraph "Analysis Tools"
        FC["FindCrypt<br/>Detect crypto"]
        REAI["REAI<br/>Understand logic"]
        mkYARA["mkYARA<br/>Generate rules"]
        Dump["Dump<br/>Extract data"]
    end
    
    subgraph "Workflow Examples"
        W1["Decrypt Malware Config"]
        W2["Signature Generation"]
        W3["Protocol Analysis"]
    end
    
    FC --> W1
    REAI --> W1
    Dump --> W1
    
    FC --> W2
    mkYARA --> W2
    
    FC --> W3
    REAI --> W3
```

For comprehensive analysis workflows, see [Architecture and Workflow](#1.2).

**Sources:** [README_EN.md:51-108](), [TOOLS.md:1-67]()

---

# Page: mkYARA - YARA Rule Generation

# mkYARA - YARA Rule Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_EN.md](README_EN.md)
- [TOOLS.md](TOOLS.md)

</details>



## Purpose and Scope

This document describes mkYARA, the YARA rule generation tool integrated into IDA-Skill. mkYARA automatically extracts signature patterns from binary code ranges and generates YARA rules for threat detection and classification.

mkYARA enables AI Agents and security analysts to:
- Generate YARA rules from specific code ranges in analyzed binaries
- Create detection signatures with configurable matching strictness
- Extract opcode patterns suitable for threat hunting
- Build IOC (Indicator of Compromise) libraries for malware families

For general tool execution mechanisms, see [exec_ida.py](#2.2). For cryptographic algorithm detection (which often precedes YARA generation), see [FindCrypt](#3.2). For broader malware analysis workflows that utilize YARA rules, see [Malware Analysis](#4.1).

**Sources:** [README_EN.md:84-91](), [TOOLS.md:33-39]()

---

## Overview

mkYARA is an IDAPython-based tool that converts binary code segments into YARA detection rules. It analyzes disassembled instructions within specified address ranges, extracts characteristic byte patterns, and generates well-formed YARA rules that can identify similar code patterns in other binaries.

### Key Capabilities

| Capability | Description |
|------------|-------------|
| **Address Range Extraction** | Extract signature patterns from user-specified start/end addresses |
| **Multi-Mode Matching** | Support strict, normal, and loose matching modes for different precision/recall tradeoffs |
| **Opcode Signature Generation** | Automatically identify characteristic instruction sequences |
| **YARA Syntax Compliance** | Generate syntactically valid YARA rules ready for deployment |
| **IDA Database Integration** | Read disassembly data directly from `.i64` database |

### Integration with IDA-Skill

mkYARA operates as a specialized tool invoked through `exec_ida.py`. It accesses the IDA Pro database to retrieve disassembled instructions, applies signature extraction algorithms, and outputs standalone `.yar` files that can be used with YARA scanners.

```mermaid
graph TB
    Agent["AI Agent"] --> ExecIDA["exec_ida.py"]
    ExecIDA --> mkYARA["mkyara.py"]
    IDB[(".i64 Database")] --> mkYARA
    mkYARA --> Extract["Signature Extraction"]
    Extract --> Pattern["Pattern Generation"]
    Pattern --> YARAFile["output.yar"]
    
    Target["Target Binary"] -.->|"analyzed by"| IDB
    YARAFile -.->|"used for"| Scanner["YARA Scanner"]
    Scanner -.->|"detects"| Samples["Similar Samples"]
```

**Sources:** [README_EN.md:84-91](), [TOOLS.md:33-39]()

---

## Command-Line Interface

mkYARA is invoked through `exec_ida.py` with the following syntax structure:

```bash
python tools/exec_ida.py <database.i64> --tool mkyara.py <start_addr> <end_addr> <mode> <output_file>
```

### Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `<database.i64>` | Path | IDA database file containing analyzed binary | `malware.i64` |
| `--tool` | Flag | Specifies tool to execute | `mkyara.py` |
| `<start_addr>` | Hex Address | Beginning of code range to extract | `0x401000` |
| `<end_addr>` | Hex Address | End of code range to extract | `0x402000` |
| `<mode>` | String | Matching mode (see below) | `auto`, `strict`, `normal`, `loose` |
| `<output_file>` | Path | Output YARA rule file | `detection.yar` |

### Usage Examples

```bash
# Generate YARA rule from function range with automatic mode selection
python tools/exec_ida.py malware.i64 --tool mkyara.py 0x401000 0x401500 auto malware_func.yar

# Generate strict matching rule for precise detection
python tools/exec_ida.py malware.i64 --tool mkyara.py 0x403000 0x403200 strict c2_comm.yar

# Generate loose matching rule for variant detection
python tools/exec_ida.py malware.i64 --tool mkyara.py 0x405000 0x405800 loose crypto_routine.yar
```

### Address Range Selection

The start and end addresses define the code segment to be converted into a YARA signature. Typical selections include:

- **Single Function**: From function entry point to end of function body
- **Code Block**: Specific basic blocks containing characteristic logic
- **Algorithm Implementation**: Encryption/decryption routines, compression code
- **Unique Sequence**: Anti-analysis checks, environment detection

**Sources:** [TOOLS.md:33-39]()

---

## Matching Modes

mkYARA supports multiple matching modes that control signature generation strictness. Each mode represents a different tradeoff between precision (avoiding false positives) and recall (detecting variants).

### Mode Comparison Table

| Mode | Precision | Recall | Pattern Flexibility | Use Case |
|------|-----------|--------|---------------------|----------|
| **strict** | Highest | Lowest | Minimal wildcards | Known exact samples |
| **normal** | Balanced | Balanced | Moderate wildcards | Family detection |
| **loose** | Lower | Highest | Many wildcards | Variant hunting |
| **auto** | Adaptive | Adaptive | Analyzed automatically | Default recommendation |

### Mode Descriptions

#### Strict Mode
- Generates byte-exact signatures with minimal wildcarding
- Matches only samples with nearly identical code sequences
- Use for high-confidence detection with minimal false positives
- Best for targeting specific known malware samples

#### Normal Mode
- Balances pattern specificity with variant tolerance
- Applies moderate wildcarding to accommodate compiler variations
- Use for family-level detection across minor variants
- Suitable for most general-purpose rule generation

#### Loose Mode
- Generates flexible patterns with extensive wildcarding
- Focuses on structural characteristics rather than exact bytes
- Use for detecting heavily modified variants or obfuscated versions
- May produce false positives on unrelated code with similar structure

#### Auto Mode
- Analyzes code characteristics and selects optimal mode
- Considers instruction diversity, constants, and pattern uniqueness
- Recommended for users unfamiliar with signature tuning
- Provides balanced detection without manual mode selection

**Sources:** [README_EN.md:89]()

---

## YARA Rule Generation Process

The following diagram illustrates mkYARA's signature extraction and rule generation pipeline:

```mermaid
flowchart TD
    Start["Input: Address Range"] --> ReadIDB["Read from .i64 Database"]
    ReadIDB --> Disasm["Retrieve Disassembly"]
    Disasm --> Analyze["Analyze Instructions"]
    
    Analyze --> Opcodes["Extract Opcode Sequences"]
    Analyze --> Constants["Identify Constants"]
    Analyze --> Patterns["Detect Characteristic Patterns"]
    
    Opcodes --> Filter["Apply Mode-Based Filtering"]
    Constants --> Filter
    Patterns --> Filter
    
    Filter --> Wildcard["Generate Wildcards"]
    Wildcard --> Assemble["Assemble Hex Pattern"]
    Assemble --> Metadata["Add Rule Metadata"]
    
    Metadata --> Format["Format YARA Syntax"]
    Format --> Output["Write .yar File"]
    
    Mode["Matching Mode"] -.->|"controls"| Filter
```

### Signature Extraction Logic

mkYARA performs the following operations on the specified code range:

1. **Instruction Parsing**: Read disassembled instructions from IDA database using IDAPython APIs
2. **Opcode Extraction**: Convert assembly instructions to raw byte sequences
3. **Characteristic Analysis**: Identify unique patterns distinguishing this code from generic code
4. **Wildcard Generation**: Replace variable portions (addresses, offsets) with YARA wildcards `??`
5. **Pattern Assembly**: Construct hex pattern strings compatible with YARA syntax

### Pattern Characteristics

The generated patterns typically preserve:
- **Opcode sequences** (e.g., `push`, `mov`, `call` instruction ordering)
- **Immediate constants** (magic numbers, algorithm constants)
- **Structural patterns** (loop structures, conditional branches)

The patterns typically wildcard:
- **Memory addresses** (absolute addresses that vary across samples)
- **Stack offsets** (relative offsets that depend on compilation)
- **Register allocations** (when not semantically significant)

### YARA Rule Structure

Generated YARA rules follow this standard structure:

```yara
rule Generated_Rule_Name
{
    meta:
        description = "Auto-generated from address range 0x401000-0x402000"
        tool = "mkYARA"
        
    strings:
        $pattern = { 55 8B EC 83 EC ?? 56 57 8B 7D ?? 85 FF 74 ?? }
        
    condition:
        $pattern
}
```

**Sources:** [README_EN.md:84-91]()

---

## Workflow Integration

### Typical Analysis Workflow

The following sequence diagram shows how mkYARA fits into a complete malware analysis workflow:

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant Init as init_analysis.py
    participant REAI as reai.py
    participant mkYARA as mkyara.py
    participant Output as YARA Rules
    
    Agent->>Init: Initialize malware.exe
    Init-->>Agent: analysis.txt, strings.txt
    
    Agent->>Agent: Review initial findings
    Note over Agent: Identify suspicious function at 0x401000
    
    Agent->>REAI: Analyze 0x401000
    REAI-->>Agent: Function purpose: "AES decryption routine"
    
    Agent->>Agent: Decide to create signature
    Agent->>mkYARA: Generate rule 0x401000-0x401200 normal aes_decrypt.yar
    mkYARA-->>Agent: Created aes_decrypt.yar
    
    Agent->>Output: Store YARA rule
    Output-->>Agent: Rule ready for deployment
```

### When to Use mkYARA

mkYARA is most effective in the following scenarios:

| Scenario | Description | Typical Workflow |
|----------|-------------|------------------|
| **Post-Function Analysis** | After identifying key functions (e.g., via REAI) | Analyze → Identify → Extract signature |
| **Malware Family Classification** | Creating family-specific detection rules | Analyze samples → Identify commonality → Generate rules |
| **IOC Library Building** | Accumulating threat detection signatures | Ongoing analysis → Rule generation → Library update |
| **Variant Detection** | Detecting modified versions of known threats | Analyze variant → Extract stable patterns → Deploy |

### Integration with Other Tools

```mermaid
graph LR
    subgraph "Analysis Phase"
        Init["init_analysis.py"] --> Review["Manual Review"]
        REAI["REAI"] --> Identify["Identify Key Functions"]
        FindCrypt["FindCrypt"] --> Crypto["Locate Crypto Code"]
    end
    
    subgraph "Signature Generation"
        Review --> mkYARA["mkYARA"]
        Identify --> mkYARA
        Crypto --> mkYARA
    end
    
    subgraph "Output Phase"
        mkYARA --> Rules["YARA Rules"]
        Rules --> Deploy["Threat Hunting"]
        Rules --> Library["IOC Repository"]
    end
```

**Common Integration Patterns:**

1. **REAI → mkYARA**: Use REAI to identify malicious functions, then generate YARA rules for those functions
2. **FindCrypt → mkYARA**: After detecting crypto algorithms, create signatures for the implementation
3. **Manual Analysis → mkYARA**: After manual reverse engineering, codify findings as YARA rules
4. **Dump → mkYARA**: Export code with Dump tool, analyze externally, then generate rules

**Sources:** [README_EN.md:84-91](), [TOOLS.md:33-39](), High-level system diagrams

---

## Use Cases and Examples

### Use Case 1: Malware Family Signature

After analyzing a ransomware sample and identifying its encryption routine:

```bash
# Step 1: Analyze the encryption function
python tools/exec_ida.py ransomware.i64 --tool reai.py 0x403000 analyze

# Step 2: Generate YARA rule for the encryption routine
python tools/exec_ida.py ransomware.i64 --tool mkyara.py 0x403000 0x403500 normal ransomware_encrypt.yar
```

**Result**: Creates a YARA rule that can detect this ransomware family across samples with the same encryption implementation.

### Use Case 2: C2 Communication Detection

After locating C2 communication code:

```bash
# Generate strict rule for exact C2 implementation
python tools/exec_ida.py malware.i64 --tool mkyara.py 0x405000 0x405300 strict c2_beacon.yar
```

**Result**: Creates a precise signature for this specific C2 beacon implementation.

### Use Case 3: Obfuscated Code Detection

When analyzing obfuscated code with variant implementations:

```bash
# Generate loose rule to catch variants
python tools/exec_ida.py packed.i64 --tool mkyara.py 0x401000 0x401800 loose unpacker_variant.yar
```

**Result**: Creates a flexible signature that can detect modified versions of the unpacking routine.

### Use Case 4: Custom Algorithm Identification

After identifying a custom encryption algorithm (possibly via FindCrypt):

```bash
# Step 1: Identify crypto constants
python tools/exec_ida.py sample.i64 --tool findcrypt.py

# Step 2: Generate rule for the custom algorithm
python tools/exec_ida.py sample.i64 --tool mkyara.py 0x402000 0x402600 auto custom_crypto.yar
```

**Result**: Creates a detection rule for this custom cryptographic implementation.

**Sources:** [README_EN.md:84-91](), [TOOLS.md:33-39]()

---

## Technical Implementation Details

### IDA Database Interaction

mkYARA interfaces with the IDA Pro database through IDAPython APIs to extract code information:

```mermaid
graph TB
    mkYARA["mkyara.py"] --> IDA_API["IDAPython API Layer"]
    
    subgraph "IDAPython Modules"
        IDA_API --> ida_bytes["ida_bytes<br/>Read raw bytes"]
        IDA_API --> ida_ua["ida_ua<br/>Decode instructions"]
        IDA_API --> idautils["idautils<br/>Iterate addresses"]
        IDA_API --> idc["idc<br/>Get disassembly"]
    end
    
    subgraph "IDA Database"
        ida_bytes --> Segments["Code Segments"]
        ida_ua --> Instructions["Instruction Data"]
        idautils --> Ranges["Address Ranges"]
        idc --> Disasm["Disassembly Text"]
    end
    
    Segments --> Extract["Pattern Extraction Logic"]
    Instructions --> Extract
    Ranges --> Extract
    Disasm --> Extract
    
    Extract --> Output["YARA Rule Output"]
```

### Key Implementation Aspects

The mkYARA tool likely implements the following logic flow (conceptual, based on standard mkYARA implementations):

1. **Address Validation**: Verify start/end addresses are valid and within code segments
2. **Byte Reading**: Use `ida_bytes` module to read raw byte sequences from specified range
3. **Instruction Decoding**: Use `ida_ua` module to decode instructions for opcode analysis
4. **Pattern Construction**: Build hex pattern strings with appropriate wildcarding
5. **Rule Formatting**: Construct YARA rule syntax with metadata and condition blocks
6. **File Writing**: Output formatted rule to specified `.yar` file

### Data Flow

```mermaid
flowchart LR
    Input["Start/End Addresses"] --> Validate["Address Validation"]
    Validate --> Read["ida_bytes.get_bytes()"]
    Read --> Bytes["Raw Byte Array"]
    
    Bytes --> Decode["Instruction Decoding"]
    Decode --> Opcodes["Opcode Sequences"]
    
    Opcodes --> Analyze["Pattern Analysis"]
    Analyze --> Wild["Wildcard Insertion"]
    
    Wild --> Hex["Hex String Generation"]
    Hex --> Format["YARA Rule Formatting"]
    Format --> Write["File Output"]
```

### Integration Points

mkYARA integrates with the IDA-Skill framework through:

- **exec_ida.py**: Command-line parsing and tool invocation [tools/exec_ida.py]()
- **IDA Database**: Read-only access to `.i64` database for code extraction
- **Output Files**: Standalone `.yar` files written to filesystem
- **No Database Modification**: Unlike REAI, mkYARA does not modify the IDA database

**Sources:** [TOOLS.md:33-39](), High-level system architecture diagrams

---

## Configuration and Dependencies

### Requirements

| Requirement | Description |
|-------------|-------------|
| **IDA Pro** | Must be installed and path configured in `config.json` |
| **IDAPython** | Included with IDA Pro, provides Python API access |
| **IDA Database** | Target binary must be analyzed and `.i64` database created |
| **Python 3.x** | Required for `exec_ida.py` execution |

### Configuration

mkYARA requires no tool-specific configuration. It uses the global IDA Pro path from `config.json`:

```json
{
  "idat_path": "C:/Program Files/IDA Pro 9.0/idat64.exe"
}
```

Unlike REAI, mkYARA does not require external API access or additional credentials.

### File Locations

```
IDA-Skill/
├── config.json              # IDA Pro path configuration
├── tools/
│   ├── exec_ida.py         # Tool execution entry point
│   └── mkyara.py           # mkYARA implementation
└── docs/
    └── methodologies/       # Analysis guides referencing mkYARA
```

**Sources:** [README_EN.md:26-32](), [TOOLS.md:33-39]()

---

## Best Practices

### Rule Quality Guidelines

| Practice | Recommendation | Rationale |
|----------|----------------|-----------|
| **Address Range Selection** | Choose code with unique characteristics | Improves detection accuracy |
| **Mode Selection** | Start with `auto` or `normal` | Provides balanced detection |
| **Rule Testing** | Test generated rules against known samples | Validates detection effectiveness |
| **Metadata Addition** | Manually enhance rule metadata | Improves rule documentation |
| **Pattern Review** | Review generated patterns for overfitting | Ensures reasonable false positive rate |

### Common Pitfalls

1. **Too Small Range**: Generating rules from very short code sequences may produce generic patterns
2. **Too Large Range**: Including entire functions may create overly specific rules
3. **Generic Code Selection**: Choosing compiler-generated prologues/epilogues creates non-specific rules
4. **Incorrect Mode**: Using strict mode for variant detection limits coverage

### Optimization Strategies

- **Combine Multiple Patterns**: Generate multiple rules for different functions in a malware family
- **Hierarchical Rules**: Create loose rules for initial triage, strict rules for confirmation
- **Pattern Refinement**: Manually edit generated rules to improve wildcard placement
- **Cross-Sample Validation**: Test rules against multiple samples from the same family

**Sources:** [README_EN.md:84-91]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **Invalid address range** | Start/end addresses not in code segment | Verify addresses exist and contain code |
| **Empty output file** | No extractable patterns found | Check if range contains actual instructions |
| **Tool execution failure** | IDA database not found or corrupted | Re-run `init_analysis.py` to rebuild database |
| **Generic patterns** | Selected code too common | Choose more unique/characteristic code sequences |

### Debugging Steps

1. Verify IDA database is properly initialized and contains target binary
2. Confirm start/end addresses are valid using IDA Pro GUI
3. Check that address range contains disassembled code (not data)
4. Review `exec_ida.py` output for error messages
5. Validate generated `.yar` file syntax using YARA compiler

**Sources:** [TOOLS.md:33-39]()

---

## Summary

mkYARA provides automated YARA rule generation from binary code analysis, enabling:

- **Rapid Signature Creation**: Convert analyzed code into detection rules
- **Flexible Detection**: Support multiple matching modes for different use cases
- **Workflow Integration**: Seamless integration with other IDA-Skill tools
- **Threat Hunting**: Build IOC libraries for proactive threat detection

As part of the IDA-Skill toolkit, mkYARA complements REAI's semantic analysis and FindCrypt's algorithm detection, providing the final step in transforming reverse engineering insights into deployable threat detection capabilities.

For related tools and workflows, see:
- [REAI - AI Function Analysis](#3.1) for identifying functions to convert into rules
- [FindCrypt - Cryptographic Detection](#3.2) for locating crypto implementations
- [Malware Analysis](#4.1) for complete malware analysis workflows utilizing YARA
- [exec_ida.py](#2.2) for tool execution mechanisms

**Sources:** [README_EN.md:84-91](), [TOOLS.md:33-39](), High-level system architecture

---

# Page: Dump - Memory Export

# Dump - Memory Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_EN.md](README_EN.md)
- [TOOLS.md](TOOLS.md)

</details>



## Purpose and Scope

The Dump tool (`tools/dump.py`) extracts binary data from IDA Pro databases for external analysis. It supports exporting arbitrary address ranges, entire segments, or individual functions to disk in various formats. This tool is essential for extracting shellcode, configuration data, embedded resources, or suspicious code regions identified during analysis for further processing with external tools.

For information about initializing IDA databases before extraction, see [init_analysis.py](#2.1). For executing the dump tool, see [exec_ida.py](#2.2).

Sources: [README_EN.md:95-100](), [TOOLS.md:43-56]()

---

## Overview

The Dump tool provides three primary export modes:

| Export Mode | Target | Use Case |
|------------|--------|----------|
| **Address Range** | Start address + size | Extract specific memory regions, shellcode, or embedded data |
| **Segment** | Segment name (e.g., `.text`, `.data`) | Export entire code or data sections |
| **Function** | Function start address | Extract individual function implementations |

All modes read binary data from the IDA database (`.i64` file) and write it to output files without modifying the database state. The tool integrates with IDA Pro's byte-level APIs to access the underlying binary representation stored during initial analysis.

Sources: [README_EN.md:95-100](), [TOOLS.md:43-56]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Input"
        IDB["IDA Database<br/>.i64 file"]
        Target["Target Specification<br/>address/segment/function"]
    end
    
    subgraph "Execution Layer"
        ExecIDA["exec_ida.py"]
        IDAProc["IDA Pro<br/>idat64.exe"]
    end
    
    subgraph "Tool Layer"
        DumpPy["tools/dump.py"]
        
        subgraph "Export Modes"
            AddrMode["Address Range Mode<br/>--addr + size"]
            SegMode["Segment Mode<br/>--seg name"]
            FuncMode["Function Mode<br/>--func addr"]
        end
    end
    
    subgraph "IDAPython API"
        IdaBytes["ida_bytes<br/>get_bytes()"]
        IdaSegment["ida_segment<br/>get_segm_by_name()"]
        IdaFuncs["ida_funcs<br/>get_func()"]
    end
    
    subgraph "Output"
        BinFile["Binary Dump<br/>.bin file"]
    end
    
    Target --> ExecIDA
    IDB --> ExecIDA
    ExecIDA --> IDAProc
    IDAProc --> DumpPy
    
    DumpPy --> AddrMode
    DumpPy --> SegMode
    DumpPy --> FuncMode
    
    AddrMode --> IdaBytes
    SegMode --> IdaSegment
    SegMode --> IdaBytes
    FuncMode --> IdaFuncs
    FuncMode --> IdaBytes
    
    IdaBytes --> IDB
    IdaSegment --> IDB
    IdaFuncs --> IDB
    
    DumpPy --> BinFile
```

**Diagram: Dump Tool Data Flow**

This diagram illustrates how the Dump tool processes export requests. The tool receives target specifications through command-line arguments, uses appropriate IDAPython APIs to locate and read binary data from the database, and writes the extracted bytes to output files.

Sources: [README_EN.md:95-100](), [TOOLS.md:43-56](), Diagram 3 from high-level architecture

---

## Export Modes

### Address Range Export

Exports a contiguous block of bytes starting from a specified address. This is the most flexible mode, suitable for extracting arbitrary memory regions.

**Syntax:**
```bash
python tools/exec_ida.py target.i64 --tool dump.py <start_addr> <size> <output_file>
```

**Parameters:**
- `start_addr`: Starting address in hexadecimal (e.g., `0x401000`)
- `size`: Number of bytes to export in hexadecimal (e.g., `0x1000` for 4096 bytes)
- `output_file`: Destination file path (e.g., `output.bin`)

**Use Cases:**
- Extracting embedded shellcode at known addresses
- Dumping configuration structures identified during analysis
- Exporting packed data regions for unpacking
- Extracting XOR-encrypted strings for decryption

Sources: [TOOLS.md:48-49]()

### Segment Export

Exports an entire segment by name. IDA Pro organizes binaries into segments representing different memory regions (code, data, resources, etc.).

**Syntax:**
```bash
python tools/exec_ida.py target.i64 --tool dump.py --seg <segment_name> <output_file>
```

**Parameters:**
- `--seg segment_name`: Segment identifier (e.g., `.text`, `.data`, `.rdata`, `.rsrc`)
- `output_file`: Destination file path

**Common Segments:**

| Segment Name | Content | Typical Use |
|--------------|---------|-------------|
| `.text` | Executable code | Extracting all program logic |
| `.data` | Initialized data | Dumping global variables |
| `.rdata` | Read-only data | Extracting string tables, constants |
| `.rsrc` | Resources | Exporting embedded files, icons |

Sources: [TOOLS.md:51-52]()

### Function Export

Exports the binary representation of a single function. The tool determines the function's boundaries using IDA's function analysis and extracts all bytes within that range.

**Syntax:**
```bash
python tools/exec_ida.py target.i64 --tool dump.py --func <function_addr> <output_file>
```

**Parameters:**
- `--func function_addr`: Function start address in hexadecimal
- `output_file`: Destination file path

**Use Cases:**
- Extracting individual algorithms for reimplementation
- Isolating suspicious functions for sandboxed execution
- Comparing function implementations across samples
- Creating training data for ML-based analysis

Sources: [TOOLS.md:54-55]()

---

## Command-Line Interface

```mermaid
graph LR
    subgraph "Command Structure"
        Exec["exec_ida.py"]
        Database["target.i64"]
        Tool["--tool dump.py"]
        
        subgraph "Mode Selection"
            ModeA["Address Range:<br/>addr size output"]
            ModeB["Segment:<br/>--seg name output"]
            ModeC["Function:<br/>--func addr output"]
        end
    end
    
    subgraph "Execution"
        Parse["Argument Parser"]
        Validate["Validation"]
        Extract["Data Extraction"]
        Write["File Write"]
    end
    
    Exec --> Database
    Database --> Tool
    Tool --> ModeA
    Tool --> ModeB
    Tool --> ModeC
    
    ModeA --> Parse
    ModeB --> Parse
    ModeC --> Parse
    
    Parse --> Validate
    Validate --> Extract
    Extract --> Write
```

**Diagram: Command-Line Argument Processing Flow**

The Dump tool is invoked through `exec_ida.py` with mode-specific arguments. The argument parser determines which export mode to use based on the presence of `--seg` or `--func` flags, defaulting to address range mode if neither is specified.

Sources: [TOOLS.md:43-56]()

---

## Technical Implementation

### IDAPython API Usage

The Dump tool relies on core IDAPython modules for accessing binary data:

**Primary APIs:**

| API Module | Functions Used | Purpose |
|------------|----------------|---------|
| `ida_bytes` | `get_bytes(ea, size)` | Read raw bytes from database |
| `ida_segment` | `get_segm_by_name(name)` | Locate segment by name |
| `ida_segment` | `get_segm_start(seg)`, `get_segm_end(seg)` | Get segment boundaries |
| `ida_funcs` | `get_func(ea)` | Retrieve function metadata |
| `ida_funcs` | `func.start_ea`, `func.end_ea` | Get function address range |

For detailed API documentation, see [Core Modules](#5.1) and [API Function Index](#5.2).

Sources: [TOOLS.md:43-56](), Diagram 4 from high-level architecture

### Data Extraction Process

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant ExecIDA as exec_ida.py
    participant IDA as IDA Pro Process
    participant Dump as dump.py
    participant API as IDAPython API
    participant DB as .i64 Database
    participant FS as File System
    
    CLI->>ExecIDA: "Invoke with args"
    ExecIDA->>IDA: "Launch idat64.exe"
    IDA->>Dump: "Load script"
    
    alt Address Range Mode
        Dump->>API: "get_bytes(addr, size)"
    else Segment Mode
        Dump->>API: "get_segm_by_name(name)"
        API-->>Dump: "segment object"
        Dump->>Dump: "Calculate start/end"
        Dump->>API: "get_bytes(start, size)"
    else Function Mode
        Dump->>API: "get_func(addr)"
        API-->>Dump: "func_t object"
        Dump->>Dump: "size = end_ea - start_ea"
        Dump->>API: "get_bytes(start_ea, size)"
    end
    
    API->>DB: "Read bytes"
    DB-->>API: "Binary data"
    API-->>Dump: "Byte array"
    
    Dump->>FS: "Write to output file"
    FS-->>Dump: "Success"
    Dump-->>IDA: "Return status"
    IDA-->>ExecIDA: "Exit code"
    ExecIDA-->>CLI: "Completion message"
```

**Diagram: Data Extraction Sequence**

This sequence diagram shows the execution flow from command invocation to file output. The tool adapts its API calls based on the selected export mode, but all modes ultimately use `ida_bytes.get_bytes()` to retrieve the actual binary data.

Sources: [TOOLS.md:43-56]()

---

## Output Formats

While the README mentions support for "multiple formats (raw, hex, c_array, python)" [README_EN.md:99](), the documented command-line interface in `TOOLS.md` shows only binary output (`.bin` files). The actual format support depends on the implementation in `tools/dump.py`.

**Expected Format Types:**

| Format | File Extension | Use Case |
|--------|---------------|----------|
| Raw Binary | `.bin` | Direct analysis, reimport into tools |
| Hexadecimal | `.hex` | Human-readable inspection |
| C Array | `.c` / `.h` | Embedding in C/C++ programs |
| Python Bytes | `.py` | Integration with Python scripts |

Sources: [README_EN.md:99](), [TOOLS.md:43-56]()

---

## Integration with Analysis Workflow

```mermaid
graph TB
    subgraph "Analysis Phase"
        Init["init_analysis.py<br/>Create .i64 database"]
        REAI["REAI Analysis<br/>Identify suspicious functions"]
        FindCrypt["FindCrypt<br/>Locate crypto routines"]
        Manual["Manual Analysis<br/>Discover interesting regions"]
    end
    
    subgraph "Export Decision"
        Decision{"What to export?"}
    end
    
    subgraph "Dump Operations"
        DumpFunc["dump.py --func<br/>Export function for<br/>reimplementation"]
        DumpSeg["dump.py --seg<br/>Export segment for<br/>string extraction"]
        DumpAddr["dump.py 0xXXXX size<br/>Export specific region<br/>for external tool"]
    end
    
    subgraph "External Processing"
        Emulator["Emulation<br/>Unicorn, QEMU"]
        Decoder["Custom Decoder<br/>String decryption"]
        Differ["Binary Diffing<br/>Compare variants"]
        MLTrain["ML Training<br/>Feature extraction"]
    end
    
    Init --> REAI
    Init --> FindCrypt
    Init --> Manual
    
    REAI --> Decision
    FindCrypt --> Decision
    Manual --> Decision
    
    Decision -->|"Suspicious function"| DumpFunc
    Decision -->|"String table"| DumpSeg
    Decision -->|"Embedded data"| DumpAddr
    
    DumpFunc --> Emulator
    DumpFunc --> Differ
    DumpSeg --> Decoder
    DumpAddr --> MLTrain
```

**Diagram: Dump Tool in Analysis Workflow**

The Dump tool serves as a bridge between IDA Pro analysis and external processing tools. After identifying interesting code or data through various analysis methods (REAI, FindCrypt, manual inspection), analysts export specific regions for specialized processing that IDA Pro cannot perform natively.

Sources: [README_EN.md:95-100](), Diagram 2 and Diagram 3 from high-level architecture

---

## Practical Examples

### Example 1: Extracting Shellcode

After identifying shellcode at address `0x405000` with size `0x200` bytes during malware analysis:

```bash
python tools/exec_ida.py malware.i64 --tool dump.py 0x405000 0x200 shellcode.bin
```

The extracted `shellcode.bin` can then be analyzed with emulation tools or disassembled in isolation.

### Example 2: Exporting Text Segment

To extract all executable code for pattern matching or similarity analysis:

```bash
python tools/exec_ida.py sample.i64 --tool dump.py --seg .text code_section.bin
```

### Example 3: Dumping Decryption Function

After REAI identifies a function at `0x401500` as "AI_decrypt_config", export it for reimplementation:

```bash
python tools/exec_ida.py malware.i64 --tool dump.py --func 0x401500 decrypt_func.bin
```

This function can be ported to Python or used to decrypt extracted configuration blobs.

### Example 4: Multi-Function Extraction

To extract multiple suspicious functions discovered during analysis:

```bash
# Export C2 communication function
python tools/exec_ida.py trojan.i64 --tool dump.py --func 0x403000 c2_comm.bin

# Export process injection function
python tools/exec_ida.py trojan.i64 --tool dump.py --func 0x404500 inject.bin

# Export anti-debug routine
python tools/exec_ida.py trojan.i64 --tool dump.py --func 0x402100 antidebug.bin
```

Sources: [TOOLS.md:48-55](), [README_EN.md:95-100]()

---

## Use Cases by Analysis Domain

Different analysis methodologies leverage the Dump tool for domain-specific purposes:

| Analysis Type | Typical Export Targets | Purpose |
|--------------|------------------------|---------|
| **Malware Analysis** | C2 communication functions, persistence mechanisms, payload loaders | Isolate malicious components for sandboxed analysis |
| **Vulnerability Research** | Vulnerable functions, input parsers, validation routines | Create PoC exploits, test patches |
| **Protocol Reverse** | Packet serialization/parsing functions, checksum routines | Reimplement protocol for fuzzing |
| **Algorithm Recovery** | Cryptographic functions, compression routines | Port to high-level language for analysis |
| **Deobfuscation** | String decryption functions, unpacking stubs | Automate deobfuscation of similar samples |

For methodology-specific guidance, see [Malware Analysis](#4.1), [Vulnerability Analysis](#4.2), [Protocol Reverse Engineering](#4.3), [Algorithm Recovery](#4.4), and [Deobfuscation](#4.5).

Sources: [README_EN.md:95-100](), Diagram 5 from high-level architecture

---

## Limitations and Considerations

### Address Space Accuracy

The Dump tool exports data as it exists in the IDA database, which may differ from the runtime memory layout due to:
- ASLR (Address Space Layout Randomization) in modern binaries
- Dynamic code modifications (self-modifying code, JIT compilation)
- Memory-mapped resources that aren't fully loaded in the database

### Binary-Only Export

Unlike tools that can export decompiled pseudocode or annotated disassembly, Dump provides only raw binary data. For human-readable code export, use IDA's built-in "Copy to File" features or export decompiled code through the IDA GUI.

### Large Segment Handling

Exporting large segments (e.g., entire `.text` sections of complex binaries) may produce multi-megabyte files. Consider:
- Disk space for output files
- Processing time for external tools consuming these dumps
- Whether targeted function exports would be more efficient

Sources: [TOOLS.md:43-56]()

---

## Relationship to Other Tools

| Tool | Relationship | Workflow Connection |
|------|-------------|---------------------|
| **init_analysis.py** | Prerequisite | Must run first to create `.i64` database that Dump reads |
| **REAI** | Complementary | REAI identifies interesting functions → Dump exports them |
| **FindCrypt** | Complementary | FindCrypt locates crypto routines → Dump extracts them |
| **mkYARA** | Parallel | Both extract code features, but YARA creates signatures while Dump creates binary copies |
| **Export Check** | Unrelated | Analyzes export tables, doesn't interact with Dump |

Sources: [README_EN.md:50-108](), Diagram 3 from high-level architecture

---

## Configuration

The Dump tool inherits its configuration from the parent execution framework:

**Required Configuration:**
- `config.json` must specify valid `idat_path` pointing to IDA Pro executable [README_EN.md:24-32]()

**No Tool-Specific Configuration:**
- Unlike REAI which requires API keys, Dump has no additional configuration requirements
- All behavior is controlled through command-line arguments

For configuration details, see [Configuration Reference](#6).

Sources: [README_EN.md:24-32](), [TOOLS.md:43-56]()

---

# Page: Export Check - DLL Analysis

# Export Check - DLL Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_EN.md](README_EN.md)
- [TOOLS.md](TOOLS.md)

</details>



## Purpose and Scope

Export Check (`export_check.py`) is a specialized analysis tool for detecting anomalous patterns in DLL and executable export tables. It identifies suspicious export functions by analyzing their code size and distribution patterns, which can indicate malicious modifications, backdoored libraries, or hidden functionality.

This document covers the operational behavior, detection methodology, and usage of the Export Check tool. For information about other integrated analysis tools, see [Integrated Analysis Tools](#3). For general malware analysis workflows that leverage this tool, see [Malware Analysis](#4.1).

**Sources:** [README_EN.md:103-108](), [TOOLS.md:60-66]()

---

## Overview

### Export Tables in Windows Binaries

Export tables define the public interface of DLLs and executables, listing functions that can be called by other modules. Legitimate libraries typically exhibit consistent patterns:

- System DLLs contain numerous small wrapper functions
- Application DLLs have predictable function size distributions
- Export sequences follow logical groupings by functionality

Export Check analyzes these patterns to identify deviations that may indicate malicious behavior.

### Anomaly Detection Rationale

Malware authors often inject malicious code into legitimate DLLs by:

1. **Adding backdoor exports** - Large malicious functions inserted among legitimate small exports
2. **Hooking legitimate exports** - Replacing small exports with large hook trampolines
3. **DLL hollowing** - Replacing export implementations while preserving names

These modifications create size-based anomalies: sequences of small legitimate functions interrupted by abnormally large malicious functions.

**Sources:** [README_EN.md:103-108](), [TOOLS.md:60-66]()

---

## Detection Methodology

```mermaid
graph TB
    Start["Start Export Analysis"] --> GetExports["Enumerate Export Table<br/>(ida_entry API)"]
    GetExports --> MeasureFuncs["Measure Each Export Function<br/>(ida_funcs.get_func_size)"]
    
    MeasureFuncs --> BuildProfile["Build Size Profile<br/>Sequence of Functions<br/>with Byte Sizes"]
    
    BuildProfile --> PatternDetect["Pattern Analysis"]
    
    PatternDetect --> CheckSmall["Identify Small Function<br/>Sequences<br/>(< threshold bytes)"]
    CheckSmall --> CheckLarge["Detect Large Functions<br/>Within Small Sequences<br/>(> threshold bytes)"]
    
    CheckLarge --> Anomaly{"Anomaly Found?"}
    
    Anomaly -->|Yes| Report["Flag for Analysis<br/>Large Export Among<br/>Small Exports"]
    Anomaly -->|No| Continue["Continue Scanning"]
    
    Continue --> MoreExports{"More Exports?"}
    MoreExports -->|Yes| MeasureFuncs
    MoreExports -->|No| GenerateReport["Generate Report"]
    
    Report --> GenerateReport
    GenerateReport --> End["End Analysis"]
```

**Detection Logic:**

| Metric | Purpose | Significance |
|--------|---------|--------------|
| Function Size | Measure code bytes for each export | Baseline for comparison |
| Size Distribution | Analyze statistical spread | Identify outliers |
| Sequential Patterns | Detect small-large-small sequences | Flag injection candidates |
| Size Ratios | Compare adjacent function sizes | Quantify anomaly severity |

The tool focuses on **contextual anomalies**: a large function is only flagged if it appears within a sequence of small functions, as this pattern is characteristic of code injection rather than natural API design.

**Sources:** [TOOLS.md:60-66]()

---

## Usage

### Command Line Invocation

Export Check is executed via the `exec_ida.py` wrapper:

```bash
python tools/exec_ida.py target.i64 --tool export_check.py
```

**Parameters:**
- `target.i64` - IDA database file of the DLL or executable to analyze
- `--tool export_check.py` - Specifies the Export Check tool

The tool requires no additional arguments; it automatically analyzes all exports in the loaded binary.

**Sources:** [TOOLS.md:64-66]()

### Integration with Analysis Workflow

```mermaid
sequenceDiagram
    participant AI as "AI Agent"
    participant Exec as "exec_ida.py"
    participant IDA as "IDA Pro"
    participant Tool as "export_check.py"
    participant DB as ".i64 Database"
    
    AI->>Exec: "Execute export_check.py"
    Exec->>IDA: "Launch with target.i64"
    IDA->>DB: "Load database"
    Exec->>Tool: "Run analysis script"
    
    Tool->>DB: "Query export table<br/>(ida_entry.get_entry_qty)"
    DB-->>Tool: "Return export count"
    
    loop "For Each Export"
        Tool->>DB: "Get export address<br/>(ida_entry.get_entry_ordinal)"
        Tool->>DB: "Get function boundaries<br/>(ida_funcs.get_func)"
        Tool->>DB: "Calculate size<br/>(func.end_ea - func.start_ea)"
        DB-->>Tool: "Return size"
    end
    
    Tool->>Tool: "Analyze size patterns"
    Tool->>Tool: "Identify anomalies"
    
    Tool-->>Exec: "Return report"
    Exec-->>AI: "Export analysis results"
```

**Sources:** [TOOLS.md:64-66](), High-level system diagrams

---

## Output Interpretation

### Report Structure

The tool generates a report identifying suspicious exports:

| Field | Description | Example |
|-------|-------------|---------|
| Export Name | Function name from export table | `SecureConnect` |
| Export Address | Virtual address of function | `0x10001234` |
| Function Size | Code size in bytes | `4096` |
| Context | Surrounding function sizes | `[24, 16, 4096, 20, 18]` |
| Anomaly Score | Severity indicator | High/Medium/Low |

### Analysis Priorities

**High Priority** (requires immediate investigation):
- Large function (>1KB) surrounded by small functions (<100 bytes)
- Unusual export names not matching DLL purpose
- Multiple large anomalies in sequence

**Medium Priority** (review recommended):
- Moderate size differences (500-1000 bytes)
- Single outlier in otherwise consistent exports

**Low Priority** (monitor):
- Edge cases near thresholds
- Known legitimate patterns (e.g., initialization functions)

**Sources:** [TOOLS.md:60-66]()

---

## Use Cases

### 1. Malware DLL Analysis

When analyzing suspected malicious DLLs:

```mermaid
graph LR
    Init["Initialize Analysis<br/>init_analysis.py"] --> ExportCheck["Run Export Check<br/>Detect Size Anomalies"]
    
    ExportCheck --> FindCrypt["Run FindCrypt<br/>Check for Crypto in<br/>Large Exports"]
    
    FindCrypt --> REAI["Run REAI<br/>Analyze Flagged<br/>Function Purpose"]
    
    REAI --> Report["Generate Report<br/>Malicious Export<br/>Identification"]
```

**Example Workflow:**
1. Export Check flags `DllGetClassObject` as abnormally large (3KB vs typical 50 bytes)
2. FindCrypt detects RC4 constants in the flagged function
3. REAI analyzes and identifies C2 communication logic
4. Report confirms backdoored DLL

**Sources:** [README_EN.md:103-108]()

### 2. Library Backdoor Detection

Identifying compromised third-party libraries:

- Compare export sizes against known-good versions
- Flag newly added exports with suspicious sizes
- Detect export forwarding anomalies (large trampolines)

### 3. Rootkit Export Hooking

Kernel-mode driver analysis:

- System drivers should have consistent export sizes
- Large exports in kernel drivers warrant investigation
- SSDT hook trampolines appear as large exports

**Sources:** [README_EN.md:103-108](), High-level system diagrams

---

## Technical Implementation

### IDAPython API Dependencies

Export Check relies on these IDAPython modules:

| Module | Functions Used | Purpose |
|--------|---------------|---------|
| `ida_entry` | `get_entry_qty()`, `get_entry_ordinal()`, `get_entry_name()` | Enumerate exports |
| `ida_funcs` | `get_func()`, function boundaries | Measure function sizes |
| `ida_name` | `get_name()` | Resolve export names |
| `idautils` | `Entries()` | Iterate export table |

For detailed API documentation, see [IDAPython API Reference](#5).

**Sources:** Inferred from tool purpose and standard IDAPython patterns

### Database Interaction Model

```mermaid
graph TB
    subgraph "IDA Database (.i64)"
        ExportTable["Export Table<br/>Function Names & Addresses"]
        FuncBounds["Function Boundaries<br/>Start EA, End EA"]
        CodeBytes["Code Segment<br/>Raw Bytes"]
    end
    
    subgraph "export_check.py"
        Enum["Export Enumeration<br/>ida_entry API"]
        Measure["Size Calculation<br/>ida_funcs API"]
        Analyze["Pattern Analysis<br/>Size Sequences"]
    end
    
    ExportTable --> Enum
    Enum --> Measure
    FuncBounds --> Measure
    Measure --> Analyze
    
    Analyze --> Report["Anomaly Report<br/>Flagged Exports"]
```

The tool performs **read-only** database access, querying existing analysis results without modifying the database.

**Sources:** High-level system diagrams, [README_EN.md:103-108]()

---

## Integration with AI Agent Workflow

### Decision Logic

```mermaid
graph TD
    Analysis["AI Agent: Analyze DLL"] --> Type{"Binary Type?"}
    
    Type -->|"DLL/EXE with Exports"| CheckExports["Run Export Check"]
    Type -->|"No Exports"| Skip["Skip Export Analysis"]
    
    CheckExports --> Results{"Anomalies Found?"}
    
    Results -->|"Yes"| Priority["Prioritize Flagged Functions"]
    Results -->|"No"| Standard["Standard Analysis Flow"]
    
    Priority --> REAI["REAI on Anomalous Exports<br/>Understand Purpose"]
    Priority --> FindCrypt["FindCrypt on Large Functions<br/>Detect Crypto"]
    
    REAI --> Classify["Classify: Malicious/Benign"]
    FindCrypt --> Classify
    
    Classify --> Report["Include in Final Report"]
    Standard --> Report
    Skip --> Report
```

**When to Use:**
- Analyzing DLLs from unknown sources
- Investigating system library modifications
- Scanning for backdoored components
- Kernel driver analysis

**When to Skip:**
- Executables without exports (most EXEs)
- Static libraries (.lib files)
- Resource-only DLLs

**Sources:** High-level system diagrams, [README_EN.md:103-108]()

---

## Limitations and Considerations

### False Positives

Legitimate scenarios that may trigger anomalies:

| Scenario | Reason | Mitigation |
|----------|--------|-----------|
| Initialization functions | Larger than typical exports | Check function name patterns |
| Template instantiations | C++ code expansion | Analyze function purpose |
| Error handling wrappers | Exception handling code | Verify call patterns |
| Plugin interfaces | Complex registration logic | Review API documentation |

### Detection Blind Spots

Export Check does not detect:
- **Same-size replacements** - Malicious code matching original function size
- **Internal modifications** - Changes to non-exported functions
- **Import table manipulation** - IAT hooking
- **Dynamic export resolution** - Runtime-generated export tables

For comprehensive analysis, combine with:
- [FindCrypt](#3.2) for cryptographic backdoors
- [REAI](#3.1) for semantic function analysis
- [Malware Analysis methodology](#4.1) for behavioral patterns

**Sources:** [README_EN.md:103-108](), High-level system diagrams

---

## Example Analysis Scenario

### Backdoored System DLL Detection

**Target:** `ws2_32.dll` (Windows Sockets API)

**Step 1: Run Export Check**
```bash
python tools/exec_ida.py ws2_32.i64 --tool export_check.py
```

**Step 2: Review Results**
```
[!] Anomaly Detected:
Export: WSAStartup
Address: 0x180001000
Size: 150 bytes (Expected: ~50 bytes)
Context: [recv: 45 bytes, send: 48 bytes, WSAStartup: 150 bytes, connect: 52 bytes]

[!] Anomaly Detected:
Export: WSAConnect
Address: 0x180001100  
Size: 2048 bytes (Expected: ~100 bytes)
Context: [bind: 60 bytes, listen: 45 bytes, WSAConnect: 2048 bytes, accept: 58 bytes]
```

**Step 3: Deep Analysis**
```bash
# Analyze anomalous function
python tools/exec_ida.py ws2_32.i64 --tool reai.py 0x180001100 analyze

# Check for crypto constants
python tools/exec_ida.py ws2_32.i64 --tool findcrypt.py
```

**Step 4: Interpretation**
- WSAConnect contains 2KB of unexpected code
- FindCrypt detects XOR cipher in the function
- REAI identifies "C2 beacon initialization"
- **Conclusion:** Backdoored DLL with C2 capability

**Sources:** [README_EN.md:103-108](), [TOOLS.md:64-66]()

---

## Summary

Export Check provides automated detection of size-based anomalies in export tables, serving as an efficient triage tool for DLL analysis. By identifying functions that deviate from expected patterns, it enables analysts to focus investigation efforts on the most suspicious code regions.

**Key Capabilities:**
- Automated export table enumeration
- Size-based anomaly detection  
- Pattern analysis across export sequences
- Integration with REAI and FindCrypt for deep analysis

**Best Practices:**
- Run early in DLL analysis workflow
- Investigate high-priority anomalies first
- Combine with semantic analysis (REAI) for confirmation
- Cross-reference with known-good library versions

For related analysis techniques, see [Malware Analysis](#4.1) and [Library Analysis](#4.10).

**Sources:** [README_EN.md:103-108](), [TOOLS.md:60-66](), High-level system diagrams

---

# Page: Analysis Methodologies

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

# Page: Malware Analysis

# Malware Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [analysis/malware-analysis.md](analysis/malware-analysis.md)

</details>



This document provides a systematic methodology for analyzing malicious software using IDA-Skill. It covers rapid classification, behavioral identification, and IOC (Indicator of Compromise) extraction workflows specific to malware reverse engineering.

**Scope**: This guide focuses on static analysis of malware samples to understand their capabilities, persistence mechanisms, anti-analysis techniques, and command-and-control infrastructure. For vulnerability discovery in malicious or benign software, see [Vulnerability Analysis](#4.2). For protocol analysis of C2 communications, see [Protocol Reverse Engineering](#4.3). For deobfuscating packed malware, see [Deobfuscation](#4.5).

**Sources**: [analysis/malware-analysis.md:1-32]()

## Analysis Workflow

Malware analysis in IDA-Skill follows a three-phase approach: rapid classification, deep analysis, and behavioral attribution. The workflow leverages both automated tools and manual IDAPython scripting.

```mermaid
graph TD
    Init["init_analysis.py<br/>Initialize Sample"] --> BaseData["Baseline Data<br/>analysis.txt<br/>imports.txt<br/>strings_use_subagent_to_analyse.txt"]
    
    BaseData --> QuickClass["Quick Classification Phase"]
    
    QuickClass --> StringScan["String Extraction<br/>ida_strlist.get_strlist_item()<br/>idc.get_strlit_contents()"]
    QuickClass --> ImportScan["Import Table Analysis<br/>idautils.Names()<br/>idautils.XrefsTo()"]
    QuickClass --> CryptoScan["Crypto Detection<br/>findcrypt.py<br/>ida_bytes.bin_search()"]
    
    StringScan --> Classification["Malware Classification<br/>Ransomware/RAT/Dropper/etc"]
    ImportScan --> Classification
    CryptoScan --> Classification
    
    Classification --> DeepAnalysis["Deep Analysis Phase"]
    
    DeepAnalysis --> EntryPoint["Entry Point Localization<br/>idc.get_inf_attr(INF_START_EA)"]
    DeepAnalysis --> APITrace["API Call Tracing<br/>idautils.XrefsTo()<br/>idc.is_call_insn()"]
    DeepAnalysis --> Decompile["Function Decompilation<br/>ida_hexrays.decompile()"]
    DeepAnalysis --> CallChain["Call Chain Analysis<br/>reai.py --mode topology"]
    
    EntryPoint --> BehaviorID["Behavioral Attribution"]
    APITrace --> BehaviorID
    Decompile --> BehaviorID
    CallChain --> BehaviorID
    
    BehaviorID --> ProcInject["Process Injection Detection"]
    BehaviorID --> Persist["Persistence Detection"]
    BehaviorID --> AntiDebug["Anti-Debug Detection"]
    BehaviorID --> Network["C2 Communication Detection"]
    BehaviorID --> FileOps["File Operations Detection"]
    
    ProcInject --> IOC["IOC Extraction<br/>mkyara.py"]
    Persist --> IOC
    AntiDebug --> IOC
    Network --> IOC
    FileOps --> IOC
    
    IOC --> Report["Analysis Report"]
```

**Sources**: [SKILL.md:29-49](), [analysis/malware-analysis.md:5-12](), [analysis/malware-analysis.md:14-21]()

## Quick Classification Techniques

The first phase involves rapid triage to categorize the malware sample. This leverages the baseline data generated by `init_analysis.py`.

### String Analysis

| Objective | Methodology | Key API Functions |
|-----------|-------------|-------------------|
| Extract strings | Iterate string list, filter for URLs/IPs/paths | `ida_strlist.get_strlist_item()`, `idc.get_strlit_contents()` |
| Identify C2 indicators | Search for domain patterns, IP addresses | `ida_bytes.bin_search()` for pattern matching |
| Locate file paths | Find dropped file locations, registry keys | `idautils.Strings()` for iteration |

**Important**: The file `strings_use_subagent_to_analyse.txt` typically contains thousands of entries. Direct reading consumes excessive tokens. Instead, use targeted queries via IDAPython or grep-based filtering [SKILL.md:50-62]().

**Example workflow**:
```python
# Execute via exec_ida.py
for s in idautils.Strings():
    content = idc.get_strlit_contents(s.ea)
    if b'http://' in content or b'https://' in content:
        print(f"{hex(s.ea)}: {content}")
```

**Sources**: [analysis/malware-analysis.md:5-12](), [SKILL.md:50-62]()

### Import Table Analysis

| Objective | Methodology | Key API Functions |
|-----------|-------------|-------------------|
| Check imported functions | Identify suspicious APIs (network/injection/persistence) | `idautils.Names()`, `idautils.XrefsTo()` |
| Map API to behavior | Correlate imports with malware capabilities | `idc.get_name_ea_simple()` |
| Find indirect calls | Trace dynamic API resolution (GetProcAddress) | `idautils.XrefsTo(GetProcAddress_ea)` |

Common suspicious imports indicate specific capabilities:

| Import Pattern | Likely Behavior |
|----------------|-----------------|
| `VirtualAllocEx`, `WriteProcessMemory`, `CreateRemoteThread` | Process injection |
| `RegSetValueEx`, `CreateService` | Persistence mechanism |
| `IsDebuggerPresent`, `NtQueryInformationProcess` | Anti-debugging |
| `WSAStartup`, `connect`, `InternetOpen` | Network communication |
| `CryptEncrypt`, `CryptDecrypt` | Encryption/Ransomware |

**Sources**: [analysis/malware-analysis.md:5-12](), [SKILL.md:36-41]()

### Cryptographic Identification

| Objective | Methodology | Key API Functions |
|-----------|-------------|-------------------|
| Detect encryption | Search for crypto constants (S-boxes, MD5 init values) | `ida_bytes.bin_search()` |
| Identify algorithms | Use signature-based detection | `findcrypt.py` tool |
| Extract keys | Locate key material in data sections | `ida_bytes.get_bytes()` |

The `findcrypt.py` tool automates detection of common algorithms (AES, DES, RC4, MD5, SHA1, SHA256, CRC32, Base64) by searching for characteristic constants [SKILL.md:109]().

**Example usage**:
```cmd
python skills/ida/tools/exec_ida.py sample.i64 --file tools/findcrypt.py
```

**Sources**: [analysis/malware-analysis.md:5-12](), [SKILL.md:109]()

### YARA Signature Generation

| Objective | Methodology | Key API Functions |
|-----------|-------------|-------------------|
| Generate signatures | Extract code patterns from key functions | `mkyara.py` tool |
| Create detection rules | Build YARA rules for malware family identification | N/A (external tool) |

After identifying characteristic functions, generate YARA rules for detection using `mkyara.py` [SKILL.md:111]().

**Sources**: [analysis/malware-analysis.md:5-12](), [SKILL.md:111]()

## Deep Analysis Methods

The second phase involves detailed reverse engineering of the malware's core logic.

### Entry Point Localization

| Objective | Methodology | Key API Functions |
|-----------|-------------|-------------------|
| Locate entry point | Start from main/WinMain/DllMain | `idc.get_inf_attr(INF_START_EA)` |
| Identify initialization | Trace early execution flow | `idautils.XrefsFrom()` |

**Analysis strategy**: Follow the top-down approach outlined in [SKILL.md:29-34](). Start from the Original Entry Point (OEP), identify the main function, then trace into functionality-specific subroutines.

```python
# Get entry point
oep = idc.get_inf_attr(idc.INF_START_EA)
print(f"Entry Point: {hex(oep)}")

# Decompile entry point function
try:
    cfunc = ida_hexrays.decompile(oep)
    print(cfunc)
except:
    print("Decompilation failed")
```

**Sources**: [analysis/malware-analysis.md:14-21](), [SKILL.md:29-34]()

### API Call Tracing

| Objective | Methodology | Key API Functions |
|-----------|-------------|-------------------|
| Track API usage | Find cross-references to imported functions | `idautils.XrefsTo()`, `idc.is_call_insn()` |
| Build call graph | Map function-to-function relationships | `idautils.XrefsFrom()` |

This technique identifies where specific Windows APIs are invoked, revealing the malware's operational flow.

```python
# Find all calls to CreateFileW
api_ea = idc.get_name_ea_simple("CreateFileW")
if api_ea != idc.BADADDR:
    for xref in idautils.XrefsTo(api_ea):
        caller_func = ida_funcs.get_func(xref.frm)
        if caller_func:
            print(f"{hex(caller_func.start_ea)}: {idc.get_func_name(caller_func.start_ea)}")
```

**Sources**: [analysis/malware-analysis.md:14-21](), [SKILL.md:98-100]()

### Function Decompilation

| Objective | Methodology | Key API Functions |
|-----------|-------------|-------------------|
| Obtain pseudocode | Decompile functions to understand logic | `ida_hexrays.decompile()` |
| Analyze control flow | Review branching and loops | Direct inspection of decompiled output |

The Hex-Rays decompiler provides high-level pseudocode representation, making complex logic easier to understand [SKILL.md:91-92]().

```python
# Decompile a function
func_ea = 0x401000  # Example address
cfunc = ida_hexrays.decompile(func_ea)
print(cfunc)
```

**Sources**: [analysis/malware-analysis.md:14-21](), [SKILL.md:91-92]()

### Recursive Call Chain Analysis

| Objective | Methodology | Key API Functions |
|-----------|-------------|-------------------|
| Auto-analyze call chains | Recursively analyze function dependencies | `reai.py` script |
| Semantic understanding | Use LLM to interpret function purposes | `reai.py --mode analyze` |

The REAI tool provides automated semantic analysis with topology mapping [SKILL.md:108]().

**Example usage**:
```cmd
# Analyze function at 0x401000 and its call chain
python skills/ida/tools/exec_ida.py sample.i64 --file tools/reai.py --args "--mode topology --address 0x401000 --depth 3"
```

**Sources**: [analysis/malware-analysis.md:14-21](), [SKILL.md:108]()

## Behavioral Feature Identification

The third phase maps reverse-engineered code to known malware behaviors.

```mermaid
graph LR
    subgraph "Process Injection"
        VirtualAllocEx["VirtualAllocEx"]
        WriteProcessMemory["WriteProcessMemory"]
        CreateRemoteThread["CreateRemoteThread"]
        QueueUserAPC["QueueUserAPC"]
    end
    
    subgraph "Persistence Mechanisms"
        RegSetValueEx["RegSetValueEx<br/>HKLM\\Software\\Microsoft\\<br/>Windows\\CurrentVersion\\Run"]
        CreateService["CreateService<br/>Service Installation"]
        schtasks["schtasks.exe<br/>Scheduled Tasks"]
        WMI["WMI Event Subscription"]
    end
    
    subgraph "Anti-Debug Techniques"
        IsDebuggerPresent["IsDebuggerPresent"]
        NtQueryInformationProcess["NtQueryInformationProcess<br/>ProcessDebugPort"]
        CheckRemoteDebugger["CheckRemoteDebuggerPresent"]
        SEH["SEH Exception Checks"]
    end
    
    subgraph "Network Communication"
        WSAStartup["WSAStartup"]
        connect["connect"]
        InternetOpen["InternetOpen/InternetOpenUrl"]
        HttpSendRequest["HttpSendRequest"]
    end
    
    subgraph "File Operations"
        CreateFile["CreateFile"]
        DeleteFile["DeleteFile"]
        MoveFile["MoveFile/MoveFileEx"]
        WriteFile["WriteFile"]
    end
```

**Sources**: [analysis/malware-analysis.md:23-32]()

### Process Injection Detection

| Objective | Methodology | Key API Functions |
|-----------|-------------|-------------------|
| Find injection APIs | Locate VirtualAllocEx/WriteProcessMemory/CreateRemoteThread | `idautils.XrefsTo()` |
| Identify injection technique | Analyze parameter patterns | Function decompilation + API tracing |

Common injection patterns:
- **Classic Injection**: `VirtualAllocEx` → `WriteProcessMemory` → `CreateRemoteThread`
- **APC Injection**: `VirtualAllocEx` → `WriteProcessMemory` → `QueueUserAPC`
- **Process Hollowing**: `CreateProcess` (suspended) → `NtUnmapViewOfSection` → `VirtualAllocEx` → `WriteProcessMemory` → `SetThreadContext` → `ResumeThread`

```python
# Find VirtualAllocEx usage
vae_ea = idc.get_name_ea_simple("VirtualAllocEx")
for xref in idautils.XrefsTo(vae_ea):
    print(f"VirtualAllocEx called from: {hex(xref.frm)}")
    # Decompile caller to analyze injection pattern
    caller_func = ida_funcs.get_func(xref.frm)
    if caller_func:
        cfunc = ida_hexrays.decompile(caller_func.start_ea)
        print(cfunc)
```

**Sources**: [analysis/malware-analysis.md:23-32]()

### Persistence Detection

| Objective | Methodology | Key API Functions |
|-----------|-------------|-------------------|
| Locate persistence mechanisms | Find RegSetValueEx/CreateService/schtasks | `idc.get_name_ea_simple()` |
| Extract registry keys | Analyze parameters to registry APIs | Decompilation + constant tracing |

Common persistence locations:
- Registry Run keys: `HKLM\Software\Microsoft\Windows\CurrentVersion\Run`
- Services: Created via `CreateService` API
- Scheduled tasks: Executed via `schtasks.exe` or Task Scheduler COM interface
- WMI event subscriptions

```python
# Find RegSetValueEx calls
reg_ea = idc.get_name_ea_simple("RegSetValueExW")
for xref in idautils.XrefsTo(reg_ea):
    print(f"Registry modification at: {hex(xref.frm)}")
```

**Sources**: [analysis/malware-analysis.md:23-32]()

### Anti-Debug Detection

| Objective | Methodology | Key API Functions |
|-----------|-------------|-------------------|
| Identify debugger checks | Find IsDebuggerPresent/NtQueryInformationProcess | `idautils.XrefsTo()` |
| Locate timing checks | Search for GetTickCount/rdtsc patterns | `ida_bytes.bin_search()` for instruction patterns |

Common anti-debug techniques:
- **API-based**: `IsDebuggerPresent`, `CheckRemoteDebuggerPresent`, `NtQueryInformationProcess`
- **PEB-based**: Direct PEB access to check `BeingDebugged` flag
- **Timing-based**: `GetTickCount`, `QueryPerformanceCounter`, `rdtsc` instruction
- **Exception-based**: SEH (Structured Exception Handling) abuse

```python
# Find IsDebuggerPresent usage
idp_ea = idc.get_name_ea_simple("IsDebuggerPresent")
for xref in idautils.XrefsTo(idp_ea):
    print(f"Anti-debug check at: {hex(xref.frm)}")
```

**Sources**: [analysis/malware-analysis.md:23-32]()

### Network Communication Detection

| Objective | Methodology | Key API Functions |
|-----------|-------------|-------------------|
| Identify C2 infrastructure | Find WSAStartup/connect/InternetOpen | `idautils.XrefsTo()` |
| Extract URLs/IPs | Analyze connection parameters | String analysis + data tracing |

Network communication patterns:
- **Socket-based**: `WSAStartup` → `socket` → `connect`
- **HTTP-based**: `InternetOpen` → `InternetOpenUrl` → `HttpSendRequest`
- **DNS tunneling**: Abnormal DNS query patterns
- **Custom protocols**: Raw socket usage with proprietary protocols

```python
# Find WSAStartup to identify networking code
wsa_ea = idc.get_name_ea_simple("WSAStartup")
for xref in idautils.XrefsTo(wsa_ea):
    caller_func = ida_funcs.get_func(xref.frm)
    print(f"Network initialization in: {idc.get_func_name(caller_func.start_ea)}")
```

**Sources**: [analysis/malware-analysis.md:23-32]()

### File Operations Detection

| Objective | Methodology | Key API Functions |
|-----------|-------------|-------------------|
| Track file modifications | Find CreateFile/DeleteFile/MoveFile | `idautils.XrefsTo()` |
| Identify ransomware behavior | Correlate file ops with encryption | Cross-reference with crypto APIs |

File operation patterns:
- **Ransomware**: `FindFirstFile` → `CreateFile` → `CryptEncrypt` → `WriteFile` → `DeleteFile` (original)
- **Data theft**: `CreateFile` → `ReadFile` → network transmission
- **Dropper**: `CreateFile` → `WriteFile` (embedded payload)
- **Log collection**: `FindFirstFile` → `CreateFile` → `ReadFile` → exfiltration

```python
# Find CreateFileW usage
cf_ea = idc.get_name_ea_simple("CreateFileW")
for xref in idautils.XrefsTo(cf_ea):
    print(f"File operation at: {hex(xref.frm)}")
```

**Sources**: [analysis/malware-analysis.md:23-32]()

## Tool Integration for Malware Analysis

The following table maps malware analysis objectives to IDA-Skill tools:

| Analysis Objective | Recommended Tool | Usage |
|-------------------|------------------|-------|
| Initial triage | `init_analysis.py` | Generate baseline data (imports, strings, entry point) |
| Semantic function analysis | `reai.py` | LLM-based function purpose identification |
| Cryptographic detection | `findcrypt.py` | Identify encryption algorithms via constants |
| Signature generation | `mkyara.py` | Create YARA rules from code patterns |
| Memory dumping | `dump.py` | Extract embedded payloads or configuration |
| DLL export analysis | `export_check.py` | Detect anomalous export table entries |
| Custom scripting | `exec_ida.py` | Execute ad-hoc IDAPython analysis code |

**Example integrated workflow**:

```cmd
# Step 1: Initialize analysis
python skills/ida/tools/init_analysis.py malware.exe ./output

# Step 2: Detect cryptography
python skills/ida/tools/exec_ida.py output/malware.i64 --file tools/findcrypt.py

# Step 3: Analyze key functions with AI
python skills/ida/tools/exec_ida.py output/malware.i64 --file tools/reai.py --args "--mode analyze --address 0x401500"

# Step 4: Generate YARA signature
python skills/ida/tools/exec_ida.py output/malware.i64 --file tools/mkyara.py --args "--start 0x401000 --end 0x401500"

# Step 5: Dump configuration data
python skills/ida/tools/exec_ida.py output/malware.i64 --file tools/dump.py --args "--address 0x403000 --size 0x1000"
```

**Sources**: [SKILL.md:106-113](), [analysis/malware-analysis.md:1-32]()

## Analysis Output Requirements

When documenting malware analysis results, include the following information [SKILL.md:63-67]():

1. **Key Function Registry**: Record addresses, names, and purposes of critical functions
2. **Call Relationship Mapping**: Document function invocation hierarchies and data flows
3. **Suspicious Logic Annotations**: Flag anti-analysis techniques, obfuscated code, or unusual patterns
4. **Cryptographic Details**: If encryption/obfuscation is present, identify algorithms and extract keys
5. **IOC Extraction**: List URLs, IPs, file paths, registry keys, and mutex names
6. **Behavioral Summary**: Categorize capabilities (injection, persistence, C2, etc.)

**Example output structure**:
```
MALWARE ANALYSIS REPORT
=======================

1. SAMPLE METADATA
   - SHA256: [hash]
   - Type: Ransomware
   - Packer: None detected

2. KEY FUNCTIONS
   - 0x401000 (main_init): Initialization, anti-debug checks
   - 0x401500 (encrypt_files): File encryption routine (AES-256)
   - 0x402000 (c2_beacon): C2 communication via HTTPS

3. BEHAVIORAL CAPABILITIES
   - Process injection: CreateRemoteThread technique detected at 0x403000
   - Persistence: Registry Run key modification at 0x401200
   - Anti-debug: IsDebuggerPresent check at 0x401050
   - Network: HTTPS C2 to hxxps://malicious[.]com at 0x402100
   - File ops: Recursive file encryption at 0x401500

4. CRYPTOGRAPHIC ANALYSIS
   - Algorithm: AES-256-CBC (detected via FindCrypt)
   - Key derivation: PBKDF2 with hardcoded salt at 0x405000
   - S-box location: 0x406000

5. IOCS
   - URL: hxxps://malicious[.]com/gate.php
   - Registry: HKLM\Software\Microsoft\Windows\CurrentVersion\Run\SystemUpdate
   - File: C:\ProgramData\sysupdate.exe
   - Mutex: Global\MalwareMutex123
```

**Sources**: [SKILL.md:63-67]()

---

# Page: Vulnerability Analysis

# Vulnerability Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [analysis/vulnerability-analysis.md](analysis/vulnerability-analysis.md)

</details>



## Purpose and Scope

This document provides systematic guidance for identifying and analyzing security vulnerabilities in binary executables using IDA-Skill. The focus is on discovering exploitable weaknesses through static analysis, including memory safety issues (buffer overflows, use-after-free, integer overflows) and logic flaws (authentication bypass, race conditions, command injection).

For analyzing malicious software behavior, see [Malware Analysis](#4.1). For deobfuscating protected code before vulnerability analysis, see [Deobfuscation](#4.5). For general reverse engineering techniques, see [Common Techniques](#4.11).

**Key Capabilities:**
- Attack surface mapping through import table analysis
- Dangerous function call identification
- Data flow tracking from input sources to sinks
- Memory operation validation
- Control flow analysis for logic flaws

Sources: [SKILL.md:115-130](), [analysis/vulnerability-analysis.md:1-30]()

## Vulnerability Analysis Workflow

The vulnerability analysis process follows a structured approach to systematically identify security weaknesses in binaries.

```mermaid
graph TB
    Init["Initialize Analysis<br/>(init_analysis.py)"]
    
    Init --> Review["Review Initial Outputs"]
    
    Review --> Imports["Analyze imports.txt<br/>Identify API Categories"]
    Review --> Exports["Analyze analysis.txt<br/>Review Export Functions"]
    Review --> Strings["Search strings for<br/>Sensitive Operations"]
    
    Imports --> InputAPIs["Input APIs:<br/>recv, fread, scanf<br/>ReadFile, InternetReadFile"]
    Imports --> DangerAPIs["Dangerous APIs:<br/>strcpy, sprintf, memcpy<br/>gets, strcat, vsprintf"]
    Imports --> AllocAPIs["Allocation APIs:<br/>malloc, calloc, realloc<br/>HeapAlloc, VirtualAlloc"]
    
    InputAPIs --> TraceFlow["Data Flow Analysis"]
    DangerAPIs --> TraceFlow
    AllocAPIs --> TraceFlow
    
    TraceFlow --> ExecIDA["exec_ida.py:<br/>idautils.XrefsTo()<br/>Track call sites"]
    
    ExecIDA --> Decompile["ida_hexrays.decompile()<br/>Analyze each call site"]
    
    Decompile --> CheckBounds["Check Boundary Validation"]
    Decompile --> CheckSize["Check Size Calculations"]
    Decompile --> CheckAuth["Check Authorization Logic"]
    
    CheckBounds --> Vuln{Vulnerability<br/>Detected?}
    CheckSize --> Vuln
    CheckAuth --> Vuln
    
    Vuln -->|Yes| Document["Document:<br/>- Address<br/>- Type<br/>- Exploitability"]
    Vuln -->|No| NextTarget["Next Target Function"]
    
    NextTarget --> TraceFlow
    Document --> Report["Generate Report"]
```

**Analysis Phases:**

| Phase | Objective | Key Actions |
|-------|-----------|-------------|
| 1. Initialization | Generate baseline data | Run `init_analysis.py`, review `imports.txt` and `analysis.txt` |
| 2. Attack Surface Mapping | Identify entry points | Locate input APIs, network functions, file operations |
| 3. Sink Identification | Find dangerous operations | Search for memory operations, format strings, system calls |
| 4. Data Flow Tracing | Track tainted data | Use `idautils.XrefsTo()` and `ida_hexrays.decompile()` |
| 5. Validation Analysis | Check security controls | Examine boundary checks, size limits, authentication |
| 6. Exploitation Assessment | Determine exploitability | Evaluate control over inputs, constraints, mitigations |

Sources: [analysis/vulnerability-analysis.md:1-30](), [SKILL.md:29-68]()

## Attack Surface Identification

Attack surface identification maps all potential entry points where untrusted data enters the application.

### Input Source Categories

```mermaid
graph LR
    Binary["Target Binary"]
    
    Binary --> Network["Network Input"]
    Binary --> File["File Input"]
    Binary --> User["User Input"]
    Binary --> IPC["IPC Input"]
    Binary --> Registry["Registry Input"]
    
    Network --> NetworkAPIs["recv<br/>recvfrom<br/>WSARecv<br/>InternetReadFile<br/>HttpSendRequest"]
    
    File --> FileAPIs["fread<br/>ReadFile<br/>fgets<br/>fscanf<br/>fgetc"]
    
    User --> UserAPIs["scanf<br/>gets<br/>getchar<br/>cin<br/>CommandLineToArgvW"]
    
    IPC --> IPCAPIs["ReadProcessMemory<br/>PeekNamedPipe<br/>ReceiveMessage<br/>WM_COPYDATA"]
    
    Registry --> RegAPIs["RegQueryValueEx<br/>RegGetValue<br/>RegEnumKeyEx"]
    
    NetworkAPIs --> XRef["idautils.XrefsTo()<br/>Find all call sites"]
    FileAPIs --> XRef
    UserAPIs --> XRef
    IPCAPIs --> XRef
    RegAPIs --> XRef
```

### Locating Input Functions

Use `exec_ida.py` with the following approach:

**Step 1: Identify import addresses**
```python
# Get address of dangerous input function
recv_ea = idc.get_name_ea_simple("recv")
ReadFile_ea = idc.get_name_ea_simple("ReadFile")
fread_ea = idc.get_name_ea_simple("fread")
```

**Step 2: Find all callers**
```python
# Find all functions calling recv
for xref in idautils.XrefsTo(recv_ea):
    caller_ea = xref.frm
    func = ida_funcs.get_func(caller_ea)
    if func:
        print(f"Caller: {hex(func.start_ea)} - {idc.get_func_name(func.start_ea)}")
```

**Step 3: Analyze call context**
```python
# Decompile to see how input is handled
cfunc = ida_hexrays.decompile(func.start_ea)
if cfunc:
    print(cfunc)
```

Sources: [analysis/vulnerability-analysis.md:5-11](), [SKILL.md:85-100]()

## Memory Safety Vulnerabilities

Memory safety issues arise when memory operations lack proper bounds checking or size validation.

### Vulnerability Type Matrix

| Vulnerability Type | Dangerous Functions | Detection Method | Key IDAPython APIs |
|-------------------|---------------------|------------------|-------------------|
| Stack Buffer Overflow | `strcpy`, `gets`, `sprintf`, `strcat` | Find calls without length checks | `idautils.XrefsTo()`, `ida_frame.get_frame()` |
| Heap Buffer Overflow | `memcpy`, `strcpy` after `malloc` | Verify allocation size vs copy size | `ida_hexrays.decompile()` |
| Format String | `printf`, `sprintf`, `fprintf`, `snprintf` | Check if format string is user-controlled | `ida_hexrays.decompile()`, `idautils.XrefsTo()` |
| Use-After-Free | Any access after `free`, `delete` | Track pointer usage post-deallocation | `ida_hexrays.decompile()` |
| Integer Overflow | Arithmetic before `malloc`, `memcpy` | Find unchecked multiplication/addition | `ida_hexrays.decompile()` |
| Double Free | Multiple `free` calls on same pointer | Track free operations | `ida_hexrays.decompile()` |

### Buffer Overflow Detection Workflow

```mermaid
graph TB
    Start["Start Buffer Overflow Analysis"]
    
    Start --> FindDanger["Find Dangerous Function Calls<br/>idc.get_name_ea_simple('strcpy')<br/>idc.get_name_ea_simple('sprintf')<br/>idc.get_name_ea_simple('memcpy')"]
    
    FindDanger --> EnumXrefs["Enumerate Call Sites<br/>idautils.XrefsTo(func_ea)"]
    
    EnumXrefs --> GetFunc["Get Containing Function<br/>ida_funcs.get_func(xref.frm)"]
    
    GetFunc --> Decompile["Decompile Function<br/>ida_hexrays.decompile(func.start_ea)"]
    
    Decompile --> AnalyzeParams["Analyze Parameters"]
    
    AnalyzeParams --> CheckDest["Check Destination Buffer"]
    AnalyzeParams --> CheckSrc["Check Source Buffer"]
    AnalyzeParams --> CheckLen["Check Length Parameter"]
    
    CheckDest --> DestAlloc["Trace Buffer Allocation<br/>Look for local variable<br/>or malloc/alloca call"]
    
    CheckSrc --> SrcOrigin["Trace Source Origin<br/>Is it from user input?<br/>Network data?"]
    
    CheckLen --> LenValidation["Check Length Validation<br/>Is size checked?<br/>Against what limit?"]
    
    DestAlloc --> Compare["Compare:<br/>Destination Size<br/>vs<br/>Source Size/Length"]
    SrcOrigin --> Compare
    LenValidation --> Compare
    
    Compare --> Vulnerable{Size Mismatch<br/>or<br/>Missing Check?}
    
    Vulnerable -->|Yes| ExploitCheck["Assess Exploitability:<br/>- Control over source?<br/>- Sufficient overflow?<br/>- Mitigations present?"]
    
    Vulnerable -->|No| NextCall["Next Call Site"]
    
    ExploitCheck --> Document["Document Vulnerability:<br/>- Address<br/>- Function name<br/>- Buffer sizes<br/>- PoC scenario"]
    
    NextCall --> EnumXrefs
```

### Stack Frame Analysis for Buffer Overflows

When analyzing local buffer overflows, examine the stack frame structure:

```python
# Get function's stack frame
func = ida_funcs.get_func(ea)
frame = ida_frame.get_frame(func)

# Enumerate local variables
if frame:
    for i in range(ida_struct.get_struc_size(frame)):
        member = ida_struct.get_member(frame, i)
        if member:
            name = ida_struct.get_member_name(member.id)
            size = ida_struct.get_member_size(member)
            print(f"Local var: {name}, size: {size}")
```

This reveals the actual allocation size of stack buffers, which can be compared against copy operations.

Sources: [analysis/vulnerability-analysis.md:13-21](), [SKILL.md:85-105]()

## Logic Vulnerabilities

Logic vulnerabilities involve flaws in the program's decision-making or state management rather than memory corruption.

### Logic Vulnerability Categories

```mermaid
graph TB
    LogicVuln["Logic Vulnerabilities"]
    
    LogicVuln --> Auth["Authentication Bypass"]
    LogicVuln --> Race["Race Conditions"]
    LogicVuln --> Inject["Command/Code Injection"]
    LogicVuln --> Authz["Authorization Issues"]
    LogicVuln --> Crypto["Cryptographic Flaws"]
    
    Auth --> AuthChecks["Find authentication functions:<br/>- Login routines<br/>- Token validation<br/>- Session checks"]
    AuthChecks --> AuthAnalyze["ida_hexrays.decompile()<br/>Look for:<br/>- Early returns<br/>- Default allow<br/>- Weak comparisons"]
    
    Race --> RacePattern["TOCTOU Pattern:<br/>Time-Of-Check to<br/>Time-Of-Use"]
    RacePattern --> RaceAPIs["File operations:<br/>access() then open()<br/>stat() then read()"]
    RaceAPIs --> RaceXref["idautils.XrefsTo()<br/>Track file path usage"]
    
    Inject --> InjectionAPIs["system()<br/>popen()<br/>exec()<br/>ShellExecute()<br/>CreateProcess()"]
    InjectionAPIs --> InjectionXref["idautils.XrefsTo()<br/>Find command string<br/>construction"]
    InjectionXref --> InjectionCheck["Check for:<br/>- User input in command<br/>- Missing sanitization<br/>- Quote escaping"]
    
    Authz --> AuthzChecks["Permission checks:<br/>- IsUserAdmin<br/>- CheckAccess<br/>- Role validation"]
    AuthzChecks --> AuthzFlow["Trace control flow:<br/>Check before action?<br/>Consistent enforcement?"]
    
    Crypto --> CryptoWeak["Weak algorithms:<br/>- FindCrypt detection<br/>- Hardcoded keys<br/>- IV reuse"]
```

### Authentication Bypass Analysis

Authentication logic often contains conditional branches that can be bypassed. Key analysis steps:

**Step 1: Locate authentication functions**
- Search for strings like "login", "auth", "password", "token"
- Find cross-references to these strings using `idautils.XrefsTo()`
- Identify the containing functions

**Step 2: Decompile and analyze control flow**
```python
# Decompile authentication function
cfunc = ida_hexrays.decompile(auth_func_ea)

# Look for patterns:
# - if (check()) { success } else { fail }
# - Multiple return paths
# - Comparison operators (==, !=, <, >)
```

**Step 3: Identify bypass conditions**
- Can the check be short-circuited?
- Are there default-allow paths?
- Is timing consistent between success/fail?
- Are error codes properly validated?

### Race Condition Detection

Time-Of-Check-Time-Of-Use (TOCTOU) vulnerabilities occur when a resource is checked and then used with a time gap.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant FS as "File System"
    participant Attacker as "Attacker"
    
    App->>FS: access("/tmp/file")<br/>Check if file exists
    FS-->>App: File exists
    
    Note over App,Attacker: Race Window
    
    Attacker->>FS: Delete "/tmp/file"<br/>Create symlink to "/etc/passwd"
    
    App->>FS: open("/tmp/file")<br/>Use checked file
    FS-->>App: Open /etc/passwd
    
    App->>FS: write(fd, data)
    Note over FS: Critical file overwritten
```

**Detection approach:**
1. Find file operation sequences: `access()`, `stat()`, then `open()`, `fopen()`
2. Find security checks followed by privileged operations
3. Use `idautils.XrefsTo()` to track file path variables
4. Check if operations use same file descriptor or path

Sources: [analysis/vulnerability-analysis.md:23-30](), [SKILL.md:85-100]()

## Data Flow Analysis

Data flow analysis tracks how untrusted input propagates through the program to potentially dangerous operations.

### Taint Propagation Model

```mermaid
graph LR
    Sources["Input Sources<br/>(Taint Origins)"]
    
    Sources --> recv["recv()"]
    Sources --> fread["fread()"]
    Sources --> scanf["scanf()"]
    Sources --> argv["argv[]"]
    
    recv --> Buffer1["Buffer Variable"]
    fread --> Buffer2["Buffer Variable"]
    scanf --> Buffer3["Buffer Variable"]
    argv --> Buffer4["Argument String"]
    
    Buffer1 --> Process["Processing Functions"]
    Buffer2 --> Process
    Buffer3 --> Process
    Buffer4 --> Process
    
    Process --> strlen["strlen()"]
    Process --> strstr["strstr()"]
    Process --> memcpy_safe["memcpy(limited)"]
    Process --> atoi["atoi()"]
    
    strlen --> Derived["Derived Values<br/>(Still Tainted)"]
    strstr --> Derived
    memcpy_safe --> Derived
    atoi --> Derived
    
    Derived --> Sinks["Dangerous Sinks"]
    Buffer1 --> Sinks
    Buffer2 --> Sinks
    Buffer3 --> Sinks
    Buffer4 --> Sinks
    
    Sinks --> strcpy["strcpy()"]
    Sinks --> sprintf["sprintf()"]
    Sinks --> system["system()"]
    Sinks --> malloc_size["malloc(size)"]
    
    strcpy --> Exploit["Buffer Overflow"]
    sprintf --> Exploit
    system --> CmdInject["Command Injection"]
    malloc_size --> IntOverflow["Integer Overflow"]
```

### Manual Data Flow Tracing

Use `exec_ida.py` to manually trace data flow through decompiled code:

**Technique 1: Forward tracing from source**
```python
# Start at input function
recv_ea = idc.get_name_ea_simple("recv")
for xref in idautils.XrefsTo(recv_ea):
    caller = ida_funcs.get_func(xref.frm)
    cfunc = ida_hexrays.decompile(caller.start_ea)
    # Examine pseudocode to see where recv buffer is passed
    print(cfunc)
```

**Technique 2: Backward tracing from sink**
```python
# Start at dangerous function
strcpy_ea = idc.get_name_ea_simple("strcpy")
for xref in idautils.XrefsTo(strcpy_ea):
    caller = ida_funcs.get_func(xref.frm)
    cfunc = ida_hexrays.decompile(caller.start_ea)
    # Examine pseudocode to see origin of strcpy arguments
    print(cfunc)
```

**Technique 3: Function call chain analysis**
```python
# Build call graph
def get_callers(func_ea):
    callers = []
    for xref in idautils.XrefsTo(func_ea):
        caller_func = ida_funcs.get_func(xref.frm)
        if caller_func:
            callers.append(caller_func.start_ea)
    return callers

# Trace backwards from vulnerable function
vulnerable_func = 0x401000
chain = [vulnerable_func]
current = vulnerable_func
for depth in range(5):  # Trace 5 levels up
    callers = get_callers(current)
    if callers:
        chain.extend(callers)
        current = callers[0]
```

Sources: [analysis/vulnerability-analysis.md:5-21](), [SKILL.md:44-49]()

## Using IDA-Skill Tools for Vulnerability Detection

IDA-Skill provides integrated tools that accelerate vulnerability discovery.

### Tool Application Matrix

| Tool | Vulnerability Type | Use Case | Command Example |
|------|-------------------|----------|-----------------|
| `init_analysis.py` | All | Initial reconnaissance | `python tools/init_analysis.py target.exe` |
| `exec_ida.py` | All | Custom analysis scripts | `python tools/exec_ida.py target.i64 --code "..."` |
| `reai.py` | Logic flaws | Semantic function analysis | `python tools/exec_ida.py target.i64 --file tools/reai.py` |
| `findcrypt.py` | Weak crypto | Identify crypto algorithms | `python tools/exec_ida.py target.i64 --file tools/findcrypt.py` |
| `dump.py` | All | Extract code for external analysis | `python tools/exec_ida.py target.i64 --file tools/dump.py` |

### REAI for Vulnerability Analysis

The REAI tool [see [REAI - AI Function Analysis](#3.1)] uses LLM-based semantic analysis to understand function purposes, which is valuable for identifying security-critical functions.

**Identifying vulnerable function patterns with REAI:**

```python
# Use REAI to analyze functions for security implications
# REAI can identify:
# - Functions handling authentication
# - Functions processing user input
# - Functions performing privilege checks
# - Functions with complex logic (potential for bugs)
```

REAI Configuration: [tools/reai.py]() requires `API_KEY`, `API_URL`, and `MODEL` settings. See [Configuration Reference](#6) for details.

**REAI Analysis Modes:**
- `check`: Quick function classification (dangerous/safe operations)
- `analyze`: Deep semantic analysis with context
- `topology`: Call graph analysis to find data flow paths

### FindCrypt for Weak Cryptography

Weak or custom cryptography is a common vulnerability. FindCrypt [see [FindCrypt - Cryptographic Detection](#3.2)] identifies crypto constants.

**Workflow:**
1. Run FindCrypt to detect algorithms: [tools/findcrypt.py]()
2. If weak algorithms detected (DES, RC4, MD5), document as vulnerability
3. If custom constants found, may indicate homebrew crypto (high risk)
4. Use cross-references to find key material and initialization

### Systematic Vulnerability Scanning Script

Create a comprehensive scanning script with `exec_ida.py`:

```python
# Save as vuln_scan.py, execute via:
# python tools/exec_ida.py target.i64 --file vuln_scan.py

import idc
import idautils
import ida_hexrays
import ida_funcs

# Dangerous function database
DANGEROUS_FUNCS = {
    'buffer_overflow': ['strcpy', 'strcat', 'sprintf', 'gets', 'scanf'],
    'format_string': ['printf', 'fprintf', 'sprintf', 'snprintf', 'syslog'],
    'command_injection': ['system', 'popen', 'exec', 'ShellExecute'],
    'integer_overflow': ['malloc', 'calloc', 'realloc', 'memcpy'],
}

def scan_dangerous_calls():
    results = {}
    for category, funcs in DANGEROUS_FUNCS.items():
        results[category] = []
        for func_name in funcs:
            ea = idc.get_name_ea_simple(func_name)
            if ea != idc.BADADDR:
                for xref in idautils.XrefsTo(ea):
                    caller = ida_funcs.get_func(xref.frm)
                    if caller:
                        results[category].append({
                            'address': hex(xref.frm),
                            'function': idc.get_func_name(caller.start_ea),
                            'dangerous_call': func_name
                        })
    return results

# Execute scan
print("=== Vulnerability Scan Results ===")
scan_results = scan_dangerous_calls()
for category, findings in scan_results.items():
    print(f"\n[{category}] {len(findings)} potential issues")
    for finding in findings:
        print(f"  {finding['address']}: {finding['function']} calls {finding['dangerous_call']}")
```

Sources: [SKILL.md:106-113](), [analysis/vulnerability-analysis.md:1-30]()

## Integration with Analysis Workflow

```mermaid
graph TB
    Start["Vulnerability Analysis Task"]
    
    Start --> Init["1. Initialize<br/>python tools/init_analysis.py target.exe"]
    
    Init --> ReviewImports["2. Review imports.txt<br/>Identify API categories"]
    
    ReviewImports --> HighPriority["3. Prioritize High-Risk Areas"]
    
    HighPriority --> Network["Network-facing functions"]
    HighPriority --> FileOps["File parsing functions"]
    HighPriority --> AuthLogic["Authentication logic"]
    HighPriority --> PrivOps["Privileged operations"]
    
    Network --> Exec1["4. exec_ida.py:<br/>Run vulnerability scanner"]
    FileOps --> Exec1
    AuthLogic --> Exec1
    PrivOps --> Exec1
    
    Exec1 --> REAI["5. exec_ida.py:<br/>REAI semantic analysis<br/>Understand complex functions"]
    
    REAI --> FindCrypt["6. exec_ida.py:<br/>FindCrypt<br/>Check crypto strength"]
    
    FindCrypt --> ManualTrace["7. Manual Analysis<br/>- Decompile functions<br/>- Trace data flow<br/>- Validate checks"]
    
    ManualTrace --> Document["8. Document Findings<br/>- Vulnerability type<br/>- Affected function<br/>- Exploitability<br/>- PoC scenario"]
    
    Document --> NextTarget{More<br/>Targets?}
    
    NextTarget -->|Yes| HighPriority
    NextTarget -->|No| Report["9. Generate Report"]
    
    Report --> Dump["10. Optional: dump.py<br/>Export vulnerable code<br/>for external tools"]
```

**Recommended Analysis Order:**

1. **Initial Reconnaissance** (5-10 minutes)
   - Run `init_analysis.py` [see [init_analysis.py](#2.1)]
   - Review `imports.txt` for attack surface
   - Review `analysis.txt` for export functions
   
2. **Automated Scanning** (10-15 minutes)
   - Run custom vulnerability scanner via `exec_ida.py` [see [exec_ida.py](#2.2)]
   - Execute FindCrypt to identify weak crypto
   
3. **Semantic Analysis** (15-30 minutes)
   - Use REAI on flagged functions [see [REAI - AI Function Analysis](#3.1)]
   - Understand complex authentication/authorization logic
   
4. **Deep Dive** (30-60 minutes per vulnerability)
   - Decompile suspicious functions with `ida_hexrays.decompile()`
   - Manually trace data flow
   - Validate exploitability
   
5. **Documentation and Reporting** (15-20 minutes)
   - Record vulnerability details
   - Create proof-of-concept scenarios
   - Assess security impact

Sources: [SKILL.md:29-68](), [analysis/vulnerability-analysis.md:1-30]()

## Common Vulnerability Patterns

### Pattern 1: Unchecked Network Buffer Copy

**Characteristics:**
- `recv()` or `InternetReadFile()` reads data into buffer
- Buffer passed to `memcpy()` or `strcpy()` without size validation
- Local stack buffer as destination

**Detection:**
```python
# Find recv calls
recv_ea = idc.get_name_ea_simple("recv")
for xref in idautils.XrefsTo(recv_ea):
    func = ida_funcs.get_func(xref.frm)
    cfunc = ida_hexrays.decompile(func.start_ea)
    # Look for memcpy/strcpy in same function using recv buffer
```

### Pattern 2: Integer Overflow in Allocation

**Characteristics:**
- User-controlled integer used in size calculation
- Arithmetic operation (multiplication/addition) without overflow check
- Result used as `malloc()` or buffer operation size

**Example vulnerable code pattern:**
```c
int count = recv(...);  // User controlled
int size = count * sizeof(struct);  // May overflow
void* buffer = malloc(size);  // Allocates small buffer
memcpy(buffer, data, count * sizeof(struct));  // Overflow
```

### Pattern 3: Format String with User Input

**Characteristics:**
- String from user input or network
- Passed directly as format string to `printf()`, `sprintf()`, `syslog()`
- No `%s` wrapper

**Detection:**
```python
# Find printf family
printf_ea = idc.get_name_ea_simple("printf")
sprintf_ea = idc.get_name_ea_simple("sprintf")

for func_ea in [printf_ea, sprintf_ea]:
    for xref in idautils.XrefsTo(func_ea):
        # Decompile and check if first string argument is from input
        caller = ida_funcs.get_func(xref.frm)
        cfunc = ida_hexrays.decompile(caller.start_ea)
        # Manual review: trace format string origin
```

### Pattern 4: Authentication Logic Bypass

**Characteristics:**
- Comparison with hardcoded password/token
- Multiple return paths in authentication function
- Time-dependent checks (can be predicted)

**Detection:**
- Search strings: "password", "auth", "token", "admin"
- Find containing functions
- Analyze control flow for bypass conditions

Sources: [analysis/vulnerability-analysis.md:13-30](), [SKILL.md:85-105]()

## Key IDAPython APIs for Vulnerability Analysis

### Function and Cross-Reference APIs

```python
# Get function by address
func = ida_funcs.get_func(ea)

# Get function name
func_name = idc.get_func_name(ea)

# Find who calls this function
for xref in idautils.XrefsTo(ea):
    caller_ea = xref.frm
    
# Find who this function calls
for xref in idautils.XrefsFrom(ea):
    callee_ea = xref.to
```

### Decompilation APIs

```python
# Decompile function to pseudocode
cfunc = ida_hexrays.decompile(func_ea)
if cfunc:
    pseudocode = str(cfunc)
    # Analyze pseudocode for vulnerabilities
```

### Import/Export Analysis APIs

```python
# Find imported function address
import_ea = idc.get_name_ea_simple("strcpy")

# Enumerate all imports
import idautils
for idx in range(ida_nalt.get_import_qty()):
    module = ida_nalt.get_import_module_name(idx)
    # Process imports from this module
```

### Stack Frame Analysis APIs

```python
# Get function stack frame
func = ida_funcs.get_func(ea)
frame = ida_frame.get_frame(func)

# Get frame size
frame_size = ida_frame.get_frame_size(func)

# Enumerate stack variables
if frame:
    for offset in range(ida_struct.get_struc_size(frame)):
        member = ida_struct.get_member(frame, offset)
        # Analyze local variables
```

For comprehensive API reference, see [IDAPython API Reference](#5) and [API Function Index](#5.2).

Sources: [SKILL.md:83-105](), [analysis/vulnerability-analysis.md:5-30]()

---

# Page: Protocol Reverse Engineering

# Protocol Reverse Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [analysis/protocol-reverse.md](analysis/protocol-reverse.md)

</details>



## Purpose and Scope

This document provides methodology and tooling guidance for reverse engineering communication protocols, file formats, and inter-process communication (IPC) mechanisms using IDA-Skill. The focus is on identifying protocol structures, parsing logic, and data serialization/deserialization routines through static analysis of compiled binaries.

For analyzing encrypted protocol content, see [Algorithm Recovery](#4.4). For identifying malware C2 protocols, see [Malware Analysis](#4.1). For general reverse engineering techniques applicable to all domains, see [Common Techniques](#4.11).

**Scope Coverage:**
- **Network Protocols**: TCP/UDP communication, packet structure analysis, client-server messaging
- **File Formats**: Custom binary formats, configuration files, data serialization
- **IPC Mechanisms**: COM interfaces, RPC services, named pipes, shared memory

**Out of Scope:**
- Dynamic protocol capture (use network analysis tools)
- Protocol fuzzing or active testing
- Binary execution or debugging

Sources: [analysis/protocol-reverse.md:1-28]()

---

## Analysis Workflow Overview

Protocol reverse engineering follows a systematic approach to locate, analyze, and reconstruct protocol specifications from compiled code.

```mermaid
graph TB
    Start["Initialize Analysis<br/>init_analysis.py"] --> InitOutputs["Review Outputs:<br/>imports.txt<br/>strings.txt<br/>analysis.txt"]
    
    InitOutputs --> IdentifyType{Identify Protocol Type}
    
    IdentifyType -->|Network| NetworkAPIs["Search Network APIs:<br/>socket, send, recv,<br/>WSASend, WSARecv"]
    IdentifyType -->|File Format| FileAPIs["Search File I/O APIs:<br/>fopen, ReadFile,<br/>CreateFile, fread"]
    IdentifyType -->|IPC| IPCAPIs["Search IPC APIs:<br/>CreateNamedPipe,<br/>RpcServerRegisterIf,<br/>QueryInterface"]
    
    NetworkAPIs --> LocateHandlers["Locate Handler Functions<br/>idautils.XrefsTo()"]
    FileAPIs --> LocateHandlers
    IPCAPIs --> LocateHandlers
    
    LocateHandlers --> Decompile["Decompile Handlers<br/>ida_hexrays.decompile()"]
    
    Decompile --> AnalyzeStructure{Structure Analysis}
    
    AnalyzeStructure --> DefineTypes["Define Data Structures<br/>ida_typeinf.tinfo_t"]
    AnalyzeStructure --> ExtractConstants["Extract Magic Numbers<br/>ida_bytes.bin_search()"]
    AnalyzeStructure --> TraceFlow["Trace Data Flow<br/>idautils.XrefsFrom()"]
    
    DefineTypes --> DocumentProtocol["Document Protocol Specification"]
    ExtractConstants --> DocumentProtocol
    TraceFlow --> DocumentProtocol
    
    DocumentProtocol --> OptionalREAI["Optional: REAI Analysis<br/>for semantic understanding"]
    OptionalREAI --> FinalReport["Generate Protocol Documentation"]
```

**Workflow Description:**

This diagram illustrates the complete analysis pipeline for protocol reverse engineering, mapping high-level analysis steps to specific IDA-Skill tools and IDAPython functions.

Sources: [SKILL.md:29-42](), [analysis/protocol-reverse.md:1-28]()

---

## Network Protocol Reverse Engineering

### Locating Communication Code

Network protocol implementations center around socket operations and data transmission functions. The initial step is identifying these critical functions in the binary.

**Primary Target APIs:**

| Windows API | POSIX/Linux | Purpose |
|-------------|-------------|---------|
| `WSAStartup`, `WSACleanup` | `socket()` | Initialize networking |
| `socket`, `WSASocket` | `socket()` | Create socket |
| `connect`, `WSAConnect` | `connect()` | Establish connection |
| `send`, `WSASend` | `send()`, `write()` | Send data |
| `recv`, `WSARecv` | `recv()`, `read()` | Receive data |
| `bind`, `listen`, `accept` | `bind()`, `listen()`, `accept()` | Server operations |

**Analysis Steps:**

1. **Identify Network API Usage** (use [init_analysis.py](#2.1)):
   ```cmd
   python skills/ida/tools/init_analysis.py target.exe
   ```
   Review `imports.txt` for networking APIs (ws2_32.dll, wsock32.dll on Windows).

2. **Locate Send/Receive Wrappers** (use [exec_ida.py](#2.2)):
   ```python
   # Find all references to send() function
   import idautils
   import idc
   
   send_ea = idc.get_name_ea_simple("send")
   if send_ea != idc.BADADDR:
       for xref in idautils.XrefsTo(send_ea):
           caller = idc.get_func_name(xref.frm)
           print(f"send() called from: {caller} at {hex(xref.frm)}")
   ```

3. **Analyze Wrapper Functions**:
   Protocol implementations typically wrap system APIs in higher-level functions. Use [idautils.XrefsTo()](#5.2) to build the call graph upward from low-level APIs to protocol handlers.

Sources: [analysis/protocol-reverse.md:5-11](), [SKILL.md:98-100]()

### Analyzing Packet Structure

Once communication functions are identified, analyze their logic to extract packet structure definitions.

```mermaid
graph LR
    subgraph "Network Handler Function"
        SendWrapper["send_wrapper(data, len)"]
    end
    
    subgraph "Data Preparation"
        BuildPacket["build_packet()"]
        SerializeHeader["serialize_header():<br/>magic, type, length"]
        SerializePayload["serialize_payload():<br/>actual data"]
        EncryptData["encrypt_payload():<br/>(optional)"]
    end
    
    subgraph "IDAPython Analysis"
        DecompileFunc["ida_hexrays.decompile(ea)"]
        ExtractStructs["Identify struct offsets"]
        DefineTypes["ida_typeinf.tinfo_t:<br/>define packet_t"]
    end
    
    subgraph "Output"
        PacketSpec["Packet Specification:<br/>struct packet_t {<br/>  uint32_t magic;<br/>  uint16_t type;<br/>  uint16_t length;<br/>  uint8_t payload[];<br/>}"]
    end
    
    SendWrapper --> BuildPacket
    BuildPacket --> SerializeHeader
    BuildPacket --> SerializePayload
    SerializePayload --> EncryptData
    EncryptData --> SendWrapper
    
    SendWrapper -.->|analyze| DecompileFunc
    DecompileFunc --> ExtractStructs
    ExtractStructs --> DefineTypes
    DefineTypes --> PacketSpec
```

**Analysis Techniques:**

1. **Decompile Send Handlers**:
   ```python
   import ida_hexrays
   
   # Decompile the send wrapper function
   cfunc = ida_hexrays.decompile(send_wrapper_ea)
   print(cfunc)
   ```

2. **Identify Structure Offsets**:
   Look for patterns like:
   - Sequential memory writes to a buffer
   - Offset-based field assignments (`buffer[0] = magic`, `buffer[4] = type`)
   - Structure pointer dereferences (`packet->field`)

3. **Extract Magic Numbers**:
   Protocol implementations often use magic numbers for packet identification or validation.
   ```python
   import ida_bytes
   import ida_search
   
   # Search for a specific magic number (e.g., 0xDEADBEEF)
   ea = ida_search.find_binary(0, idc.BADADDR, "EF BE AD DE", 16, idc.SEARCH_DOWN)
   if ea != idc.BADADDR:
       print(f"Magic number found at: {hex(ea)}")
       # Find cross-references to this address
       for xref in idautils.XrefsTo(ea):
           print(f"Used in function: {idc.get_func_name(xref.frm)}")
   ```

4. **Use REAI for Semantic Understanding** (see [REAI](#3.1)):
   ```cmd
   python skills/ida/tools/exec_ida.py target.i64 --tool reai --mode analyze --address 0x140001234
   ```
   REAI can provide high-level summaries of complex serialization logic.

Sources: [analysis/protocol-reverse.md:8-11](), [SKILL.md:92-93](), [SKILL.md:108]()

### Extracting Protocol Definitions

After understanding the packet structure through decompilation, formally define protocol types in IDA.

**Method 1: Define Structures via IDAPython**

```python
import ida_typeinf
import ida_struct

# Create a new structure type
sid = ida_struct.add_struc(idc.BADADDR, "packet_header_t", 0)
if sid != idc.BADADDR:
    # Add fields to the structure
    struc = ida_struct.get_struc(sid)
    ida_struct.add_struc_member(struc, "magic", 0, idc.FF_DWORD, None, 4)
    ida_struct.add_struc_member(struc, "type", 4, idc.FF_WORD, None, 2)
    ida_struct.add_struc_member(struc, "length", 6, idc.FF_WORD, None, 2)
    print("Structure packet_header_t created")
```

**Method 2: Apply Structures to Data**

Once defined, apply structures to buffers and variables in the decompiled code to improve readability:

```python
import idc
import ida_bytes

# Apply structure to a data address
packet_buffer_ea = 0x140005000
sid = ida_struct.get_struc_id("packet_header_t")
if sid != idc.BADADDR:
    idc.create_struct(packet_buffer_ea, -1, "packet_header_t")
```

**Method 3: Export Dump for External Analysis** (see [Dump](#3.4)):

```cmd
# Dump the entire packet buffer for offline analysis
python skills/ida/tools/exec_ida.py target.i64 --tool dump --address 0x140005000 --size 1024
```

Sources: [analysis/protocol-reverse.md:10-11](), [SKILL.md:111]()

---

## File Format Reverse Engineering

### Locating File I/O Operations

File format parsers interact with the file system through I/O APIs. Identifying these functions reveals the parsing entry points.

**Primary Target APIs:**

| Windows API | C Runtime | POSIX | Purpose |
|-------------|-----------|-------|---------|
| `CreateFile` | `fopen` | `open` | Open file |
| `ReadFile` | `fread` | `read` | Read data |
| `WriteFile` | `fwrite` | `write` | Write data |
| `SetFilePointer` | `fseek` | `lseek` | Seek position |
| `GetFileSize` | `ftell` | `stat` | Get size |
| `CloseHandle` | `fclose` | `close` | Close file |

**Analysis Workflow:**

```mermaid
graph TB
    ImportsTable["imports.txt:<br/>CreateFile, ReadFile, fread"] --> FindRefs["idautils.XrefsTo():<br/>locate caller functions"]
    
    FindRefs --> FileParser["File Parser Function:<br/>parse_file(filename)"]
    
    FileParser --> ReadHeader["read_header():<br/>magic, version, offsets"]
    FileParser --> ReadSections["read_sections():<br/>section_count, section_data"]
    FileParser --> ValidateFormat["validate_format():<br/>checksum, signatures"]
    
    ReadHeader --> DecompileHeader["ida_hexrays.decompile():<br/>header structure analysis"]
    ReadSections --> DecompileSections["ida_hexrays.decompile():<br/>section parsing logic"]
    
    DecompileHeader --> MagicNumbers["Extract Magic Numbers:<br/>ida_bytes.bin_search()"]
    DecompileSections --> OffsetTable["Map Offset Tables:<br/>cross-references"]
    
    MagicNumbers --> FormatSpec["Document File Format:<br/>header + sections + data"]
    OffsetTable --> FormatSpec
```

**Example Analysis:**

1. **Find File Open Operations**:
   ```python
   # Locate fopen calls
   fopen_ea = idc.get_name_ea_simple("fopen")
   for xref in idautils.XrefsTo(fopen_ea):
       func = ida_funcs.get_func(xref.frm)
       if func:
           print(f"File opened in: {idc.get_func_name(func.start_ea)}")
   ```

2. **Analyze Magic Number Validation**:
   File parsers typically validate magic numbers at the beginning of files. Search for comparison operations against constants:
   ```python
   # Decompile the parser function and look for comparisons
   cfunc = ida_hexrays.decompile(parser_ea)
   # Manually inspect cfunc for patterns like: if (header[0] == 0x4D5A)
   ```

Sources: [analysis/protocol-reverse.md:13-18](), [SKILL.md:86-89]()

### Identifying File Structure

File formats often consist of hierarchical structures: headers, section tables, and data blocks.

**Common Patterns:**

| Pattern | Description | Detection Method |
|---------|-------------|------------------|
| **Fixed Header** | Magic number + version + metadata at offset 0 | First `ReadFile` call, small fixed size |
| **Section Table** | Array of section descriptors with offsets/sizes | Loop reading fixed-size records |
| **Variable Data** | Actual content at specified offsets | `SetFilePointer` followed by `ReadFile` |
| **Footer/Checksum** | Validation data at end | Seek to end-of-file operations |

**Analysis Steps:**

1. **Map Read Operations to Structures**:
   ```python
   # Find all ReadFile calls in the parser function
   import idautils
   import idc
   
   readfile_ea = idc.get_name_ea_simple("ReadFile")
   parser_func = ida_funcs.get_func(parser_ea)
   
   for ea in idautils.FuncItems(parser_func.start_ea):
       if idc.print_insn_mnem(ea) == "call":
           target = idc.get_operand_value(ea, 0)
           if target == readfile_ea:
               print(f"ReadFile at {hex(ea)}")
               # Analyze parameters to understand size and buffer
   ```

2. **Trace Data Flow**:
   Use [idautils.XrefsFrom()](#5.2) to follow how parsed data is used:
   ```python
   # After identifying the buffer where data is read
   for xref in idautils.XrefsFrom(buffer_ea, 0):
       print(f"Data used at: {hex(xref.to)}")
   ```

Sources: [analysis/protocol-reverse.md:13-18](), [SKILL.md:98-100]()

---

## IPC Mechanism Analysis

Inter-process communication mechanisms require understanding the interface definitions and data marshaling logic.

### Analysis Target Map

```mermaid
graph TB
    subgraph "IPC Mechanisms"
        COM["COM Interfaces:<br/>QueryInterface,<br/>CoCreateInstance"]
        RPC["RPC Services:<br/>RpcServerRegisterIf,<br/>RpcBindingFromStringBinding"]
        NamedPipe["Named Pipes:<br/>CreateNamedPipe,<br/>ConnectNamedPipe"]
        SharedMem["Shared Memory:<br/>CreateFileMapping,<br/>MapViewOfFile"]
    end
    
    subgraph "Analysis APIs"
        GetNameEA["idc.get_name_ea_simple()"]
        XrefsTo["idautils.XrefsTo()"]
        Decompile["ida_hexrays.decompile()"]
    end
    
    subgraph "Extracted Information"
        COMData["Interface IDs (IID),<br/>VTable layout"]
        RPCData["RPC interface UUID,<br/>procedure numbers"]
        PipeData["Pipe name,<br/>message format"]
        ShmData["Shared memory name,<br/>data layout"]
    end
    
    COM --> GetNameEA
    RPC --> GetNameEA
    NamedPipe --> GetNameEA
    SharedMem --> GetNameEA
    
    GetNameEA --> XrefsTo
    XrefsTo --> Decompile
    
    Decompile --> COMData
    Decompile --> RPCData
    Decompile --> PipeData
    Decompile --> ShmData
```

This diagram maps IPC mechanism types to their corresponding Windows APIs and the analysis workflow for extracting interface specifications.

Sources: [analysis/protocol-reverse.md:20-28]()

### COM Interfaces

Component Object Model (COM) interfaces are defined by Interface IDs (IIDs) and virtual function tables (VTables).

**Key APIs:**
- `CoCreateInstance` / `CoCreateInstanceEx`: Instantiate COM objects
- `QueryInterface`: Query for specific interfaces
- `AddRef` / `Release`: Reference counting

**Analysis Approach:**

1. **Locate COM Initialization**:
   ```python
   cocreate_ea = idc.get_name_ea_simple("CoCreateInstance")
   for xref in idautils.XrefsTo(cocreate_ea):
       print(f"COM object created at: {hex(xref.frm)}")
       # Analyze parameters to extract CLSID and IID
   ```

2. **Extract Interface IDs**:
   Interface IDs are typically GUID constants (16 bytes). Search for GUID patterns:
   ```python
   # GUIDs are 16-byte values, often passed as structure pointers
   # Look for references to data sections containing GUIDs
   ```

3. **Analyze VTable Calls**:
   COM methods are called through virtual function tables. Decompile functions that use the COM interface to understand the method layout.

Sources: [analysis/protocol-reverse.md:22-24]()

### RPC Services

Remote Procedure Call (RPC) services expose procedures that can be called remotely.

**Key APIs:**
- `RpcServerRegisterIf` / `RpcServerRegisterIfEx`: Register RPC interface
- `RpcServerUseProtseq`: Specify protocol sequence
- `RpcServerListen`: Start listening for calls
- `RpcBindingFromStringBinding`: Create client binding

**Analysis Approach:**

1. **Identify RPC Server Registration**:
   ```python
   register_ea = idc.get_name_ea_simple("RpcServerRegisterIf")
   for xref in idautils.XrefsTo(register_ea):
       func = idc.get_func_name(xref.frm)
       print(f"RPC interface registered in: {func}")
   ```

2. **Extract Interface UUID**:
   The first parameter to `RpcServerRegisterIf` is a pointer to `RPC_SERVER_INTERFACE` structure containing the interface UUID.

3. **Analyze Dispatch Table**:
   The interface structure includes a dispatch table mapping procedure numbers to handler functions. Decompile each handler to understand the RPC methods.

Sources: [analysis/protocol-reverse.md:25]()

### Named Pipes

Named pipes provide IPC through a file-like interface with a specific naming convention (`\\.\pipe\<name>`).

**Key APIs:**
- `CreateNamedPipe`: Create server pipe endpoint
- `ConnectNamedPipe`: Wait for client connection
- `ReadFile` / `WriteFile`: Communicate through pipe
- `CreateFile`: Client connects to pipe

**Analysis Approach:**

1. **Locate Pipe Creation**:
   ```python
   createpipe_ea = idc.get_name_ea_simple("CreateNamedPipe")
   for xref in idautils.XrefsTo(createpipe_ea):
       # First parameter is pipe name (string)
       print(f"Named pipe created at: {hex(xref.frm)}")
   ```

2. **Extract Pipe Name**:
   The pipe name is passed as the first parameter to `CreateNamedPipe`. Use cross-references to trace back to the string:
   ```python
   # Assuming pipe_name_ea is the address of the pipe name string
   pipe_name = idc.get_strlit_contents(pipe_name_ea)
   print(f"Pipe name: {pipe_name}")
   ```

3. **Analyze Message Protocol**:
   Follow `ReadFile` and `WriteFile` calls to understand the message format exchanged through the pipe.

Sources: [analysis/protocol-reverse.md:26]()

### Shared Memory

Shared memory enables efficient IPC by mapping the same memory region into multiple processes.

**Key APIs:**
- `CreateFileMapping` / `OpenFileMapping`: Create/open mapping object
- `MapViewOfFile`: Map into process address space
- `UnmapViewOfFile`: Unmap from address space

**Analysis Approach:**

1. **Identify Shared Memory Creation**:
   ```python
   createmap_ea = idc.get_name_ea_simple("CreateFileMapping")
   for xref in idautils.XrefsTo(createmap_ea):
       print(f"Shared memory mapping at: {hex(xref.frm)}")
   ```

2. **Extract Mapping Name**:
   The mapping name is passed as the last parameter to `CreateFileMapping`.

3. **Analyze Data Layout**:
   Decompile functions that read/write to the mapped memory region to understand the shared data structures.

Sources: [analysis/protocol-reverse.md:27-28]()

---

## Tool Integration for Protocol Analysis

IDA-Skill provides integrated tools that streamline protocol reverse engineering workflows.

### Tool Selection Matrix

| Analysis Task | Primary Tool | Secondary Tool | IDAPython APIs |
|--------------|--------------|----------------|----------------|
| Identify communication functions | [init_analysis.py](#2.1) | - | `imports.txt` review |
| Understand handler logic | [exec_ida.py](#2.2) | [REAI](#3.1) | `ida_hexrays.decompile()` |
| Detect encryption in protocol | [FindCrypt](#3.2) | - | `ida_bytes.get_bytes()` |
| Extract protocol structures | [exec_ida.py](#2.2) | [Dump](#3.4) | `ida_typeinf`, `ida_struct` |
| Generate signatures | [mkYARA](#3.3) | - | Pattern generation |
| Trace data flow | [exec_ida.py](#2.2) | - | `idautils.XrefsTo/From()` |

### Integrated Workflow Example

**Scenario**: Analyze a custom network protocol in a client application.

```mermaid
sequenceDiagram
    participant Analyst
    participant InitAnalysis as init_analysis.py
    participant ImportsFile as imports.txt
    participant ExecIDA as exec_ida.py
    participant REAI as REAI Tool
    participant FindCrypt as FindCrypt Tool
    participant Dump as Dump Tool
    
    Analyst->>InitAnalysis: python init_analysis.py client.exe
    InitAnalysis->>ImportsFile: Generate imports.txt
    ImportsFile-->>Analyst: Review: ws2_32.dll imports found
    
    Analyst->>ExecIDA: Locate send() xrefs
    ExecIDA-->>Analyst: Found send_packet() at 0x401234
    
    Analyst->>REAI: Analyze send_packet() semantics
    REAI-->>Analyst: "Constructs packet header<br/>with message type and length"
    
    Analyst->>ExecIDA: Decompile send_packet()
    ExecIDA-->>Analyst: Identify buffer at offset +0x10
    
    Analyst->>FindCrypt: Scan packet buffer
    FindCrypt-->>Analyst: AES constants detected
    
    Analyst->>Dump: Export packet buffer samples
    Dump-->>Analyst: Saved to packet_0x401234.bin
    
    Analyst->>Analyst: Document protocol:<br/>header + AES-encrypted payload
```

**Command Sequence:**

```cmd
# Step 1: Initialize
python skills/ida/tools/init_analysis.py client.exe ./analysis_output

# Step 2: Review imports for networking APIs
# (manually inspect analysis_output/imports.txt)

# Step 3: Locate send() references
python skills/ida/tools/exec_ida.py client.i64 --code "
import idautils
import idc
send_ea = idc.get_name_ea_simple('send')
for xref in idautils.XrefsTo(send_ea):
    print(f'{hex(xref.frm)}: {idc.get_func_name(xref.frm)}')
"

# Step 4: Analyze packet construction function with REAI
python skills/ida/tools/exec_ida.py client.i64 --tool reai --mode analyze --address 0x401234

# Step 5: Detect encryption
python skills/ida/tools/exec_ida.py client.i64 --tool findcrypt

# Step 6: Export packet buffer for offline analysis
python skills/ida/tools/exec_ida.py client.i64 --tool dump --address 0x405000 --size 512
```

Sources: [SKILL.md:108-112](), [SKILL.md:69-81](), [analysis/protocol-reverse.md:1-28]()

---

## Common Patterns and Techniques

### Pattern 1: State Machine Protocols

Many protocols implement state machines to handle connection lifecycle (CONNECT → AUTH → DATA → DISCONNECT).

**Detection**: Look for switch statements or function pointer tables indexed by state variables.

```python
# Search for state variable updates
# State machines often have: current_state = next_state
# Look for variables compared against multiple constants
```

### Pattern 2: Length-Prefixed Messages

Common in binary protocols: each message starts with a length field.

**Detection**: Look for patterns where data is read in two phases:
1. Read fixed-size length field
2. Read variable-size payload based on length

```python
# Example decompiled pattern:
# ReadFile(hFile, &length, 4, &bytesRead, NULL);
# buffer = malloc(length);
# ReadFile(hFile, buffer, length, &bytesRead, NULL);
```

### Pattern 3: Command Dispatch Tables

Protocol handlers often use dispatch tables mapping command IDs to handler functions.

**Detection**: Search for arrays of function pointers, often accessed via index:

```python
# Look for patterns like: handler_table[cmd_id](params)
# Use ida_bytes to dump the function pointer array
import ida_bytes
import ida_funcs

table_ea = 0x405000  # Address of dispatch table
for i in range(0x100):  # Assume max 256 commands
    ptr_ea = table_ea + (i * 8)  # 8 bytes per pointer (x64)
    handler_ea = ida_bytes.get_qword(ptr_ea)
    if ida_funcs.get_func(handler_ea):
        print(f"Command {i}: {idc.get_func_name(handler_ea)}")
```

Sources: [SKILL.md:44-49](), [analysis/protocol-reverse.md:6-28]()

---

## Best Practices

### Analysis Strategy

1. **Start with API Boundaries**: Network/file I/O APIs are clear entry points
2. **Work Inward**: From low-level APIs → wrappers → protocol handlers → application logic
3. **Document Incrementally**: Record findings as structures/comments in IDA database
4. **Cross-Reference Extensively**: Use [idautils.XrefsTo/From()](#5.2) to build call graphs
5. **Validate Assumptions**: Use [Dump](#3.4) to export sample data and verify structure hypotheses

### Tool Recommendations

- **Initial Survey**: [init_analysis.py](#2.1) for imports and strings
- **Semantic Analysis**: [REAI](#3.1) for understanding complex handler logic
- **Crypto Detection**: [FindCrypt](#3.2) to identify encrypted protocol fields
- **Structure Export**: [Dump](#3.4) for extracting sample protocol messages
- **Signature Generation**: [mkYARA](#3.3) for creating detection rules

### Common Pitfalls

| Pitfall | Impact | Solution |
|---------|--------|----------|
| Ignoring error handling paths | Incomplete protocol understanding | Analyze all code paths, not just success cases |
| Missing endianness conversions | Incorrect structure interpretation | Look for `htonl/ntohl` or manual byte swapping |
| Overlooking compression | Misidentifying protocol structure | Check for `zlib`, `lz4`, or custom compression |
| Skipping authentication logic | Incomplete protocol specification | Analyze auth/handshake before data exchange |

Sources: [SKILL.md:29-67](), [analysis/protocol-reverse.md:1-28]()

---

## Related Documentation

- [Malware Analysis](#4.1) - C2 protocol analysis in malware context
- [Algorithm Recovery](#4.4) - Identifying encryption in protocol payloads
- [Common Techniques](#4.11) - General reverse engineering methods
- [IDAPython API Reference](#5) - Complete API documentation
- [init_analysis.py](#2.1) - Initialization tool reference
- [exec_ida.py](#2.2) - Script execution tool reference
- [REAI](#3.1) - Semantic analysis tool
- [FindCrypt](#3.2) - Cryptographic detection
- [Dump](#3.4) - Memory export tool

Sources: [SKILL.md:116-135]()

---

# Page: Algorithm Recovery

# Algorithm Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [analysis/algorithm-recovery.md](analysis/algorithm-recovery.md)

</details>



## Purpose and Scope

This document provides a methodology for identifying and recovering cryptographic algorithms from binary executables using IDA-Skill. Algorithm recovery focuses on detecting both standard cryptographic implementations (AES, MD5, SHA, RC4, etc.) and custom encryption schemes through signature matching, constant analysis, and code structure examination.

This guide is specific to cryptographic algorithm analysis. For broader code analysis techniques, see [Common Techniques](#4.11). For analyzing obfuscated encryption implementations, see [Deobfuscation](#4.5).

**Sources:** [analysis/algorithm-recovery.md:1-31](), [SKILL.md:122]()

---

## Algorithm Recovery Workflow

The algorithm recovery process follows a multi-stage approach, progressing from automated detection to manual analysis:

```mermaid
graph TD
    Start["Binary Sample"] --> Init["Initialize Analysis<br/>(init_analysis.py)"]
    Init --> Review["Review Imports & Strings<br/>(imports.txt, analysis.txt)"]
    
    Review --> FindCrypt["Run FindCrypt Tool<br/>(tools/findcrypt.py)"]
    FindCrypt --> KnownAlgo{"Known Algorithm<br/>Detected?"}
    
    KnownAlgo -->|"Yes"| Extract["Extract Algorithm Implementation<br/>(ida_hexrays.decompile)"]
    KnownAlgo -->|"No"| SearchConst["Manual Constant Search<br/>(ida_bytes.bin_search)"]
    
    SearchConst --> ConstFound{"Constants<br/>Found?"}
    ConstFound -->|"Yes"| Extract
    ConstFound -->|"No"| CustomAnalysis["Custom Algorithm Analysis"]
    
    Extract --> ReadConstants["Read Constant Tables<br/>(ida_bytes.get_bytes)"]
    ReadConstants --> Document["Document Algorithm Details"]
    
    CustomAnalysis --> AnalyzeLoop["Analyze Loop Structures<br/>(ida_gdl.FlowChart)"]
    AnalyzeLoop --> ExtractImm["Extract Immediates<br/>(ida_ua.decode_insn)"]
    ExtractImm --> SimulateOpt["Optional: Simulate<br/>(dump.py + external tools)"]
    SimulateOpt --> Document
    
    Document --> Report["Generate Recovery Report"]
```

**Workflow Stages:**

| Stage | Tool/Method | Output |
|-------|-------------|--------|
| Initialization | `init_analysis.py` | IDA database with baseline analysis |
| Import Analysis | Review `imports.txt` | Identify crypto-related APIs (BCrypt*, Crypt*, OpenSSL) |
| Automated Detection | `findcrypt.py` | List of detected algorithms with addresses |
| Manual Search | `ida_bytes.bin_search()` | Locations of cryptographic constants |
| Decompilation | `ida_hexrays.decompile()` | Pseudocode of algorithm implementation |
| Constant Extraction | `ida_bytes.get_bytes()` | S-boxes, round constants, polynomials |
| Custom Analysis | `ida_gdl.FlowChart()` | Control flow patterns of unknown algorithms |

**Sources:** [analysis/algorithm-recovery.md:5-31](), [SKILL.md:108-110]()

---

## Known Algorithm Detection

### Using FindCrypt

The primary tool for automated cryptographic algorithm detection is `findcrypt.py`, which searches for characteristic constants used by standard algorithms.

**Invocation:**
```bash
# Execute FindCrypt on an existing IDA database
python tools/exec_ida.py target.i64 --file tools/findcrypt.py
```

**How FindCrypt Works:**

```mermaid
graph LR
    DB["IDA Database<br/>(.i64 file)"] --> FindCrypt["findcrypt.py"]
    
    FindCrypt --> SearchEngine["ida_bytes.bin_search()"]
    
    subgraph "Signature Database"
        AES_Sig["AES S-box<br/>0x63,0x7c,0x77..."]
        MD5_Sig["MD5 Init<br/>0x67452301,0xefcdab89"]
        SHA_Sig["SHA Init<br/>0x67452301,0xEFCDAB89"]
        RC4_Sig["RC4 Patterns<br/>256-byte initialization"]
        CRC_Sig["CRC32 Polynomial<br/>0xEDB88320"]
        Base64_Sig["Base64 Table<br/>ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef..."]
    end
    
    SearchEngine --> AES_Sig
    SearchEngine --> MD5_Sig
    SearchEngine --> SHA_Sig
    SearchEngine --> RC4_Sig
    SearchEngine --> CRC_Sig
    SearchEngine --> Base64_Sig
    
    AES_Sig --> Results["Detection Results<br/>(address + algorithm)"]
    MD5_Sig --> Results
    SHA_Sig --> Results
    RC4_Sig --> Results
    CRC_Sig --> Results
    Base64_Sig --> Results
    
    Results --> XRef["idautils.XrefsTo()<br/>Find usage locations"]
```

FindCrypt compares byte patterns in the binary against a database of known cryptographic signatures. When a match is found, it reports the address and algorithm type.

**Sources:** [SKILL.md:109](), [analysis/algorithm-recovery.md:9]()

---

### Cryptographic Algorithm Signatures

Common algorithms can be identified by their characteristic constants:

| Algorithm | Signature Type | Hex Constants/Patterns | Detection Method |
|-----------|---------------|------------------------|------------------|
| **AES** | S-box | `0x63, 0x7c, 0x77, 0x7b, 0xf2, 0x6b, 0x6f, 0xc5...` (256 bytes) | `ida_bytes.bin_search()` |
| **MD5** | Initialization Vector | `0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476` | `ida_bytes.bin_search()` |
| **SHA-1** | Initialization Vector | `0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0` | `ida_bytes.bin_search()` |
| **SHA-256** | Initialization Vector | `0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a...` (8 values) | `ida_bytes.bin_search()` |
| **RC4** | S-box Init | 256-byte sequential initialization (`0x00` to `0xFF`) | Loop structure analysis |
| **Base64** | Encoding Table | String: `"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"` | String search via `idautils.Strings()` |
| **CRC32** | Polynomial | `0xEDB88320` (reversed) or `0x04C11DB7` (normal) | `ida_bytes.bin_search()` |
| **DES/3DES** | Initial Permutation | 64-byte permutation table | Pattern matching |
| **Blowfish** | P-array | `0x243f6a88, 0x85a308d3...` (18 values) | `ida_bytes.bin_search()` |

**Manual Search Example:**
```python
# Search for MD5 initialization constant
import ida_bytes
md5_iv = b'\x01\x23\x45\x67'  # 0x67452301 in little-endian
ea = ida_bytes.bin_search(0, idc.BADADDR, md5_iv, 0)
if ea != idc.BADADDR:
    print(f"MD5 constant found at: {hex(ea)}")
```

**Sources:** [analysis/algorithm-recovery.md:13-23]()

---

## Algorithm Extraction and Analysis

### Decompiling Algorithm Implementations

Once a cryptographic constant is located, trace its usage to identify the algorithm implementation:

```mermaid
graph TD
    Constant["Cryptographic Constant<br/>(address from FindCrypt)"] --> XRef["idautils.XrefsTo(ea)<br/>Find cross-references"]
    
    XRef --> Functions["List of Functions<br/>Using Constant"]
    
    Functions --> GetFunc["ida_funcs.get_func(ea)<br/>Get function boundaries"]
    
    GetFunc --> Decompile["ida_hexrays.decompile(ea)<br/>Generate pseudocode"]
    
    Decompile --> Analyze["Manual Analysis:<br/>- Identify rounds<br/>- Map operations<br/>- Verify algorithm"]
    
    Analyze --> Rename["idc.set_name(ea, 'aes_encrypt')<br/>Rename function"]
    
    Rename --> Comment["idc.set_func_cmt(ea, '...')<br/>Add algorithm documentation"]
```

**Practical Workflow:**

1. **Locate Constant References:**
   ```python
   # Find all functions using an AES S-box
   import idautils
   aes_sbox_addr = 0x140010000  # Address from FindCrypt
   for xref in idautils.XrefsTo(aes_sbox_addr):
       func = ida_funcs.get_func(xref.frm)
       if func:
           print(f"Function at {hex(func.start_ea)} uses AES S-box")
   ```

2. **Decompile and Analyze:**
   ```python
   import ida_hexrays
   cfunc = ida_hexrays.decompile(func.start_ea)
   print(str(cfunc))  # Review pseudocode
   ```

3. **Document Findings:**
   ```python
   import idc
   idc.set_name(func.start_ea, "aes_128_encrypt")
   idc.set_func_cmt(func.start_ea, "AES-128 encryption\nKey schedule: +0x20\nInput: arg1, Output: arg2", 1)
   ```

**Sources:** [analysis/algorithm-recovery.md:8-11](), [SKILL.md:92](), [SKILL.md:86-101]()

---

### Extracting Constant Tables

Cryptographic algorithms often use large constant tables (S-boxes, permutation tables, round constants). Extract these for verification or reimplementation:

| Table Type | Typical Size | Extraction API |
|------------|--------------|----------------|
| S-box (AES) | 256 bytes | `ida_bytes.get_bytes(ea, 256)` |
| P-array (Blowfish) | 72 bytes (18×4) | `ida_bytes.get_bytes(ea, 72)` |
| S-box (Blowfish) | 4096 bytes (4×256×4) | `ida_bytes.get_bytes(ea, 4096)` |
| Round Constants (SHA) | Variable | `ida_bytes.get_bytes(ea, count*4)` |
| Permutation Table | Variable | `ida_bytes.get_bytes(ea, size)` |

**Example - Extract AES S-box:**
```python
import ida_bytes

# Address of AES forward S-box
sbox_addr = 0x140010000

# Extract 256 bytes
sbox_data = ida_bytes.get_bytes(sbox_addr, 256)

# Verify first few bytes: 0x63, 0x7c, 0x77, 0x7b
if sbox_data[:4] == b'\x63\x7c\x77\x7b':
    print("Valid AES S-box detected")
    
# Export to file for external analysis
with open("aes_sbox.bin", "wb") as f:
    f.write(sbox_data)
```

**Alternative - Use Dump Tool:**
```bash
# Export constant table using built-in dump tool
python tools/exec_ida.py target.i64 --file tools/dump.py --args "0x140010000 256 aes_sbox.bin"
```

**Sources:** [analysis/algorithm-recovery.md:11](), [SKILL.md:111](), [SKILL.md:103-104]()

---

### Binary Search for Signatures

When FindCrypt doesn't detect an algorithm, perform manual binary searches:

**API: `ida_bytes.bin_search(start_ea, end_ea, pattern, flags)`**

**Parameters:**
- `start_ea`: Start address (use `0` for beginning)
- `end_ea`: End address (use `idc.BADADDR` for end)
- `pattern`: Byte pattern to search (bytes object)
- `flags`: Search flags (typically `0` for exact match)

**Example - Search for Custom Constant:**
```python
import ida_bytes
import idc

# Search for a suspected ChaCha20 constant
chacha_const = b'expand 32-byte k'  # ChaCha20 sigma constant

ea = 0
while True:
    ea = ida_bytes.bin_search(ea, idc.BADADDR, chacha_const, 0)
    if ea == idc.BADADDR:
        break
    print(f"ChaCha20 constant found at: {hex(ea)}")
    
    # Find xrefs to this constant
    for xref in idautils.XrefsTo(ea):
        func = ida_funcs.get_func(xref.frm)
        if func:
            print(f"  Referenced by function: {hex(func.start_ea)}")
    
    ea += len(chacha_const)  # Continue search
```

**Sources:** [analysis/algorithm-recovery.md:9](), [SKILL.md:103-104]()

---

## Custom Algorithm Analysis

When standard signatures don't match, analyze the algorithm structure:

```mermaid
graph TB
    Unknown["Unknown Algorithm<br/>Implementation"] --> IdentLoop["Identify Loop Structures"]
    
    IdentLoop --> FlowChart["ida_gdl.FlowChart(func)<br/>Get basic blocks"]
    
    FlowChart --> LoopDetect["Detect Iteration Patterns:<br/>- Round count<br/>- Block size<br/>- Operation sequences"]
    
    LoopDetect --> ExtractOps["Extract Operations"]
    
    ExtractOps --> DecodeInsn["ida_ua.decode_insn(insn, ea)<br/>Decode instructions"]
    
    DecodeInsn --> AnalyzeOps["Identify Operations:<br/>- XOR (substitution)<br/>- Shifts/Rotations (permutation)<br/>- Additions (diffusion)<br/>- Table lookups (S-boxes)"]
    
    AnalyzeOps --> ExtractImm["Extract Immediate Values<br/>(op_t.value)"]
    
    ExtractImm --> Pattern["Identify Pattern:<br/>- Feistel structure<br/>- Substitution-Permutation Network<br/>- Stream cipher (LFSR)<br/>- Block cipher mode"]
    
    Pattern --> Simulate["Optional: Dynamic Simulation"]
    
    Simulate --> DumpFunc["dump.py<br/>Export function bytes"]
    DumpFunc --> External["External Simulation:<br/>Unicorn/Qiling/Miasm"]
    
    Pattern --> Document["Document Custom Algorithm"]
    External --> Document
```

### Loop Structure Analysis

Custom algorithms typically contain iterative structures. Analyze these to understand the algorithm's rounds:

**Key APIs:**

| Purpose | API | Usage |
|---------|-----|-------|
| Get control flow | `ida_gdl.FlowChart(func)` | Iterate basic blocks |
| Decode instruction | `ida_ua.decode_insn(insn, ea)` | Parse instruction at address |
| Get operand value | `insn.Op1.value`, `insn.Op2.value` | Extract immediate constants |
| Identify loops | Manual CFG analysis | Detect back-edges in FlowChart |

**Example - Analyze Loop Constants:**
```python
import ida_gdl
import ida_ua
import ida_funcs
import idc

func_ea = 0x140001000  # Suspected crypto function
func = ida_funcs.get_func(func_ea)

# Analyze control flow
flowchart = ida_gdl.FlowChart(func)

print(f"Function has {flowchart.size} basic blocks")

# Extract immediate values from all instructions
immediates = set()
for block in flowchart:
    ea = block.start_ea
    while ea < block.end_ea:
        insn = ida_ua.insn_t()
        insn_len = ida_ua.decode_insn(insn, ea)
        if insn_len == 0:
            break
            
        # Check each operand for immediate values
        for op in [insn.Op1, insn.Op2, insn.Op3]:
            if op.type == ida_ua.o_imm:
                immediates.add(op.value)
        
        ea += insn_len

print(f"Found {len(immediates)} unique immediate values")
print("Potential round constants:", [hex(x) for x in sorted(immediates)])
```

**Sources:** [analysis/algorithm-recovery.md:24-31]()

---

### Extracting Immediate Values

Immediate values in cryptographic code often represent:
- Round constants
- Magic numbers
- Polynomial coefficients
- Initial state values

**Instruction Operand Types (ida_ua module):**

| Type Constant | Meaning | Access Method |
|---------------|---------|---------------|
| `o_imm` | Immediate value | `op.value` |
| `o_reg` | Register | `op.reg` |
| `o_mem` | Direct memory | `op.addr` |
| `o_phrase` | Register phrase `[reg]` | `op.reg` |
| `o_displ` | Displacement `[reg+offset]` | `op.reg`, `op.addr` |

**Example - Extract and Categorize Immediates:**
```python
import ida_ua
import idc

def extract_crypto_immediates(func_ea):
    """Extract and categorize immediate values from a function"""
    func = ida_funcs.get_func(func_ea)
    ea = func.start_ea
    
    immediates = {
        'small': [],      # 0-256: potential byte values, table indices
        'medium': [],     # 256-65536: potential word values
        'large': [],      # >65536: potential magic constants
    }
    
    while ea < func.end_ea:
        insn = ida_ua.insn_t()
        insn_len = ida_ua.decode_insn(insn, ea)
        if insn_len == 0:
            break
            
        for op in [insn.Op1, insn.Op2, insn.Op3]:
            if op.type == ida_ua.o_imm:
                val = op.value
                if val <= 0x100:
                    immediates['small'].append(val)
                elif val <= 0x10000:
                    immediates['medium'].append(val)
                else:
                    immediates['large'].append(val)
        
        ea += insn_len
    
    return immediates

# Analyze suspected encryption function
imm = extract_crypto_immediates(0x140001000)
print("Large constants (potential crypto magic numbers):")
for val in set(imm['large']):
    print(f"  {hex(val)}")
```

**Sources:** [analysis/algorithm-recovery.md:29]()

---

### Simulation and Dynamic Analysis

For complex custom algorithms, static analysis may be insufficient. Export the implementation for external simulation:

**Workflow:**

1. **Export Function Bytes:**
   ```bash
   # Using dump.py to export function
   python tools/exec_ida.py target.i64 --file tools/dump.py --args "0x140001000 function crypto_func.bin"
   ```

2. **External Simulation Options:**
   - **Unicorn Engine**: CPU emulation for isolated function execution
   - **Qiling Framework**: Full system emulation with syscall support
   - **Miasm**: Symbolic execution for algorithm discovery

3. **Analysis Approach:**
   - Feed known plaintext/ciphertext pairs
   - Observe intermediate states
   - Identify algorithm structure through behavior

**Note:** External simulation is performed outside IDA-Skill as IDA Pro only supports static analysis.

**Sources:** [analysis/algorithm-recovery.md:30](), [SKILL.md:10](), [SKILL.md:111]()

---

## Practical Examples

### Example 1: Detecting AES Implementation

**Scenario:** Analyze a binary suspected of using AES encryption.

**Step-by-step:**

```python
# 1. Run FindCrypt
# Command: python tools/exec_ida.py sample.i64 --file tools/findcrypt.py
# Output: "AES S-box found at 0x140010000"

# 2. Find functions using the S-box
import idautils
import ida_funcs
import idc

sbox_addr = 0x140010000
crypto_funcs = set()

for xref in idautils.XrefsTo(sbox_addr):
    func = ida_funcs.get_func(xref.frm)
    if func:
        crypto_funcs.add(func.start_ea)

print(f"Found {len(crypto_funcs)} functions using AES S-box")

# 3. Decompile and analyze main encryption function
import ida_hexrays

for func_ea in crypto_funcs:
    func_name = idc.get_func_name(func_ea)
    print(f"\n=== {func_name} at {hex(func_ea)} ===")
    
    cfunc = ida_hexrays.decompile(func_ea)
    print(str(cfunc)[:500])  # Print first 500 chars
    
    # Look for round count (typically 10/12/14 for AES-128/192/256)

# 4. Rename and document
idc.set_name(list(crypto_funcs)[0], "aes_encrypt_ecb")
idc.set_func_cmt(list(crypto_funcs)[0], 
    "AES Encryption (ECB mode)\nS-box: 0x140010000\nKey schedule: separate function", 1)
```

**Sources:** [analysis/algorithm-recovery.md:1-31](), [SKILL.md:86-104]()

---

### Example 2: Identifying Custom XOR Cipher

**Scenario:** Identify a simple custom XOR-based encryption without standard signatures.

```python
# 1. Search for XOR patterns in suspicious functions
import ida_bytes
import ida_ua
import idc

def find_xor_heavy_functions():
    """Find functions with many XOR operations"""
    func_xor_counts = {}
    
    for func_ea in idautils.Functions():
        xor_count = 0
        ea = func_ea
        func = ida_funcs.get_func(ea)
        
        while ea < func.end_ea:
            insn = ida_ua.insn_t()
            insn_len = ida_ua.decode_insn(insn, ea)
            if insn_len == 0:
                break
            
            # Check for XOR instruction
            if idc.print_insn_mnem(ea) == "xor":
                # Exclude "xor reg, reg" (zeroing)
                if insn.Op1.reg != insn.Op2.reg:
                    xor_count += 1
            
            ea += insn_len
        
        if xor_count >= 5:  # Threshold for crypto function
            func_xor_counts[func_ea] = xor_count
    
    return sorted(func_xor_counts.items(), key=lambda x: x[1], reverse=True)

# 2. Analyze top candidates
candidates = find_xor_heavy_functions()
print("Top XOR-heavy functions:")
for func_ea, count in candidates[:5]:
    print(f"{idc.get_func_name(func_ea)} ({hex(func_ea)}): {count} XOR operations")

# 3. Decompile and look for key usage
for func_ea, _ in candidates[:3]:
    cfunc = ida_hexrays.decompile(func_ea)
    code = str(cfunc)
    
    # Look for repeated XOR with same value (potential key)
    if "^" in code:  # Decompiler uses ^ for XOR
        print(f"\n{idc.get_func_name(func_ea)}:")
        print(code)
```

**Sources:** [analysis/algorithm-recovery.md:24-31](), [SKILL.md:92]()

---

### Example 3: Extracting Hash Function Constants

**Scenario:** Extract initialization vectors from a detected hash function.

```python
# 1. Search for SHA-256 IV (first constant: 0x6a09e667)
import ida_bytes
import idc
import struct

sha256_iv1 = struct.pack("<I", 0x6a09e667)  # Little-endian
ea = ida_bytes.bin_search(0, idc.BADADDR, sha256_iv1, 0)

if ea != idc.BADADDR:
    print(f"SHA-256 IV found at {hex(ea)}")
    
    # 2. Extract full IV (8 DWORDs = 32 bytes)
    iv_data = ida_bytes.get_bytes(ea, 32)
    iv_values = struct.unpack("<8I", iv_data)
    
    print("Extracted IV values:")
    for i, val in enumerate(iv_values):
        print(f"  H[{i}] = 0x{val:08x}")
    
    # 3. Verify against known SHA-256 IV
    expected_iv = [
        0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
        0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19
    ]
    
    if list(iv_values) == expected_iv:
        print("✓ Confirmed: Standard SHA-256 implementation")
    else:
        print("✗ Warning: Non-standard IV - possible custom variant")
    
    # 4. Find usage
    for xref in idautils.XrefsTo(ea):
        func = ida_funcs.get_func(xref.frm)
        if func:
            idc.set_name(func.start_ea, "sha256_init")
            print(f"Renamed function at {hex(func.start_ea)} to 'sha256_init'")
```

**Sources:** [analysis/algorithm-recovery.md:13-23](), [SKILL.md:103-104]()

---

## Summary

Algorithm recovery in IDA-Skill follows a structured approach:

1. **Automated Detection** - Use `findcrypt.py` to identify known algorithms
2. **Manual Search** - Use `ida_bytes.bin_search()` for custom signatures
3. **Implementation Analysis** - Use `ida_hexrays.decompile()` to understand algorithm logic
4. **Constant Extraction** - Use `ida_bytes.get_bytes()` to export tables and constants
5. **Custom Analysis** - Use `ida_gdl.FlowChart()` and `ida_ua.decode_insn()` for unknown algorithms
6. **Documentation** - Use `idc.set_name()` and `idc.set_func_cmt()` to annotate findings

The combination of automated tools and manual IDAPython analysis enables recovery of both standard and custom cryptographic implementations.

**Sources:** [analysis/algorithm-recovery.md:1-31](), [SKILL.md:108-110]()

---

# Page: Deobfuscation

# Deobfuscation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [analysis/deobfuscation.md](analysis/deobfuscation.md)

</details>



## Purpose and Scope

This document provides methodology for identifying and reversing code obfuscation techniques in binary executables. It covers detection methods, analysis strategies, and IDAPython-based approaches for handling obfuscated code including control flow flattening, string encryption, virtual machine protection, junk instructions, and call obfuscation.

For cryptographic algorithm identification in obfuscated code, see [Algorithm Recovery](#4.4). For general reverse engineering techniques, see [Common Techniques](#4.11). For malware-specific packing and protection, see [Malware Analysis](#4.1).

**Sources:** [analysis/deobfuscation.md:1-30](), [SKILL.md:123]()

---

## Obfuscation Type Identification

The first step in deobfuscation is identifying which obfuscation techniques are present. Each technique exhibits distinct characteristics in the disassembly and control flow graph.

### Obfuscation Taxonomy

| Obfuscation Type | Characteristics | Detection Method | Analysis Complexity |
|------------------|-----------------|------------------|---------------------|
| **Junk Instructions** | Invalid jumps, dead code, NOPs | `ida_ua.decode_insn()` to analyze jump targets | Low |
| **Instruction Substitution** | Equivalent instruction sequences | Pattern matching against known substitutions | Medium |
| **Control Flow Flattening** | Central dispatcher switch statement | `ida_gdl.FlowChart()` to identify dispatcher | High |
| **Opaque Predicates** | Always-true or always-false conditions | Symbolic execution analysis | High |
| **Call Obfuscation** | Indirect calls, dynamic resolution | `idautils.XrefsFrom()` for call target analysis | Medium |
| **String Encryption** | High-frequency calls to small functions | `idautils.XrefsTo()` for reference counting | Medium |
| **Virtual Machine Protection** | Bytecode interpreter with handler table | `ida_bytes.get_bytes()` + `idautils.Heads()` | Very High |

**Sources:** [analysis/deobfuscation.md:13-21]()

### Obfuscation Detection Workflow

```mermaid
graph TB
    Start["Start Analysis"] --> InitDB["Load i64 database"]
    InitDB --> AnalyzeCFG["Analyze Control Flow<br/>(ida_gdl.FlowChart)"]
    
    AnalyzeCFG --> CheckDispatcher{Detect<br/>dispatcher<br/>pattern?}
    CheckDispatcher -->|Yes| FlagCFF["Flag: Control Flow Flattening"]
    CheckDispatcher -->|No| CheckCalls
    
    FlagCFF --> CheckCalls["Check Call Patterns<br/>(idautils.XrefsFrom)"]
    CheckCalls --> IndirectCalls{Many<br/>indirect<br/>calls?}
    IndirectCalls -->|Yes| FlagCallObf["Flag: Call Obfuscation"]
    IndirectCalls -->|No| CheckStrings
    
    FlagCallObf --> CheckStrings["Analyze String Usage<br/>(idautils.Strings)"]
    CheckStrings --> FewStrings{Very few<br/>readable<br/>strings?}
    FewStrings -->|Yes| CheckHighFreq["Find high-frequency callees<br/>(idautils.XrefsTo)"]
    FewStrings -->|No| CheckHandlers
    
    CheckHighFreq --> SmallFunc{Small function<br/>with many<br/>callers?}
    SmallFunc -->|Yes| FlagStrEnc["Flag: String Encryption"]
    SmallFunc -->|No| CheckHandlers
    
    FlagStrEnc --> CheckHandlers["Check for handler tables<br/>(ida_bytes.get_bytes)"]
    CheckHandlers --> HandlerTable{Handler<br/>table<br/>found?}
    HandlerTable -->|Yes| FlagVM["Flag: VM Protection"]
    HandlerTable -->|No| CheckJunk
    
    FlagVM --> CheckJunk["Scan for junk patterns<br/>(ida_ua.decode_insn)"]
    CheckJunk --> Report["Generate obfuscation report"]
    
    Report --> End["Proceed to deobfuscation"]
```

**Sources:** [analysis/deobfuscation.md:7-11](), [analysis/deobfuscation.md:13-21]()

---

## Control Flow Obfuscation

Control flow flattening is one of the most common obfuscation techniques, transforming structured control flow into a state machine with a central dispatcher.

### Control Flow Flattening Structure

In control flow flattening, the original program structure:
```
if (condition) {
    block_A();
} else {
    block_B();
}
block_C();
```

Is transformed into:
```
state = 0;
while (true) {
    switch (state) {
        case 0: /* check condition */ state = cond ? 1 : 2; break;
        case 1: /* block_A */ state = 3; break;
        case 2: /* block_B */ state = 3; break;
        case 3: /* block_C */ return;
    }
}
```

**Sources:** [analysis/deobfuscation.md:9]()

### Analysis Approach

| Step | Method | IDAPython API |
|------|--------|---------------|
| 1. Identify dispatcher | Look for switch statements with many cases | `ida_gdl.FlowChart(func)` |
| 2. Extract state variable | Find variable updated in each case block | `ida_hexrays.decompile(ea)` |
| 3. Map state transitions | Track state assignments per case | Manual analysis + scripting |
| 4. Reconstruct CFG | Build original control flow graph | Third-party tools or manual |

### Dispatcher Detection Script Pattern

```python
# Example pattern for detecting control flow flattening
# Execute via exec_ida.py

import ida_gdl
import ida_funcs
import idautils

def detect_cff_dispatcher(func_ea):
    """Detect if function uses control flow flattening"""
    flowchart = ida_gdl.FlowChart(ida_funcs.get_func(func_ea))
    
    # Count basic blocks
    block_count = len(list(flowchart))
    
    # Check for single dominant block (dispatcher)
    for block in flowchart:
        successor_count = len(list(block.succs()))
        # Dispatcher typically has many successors
        if successor_count > 10 and successor_count > block_count * 0.3:
            return True, block.start_ea
    
    return False, None
```

This pattern can be executed using `exec_ida.py` as described in [exec_ida.py](#2.2).

**Sources:** [analysis/deobfuscation.md:9](), [SKILL.md:71-81]()

### Opaque Predicates

Opaque predicates are conditions that always evaluate to the same value but are designed to look dynamic. They are often used alongside control flow flattening.

| Predicate Type | Example | Purpose |
|----------------|---------|---------|
| Always-true | `(x*x >= 0)` | Force specific path |
| Always-false | `(x*x < 0)` | Create dead code |
| Context-dependent | `(flag == known_value)` | Obfuscate actual logic |

Detection requires symbolic execution or manual analysis to determine that conditional branches always take the same path.

**Sources:** [analysis/deobfuscation.md:20]()

---

## String Encryption Analysis

String encryption is used to hide meaningful strings (URLs, API names, error messages) from static analysis. The typical pattern involves encrypted string buffers and a decryption function called at runtime.

### String Decryption Architecture

```mermaid
graph LR
    subgraph "Obfuscated Binary"
        EncData["Encrypted String Data<br/>(data segment)"]
        DecFunc["Decryption Function<br/>(small, frequently called)"]
        CallSite1["Call Site 1"]
        CallSite2["Call Site 2"]
        CallSiteN["Call Site N"]
    end
    
    subgraph "Analysis Process"
        FindDecFunc["1. Locate decryption function<br/>(idautils.XrefsTo)"]
        ExtractParams["2. Extract call parameters<br/>(ida_hexrays.decompile)"]
        DumpEncData["3. Dump encrypted data<br/>(ida_bytes.get_bytes)"]
        Decrypt["4. Decrypt strings<br/>(reimplementation or emulation)"]
    end
    
    subgraph "Tools"
        ExecIDA["exec_ida.py"]
        DumpTool["tools/dump.py"]
    end
    
    CallSite1 --> DecFunc
    CallSite2 --> DecFunc
    CallSiteN --> DecFunc
    
    DecFunc --> EncData
    
    FindDecFunc --> DecFunc
    ExtractParams --> CallSite1
    ExtractParams --> CallSite2
    DumpEncData --> EncData
    
    ExecIDA --> FindDecFunc
    ExecIDA --> ExtractParams
    DumpTool --> DumpEncData
```

**Sources:** [analysis/deobfuscation.md:23-29]()

### Decryption Function Identification

| Method | Description | IDAPython Implementation |
|--------|-------------|-------------------------|
| **Reference Count Analysis** | Find small functions with many callers | `len(list(idautils.XrefsTo(func_ea)))` |
| **Size Heuristic** | Decryption functions are typically 20-200 bytes | `ida_funcs.get_func(ea).size()` |
| **Pattern Matching** | Look for XOR loops, bit shifting patterns | `ida_hexrays.decompile(ea)` + manual review |
| **Parameter Analysis** | Usually takes 1-2 parameters (buffer, key) | Analyze decompiled code |

### String Decryption Workflow

1. **Locate Decryption Function**
   ```python
   # Find functions with high reference counts
   for func_ea in idautils.Functions():
       ref_count = len(list(idautils.XrefsTo(func_ea)))
       func_size = ida_funcs.get_func(func_ea).size()
       
       if ref_count > 50 and 20 < func_size < 200:
           print(f"Potential decrypt: {hex(func_ea)}, refs: {ref_count}")
   ```

2. **Extract Call Parameters**
   - Use `ida_hexrays.decompile()` to view calling convention
   - Identify encrypted buffer addresses and keys
   - Document parameter patterns

3. **Batch Decryption**
   - Export encrypted buffers using `tools/dump.py` (see [Dump](#3.4))
   - Reimplement decryption algorithm in Python
   - Apply to all encrypted strings

**Sources:** [analysis/deobfuscation.md:25-29](), [SKILL.md:112]()

---

## Virtual Machine Protection Analysis

VM-based obfuscation replaces native code with bytecode interpreted by a custom virtual machine. This is one of the most complex obfuscation techniques.

### VM Architecture Components

| Component | Description | Detection Method |
|-----------|-------------|------------------|
| **Bytecode** | Custom instruction set stored in data segment | `ida_bytes.get_bytes()` to extract |
| **Handler Table** | Function pointers or address table for opcode handlers | `idautils.Heads()` to scan for pointer arrays |
| **Dispatcher Loop** | Main loop that fetches and dispatches opcodes | `ida_gdl.FlowChart()` to identify loop structure |
| **Virtual Registers** | Context structure simulating CPU registers | Analyze data references in handlers |
| **Handler Functions** | Implement individual virtual instructions | `idautils.XrefsFrom()` from dispatcher |

### VM Analysis Strategy

```mermaid
graph TB
    Start["Identify VM-protected function"] --> FindDispatcher["Locate dispatcher loop<br/>(ida_gdl.FlowChart)"]
    
    FindDispatcher --> ExtractHandlerTable["Extract handler table<br/>(ida_bytes.get_bytes)"]
    
    ExtractHandlerTable --> AnalyzeHandlers["Analyze handler functions"]
    
    AnalyzeHandlers --> Handler1["Handler 0x0: MOV<br/>(ida_hexrays.decompile)"]
    AnalyzeHandlers --> Handler2["Handler 0x1: ADD"]
    AnalyzeHandlers --> Handler3["Handler 0x2: JMP"]
    AnalyzeHandlers --> HandlerN["Handler 0xN: ..."]
    
    Handler1 --> MapOpcodes["Map opcode to semantics"]
    Handler2 --> MapOpcodes
    Handler3 --> MapOpcodes
    HandlerN --> MapOpcodes
    
    MapOpcodes --> ExtractBytecode["Extract bytecode<br/>(ida_bytes.get_bytes)"]
    
    ExtractBytecode --> Disassemble["Disassemble bytecode<br/>(custom script)"]
    
    Disassemble --> Decompile["Decompile to high-level logic<br/>(manual or tool-assisted)"]
```

**Sources:** [analysis/deobfuscation.md:11]()

### Handler Table Extraction

VM handlers are typically stored as:
- Function pointer array in `.data` or `.rdata` segment
- Switch-case jump table
- Computed indirect jumps

Use `idautils.Heads()` to iterate through data segment and `ida_bytes.get_bytes()` to extract potential handler addresses:

```python
# Pattern for handler table extraction
import ida_bytes
import ida_segment
import idautils

def find_handler_table(seg_name=".rdata"):
    """Scan segment for function pointer arrays"""
    seg = ida_segment.get_segm_by_name(seg_name)
    if not seg:
        return
    
    ea = seg.start_ea
    while ea < seg.end_ea:
        # Check for pointer-sized aligned values
        ptr = ida_bytes.get_qword(ea) if ida_bytes.get_inf_attr(idc.INF_IS_64BIT) else ida_bytes.get_dword(ea)
        
        # Check if it points to code segment
        if ida_segment.getseg(ptr) and ida_segment.getseg(ptr).type == ida_segment.SEG_CODE:
            print(f"Potential handler at {hex(ea)}: {hex(ptr)}")
        
        ea += 8 if ida_bytes.get_inf_attr(idc.INF_IS_64BIT) else 4
```

**Sources:** [analysis/deobfuscation.md:11](), [SKILL.md:103-104]()

---

## Call Obfuscation

Call obfuscation replaces direct function calls with indirect mechanisms to hide the call graph.

### Call Obfuscation Techniques

| Technique | Pattern | Analysis Method |
|-----------|---------|-----------------|
| **Indirect Calls** | `call [rax]` instead of `call function` | `idautils.XrefsFrom()` to trace register values |
| **Import Hiding** | Runtime API resolution (GetProcAddress) | Track import resolution code |
| **Thunk Functions** | Proxy functions that redirect to actual target | Analyze one-instruction functions |
| **Return-Oriented** | ROP-like chains for function invocation | Trace stack manipulation |

### Tracing Indirect Calls

When encountering indirect calls, use `idautils.XrefsFrom()` to identify potential call targets:

```python
# Analyze indirect calls in a function
import idautils
import idc

def analyze_indirect_calls(func_ea):
    """Find and trace indirect call targets"""
    for head in idautils.Heads(func_ea, idc.get_func_attr(func_ea, idc.FUNCATTR_END)):
        mnem = idc.print_insn_mnem(head)
        
        if mnem == "call":
            # Check if indirect
            op = idc.print_operand(head, 0)
            if '[' in op or any(reg in op for reg in ['rax', 'rcx', 'rdx']):
                print(f"Indirect call at {hex(head)}: {op}")
                
                # Trace references from this location
                for xref in idautils.XrefsFrom(head, 0):
                    print(f"  Potential target: {hex(xref.to)}")
```

**Sources:** [analysis/deobfuscation.md:21]()

---

## End-to-End Deobfuscation Workflow

This section describes a complete workflow for analyzing obfuscated binaries using IDA-Skill tools.

### Workflow Stages

```mermaid
graph TB
    subgraph "Stage 1: Initialization"
        Init["python init_analysis.py target.exe<br/>(generates .i64, analysis.txt, imports.txt)"]
    end
    
    subgraph "Stage 2: Initial Assessment"
        ReviewInit["Review analysis.txt output"]
        CheckStrings["Check strings_use_subagent_to_analyse.txt<br/>(empty or garbage = encrypted)"]
        CheckImports["Check imports.txt<br/>(API patterns)"]
    end
    
    subgraph "Stage 3: Obfuscation Detection"
        DetectObf["Execute detection script via exec_ida.py"]
        IdentifyTypes["Identify obfuscation types<br/>(CFF, string encryption, VM)"]
    end
    
    subgraph "Stage 4: Targeted Analysis"
        AnalyzeCFF{Control Flow<br/>Flattening?}
        AnalyzeStrEnc{String<br/>Encryption?}
        AnalyzeVM{VM<br/>Protection?}
        
        DeobfCFF["Reconstruct CFG<br/>(manual or third-party tool)"]
        DeobfStr["Extract and decrypt strings<br/>(dump.py + custom script)"]
        DeobfVM["Map handlers and disassemble bytecode<br/>(exec_ida.py scripts)"]
    end
    
    subgraph "Stage 5: Semantic Analysis"
        REAI["Use REAI for function analysis<br/>(tools/reai.py)"]
        FindCrypt["Run FindCrypt for crypto detection<br/>(tools/findcrypt.py)"]
    end
    
    subgraph "Stage 6: Documentation"
        GenReport["Generate comprehensive report"]
        GenYARA["Create detection signatures<br/>(tools/mkyara.py)"]
    end
    
    Init --> ReviewInit
    ReviewInit --> CheckStrings
    CheckStrings --> CheckImports
    CheckImports --> DetectObf
    DetectObf --> IdentifyTypes
    
    IdentifyTypes --> AnalyzeCFF
    IdentifyTypes --> AnalyzeStrEnc
    IdentifyTypes --> AnalyzeVM
    
    AnalyzeCFF -->|Yes| DeobfCFF
    AnalyzeStrEnc -->|Yes| DeobfStr
    AnalyzeVM -->|Yes| DeobfVM
    
    AnalyzeCFF -->|No| REAI
    AnalyzeStrEnc -->|No| REAI
    AnalyzeVM -->|No| REAI
    
    DeobfCFF --> REAI
    DeobfStr --> REAI
    DeobfVM --> REAI
    
    REAI --> FindCrypt
    FindCrypt --> GenReport
    GenReport --> GenYARA
```

**Sources:** [SKILL.md:12-26](), [SKILL.md:106-113]()

### Stage-by-Stage Guide

#### Stage 1: Initialization
```bash
python skills/ida/tools/init_analysis.py target.exe ./output
```
This creates the IDA database and extracts baseline information. See [init_analysis.py](#2.1) for details.

#### Stage 2: Initial Assessment
Review generated files:
- **analysis.txt**: Check entry point decompilation complexity
- **imports.txt**: Look for anti-analysis APIs (IsDebuggerPresent, VirtualProtect)
- **strings_use_subagent_to_analyse.txt**: Empty or garbage indicates encryption

#### Stage 3: Obfuscation Detection
Execute custom detection script:
```bash
python skills/ida/tools/exec_ida.py target.i64 --file detect_obfuscation.py
```

#### Stage 4: Targeted Deobfuscation
Apply appropriate techniques based on detected obfuscation types.

#### Stage 5: Semantic Analysis
- Use **REAI** (see [REAI](#3.1)) to analyze deobfuscated functions
- Run **FindCrypt** (see [FindCrypt](#3.2)) to identify cryptographic algorithms

#### Stage 6: Documentation
- Generate YARA rules using **mkYARA** (see [mkYARA](#3.3))
- Create comprehensive analysis report

**Sources:** [SKILL.md:29-49](), [SKILL.md:71-81]()

---

## IDAPython API Reference for Deobfuscation

Key APIs used in deobfuscation analysis:

### Control Flow Analysis

| Function | Purpose | Usage |
|----------|---------|-------|
| `ida_gdl.FlowChart(func)` | Get control flow graph | Detect dispatcher patterns |
| `ida_funcs.get_func(ea)` | Get function object | Access function properties |
| `ida_funcs.get_func_attr(ea, attr)` | Get function attribute | Check size, flags |

### Instruction Analysis

| Function | Purpose | Usage |
|----------|---------|-------|
| `ida_ua.decode_insn(out, ea)` | Decode instruction | Analyze junk instructions |
| `idc.print_insn_mnem(ea)` | Get instruction mnemonic | Identify call/jmp patterns |
| `idc.print_operand(ea, n)` | Get operand string | Analyze indirect calls |

### Data Extraction

| Function | Purpose | Usage |
|----------|---------|-------|
| `ida_bytes.get_bytes(ea, size)` | Read raw bytes | Extract encrypted data, handler tables |
| `ida_bytes.get_qword(ea)` / `get_dword(ea)` | Read pointer values | Parse handler tables |
| `idautils.Heads(start, end)` | Iterate addresses | Scan for data patterns |

### Cross-Reference Analysis

| Function | Purpose | Usage |
|----------|---------|-------|
| `idautils.XrefsTo(ea)` | Find references to address | Locate decryption function callers |
| `idautils.XrefsFrom(ea, flags)` | Find references from address | Trace indirect call targets |

### Decompilation

| Function | Purpose | Usage |
|----------|---------|-------|
| `ida_hexrays.decompile(ea)` | Decompile function | Understand algorithm logic |
| `idc.get_strlit_contents(ea)` | Get string content | Extract decrypted strings |

**Sources:** [analysis/deobfuscation.md:7-29](), [SKILL.md:83-105]()

---

## Integration with IDA-Skill Tools

IDA-Skill provides several tools that complement deobfuscation workflows:

### Tool Usage Matrix

| Tool | Use Case in Deobfuscation | Command Example |
|------|---------------------------|-----------------|
| **init_analysis.py** | Generate baseline analysis before deobfuscation | `python init_analysis.py target.exe` |
| **exec_ida.py** | Execute deobfuscation scripts on .i64 database | `python exec_ida.py target.i64 --file deobf.py` |
| **reai.py** | Analyze deobfuscated functions semantically | `--code "import tools.reai; tools.reai.analyze_function(0x401000)"` |
| **findcrypt.py** | Detect crypto algorithms in deobfuscated code | Executed via exec_ida.py |
| **dump.py** | Export encrypted data buffers for offline decryption | `--code "import tools.dump; tools.dump.dump_range(0x403000, 1024)"` |
| **mkyara.py** | Generate detection signatures post-deobfuscation | Executed via exec_ida.py |

### Example: String Decryption Pipeline

1. **Identify encrypted string function:**
   ```bash
   python exec_ida.py target.i64 --code "
   import idautils
   for f in idautils.Functions():
       refs = len(list(idautils.XrefsTo(f)))
       if refs > 50:
           print(hex(f), refs)
   "
   ```

2. **Dump encrypted buffers:**
   ```bash
   python exec_ida.py target.i64 --code "
   import tools.dump
   tools.dump.dump_range(0x403000, 8192, 'encrypted_strings.bin')
   "
   ```

3. **Decrypt offline and update database:**
   - Implement decryption in Python
   - Apply to all encrypted buffers
   - Use `idc.set_cmt()` to add decrypted strings as comments

4. **Analyze with REAI:**
   ```bash
   python exec_ida.py target.i64 --code "
   import tools.reai
   tools.reai.analyze_function(0x401000, recursive=True)
   "
   ```

**Sources:** [SKILL.md:106-113](), [analysis/deobfuscation.md:23-29]()

---

## Summary Table: Obfuscation vs. Deobfuscation Techniques

| Obfuscation Technique | Detection API | Analysis API | Recommended Approach |
|-----------------------|---------------|--------------|----------------------|
| Control Flow Flattening | `ida_gdl.FlowChart()` | `ida_hexrays.decompile()` | Third-party tools or manual CFG reconstruction |
| String Encryption | `idautils.XrefsTo()` | `ida_bytes.get_bytes()` + `tools.dump` | Extract and decrypt offline |
| VM Protection | `ida_bytes.get_bytes()` | `idautils.XrefsFrom()` | Map handlers, disassemble bytecode |
| Junk Instructions | `ida_ua.decode_insn()` | Pattern matching | NOP out or ignore during analysis |
| Instruction Substitution | Manual pattern analysis | `ida_bytes.patch_bytes()` | Normalize to standard instructions |
| Opaque Predicates | Symbolic execution | `ida_hexrays.decompile()` | Identify constant conditions manually |
| Call Obfuscation | `idautils.XrefsFrom()` | `idc.print_operand()` | Trace register/memory for call targets |

**Sources:** [analysis/deobfuscation.md:7-29]()

---

# Page: Driver Analysis

# Driver Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [analysis/driver-analysis.md](analysis/driver-analysis.md)

</details>



## Purpose and Scope

This document provides methodology for analyzing Windows kernel-mode drivers (.sys files) and detecting rootkit techniques using IDA-Skill. It covers driver entry point identification, IRP dispatch table analysis, IOCTL handler examination, and rootkit detection patterns including SSDT hooks, IDT modifications, inline hooks, and Direct Kernel Object Manipulation (DKOM).

For general reverse engineering techniques, see [Common Techniques](#4.11). For malware-specific analysis workflows, see [Malware Analysis](#4.1). For vulnerability identification in drivers, see [Vulnerability Analysis](#4.2).

**Sources**: [analysis/driver-analysis.md:1-22](), [SKILL.md:124]()

## Driver Structure Overview

Windows kernel drivers follow a standard structure with well-defined entry points and dispatch mechanisms. Understanding this architecture is essential for systematic analysis.

```mermaid
graph TB
    DriverEntry["DriverEntry<br/>(Entry Point)"]
    DriverObject["DRIVER_OBJECT<br/>Structure"]
    MajorFunction["MajorFunction[28]<br/>(IRP Dispatch Table)"]
    
    IRP_CREATE["IRP_MJ_CREATE<br/>(0x00)"]
    IRP_CLOSE["IRP_MJ_CLOSE<br/>(0x02)"]
    IRP_DEVICE_CONTROL["IRP_MJ_DEVICE_CONTROL<br/>(0x0E)"]
    IRP_READ["IRP_MJ_READ<br/>(0x03)"]
    IRP_WRITE["IRP_MJ_WRITE<br/>(0x04)"]
    
    IOCTL_Handler["IOCTL Handler"]
    DeviceControl["IoGetCurrentIrpStackLocation"]
    ControlCode["IRP.Parameters.DeviceIoControl.IoControlCode"]
    
    DriverEntry -->|"Initializes"| DriverObject
    DriverObject -->|"Contains"| MajorFunction
    
    MajorFunction -->|"Index 0x00"| IRP_CREATE
    MajorFunction -->|"Index 0x02"| IRP_CLOSE
    MajorFunction -->|"Index 0x0E"| IRP_DEVICE_CONTROL
    MajorFunction -->|"Index 0x03"| IRP_READ
    MajorFunction -->|"Index 0x04"| IRP_WRITE
    
    IRP_DEVICE_CONTROL -->|"Dispatches to"| IOCTL_Handler
    IOCTL_Handler -->|"Calls"| DeviceControl
    IOCTL_Handler -->|"Switches on"| ControlCode
```

**Diagram: Windows Driver Architecture**

**Sources**: [analysis/driver-analysis.md:5-12]()

## Locating DriverEntry

The `DriverEntry` function is the initialization entry point for all Windows drivers, analogous to `main()` in user-mode applications.

### Identification Method

| Approach | IDAPython API | Details |
|----------|---------------|---------|
| Entry Point Address | `idc.get_inf_attr(idc.INF_START_EA)` | Returns the binary entry point, typically `DriverEntry` |
| Symbol Table | `idautils.Names()` | Search for "DriverEntry" symbol if available |
| Pattern Matching | `ida_search.find_binary()` | Search for common prologue patterns |

### Analysis Workflow

```mermaid
sequenceDiagram
    participant User as "Analyst"
    participant InitTool as "init_analysis.py"
    participant ExecIDA as "exec_ida.py"
    participant IDA as "IDA Database"
    
    User->>InitTool: "Analyze driver.sys"
    InitTool->>IDA: "Create .i64 database"
    InitTool-->>User: "analysis.txt (OEP decompilation)"
    
    User->>ExecIDA: "Get DriverEntry address"
    ExecIDA->>IDA: "idc.get_inf_attr(INF_START_EA)"
    IDA-->>ExecIDA: "Entry point: 0x140001000"
    ExecIDA-->>User: "DriverEntry address"
    
    User->>ExecIDA: "Decompile DriverEntry"
    ExecIDA->>IDA: "ida_hexrays.decompile(0x140001000)"
    IDA-->>ExecIDA: "Pseudocode with DRIVER_OBJECT setup"
    ExecIDA-->>User: "DriverEntry pseudocode"
```

**Diagram: DriverEntry Location Workflow**

### Example Code Execution

```bash
# Get entry point address
python tools/exec_ida.py driver.i64 --code "print('DriverEntry:', hex(idc.get_inf_attr(idc.INF_START_EA)))"

# Decompile DriverEntry
python tools/exec_ida.py driver.i64 --code "
import ida_hexrays
ea = idc.get_inf_attr(idc.INF_START_EA)
cfunc = ida_hexrays.decompile(ea)
print(cfunc)
"
```

**Sources**: [analysis/driver-analysis.md:9](), [SKILL.md:77-78](), [SKILL.md:92]()

## IRP Dispatch Table Analysis

The `MajorFunction` array in `DRIVER_OBJECT` contains function pointers for handling different IRP (I/O Request Packet) types. This table is populated during `DriverEntry` initialization.

### Structure Layout

The `DRIVER_OBJECT.MajorFunction` array contains 28 entries (indices 0x00-0x1B), each a function pointer to an IRP handler.

```mermaid
graph LR
    subgraph "DRIVER_OBJECT Structure"
        Base["Base + 0x00<br/>Type/Size"]
        DeviceObject["Base + 0x08<br/>DeviceObject"]
        MajorFunctionPtr["Base + 0x70<br/>MajorFunction[0]"]
    end
    
    subgraph "MajorFunction Array (28 entries)"
        MF_00["[0] CREATE"]
        MF_02["[2] CLOSE"]
        MF_03["[3] READ"]
        MF_04["[4] WRITE"]
        MF_0E["[14] DEVICE_CONTROL"]
        MF_Others["[...] Other IRPs"]
    end
    
    subgraph "Handler Functions"
        Handler_Create["CreateHandler<br/>function"]
        Handler_Close["CloseHandler<br/>function"]
        Handler_IOCTL["IOCTLHandler<br/>function"]
    end
    
    MajorFunctionPtr --> MF_00
    MajorFunctionPtr --> MF_02
    MajorFunctionPtr --> MF_0E
    MajorFunctionPtr --> MF_Others
    
    MF_00 --> Handler_Create
    MF_02 --> Handler_Close
    MF_0E --> Handler_IOCTL
```

**Diagram: IRP Dispatch Table Structure**

### Extraction Method

| Step | IDAPython Operation | Purpose |
|------|---------------------|---------|
| 1. Locate table | Find `MajorFunction` assignment in `DriverEntry` | Identify table base address |
| 2. Read entries | `ida_bytes.get_qword(addr + i*8)` for each index | Extract function pointers |
| 3. Identify handlers | `idc.get_func_name(ptr)` | Name each handler |
| 4. Decompile | `ida_hexrays.decompile(ptr)` | Analyze handler logic |

### Example Extraction Script

```python
# Execute via exec_ida.py
import ida_bytes
import idc
import idautils

# Find DriverEntry
driver_entry = idc.get_inf_attr(idc.INF_START_EA)
print(f"DriverEntry: {hex(driver_entry)}")

# Parse DriverEntry to find MajorFunction table assignments
# Look for patterns like: DriverObject->MajorFunction[index] = handler
cfunc = ida_hexrays.decompile(driver_entry)
print("Decompiled DriverEntry:")
print(str(cfunc))

# If MajorFunction table base is identified (example at 0x1400020E0):
major_func_base = 0x1400020E0
irp_names = {
    0x00: "IRP_MJ_CREATE",
    0x02: "IRP_MJ_CLOSE", 
    0x03: "IRP_MJ_READ",
    0x04: "IRP_MJ_WRITE",
    0x0E: "IRP_MJ_DEVICE_CONTROL"
}

print("\nIRP Dispatch Table:")
for index, name in irp_names.items():
    handler_ptr = ida_bytes.get_qword(major_func_base + index * 8)
    handler_name = idc.get_func_name(handler_ptr)
    print(f"  [{index:02X}] {name}: {handler_name} @ {hex(handler_ptr)}")
```

**Sources**: [analysis/driver-analysis.md:10](), [SKILL.md:103-104]()

## IOCTL Handler Analysis

The `IRP_MJ_DEVICE_CONTROL` handler processes IOCTL (I/O Control) requests, which are the primary communication mechanism between user-mode and kernel-mode components.

### IOCTL Structure

```mermaid
graph TB
    UserMode["User Mode Application"]
    DeviceIoControl["DeviceIoControl API"]
    
    subgraph "Kernel Mode"
        IRP["IRP Structure"]
        StackLocation["IO_STACK_LOCATION"]
        Parameters["Parameters.DeviceIoControl"]
        
        IoControlCode["IoControlCode<br/>(DWORD)"]
        InputBuffer["InputBuffer<br/>(Type3InputBuffer)"]
        OutputBuffer["OutputBuffer<br/>(UserBuffer)"]
        
        IOCTLDispatch["IOCTL Dispatch Handler"]
        Switch["Switch Statement"]
        
        Handler_A["Handler for<br/>IOCTL_CODE_A"]
        Handler_B["Handler for<br/>IOCTL_CODE_B"]
        Handler_C["Handler for<br/>IOCTL_CODE_C"]
    end
    
    UserMode -->|"Sends request"| DeviceIoControl
    DeviceIoControl -->|"Creates"| IRP
    IRP --> StackLocation
    StackLocation --> Parameters
    Parameters --> IoControlCode
    Parameters --> InputBuffer
    Parameters --> OutputBuffer
    
    IOCTLDispatch -->|"Reads"| IoControlCode
    IOCTLDispatch --> Switch
    Switch -->|"Case 0x222004"| Handler_A
    Switch -->|"Case 0x222008"| Handler_B
    Switch -->|"Case 0x22200C"| Handler_C
```

**Diagram: IOCTL Request Flow**

### Analysis Checklist

| Target | Method | API Functions |
|--------|--------|---------------|
| Locate handler | Find `MajorFunction[0x0E]` entry | `ida_bytes.get_qword()` |
| Decompile logic | Generate pseudocode | `ida_hexrays.decompile()` |
| Identify IOCTL codes | Find switch/if statements on control code | Manual inspection of decompilation |
| Extract buffer operations | Look for `InputBuffer`, `OutputBuffer` access | `idautils.XrefsTo()` for buffer addresses |
| Validate input | Find length checks, buffer validation | Pattern search for comparison operations |

### Common IOCTL Patterns

IOCTL handlers typically follow this structure:

1. Get current IRP stack location: `IoGetCurrentIrpStackLocation(Irp)`
2. Extract control code: `stackLocation->Parameters.DeviceIoControl.IoControlCode`
3. Switch on control code
4. Process input/output buffers
5. Set IRP status and information

### Example Analysis Command

```bash
# Decompile IOCTL handler at known address
python tools/exec_ida.py driver.i64 --code "
import ida_hexrays
ioctl_handler = 0x140001500  # Address from MajorFunction[0x0E]
cfunc = ida_hexrays.decompile(ioctl_handler)
print('IOCTL Handler Pseudocode:')
print(cfunc)
"
```

**Sources**: [analysis/driver-analysis.md:11](), [SKILL.md:92]()

## Kernel API Identification

Drivers interact with the Windows kernel through specific APIs, typically prefixed with `Zw*` (user-mode accessible) or `Nt*` (kernel-mode only).

### Common Kernel API Categories

| Category | Example APIs | Purpose |
|----------|--------------|---------|
| Process/Thread | `PsCreateSystemThread`, `PsGetCurrentProcess`, `PsLookupProcessByProcessId` | Process management |
| Memory | `MmAllocateContiguousMemory`, `MmMapIoSpace`, `MmCopyVirtualMemory` | Memory operations |
| Registry | `ZwCreateKey`, `ZwSetValueKey`, `ZwQueryValueKey` | Registry manipulation |
| File System | `ZwCreateFile`, `ZwReadFile`, `ZwWriteFile` | File operations |
| Object | `ObReferenceObjectByHandle`, `ObOpenObjectByPointer` | Object management |
| IRP | `IoCreateDevice`, `IoDeleteDevice`, `IoCompleteRequest` | IRP handling |

### Identification Script

```python
# Execute via exec_ida.py
import idautils
import idc

# Find all imported kernel APIs
print("Kernel API Usage:")
print("-" * 60)

# Get all names in the binary
kernel_apis = []
for name in idautils.Names():
    name_str = name[1]  # name is (ea, string)
    # Filter for common kernel API prefixes
    if any(name_str.startswith(prefix) for prefix in ['Zw', 'Nt', 'Rtl', 'Mm', 'Io', 'Ps', 'Ob', 'Ke', 'Ex']):
        kernel_apis.append((name[0], name_str))

# Sort and display
kernel_apis.sort(key=lambda x: x[1])
for ea, api_name in kernel_apis:
    # Find cross-references to this API
    xrefs = list(idautils.XrefsTo(ea))
    print(f"{api_name} @ {hex(ea)}: {len(xrefs)} references")
    for xref in xrefs[:3]:  # Show first 3 callers
        caller_name = idc.get_func_name(xref.frm)
        print(f"  -> Called from {caller_name} @ {hex(xref.frm)}")
```

**Sources**: [analysis/driver-analysis.md:12](), [SKILL.md:99-100]()

## Rootkit Detection Techniques

Rootkits use various hooking techniques to intercept and manipulate kernel operations. IDA-Skill can identify these patterns through static analysis.

```mermaid
graph TB
    subgraph "Rootkit Hooking Targets"
        SSDT["SSDT<br/>(System Service<br/>Descriptor Table)"]
        IDT["IDT<br/>(Interrupt<br/>Descriptor Table)"]
        FunctionPrologue["Function Prologue<br/>(Inline Hooks)"]
        KernelStructs["Kernel Structures<br/>(DKOM)"]
    end
    
    subgraph "Detection Methods"
        SSDT_Check["Find KeServiceDescriptorTable<br/>references"]
        IDT_Check["Find IDTR/SIDT<br/>instructions"]
        Inline_Check["Check function headers<br/>for JMP/CALL patches"]
        DKOM_Check["Find EPROCESS/KTHREAD<br/>list manipulation"]
    end
    
    subgraph "IDAPython APIs"
        XrefsTo["idautils.XrefsTo()"]
        DecodeInsn["ida_ua.decode_insn()"]
        GetBytes["ida_bytes.get_bytes()"]
        Decompile["ida_hexrays.decompile()"]
    end
    
    SSDT --> SSDT_Check
    IDT --> IDT_Check
    FunctionPrologue --> Inline_Check
    KernelStructs --> DKOM_Check
    
    SSDT_Check --> XrefsTo
    IDT_Check --> DecodeInsn
    Inline_Check --> GetBytes
    DKOM_Check --> Decompile
```

**Diagram: Rootkit Detection Strategy**

**Sources**: [analysis/driver-analysis.md:14-21]()

### SSDT Hook Detection

The System Service Descriptor Table (SSDT) contains pointers to kernel system call handlers. Rootkits modify these pointers to intercept system calls.

#### Detection Method

| Step | IDAPython API | Purpose |
|------|---------------|---------|
| 1. Find SSDT symbol | `idautils.Names()` filter for "KeServiceDescriptorTable" | Locate SSDT structure |
| 2. Find references | `idautils.XrefsTo(ssdt_addr)` | Identify code accessing SSDT |
| 3. Analyze modifications | `ida_hexrays.decompile(xref.frm)` | Check for write operations |
| 4. Identify hook targets | Manual analysis of SSDT index calculations | Determine which syscalls are hooked |

#### Example Detection Script

```python
# Execute via exec_ida.py
import idautils
import idc
import ida_hexrays

print("=== SSDT Hook Detection ===\n")

# Find KeServiceDescriptorTable symbol
ssdt_addr = idc.get_name_ea_simple("KeServiceDescriptorTable")
if ssdt_addr != idc.BADADDR:
    print(f"KeServiceDescriptorTable found @ {hex(ssdt_addr)}")
    
    # Find all references
    xrefs = list(idautils.XrefsTo(ssdt_addr))
    print(f"Found {len(xrefs)} references to SSDT\n")
    
    for xref in xrefs:
        func_name = idc.get_func_name(xref.frm)
        print(f"Reference from {func_name} @ {hex(xref.frm)}")
        
        # Decompile the referencing function
        try:
            cfunc = ida_hexrays.decompile(xref.frm)
            # Look for write operations (assignments to SSDT entries)
            func_str = str(cfunc)
            if "KeServiceDescriptorTable" in func_str and "=" in func_str:
                print("  [!] POTENTIAL SSDT HOOK DETECTED")
                print(f"  Decompiled code:\n{func_str[:500]}")
        except:
            pass
else:
    print("KeServiceDescriptorTable not found (may be obfuscated)")
```

**Sources**: [analysis/driver-analysis.md:18](), [SKILL.md:99]()

### IDT Hook Detection

The Interrupt Descriptor Table (IDT) controls interrupt handling. Rootkits modify IDT entries to intercept hardware interrupts or exceptions.

#### Detection Method

| Step | IDAPython API | Purpose |
|------|---------------|---------|
| 1. Search SIDT/LIDT | `ida_search.find_text()` for "sidt"/"lidt" | Find IDT manipulation instructions |
| 2. Decode instructions | `ida_ua.decode_insn(ea)` | Parse instruction operands |
| 3. Track IDT modifications | Manual analysis of instruction sequences | Identify which interrupt vectors are hooked |

#### Example Detection Script

```python
# Execute via exec_ida.py
import ida_search
import ida_ua
import idc

print("=== IDT Hook Detection ===\n")

# Search for SIDT (Store IDT Register) instructions
ea = ida_search.find_text(idc.get_inf_attr(idc.INF_MIN_EA), 0, 0, "sidt", ida_search.SEARCH_DOWN)

sidt_locations = []
while ea != idc.BADADDR:
    sidt_locations.append(ea)
    ea = ida_search.find_text(ea + 1, 0, 0, "sidt", ida_search.SEARCH_DOWN)

print(f"Found {len(sidt_locations)} SIDT instructions\n")

for loc in sidt_locations:
    func_name = idc.get_func_name(loc)
    print(f"SIDT @ {hex(loc)} in {func_name}")
    
    # Decode instruction
    insn = ida_ua.insn_t()
    if ida_ua.decode_insn(insn, loc) > 0:
        print(f"  Instruction: {idc.GetDisasm(loc)}")
    
    # Check for subsequent IDT modifications (LIDT)
    search_range = 100
    for i in range(1, search_range):
        check_ea = loc + i
        if "lidt" in idc.GetDisasm(check_ea).lower():
            print(f"  [!] POTENTIAL IDT HOOK: LIDT found @ {hex(check_ea)}")
            break
```

**Sources**: [analysis/driver-analysis.md:19](), [SKILL.md:103]()

### Inline Hook Detection

Inline hooks modify the first few bytes of target functions with JMP or CALL instructions that redirect execution to malicious code.

#### Detection Pattern

Typical inline hook patterns:
- `E9 XX XX XX XX` - JMP rel32 (5 bytes)
- `FF 25 XX XX XX XX` - JMP [rip+offset] (6 bytes)
- `48 B8 XX XX XX XX XX XX XX XX FF E0` - MOV RAX, addr; JMP RAX (12 bytes)

#### Example Detection Script

```python
# Execute via exec_ida.py
import ida_bytes
import ida_funcs
import idautils
import idc

print("=== Inline Hook Detection ===\n")

suspicious_functions = []

# Check all functions for suspicious prologues
for func_ea in idautils.Functions():
    func_name = idc.get_func_name(func_ea)
    
    # Read first 16 bytes of function
    func_bytes = ida_bytes.get_bytes(func_ea, 16)
    if not func_bytes:
        continue
    
    # Check for JMP instruction at function start
    if func_bytes[0] == 0xE9:  # JMP rel32
        target = func_ea + 5 + int.from_bytes(func_bytes[1:5], 'little', signed=True)
        suspicious_functions.append((func_ea, func_name, "JMP rel32", target))
    
    elif func_bytes[0:2] == b'\xFF\x25':  # JMP [rip+offset]
        suspicious_functions.append((func_ea, func_name, "JMP [rip+offset]", None))
    
    elif func_bytes[0:2] == b'\x48\xB8':  # MOV RAX, addr
        if len(func_bytes) >= 12 and func_bytes[10:12] == b'\xFF\xE0':  # JMP RAX
            suspicious_functions.append((func_ea, func_name, "MOV RAX; JMP RAX", None))

print(f"Found {len(suspicious_functions)} suspicious function prologues:\n")
for func_ea, func_name, pattern, target in suspicious_functions:
    print(f"{func_name} @ {hex(func_ea)}")
    print(f"  Pattern: {pattern}")
    if target:
        print(f"  Target: {hex(target)} ({idc.get_func_name(target)})")
    print(f"  Bytes: {ida_bytes.get_bytes(func_ea, 16).hex()}")
    print()
```

**Sources**: [analysis/driver-analysis.md:20](), [SKILL.md:103-104]()

### DKOM (Direct Kernel Object Manipulation) Detection

DKOM involves directly modifying kernel data structures (e.g., process lists, thread lists) to hide malicious objects from system enumeration.

#### Common DKOM Targets

| Structure | Manipulation | Purpose |
|-----------|--------------|---------|
| `EPROCESS` | Unlink from `ActiveProcessLinks` | Hide process from task list |
| `KTHREAD` | Remove from `ThreadListHead` | Hide thread |
| `DRIVER_OBJECT` | Unlink from `DriverSection` list | Hide driver |
| Token privileges | Modify `_SEP_TOKEN_PRIVILEGES` | Elevate privileges |

#### Detection Method

Look for:
1. References to documented structure offsets (e.g., `EPROCESS.ActiveProcessLinks` at offset `+0x2F0`)
2. List manipulation functions (`RemoveEntryList`, direct Flink/Blink modification)
3. Suspicious pointer arithmetic followed by writes

#### Example Detection Script

```python
# Execute via exec_ida.py
import ida_hexrays
import idautils
import idc

print("=== DKOM Detection ===\n")

# Known EPROCESS structure field names
eprocess_fields = ['ActiveProcessLinks', 'ThreadListHead', 'Token', 'ImageFileName']

# Search for functions that reference EPROCESS-related strings or offsets
for func_ea in idautils.Functions():
    func_name = idc.get_func_name(func_ea)
    
    try:
        cfunc = ida_hexrays.decompile(func_ea)
        func_str = str(cfunc)
        
        # Check for EPROCESS field references
        suspicious = False
        for field in eprocess_fields:
            if field.lower() in func_str.lower():
                suspicious = True
                break
        
        # Check for list manipulation patterns
        if 'Flink' in func_str or 'Blink' in func_str:
            suspicious = True
        
        if suspicious:
            print(f"\n[!] Potential DKOM in {func_name} @ {hex(func_ea)}")
            # Look for writes to list entries
            if '=' in func_str and ('Flink' in func_str or 'Blink' in func_str):
                print("  [!!] LIST MANIPULATION DETECTED")
            print(f"  Excerpt:\n{func_str[:800]}")
    except:
        pass
```

**Sources**: [analysis/driver-analysis.md:21](), [SKILL.md:92]()

## Complete Analysis Workflow

This section provides an end-to-end workflow for analyzing a driver sample using IDA-Skill.

```mermaid
sequenceDiagram
    participant Analyst
    participant InitTool as "init_analysis.py"
    participant ExecTool as "exec_ida.py"
    participant REAI as "reai.py"
    participant Database as ".i64 Database"
    
    Analyst->>InitTool: "1. python init_analysis.py rootkit.sys"
    InitTool->>Database: "Create database, extract baseline"
    InitTool-->>Analyst: "analysis.txt, imports.txt, strings.txt"
    
    Analyst->>Analyst: "2. Review analysis.txt<br/>(DriverEntry decompilation)"
    
    Analyst->>ExecTool: "3. Extract IRP dispatch table"
    ExecTool->>Database: "Parse MajorFunction array"
    ExecTool-->>Analyst: "List of IRP handlers"
    
    Analyst->>ExecTool: "4. Decompile IOCTL handler"
    ExecTool->>Database: "ida_hexrays.decompile(handler_ea)"
    ExecTool-->>Analyst: "IOCTL code pseudocode"
    
    Analyst->>ExecTool: "5. Enumerate kernel API usage"
    ExecTool->>Database: "Filter Zw*/Nt* imports"
    ExecTool-->>Analyst: "Kernel API call graph"
    
    Analyst->>ExecTool: "6. Run rootkit detection<br/>(SSDT/IDT/Inline/DKOM)"
    ExecTool->>Database: "Pattern matching + xref analysis"
    ExecTool-->>Analyst: "Suspicious findings report"
    
    Analyst->>REAI: "7. Semantic analysis of<br/>suspicious functions"
    REAI->>Database: "Read function code"
    REAI->>REAI: "Query LLM for interpretation"
    REAI->>Database: "Add comments and rename"
    REAI-->>Analyst: "Enhanced understanding"
    
    Analyst->>Analyst: "8. Synthesize findings:<br/>- Hooking techniques<br/>- Hidden functionality<br/>- IOCTLs exposed<br/>- Malicious behavior"
```

**Diagram: Complete Driver Analysis Workflow**

### Step-by-Step Commands

```bash
# Step 1: Initialize analysis
python tools/init_analysis.py rootkit.sys ./output

# Step 2: Review baseline output
cat output/analysis.txt
cat output/imports.txt

# Step 3: Extract IRP dispatch table
python tools/exec_ida.py output/rootkit.i64 --file scripts/extract_irp_table.py

# Step 4: Decompile specific handlers
python tools/exec_ida.py output/rootkit.i64 --code "
import ida_hexrays
ioctl_handler = 0x140001500
print(ida_hexrays.decompile(ioctl_handler))
"

# Step 5: Enumerate kernel APIs
python tools/exec_ida.py output/rootkit.i64 --file scripts/kernel_api_enum.py

# Step 6: Run rootkit detection suite
python tools/exec_ida.py output/rootkit.i64 --file scripts/detect_ssdt_hooks.py
python tools/exec_ida.py output/rootkit.i64 --file scripts/detect_inline_hooks.py
python tools/exec_ida.py output/rootkit.i64 --file scripts/detect_dkom.py

# Step 7: Use REAI for semantic analysis
python tools/exec_ida.py output/rootkit.i64 --file tools/reai.py --mode analyze

# Step 8: Generate YARA signature for detected malicious code
python tools/exec_ida.py output/rootkit.i64 --file tools/mkyara.py
```

**Sources**: [SKILL.md:12-25](), [SKILL.md:69-81](), [SKILL.md:108-112]()

## Integration with Other Tools

Driver analysis often benefits from combining multiple IDA-Skill tools:

| Tool | Application in Driver Analysis | Reference |
|------|-------------------------------|-----------|
| `init_analysis.py` | Extract baseline driver information | [init_analysis.py](#2.1) |
| `exec_ida.py` | Execute custom analysis scripts | [exec_ida.py](#2.2) |
| `reai.py` | Understand complex hooking logic semantically | [REAI](#3.1) |
| `findcrypt.py` | Identify encryption in driver communication | [FindCrypt](#3.2) |
| `mkyara.py` | Generate signatures for rootkit components | [mkYARA](#3.3) |
| `dump.py` | Export shellcode or payload sections | [Dump](#3.4) |

### Example: Combined Analysis

```bash
# 1. Initialize
python tools/init_analysis.py driver.sys ./work

# 2. Find crypto (potential encrypted C2 communication)
python tools/exec_ida.py work/driver.i64 --file tools/findcrypt.py

# 3. Analyze suspicious functions with REAI
python tools/exec_ida.py work/driver.i64 --file tools/reai.py --mode analyze

# 4. Generate detection signature
python tools/exec_ida.py work/driver.i64 --file tools/mkyara.py

# 5. Dump payload if found
python tools/exec_ida.py work/driver.i64 --code "
import ida_bytes
# Assuming payload found at 0x140003000, size 0x1000
payload = ida_bytes.get_bytes(0x140003000, 0x1000)
with open('payload.bin', 'wb') as f:
    f.write(payload)
print('Payload dumped')
"
```

**Sources**: [SKILL.md:108-113](), [SKILL.md:133-135]()

## Common Driver Analysis Patterns

### Pattern 1: Legitimate Driver

```
DriverEntry
  └─> IoCreateDevice (create device object)
  └─> IoCreateSymbolicLink (create user-accessible name)
  └─> Set MajorFunction handlers (standard IRP processing)
  └─> Return STATUS_SUCCESS
```

### Pattern 2: Rootkit Driver

```
DriverEntry
  └─> Hide driver (unlink from PsLoadedModuleList)
  └─> Hook SSDT (modify KeServiceDescriptorTable entries)
  └─> Inline hook (patch function prologues)
  └─> DKOM (manipulate EPROCESS lists)
  └─> Create hidden device/port (no symbolic link)
  └─> Install filter driver (intercept I/O)
```

### Pattern 3: Filter Driver

```
DriverEntry
  └─> IoRegisterFsRegistrationChange (register for filesystem mount)
  └─> Set MajorFunction handlers with passthrough logic
  └─> IoAttachDeviceToDeviceStack (attach to target driver stack)
  └─> IRP handlers:
       ├─> Inspect/modify IRP
       ├─> IoCallDriver (pass to lower driver)
       └─> IoCompleteRequest
```

**Sources**: [analysis/driver-analysis.md:5-21]()

## Reference Tables

### Key IDAPython Functions for Driver Analysis

| Function | Purpose | Common Usage |
|----------|---------|--------------|
| `idc.get_inf_attr(idc.INF_START_EA)` | Get binary entry point | Locate DriverEntry |
| `ida_bytes.get_qword(ea)` | Read 64-bit value | Extract function pointers from tables |
| `ida_hexrays.decompile(ea)` | Generate pseudocode | Analyze function logic |
| `idautils.XrefsTo(ea)` | Find references to address | Track API usage, SSDT access |
| `ida_ua.decode_insn(insn, ea)` | Decode instruction | Parse low-level operations |
| `ida_bytes.get_bytes(ea, size)` | Read raw bytes | Check for inline hooks |
| `idautils.Names()` | Enumerate all symbols | Find kernel API imports |
| `idautils.Functions()` | Enumerate all functions | Systematic driver scanning |

**Sources**: [analysis/driver-analysis.md:7-21](), [SKILL.md:85-104]()

### Windows Driver Structures

| Structure | Size (x64) | Key Fields | Offset |
|-----------|------------|------------|--------|
| `DRIVER_OBJECT` | 0x150 | `MajorFunction[28]` | +0x70 |
| `DEVICE_OBJECT` | 0xB8 | `DriverObject`, `DeviceExtension` | +0x08, +0x28 |
| `IRP` | 0x70 | `IoStatus`, `UserBuffer` | +0x30, +0x50 |
| `IO_STACK_LOCATION` | 0x48 | `MajorFunction`, `Parameters` | +0x00, +0x08 |

### Common IOCTL Structure Macros

```c
// IOCTL code construction
#define CTL_CODE(DeviceType, Function, Method, Access) \
    (((DeviceType) << 16) | ((Access) << 14) | ((Function) << 2) | (Method))

// Example: 0x222004 = CTL_CODE(0x22, 0x800, METHOD_BUFFERED, FILE_ANY_ACCESS)
```

**Sources**: [analysis/driver-analysis.md:10-11]()

## Further Reading

- For general IDA Pro techniques: [Common Techniques](#4.11)
- For malware-specific driver analysis: [Malware Analysis](#4.1)
- For vulnerability hunting in drivers: [Vulnerability Analysis](#4.2)
- For complete IDAPython API reference: [IDAPython API Reference](#5)
- For REAI semantic analysis: [REAI - AI Function Analysis](#3.1)

**Sources**: [SKILL.md:115-135]()

---

# Page: Firmware Analysis

# Firmware Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [analysis/firmware-analysis.md](analysis/firmware-analysis.md)

</details>



## Purpose and Scope

This document provides guidance for reverse engineering embedded system firmware using IDA-Skill. Firmware analysis presents unique challenges compared to standard executable analysis due to the absence of standard file formats, unknown load addresses, and tight coupling with hardware. This guide covers architecture identification, base address determination, function discovery, and hardware interaction analysis specific to firmware binaries.

For general reverse engineering techniques applicable to firmware, see [Common Techniques](#4.11). For analyzing malicious firmware samples, refer to [Malware Analysis](#4.1). For vulnerability research in embedded devices, see [Vulnerability Analysis](#4.2).

Sources: [analysis/firmware-analysis.md:1-3](), [SKILL.md:125]()

## Firmware Analysis Challenges

Firmware binaries differ fundamentally from standard executables:

| Challenge | Description | Impact on Analysis |
|-----------|-------------|-------------------|
| **No File Headers** | Raw binary without PE/ELF structure | Cannot auto-detect architecture or entry point |
| **Unknown Load Address** | Base address not embedded in file | All addresses require manual correction |
| **Proprietary Formats** | Vendor-specific packaging | Requires extraction before analysis |
| **Hardware Dependencies** | Direct MMIO access to peripherals | Code references unmapped memory regions |
| **Custom Calling Conventions** | Non-standard ABI | Function boundaries unclear |
| **Interrupt-Driven Logic** | Execution starts from vector table | Traditional entry point analysis fails |

Sources: [analysis/firmware-analysis.md:5-21]()

## Firmware Analysis Workflow

The following diagram illustrates the complete firmware analysis workflow using IDA-Skill tools:

**Firmware Analysis Process Flow**

```mermaid
graph TD
    A["Raw Firmware Binary"] --> B["Manual IDA Loading"]
    B --> C["Processor/Architecture<br/>Selection"]
    C --> D["Base Address<br/>Configuration"]
    
    D --> E["init_analysis.py<br/>Initial Database Creation"]
    E --> F["Examine analysis.txt<br/>imports.txt<br/>strings.txt"]
    
    F --> G{"Analysis Path"}
    
    G -->|"Architecture Issues"| H["exec_ida.py<br/>ida_idp.get_idp_name"]
    G -->|"Address Correction"| I["exec_ida.py<br/>ida_segment.set_segm_base"]
    G -->|"Function Discovery"| J["exec_ida.py<br/>ida_funcs.add_func"]
    G -->|"Hardware Interaction"| K["exec_ida.py<br/>MMIO Pattern Search"]
    
    H --> L["Verify/Adjust<br/>Architecture"]
    I --> M["Rebase Segments"]
    J --> N["Manual Function<br/>Creation"]
    K --> O["Identify Peripheral<br/>Access"]
    
    L --> P["Refined Database"]
    M --> P
    N --> P
    O --> P
    
    P --> Q["Interrupt Vector<br/>Analysis"]
    Q --> R["Startup Code<br/>Tracing"]
    R --> S["Peripheral Driver<br/>Identification"]
    S --> T["Complete Firmware<br/>Understanding"]
```

Sources: [analysis/firmware-analysis.md:5-21](), [SKILL.md:12-25](), [SKILL.md:69-81]()

## Architecture Identification

### Processor Detection

Firmware may target various architectures. IDA Pro supports auto-detection, but raw firmware often requires manual selection.

**Architecture Identification Process:**

```mermaid
graph LR
    A["Firmware Binary"] --> B["Examine Instruction<br/>Patterns"]
    A --> C["Check Magic Bytes<br/>at Reset Vector"]
    A --> D["Analyze String<br/>Encoding"]
    
    B --> E["ida_idp.get_idp_name"]
    C --> E
    D --> E
    
    E --> F{"Architecture<br/>Determined?"}
    F -->|"Yes"| G["Verify with<br/>Known Instructions"]
    F -->|"No"| H["Try Common<br/>Architectures"]
    
    H --> I["ARM Thumb<br/>0x???? pattern"]
    H --> J["MIPS<br/>0x3c?????? pattern"]
    H --> K["x86<br/>0x55 0x89 0xe5"]
    
    I --> E
    J --> E
    K --> E
    
    G --> L["Confirmed Architecture"]
```

**IDAPython Architecture Query:**

| Function | Purpose | Usage Example |
|----------|---------|---------------|
| `ida_idp.get_idp_name()` | Get current processor module | Returns "ARM", "MIPS", "metapc" |
| `ida_idp.ph_get_id()` | Get processor ID | Numeric identifier for current CPU |
| `idc.set_processor_type(name, level)` | Change processor | `idc.set_processor_type("ARM", SETPROC_USER)` |

**Example Analysis Script:**

```python
# Execute via: python skills/ida/tools/exec_ida.py firmware.i64 --file check_arch.py

import ida_idp
import idc

# Get current architecture
arch = ida_idp.get_idp_name()
print(f"Detected Architecture: {arch}")

# Check specific ARM mode
if arch == "ARM":
    if idc.get_inf_attr(idc.INF_LFLAGS) & idc.LFLG_PC_THUMB:
        print("ARM Thumb mode enabled")
    else:
        print("ARM mode")
```

Sources: [analysis/firmware-analysis.md:9](), [SKILL.md:44-48](), [SKILL.md:73-81]()

## Base Address Determination

Raw firmware lacks embedded load address information. Determining the correct base address is critical for accurate disassembly.

### Base Address Discovery Methods

```mermaid
graph TB
    subgraph "Discovery Methods"
        A["String Reference<br/>Analysis"]
        B["Vector Table<br/>Inspection"]
        C["Datasheet<br/>Consultation"]
        D["Pattern Matching<br/>with Known FW"]
    end
    
    A --> E["ida_segment.set_segm_base"]
    B --> E
    C --> E
    D --> E
    
    E --> F["ida_segment.rebase_program"]
    
    F --> G["Verify with<br/>idautils.Strings"]
    G --> H{"References<br/>Valid?"}
    
    H -->|"No"| I["Adjust Base"]
    H -->|"Yes"| J["Correct Base<br/>Found"]
    
    I --> E
    
    subgraph "Validation Checks"
        G
        K["Check Function<br/>Pointers Aligned"]
        L["Verify Code<br/>Sections Sensible"]
    end
    
    K --> H
    L --> H
```

**Key IDAPython Functions:**

| Function | Purpose | Notes |
|----------|---------|-------|
| `ida_segment.set_segm_base(seg, base)` | Set segment base address | Updates segment origin |
| `ida_segment.rebase_program(delta, flags)` | Shift entire database | Adjusts all addresses by delta |
| `ida_segment.get_segm_by_name(name)` | Get segment object | Retrieve segment for modification |
| `ida_bytes.get_dword(ea)` | Read 32-bit value | Useful for vector table inspection |

**Base Address Correction Example:**

```python
# Execute via: python skills/ida/tools/exec_ida.py firmware.i64 --code "<script>"

import ida_segment
import ida_bytes
import idc

# Common embedded base addresses
COMMON_BASES = [
    0x08000000,  # STM32 Flash
    0x00000000,  # Some ARM Cortex-M
    0x80000000,  # MIPS KSEG0
    0x08080000,  # Alternative Flash base
]

# Check reset vector (ARM Cortex-M at offset 0x04)
reset_vector = ida_bytes.get_dword(0x04)
print(f"Reset Vector: 0x{reset_vector:08X}")

# Rebase if needed
current_base = idc.get_inf_attr(idc.INF_MIN_EA)
if current_base != 0x08000000:
    delta = 0x08000000 - current_base
    print(f"Rebasing by: 0x{delta:08X}")
    ida_segment.rebase_program(delta, ida_segment.MSF_FIXONCE)
```

Sources: [analysis/firmware-analysis.md:10](), [SKILL.md:102-104]()

## Function Discovery and Creation

Firmware often lacks clear function boundaries. Manual function creation is frequently necessary.

### Function Identification Strategy

```mermaid
graph TD
    A["Start with Interrupt<br/>Vector Table"] --> B["Extract Function<br/>Pointers"]
    B --> C["ida_funcs.add_func<br/>Create Functions"]
    
    D["Scan for Function<br/>Prologues"] --> E["ARM: PUSH {r4-r7,lr}<br/>MIPS: ADDIU sp,sp,-N<br/>x86: PUSH ebp; MOV ebp,esp"]
    E --> C
    
    F["Follow Call<br/>Instructions"] --> G["idautils.XrefsFrom<br/>Track Branches"]
    G --> C
    
    C --> H["ida_funcs.get_func<br/>Verify Function Object"]
    H --> I{"Function<br/>Valid?"}
    
    I -->|"No"| J["Adjust Start/End"]
    I -->|"Yes"| K["idc.set_name<br/>Name Function"]
    
    J --> C
    K --> L["Document Function<br/>Purpose"]
```

**Function Creation API Reference:**

| Function | Purpose | Example |
|----------|---------|---------|
| `ida_funcs.add_func(start, end)` | Create function at address | `ida_funcs.add_func(0x080001a0, 0x080001f0)` |
| `ida_funcs.get_func(ea)` | Retrieve function object | Returns `func_t` or `None` |
| `ida_funcs.del_func(ea)` | Delete function | Remove incorrectly created function |
| `idc.make_code(ea)` | Convert to code | Required before function creation |
| `idc.set_name(ea, name)` | Name function | `idc.set_name(0x080001a0, "reset_handler")` |

**Automated Function Discovery:**

```python
# Execute via: python skills/ida/tools/exec_ida.py firmware.i64 --file discover_funcs.py

import ida_bytes
import ida_funcs
import idc
import idautils

# ARM Thumb function prologue: PUSH {r4-r7,lr} = 0xB5F0-0xB5FF
def find_arm_prologues(start_ea, end_ea):
    """Scan for ARM Thumb function prologues"""
    ea = start_ea
    found_funcs = []
    
    while ea < end_ea:
        # Search for PUSH pattern
        instr = ida_bytes.get_word(ea)
        if (instr & 0xFFF0) == 0xB5F0:  # PUSH {rx-rx, lr}
            # Verify not already in function
            if not ida_funcs.get_func(ea):
                print(f"Potential function at 0x{ea:08X}")
                found_funcs.append(ea)
        ea += 2  # Thumb instructions are 2-byte aligned
    
    return found_funcs

# Create functions at discovered addresses
def create_functions(addresses):
    for addr in addresses:
        idc.make_code(addr)
        if ida_funcs.add_func(addr):
            print(f"Created function at 0x{addr:08X}")
        else:
            print(f"Failed to create function at 0x{addr:08X}")

# Run discovery
segment = ida_segment.get_segm_by_name(".text")
if segment:
    funcs = find_arm_prologues(segment.start_ea, segment.end_ea)
    print(f"Found {len(funcs)} potential functions")
    create_functions(funcs)
```

Sources: [analysis/firmware-analysis.md:11](), [SKILL.md:86-89]()

## Hardware Interaction Analysis

Firmware directly accesses hardware through Memory-Mapped I/O (MMIO). Identifying these accesses reveals peripheral usage.

### MMIO Access Pattern Detection

```mermaid
graph TB
    A["Search for Constant<br/>Load Instructions"] --> B["ida_bytes.bin_search<br/>Pattern Scanning"]
    
    B --> C["Common MMIO Regions"]
    
    C --> D["0x40000000<br/>STM32 Peripherals"]
    C --> E["0xE000E000<br/>ARM Cortex-M System"]
    C --> F["0xBF000000<br/>MIPS KSEG1"]
    
    D --> G["Track Data<br/>References"]
    E --> G
    F --> G
    
    G --> H["idautils.XrefsTo<br/>Find Access Code"]
    
    H --> I["Classify Access Type"]
    I --> J["Read Operation<br/>LDR/LOAD"]
    I --> K["Write Operation<br/>STR/STORE"]
    I --> L["Read-Modify-Write<br/>Bit Manipulation"]
    
    J --> M["Identify Peripheral<br/>from Address"]
    K --> M
    L --> M
    
    M --> N["Document Register<br/>Purpose"]
```

**Hardware Access Detection:**

| Task | Method | IDAPython API |
|------|--------|---------------|
| Find register addresses | Search for constants in range | `ida_bytes.bin_search(start, end, pattern, flags)` |
| Locate access code | Cross-reference to address | `idautils.XrefsTo(ea, flags)` |
| Identify bit operations | Analyze instructions at xref | `idc.print_insn_mnem(ea)` |
| Name register | Create meaningful label | `idc.set_name(ea, "USART1_DR")` |

**MMIO Detection Example:**

```python
# Execute via: python skills/ida/tools/exec_ida.py firmware.i64 --file find_mmio.py

import ida_bytes
import idautils
import idc

# STM32 peripheral base addresses
PERIPHERALS = {
    0x40000000: "APB1",
    0x40010000: "APB2", 
    0x40020000: "AHB1",
    0x50000000: "AHB2",
    0xE000E000: "Cortex-M System",
}

def find_mmio_references():
    """Find all references to peripheral memory regions"""
    mmio_refs = {}
    
    for base_addr, name in PERIPHERALS.items():
        # Search for this base address in instructions
        ea = idc.get_inf_attr(idc.INF_MIN_EA)
        end_ea = idc.get_inf_attr(idc.INF_MAX_EA)
        
        while ea < end_ea:
            # Check if instruction references MMIO
            if idc.print_insn_mnem(ea) in ["LDR", "STR", "LDRB", "STRB"]:
                for i in range(2):  # Check operands
                    opnd = idc.get_operand_value(ea, i)
                    if base_addr <= opnd < base_addr + 0x10000:
                        offset = opnd - base_addr
                        if name not in mmio_refs:
                            mmio_refs[name] = []
                        mmio_refs[name].append({
                            'code_addr': ea,
                            'reg_offset': offset,
                            'operation': idc.print_insn_mnem(ea)
                        })
            ea = idc.next_head(ea)
    
    # Print results
    for periph, refs in mmio_refs.items():
        print(f"\n{periph} References: {len(refs)}")
        for ref in refs[:10]:  # Show first 10
            print(f"  0x{ref['code_addr']:08X}: {ref['operation']} offset 0x{ref['reg_offset']:04X}")

find_mmio_references()
```

Sources: [analysis/firmware-analysis.md:12](), [SKILL.md:98-100](), [SKILL.md:102-104]()

## Firmware Structure Analysis

### Interrupt Vector Table

Most embedded processors use an interrupt vector table at a fixed location. This table provides entry points to critical firmware functions.

**Interrupt Vector Table Layout (ARM Cortex-M Example):**

| Offset | Vector | Purpose |
|--------|--------|---------|
| 0x00 | Initial SP | Stack pointer initialization |
| 0x04 | Reset | Reset handler (entry point) |
| 0x08 | NMI | Non-maskable interrupt |
| 0x0C | HardFault | Hardware fault handler |
| 0x10+ | Other | IRQ handlers, SVC, PendSV, SysTick |

**Vector Table Parsing:**

```mermaid
graph LR
    A["Vector Table<br/>Base Address"] --> B["ida_bytes.get_dword<br/>Read Pointers"]
    B --> C["Offset 0x04<br/>Reset Handler"]
    B --> D["Offset 0x08+<br/>Exception Handlers"]
    
    C --> E["Primary Entry Point<br/>Start Analysis Here"]
    D --> F["Interrupt Service<br/>Routines"]
    
    E --> G["ida_funcs.add_func<br/>Create Function"]
    F --> G
    
    G --> H["idc.set_name<br/>Label: reset_handler<br/>nmi_handler, etc."]
```

**Vector Table Extraction Script:**

```python
# Execute via: python skills/ida/tools/exec_ida.py firmware.i64 --file parse_vectors.py

import ida_bytes
import ida_funcs
import idc

# ARM Cortex-M vector table
VECTOR_TABLE = [
    (0x00, "initial_sp"),
    (0x04, "Reset_Handler"),
    (0x08, "NMI_Handler"),
    (0x0C, "HardFault_Handler"),
    (0x10, "MemManage_Handler"),
    (0x14, "BusFault_Handler"),
    (0x18, "UsageFault_Handler"),
    # ... more vectors
]

def parse_vector_table(base_addr):
    """Extract and name functions from vector table"""
    print(f"Parsing vector table at 0x{base_addr:08X}\n")
    
    for offset, name in VECTOR_TABLE:
        addr = base_addr + offset
        vector = ida_bytes.get_dword(addr)
        
        # ARM Thumb addresses have LSB set
        if vector & 1:
            func_addr = vector & ~1
            print(f"{name:25s} @ 0x{func_addr:08X}")
            
            # Create function and name it
            if not ida_funcs.get_func(func_addr):
                ida_funcs.add_func(func_addr)
            idc.set_name(func_addr, name, idc.SN_CHECK)

# Typically at 0x08000000 or 0x00000000
parse_vector_table(0x08000000)
```

Sources: [analysis/firmware-analysis.md:18]()

### Startup Code Analysis

The reset handler performs system initialization before main program execution.

**Typical Startup Sequence:**

```mermaid
graph TD
    A["Reset_Handler"] --> B["Disable Interrupts<br/>CPSID i"]
    B --> C["Initialize Stack<br/>Load SP from 0x00"]
    C --> D["Copy .data Section<br/>Flash to RAM"]
    D --> E["Zero .bss Section<br/>Clear RAM"]
    E --> F["Initialize Hardware<br/>Clock, GPIO, etc."]
    F --> G["Enable FPU<br/>Cortex-M4F"]
    G --> H["Call C Library Init<br/>__libc_init_array"]
    H --> I["Jump to main"]
    
    I --> J["Application Code"]
```

**Identifying Startup Code:**

Use the reset handler from the vector table as the starting point. Look for characteristic patterns:
- Stack pointer initialization
- Memory copy loops (Flash → RAM for `.data`)
- Memory clear loops (zero `.bss`)
- Hardware register writes (clock configuration)
- Branch to `main()` function

```python
# Execute via: python skills/ida/tools/exec_ida.py firmware.i64 --code "<script>"

import ida_hexrays
import idautils

# Get reset handler address from vector table
reset_handler = ida_bytes.get_dword(0x04) & ~1

# Decompile to understand startup sequence
cfunc = ida_hexrays.decompile(reset_handler)
print("Reset Handler Decompilation:")
print(str(cfunc))

# Find calls from reset handler
print("\nCalls from reset handler:")
for xref in idautils.XrefsFrom(reset_handler, 0):
    if xref.type in [ida_xref.fl_CN, ida_xref.fl_CF]:  # Call references
        func_name = idc.get_func_name(xref.to)
        print(f"  Calls: {func_name} @ 0x{xref.to:08X}")
```

Sources: [analysis/firmware-analysis.md:19](), [SKILL.md:92-93]()

### Peripheral Driver Identification

Peripheral drivers contain clusters of MMIO accesses to configure and use hardware devices.

**Driver Identification Pattern:**

| Peripheral | Characteristic Accesses | Identification Method |
|------------|------------------------|----------------------|
| UART/USART | Data register polling, baud rate config | Search for repeated reads/writes to DR register |
| SPI | Clock config, data transfer loops | Look for chip select + data register patterns |
| Timer | Counter/compare register access | Find periodic write to control registers |
| GPIO | Port data register operations | Identify bit manipulation on GPIO_ODR |
| Flash | Write enable, program sequences | Detect unlock sequence patterns |

**Driver Function Locator:**

```python
# Execute via: python skills/ida/tools/exec_ida.py firmware.i64 --file find_drivers.py

import idautils
import idc

# Common STM32 peripheral base addresses
PERIPHERAL_BASES = {
    'USART1': 0x40011000,
    'SPI1': 0x40013000,
    'TIM2': 0x40000000,
    'GPIOA': 0x40020000,
}

def find_peripheral_drivers(periph_name, base_addr):
    """Find functions that access a specific peripheral"""
    print(f"\nSearching for {periph_name} driver functions...")
    
    driver_funcs = set()
    
    # Check all functions
    for func_ea in idautils.Functions():
        func_name = idc.get_func_name(func_ea)
        func_obj = ida_funcs.get_func(func_ea)
        
        # Scan instructions in function
        for head in idautils.Heads(func_obj.start_ea, func_obj.end_ea):
            # Check if instruction accesses peripheral region
            for i in range(2):
                opnd = idc.get_operand_value(head, i)
                if base_addr <= opnd < base_addr + 0x400:
                    driver_funcs.add((func_name, func_ea))
                    break
    
    print(f"Found {len(driver_funcs)} functions accessing {periph_name}:")
    for name, ea in sorted(driver_funcs, key=lambda x: x[1]):
        print(f"  {name:30s} @ 0x{ea:08X}")

# Search for USART driver
find_peripheral_drivers('USART1', PERIPHERAL_BASES['USART1'])
```

Sources: [analysis/firmware-analysis.md:20]()

## Integration with IDA-Skill Tools

### Using init_analysis.py for Firmware

The `init_analysis.py` tool can initialize firmware analysis, though manual IDA loading is typically required first:

```bash
# After manually loading firmware in IDA and saving .i64:
python skills/ida/tools/init_analysis.py firmware.i64 ./output

# Generates:
# - analysis.txt: Entry point, segments, exports (if any)
# - imports.txt: External references (often empty for firmware)
# - strings_use_subagent_to_analyse.txt: Embedded strings
```

For firmware, the strings output is particularly valuable as it may reveal:
- Debug messages indicating functionality
- Hardware model/version information
- Configuration parameters
- Error messages mapping to code paths

Sources: [SKILL.md:12-25]()

### Using exec_ida.py for Deep Analysis

Execute specialized firmware analysis using `exec_ida.py`:

```bash
# Check architecture
python skills/ida/tools/exec_ida.py firmware.i64 --code "import ida_idp; print(ida_idp.get_idp_name())"

# Rebase firmware
python skills/ida/tools/exec_ida.py firmware.i64 --code "import ida_segment; ida_segment.rebase_program(0x08000000 - idc.get_inf_attr(idc.INF_MIN_EA), ida_segment.MSF_FIXONCE)"

# Parse vector table
python skills/ida/tools/exec_ida.py firmware.i64 --file parse_vectors.py

# Find MMIO accesses
python skills/ida/tools/exec_ida.py firmware.i64 --file find_mmio.py
```

Sources: [SKILL.md:69-81]()

### Using REAI for Firmware Functions

For firmware with well-defined functions, REAI can provide semantic analysis:

```bash
# Analyze reset handler
python skills/ida/tools/exec_ida.py firmware.i64 --file tools/reai.py --func 0x08000195 --mode analyze

# Analyze interrupt handler with call topology
python skills/ida/tools/exec_ida.py firmware.i64 --file tools/reai.py --func 0x080001a0 --mode topology
```

Note: Configure REAI in [tools/reai.py]() with appropriate API credentials before use. See [REAI - AI Function Analysis](#3.1) for configuration details.

Sources: [SKILL.md:108]()

### Using FindCrypt for Firmware

Embedded firmware may contain cryptographic algorithms for secure boot or encrypted communication:

```bash
# Search for crypto constants
python skills/ida/tools/exec_ida.py firmware.i64 --file tools/findcrypt.py
```

This identifies AES S-boxes, SHA constants, and other cryptographic signatures in the firmware image.

Sources: [SKILL.md:109]()

## Common Firmware Analysis Workflow

### Complete Analysis Example

```mermaid
sequenceDiagram
    participant A as Analyst
    participant I as IDA Pro
    participant IS as init_analysis.py
    participant ES as exec_ida.py
    participant DB as firmware.i64
    
    A->>I: 1. Load raw firmware<br/>Select processor<br/>Set base address
    I->>DB: Create initial database
    
    A->>IS: 2. python init_analysis.py<br/>firmware.i64
    IS->>DB: Extract metadata
    IS->>A: analysis.txt<br/>imports.txt<br/>strings.txt
    
    A->>A: 3. Review strings.txt<br/>for functionality clues
    
    A->>ES: 4. exec_ida.py --code<br/>"ida_idp.get_idp_name()"
    ES->>DB: Query architecture
    ES->>A: Verify processor
    
    A->>ES: 5. exec_ida.py --file<br/>parse_vectors.py
    ES->>DB: Extract vector table<br/>Create functions
    DB->>ES: Reset/IRQ handlers
    ES->>A: Function list
    
    A->>ES: 6. exec_ida.py --file<br/>find_mmio.py
    ES->>DB: Scan for MMIO
    DB->>ES: Hardware accesses
    ES->>A: Peripheral usage map
    
    A->>ES: 7. exec_ida.py --file<br/>tools/reai.py --func reset
    ES->>DB: Analyze reset handler
    DB->>ES: Decompiled code
    ES->>A: Semantic analysis
    
    A->>A: 8. Document findings<br/>Map firmware structure
```

Sources: [SKILL.md:29-67](), [analysis/firmware-analysis.md:1-21]()

## Summary

Firmware analysis workflow using IDA-Skill:

1. **Initial Load**: Manually load raw firmware in IDA Pro, selecting appropriate processor and base address
2. **Initialize Database**: Use `init_analysis.py` to extract baseline information
3. **Verify Architecture**: Use `exec_ida.py` with `ida_idp.get_idp_name()` to confirm processor type
4. **Correct Base Address**: Use `ida_segment.rebase_program()` if necessary based on string references
5. **Parse Vector Table**: Extract and create functions for reset and interrupt handlers
6. **Create Functions**: Use `ida_funcs.add_func()` for manually identified code regions
7. **Identify MMIO**: Search for peripheral register accesses using `ida_bytes.bin_search()`
8. **Analyze Startup**: Trace reset handler to understand system initialization
9. **Map Drivers**: Locate peripheral driver functions through MMIO pattern matching
10. **Document Structure**: Record hardware interaction patterns and firmware organization

The absence of standard executable formats makes firmware analysis more manual than standard binary analysis, but systematic application of these techniques enables comprehensive reverse engineering of embedded systems.

Sources: [analysis/firmware-analysis.md:5-21](), [SKILL.md:29-67]()

---

# Page: Game Reverse Engineering

# Game Reverse Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [analysis/game-reverse.md](analysis/game-reverse.md)

</details>



## Purpose and Scope

This guide provides methodologies for reverse engineering game software using IDA-Skill, focusing on two primary objectives:

1. **Anti-cheat mechanism analysis** - Identifying and understanding integrity checks, debugger detection, memory scanning, and timing-based protections
2. **Game logic recovery** - Extracting player data structures, rendering pipelines, network protocols, and core gameplay mechanics

For general malware analysis techniques that may apply to game modifications, see [Malware Analysis](#4.1). For network protocol analysis of game traffic, see [Protocol Reverse Engineering](#4.3).

Sources: [SKILL.md:126](), [analysis/game-reverse.md:1-21]()

---

## Anti-Cheat Detection and Analysis

Game anti-cheat systems implement multiple detection layers to prevent memory manipulation, debugging, and unauthorized modifications. IDA-Skill's static analysis approach is ideal for identifying these mechanisms without triggering runtime protections.

### Detection Categories

```mermaid
graph TB
    AntiCheat["Anti-Cheat System"]
    
    subgraph "Integrity Checks"
        IntegrityCalc["CRC/Hash Calculation"]
        IntegrityVerify["Code Verification"]
    end
    
    subgraph "Debug Detection"
        IsDebuggerPresent["IsDebuggerPresent"]
        CheckRemoteDebugger["CheckRemoteDebuggerPresent"]
        NtQueryInfo["NtQueryInformationProcess"]
    end
    
    subgraph "Memory Protection"
        VirtualQuery["VirtualQuery"]
        ReadProcMem["ReadProcessMemory"]
        MemScanner["Memory Scanner"]
    end
    
    subgraph "Timing Attacks"
        QueryPerf["QueryPerformanceCounter"]
        RDTSC["rdtsc instruction"]
        GetTickCount["GetTickCount"]
    end
    
    AntiCheat --> IntegrityCalc
    AntiCheat --> IntegrityVerify
    AntiCheat --> IsDebuggerPresent
    AntiCheat --> CheckRemoteDebugger
    AntiCheat --> NtQueryInfo
    AntiCheat --> VirtualQuery
    AntiCheat --> ReadProcMem
    AntiCheat --> MemScanner
    AntiCheat --> QueryPerf
    AntiCheat --> RDTSC
    AntiCheat --> GetTickCount
```

Sources: [analysis/game-reverse.md:5-13]()

### Integrity Check Identification

Integrity checks verify that game code has not been modified by searching for cryptographic hash constants or checksumming code.

| Detection Target | Analysis Method | IDA-Skill Approach |
|-----------------|-----------------|-------------------|
| CRC32 Constants | Search for polynomial `0xEDB88320` | `ida_bytes.bin_search()` |
| MD5 Constants | Search for initialization vectors | `ida_bytes.bin_search()` + `FindCrypt` |
| SHA Constants | Search for H0-H4 values | `FindCrypt` tool |
| Custom Hash | Identify loop patterns with XOR/shift | `ida_hexrays.decompile()` |

**Workflow:**

```cmd
# 1. Initialize analysis
python skills/ida/tools/init_analysis.py game.exe

# 2. Run FindCrypt to identify cryptographic constants
python skills/ida/tools/exec_ida.py game.i64 --file tools/findcrypt.py

# 3. Locate hash calculation functions via XrefsTo
python skills/ida/tools/exec_ida.py game.i64 --code "
import idautils
import idc

# Find all references to CRC32 polynomial
crc_poly = 0xEDB88320
for seg_ea in idautils.Segments():
    ea = ida_bytes.bin_search(seg_ea, idc.get_segm_end(seg_ea), 
                              ida_bytes.compiled_binpat_vec_t(crc_poly.to_bytes(4, 'little')), 
                              ida_bytes.BIN_SEARCH_FORWARD)
    if ea != idc.BADADDR:
        for xref in idautils.XrefsTo(ea):
            print(f'CRC check function at {hex(xref.frm)}: {idc.get_func_name(xref.frm)}')
"
```

Sources: [analysis/game-reverse.md:9](), [SKILL.md:109]()

### Debugger Detection Analysis

```mermaid
graph LR
    GameCode["Game Code"]
    
    subgraph "Windows API"
        IsDebugger["IsDebuggerPresent"]
        CheckRemote["CheckRemoteDebuggerPresent"]
        NtQuery["NtQueryInformationProcess"]
    end
    
    subgraph "Manual Checks"
        PEB_Check["PEB.BeingDebugged"]
        Heap_Flags["Heap Flags Check"]
        Exception["Exception-based"]
    end
    
    subgraph "IDA Analysis"
        XrefsTo["idautils.XrefsTo()"]
        Decompile["ida_hexrays.decompile()"]
    end
    
    GameCode --> IsDebugger
    GameCode --> CheckRemote
    GameCode --> NtQuery
    GameCode --> PEB_Check
    GameCode --> Heap_Flags
    GameCode --> Exception
    
    IsDebugger --> XrefsTo
    CheckRemote --> XrefsTo
    NtQuery --> XrefsTo
    
    XrefsTo --> Decompile
```

**Detection Script:**

```python
# Execute via exec_ida.py
import idautils
import idc
import ida_hexrays

# List of anti-debug API functions
anti_debug_apis = [
    'IsDebuggerPresent',
    'CheckRemoteDebuggerPresent',
    'NtQueryInformationProcess',
    'OutputDebugStringA',
    'OutputDebugStringW'
]

print("=== Anti-Debug API Usage ===")
for api_name in anti_debug_apis:
    api_ea = idc.get_name_ea_simple(api_name)
    if api_ea != idc.BADADDR:
        print(f"\n{api_name} at {hex(api_ea)}:")
        for xref in idautils.XrefsTo(api_ea):
            caller = idc.get_func_name(xref.frm)
            print(f"  Called by {caller} at {hex(xref.frm)}")
```

Sources: [analysis/game-reverse.md:10-12](), [SKILL.md:99-100]()

### Memory Scanning Detection

Anti-cheat engines frequently scan process memory for known cheat signatures or unauthorized DLL injections.

```mermaid
graph TB
    MemScan["Memory Scanner Thread"]
    
    VirtualQuery["VirtualQuery"] --> MemScan
    ReadProcessMemory["ReadProcessMemory"] --> MemScan
    EnumProcessModules["EnumProcessModules"] --> MemScan
    
    MemScan --> CheckRegion["Check Memory Region"]
    MemScan --> CheckModule["Check Loaded Modules"]
    
    CheckRegion --> SigMatch["Signature Matching"]
    CheckModule --> Whitelist["Whitelist Verification"]
    
    subgraph "IDA Analysis Steps"
        Step1["1. idautils.XrefsTo VirtualQuery"]
        Step2["2. Identify scanner thread"]
        Step3["3. Decompile scan logic"]
        Step4["4. Extract signatures"]
    end
```

Sources: [analysis/game-reverse.md:11]()

### Timing-Based Detection

```mermaid
graph LR
    GameLogic["Game Logic"]
    
    subgraph "Timing APIs"
        QPC["QueryPerformanceCounter"]
        RDTSC["RDTSC instruction"]
        GetTick["GetTickCount/GetTickCount64"]
    end
    
    subgraph "Detection Logic"
        MeasureStart["Start Timestamp"]
        Operation["Suspect Operation"]
        MeasureEnd["End Timestamp"]
        Compare["Delta Comparison"]
    end
    
    GameLogic --> QPC
    GameLogic --> RDTSC
    GameLogic --> GetTick
    
    QPC --> MeasureStart
    RDTSC --> MeasureStart
    GetTick --> MeasureStart
    
    MeasureStart --> Operation
    Operation --> MeasureEnd
    MeasureEnd --> Compare
```

**Identification Pattern:**

| Timing API | Detection Method | IDAPython Query |
|-----------|------------------|-----------------|
| `QueryPerformanceCounter` | Find paired calls with delta check | `idautils.XrefsTo(idc.get_name_ea_simple('QueryPerformanceCounter'))` |
| `rdtsc` | Search for opcode `0F 31` | `ida_bytes.bin_search()` with pattern `b'\\x0F\\x31'` |
| `GetTickCount` | Find subtraction with threshold | Decompile and analyze arithmetic operations |

Sources: [analysis/game-reverse.md:12]()

---

## Game Logic Analysis

Game logic analysis focuses on extracting core gameplay mechanics, data structures, and subsystem interactions.

### Player Data Structure Recovery

Player structures typically aggregate position, health, inventory, and state information. These can be located through coordinate/health-related strings.

```mermaid
graph TB
    subgraph "String Analysis"
        StrCoord["Coordinate Strings<br/>'X:', 'Y:', 'Z:', 'Position'"]
        StrHealth["Health Strings<br/>'HP', 'Health', 'Life'"]
        StrInventory["Inventory Strings<br/>'Item', 'Weapon', 'Slot'"]
    end
    
    subgraph "IDAPython Workflow"
        IdaStrList["ida_strlist.Strings()"]
        XrefsTo["idautils.XrefsTo()"]
        DecompFunc["ida_hexrays.decompile()"]
    end
    
    subgraph "Data Structure"
        PlayerStruct["Player Structure"]
        PosX["float pos_x"]
        PosY["float pos_y"]
        PosZ["float pos_z"]
        HP["int health"]
        Items["Inventory* items"]
    end
    
    StrCoord --> IdaStrList
    StrHealth --> IdaStrList
    StrInventory --> IdaStrList
    
    IdaStrList --> XrefsTo
    XrefsTo --> DecompFunc
    
    DecompFunc --> PlayerStruct
    PlayerStruct --> PosX
    PlayerStruct --> PosY
    PlayerStruct --> PosZ
    PlayerStruct --> HP
    PlayerStruct --> Items
```

**Recovery Script:**

```python
# Execute via exec_ida.py
import idautils
import idc
import ida_bytes

# Search for coordinate-related strings
coord_keywords = [b'pos_x', b'pos_y', b'pos_z', b'position', b'coord']
health_keywords = [b'health', b'hp', b'life', b'hitpoint']

print("=== Player Structure Candidates ===")

for s in idautils.Strings():
    str_content = str(s).lower()
    
    # Check if string matches player data keywords
    if any(kw.decode() in str_content for kw in coord_keywords + health_keywords):
        str_ea = s.ea
        print(f"\nString at {hex(str_ea)}: {str_content[:50]}")
        
        # Find functions referencing this string
        for xref in idautils.XrefsTo(str_ea):
            func_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if func_ea != idc.BADADDR:
                func_name = idc.get_func_name(func_ea)
                print(f"  Referenced by function: {func_name} at {hex(func_ea)}")
```

Sources: [analysis/game-reverse.md:18](), [SKILL.md:94-96]()

### Rendering Pipeline Analysis

Rendering functions interface with graphics APIs (Direct3D, OpenGL, Vulkan) and can be identified by their API imports.

```mermaid
graph LR
    subgraph "Graphics APIs"
        D3D11["D3D11CreateDevice"]
        D3DPresent["IDXGISwapChain::Present"]
        GLContext["wglCreateContext"]
        GLSwap["wglSwapBuffers"]
        VKCreate["vkCreateInstance"]
    end
    
    subgraph "Game Render Loop"
        Update["Update Logic"]
        Render["Render Function"]
        Present["Present/Swap"]
    end
    
    subgraph "Analysis"
        ImportTable["imports.txt"]
        XrefAnalysis["idautils.XrefsTo()"]
        CallGraph["Call Graph Analysis"]
    end
    
    ImportTable --> D3D11
    ImportTable --> D3DPresent
    ImportTable --> GLContext
    ImportTable --> GLSwap
    ImportTable --> VKCreate
    
    D3D11 --> XrefAnalysis
    D3DPresent --> XrefAnalysis
    GLContext --> XrefAnalysis
    GLSwap --> XrefAnalysis
    
    XrefAnalysis --> CallGraph
    CallGraph --> Render
    
    Update --> Render
    Render --> Present
```

**Rendering Function Identification:**

| Graphics API | Key Import | Backtrace Strategy |
|-------------|-----------|-------------------|
| Direct3D 9 | `Direct3DCreate9`, `IDirect3DDevice9::Present` | Trace back from `Present` to render loop |
| Direct3D 11 | `D3D11CreateDevice`, `IDXGISwapChain::Present` | Trace from swap chain creation |
| OpenGL | `wglCreateContext`, `wglSwapBuffers` | Follow `wglSwapBuffers` callers |
| Vulkan | `vkCreateInstance`, `vkQueuePresentKHR` | Trace command buffer submissions |

Sources: [analysis/game-reverse.md:19](), [SKILL.md:37-39]()

### Network Protocol Analysis

```mermaid
graph TB
    subgraph "Network Functions"
        Send["send/WSASend"]
        Recv["recv/WSARecv"]
        SendTo["sendto"]
        RecvFrom["recvfrom"]
    end
    
    subgraph "Protocol Handler"
        Serialize["Packet Serialization"]
        Deserialize["Packet Deserialization"]
        Handler["Message Handler"]
    end
    
    subgraph "Analysis Tools"
        XrefsTo["idautils.XrefsTo()"]
        Decompile["ida_hexrays.decompile()"]
        REAI["REAI Semantic Analysis"]
        mkYARA["mkYARA Protocol Signature"]
    end
    
    Send --> XrefsTo
    Recv --> XrefsTo
    SendTo --> XrefsTo
    RecvFrom --> XrefsTo
    
    XrefsTo --> Serialize
    XrefsTo --> Deserialize
    
    Serialize --> Decompile
    Deserialize --> Decompile
    
    Decompile --> Handler
    Handler --> REAI
    
    Serialize --> mkYARA
```

**Network Analysis Workflow:**

```cmd
# 1. Find network API usage
python skills/ida/tools/exec_ida.py game.i64 --code "
import idautils
import idc

net_apis = ['send', 'recv', 'WSASend', 'WSARecv', 'sendto', 'recvfrom']
for api in net_apis:
    ea = idc.get_name_ea_simple(api)
    if ea != idc.BADADDR:
        print(f'{api} callers:')
        for xref in idautils.XrefsTo(ea):
            print(f'  {hex(xref.frm)}: {idc.get_func_name(xref.frm)}')
"

# 2. Analyze packet handler with REAI
python skills/ida/tools/exec_ida.py game.i64 --file tools/reai.py -- analyze --address 0x140001000

# 3. Generate signature for protocol detection
python skills/ida/tools/exec_ida.py game.i64 --file tools/mkyara.py -- 0x140001000 0x140001100
```

Sources: [analysis/game-reverse.md:20](), [SKILL.md:108-112]()

---

## IDA-Skill Integration for Game Analysis

### Recommended Tool Usage

```mermaid
graph TB
    InitAnalysis["init_analysis.py<br/>Generate baseline"]
    
    subgraph "Analysis Phase"
        FindCrypt["FindCrypt<br/>Identify crypto in anti-cheat"]
        REAI["REAI<br/>Understand game logic"]
        Dump["Dump<br/>Export player structures"]
        mkYARA["mkYARA<br/>Protocol signatures"]
    end
    
    subgraph "Outputs"
        Analysis["analysis.txt<br/>Basic info + OEP decompile"]
        Imports["imports.txt<br/>API usage"]
        Strings["strings.txt<br/>Filtered strings"]
        CryptoList["Crypto algorithms list"]
        EnhancedDB["Enhanced .i64<br/>w/ comments"]
        BinDumps["Binary dumps<br/>for structures"]
        YaraRules["YARA rules<br/>for protocols"]
    end
    
    InitAnalysis --> Analysis
    InitAnalysis --> Imports
    InitAnalysis --> Strings
    
    Analysis --> FindCrypt
    Analysis --> REAI
    Strings --> REAI
    
    FindCrypt --> CryptoList
    REAI --> EnhancedDB
    Dump --> BinDumps
    mkYARA --> YaraRules
```

Sources: [SKILL.md:12-26](), [SKILL.md:107-113]()

### Anti-Cheat Analysis Pipeline

```python
# Complete anti-cheat analysis pipeline

# Step 1: Initialize analysis
python skills/ida/tools/init_analysis.py anticheats.dll ./results

# Step 2: Identify cryptographic primitives (for integrity checks)
python skills/ida/tools/exec_ida.py anticheats.i64 --file tools/findcrypt.py

# Step 3: Map anti-debug API usage
python skills/ida/tools/exec_ida.py anticheats.i64 --code "
import idautils, idc

apis = ['IsDebuggerPresent', 'CheckRemoteDebuggerPresent', 
        'NtQueryInformationProcess', 'OutputDebugStringA']
for api in apis:
    ea = idc.get_name_ea_simple(api)
    if ea != idc.BADADDR:
        for xref in idautils.XrefsTo(ea):
            print(f'{api} called at {hex(xref.frm)}')
"

# Step 4: Analyze memory scanner thread with REAI
python skills/ida/tools/exec_ida.py anticheats.i64 --file tools/reai.py -- \
    analyze --address <scanner_thread_address> --recursive --depth 3

# Step 5: Generate detection signatures
python skills/ida/tools/exec_ida.py anticheats.i64 --file tools/mkyara.py -- \
    <check_function_start> <check_function_end>
```

Sources: [SKILL.md:69-81](), [SKILL.md:108-112]()

### Game Logic Extraction Pipeline

```python
# Complete game logic analysis pipeline

# Step 1: Initialize and review strings
python skills/ida/tools/init_analysis.py game.exe ./results
# Review results/strings_use_subagent_to_analyse.txt with grep
grep -i "player\|position\|health" results/strings_use_subagent_to_analyse.txt

# Step 2: Find player structure via string xrefs
python skills/ida/tools/exec_ida.py game.i64 --code "
import idautils, idc, ida_bytes

# Find 'player' string
for s in idautils.Strings():
    if 'player' in str(s).lower():
        for xref in idautils.XrefsTo(s.ea):
            func = idc.get_func_name(xref.frm)
            print(f'Player string used in {func} at {hex(xref.frm)}')
"

# Step 3: Analyze player structure access with REAI
python skills/ida/tools/exec_ida.py game.i64 --file tools/reai.py -- \
    analyze --address <player_func_address> --recursive --depth 2

# Step 4: Dump player structure for external analysis
python skills/ida/tools/exec_ida.py game.i64 --file tools/dump.py -- \
    --address <player_struct_address> --size 0x200
```

Sources: [SKILL.md:44-49](), [SKILL.md:69-81]()

---

## Common Patterns in Game Binaries

### Anti-Tamper Code Patterns

| Pattern | Description | Detection Method |
|---------|-------------|------------------|
| **Checksum Loops** | CRC32/custom hash over code sections | Look for tight loops with XOR/shift operations |
| **Virtual Machine Obfuscation** | Bytecode interpreter protecting critical logic | Find dispatch tables and opcode handlers |
| **Polymorphic Code** | Self-modifying code regions | Identify `VirtualProtect` + write operations |
| **API Hooking Detection** | Verify API prologue bytes | Search for byte comparisons at import addresses |

**Virtual Machine Detection:**

```python
# Detect bytecode interpreter pattern
import idautils, idc, ida_hexrays

# Look for functions with large switch statements (VM dispatch)
for func_ea in idautils.Functions():
    cfunc = ida_hexrays.decompile(func_ea)
    if cfunc:
        # Check for switch statement in decompilation
        if 'switch' in str(cfunc):
            switch_count = str(cfunc).count('case ')
            if switch_count > 20:  # Likely VM dispatcher
                print(f"Potential VM at {hex(func_ea)}: {idc.get_func_name(func_ea)} ({switch_count} cases)")
```

Sources: [analysis/game-reverse.md:1-21]()

### Player Object Access Patterns

```mermaid
graph LR
    subgraph "Common Access Patterns"
        Singleton["Singleton Instance<br/>global_player_ptr"]
        ManagerClass["Player Manager<br/>GetPlayerById()"]
        ArrayIndex["Player Array<br/>players[index]"]
    end
    
    subgraph "Member Access"
        OffsetAccess["Offset-based<br/>*(player + 0x10)"]
        StructAccess["Struct member<br/>player->health"]
        VTableCall["Virtual call<br/>player->vtbl->Update()"]
    end
    
    Singleton --> OffsetAccess
    ManagerClass --> OffsetAccess
    ArrayIndex --> OffsetAccess
    
    OffsetAccess --> StructAccess
    StructAccess --> VTableCall
```

**Typical Player Structure Layout:**

```c
// Reconstructed from IDA analysis
struct Player {
    void** vtable;           // +0x00
    uint32_t player_id;      // +0x08
    float pos_x;             // +0x0C
    float pos_y;             // +0x10
    float pos_z;             // +0x14
    float rotation;          // +0x18
    int32_t health;          // +0x1C
    int32_t max_health;      // +0x20
    Inventory* inventory;    // +0x28
    Stats* stats;            // +0x30
    // ...
};
```

Sources: [analysis/game-reverse.md:18]()

### Network Protocol Patterns

| Protocol Type | Characteristics | Analysis Strategy |
|--------------|-----------------|-------------------|
| **Binary Protocol** | Fixed-size headers, type fields | Dump packet structures, identify message types |
| **Length-Prefixed** | Size field before payload | Find length reads before buffer operations |
| **Command-Based** | Command ID + arguments | Build command handler table via switch analysis |
| **Encrypted** | Encryption before send | FindCrypt on data before `send()` calls |

Sources: [analysis/game-reverse.md:20](), [SKILL.md:109]()

---

## Analysis Output Guidelines

When documenting game reverse engineering findings, include:

1. **Anti-Cheat Mechanisms**
   - Detection method (debugger/memory/timing)
   - Implementation location (address, function name)
   - Trigger conditions and response actions

2. **Player Data Structures**
   - Structure offsets and member types
   - Access patterns (singleton, manager, array)
   - Related functions (constructor, update, serialization)

3. **Rendering Pipeline**
   - Graphics API used (D3D/OpenGL/Vulkan)
   - Render loop entry point
   - Key rendering functions (scene, UI, effects)

4. **Network Protocol**
   - Protocol type (TCP/UDP, binary/text)
   - Message format and types
   - Encryption/compression used
   - Handler function addresses

5. **Call Relationships**
   - Document cross-references using `idautils.XrefsTo()`
   - Map function call chains for critical paths
   - Annotate function purposes in IDA database

Sources: [SKILL.md:64-67](), [analysis/game-reverse.md:1-21]()

---

# Page: Mobile Application Analysis

# Mobile Application Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [analysis/mobile-analysis.md](analysis/mobile-analysis.md)

</details>



This document provides methodology and guidance for reverse engineering mobile applications on Android and iOS platforms using IDA-Skill. It covers native code analysis for Android JNI libraries and iOS executables, focusing on identifying platform-specific constructs, anti-tampering mechanisms, and cryptographic operations.

For general reverse engineering techniques applicable across all binary types, see [Common Techniques](#4.11). For deobfuscation strategies that may apply to protected mobile applications, see [Deobfuscation](#4.5). For cryptographic algorithm identification, see [Algorithm Recovery](#4.4).

**Sources:** [SKILL.md:127](), [analysis/mobile-analysis.md:1-20]()

## Overview

Mobile application analysis presents unique challenges compared to traditional desktop binary analysis:

- **Multi-layer architecture** - Applications consist of managed code (Java/Kotlin for Android, Swift/Objective-C for iOS) and native libraries
- **Platform-specific APIs** - JNI bridges on Android, Objective-C runtime on iOS
- **Code protection** - Anti-debugging, root/jailbreak detection, obfuscation
- **Shared libraries** - Native code distributed as .so (Android) or dylib/framework (iOS)

IDA-Skill focuses on **static analysis of native code components**, which typically contain:
- Performance-critical algorithms
- Cryptographic operations
- Anti-tampering checks
- License validation logic
- Network protocol implementations

**Sources:** [SKILL.md:6-10](), [analysis/mobile-analysis.md:1-4]()

## Android Native Analysis

Android applications often include native libraries (.so files) compiled for ARM/ARM64 architectures. These libraries interface with Java/Kotlin code through the Java Native Interface (JNI).

### JNI Function Detection

```mermaid
graph LR
    InitAnalysis["init_analysis.py<br/>target.so"] --> IDADatabase["IDA Database<br/>.i64"]
    IDADatabase --> ExecIDA["exec_ida.py"]
    
    ExecIDA --> EntriesAPI["idautils.Entries()"]
    EntriesAPI --> JNIExports["Java_* exports<br/>JNI functions"]
    
    JNIExports --> AnalyzeSignature["Analyze JNI signature<br/>JNIEnv*, jobject, params"]
    AnalyzeSignature --> JavaMapping["Map to Java method<br/>package.Class.method"]
    
    JavaMapping --> DecompileLogic["ida_hexrays.decompile()<br/>Analyze native logic"]
```

**JNI Function Identification Workflow**

JNI functions follow a naming convention: `Java_<package_name>_<class_name>_<method_name>`. Use `idautils.Entries()` to enumerate exported functions and filter for this pattern.

**Sources:** [analysis/mobile-analysis.md:6-11](), [SKILL.md:86-89]()

| Analysis Target | Method | Key IDAPython API |
|----------------|--------|-------------------|
| JNI Functions | Find `Java_*` exports | `idautils.Entries()` |
| JNI Signatures | Parse function parameters | `ida_typeinf.get_func_type_info()` |
| Native-to-Java calls | Identify JNIEnv method table usage | `idautils.XrefsTo()` on vtable offsets |

**Example Code Pattern:**
```python
# Enumerate JNI exports
for ordinal, ea, name in idautils.Entries():
    if name.startswith("Java_"):
        print(f"JNI Function: {name} at {hex(ea)}")
        # Analyze function signature
        func_type = ida_typeinf.idc_get_type(ea)
        print(f"  Type: {func_type}")
```

**Sources:** [analysis/mobile-analysis.md:9](), [SKILL.md:86-89]()

### Anti-Debugging Mechanisms

Android native code commonly implements anti-debugging checks to detect analysis tools. Focus on identifying calls to debugging-related system functions.

| Detection Method | Implementation | Search Strategy |
|-----------------|----------------|-----------------|
| ptrace self-attach | `ptrace(PTRACE_TRACEME, 0, 0, 0)` | Search for imports of `ptrace` |
| TracerPid check | Read `/proc/self/status` | Look for string references to `/proc/` paths |
| Signal handlers | Install SIGTRAP handler | Find `signal()` or `sigaction()` calls |
| Fork anti-debug | Create child process to detect parent | Search for `fork()` calls |

**Detection Workflow:**
1. Use [init_analysis.py](#2.1) to extract imports: check `imports.txt` for `ptrace`, `fork`, `signal`
2. Search for `/proc/self/status` string references
3. Use `idautils.XrefsTo()` to find all call sites
4. Analyze control flow to understand detection logic

**Sources:** [analysis/mobile-analysis.md:10](), [SKILL.md:98-100]()

### Encryption Detection

```mermaid
graph TB
    ImportsAnalysis["imports.txt<br/>Check for crypto APIs"] --> FindLibraries["Identify crypto libraries"]
    
    FindLibraries --> OpenSSL["OpenSSL functions<br/>EVP_*, AES_*, RSA_*"]
    FindLibraries --> BoringSSL["BoringSSL<br/>Google fork of OpenSSL"]
    FindLibraries --> CustomCrypto["Custom implementations"]
    
    OpenSSL --> UseNames["idautils.Names()<br/>Search for function names"]
    BoringSSL --> UseNames
    
    CustomCrypto --> FindCrypt["FindCrypt tool<br/>findcrypt.py"]
    
    UseNames --> AnalyzeCalls["Trace calls with<br/>idautils.XrefsTo()"]
    FindCrypt --> AnalyzeCalls
    
    AnalyzeCalls --> ExtractKeys["Extract keys/IVs<br/>from data references"]
```

**Cryptographic Library Detection Workflow**

**Sources:** [analysis/mobile-analysis.md:11](), [SKILL.md:109]()

**Method 1: Library Function Detection**
- Check `imports.txt` for OpenSSL/BoringSSL function names
- Use `idautils.Names()` to search for crypto-related symbols:
  ```python
  for ea, name in idautils.Names():
      if any(crypto_lib in name for crypto_lib in ["EVP_", "AES_", "DES_", "RSA_", "SHA"]):
          print(f"Crypto function: {name} at {hex(ea)}")
  ```

**Method 2: Constant-Based Detection**
- Execute [FindCrypt](#3.2): `python tools/exec_ida.py target.i64 --file tools/findcrypt.py`
- FindCrypt identifies algorithms by scanning for characteristic constants (AES S-boxes, RC4 S-boxes, hash initialization vectors)

**Sources:** [SKILL.md:109](), [analysis/mobile-analysis.md:11]()

## iOS Application Analysis

iOS executables use Mach-O format and contain Objective-C runtime structures and Swift metadata. Analysis focuses on method dispatch mechanisms and platform-specific security checks.

### Objective-C Method Analysis

```mermaid
graph TB
    MachO["Mach-O Binary"] --> Segments["Segment Analysis"]
    
    Segments --> ObjCSegments["Objective-C Segments"]
    ObjCSegments --> MethnameSegment["__objc_methname<br/>Method names"]
    ObjCSegments --> ClassnameSegment["__objc_classname<br/>Class names"]
    ObjCSegments --> SelrefsSegment["__objc_selrefs<br/>Selector references"]
    ObjCSegments --> MsgrefsSegment["__objc_msgrefs<br/>Message references"]
    
    MethnameSegment --> GetSegment["ida_segment.get_segm_by_name()<br/>'__objc_methname'"]
    
    GetSegment --> EnumerateStrings["Enumerate method names<br/>idc.get_strlit_contents()"]
    
    EnumerateStrings --> MapToClasses["Cross-reference with<br/>__objc_classname"]
    
    MapToClasses --> FindImplementations["Locate implementations<br/>via __objc_const"]
```

**Objective-C Runtime Structure Analysis**

**Sources:** [analysis/mobile-analysis.md:14-18]()

| Analysis Target | Method | Key IDAPython API |
|----------------|--------|-------------------|
| ObjC Methods | Parse `__objc_methname` segment | `ida_segment.get_segm_by_name()` |
| Class Hierarchy | Analyze `__objc_classlist` | `ida_bytes.get_qword()` to read pointers |
| Selector Usage | Find selector references | `idautils.XrefsTo()` on `__objc_selrefs` entries |

**Example: Enumerating Objective-C Methods**
```python
import ida_segment
import idc

# Get __objc_methname segment
methname_seg = ida_segment.get_segm_by_name("__objc_methname")
if methname_seg:
    ea = methname_seg.start_ea
    while ea < methname_seg.end_ea:
        method_name = idc.get_strlit_contents(ea)
        if method_name:
            print(f"Method: {method_name.decode()} at {hex(ea)}")
            # Find cross-references to this method name
            for xref in idautils.XrefsTo(ea):
                print(f"  Referenced from: {hex(xref.frm)}")
        ea = idc.next_head(ea)
```

**Sources:** [analysis/mobile-analysis.md:17](), [SKILL.md:94-100]()

### Swift Function Analysis

Swift uses name mangling to encode type information in symbol names. The mangling scheme differs between Swift versions but can be demangled using IDA's built-in functionality.

| Swift Element | Mangling Pattern | Demangling Method |
|--------------|------------------|-------------------|
| Functions | `_$s<module><class><method><type_encoding>` | `ida_name.demangle_name()` |
| Generic Types | Contains `<τ_` patterns | `ida_name.demangle_name()` |
| Protocol Witnesses | `$s<conformance><witness>` | `ida_name.demangle_name()` |

**Example: Demangling Swift Symbols**
```python
import ida_name
import idautils

for ea, name in idautils.Names():
    if name.startswith("_$s"):  # Swift mangled name
        demangled = ida_name.demangle_name(name, ida_name.MNG_NODEFINIT)
        if demangled:
            print(f"{hex(ea)}: {name} -> {demangled}")
```

**Sources:** [analysis/mobile-analysis.md:18](), [SKILL.md:89]()

### Jailbreak Detection

iOS applications implement jailbreak detection to prevent running on modified devices. These checks can be bypassed through patching or hooking, but first they must be identified.

```mermaid
graph LR
    StringAnalysis["strings_use_subagent_to_analyse.txt"] --> CommonPaths["Jailbreak paths"]
    
    CommonPaths --> Cydia["/Applications/Cydia.app"]
    CommonPaths --> MobileSubstrate["/Library/MobileSubstrate"]
    CommonPaths --> BinBash["/bin/bash"]
    CommonPaths --> EtcApt["/etc/apt"]
    
    Cydia --> FindXrefs["idautils.XrefsTo()<br/>Find usage"]
    MobileSubstrate --> FindXrefs
    BinBash --> FindXrefs
    EtcApt --> FindXrefs
    
    FindXrefs --> FileCheck["File existence checks<br/>fopen/stat/access"]
    FindXrefs --> URLScheme["URL scheme tests<br/>cydia://"]
    
    FileCheck --> PatchLogic["Identify detection logic"]
    URLScheme --> PatchLogic
```

**Jailbreak Detection Pattern Analysis**

**Sources:** [analysis/mobile-analysis.md:19]()

**Detection Methods:**
1. **File System Checks** - Look for jailbreak-related files/directories
2. **URL Scheme Tests** - Attempt to open `cydia://` URLs
3. **Sandbox Violations** - Try to write to restricted paths
4. **Dynamic Library Loading** - Check for injected libraries in process memory
5. **Fork Test** - Attempt to fork process (restricted on non-jailbroken devices)

**Analysis Strategy:**
- Use `init_analysis.py` to extract strings, then search for jailbreak indicators
- Search for string references: `/Applications/Cydia.app`, `/bin/bash`, `/etc/apt`
- Trace back from string references to identify detection functions
- Use `ida_strlist` module for programmatic string enumeration

**Sources:** [analysis/mobile-analysis.md:19](), [SKILL.md:94-96]()

## Mobile Analysis Workflow

```mermaid
graph TB
    Start["Mobile Binary<br/>.so or Mach-O"] --> Init["init_analysis.py<br/>Generate .i64 database"]
    
    Init --> InitOutput["Initial Reports"]
    InitOutput --> AnalysisTxt["analysis.txt<br/>Basic info + exports"]
    InitOutput --> ImportsTxt["imports.txt<br/>External functions"]
    InitOutput --> StringsTxt["strings_use_subagent_to_analyse.txt<br/>String table"]
    
    AnalysisTxt --> ReviewExports["Review Exports"]
    ReviewExports --> AndroidJNI{"Android JNI?"}
    ReviewExports --> iOSObjC{"iOS ObjC/Swift?"}
    
    AndroidJNI -->|Yes| JNIAnalysis["Analyze Java_* functions"]
    iOSObjC -->|Yes| ObjCAnalysis["Analyze __objc_methname"]
    
    ImportsTxt --> CheckImports["Check for crypto/anti-debug"]
    CheckImports --> PtraceFound{"ptrace/fork found?"}
    CheckImports --> CryptoFound{"Crypto APIs found?"}
    
    PtraceFound -->|Yes| AntiDebug["Trace anti-debug logic<br/>idautils.XrefsTo()"]
    CryptoFound -->|Yes| CryptoAnalysis["Run FindCrypt<br/>tools/findcrypt.py"]
    
    StringsTxt --> SearchStrings["Search jailbreak/root paths"]
    SearchStrings --> DetectionFound{"Detection strings?"}
    DetectionFound -->|Yes| TraceDetection["Trace detection functions"]
    
    JNIAnalysis --> DeepAnalysis["exec_ida.py<br/>Deep analysis"]
    ObjCAnalysis --> DeepAnalysis
    AntiDebug --> DeepAnalysis
    CryptoAnalysis --> DeepAnalysis
    TraceDetection --> DeepAnalysis
    
    DeepAnalysis --> REAI["REAI<br/>Semantic analysis"]
    DeepAnalysis --> CustomScript["Custom IDAPython scripts"]
    
    REAI --> Report["Generate findings report"]
    CustomScript --> Report
```

**Mobile Application Analysis Pipeline**

**Sources:** [SKILL.md:12-26](), [SKILL.md:69-81](), [analysis/mobile-analysis.md:1-20]()

## Platform-Specific Code Patterns

### Android ARM64 Patterns

| Pattern | Purpose | Recognition |
|---------|---------|-------------|
| `LDR X0, [X19]` followed by `LDR X1, =aJava_*` | JNI registration | Look for `RegisterNatives` call |
| `CMP W8, #0x17` (API level check) | Version-specific behavior | Compare against constant values |
| `BL __android_log_print` | Logging statements | Import of `__android_log_print` |

### iOS ARM64 Patterns

| Pattern | Purpose | Recognition |
|---------|---------|-------------|
| `ADRP X0, #selRef_*@PAGE` | ObjC message send preparation | Selector reference loading |
| `BL _objc_msgSend` | Method invocation | Universal ObjC dispatch |
| `BL _swift_retain` | Swift ARC operation | Memory management |

**Sources:** [analysis/mobile-analysis.md:6-19]()

## Integration with IDA-Skill Tools

Mobile application analysis benefits from the integrated tools in IDA-Skill:

| Tool | Mobile Use Case | Invocation |
|------|----------------|------------|
| **REAI** | Analyze JNI function semantics, understand obfuscated native methods | `exec_ida.py target.i64 --file tools/reai.py -- --analyze 0x1234` |
| **FindCrypt** | Detect custom crypto implementations in native code | `exec_ida.py target.i64 --file tools/findcrypt.py` |
| **mkYARA** | Generate detection rules for native malware components | `exec_ida.py target.i64 --file tools/mkyara.py -- --range 0x1000:0x2000` |
| **Dump** | Extract native library sections for further analysis | `exec_ida.py target.i64 --file tools/dump.py -- --seg .text` |

**Example: Using REAI for JNI Function Understanding**
```bash
# First, initialize analysis
python tools/init_analysis.py libapp.so

# Then use REAI to analyze a JNI function
python tools/exec_ida.py libapp.i64 --file tools/reai.py -- --analyze 0x10500

# REAI will query LLM to understand the function's purpose
# and add descriptive comments to the IDA database
```

**Sources:** [SKILL.md:106-113](), [SKILL.md:69-81]()

## Common Mobile Analysis Scenarios

### Scenario 1: Native Packer Analysis

**Objective:** Analyze an Android application with a native unpacking routine.

**Workflow:**
1. Use `init_analysis.py` to analyze the packed .so file
2. Review `imports.txt` for memory manipulation functions (`mmap`, `mprotect`, `memcpy`)
3. Search for JNI function `Java_*_unpack` or similar
4. Use `ida_hexrays.decompile()` to examine unpacking logic
5. Identify decryption key storage and algorithm
6. Execute [FindCrypt](#3.2) to confirm crypto algorithm
7. Document unpacking steps for dynamic analysis team

### Scenario 2: iOS ObjC Root Detection Bypass

**Objective:** Locate and understand jailbreak detection in an iOS application.

**Workflow:**
1. Run `init_analysis.py` on the Mach-O binary
2. Search `strings_use_subagent_to_analyse.txt` for jailbreak paths (use grep or sub-agent)
3. Use `idautils.XrefsTo()` to find functions referencing these strings
4. Analyze detection logic with `ida_hexrays.decompile()`
5. Identify boolean return values indicating jailbreak status
6. Use [Dump](#3.4) to extract detection function for patching
7. Document patch points (addresses where return value can be forced)

### Scenario 3: Native Protocol Implementation

**Objective:** Reverse engineer a custom network protocol in a mobile application's native library.

**Workflow:**
1. Initialize with `init_analysis.py`
2. Review `imports.txt` for socket functions (`socket`, `connect`, `send`, `recv`)
3. Find network-related JNI functions or ObjC methods
4. Trace data flow from network functions using `idautils.XrefsFrom()`
5. Use [Protocol Reverse Engineering](#4.3) methodology for packet parsing
6. Employ [REAI](#3.1) to understand complex parsing functions
7. Generate YARA rules with [mkYARA](#3.3) for network signature detection

**Sources:** [SKILL.md:116-129](), [analysis/mobile-analysis.md:6-19]()

## Key IDAPython APIs for Mobile Analysis

### Platform Detection APIs

```python
# Determine binary format
info = ida_ida.inf_get_procname()  # Returns "ARM", "ARM64", "x86", etc.

# Check for Mach-O specific segments
if ida_segment.get_segm_by_name("__PAGEZERO"):
    print("iOS/macOS Mach-O binary")

# Check for ELF specific sections
if ida_segment.get_segm_by_name(".dynamic"):
    print("Android/Linux ELF binary")
```

### Mobile-Specific Structure Navigation

```python
# Android: Enumerate JNI exports
for ordinal, ea, name in idautils.Entries():
    if name.startswith("Java_"):
        print(f"JNI: {name}")

# iOS: Find Objective-C method implementations
methname_seg = ida_segment.get_segm_by_name("__objc_methname")
if methname_seg:
    # Parse method names from segment
    pass

# iOS: Demangle Swift names
for ea, name in idautils.Names():
    if "_$s" in name:
        demangled = ida_name.demangle_name(name, ida_name.MNG_NODEFINIT)
```

**Sources:** [SKILL.md:83-104](), [analysis/mobile-analysis.md:9-18]()

## Best Practices

1. **Start with Exports** - Mobile binaries often have clear entry points through JNI functions or ObjC methods
2. **Use String Analysis Judiciously** - Mobile apps have thousands of strings; use targeted searches rather than reading entire files
3. **Leverage REAI for Native Code** - JNI and Swift bridge code can be cryptic; LLM-based analysis helps understand intent
4. **Document Platform-Specific Constructs** - Note JNI registration patterns, ObjC message sends, Swift ARC usage
5. **Check for Known Libraries** - Use [Library Analysis](#4.10) to identify third-party SDKs that don't need deep analysis
6. **Consider Runtime Context** - Remember that native code interacts with Java/Swift layers not visible in static analysis

**Sources:** [SKILL.md:29-67](), [analysis/mobile-analysis.md:1-20]()

---

# Page: Library Analysis

# Library Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [analysis/library-analysis.md](analysis/library-analysis.md)

</details>



## Purpose and Scope

This document provides guidance for identifying and analyzing static libraries and third-party SDKs embedded in compiled binaries. Library analysis helps distinguish between custom application code and reused third-party components, enabling analysts to:

- **Focus analysis efforts** on unique application logic rather than well-known library code
- **Identify library versions** to detect known vulnerabilities
- **Understand dependencies** and external functionality integrated into the binary
- **Reduce false positives** in malware detection by recognizing legitimate libraries

For general reverse engineering techniques applicable across domains, see [Common Techniques](#4.11). For analyzing network protocols that may use specific libraries, see [Protocol Reverse Engineering](#4.3). For cryptographic algorithm identification (which often overlaps with crypto library detection), see [Algorithm Recovery](#4.4).

**Sources:** [SKILL.md:115-130](), [analysis/library-analysis.md:1-22]()

---

## Why Library Analysis Matters

Static libraries are compiled directly into executables, making them indistinguishable from application code at the binary level. A typical application may contain:

- **Standard runtime libraries** (e.g., `libc`, MSVCRT)
- **Compression libraries** (e.g., zlib, LZ4)
- **Cryptographic libraries** (e.g., OpenSSL, mbedTLS)
- **Data processing libraries** (e.g., SQLite, XML parsers)
- **Scripting engines** (e.g., Lua, Python interpreter)

Without library identification:

| Problem | Impact |
|---------|--------|
| Analysis overhead | Analysts waste time reversing well-documented library code |
| Noise in findings | Security tools flag known library patterns as suspicious |
| Missed context | Cannot leverage existing library documentation |
| Version tracking | Cannot identify vulnerable library versions |

**Sources:** [analysis/library-analysis.md:1-22](), [SKILL.md:115-130]()

---

## Identification Workflow

```mermaid
graph TB
    Start["Binary Under Analysis"] --> InitDB["Initialize IDA Database<br/>(init_analysis.py)"]
    
    InitDB --> FLIRTCheck{"Apply FLIRT<br/>Signatures"}
    
    FLIRTCheck -->|"Matches found"| FLIRTLabel["Label Known Functions<br/>(ida_libfuncs)"]
    FLIRTCheck -->|"No matches"| StringSearch["String-Based<br/>Identification"]
    
    FLIRTLabel --> RemainingCode["Analyze Remaining<br/>Unknown Code"]
    
    StringSearch --> LibStrings{"Library Indicator<br/>Strings Found?"}
    LibStrings -->|"Yes"| IdentifyLib["Identify Library<br/>by String Patterns"]
    LibStrings -->|"No"| CodePattern["Code Pattern<br/>Recognition"]
    
    IdentifyLib --> CrossRef["Cross-Reference<br/>Analysis<br/>(idautils.XrefsTo)"]
    
    CodePattern --> InsnAnalysis["Instruction Pattern<br/>Matching<br/>(ida_ua.decode_insn)"]
    
    CrossRef --> ImportCheck["Import Table<br/>Correlation<br/>(imports.txt)"]
    
    InsnAnalysis --> ImportCheck
    
    ImportCheck --> DocumentFindings["Document Identified<br/>Libraries"]
    
    RemainingCode --> DocumentFindings
    
    DocumentFindings --> FocusCustom["Focus Analysis on<br/>Custom Application Code"]
    
    style Start fill:#f9f9f9
    style FocusCustom fill:#f9f9f9
    style FLIRTLabel fill:#e8e8e8
    style IdentifyLib fill:#e8e8e8
```

**Library Analysis Workflow**: This diagram illustrates the systematic approach to library identification, starting with automated FLIRT signature matching, then progressing through string-based, pattern-based, and import-based identification techniques.

**Sources:** [analysis/library-analysis.md:5-22](), [SKILL.md:35-48](), [SKILL.md:69-82]()

---

## FLIRT Signature Matching

FLIRT (Fast Library Identification and Recognition Technology) is IDA Pro's built-in system for identifying compiled library code through pattern matching.

### How FLIRT Works

FLIRT creates signatures from library object files that capture:
- **Function prologues** and epilogues
- **Code patterns** unique to specific functions
- **Tail bytes** for disambiguation

IDA Pro ships with signature files (`.sig`) for common libraries and can apply them automatically during analysis.

### Using FLIRT in IDAPython

```mermaid
graph LR
    SigFile[".sig Signature Files"] --> ida_libfuncs["ida_libfuncs Module"]
    
    ida_libfuncs --> ApplySig["Apply Signatures<br/>to Database"]
    
    ApplySig --> MatchedFuncs["Matched Functions<br/>Renamed Automatically"]
    
    BinaryCode["Binary Code"] --> ApplySig
    
    MatchedFuncs --> CheckResults["Verify Matches<br/>idc.get_func_name()"]
    
    CheckResults --> FilterCustom["Filter Out Library<br/>Code from Analysis"]
```

**FLIRT Signature Application Flow**: This diagram shows how `.sig` signature files are applied through the `ida_libfuncs` module to automatically identify and label library functions in the binary.

### Key APIs

| API | Purpose | Example Usage |
|-----|---------|---------------|
| `ida_libfuncs` | FLIRT signature management | Apply and manage library signatures |
| `idc.get_func_name(ea)` | Check if function was labeled | Verify FLIRT successfully identified function |
| `idautils.Functions()` | Iterate all functions | Find unlabeled functions after FLIRT |

### Practical Example

After running `init_analysis.py`, check which functions remain unlabeled:

```python
# Execute via exec_ida.py
import idautils
import idc

unlabeled = []
for ea in idautils.Functions():
    name = idc.get_func_name(ea)
    # Functions starting with "sub_" are auto-named, not identified
    if name.startswith("sub_"):
        unlabeled.append((ea, name))

print(f"Unlabeled functions: {len(unlabeled)}")
for ea, name in unlabeled[:10]:  # Show first 10
    print(f"  {name} @ {hex(ea)}")
```

**Sources:** [analysis/library-analysis.md:5-11](), [SKILL.md:85-90](), [SKILL.md:69-82]()

---

## String-Based Identification

Many libraries embed identifying strings such as version information, copyright notices, or error messages. This technique is particularly effective when FLIRT signatures are unavailable.

### Common String Patterns

```mermaid
graph TB
    subgraph "String Categories"
        Version["Version Strings<br/>'OpenSSL 1.1.1'<br/>'zlib 1.2.11'"]
        Copyright["Copyright Notices<br/>'Copyright (c) SQLite'"]
        ErrorMsg["Error Messages<br/>'inflate error'<br/>'lua panic'"]
        Debug["Debug Symbols<br/>'__FILE__' paths"]
    end
    
    subgraph "Identification Process"
        StringList["strings_use_subagent_<br/>to_analyse.txt"]
        IDAPython["ida_strlist Module"]
        
        StringList --> GrepSearch["grep/Search<br/>for Library Keywords"]
        IDAPython --> IterateStrings["Iterate Strings<br/>idautils.Strings()"]
        
        GrepSearch --> FindMatches["Find Potential<br/>Library Matches"]
        IterateStrings --> FindMatches
        
        FindMatches --> VerifyXrefs["Verify via<br/>Cross-References<br/>idautils.XrefsTo()"]
        
        VerifyXrefs --> ConfirmLib["Confirm Library<br/>Presence"]
    end
    
    Version -.->|"Example"| GrepSearch
    Copyright -.->|"Example"| GrepSearch
    ErrorMsg -.->|"Example"| GrepSearch
    Debug -.->|"Example"| GrepSearch
```

**String-Based Library Identification**: This diagram shows how different categories of strings can be used to identify embedded libraries, either through file searching or IDAPython iteration.

### Identification Table

| Library | Identifying Strings | Search Method |
|---------|---------------------|---------------|
| OpenSSL | `"OpenSSL"`, `"SSLeay"`, `"EVP_"` | String search or `ida_strlist` |
| zlib | `"inflate"`, `"deflate"`, `"zlib"` | String search or pattern match |
| SQLite | `"SQLite"`, `"sqlite3_"` | String search |
| Lua | `"Lua"`, `"lua_"`, `"luaL_"` | String search + bytecode patterns |
| V8 | `"V8"`, `"v8::"` | String search |
| mbedTLS | `"mbed TLS"`, `"mbedtls_"` | String search |
| libcurl | `"curl"`, `"CURLOPT_"` | String search |
| libpng | `"libpng"`, `"PNG"` | String search + magic bytes |

### Search Strategies

**Efficient String Search (Recommended):**

```bash
# Use grep on strings file instead of loading all strings
grep -i "openssl\|zlib\|sqlite\|lua" strings_use_subagent_to_analyse.txt
```

**IDAPython String Search (Targeted):**

```python
# Execute via exec_ida.py
import idautils
import idc

target_keywords = ["openssl", "zlib", "sqlite", "lua", "v8"]

for s in idautils.Strings():
    str_content = str(s).lower()
    for keyword in target_keywords:
        if keyword in str_content:
            ea = s.ea
            print(f"Found '{keyword}' at {hex(ea)}: {str(s)}")
            # Find functions that reference this string
            for xref in idautils.XrefsTo(ea):
                func_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
                if func_ea != idc.BADADDR:
                    print(f"  Referenced by: {idc.get_func_name(func_ea)}")
            break
```

**Important:** Do not use `cat` or direct file reading on `strings_use_subagent_to_analyse.txt` from LLM context, as it may contain thousands of entries. Use targeted searches or sub-agents.

**Sources:** [analysis/library-analysis.md:13-22](), [SKILL.md:50-62](), [SKILL.md:93-97]()

---

## Code Pattern Recognition

When FLIRT fails and no identifying strings exist, code pattern recognition can identify libraries through compiler-specific or algorithm-specific instruction sequences.

### Recognition Techniques

```mermaid
graph TB
    subgraph "Pattern Types"
        Prologue["Function Prologues<br/>push ebp; mov ebp, esp"]
        Compiler["Compiler Artifacts<br/>Stack cookies<br/>Exception handlers"]
        Algorithm["Algorithm Patterns<br/>Bit rotations<br/>S-box lookups"]
    end
    
    subgraph "Analysis APIs"
        ida_ua["ida_ua.decode_insn(ea)<br/>Decode Instructions"]
        ida_bytes["ida_bytes.get_bytes(ea, size)<br/>Read Raw Bytes"]
        ida_funcs["ida_funcs.get_func(ea)<br/>Get Function Object"]
    end
    
    subgraph "Pattern Matching"
        InsnSeq["Instruction<br/>Sequence Match"]
        BytePattern["Byte Pattern<br/>Match"]
        CFG["Control Flow<br/>Graph Match"]
    end
    
    Prologue --> ida_ua
    Compiler --> ida_ua
    Algorithm --> ida_ua
    
    ida_ua --> InsnSeq
    ida_bytes --> BytePattern
    ida_funcs --> CFG
    
    InsnSeq --> LibIdentify["Library<br/>Identification"]
    BytePattern --> LibIdentify
    CFG --> LibIdentify
```

**Code Pattern Recognition Architecture**: This diagram maps pattern recognition techniques to the IDAPython APIs used to implement them.

### Compiler Fingerprints

Different compilers produce characteristic code patterns:

| Compiler | Characteristic | Detection Method |
|----------|---------------|------------------|
| MSVC | Stack cookie (`__security_cookie`) | String search + code pattern |
| GCC | `__gxx_personality_v0` | String search in exception handling |
| Clang | Similar to GCC | String search + frame layout |
| MinGW | Mix of Windows + GCC patterns | Import table + code patterns |

### Example: Detecting Instruction Patterns

```python
# Execute via exec_ida.py
import ida_ua
import ida_bytes
import idc

def analyze_instruction_pattern(ea, count=10):
    """Analyze instruction sequence at address"""
    insns = []
    current_ea = ea
    
    for _ in range(count):
        insn = ida_ua.insn_t()
        length = ida_ua.decode_insn(insn, current_ea)
        if length == 0:
            break
        
        mnem = idc.print_insn_mnem(current_ea)
        insns.append(mnem)
        current_ea += length
    
    return insns

# Check for common library patterns
# Example: zlib inflate often has specific bit manipulation sequences
func_ea = idc.get_name_ea_simple("sub_401000")  # Replace with target
pattern = analyze_instruction_pattern(func_ea)
print(f"Instruction pattern: {pattern}")
```

**Sources:** [analysis/library-analysis.md:5-11](), [SKILL.md:102-105]()

---

## Import Table Correlation

The import table provides valuable clues about embedded libraries, as certain API combinations strongly suggest specific library usage.

### Import Pattern Analysis

```mermaid
graph LR
    ImportsFile["imports.txt<br/>(from init_analysis.py)"]
    
    ImportsFile --> NetworkAPIs["Network APIs<br/>socket, connect,<br/>send, recv"]
    ImportsFile --> CryptoAPIs["Crypto APIs<br/>CryptEncrypt,<br/>BCrypt*"]
    ImportsFile --> FileAPIs["File APIs<br/>CreateFile,<br/>ReadFile"]
    ImportsFile --> MemAPIs["Memory APIs<br/>VirtualAlloc,<br/>HeapAlloc"]
    
    NetworkAPIs --> InferLib["Infer Possible<br/>Network Library"]
    CryptoAPIs --> InferLib
    FileAPIs --> InferLib
    MemAPIs --> InferLib
    
    InferLib --> CrossCheck["Cross-Check with<br/>String/Code Patterns"]
    
    CrossCheck --> ConfirmLib["Confirm Library<br/>Identification"]
```

**Import Table Correlation Flow**: This diagram shows how `imports.txt` provides API usage patterns that can be cross-referenced with other identification techniques.

### Library-Specific Import Patterns

| Library | Typical Imports | Reasoning |
|---------|----------------|-----------|
| OpenSSL | Socket APIs, `GetProcAddress`, `LoadLibrary` | Dynamic loading of system crypto |
| zlib | Memory allocation, no I/O | Pure compression, no file operations |
| SQLite | File I/O, memory allocation | Database file access |
| libcurl | WinHTTP or socket APIs | HTTP/network operations |
| Lua | Memory allocation, `GetProcAddress` | Scripting engine with dynamic loading |

### Practical Workflow

```python
# Execute via exec_ida.py
import idc
import idautils

def analyze_import_patterns():
    """Analyze import table for library indicators"""
    
    # Get all imports
    imports = {}
    nimps = ida_nalt.get_import_module_qty()
    
    for i in range(nimps):
        dllname = ida_nalt.get_import_module_name(i)
        if not dllname:
            continue
        
        imports[dllname] = []
        
        def imp_cb(ea, name, ordinal):
            if name:
                imports[dllname].append(name)
            return True
        
        ida_nalt.enum_import_names(i, imp_cb)
    
    # Look for patterns
    patterns = {
        'network': ['ws2_32.dll', 'winhttp.dll'],
        'crypto': ['advapi32.dll', 'bcrypt.dll'],
        'compression': []  # Often static linking
    }
    
    findings = {}
    for category, dlls in patterns.items():
        for dll in dlls:
            if dll in imports:
                findings[category] = imports[dll]
    
    return findings

results = analyze_import_patterns()
for category, funcs in results.items():
    print(f"\n{category.upper()} APIs:")
    for func in funcs[:5]:  # Show first 5
        print(f"  {func}")
```

**Sources:** [analysis/library-analysis.md:5-22](), [SKILL.md:35-42]()

---

## Common Third-Party Libraries

### Network and Cryptographic Libraries

```mermaid
graph TB
    subgraph "OpenSSL"
        SSL_Str["String: 'OpenSSL'"]
        SSL_Func["Functions: EVP_*, SSL_*"]
        SSL_Const["Constants: S-boxes, primes"]
    end
    
    subgraph "mbedTLS"
        Mbed_Str["String: 'mbed TLS'"]
        Mbed_Func["Functions: mbedtls_*"]
        Mbed_Light["Lightweight crypto<br/>for embedded"]
    end
    
    subgraph "WolfSSL"
        Wolf_Str["String: 'wolfSSL'"]
        Wolf_FIPS["FIPS compliance<br/>indicators"]
    end
    
    Detection["Detection<br/>Strategy"]
    
    SSL_Str --> Detection
    SSL_Func --> Detection
    SSL_Const --> Detection
    
    Mbed_Str --> Detection
    Mbed_Func --> Detection
    
    Wolf_Str --> Detection
    Wolf_FIPS --> Detection
    
    Detection --> FindCrypt["Use FindCrypt<br/>for Crypto Constants<br/>(tools/findcrypt.py)"]
    Detection --> StringSearch["Use String Search<br/>(ida_strlist)"]
```

**Crypto Library Detection Strategy**: This diagram shows detection approaches for common cryptographic libraries, combining string patterns with constant detection via FindCrypt.

### Compression Libraries

| Library | Version Strings | Function Patterns | Typical Usage |
|---------|----------------|-------------------|---------------|
| zlib | `"1.2.x"`, `"inflate"`, `"deflate"` | Bit manipulation heavy | General compression |
| LZ4 | `"LZ4"` | Simple byte copy loops | Fast compression |
| LZMA | `"LZMA"`, `"7-Zip"` | Complex state machines | High compression ratio |
| Brotli | `"brotli"` | Dictionary-based | Web compression |

### Data Processing Libraries

| Library | Identifying Features | Key Functions |
|---------|---------------------|---------------|
| SQLite | `"SQLite version"`, `"sqlite3_"` | `sqlite3_open`, `sqlite3_exec` |
| JSON-C | `"json"`, `"json_object"` | JSON parsing functions |
| libxml2 | `"libxml"`, `"xmlParse"` | XML parsing functions |
| Protobuf | `"proto"`, serialization patterns | Message serialization |

### Scripting Engines

| Engine | Detection Methods | Embedded Indicators |
|--------|------------------|---------------------|
| Lua | `"Lua 5.x"`, bytecode header `0x1B4C7561` | `lua_State` structure references |
| Python | `"Python"`, `"PyObject"` | Python bytecode `.pyc` in resources |
| V8 | `"V8"`, `"v8::"` | JavaScript JIT compilation artifacts |
| ChakraCore | `"ChakraCore"`, `"Js::"` | Edge JavaScript engine |

**Sources:** [analysis/library-analysis.md:13-22]()

---

## Practical Analysis Workflow

### Step-by-Step Process

```mermaid
sequenceDiagram
    participant Analyst
    participant init_analysis.py
    participant IDA
    participant exec_ida.py
    participant Tools
    
    Analyst->>init_analysis.py: Run initial analysis
    init_analysis.py->>IDA: Create .i64 database
    IDA-->>init_analysis.py: Generate outputs
    init_analysis.py-->>Analyst: analysis.txt, imports.txt, strings.txt
    
    Analyst->>Analyst: Review imports.txt for API patterns
    Analyst->>Analyst: grep strings.txt for library names
    
    Analyst->>exec_ida.py: Check FLIRT results
    exec_ida.py->>IDA: Query labeled functions
    IDA-->>exec_ida.py: Function names
    exec_ida.py-->>Analyst: List of identified libraries
    
    Analyst->>exec_ida.py: Run string cross-reference
    exec_ida.py->>IDA: Find library string references
    IDA-->>exec_ida.py: Function addresses
    exec_ida.py-->>Analyst: Functions using library code
    
    Analyst->>Tools: Run FindCrypt for crypto detection
    Tools->>IDA: Scan for crypto constants
    IDA-->>Tools: Matches found
    Tools-->>Analyst: Identified crypto libraries
    
    Analyst->>Analyst: Document identified libraries
    Analyst->>Analyst: Focus analysis on custom code
```

**Library Analysis Workflow Sequence**: This diagram shows the practical sequence of steps an analyst follows, from initialization through library identification to focusing on custom code.

### Analysis Checklist

| Phase | Actions | Tools/Files |
|-------|---------|-------------|
| **1. Initialization** | Run `init_analysis.py` | `init_analysis.py`, target binary |
| **2. Import Analysis** | Review `imports.txt` for library indicators | `imports.txt`, grep |
| **3. String Search** | Search for library names and versions | `strings_use_subagent_to_analyse.txt`, grep |
| **4. FLIRT Check** | Verify auto-labeled functions | `exec_ida.py`, `idc.get_func_name()` |
| **5. Crypto Detection** | Run FindCrypt for algorithm constants | `tools/findcrypt.py` |
| **6. Cross-Reference** | Link strings to functions | `exec_ida.py`, `idautils.XrefsTo()` |
| **7. Documentation** | Record identified libraries and versions | Analysis report |
| **8. Focus** | Mark library code as analyzed, focus on custom code | IDA comments/tags |

### Example Analysis Session

```bash
# Step 1: Initialize analysis
python skills/ida/tools/init_analysis.py target.exe ./results

# Step 2: Search for library indicators
grep -i "openssl\|zlib\|sqlite\|lua\|crypto" ./results/strings_use_subagent_to_analyse.txt

# Step 3: Check import patterns
cat ./results/imports.txt | grep -i "crypt\|compress\|sql"

# Step 4: Run FindCrypt to detect crypto libraries
python skills/ida/tools/exec_ida.py target.i64 --file tools/findcrypt.py

# Step 5: Cross-reference library strings
python skills/ida/tools/exec_ida.py target.i64 --code "
import idautils
import idc

# Find 'OpenSSL' string
for s in idautils.Strings():
    if 'openssl' in str(s).lower():
        print(f'String at {hex(s.ea)}: {str(s)}')
        # Find functions referencing this string
        for xref in idautils.XrefsTo(s.ea):
            func = idc.get_func_name(xref.frm)
            print(f'  Used by: {func}')
"
```

**Sources:** [SKILL.md:12-26](), [SKILL.md:69-82](), [analysis/library-analysis.md:1-22]()

---

## Integration with IDA-Skill Tools

### Using FindCrypt for Crypto Library Detection

FindCrypt (`tools/findcrypt.py`) is particularly effective for identifying cryptographic libraries through their constant tables.

```python
# Execute via exec_ida.py
python skills/ida/tools/exec_ida.py target.i64 --file tools/findcrypt.py
```

FindCrypt detects constants from:
- AES, DES, 3DES, RC4, RC5, RC6
- MD5, SHA-1, SHA-256, SHA-512
- CRC32, various CRC polynomials
- Base64 encoding tables

When FindCrypt identifies crypto constants, investigate surrounding functions to determine:
- Is this OpenSSL, mbedTLS, or custom crypto?
- What operations use these constants?
- Are there version strings nearby?

### Using REAI for Function Semantics

REAI (`tools/reai.py`) can help identify library functions when other methods fail by analyzing function semantics.

```bash
# Analyze suspicious functions that might be library code
python skills/ida/tools/exec_ida.py target.i64 --file tools/reai.py analyze 0x401000
```

REAI can identify:
- Generic library patterns (parsing, encoding, etc.)
- Purpose of unmarked functions
- Call topology to understand library boundaries

### Using mkYARA for Library Signatures

Once libraries are identified, use mkYARA (`tools/mkyara.py`) to create signatures for the custom (non-library) code.

```bash
# Generate YARA rule excluding library code
python skills/ida/tools/exec_ida.py target.i64 --file tools/mkyara.py
```

This creates detection rules focusing on unique application logic.

**Sources:** [SKILL.md:106-113]()

---

## Advanced Techniques

### Binary Diffing for Library Versions

When you identify a library but need to determine its exact version:

1. **Obtain known library binaries** of different versions
2. **Use IDA's BinDiff or diaphora** to compare
3. **Match function patterns** to identify version
4. **Check for known CVEs** in that version

### Automated Library Detection

```python
# Execute via exec_ida.py
import idautils
import idc
import re

def auto_detect_libraries():
    """Automated library detection"""
    
    findings = {
        'strings': [],
        'flirt': [],
        'patterns': []
    }
    
    # String-based detection
    lib_patterns = {
        'openssl': re.compile(r'openssl|evp_|ssl_', re.I),
        'zlib': re.compile(r'zlib|inflate|deflate', re.I),
        'sqlite': re.compile(r'sqlite', re.I),
        'lua': re.compile(r'lua[_\s]', re.I),
    }
    
    for s in idautils.Strings():
        str_lower = str(s).lower()
        for lib_name, pattern in lib_patterns.items():
            if pattern.search(str_lower):
                findings['strings'].append({
                    'library': lib_name,
                    'string': str(s),
                    'address': hex(s.ea)
                })
    
    # FLIRT-labeled functions
    for ea in idautils.Functions():
        name = idc.get_func_name(ea)
        # Check if name doesn't start with "sub_" (FLIRT labeled)
        if not name.startswith("sub_"):
            # Try to determine library from function name prefix
            if name.startswith(("EVP_", "SSL_", "OPENSSL_")):
                findings['flirt'].append({
                    'library': 'openssl',
                    'function': name,
                    'address': hex(ea)
                })
            elif name.startswith("sqlite3_"):
                findings['flirt'].append({
                    'library': 'sqlite',
                    'function': name,
                    'address': hex(ea)
                })
    
    return findings

# Run detection
results = auto_detect_libraries()

print("=== Library Detection Results ===\n")

print(f"String-based findings: {len(results['strings'])}")
for finding in results['strings'][:5]:
    print(f"  {finding['library']}: {finding['string'][:50]} @ {finding['address']}")

print(f"\nFLIRT-identified functions: {len(results['flirt'])}")
for finding in results['flirt'][:5]:
    print(f"  {finding['library']}: {finding['function']} @ {finding['address']}")
```

### Library Boundary Identification

Once a library is identified, determine its boundaries to separate it from application code:

```python
# Execute via exec_ida.py
import idautils
import idc

def find_library_boundaries(library_func_ea):
    """Find all functions belonging to a library"""
    
    library_funcs = set()
    to_process = [library_func_ea]
    processed = set()
    
    while to_process:
        ea = to_process.pop()
        if ea in processed:
            continue
        processed.add(ea)
        
        func_name = idc.get_func_name(ea)
        library_funcs.add((ea, func_name))
        
        # Find called functions (might be more library code)
        for xref in idautils.XrefsFrom(ea, 0):
            if xref.type in [ida_xref.fl_CN, ida_xref.fl_CF]:  # Call references
                callee_func = idc.get_func_attr(xref.to, idc.FUNCATTR_START)
                if callee_func != idc.BADADDR:
                    callee_name = idc.get_func_name(callee_func)
                    # Heuristic: similar name prefix = same library
                    if func_name[:3] == callee_name[:3]:
                        to_process.append(callee_func)
    
    return library_funcs

# Example: Starting from known OpenSSL function
openssl_func = idc.get_name_ea_simple("EVP_EncryptInit")
if openssl_func != idc.BADADDR:
    lib_funcs = find_library_boundaries(openssl_func)
    print(f"Identified {len(lib_funcs)} OpenSSL functions")
```

**Sources:** [SKILL.md:98-101](), [SKILL.md:85-90]()

---

## Summary

Library analysis is a critical first step in reverse engineering that allows analysts to:

1. **Apply FLIRT signatures** to automatically identify common libraries
2. **Search for identifying strings** using `ida_strlist` or grep on `strings_use_subagent_to_analyse.txt`
3. **Recognize code patterns** through instruction analysis with `ida_ua.decode_insn()`
4. **Correlate import tables** from `imports.txt` with known library API patterns
5. **Leverage FindCrypt** to detect cryptographic libraries by their constants
6. **Use REAI** for semantic analysis of ambiguous functions

By identifying and documenting embedded libraries, analysts can focus their efforts on unique application logic, understand dependency vulnerabilities, and avoid wasting time on well-documented library code.

### Key File References

| File | Purpose |
|------|---------|
| [analysis/library-analysis.md:1-22]() | Primary methodology document |
| [SKILL.md:115-130]() | Analysis methodology index |
| [tools/findcrypt.py]() | Crypto constant detection |
| [tools/reai.py]() | Semantic function analysis |
| [tools/init_analysis.py]() | Database initialization |
| [tools/exec_ida.py]() | IDAPython execution |

**Sources:** [analysis/library-analysis.md:1-22](), [SKILL.md:1-136]()

---

# Page: Common Techniques

# Common Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [analysis/common-techniques.md](analysis/common-techniques.md)

</details>



## Purpose and Scope

This document provides a comprehensive reference for general-purpose reverse engineering techniques applicable across all analysis domains. These techniques form the foundation for more specialized analysis workflows covered in domain-specific guides ([Malware Analysis](#4.1), [Vulnerability Analysis](#4.2), [Protocol Reverse Engineering](#4.3), etc.).

For information about the IDAPython API modules underlying these techniques, see [IDAPython API Reference](#5). For the integrated analysis tools that automate many of these operations, see [Integrated Analysis Tools](#3).

**Sources:** [analysis/common-techniques.md:1-50](), [SKILL.md:129]()

---

## Information Gathering Techniques

### String Analysis

String analysis is critical for understanding program behavior and locating key functionality. The IDA-Skill workflow emphasizes targeted string analysis rather than bulk processing.

**Core APIs:**
- `ida_strlist` - Access string list database
- `idc.get_strlit_contents(ea)` - Retrieve string content at address
- `idautils.Strings()` - Iterator for all identified strings

**Key Workflow:**

```mermaid
graph TB
    Start["Target Identification"]
    
    subgraph "String Discovery Methods"
        A["idautils.Strings()"]
        B["ida_strlist access"]
        C["Keyword grep search"]
    end
    
    subgraph "String Analysis"
        D["idc.get_strlit_contents(ea)"]
        E["Check encoding/format"]
        F["Extract metadata"]
    end
    
    subgraph "Cross-Reference Analysis"
        G["idautils.XrefsTo(string_ea)"]
        H["Identify consumer functions"]
        I["ida_hexrays.decompile(func_ea)"]
    end
    
    Result["Function identification<br/>and context understanding"]
    
    Start --> A
    Start --> B
    Start --> C
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    
    F --> G
    G --> H
    H --> I
    
    I --> Result
```

**Important Rule:** Never directly read the entire `strings_use_subagent_to_analyse.txt` file generated by `init_analysis.py`. This file can contain thousands of lines and will consume excessive tokens. Instead:
1. Use targeted grep searches for specific keywords
2. Use IDAPython queries to filter strings programmatically
3. Delegate string analysis to sub-agents

**Sources:** [SKILL.md:50-62](), [analysis/common-techniques.md:9]()

### Constant and Pattern Searching

Locating specific constants or byte patterns is essential for identifying algorithms, configurations, and encoded data.

| Search Type | Method | Primary API | Use Case |
|-------------|--------|-------------|----------|
| Immediate Values | Find specific constants in instructions | `ida_search.find_imm(ea, sflag, value)` | Locate magic numbers, keys, version codes |
| Byte Patterns | Search raw byte sequences | `ida_bytes.bin_search(start, end, pattern, flags)` | Find opcodes, signatures, data structures |
| Text Patterns | Search disassembly text | `ida_search.find_text(ea, flags, y, x, searchstr)` | Locate specific mnemonics or operands |
| Code Patterns | Find instruction sequences | `ida_search.find_code(ea, sflag)` | Identify code constructs |

**Sources:** [analysis/common-techniques.md:10,16-24]()

### Import and Export Examination

Understanding external dependencies and exposed interfaces provides architectural insight.

```mermaid
graph LR
    subgraph "Import Analysis"
        IA["imports.txt from init_analysis.py"]
        IB["ida_nalt.enum_import_names()"]
        IC["Identify API usage patterns"]
    end
    
    subgraph "Export Analysis"
        EA["analysis.txt export section"]
        EB["idautils.Entries()"]
        EC["tools/export_check.py"]
        ED["Identify public interfaces"]
    end
    
    subgraph "Analysis Output"
        O1["Function categorization"]
        O2["Dependency mapping"]
        O3["Attack surface identification"]
    end
    
    IA --> IC
    IB --> IC
    IC --> O1
    IC --> O2
    
    EA --> ED
    EB --> ED
    EC --> ED
    ED --> O1
    ED --> O3
```

**Sources:** [SKILL.md:36-39](), [analysis/common-techniques.md:9]()

---

## Navigation and Cross-Reference Analysis

### Cross-Reference Tracing

Cross-references reveal the relationship between code and data, enabling call graph construction and data flow analysis.

**Core Navigation APIs:**

```mermaid
graph TB
    subgraph "Forward References"
        FuncStart["Function at address ea"]
        XrefsFrom["idautils.XrefsFrom(ea)"]
        OutgoingCalls["Outgoing calls<br/>Data references"]
        
        FuncStart --> XrefsFrom
        XrefsFrom --> OutgoingCalls
    end
    
    subgraph "Backward References"
        Target["Target address ea"]
        XrefsTo["idautils.XrefsTo(ea)"]
        IncomingRefs["Incoming calls<br/>Data accesses"]
        
        Target --> XrefsTo
        XrefsTo --> IncomingRefs
    end
    
    subgraph "Reference Analysis"
        OutgoingCalls --> Analysis["Identify callees"]
        IncomingRefs --> Analysis2["Identify callers"]
        Analysis --> CallGraph["Build call graph"]
        Analysis2 --> CallGraph
    end
    
    subgraph "Practical Applications"
        CallGraph --> App1["Trace malware behavior"]
        CallGraph --> App2["Find vulnerability paths"]
        CallGraph --> App3["Understand protocol flow"]
    end
```

**Key APIs:**
- `idautils.XrefsTo(ea)` - Returns iterator of all references TO an address (who calls/uses this?)
- `idautils.XrefsFrom(ea)` - Returns iterator of all references FROM an address (what does this call/use?)
- `xref.type` - Reference type (code call, data read, data write, etc.)
- `xref.frm` - Source address
- `xref.to` - Target address

**Sources:** [SKILL.md:98-100](), [analysis/common-techniques.md:14]()

### Code Flow Traversal

Systematic code traversal enables comprehensive analysis and pattern detection.

| Traversal Type | Iterator | Returns | Common Use |
|----------------|----------|---------|------------|
| All Functions | `idautils.Functions(start, end)` | Function addresses | Batch analysis, statistics |
| All Instructions | `idautils.Heads(start, end)` | Instruction addresses | Pattern matching, disassembly export |
| Function Chunks | `idautils.Chunks(func_ea)` | (start, end) tuples | Handle non-contiguous functions |
| Segments | `idautils.Segments()` | Segment addresses | Memory layout analysis |
| Code Segments | `idautils.CodeRefsFrom(ea, flow)` | Code references | Control flow analysis |
| Data Segments | `idautils.DataRefsFrom(ea)` | Data references | Data flow analysis |

**Sources:** [analysis/common-techniques.md:13]()

---

## Search Capabilities

### Instruction Pattern Searching

Advanced search capabilities enable identification of specific code patterns and constructs.

```mermaid
graph TB
    subgraph "Search Methods"
        S1["ida_search.find_code(ea, sflag)<br/>Find next instruction"]
        S2["ida_search.find_imm(ea, sflag, value)<br/>Find immediate values"]
        S3["ida_search.find_text(ea, flags, y, x, str)<br/>Search disassembly text"]
        S4["ida_bytes.bin_search(start, end, pattern, flags)<br/>Binary pattern search"]
    end
    
    subgraph "Search Flags"
        F1["SEARCH_DOWN / SEARCH_UP<br/>Direction"]
        F2["SEARCH_CASE<br/>Case sensitivity"]
        F3["SEARCH_REGEX<br/>Regular expressions"]
    end
    
    subgraph "Pattern Types"
        P1["Instruction sequences<br/>(e.g., function prologue)"]
        P2["Cryptographic constants<br/>(e.g., AES S-box)"]
        P3["String obfuscation patterns<br/>(e.g., XOR loops)"]
        P4["Anti-analysis checks<br/>(e.g., IsDebuggerPresent)"]
    end
    
    S1 --> P1
    S2 --> P2
    S3 --> P3
    S3 --> P4
    S4 --> P2
    S4 --> P3
    
    F1 -.-> S1
    F2 -.-> S3
    F3 -.-> S3
```

**Common Pattern Examples:**

| Pattern | Search Method | Typical Use |
|---------|---------------|-------------|
| `push ebp; mov ebp, esp` | `ida_search.find_text()` | Locate function prologues |
| `0x63, 0x7C, 0x77, 0x7B` | `ida_bytes.bin_search()` | Find AES S-box (see FindCrypt tool) |
| `call IsDebuggerPresent` | `ida_search.find_text()` | Detect anti-debug checks |
| Magic numbers (0x5A4D, 0x4550) | `ida_search.find_imm()` | Find PE header references |

**Sources:** [analysis/common-techniques.md:16-24]()

---

## Code Annotation and Organization

### Naming and Renaming

Systematic renaming improves code readability and facilitates analysis workflow.

**Renaming APIs:**

```mermaid
graph LR
    subgraph "Naming Operations"
        N1["idc.set_name(ea, name, flags)<br/>Set address name"]
        N2["idc.get_func_name(ea)<br/>Get current name"]
        N3["ida_name.get_name(ea)<br/>Alternative getter"]
    end
    
    subgraph "Naming Strategies"
        S1["Prefix by function type<br/>(e.g., crypto_, net_, file_)"]
        S2["Import naming conventions<br/>(e.g., sub_401000 -> DecryptConfig)"]
        S3["Caller-based naming<br/>(e.g., sub_403000 -> CreateMutex_wrapper)"]
    end
    
    subgraph "Batch Operations"
        B1["idautils.Functions()<br/>Iterate all functions"]
        B2["Apply naming pattern"]
        B3["idc.set_name() for each"]
    end
    
    N1 --> S1
    N1 --> S2
    N1 --> S3
    
    B1 --> B2
    B2 --> B3
    B3 --> N1
```

**Naming Flags:**
- `SN_CHECK` - Check for name conflicts
- `SN_NOWARN` - Suppress warnings
- `SN_NOCHECK` - Skip validation
- `SN_AUTO` - Mark as auto-generated name

**Sources:** [analysis/common-techniques.md:11](), [SKILL.md:89]()

### Comments and Documentation

Inline documentation preserves analysis insights and facilitates collaboration.

| Comment Type | API | Location | Use Case |
|--------------|-----|----------|----------|
| Regular Comment | `idc.set_cmt(ea, comment, repeatable)` | At address | Explain single instruction |
| Repeatable Comment | `idc.set_cmt(ea, comment, 1)` | All occurrences | Document shared behavior |
| Function Comment | `idc.set_func_cmt(ea, comment, repeatable)` | Function header | Describe function purpose |
| Extra Comments | `ida_lines.add_extra_cmt(ea, is_anterior, comment)` | Before/after lines | Extended explanations |

**Comment Workflow:**
1. Add regular comments during initial analysis
2. Convert to repeatable comments for reusable patterns
3. Add function comments summarizing behavior
4. Use extra comments for multi-line documentation

**Sources:** [analysis/common-techniques.md:34-40]()

### Visual Markers

Color coding and bookmarks provide visual organization of the disassembly.

```mermaid
graph TB
    subgraph "Visual Annotation APIs"
        C1["idc.set_color(ea, what, color)<br/>Apply color highlighting"]
        C2["ida_moves.mark_position(ea, ..., x, y, slot, comment)<br/>Create bookmark"]
    end
    
    subgraph "Color Categories"
        Cat1["CIC_ITEM - Item background"]
        Cat2["CIC_FUNC - Function background"]
        Cat3["CIC_SEGM - Segment background"]
    end
    
    subgraph "Common Color Schemes"
        Red["Red (0xFF0000)<br/>Malicious functions"]
        Orange["Orange (0xFF8000)<br/>Suspicious behavior"]
        Yellow["Yellow (0xFFFF00)<br/>Encryption/obfuscation"]
        Green["Green (0x00FF00)<br/>Verified safe"]
        Blue["Blue (0x0000FF)<br/>Interesting but benign"]
    end
    
    C1 --> Cat1
    C1 --> Cat2
    C1 --> Cat3
    
    Cat1 -.-> Red
    Cat1 -.-> Orange
    Cat1 -.-> Yellow
    Cat1 -.-> Green
    Cat1 -.-> Blue
```

**Bookmark Slots:** IDA provides 1024 bookmark slots (0-1023) for marking positions. Use consistent slot ranges for categorization (e.g., 0-99 for entry points, 100-199 for crypto functions).

**Sources:** [analysis/common-techniques.md:40]()

---

## Type System Applications

### Structure and Type Definition

The type system enables high-level data structure representation and automatic interpretation.

**Structure Definition Workflow:**

```mermaid
graph TB
    subgraph "Type Creation"
        T1["ida_typeinf.tinfo_t()<br/>Create type info object"]
        T2["Parse C declaration<br/>or build programmatically"]
        T3["ida_typeinf.parse_decls(decl, ...)<br/>Import from header"]
    end
    
    subgraph "Structure Operations"
        S1["Create structure members"]
        S2["Set member types"]
        S3["Define nested structures"]
    end
    
    subgraph "Type Application"
        A1["ida_typeinf.apply_tinfo(ea, tinfo, flags)<br/>Apply to address"]
        A2["ida_struct.get_struc(id)<br/>Retrieve structure"]
        A3["View updated decompilation"]
    end
    
    T1 --> T2
    T2 --> S1
    T3 --> S1
    
    S1 --> S2
    S2 --> S3
    
    S3 --> A1
    A1 --> A2
    A2 --> A3
```

**Common Type Operations:**

| Operation | Primary API | Description |
|-----------|-------------|-------------|
| Create Structure | `ida_struct.add_struc(idx, name)` | Add new structure type |
| Add Member | `ida_struct.add_struc_member(struc, name, offset, flag, typeid, size)` | Define structure field |
| Apply Type | `ida_typeinf.apply_tinfo(ea, tinfo, TINFO_DEFINITE)` | Set variable/function type |
| Parse Header | `ida_typeinf.parse_decls(til, decl, msg, flags)` | Import C declarations |
| Get Type String | `ida_typeinf.print_tinfo(prefix, indent, cmtindent, flags, tinfo)` | Export type as string |

**Sources:** [analysis/common-techniques.md:25-33]()

### Enumeration Definition

Enumerations improve readability by replacing magic numbers with symbolic names.

**Enumeration Creation:**
1. Create enum with `ida_enum.add_enum(idx, name, flag)`
2. Add constants with `ida_enum.add_enum_member(enum_id, name, value, bmask)`
3. Apply with `idc.op_enum(ea, n, enum_id, serial)` to operands

**Sources:** [analysis/common-techniques.md:32]()

---

## Data Export and Reporting

### Function List Export

Exporting structured function data enables external processing and documentation.

**Export Workflow:**

```mermaid
graph LR
    subgraph "Data Collection"
        C1["idautils.Functions()"]
        C2["For each function ea:"]
        C3["idc.get_func_name(ea)"]
        C4["ida_funcs.get_func(ea)"]
        C5["Extract properties"]
    end
    
    subgraph "Function Properties"
        P1["start_ea, end_ea"]
        P2["flags (library, thunk, etc.)"]
        P3["frame size"]
        P4["calling convention"]
    end
    
    subgraph "Output Formats"
        O1["JSON<br/>{name: addr, ...}"]
        O2["CSV<br/>name,addr,size"]
        O3["Markdown table"]
        O4["Custom format"]
    end
    
    C1 --> C2
    C2 --> C3
    C2 --> C4
    C4 --> C5
    
    C5 --> P1
    C5 --> P2
    C5 --> P3
    C5 --> P4
    
    P1 --> O1
    P1 --> O2
    P1 --> O3
    P1 --> O4
```

**Example JSON Export Structure:**
```json
{
  "functions": [
    {
      "name": "DecryptConfig",
      "address": "0x401000",
      "size": 256,
      "type": "user",
      "callers": ["main", "InitRoutine"]
    }
  ]
}
```

**Sources:** [analysis/common-techniques.md:44-46]()

### String Dump Export

String exports preserve discovered string artifacts for external analysis.

**Export Methods:**

| Format | Implementation | Use Case |
|--------|----------------|----------|
| Plain Text | Iterate `idautils.Strings()`, write to file | Quick review, grep searching |
| CSV | Include address, length, encoding, content | Spreadsheet analysis |
| JSON | Structured with metadata | Integration with other tools |
| Annotated | Include cross-references and context | Comprehensive documentation |

**CSV Format Example:**
```csv
Address,Length,Type,Encoding,Content
0x405000,15,C,"ascii","Configuration"
0x405010,8,C,"unicode","Password"
```

**Sources:** [analysis/common-techniques.md:47]()

### Cross-Reference Export

Exporting reference relationships enables call graph visualization and static analysis.

**Graph Export Workflow:**

```mermaid
graph TB
    subgraph "Reference Extraction"
        E1["For each function:"]
        E2["idautils.XrefsFrom(func_ea)"]
        E3["Collect (caller, callee) pairs"]
    end
    
    subgraph "Graph Representation"
        G1["DOT format (Graphviz)"]
        G2["GEXF format (Gephi)"]
        G3["JSON graph"]
        G4["Custom format"]
    end
    
    subgraph "Visualization"
        V1["Static PNG/SVG<br/>(Graphviz rendering)"]
        V2["Interactive HTML<br/>(D3.js, vis.js)"]
        V3["Network analysis<br/>(NetworkX, igraph)"]
    end
    
    E1 --> E2
    E2 --> E3
    
    E3 --> G1
    E3 --> G2
    E3 --> G3
    E3 --> G4
    
    G1 --> V1
    G2 --> V3
    G3 --> V2
```

**Graphviz DOT Example:**
```dot
digraph callgraph {
  main -> DecryptConfig;
  main -> NetworkConnect;
  DecryptConfig -> RC4Init;
  NetworkConnect -> socket;
}
```

**Sources:** [analysis/common-techniques.md:48]()

### HTML Report Generation

HTML reports provide formatted, hyperlinked documentation.

**Report Components:**

| Component | Data Source | Purpose |
|-----------|-------------|---------|
| Overview | Binary metadata, statistics | Executive summary |
| Function Table | `idautils.Functions()` | Comprehensive function listing |
| String Table | `idautils.Strings()` | String inventory |
| Import Table | `ida_nalt.enum_import_names()` | External dependencies |
| Cross-References | `idautils.XrefsTo/From()` | Relationship mapping |
| Disassembly | `ida_lines.generate_disasm_line(ea, flags)` | Annotated disassembly |

**HTML Generation API:**
- `ida_lines.generate_disasm_line(ea, flags)` - Generate formatted disassembly line
- Use flags like `GENDSM_FORCE_CODE` to control output format

**Sources:** [analysis/common-techniques.md:49]()

---

## Integration with IDA-Skill Tools

The common techniques described in this document underpin the automated tools provided by IDA-Skill.

**Tool Integration Matrix:**

```mermaid
graph TB
    subgraph "Common Techniques"
        CT1["String Analysis"]
        CT2["Cross-Reference Tracing"]
        CT3["Pattern Searching"]
        CT4["Type Application"]
        CT5["Export Generation"]
    end
    
    subgraph "IDA-Skill Tools"
        T1["init_analysis.py<br/>Automated initialization"]
        T2["reai.py<br/>LLM semantic analysis"]
        T3["findcrypt.py<br/>Crypto detection"]
        T4["mkyara.py<br/>Signature generation"]
        T5["dump.py<br/>Memory export"]
        T6["export_check.py<br/>DLL analysis"]
    end
    
    CT1 --> T1
    CT2 --> T1
    CT5 --> T1
    
    CT2 --> T2
    CT4 --> T2
    
    CT3 --> T3
    
    CT3 --> T4
    CT5 --> T4
    
    CT5 --> T5
    
    CT2 --> T6
    CT5 --> T6
```

**Relationship Summary:**

- **init_analysis.py** ([see 2.1](#2.1)) - Automates string extraction, import/export enumeration, and initial report generation
- **reai.py** ([see 3.1](#3.1)) - Uses cross-reference tracing to build function call topology and applies semantic understanding
- **findcrypt.py** ([see 3.2](#3.2)) - Implements pattern searching for cryptographic constants
- **mkyara.py** ([see 3.3](#3.3)) - Generates byte pattern signatures from code ranges
- **dump.py** ([see 3.4](#3.4)) - Exports memory regions using `ida_bytes.get_bytes()`
- **export_check.py** ([see 3.5](#3.5)) - Analyzes export tables and identifies anomalies

**Sources:** [SKILL.md:106-113](), [analysis/common-techniques.md:1-50]()

---

## Batch Processing and Automation

### Script Template Structure

Efficient batch operations follow a consistent pattern:

```python
# Template structure for batch IDAPython operations
import idaapi
import idautils
import idc

def process_all_functions():
    """Example: Batch function processing"""
    for func_ea in idautils.Functions():
        func_name = idc.get_func_name(func_ea)
        # Process function
        # Apply transformations
        # Collect results

def process_with_progress(items):
    """Include progress indication for long operations"""
    total = len(items)
    for i, item in enumerate(items):
        # Process item
        if (i % 100) == 0:
            print(f"Progress: {i}/{total}")

# Execute with exec_ida.py
if __name__ == "__main__":
    idaapi.auto_wait()  # Wait for auto-analysis completion
    process_all_functions()
    print("Batch processing complete")
```

**Key Automation APIs:**
- `idaapi.auto_wait()` - Wait for IDA auto-analysis to complete
- `idaapi.process_config_line()` - Execute IDA commands programmatically
- `ida_auto.auto_is_ok()` - Check if auto-analysis finished successfully

**Sources:** [SKILL.md:69-81]()

### Error Handling and Validation

Robust scripts include validation and error handling:

```python
# Error handling patterns
def safe_decompile(func_ea):
    """Safely attempt decompilation with error handling"""
    try:
        cfunc = ida_hexrays.decompile(func_ea)
        if cfunc:
            return str(cfunc)
    except ida_hexrays.DecompilationFailure:
        return None
    return None

def validate_address(ea):
    """Verify address validity"""
    if not ida_bytes.is_loaded(ea):
        return False
    return True
```

**Sources:** [SKILL.md:92]()

---

## Performance Optimization

### Efficient Iteration Patterns

Optimize performance for large databases:

| Pattern | Inefficient | Efficient |
|---------|-------------|-----------|
| Function iteration | Multiple `idc.get_func_name()` calls | Cache results, use `ida_funcs.get_func()` |
| String access | Repeated `idc.get_strlit_contents()` | Iterate once with `idautils.Strings()` |
| Cross-reference queries | Query for each function separately | Batch collection, single iteration |
| Decompilation | Decompile unchanged functions | Cache results, check modification time |

**Caching Example:**
```python
# Cache function metadata for reuse
func_cache = {}
for func_ea in idautils.Functions():
    func_cache[func_ea] = {
        'name': idc.get_func_name(func_ea),
        'bounds': ida_funcs.get_func(func_ea),
        # ... other properties
    }
```

**Sources:** [analysis/common-techniques.md:1-50]()

---

## Quick Reference Tables

### Navigation Quick Reference

| Task | Primary API | Alternative |
|------|-------------|-------------|
| Get function at address | `ida_funcs.get_func(ea)` | N/A |
| Get function name | `idc.get_func_name(ea)` | `ida_name.get_name(ea)` |
| Find next function | `ida_funcs.get_next_func(ea)` | Iterate `idautils.Functions()` |
| Find previous function | `ida_funcs.get_prev_func(ea)` | N/A |
| Jump to address | N/A (UI operation) | Use in analysis workflow |

**Sources:** [analysis/common-techniques.md:6-14](), [SKILL.md:83-105]()

### Search Quick Reference

| What to Find | API | Example Usage |
|--------------|-----|---------------|
| String by content | `ida_search.find_text()` | Find "password" in disassembly |
| Immediate value | `ida_search.find_imm()` | Find constant 0x12345678 |
| Byte pattern | `ida_bytes.bin_search()` | Find AES S-box pattern |
| API call | `ida_search.find_text()` | Find "call CreateThread" |

**Sources:** [analysis/common-techniques.md:16-24]()

### Annotation Quick Reference

| Annotation Type | Set API | Get API |
|-----------------|---------|---------|
| Regular comment | `idc.set_cmt(ea, cmt, 0)` | `idc.get_cmt(ea, 0)` |
| Repeatable comment | `idc.set_cmt(ea, cmt, 1)` | `idc.get_cmt(ea, 1)` |
| Function comment | `idc.set_func_cmt(ea, cmt, 0)` | `idc.get_func_cmt(ea, 0)` |
| Name | `idc.set_name(ea, name)` | `idc.get_func_name(ea)` |
| Color | `idc.set_color(ea, CIC_ITEM, color)` | `idc.get_color(ea, CIC_ITEM)` |

**Sources:** [analysis/common-techniques.md:34-40]()

---

# Page: IDAPython API Reference

# IDAPython API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API.md](API.md)
- [SKILL.md](SKILL.md)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the IDAPython API used throughout the IDA-Skill toolkit. IDAPython is the Python scripting interface to IDA Pro's internal functions, enabling programmatic access to disassembly, decompilation, cross-references, and all other reverse engineering capabilities.

This page covers the API architecture, module organization, and usage patterns. For detailed documentation of specific core modules, see [Core Modules](#5.1). For an organized function index by category, see [API Function Index](#5.2).

**Sources:** [API.md:1-170](), [SKILL.md:83-136]()

---

## IDAPython Overview

IDAPython is the bridge between Python scripts and IDA Pro's C++ core engine. It provides:

- **Database Access**: Read/write to the IDB (IDA Database) file containing analysis results
- **Analysis APIs**: Control disassembly, decompilation, type inference, and cross-reference analysis
- **Manipulation APIs**: Rename functions, add comments, patch bytes, and modify structures
- **Utility Functions**: Iterate over functions, strings, instructions, and other program elements

All IDA-Skill tools ([init_analysis.py:1-200](), [exec_ida.py:1-150](), and integrated tools in [tools/]()) rely on IDAPython to interact with binaries loaded in IDA Pro.

```mermaid
graph TB
    subgraph "Tool Layer"
        InitAnalysis["init_analysis.py"]
        ExecIDA["exec_ida.py"]
        REAI["tools/reai.py"]
        FindCrypt["tools/findcrypt.py"]
        mkYARA["tools/mkyara.py"]
        Dump["tools/dump.py"]
        ExportCheck["tools/export_check.py"]
    end
    
    subgraph "IDAPython API Layer"
        HighLevel["High-Level APIs<br/>idc, idautils, ida_hexrays"]
        MidLevel["Mid-Level APIs<br/>ida_funcs, ida_bytes, ida_xref"]
        LowLevel["Core APIs<br/>ida_idaapi, ida_netnode, ida_ida"]
    end
    
    subgraph "IDA Pro Core"
        IDBDatabase[("IDB Database<br/>.i64 / .idb")]
        IDAEngine["IDA Analysis Engine<br/>idat64.exe"]
    end
    
    InitAnalysis --> HighLevel
    ExecIDA --> HighLevel
    REAI --> HighLevel
    FindCrypt --> MidLevel
    mkYARA --> MidLevel
    Dump --> MidLevel
    ExportCheck --> MidLevel
    
    HighLevel --> MidLevel
    MidLevel --> LowLevel
    
    LowLevel --> IDBDatabase
    IDBDatabase --> IDAEngine
    
    style HighLevel fill:#f9f9f9
    style MidLevel fill:#f0f0f0
    style LowLevel fill:#e8e8e8
```

**Diagram: IDAPython API Layered Architecture in IDA-Skill Context**

**Sources:** [API.md:1-170](), [SKILL.md:69-113](), Diagram 4 from high-level system architecture

---

## API Architecture

The IDAPython API is organized into three conceptual layers:

### Layer 1: Core Infrastructure (`ida_idaapi`, `ida_netnode`, `ida_ida`)

Provides fundamental types and database access:
- `ea_t`: Effective address type (64-bit or 32-bit depending on architecture)
- `BADADDR`: Invalid address constant
- `netnode`: Low-level key-value storage in IDB
- `inf_structure`: Global IDA configuration

### Layer 2: Analysis Modules (`ida_funcs`, `ida_bytes`, `ida_ua`, `ida_xref`)

Domain-specific analysis capabilities:
- Function identification and boundaries (`func_t`)
- Instruction decoding (`insn_t`, `op_t`)
- Byte-level operations (read, patch, create data)
- Cross-reference tracking (code and data references)

### Layer 3: High-Level Abstractions (`ida_hexrays`, `idc`, `idautils`)

Convenient interfaces for common tasks:
- Decompiler access (`cfunc_t`, pseudo-code AST)
- IDC-compatible wrapper functions
- Python iterators (`Functions()`, `Strings()`, `Heads()`)

**Sources:** [API.md:20-35](), [API.md:98-104](), [API.md:160-169]()

---

## Module Categories

IDAPython organizes its API into 14 functional categories:

| Category | Module Count | Primary Modules | Purpose |
|----------|--------------|-----------------|---------|
| **01_core** | 7 | `ida_idaapi`, `ida_netnode`, `ida_ida` | Database core and basic types |
| **02_disasm** | 4 | `ida_ua`, `ida_allins` | Instruction analysis and decoding |
| **03_bytes_data** | 5 | `ida_bytes`, `ida_nalt` | Byte-level operations and attributes |
| **04_names_xrefs** | 3 | `ida_name`, `ida_xref` | Symbol naming and cross-references |
| **05_functions** | 3 | `ida_funcs`, `ida_frame` | Function and stack frame analysis |
| **06_segments** | 3 | `ida_segment`, `ida_range` | Memory segment management |
| **07_types** | 2 | `ida_typeinf` | Type system (structs, enums, typedefs) |
| **08_decompiler** | 1 | `ida_hexrays` | Hex-Rays decompiler API |
| **09_debugger** | 3 | `ida_dbg`, `ida_idd` | Debugging capabilities |
| **10_ui** | 4 | `ida_kernwin`, `ida_graph` | User interface interaction |
| **11_loader** | 3 | `ida_loader`, `ida_diskio` | File loading and I/O |
| **12_analysis** | 3 | `ida_auto`, `ida_search` | Automated analysis control |
| **13_misc** | 6 | `ida_strlist`, `ida_expr` | Auxiliary utilities |
| **14_scripting** | 4 | `idc`, `idautils` | Scripting convenience layer |

**Sources:** [API.md:5-170]()

---

## Common Usage Patterns

The following diagram maps typical reverse engineering tasks to the IDAPython functions used to accomplish them, based on the quick reference provided in [SKILL.md:83-105]():

```mermaid
graph LR
    subgraph "Tasks"
        T1["Iterate all functions"]
        T2["Get function name"]
        T3["Rename symbol"]
        T4["Decompile function"]
        T5["List all strings"]
        T6["Get string content"]
        T7["Find references to address"]
        T8["Find references from address"]
        T9["Read memory bytes"]
        T10["Patch memory"]
    end
    
    subgraph "IDAPython Functions"
        F1["idautils.Functions()"]
        F2["idc.get_func_name(ea)"]
        F3["idc.set_name(ea, name)"]
        F4["ida_hexrays.decompile(ea)"]
        F5["idautils.Strings()"]
        F6["idc.get_strlit_contents(ea)"]
        F7["idautils.XrefsTo(ea)"]
        F8["idautils.XrefsFrom(ea)"]
        F9["ida_bytes.get_bytes(ea, size)"]
        F10["ida_bytes.patch_bytes(ea, data)"]
    end
    
    subgraph "Underlying Modules"
        M1["ida_funcs"]
        M2["ida_name"]
        M3["ida_hexrays"]
        M4["ida_strlist"]
        M5["ida_xref"]
        M6["ida_bytes"]
    end
    
    T1 --> F1
    T2 --> F2
    T3 --> F3
    T4 --> F4
    T5 --> F5
    T6 --> F6
    T7 --> F7
    T8 --> F8
    T9 --> F9
    T10 --> F10
    
    F1 --> M1
    F2 --> M1
    F3 --> M2
    F4 --> M3
    F5 --> M4
    F6 --> M4
    F7 --> M5
    F8 --> M5
    F9 --> M6
    F10 --> M6
```

**Diagram: Task-to-API Function Mapping**

**Sources:** [SKILL.md:83-105]()

---

## API Usage by IDA-Skill Tools

Different tools in the IDA-Skill suite leverage different API modules based on their functionality:

```mermaid
graph TB
    subgraph "Tools"
        InitAnalysis["init_analysis.py<br/>Initial Database Setup"]
        REAI["reai.py<br/>AI Semantic Analysis"]
        FindCrypt["findcrypt.py<br/>Crypto Detection"]
        mkYARA["mkyara.py<br/>Signature Generation"]
        Dump["dump.py<br/>Memory Export"]
        ExportCheck["export_check.py<br/>Export Analysis"]
    end
    
    subgraph "API Modules Used"
        idautils["idautils<br/>Functions(), Strings()"]
        idc["idc<br/>get_func_name(), get_inf_attr()"]
        ida_hexrays["ida_hexrays<br/>decompile()"]
        ida_funcs["ida_funcs<br/>get_func()"]
        ida_bytes["ida_bytes<br/>get_bytes()"]
        ida_segment["ida_segment<br/>get_first_seg()"]
        ida_xref["ida_xref<br/>XrefsTo()"]
        ida_name["ida_name<br/>set_name()"]
        ida_nalt["ida_nalt<br/>get_import_module_qty()"]
        ida_entry["ida_entry<br/>get_entry_ordinal()"]
        ida_search["ida_search<br/>find_binary()"]
    end
    
    InitAnalysis --> idautils
    InitAnalysis --> idc
    InitAnalysis --> ida_entry
    InitAnalysis --> ida_nalt
    InitAnalysis --> ida_hexrays
    
    REAI --> ida_hexrays
    REAI --> ida_funcs
    REAI --> ida_xref
    REAI --> ida_name
    REAI --> idautils
    
    FindCrypt --> ida_search
    FindCrypt --> ida_segment
    FindCrypt --> ida_bytes
    
    mkYARA --> ida_bytes
    mkYARA --> ida_funcs
    mkYARA --> ida_segment
    
    Dump --> ida_bytes
    Dump --> ida_segment
    Dump --> ida_funcs
    
    ExportCheck --> ida_entry
    ExportCheck --> ida_funcs
    ExportCheck --> idautils
    
    style InitAnalysis fill:#f9f9f9
    style REAI fill:#f9f9f9
    style FindCrypt fill:#f9f9f9
    style mkYARA fill:#f9f9f9
    style Dump fill:#f9f9f9
    style ExportCheck fill:#f9f9f9
```

**Diagram: API Module Usage by IDA-Skill Tools**

**Sources:** [tools/reai.py:1-500](), [tools/findcrypt.py:1-200](), [tools/mkyara.py:1-150](), [tools/dump.py:1-150](), [tools/export_check.py:1-150](), [tools/init_analysis.py:1-200]()

---

## Module Dependencies

The IDAPython modules have internal dependencies forming a hierarchical structure:

```mermaid
graph TB
    subgraph "High-Level Layer"
        ida_hexrays["ida_hexrays"]
        idautils["idautils"]
        idc["idc"]
    end
    
    subgraph "Mid-Level Layer"
        ida_funcs["ida_funcs"]
        ida_bytes["ida_bytes"]
        ida_xref["ida_xref"]
        ida_name["ida_name"]
        ida_strlist["ida_strlist"]
        ida_segment["ida_segment"]
        ida_typeinf["ida_typeinf"]
    end
    
    subgraph "Low-Level Layer"
        ida_ua["ida_ua"]
        ida_nalt["ida_nalt"]
        ida_entry["ida_entry"]
    end
    
    subgraph "Core Layer"
        ida_idaapi["ida_idaapi"]
        ida_netnode["ida_netnode"]
        ida_ida["ida_ida"]
        ida_pro["ida_pro"]
    end
    
    ida_hexrays --> ida_funcs
    ida_hexrays --> ida_typeinf
    idautils --> ida_funcs
    idautils --> ida_bytes
    idautils --> ida_segment
    idc --> ida_funcs
    idc --> ida_bytes
    
    ida_funcs --> ida_ua
    ida_funcs --> ida_name
    ida_bytes --> ida_nalt
    ida_bytes --> ida_netnode
    ida_segment --> ida_bytes
    ida_typeinf --> ida_idaapi
    
    ida_ua --> ida_idaapi
    ida_nalt --> ida_netnode
    ida_entry --> ida_netnode
    
    ida_netnode --> ida_idaapi
    ida_ida --> ida_idaapi
    ida_idaapi --> ida_pro
```

**Diagram: IDAPython Module Dependency Graph**

**Sources:** [API.md:22-104]()

---

## Key Concepts

### Effective Address (`ea_t`)

The fundamental address type in IDA, defined in `ida_idaapi`. All addresses in the analyzed binary are represented as `ea_t` values. The special constant `BADADDR` (typically `0xFFFFFFFFFFFFFFFF`) indicates an invalid address.

```python
ea = idc.get_inf_attr(idc.INF_START_EA)  # Get entry point
if ea != ida_idaapi.BADADDR:
    print(f"Entry point: {hex(ea)}")
```

### Netnode Storage (`ida_netnode`)

The IDB database uses a netnode system for persistent storage. Each netnode is a key-value store that can hold:
- **altval**: Alternative values (numeric data indexed by ea_t)
- **supval**: Supplementary values (binary data indexed by ea_t)
- **charval**: Character values (strings indexed by keys)
- **hashval**: Hash values (arbitrary key-value pairs)

This storage mechanism underpins all database operations.

### Structure Types

Key structures used throughout the API:

| Structure | Module | Purpose |
|-----------|--------|---------|
| `func_t` | `ida_funcs` | Function boundaries, attributes, and frame pointer |
| `insn_t` | `ida_ua` | Decoded instruction with operands |
| `op_t` | `ida_ua` | Instruction operand (register, immediate, memory) |
| `segment_t` | `ida_segment` | Memory segment with base, size, and permissions |
| `xref` | `ida_xref` | Cross-reference with source, target, and type |
| `cfunc_t` | `ida_hexrays` | Decompiled function with pseudo-code AST |
| `tinfo_t` | `ida_typeinf` | Type information (structure, function signature) |

**Sources:** [API.md:28-30](), [API.md:42-77](), [API.md:94-96](), [API.md:98-104]()

---

## Quick Reference by Use Case

### Function Analysis

| Task | API Call | Module |
|------|----------|--------|
| Iterate all functions | `idautils.Functions()` | idautils |
| Get function at address | `ida_funcs.get_func(ea)` | ida_funcs |
| Get function name | `idc.get_func_name(ea)` | idc |
| Get function bounds | `func.start_ea`, `func.end_ea` | ida_funcs |
| Decompile function | `ida_hexrays.decompile(ea)` | ida_hexrays |
| Rename function | `idc.set_name(ea, "new_name")` | idc |

### Cross-Reference Analysis

| Task | API Call | Module |
|------|----------|--------|
| Find who calls this | `idautils.XrefsTo(ea)` | idautils |
| Find what this calls | `idautils.XrefsFrom(ea)` | idautils |
| Get xref type | `xref.type` (e.g., `fl_CN` for call) | ida_xref |

### String Operations

| Task | API Call | Module |
|------|----------|--------|
| Iterate all strings | `idautils.Strings()` | idautils |
| Get string at address | `idc.get_strlit_contents(ea)` | idc |
| Get string type | `ida_nalt.get_str_type(ea)` | ida_nalt |

### Byte Operations

| Task | API Call | Module |
|------|----------|--------|
| Read bytes | `ida_bytes.get_bytes(ea, size)` | ida_bytes |
| Write/patch bytes | `ida_bytes.patch_bytes(ea, data)` | ida_bytes |
| Get byte value | `ida_bytes.get_byte(ea)` | ida_bytes |
| Get data type | `ida_bytes.get_flags(ea)` | ida_bytes |

### Segment Operations

| Task | API Call | Module |
|------|----------|--------|
| Get first segment | `ida_segment.get_first_seg()` | ida_segment |
| Get next segment | `ida_segment.get_next_seg(ea)` | ida_segment |
| Get segment by address | `ida_segment.getseg(ea)` | ida_segment |
| Iterate segment addresses | `idautils.Heads(seg.start_ea, seg.end_ea)` | idautils |

### Import/Export Analysis

| Task | API Call | Module |
|------|----------|--------|
| Get import count | `ida_nalt.get_import_module_qty()` | ida_nalt |
| Get import name | `ida_nalt.get_import_module_name(idx)` | ida_nalt |
| Get entry point count | `ida_entry.get_entry_qty()` | ida_entry |
| Get entry point | `ida_entry.get_entry(ordinal)` | ida_entry |

**Sources:** [SKILL.md:83-105](), [API.md:1-170]()

---

## API Documentation Structure

The complete IDAPython API documentation is organized in the `docs/` directory:

```
docs/
├── 01_core/          # Core infrastructure (ida_idaapi, ida_netnode, etc.)
├── 02_disasm/        # Disassembly engine (ida_ua, ida_allins)
├── 03_bytes_data/    # Byte operations (ida_bytes, ida_nalt)
├── 04_names_xrefs/   # Names and cross-references (ida_name, ida_xref)
├── 05_functions/     # Function analysis (ida_funcs, ida_frame)
├── 06_segments/      # Segment management (ida_segment)
├── 07_types/         # Type system (ida_typeinf)
├── 08_decompiler/    # Hex-Rays decompiler (ida_hexrays)
├── 09_debugger/      # Debugging APIs (ida_dbg)
├── 10_ui/            # User interface (ida_kernwin)
├── 11_loader/        # File loading (ida_loader)
├── 12_analysis/      # Auto-analysis (ida_auto, ida_search)
├── 13_misc/          # Miscellaneous (ida_strlist, ida_expr)
└── 14_scripting/     # Scripting layer (idc, idautils)
```

Each module has detailed documentation including:
- Function signatures and parameters
- Return value descriptions
- Usage examples
- Common patterns and best practices

For detailed module documentation, see:
- [Core Modules](#5.1) - Essential infrastructure modules
- [API Function Index](#5.2) - Searchable function reference organized by category

**Sources:** [API.md:1-170](), [docs/]()

---

## Integration with IDA-Skill Workflow

The typical IDA-Skill analysis workflow leverages IDAPython in these stages:

1. **Initialization** ([init_analysis.py]()): 
   - Uses `ida_nalt` for imports, `ida_entry` for exports, `idautils.Strings()` for strings
   - Uses `ida_hexrays.decompile()` for entry point pseudo-code

2. **Custom Analysis** ([exec_ida.py]()):
   - Executes arbitrary IDAPython code against the IDB
   - Provides full API access for custom queries

3. **Tool-Specific Operations**:
   - **REAI**: Uses `ida_hexrays` for decompilation, `ida_xref` for call graphs, `ida_name` for renaming
   - **FindCrypt**: Uses `ida_search` for pattern matching, `ida_bytes` for constant extraction
   - **mkYARA**: Uses `ida_bytes` for byte extraction, `ida_funcs` for function boundaries
   - **Dump**: Uses `ida_bytes` for memory dumps, `ida_segment` for segment iteration
   - **Export Check**: Uses `ida_entry` for export enumeration, `ida_funcs` for size analysis

All tools operate on the same IDB database through the unified IDAPython API, ensuring consistent analysis results.

**Sources:** [SKILL.md:12-113](), [tools/init_analysis.py:1-200](), [tools/exec_ida.py:1-150]()

---

# Page: Core Modules

# Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/01_core/ida_ida.md](docs/01_core/ida_ida.md)
- [docs/01_core/ida_idaapi.md](docs/01_core/ida_idaapi.md)
- [docs/01_core/ida_netnode.md](docs/01_core/ida_netnode.md)
- [docs/01_core/ida_registry.md](docs/01_core/ida_registry.md)

</details>



## Purpose and Scope

This document covers the four foundational IDAPython modules that provide the lowest-level public interface to IDA Pro's database and configuration system. These core modules are the building blocks upon which all higher-level IDAPython APIs are constructed.

The core modules documented here are:
- `ida_ida` - Program-specific information and the `inf` structure
- `ida_idaapi` - Base types, constants, and plugin infrastructure
- `ida_netnode` - Low-level database storage using netnode abstraction
- `ida_registry` - Persistent configuration storage

For documentation of higher-level analysis APIs that build on these modules, see [API Function Index](#5.2). For practical usage examples in IDA-Skill tools, see [Integrated Analysis Tools](#3).

Sources: [docs/01_core/ida_ida.md:1-737](), [docs/01_core/ida_idaapi.md:1-85](), [docs/01_core/ida_netnode.md:1-49](), [docs/01_core/ida_registry.md:1-41]()

---

## Architecture Overview

The core modules form a layered architecture where `ida_idaapi` provides fundamental types, `ida_netnode` handles database storage, `ida_registry` manages persistent settings, and `ida_ida` exposes program-specific metadata through the `inf` structure.

```mermaid
graph TB
    subgraph "Higher-Level APIs"
        ida_funcs["ida_funcs"]
        ida_bytes["ida_bytes"]
        ida_hexrays["ida_hexrays"]
    end
    
    subgraph "Core Modules Layer"
        ida_ida["ida_ida<br/>Program Info & inf structure"]
        ida_idaapi["ida_idaapi<br/>Base Types & Constants"]
        ida_netnode["ida_netnode<br/>Database Storage (BTree)"]
        ida_registry["ida_registry<br/>Configuration Persistence"]
    end
    
    subgraph "Storage Layer"
        IDB["IDA Database (.i64/.idb)<br/>Stored in netnodes"]
        Registry["Registry Storage<br/>ida.reg (Unix) / Windows Registry"]
    end
    
    ida_funcs --> ida_ida
    ida_funcs --> ida_idaapi
    ida_bytes --> ida_ida
    ida_bytes --> ida_netnode
    ida_hexrays --> ida_ida
    
    ida_ida --> ida_idaapi
    ida_ida --> ida_netnode
    ida_netnode --> ida_idaapi
    ida_registry --> ida_idaapi
    
    ida_netnode --> IDB
    ida_registry --> Registry
    ida_ida -.->|"reads inf structure from"| IDB
```

Sources: [docs/01_core/ida_ida.md:1-10](), [docs/01_core/ida_idaapi.md:1-85](), [docs/01_core/ida_netnode.md:1-20](), [docs/01_core/ida_registry.md:1-7]()

---

## Module: ida_idaapi

### Overview

The `ida_idaapi` module provides fundamental types, constants, and infrastructure used throughout the IDAPython API. It defines address types (`ea_t`), invalid address constants (`BADADDR`), and the base classes for plugins.

Sources: [docs/01_core/ida_idaapi.md:1-3]()

### Key Constants and Types

| Constant/Type | Purpose | Example Value |
|---------------|---------|---------------|
| `BADADDR` | Invalid address marker | Platform-dependent (32/64-bit) |
| `BADADDR32` | 32-bit invalid address | 0xFFFFFFFF |
| `BADADDR64` | 64-bit invalid address | 0xFFFFFFFFFFFFFFFF |
| `BADSEL` | Invalid selector value | Used for segment selectors |
| `ea_t` | Effective address type | Alias for 32-bit or 64-bit integer |

Sources: [docs/01_core/ida_idaapi.md:5-10]()

### Plugin Infrastructure

```mermaid
classDiagram
    class plugin_t {
        +int flags
        +int init()
        +void term()
        +bool run(int arg)
    }
    
    class plugmod_t {
        +bool run(int arg)
    }
    
    class pyidc_opaque_object_t {
        <<base>>
    }
    
    class py_clinked_object_t {
        <<base>>
    }
    
    plugin_t --|> pyidc_opaque_object_t
    plugmod_t --|> pyidc_opaque_object_t
    py_clinked_object_t --|> pyidc_opaque_object_t
```

The `plugin_t` class is the base for single-instance plugins, while `plugmod_t` supports multi-instance plugins (invoked with `PLUGIN_MULTI` flag).

Sources: [docs/01_core/ida_idaapi.md:42-48]()

### Notification System

The `notify_when()` function registers callbacks for database lifecycle events:

| Constant | Event | Callback Signature |
|----------|-------|-------------------|
| `NW_OPENIDB` | Database opened | `def callback(nw_code, is_old_database)` |
| `NW_CLOSEIDB` | Database closed | `def callback(nw_code)` |
| `NW_INITIDA` | IDA starts | `def callback(nw_code)` |
| `NW_TERMIDA` | IDA terminates | `def callback(nw_code)` |
| `NW_REMOVE` | Uninstall callback | Used with other flags |

Sources: [docs/01_core/ida_idaapi.md:34-38](), [docs/01_core/ida_idaapi.md:73]()

### Utility Functions

Key utility functions for script execution and data conversion:

- `require(modulename, package=None)` - Load or reload a module [docs/01_core/ida_idaapi.md:57]()
- `as_uint32(v)` / `as_int32(v)` - Convert numbers to 32-bit signed/unsigned [docs/01_core/ida_idaapi.md:61-62]()
- `as_signed(v, nbits=32)` - Convert to signed with arbitrary bit width [docs/01_core/ida_idaapi.md:63]()
- `IDAPython_ExecScript(path, g, print_error=True)` - Execute IDAPython script [docs/01_core/ida_idaapi.md:69]()
- `set_script_timeout(timeout)` / `disable_script_timeout()` - Control script execution timeout [docs/01_core/ida_idaapi.md:75-76]()

Sources: [docs/01_core/ida_idaapi.md:56-77]()

---

## Module: ida_netnode

### Overview

The `ida_netnode` module provides the lowest-level public interface to IDA's database using a BTree-based storage system. Netnodes are the fundamental storage units in IDA databases, with each netnode having a unique 32-bit (or 64-bit for ida64) identifier.

Sources: [docs/01_core/ida_netnode.md:1-7]()

### Netnode Architecture

```mermaid
graph TB
    subgraph "Netnode Abstraction"
        NN["netnode<br/>(nodeidx_t ID)"]
        
        subgraph "Value Storage"
            Val["Value (vtag)<br/>Single scalar value"]
        end
        
        subgraph "Array Storage"
            AltArr["Altvals Array (atag)<br/>32-bit indexed, stores integers"]
            SupArr["Supvals Array (stag)<br/>32-bit indexed, stores binary data"]
            HashArr["Hashvals Array (htag)<br/>String indexed, stores binary data"]
            CharArr["Charvals Array<br/>8-bit character values"]
        end
        
        Name["Name (ntag)<br/>String identifier"]
        Links["Links (ltag)<br/>Connections to other netnodes"]
    end
    
    subgraph "Physical Storage"
        BTree["BTree Storage<br/>On-disk database"]
    end
    
    NN --> Val
    NN --> AltArr
    NN --> SupArr
    NN --> HashArr
    NN --> CharArr
    NN --> Name
    NN --> Links
    
    Val --> BTree
    AltArr --> BTree
    SupArr --> BTree
    HashArr --> BTree
    CharArr --> BTree
    Name --> BTree
    Links --> BTree
```

Each netnode initially contains no information and consumes no disk space. As attributes are added, the netnode grows dynamically. Netnodes are typically mapped to program addresses but can also exist independently for storing metadata.

Sources: [docs/01_core/ida_netnode.md:7-20]()

### Key Constants

| Constant | Value/Purpose | Description |
|----------|---------------|-------------|
| `BADNODE` | Bad netnode reference | Indicates invalid netnode ID |
| `MAXNAMESIZE` | Legacy constant | Maximum netnode name (deprecated) |
| `MAX_NODENAME_SIZE` | 32KB - 1 bytes | Current maximum name length |
| `MAXSPECSIZE` | Platform-dependent | Maximum supval element size |
| `atag` | Character 'A' | Tag for altvals array |
| `stag` | Character 'S' | Tag for supvals array |
| `htag` | Character 'H' | Tag for hashvals array |
| `vtag` | Character 'v' | Tag for netnode value |
| `ntag` | Character 'n' | Tag for netnode name |
| `ltag` | Character 'l' | Tag for netnode links |

Sources: [docs/01_core/ida_netnode.md:21-42]()

### Array Behavior

Default initialization state for netnode arrays:

| Array Type | Initial State | Use Case |
|------------|---------------|----------|
| `altvals` | All zeroes | Integer-indexed scalars |
| `charvals` | All zeroes | Byte-indexed small values |
| `supvals` | All undefined | Integer-indexed binary data |
| `hashvals` | All undefined | String-indexed binary data |

For storing objects larger than `MAXSPECSIZE`, use blob functions (`setblob`/`getblob`) which handle chunking automatically.

Sources: [docs/01_core/ida_netnode.md:10-15]()

### Core Functions

The `netnode` class provides the primary interface:

```python
netnode()                  # Create/access netnode
exist(n: netnode) -> bool  # Check if netnode exists
```

The module exposes 256 possible array tags (8-bit values), though only a few are standardized. Custom tags can be used for specialized storage needs.

Sources: [docs/01_core/ida_netnode.md:43-49]()

---

## Module: ida_ida

### Overview

The `ida_ida` module contains the `inf` structure (also called `idainfo`) which stores all program-specific information for the disassembled binary. This structure is persisted in the database and initially populated from `ida.cfg` configuration.

Sources: [docs/01_core/ida_ida.md:1-11]()

### The inf Structure

The `inf` structure is the central configuration object, containing:

- File type and target architecture information
- Analysis settings (autoanalysis flags)
- Display preferences (formatting, comments)
- Compiler/ABI information
- Address ranges and entry points
- Database metadata

```mermaid
graph LR
    subgraph "inf Structure Categories"
        BasicInfo["Basic Info<br/>version, procname, filetype"]
        Analysis["Analysis Settings<br/>af, af2 flags"]
        Display["Display Settings<br/>outflags, cmtflg"]
        Architecture["Architecture<br/>lflags, abibits"]
        Compiler["Compiler Info<br/>cc_id, cc_cm, datatypes"]
        Ranges["Address Ranges<br/>min_ea, max_ea, baseaddr"]
        Metadata["Database Metadata<br/>ctime, md5, sha256"]
    end
```

Sources: [docs/01_core/ida_ida.md:3-10](), [docs/01_core/ida_ida.md:360-366]()

### File Type Constants

File format identification constants (partial list):

| Constant | Format | Description |
|----------|--------|-------------|
| `f_PE` | PE | Portable Executable (Windows) |
| `f_ELF` | ELF | Executable and Linkable Format (Linux) |
| `f_MACHO` | Mach-O | Mac OS X executable |
| `f_BIN` | Binary | Raw binary file |
| `f_COFF` | COFF | Common Object File Format |
| `f_EXE_old` | DOS EXE | MS-DOS executable |
| `f_DRV` | Driver | MS-DOS driver |
| `f_LOADER` | Custom | Loaded via custom loader DLL |

Sources: [docs/01_core/ida_ida.md:14-43]()

### Analysis Flags (AF_*)

The `af` field contains autoanalysis control flags:

| Flag Category | Key Flags | Purpose |
|---------------|-----------|---------|
| **Flow Analysis** | `AF_CODE`, `AF_JUMPTBL` | Trace execution, create jump tables |
| **Function Creation** | `AF_PROC`, `AF_FTAIL`, `AF_PROCPTR` | Detect function boundaries |
| **Stack Analysis** | `AF_LVAR`, `AF_STKARG`, `AF_TRACE` | Stack variables and arguments |
| **Cross-References** | `AF_USED`, `AF_DREFOFF` | Create and analyze xrefs |
| **FLIRT Signatures** | `AF_FLIRT`, `AF_SIGMLT`, `AF_HFLIRT` | Library function recognition |
| **String Detection** | `AF_STRLIT`, `AF_CHKUNI` | String literal identification |

Sources: [docs/01_core/ida_ida.md:75-105]()

### Platform Flags (LFLG_*)

The `lflags` field contains platform-specific flags:

| Flag | Description |
|------|-------------|
| `LFLG_PC_FLAT` | 32-bit program (or higher) |
| `LFLG_64BIT` | 64-bit program |
| `LFLG_IS_DLL` | Dynamic library |
| `LFLG_MSF` | MSB-first byte order (big-endian) |
| `LFLG_KERNMODE` | Kernel mode binary |
| `LFLG_ILP32` | 64-bit instructions, 32-bit pointers |

Sources: [docs/01_core/ida_ida.md:59-72]()

### INF Tag Access Pattern

```mermaid
sequenceDiagram
    participant Script as "IDAPython Script"
    participant API as "inf_get/inf_set Functions"
    participant Struct as "idainfo Structure"
    participant DB as "IDA Database"
    
    Script->>API: inf_get_min_ea()
    API->>Struct: Read INF_MIN_EA
    Struct->>DB: Load from netnode
    DB-->>Struct: Return value
    Struct-->>API: Return ea_t
    API-->>Script: Return address
    
    Script->>API: inf_set_min_ea(new_addr)
    API->>Struct: Write INF_MIN_EA
    Struct->>DB: Store to netnode
    DB-->>Struct: Confirm
    Struct-->>API: Return bool (success)
    API-->>Script: Return True/False
```

The `inf` structure fields are accessed through tag-based getters/setters. Over 275 tag constants (e.g., `INF_VERSION`, `INF_PROCNAME`, `INF_MIN_EA`) identify specific fields.

Sources: [docs/01_core/ida_ida.md:175-275](), [docs/01_core/ida_ida.md:367-737]()

### Common inf Functions

| Function Pattern | Example | Purpose |
|------------------|---------|---------|
| `inf_get_*()` | `inf_get_min_ea()` | Retrieve field value |
| `inf_set_*()` | `inf_set_min_ea(addr)` | Modify field value |
| `inf_is_*()` | `inf_is_64bit()` | Boolean check |
| Boolean shortcuts | `inf_is_auto_enabled()` | Check analysis flags |
| Bitness queries | `inf_get_app_bitness()` | Get 16/32/64 bit size |

Example usage patterns:

```python
# Query program characteristics
if inf_is_64bit():
    print("64-bit binary")
if inf_is_dll():
    print("Dynamic library")

# Get address ranges
min_addr = inf_get_min_ea()
max_addr = inf_get_max_ea()

# Get processor name
proc_name = inf_get_procname()  # e.g., "metapc" for x86/x64
```

Sources: [docs/01_core/ida_ida.md:372-737]()

### Compiler and ABI Information

The `inf` structure includes detailed compiler/ABI settings:

| Field Access | Purpose |
|--------------|---------|
| `inf_get_cc_id()` | Compiler identifier (`comp_t`) |
| `inf_get_cc_cm()` | Calling convention memory model |
| `inf_get_cc_size_i()` | Size of `int` type |
| `inf_get_cc_size_b()` | Size of `bool` type |
| `inf_get_cc_size_l()` | Size of `long` type |
| `inf_get_cc_size_ll()` | Size of `long long` type |
| `inf_get_abibits()` | ABI-specific flags |

ABI flag bits include alignment rules, stack argument handling, floating-point conventions, and structure packing behavior.

Sources: [docs/01_core/ida_ida.md:165-175](), [docs/01_core/ida_ida.md:687-714]()

---

## Module: ida_registry

### Overview

The `ida_registry` module provides persistent storage for IDA's global configuration that must survive across sessions. On Windows, it uses the Windows Registry; on Unix systems, it uses a file (typically `~/.idapro/ida.reg`).

Sources: [docs/01_core/ida_registry.md:1-7]()

### Registry Organization

```mermaid
graph TB
    subgraph "Registry Hierarchy"
        Root["ROOT_KEY_NAME<br/>(IDA Settings Root)"]
        
        subgraph "Subkeys"
            UI["User Interface Settings"]
            Recent["Recent Files"]
            Plugins["Plugin Configuration"]
            Paths["Search Paths"]
            Custom["Custom Application Data"]
        end
        
        subgraph "Value Types"
            Strings["reg_sz (UTF-8 strings)"]
            Binary["reg_binary (binary data)"]
            Ints["reg_dword (32-bit numbers)"]
        end
    end
    
    Root --> UI
    Root --> Recent
    Root --> Plugins
    Root --> Paths
    Root --> Custom
    
    UI --> Strings
    Recent --> Strings
    Plugins --> Binary
    Paths --> Strings
    Custom --> Binary
    Custom --> Ints
```

Sources: [docs/01_core/ida_registry.md:9-17]()

### Registry Data Types

| Type | Constant | Python Type | Use Case |
|------|----------|-------------|----------|
| String | `reg_sz` | `str` (UTF-8) | Text configuration |
| Binary | `reg_binary` | `bytes` | Serialized objects |
| Integer | `reg_dword` | `int` (32-bit) | Numeric settings |
| Unknown | `reg_unknown` | N/A | Type not determined |

Sources: [docs/01_core/ida_registry.md:14-17]()

### Read Operations

| Function | Return Type | Purpose |
|----------|-------------|---------|
| `reg_read_string(name, subkey, _def)` | `str` | Read UTF-8 string value |
| `reg_read_binary(name, subkey)` | `bytes` | Read binary data |
| `reg_read_int(name, defval, subkey)` | `int` | Read integer value |
| `reg_read_bool(name, defval, subkey)` | `bool` | Read boolean value |
| `reg_data_type(name, subkey)` | `regval_type_t` | Query value type |
| `reg_read_strlist(subkey)` | `List[str]` | Read list of strings |

Sources: [docs/01_core/ida_registry.md:19-36]()

### Write Operations

| Function | Purpose |
|----------|---------|
| `reg_write_string(name, utf8, subkey)` | Write UTF-8 string |
| `reg_write_binary(name, py_bytes, subkey)` | Write binary data |
| `reg_write_int(name, value, subkey)` | Write integer |
| `reg_write_bool(name, value, subkey)` | Write boolean |
| `reg_write_strlist(items, subkey)` | Write string list |
| `reg_update_strlist(subkey, add, maxrecs, rem, ignorecase)` | Update string list |
| `reg_update_filestrlist(subkey, add, maxrecs, rem)` | Update file path list |

The `reg_update_strlist()` function can add items, remove items, and trim lists to a maximum size in a single operation.

Sources: [docs/01_core/ida_registry.md:33-40]()

### Key Management

| Function | Purpose |
|----------|---------|
| `reg_exists(name, subkey)` | Check if value exists |
| `reg_subkey_exists(name)` | Check if subkey exists |
| `reg_delete(name, subkey)` | Delete single value |
| `reg_delete_subkey(name)` | Delete entire key |
| `reg_delete_tree(name)` | Delete key and all descendants |
| `reg_subkey_subkeys(name)` | List all child subkeys |
| `reg_subkey_values(name)` | List all values in subkey |

Sources: [docs/01_core/ida_registry.md:25-32]()

### Usage Example

Typical registry access patterns:

```python
# Read with default value
recent_file = reg_read_string("RecentFile1", "RecentFiles", "")

# Write configuration
reg_write_bool("AutoAnalysis", True, "Options")
reg_write_int("MaxStringLength", 512, "Strings")

# Manage recent file list (max 10 entries)
reg_update_filestrlist("RecentFiles", 
                       add="C:/samples/malware.exe",
                       maxrecs=10,
                       rem=None)

# Query available keys
subkeys = reg_subkey_subkeys("Plugins")
values = reg_subkey_values("Plugins/MyPlugin")
```

Sources: [docs/01_core/ida_registry.md:19-41]()

---

## Cross-Module Relationships

### Address Type Flow

```mermaid
graph LR
    idaapi_eat["ida_idaapi.ea_t<br/>(address type)"]
    
    ida_funcs["Higher APIs<br/>(ida_funcs, ida_bytes)"]
    
    inf_addrs["ida_ida.inf fields<br/>min_ea, max_ea, start_ea"]
    
    netnode_map["ida_netnode<br/>ea2node mapping"]
    
    storage["Database Storage<br/>nodeidx_t keys"]
    
    idaapi_eat --> ida_funcs
    idaapi_eat --> inf_addrs
    idaapi_eat --> netnode_map
    netnode_map --> storage
    
    badaddr["ida_idaapi.BADADDR<br/>(invalid address)"]
    badaddr -.-> ida_funcs
    badaddr -.-> inf_addrs
```

The `ea_t` type from `ida_idaapi` is the fundamental address type used throughout IDA. The `inf` structure stores address ranges, and netnodes map addresses to storage locations.

Sources: [docs/01_core/ida_idaapi.md:10](), [docs/01_core/ida_ida.md:526-533](), [docs/01_core/ida_netnode.md:7]()

### Configuration Storage Hierarchy

| Storage Level | Module | Scope | Persistence |
|---------------|--------|-------|-------------|
| **Global Settings** | `ida_registry` | All databases | Cross-session |
| **Program Metadata** | `ida_ida` (inf) | Current database | Per-database |
| **Analysis Data** | `ida_netnode` | Per-netnode | Per-database |

- `ida_registry`: User preferences, recent files, plugin settings (persistent across IDA sessions)
- `ida_ida`: Binary-specific configuration (file type, processor, analysis flags)
- `ida_netnode`: Granular analysis data (comments, names, types, xrefs)

Sources: [docs/01_core/ida_registry.md:5-7](), [docs/01_core/ida_ida.md:5-10](), [docs/01_core/ida_netnode.md:7-10]()

### Database Context Functions

```mermaid
sequenceDiagram
    participant Script
    participant ida_ida
    participant DBContext as "Database Context"
    participant IDB as "IDA Database"
    
    Script->>ida_ida: get_dbctx_qty()
    ida_ida->>DBContext: Query context count
    DBContext-->>ida_ida: Return count
    ida_ida-->>Script: size_t
    
    Script->>ida_ida: get_dbctx_id()
    ida_ida->>DBContext: Get current context
    DBContext-->>ida_ida: Current ID
    ida_ida-->>Script: ssize_t
    
    Script->>ida_ida: switch_dbctx(idx)
    ida_ida->>DBContext: Switch to index
    DBContext->>IDB: Change active DB
    IDB-->>DBContext: Confirm
    DBContext-->>ida_ida: dbctx_t*
    ida_ida-->>Script: Context pointer
```

Functions for managing multiple database contexts:

- `get_dbctx_id()` - Get current database context ID
- `get_dbctx_qty()` - Get number of open database contexts
- `switch_dbctx(idx)` - Switch to different database context
- `is_database_busy()` - Check if database is in critical operation

Sources: [docs/01_core/ida_ida.md:731-734]()

---

## Key Data Structures

### The idainfo Class

The `idainfo` class encapsulates the `inf` structure with accessor methods:

```python
# Example structure access patterns
info = idainfo()

# Query flags
if info.is_64bit():
    print("64-bit binary")
    
# Get configuration
proc = info.get_procname()
min_ea = info.get_min_ea()
max_ea = info.get_max_ea()

# Modify settings (use with caution)
info.set_auto_enabled(True)
info.set_mark_code(True)
```

The class provides convenience methods that wrap the `inf_get_*/inf_set_*` function families.

Sources: [docs/01_core/ida_ida.md:360-366]()

### The netnode Class

The `netnode` class provides methods for database storage:

```python
# Create or access netnode
node = netnode("my_custom_data")  # Named netnode
node = netnode(ea)                # Address-based netnode

# Store/retrieve altvals (integer-indexed integers)
node.altset(0, 12345)
value = node.altval(0)

# Store/retrieve supvals (integer-indexed binary data)
node.supset(0, b"binary data")
data = node.supval(0)

# Store/retrieve hashvals (string-indexed binary data)
node.hashset("key", b"value")
data = node.hashval("key")

# Check existence
if node.exist():
    print("Netnode exists")
```

Sources: [docs/01_core/ida_netnode.md:43-49]()

### Compiler Info Structure

The `compiler_info_t` class stores compiler and ABI details:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `comp_t` | Compiler ID (MSVC, GCC, etc.) |
| `cm` | `cm_t` | Memory model |
| `size_i` | `uchar` | sizeof(int) |
| `size_b` | `uchar` | sizeof(bool) |
| `size_e` | `uchar` | sizeof(enum) |
| `size_s` | `uchar` | sizeof(short) |
| `size_l` | `uchar` | sizeof(long) |
| `size_ll` | `uchar` | sizeof(long long) |
| `size_ldbl` | `uchar` | sizeof(long double) |
| `defalign` | `uchar` | Default alignment |

Accessed via `inf_get_cc(out: compiler_info_t)` and `inf_set_cc(v: compiler_info_t)`.

Sources: [docs/01_core/ida_ida.md:362](), [docs/01_core/ida_ida.md:713-714]()

---

## Best Practices

### Using Core Modules in Analysis Tools

1. **Always check BADADDR**: When working with addresses, compare against `BADADDR` to detect invalid values
   ```python
   ea = get_some_address()
   if ea != BADADDR:
       process_address(ea)
   ```

2. **Use inf getters, not direct structure access**: The tagged access pattern ensures proper netnode synchronization
   ```python
   # Correct
   min_ea = inf_get_min_ea()
   
   # Avoid direct access
   # min_ea = inf.min_ea  # May not synchronize with database
   ```

3. **Batch registry updates**: Use `reg_update_strlist()` for multiple changes to avoid repeated I/O
   ```python
   # Efficient: single operation
   reg_update_strlist("RecentFiles", 
                      add="new_file.exe", 
                      maxrecs=10)
   ```

4. **Prefer named netnodes for plugin data**: Use string names rather than numeric IDs for custom storage
   ```python
   # Plugin-specific storage
   plugin_node = netnode("MyPlugin_Config")
   plugin_node.hashset("setting1", b"value1")
   ```

5. **Check database busy state**: Before critical operations, verify database availability
   ```python
   if not is_database_busy():
       perform_database_operation()
   ```

Sources: [docs/01_core/ida_idaapi.md:5-8](), [docs/01_core/ida_ida.md:367-737](), [docs/01_core/ida_registry.md:34](), [docs/01_core/ida_netnode.md:43-49]()

### Database Validation

The `validate_idb()` function checks database integrity:

```python
# Validate with default settings
errors = validate_idb()

# Validate with auto-repair
errors = validate_idb(VLD_AUTO_REPAIR)

# Silent validation with user repair prompt
errors = validate_idb(VLD_DIALOG | VLD_SILENT)
```

Validation flags:
- `VLD_AUTO_REPAIR` - Automatically fix issues
- `VLD_DIALOG` - Prompt user for repair (mutually exclusive with VLD_AUTO_REPAIR)
- `VLD_SILENT` - No output messages

Returns the count of errors found/fixed.

Sources: [docs/01_core/ida_ida.md:280-282](), [docs/01_core/ida_ida.md:735]()

---

## Integration with IDA-Skill Tools

The IDA-Skill tools leverage these core modules as follows:

### init_analysis.py Usage

The initialization tool uses `inf` structure to extract program metadata:

```python
# Query binary characteristics
if inf_is_64bit():
    bitness = 64
elif inf_is_32bit_exactly():
    bitness = 32
else:
    bitness = 16

# Get address range for analysis
min_ea = inf_get_min_ea()
max_ea = inf_get_max_ea()

# Get file type
filetype = inf_get_filetype()
```

Sources: See [init_analysis.py](#2.1) for complete usage

### exec_ida.py Usage

The script executor validates environment before invoking tools:

```python
# Verify database is ready
if is_database_busy():
    print("Database busy, waiting...")
    wait_for_database()

# Check architecture compatibility
if inf_is_64bit():
    load_64bit_tool()
else:
    load_32bit_tool()
```

Sources: See [exec_ida.py](#2.2) for complete usage

### REAI Tool Storage

The REAI tool stores analysis results in netnodes:

```python
# Store function analysis in netnode
func_node = netnode(func_ea)
func_node.hashset("reai_analysis", json.dumps(analysis_data).encode())
func_node.hashset("reai_timestamp", str(time.time()).encode())

# Retrieve cached analysis
cached = func_node.hashval("reai_analysis")
if cached:
    analysis_data = json.loads(cached.decode())
```

Sources: See [REAI - AI Function Analysis](#3.1) for complete usage

---

## Summary Table: Core Module Functions by Purpose

| Purpose | ida_idaapi | ida_ida | ida_netnode | ida_registry |
|---------|------------|---------|-------------|--------------|
| **Address Types** | `ea_t`, `BADADDR` | `inf_get_min_ea()` | `netnode(ea)` | — |
| **Program Info** | — | `inf_get_*()` | — | — |
| **File Format** | — | `inf_get_filetype()` | — | — |
| **Data Storage** | — | — | `altval()`, `supval()` | `reg_read_*()` |
| **Configuration** | — | `inf_set_*()` | — | `reg_write_*()` |
| **Database Ops** | `notify_when()` | `validate_idb()` | `exist()` | — |
| **Plugin Support** | `plugin_t`, `plugmod_t` | — | — | Plugin settings |
| **Utilities** | `as_uint32()`, `require()` | `to_ea()`, `calc_default_idaplace_flags()` | — | `reg_subkey_*()` |

Sources: [docs/01_core/ida_idaapi.md:1-85](), [docs/01_core/ida_ida.md:1-737](), [docs/01_core/ida_netnode.md:1-49](), [docs/01_core/ida_registry.md:1-41]()

---

# Page: API Function Index

# API Function Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API.md](API.md)
- [SKILL.md](SKILL.md)

</details>



This document provides a categorized index of commonly-used IDAPython API functions for quick reference during analysis. Functions are organized by task category with their module sources and brief descriptions. For detailed documentation of API modules, see [Core Modules](#5.1).

The functions listed here represent the most frequently used subset of the IDAPython API, drawn from examples in [SKILL.md:83-105]() and organized according to the module taxonomy in [API.md:1-170](). For complete API documentation, refer to the `docs/` directory.

---

## API Layer Architecture

Understanding the layered structure of IDAPython helps select the appropriate abstraction level for analysis tasks.

```mermaid
graph TB
    subgraph "High-Level Scripting Layer"
        idautils["idautils<br/>Iterators and Utilities"]
        idc["idc<br/>IDC Compatibility Functions"]
    end
    
    subgraph "Domain-Specific APIs"
        ida_hexrays["ida_hexrays<br/>Decompiler API"]
        ida_funcs["ida_funcs<br/>Function Analysis"]
        ida_name["ida_name<br/>Symbol Naming"]
        ida_xref["ida_xref<br/>Cross-References"]
        ida_strlist["ida_strlist<br/>String Lists"]
    end
    
    subgraph "Mid-Level Analysis APIs"
        ida_ua["ida_ua<br/>Instruction Analysis"]
        ida_bytes["ida_bytes<br/>Byte Operations"]
        ida_segment["ida_segment<br/>Segment Management"]
        ida_typeinf["ida_typeinf<br/>Type System"]
        ida_search["ida_search<br/>Pattern Search"]
    end
    
    subgraph "Core Infrastructure"
        ida_idaapi["ida_idaapi<br/>Base Types (ea_t, BADADDR)"]
        ida_netnode["ida_netnode<br/>Database Storage"]
        ida_ida["ida_ida<br/>Global Configuration"]
    end
    
    subgraph "IDA Database"
        IDB[("IDB/I64 File")]
    end
    
    idautils --> ida_funcs
    idautils --> ida_bytes
    idautils --> ida_xref
    idc --> ida_bytes
    idc --> ida_funcs
    
    ida_hexrays --> ida_funcs
    ida_hexrays --> ida_typeinf
    ida_funcs --> ida_ua
    ida_name --> ida_idaapi
    ida_xref --> ida_idaapi
    
    ida_ua --> ida_idaapi
    ida_bytes --> ida_netnode
    ida_segment --> ida_netnode
    ida_typeinf --> ida_idaapi
    
    ida_netnode --> IDB
    ida_ida --> IDB
```

**Sources:** [API.md:20-170](), [SKILL.md:83-105]()

---

## Function Index by Category

### Core & Configuration Functions

Functions for accessing global IDA configuration and basic information.

| Function | Module | Description |
|----------|--------|-------------|
| `idc.get_inf_attr(attr)` | `idc` | Get IDB attribute (e.g., `idc.INF_START_EA` for entry point) |
| `ida_ida.inf_get_min_ea()` | `ida_ida` | Get minimum address in database |
| `ida_ida.inf_get_max_ea()` | `ida_ida` | Get maximum address in database |
| `ida_ida.inf_get_start_ea()` | `ida_ida` | Get program entry point address |
| `ida_ida.inf_is_64bit()` | `ida_ida` | Check if binary is 64-bit |
| `ida_ida.inf_get_app_bitness()` | `ida_ida` | Get application bitness (32/64) |
| `ida_netnode.netnode()` | `ida_netnode` | Access custom database storage |

**Sources:** [API.md:22-34](), [SKILL.md:77]()

---

### Function Analysis

Functions for enumerating, analyzing, and manipulating functions.

| Function | Module | Description |
|----------|--------|-------------|
| `idautils.Functions(start, end)` | `idautils` | Iterate all functions in range |
| `idc.get_func_name(ea)` | `idc` | Get function name at address |
| `ida_funcs.get_func(ea)` | `ida_funcs` | Get `func_t` object for address |
| `ida_funcs.get_func_name(ea)` | `ida_funcs` | Get function name (native API) |
| `ida_funcs.get_func_limits(func)` | `ida_funcs` | Get function start and end addresses |
| `ida_funcs.get_func_cmt(func, repeatable)` | `ida_funcs` | Get function comment |
| `ida_funcs.set_func_cmt(func, cmt, repeatable)` | `ida_funcs` | Set function comment |
| `ida_funcs.add_func(start, end)` | `ida_funcs` | Create new function |
| `ida_funcs.del_func(ea)` | `ida_funcs` | Delete function |
| `idc.set_name(ea, name, flags)` | `idc` | Rename function or address |
| `ida_name.set_name(ea, name, flags)` | `ida_name` | Rename (native API) |

**Sources:** [API.md:69-77](), [SKILL.md:85-90]()

---

### Decompilation

Functions for accessing Hex-Rays decompiler output.

| Function | Module | Description |
|----------|--------|-------------|
| `ida_hexrays.decompile(ea)` | `ida_hexrays` | Decompile function, returns `cfunc_t` |
| `cfunc.get_pseudocode()` | `ida_hexrays` | Get decompiled pseudocode lines |
| `str(cfunc)` | `ida_hexrays` | Get pseudocode as string |
| `ida_hexrays.get_hexrays_version()` | `ida_hexrays` | Check decompiler availability |

**Usage Example:**
```python
# From SKILL.md example workflow
cfunc = ida_hexrays.decompile(ea)
pseudocode = str(cfunc)
```

**Sources:** [API.md:98-104](), [SKILL.md:46,92]()

---

### Data & Byte Operations

Functions for reading, writing, and interpreting bytes in the database.

| Function | Module | Description |
|----------|--------|-------------|
| `ida_bytes.get_bytes(ea, size)` | `ida_bytes` | Read raw bytes from address |
| `ida_bytes.patch_bytes(ea, data)` | `ida_bytes` | Write bytes to address |
| `idc.get_wide_byte(ea)` | `idc` | Read byte (8-bit) |
| `idc.get_wide_word(ea)` | `idc` | Read word (16-bit) |
| `idc.get_wide_dword(ea)` | `idc` | Read dword (32-bit) |
| `idc.get_qword(ea)` | `idc` | Read qword (64-bit) |
| `ida_bytes.get_item_size(ea)` | `ida_bytes` | Get data item size at address |
| `ida_bytes.is_code(flags)` | `ida_bytes` | Check if address contains code |
| `ida_bytes.is_data(flags)` | `ida_bytes` | Check if address contains data |
| `ida_bytes.get_flags(ea)` | `ida_bytes` | Get address flags |

**Sources:** [API.md:47-57](), [SKILL.md:102-104]()

---

### Instruction Analysis

Functions for analyzing assembly instructions.

| Function | Module | Description |
|----------|--------|-------------|
| `idautils.Heads(start, end)` | `idautils` | Iterate all instruction/data heads |
| `ida_ua.decode_insn(insn, ea)` | `ida_ua` | Decode instruction at address |
| `idc.print_insn_mnem(ea)` | `idc` | Get instruction mnemonic |
| `idc.print_operand(ea, n)` | `idc` | Get operand string |
| `ida_ua.insn_t()` | `ida_ua` | Create instruction object |
| `ida_ua.o_void, o_reg, o_mem, o_displ` | `ida_ua` | Operand type constants |

**Sources:** [API.md:36-45]()

---

### Strings

Functions for working with strings in the binary.

| Function | Module | Description |
|----------|--------|-------------|
| `idautils.Strings()` | `idautils` | Iterate all detected strings |
| `idc.get_strlit_contents(ea, length, strtype)` | `idc` | Get string content at address |
| `ida_nalt.get_str_type(ea)` | `ida_nalt` | Get string type (ASCII, UTF-8, etc.) |
| `ida_strlist.get_strlist_qty()` | `ida_strlist` | Get number of strings |
| `ida_strlist.get_strlist_item(index)` | `ida_strlist` | Get string by index |

**Important:** Do not directly read `strings_use_subagent_to_analyse.txt` - use IDAPython queries or grep for targeted searches.

**Sources:** [API.md:150-159](), [SKILL.md:50-62,94-96]()

---

### Cross-References

Functions for analyzing code and data references.

| Function | Module | Description |
|----------|--------|-------------|
| `idautils.XrefsTo(ea, flags)` | `idautils` | Find all references TO an address |
| `idautils.XrefsFrom(ea, flags)` | `idautils` | Find all references FROM an address |
| `ida_xref.add_cref(frm, to, type)` | `ida_xref` | Add code reference |
| `ida_xref.add_dref(frm, to, type)` | `ida_xref` | Add data reference |
| `ida_xref.del_cref(frm, to, expand)` | `ida_xref` | Delete code reference |
| `ida_xref.get_first_cref_to(ea)` | `ida_xref` | Get first code xref to address |
| `ida_xref.get_first_dref_to(ea)` | `ida_xref` | Get first data xref to address |

**Usage Pattern:**
```python
# Track function callers
for xref in idautils.XrefsTo(function_ea):
    caller_ea = xref.frm
    # Analyze caller
```

**Sources:** [API.md:59-67](), [SKILL.md:40,47,98-100]()

---

### Naming & Symbols

Functions for managing symbol names and comments.

| Function | Module | Description |
|----------|--------|-------------|
| `idc.set_name(ea, name, flags)` | `idc` | Set name at address |
| `idc.get_name(ea, flags)` | `idc` | Get name at address |
| `ida_name.set_name(ea, name, flags)` | `ida_name` | Set name (native) |
| `ida_name.get_name(ea)` | `ida_name` | Get name (native) |
| `idc.set_cmt(ea, comment, repeatable)` | `idc` | Set comment |
| `idc.get_cmt(ea, repeatable)` | `idc` | Get comment |
| `ida_name.SN_NOCHECK, SN_PUBLIC` | `ida_name` | Name flags constants |

**Sources:** [API.md:59-67](), [SKILL.md:89]()

---

### Segments & Sections

Functions for working with memory segments.

| Function | Module | Description |
|----------|--------|-------------|
| `idautils.Segments()` | `idautils` | Iterate all segments |
| `ida_segment.get_segm_by_name(name)` | `ida_segment` | Get segment by name |
| `ida_segment.get_segm_name(seg)` | `ida_segment` | Get segment name |
| `ida_segment.get_segm_start(seg)` | `ida_segment` | Get segment start address |
| `ida_segment.get_segm_end(seg)` | `ida_segment` | Get segment end address |
| `idc.get_segm_attr(ea, attr)` | `idc` | Get segment attribute |

**Sources:** [API.md:79-87]()

---

### Type System

Functions for working with type information.

| Function | Module | Description |
|----------|--------|-------------|
| `ida_typeinf.get_type(ea)` | `ida_typeinf` | Get type at address |
| `ida_typeinf.set_type(ea, type_str)` | `ida_typeinf` | Set type at address |
| `ida_typeinf.tinfo_t()` | `ida_typeinf` | Create type info object |
| `ida_typeinf.parse_decl(tinfo, til, decl)` | `ida_typeinf` | Parse C declaration |

**Sources:** [API.md:89-96]()

---

### Searching

Functions for pattern matching and searching.

| Function | Module | Description |
|----------|--------|-------------|
| `ida_search.find_binary(ea, end, pattern, radix, flags)` | `ida_search` | Search for byte pattern |
| `ida_search.find_text(ea, flags, y, x, searchstr)` | `ida_search` | Search for text |
| `ida_search.find_imm(ea, flag, value)` | `ida_search` | Find immediate value |

**Sources:** [API.md:138-145]()

---

### Imports & Exports

Functions for analyzing import and export tables.

| Function | Module | Description |
|----------|--------|-------------|
| `idautils.Entries()` | `idautils` | Iterate export entries |
| `ida_entry.get_entry_qty()` | `ida_entry` | Get number of entry points |
| `ida_entry.get_entry_ordinal(n)` | `ida_entry` | Get entry ordinal |
| `ida_entry.get_entry_name(ordinal)` | `ida_entry` | Get entry name |
| `ida_nalt.get_import_module_qty()` | `ida_nalt` | Get number of import modules |
| `ida_nalt.enum_import_names(module_idx, callback)` | `ida_nalt` | Enumerate imports |

**Related Output:** The `init_analysis.py` tool generates `imports.txt` and includes exports in `analysis.txt`.

**Sources:** [API.md:59-67](), [SKILL.md:23-25,38]()

---

## Function Usage Patterns

Common patterns for combining API functions in analysis workflows.

```mermaid
graph TB
    subgraph "Pattern 1: Function Enumeration & Analysis"
        P1Start["idautils.Functions()"]
        P1Get["ida_funcs.get_func(ea)"]
        P1Name["idc.get_func_name(ea)"]
        P1Decompile["ida_hexrays.decompile(ea)"]
        P1Start --> P1Get
        P1Get --> P1Name
        P1Name --> P1Decompile
    end
    
    subgraph "Pattern 2: String Reference Tracing"
        P2Find["idautils.Strings()"]
        P2Addr["string.ea"]
        P2Xref["idautils.XrefsTo(ea)"]
        P2Func["ida_funcs.get_func(xref.frm)"]
        P2Find --> P2Addr
        P2Addr --> P2Xref
        P2Xref --> P2Func
    end
    
    subgraph "Pattern 3: API Call Analysis"
        P3Search["Find Import by Name"]
        P3XrefTo["idautils.XrefsTo(import_ea)"]
        P3Caller["Caller Function"]
        P3Context["Analyze Call Context"]
        P3Search --> P3XrefTo
        P3XrefTo --> P3Caller
        P3Caller --> P3Context
    end
    
    subgraph "Pattern 4: Data Extraction"
        P4Locate["Locate Address"]
        P4Size["ida_bytes.get_item_size(ea)"]
        P4Read["ida_bytes.get_bytes(ea, size)"]
        P4Process["Process Data"]
        P4Locate --> P4Size
        P4Size --> P4Read
        P4Read --> P4Process
    end
    
    subgraph "Pattern 5: Code Coverage"
        P5Start["Function Entry Point"]
        P5Heads["idautils.Heads(start, end)"]
        P5Decode["ida_ua.decode_insn(ea)"]
        P5Analyze["Analyze Instruction"]
        P5Start --> P5Heads
        P5Heads --> P5Decode
        P5Decode --> P5Analyze
    end
```

**Sources:** [SKILL.md:29-49]()

---

## Quick Reference by Analysis Task

### Task: Find Function by Name

```python
# Method 1: Using idc
func_ea = idc.get_name_ea_simple("function_name")

# Method 2: Iterate and match
for func_ea in idautils.Functions():
    if idc.get_func_name(func_ea) == "target_name":
        break
```

**Sources:** [SKILL.md:86-89]()

---

### Task: Analyze Function Callers

```python
target_func = idc.get_name_ea_simple("CryptDecrypt")
for xref in idautils.XrefsTo(target_func):
    caller_func = ida_funcs.get_func(xref.frm)
    if caller_func:
        print(f"Called from: {idc.get_func_name(caller_func.start_ea)}")
```

**Sources:** [SKILL.md:40,47,98-100]()

---

### Task: Extract String and Find Usage

```python
# Find strings containing keyword
for s in idautils.Strings():
    if b"password" in s.to_bytes():
        string_ea = s.ea
        # Find where string is used
        for xref in idautils.XrefsTo(string_ea):
            using_func = ida_funcs.get_func(xref.frm)
            if using_func:
                cfunc = ida_hexrays.decompile(using_func.start_ea)
                print(str(cfunc))
```

**Sources:** [SKILL.md:39,94-96]()

---

### Task: Read Structured Data

```python
# Read structure at address
ea = 0x140001000
magic = idc.get_wide_dword(ea)
size = idc.get_wide_dword(ea + 4)
data = ida_bytes.get_bytes(ea + 8, size)
```

**Sources:** [SKILL.md:102-104]()

---

### Task: Iterate All Instructions in Function

```python
func = ida_funcs.get_func(function_ea)
if func:
    for head in idautils.Heads(func.start_ea, func.end_ea):
        if ida_bytes.is_code(ida_bytes.get_flags(head)):
            mnem = idc.print_insn_mnem(head)
            print(f"{hex(head)}: {mnem}")
```

**Sources:** [SKILL.md:86-89]()

---

### Task: Rename Multiple Functions

```python
# Rename based on pattern
for func_ea in idautils.Functions():
    name = idc.get_func_name(func_ea)
    if name.startswith("sub_"):
        # Analyze and assign meaningful name
        new_name = analyze_function_purpose(func_ea)
        idc.set_name(func_ea, new_name, idc.SN_NOCHECK)
```

**Sources:** [SKILL.md:89]()

---

## API Module Dependencies

Understanding module dependencies helps avoid import errors and understand API layering.

```mermaid
graph LR
    subgraph "User Scripts"
        analysis["Analysis Script<br/>(reai.py, findcrypt.py)"]
    end
    
    subgraph "High-Level APIs (Always Import These)"
        idautils_mod["idautils"]
        idc_mod["idc"]
    end
    
    subgraph "Specialized APIs (Import As Needed)"
        ida_hexrays_mod["ida_hexrays"]
        ida_funcs_mod["ida_funcs"]
        ida_bytes_mod["ida_bytes"]
        ida_xref_mod["ida_xref"]
        ida_name_mod["ida_name"]
        ida_strlist_mod["ida_strlist"]
        ida_search_mod["ida_search"]
        ida_segment_mod["ida_segment"]
    end
    
    subgraph "Core APIs (Rarely Imported Directly)"
        ida_idaapi_mod["ida_idaapi"]
        ida_netnode_mod["ida_netnode"]
        ida_ua_mod["ida_ua"]
    end
    
    analysis --> idautils_mod
    analysis --> idc_mod
    analysis -.-> ida_hexrays_mod
    analysis -.-> ida_bytes_mod
    analysis -.-> ida_funcs_mod
    
    idautils_mod --> ida_funcs_mod
    idautils_mod --> ida_bytes_mod
    idautils_mod --> ida_xref_mod
    
    idc_mod --> ida_funcs_mod
    idc_mod --> ida_bytes_mod
    idc_mod --> ida_name_mod
    
    ida_hexrays_mod --> ida_funcs_mod
    ida_funcs_mod --> ida_ua_mod
    ida_bytes_mod --> ida_netnode_mod
    ida_ua_mod --> ida_idaapi_mod
```

**Common Import Pattern:**
```python
import idc
import idautils
import ida_funcs
import ida_bytes
import ida_hexrays  # Only if decompiler needed
```

**Sources:** [API.md:1-170](), examples from [SKILL.md:69-113]()

---

## API Constants Reference

Commonly-used constants from IDAPython modules.

| Constant | Module | Value/Purpose |
|----------|--------|---------------|
| `idc.BADADDR` | `idc` | Invalid address (0xFFFFFFFFFFFFFFFF) |
| `ida_idaapi.BADADDR` | `ida_idaapi` | Invalid address (native) |
| `idc.INF_START_EA` | `idc` | Entry point attribute ID |
| `idc.SN_NOCHECK` | `idc` | Don't check name validity |
| `idc.SN_PUBLIC` | `idc` | Make name public |
| `ida_xref.XREF_USER` | `ida_xref` | User-defined xref |
| `ida_xref.fl_CF` | `ida_xref` | Call far xref |
| `ida_xref.fl_CN` | `ida_xref` | Call near xref |
| `ida_xref.dr_O` | `ida_xref` | Offset data ref |
| `ida_bytes.FF_CODE` | `ida_bytes` | Code flag |
| `ida_bytes.FF_DATA` | `ida_bytes` | Data flag |

**Sources:** [API.md:22-34]()

---

## Function Return Types Quick Reference

Understanding return types prevents common errors.

| Return Type | Description | Check for Validity |
|-------------|-------------|-------------------|
| `ea_t` (address) | Integer address | Compare with `idc.BADADDR` |
| `func_t` | Function object | Check `if func is not None` |
| `cfunc_t` | Decompiled function | Check `if cfunc is not None` |
| `bool` | Success/failure | Direct boolean check |
| `str` | String value | Check `if len(str) > 0` |
| `bytes` | Raw binary data | Check `if data is not None` |
| Iterator | Generator object | Use in for-loop |

**Example Error Checking:**
```python
func_ea = idc.get_name_ea_simple("function_name")
if func_ea != idc.BADADDR:
    func = ida_funcs.get_func(func_ea)
    if func is not None:
        cfunc = ida_hexrays.decompile(func.start_ea)
        if cfunc is not None:
            # Safe to use cfunc
            pseudocode = str(cfunc)
```

**Sources:** [API.md:22-34](), [SKILL.md:92]()

---

## Integration with IDA-Skill Tools

How the integrated analysis tools utilize these API functions.

| Tool | Primary API Functions Used |
|------|---------------------------|
| **init_analysis.py** | `idc.get_inf_attr()`, `ida_ida.inf_get_start_ea()`, `ida_hexrays.decompile()`, `idautils.Strings()` |
| **REAI (reai.py)** | `idautils.Functions()`, `ida_hexrays.decompile()`, `idc.set_name()`, `idc.set_cmt()` |
| **FindCrypt (findcrypt.py)** | `ida_search.find_binary()`, `ida_bytes.get_bytes()`, `idc.set_cmt()` |
| **mkYARA (mkyara.py)** | `ida_bytes.get_bytes()`, `ida_funcs.get_func()` |
| **Dump (dump.py)** | `ida_bytes.get_bytes()`, `ida_segment.get_segm_by_name()`, `ida_funcs.get_func()` |
| **Export Check (export_check.py)** | `idautils.Entries()`, `ida_funcs.get_func()`, `ida_funcs.get_func_limits()` |

**Sources:** [SKILL.md:106-113]()

---

## Related Documentation

- [Core Modules](#5.1) - Detailed documentation of individual API modules
- [Common Techniques](#4.11) - Practical analysis techniques using these APIs
- [exec_ida.py](#2.2) - Tool for executing IDAPython code that uses these APIs
- [REAI](#3.1) - Example of advanced API usage with LLM integration

For complete API documentation with parameter details, return types, and examples, see the `docs/` directory organized by module category as described in [API.md:20-170]().

**Sources:** [API.md:1-170](), [SKILL.md:131-135]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_EN.md](README_EN.md)
- [TOOLS.md](TOOLS.md)
- [config.json](config.json)

</details>



This document provides a comprehensive reference for configuring IDA-Skill and its integrated analysis tools. Configuration involves two primary touchpoints: the main `config.json` file that specifies the IDA Pro installation path, and tool-specific settings embedded in tool scripts.

For information about using the configured tools, see [Core Tools](#2). For API configuration details specific to the IDAPython environment, see [IDAPython API Reference](#5).

## Configuration Overview

IDA-Skill uses a minimal configuration approach with two distinct configuration layers:

1. **System Configuration** - Required `config.json` file that specifies the IDA Pro installation path
2. **Tool Configuration** - Optional settings within individual tool scripts (currently only REAI requires configuration)

```mermaid
graph TB
    subgraph "Configuration Files"
        ConfigJSON["config.json"]
        REAIPy["tools/reai.py"]
    end
    
    subgraph "Configuration Consumers"
        InitAnalysis["init_analysis.py"]
        ExecIDA["exec_ida.py"]
        REAITool["REAI Tool"]
    end
    
    subgraph "External Dependencies"
        IDAPath["IDA Pro Installation<br/>idat64.exe"]
        LLMService["LLM API Service"]
    end
    
    ConfigJSON -->|"read by"| InitAnalysis
    ConfigJSON -->|"read by"| ExecIDA
    ConfigJSON -->|"specifies path to"| IDAPath
    
    REAIPy -->|"read by"| REAITool
    REAIPy -->|"specifies credentials for"| LLMService
    
    InitAnalysis -->|"invokes"| IDAPath
    ExecIDA -->|"invokes"| IDAPath
    ExecIDA -->|"loads"| REAITool
    REAITool -->|"queries"| LLMService
```

**Sources:** [README_EN.md:24-32](), [README_EN.md:63-69](), [config.json:1-4]()

## Main Configuration File

### config.json Structure

The `config.json` file is located in the root directory of the IDA-Skill package and contains system-wide settings.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `idat_path` | string | Yes | Absolute path to the IDA Pro command-line executable (`idat64.exe` or `idat`) |
| `description` | string | No | Human-readable description of the configuration (informational only) |

**File Location:** [config.json:1-4]()

### Configuration Schema

```mermaid
graph LR
    ConfigFile["config.json"]
    IdatPath["idat_path field"]
    Description["description field"]
    
    ConfigFile --> IdatPath
    ConfigFile --> Description
    
    IdatPath -->|"REQUIRED"| Validation1["Must be valid file path"]
    IdatPath -->|"REQUIRED"| Validation2["Must point to idat64.exe or idat"]
    Description -->|"OPTIONAL"| Validation3["String value for documentation"]
```

**Sources:** [config.json:1-4]()

### Setting the IDA Pro Path

The `idat_path` field must contain the absolute path to the IDA Pro command-line interface executable. This path is platform-specific:

**Windows:**
```json
{
  "idat_path": "C:/Program Files/IDA Pro 9.0/idat64.exe",
  "description": "IDA Pro configuration for Spore AI Agent"
}
```

**Linux/macOS:**
```json
{
  "idat_path": "/opt/ida/idat64",
  "description": "IDA Pro configuration for Spore AI Agent"
}
```

**Key Requirements:**
- Path must use forward slashes (`/`) or properly escaped backslashes (`\\`)
- Path must point to the 64-bit version (`idat64`) for analyzing 64-bit binaries
- The executable must have appropriate permissions for the user running IDA-Skill
- IDA Pro must be licensed and functional at the specified path

**Sources:** [README_EN.md:26-32](), [config.json:2]()

### Configuration File Discovery

Both `init_analysis.py` and `exec_ida.py` read `config.json` from the IDA-Skill root directory using a relative path resolution:

```mermaid
graph TB
    Script["init_analysis.py or exec_ida.py"]
    Discovery["Locate config.json"]
    Parse["Parse JSON"]
    Extract["Extract idat_path"]
    Validate["Validate path exists"]
    Launch["Launch IDA Pro"]
    
    Script --> Discovery
    Discovery -->|"relative to script location"| Parse
    Parse --> Extract
    Extract --> Validate
    Validate -->|"path valid"| Launch
    Validate -->|"path invalid"| Error["Raise Configuration Error"]
```

**Sources:** [README_EN.md:24-32]()

## Tool-Specific Configuration

### REAI Configuration

The REAI tool requires additional configuration to connect to Large Language Model (LLM) APIs. These settings are embedded directly in the tool script.

**Configuration Location:** [tools/reai.py]()

#### Required REAI Settings

| Setting | Type | Required | Description |
|---------|------|----------|-------------|
| `API_KEY` | string | Yes | Authentication token for the LLM API service |
| `API_URL` | string | Yes | Base URL endpoint for the LLM API |
| `MODEL` | string | Yes | Model identifier to use for analysis requests |

#### Configuring REAI

Edit the constants at the top of `tools/reai.py`:

```python
API_KEY = "sk-..."           # Your API key
API_URL = "https://..."      # API endpoint (supports OpenAI/Azure/DeepSeek/local models)
MODEL = "gpt-4"              # Model name
```

**Sources:** [README_EN.md:63-69](), [TOOLS.md:3-19]()

#### Supported LLM Providers

REAI supports multiple LLM providers through its configurable API endpoint:

| Provider | API_URL Format | MODEL Examples |
|----------|----------------|----------------|
| OpenAI | `https://api.openai.com/v1` | `gpt-4`, `gpt-4-turbo`, `gpt-3.5-turbo` |
| Azure OpenAI | `https://<resource>.openai.azure.com` | `gpt-4`, `gpt-35-turbo` |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat`, `deepseek-coder` |
| Local Models | `http://localhost:8000/v1` | Model-specific identifier |

```mermaid
graph TB
    REAIConfig["tools/reai.py<br/>API_KEY, API_URL, MODEL"]
    
    REAIConfig -->|"OpenAI"| OpenAI["https://api.openai.com/v1<br/>gpt-4, gpt-4-turbo"]
    REAIConfig -->|"Azure"| Azure["https://resource.openai.azure.com<br/>gpt-4, gpt-35-turbo"]
    REAIConfig -->|"DeepSeek"| DeepSeek["https://api.deepseek.com/v1<br/>deepseek-chat"]
    REAIConfig -->|"Local"| Local["http://localhost:8000/v1<br/>custom model"]
    
    OpenAI --> Analysis["Function Semantic Analysis"]
    Azure --> Analysis
    DeepSeek --> Analysis
    Local --> Analysis
```

**Sources:** [README_EN.md:66-68]()

### Other Tools

The remaining integrated tools (FindCrypt, mkYARA, Dump, Export Check) do not require configuration. They operate using only the IDA Pro instance specified in `config.json`.

**Sources:** [README_EN.md:73-108]()

## Configuration Dependency Matrix

The following matrix shows which components depend on which configuration settings:

| Component | config.json | REAI API Settings | Notes |
|-----------|-------------|-------------------|-------|
| `init_analysis.py` | Required (`idat_path`) | Not Used | Creates initial IDA database |
| `exec_ida.py` | Required (`idat_path`) | Not Used | Launches IDA for tool execution |
| REAI Tool | Required (via `exec_ida.py`) | Required | Needs both IDA and LLM access |
| FindCrypt Tool | Required (via `exec_ida.py`) | Not Used | IDA-only analysis |
| mkYARA Tool | Required (via `exec_ida.py`) | Not Used | IDA-only analysis |
| Dump Tool | Required (via `exec_ida.py`) | Not Used | IDA-only analysis |
| Export Check Tool | Required (via `exec_ida.py`) | Not Used | IDA-only analysis |

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigJSON["config.json<br/>idat_path"]
        REAIConfig["tools/reai.py<br/>API_KEY, API_URL, MODEL"]
    end
    
    subgraph "Execution Layer"
        InitAnalysis["init_analysis.py"]
        ExecIDA["exec_ida.py"]
    end
    
    subgraph "Tool Layer"
        REAI["REAI"]
        FindCrypt["FindCrypt"]
        mkYARA["mkYARA"]
        Dump["Dump"]
        ExportCheck["Export Check"]
    end
    
    ConfigJSON -.->|"required"| InitAnalysis
    ConfigJSON -.->|"required"| ExecIDA
    REAIConfig -.->|"required"| REAI
    
    ExecIDA --> REAI
    ExecIDA --> FindCrypt
    ExecIDA --> mkYARA
    ExecIDA --> Dump
    ExecIDA --> ExportCheck
    
    InitAnalysis -.->|"provides .i64 to"| ExecIDA
```

**Sources:** [README_EN.md:52-108]()

## Configuration Examples

### Minimal Configuration

The minimum viable configuration for basic analysis (without REAI):

```json
{
  "idat_path": "C:/Program Files/IDA Pro 9.0/idat64.exe"
}
```

This configuration enables:
- `init_analysis.py` - Database initialization
- FindCrypt - Cryptographic detection
- mkYARA - YARA rule generation
- Dump - Memory export
- Export Check - DLL analysis

**Sources:** [config.json:1-4]()

### Complete Configuration

Full configuration with REAI enabled for semantic analysis:

**config.json:**
```json
{
  "idat_path": "C:/Program Files/IDA Pro 9.0/idat64.exe",
  "description": "IDA Pro configuration for Spore AI Agent"
}
```

**tools/reai.py (edit these lines):**
```python
API_KEY = "sk-proj-abc123..."
API_URL = "https://api.openai.com/v1"
MODEL = "gpt-4"
```

This configuration enables all IDA-Skill capabilities including AI-powered function analysis.

**Sources:** [README_EN.md:26-32](), [README_EN.md:63-69]()

### Multi-Environment Configuration

For users working with multiple IDA Pro installations (e.g., different versions or architectures):

**Development Environment:**
```json
{
  "idat_path": "C:/IDA Pro 9.0/idat64.exe",
  "description": "Development IDA Pro 9.0"
}
```

**Production Environment:**
```json
{
  "idat_path": "/opt/ida-pro-8.3/idat64",
  "description": "Production IDA Pro 8.3"
}
```

Users can maintain separate IDA-Skill installations or swap configuration files as needed.

**Sources:** [config.json:1-4]()

## Configuration Validation

### Validation Flow

```mermaid
sequenceDiagram
    participant Tool as "init_analysis.py or exec_ida.py"
    participant Config as "config.json"
    participant FileSystem as "File System"
    participant IDA as "IDA Pro"
    
    Tool->>Config: "Read configuration file"
    Config-->>Tool: "Return idat_path"
    Tool->>FileSystem: "Check if idat_path exists"
    
    alt "Path exists"
        FileSystem-->>Tool: "File found"
        Tool->>IDA: "Attempt to launch IDA"
        alt "IDA launches successfully"
            IDA-->>Tool: "IDA process started"
        else "IDA fails to launch"
            IDA-->>Tool: "Error: License issue or corrupted installation"
        end
    else "Path does not exist"
        FileSystem-->>Tool: "File not found"
        Tool->>Tool: "Raise Configuration Error"
    end
```

**Sources:** [README_EN.md:24-32]()

### Common Validation Errors

| Error Condition | Symptom | Solution |
|----------------|---------|----------|
| Missing `config.json` | Script cannot find configuration file | Create `config.json` in IDA-Skill root directory |
| Invalid `idat_path` | File not found error | Verify IDA Pro installation path and update `idat_path` |
| Empty `idat_path` | Configuration read but path is empty string | Set `idat_path` to valid IDA Pro executable path |
| IDA not licensed | IDA launches but exits immediately | Ensure IDA Pro license is valid and activated |
| REAI missing API key | REAI tool fails with authentication error | Set `API_KEY` in `tools/reai.py` |
| REAI invalid endpoint | REAI tool fails with connection error | Verify `API_URL` is correct for chosen LLM provider |

**Sources:** [README_EN.md:24-32](), [README_EN.md:63-69]()

## Configuration Best Practices

### Path Specifications

1. **Use Absolute Paths**: Always specify complete paths from the root directory
2. **Forward Slashes**: Prefer forward slashes (`/`) over backslashes for cross-platform compatibility
3. **No Environment Variables**: `config.json` does not support environment variable expansion; use literal paths

### Security Considerations

1. **API Key Protection**: The `API_KEY` in `tools/reai.py` is sensitive credentials
   - Do not commit API keys to version control
   - Use environment-specific configuration files
   - Rotate keys periodically

2. **File Permissions**: Ensure `config.json` has appropriate read permissions for the user running IDA-Skill

### Version Compatibility

Different IDA Pro versions may have different executable names or paths:

| IDA Version | Windows Executable | Linux Executable |
|-------------|-------------------|------------------|
| IDA Pro 9.x | `idat64.exe` | `idat64` |
| IDA Pro 8.x | `idat64.exe` | `idat64` |
| IDA Pro 7.x | `idat64.exe` or `idat.exe` | `idat64` or `idat` |

Ensure the `idat_path` points to the 64-bit version (`idat64`) for maximum compatibility with modern binaries.

**Sources:** [README_EN.md:26-31]()

## Configuration in AI Agent Workflows

When integrated with an AI Agent framework, configuration management follows this pattern:

```mermaid
graph TB
    User["User/Administrator"]
    Agent["AI Agent"]
    SkillFolder["AI Agent Skill Folder"]
    ConfigFile["config.json"]
    InitTool["init_analysis.py"]
    ExecTool["exec_ida.py"]
    
    User -->|"1. Install IDA-Skill"| SkillFolder
    User -->|"2. Configure idat_path"| ConfigFile
    User -->|"3. If using REAI, configure API"| REAIPy["tools/reai.py"]
    
    Agent -->|"4. Read SKILL.md"| SkillFolder
    Agent -->|"5. Invoke with binary path"| InitTool
    Agent -->|"6. Invoke with .i64 and tool"| ExecTool
    
    InitTool -->|"Read"| ConfigFile
    ExecTool -->|"Read"| ConfigFile
    ExecTool -->|"If using REAI"| REAIPy
    
    ConfigFile -.->|"Provides idat_path"| InitTool
    ConfigFile -.->|"Provides idat_path"| ExecTool
```

The AI Agent does not need to interact with configuration directly; it only needs to place IDA-Skill in its skill folder and invoke the tools. Configuration is handled transparently by the tool scripts.

**Sources:** [README_EN.md:34-48]()

## Troubleshooting Configuration Issues

### Diagnostic Steps

1. **Verify config.json Exists**
   - Check file location relative to `init_analysis.py` and `exec_ida.py`
   - Ensure proper JSON syntax (use a JSON validator)

2. **Test IDA Path Manually**
   - Open a terminal/command prompt
   - Run the `idat_path` value directly with `-h` flag to verify IDA responds
   - Example: `"C:/Program Files/IDA Pro 9.0/idat64.exe" -h`

3. **Check REAI Configuration** (if using REAI)
   - Verify `API_KEY` is set and valid
   - Test `API_URL` endpoint accessibility
   - Confirm `MODEL` identifier is supported by the provider

4. **Review Error Messages**
   - File not found: `idat_path` is incorrect
   - Permission denied: File permissions or license issue
   - Connection refused: `API_URL` or network issue
   - Authentication failed: `API_KEY` is invalid

### Configuration File Location Reference

| File | Path | Purpose |
|------|------|---------|
| System Configuration | `config.json` | IDA Pro path |
| REAI Configuration | `tools/reai.py` | LLM API credentials |
| Tool Scripts | `tools/*.py` | Individual tool implementations |
| Entry Point Scripts | `init_analysis.py`, `exec_ida.py` | Tool invocation interfaces |

**Sources:** [config.json:1-4](), [TOOLS.md:1-67](), [README_EN.md:24-32](), [README_EN.md:63-69]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document describes the licensing terms under which IDA-Skill is distributed. It explains the GNU Affero General Public License v3.0 (AGPL-3.0), the specific rights and obligations it imposes, and how the license applies to different usage scenarios of the IDA-Skill system.

**Sources:** [LICENSE:1-662]()

---

## License Overview

IDA-Skill is released under the **GNU Affero General Public License v3.0** (AGPL-3.0), a copyleft license that ensures all users of the software—including those interacting with it over a network—have access to the source code and the freedom to modify and redistribute it.

The full license text is located in [LICENSE:1-662]().

### Key License Information

| Property | Value |
|----------|-------|
| **License Type** | GNU Affero General Public License v3.0 |
| **License Version** | Version 3, 19 November 2007 |
| **Copyright Holder** | Free Software Foundation, Inc. |
| **License URL** | https://www.gnu.org/licenses/agpl-3.0.html |
| **SPDX Identifier** | AGPL-3.0-or-later |

**Sources:** [LICENSE:1-7]()

---

## AGPL-3.0 vs GPL-3.0: Network Server Provision

The AGPL differs from the standard GPL in one critical aspect: **network server provision**. This is particularly relevant for IDA-Skill when deployed as part of an AI Agent service.

```mermaid
graph TB
    subgraph "GPL-3.0 Scenario"
        GPL_Deploy["Deploy Modified IDA-Skill<br/>on Internal Server"]
        GPL_Network["Users Interact via Network<br/>(No Binary Distribution)"]
        GPL_Obligation["No Source Code<br/>Distribution Required"]
        
        GPL_Deploy --> GPL_Network
        GPL_Network --> GPL_Obligation
    end
    
    subgraph "AGPL-3.0 Requirement"
        AGPL_Deploy["Deploy Modified IDA-Skill<br/>on Network Server"]
        AGPL_Network["Users Interact Remotely<br/>(e.g., AI Agent API)"]
        AGPL_Obligation["MUST Provide Source Code<br/>to Network Users"]
        AGPL_Mechanism["Network Download Mechanism<br/>Required (Section 13)"]
        
        AGPL_Deploy --> AGPL_Network
        AGPL_Network --> AGPL_Obligation
        AGPL_Obligation --> AGPL_Mechanism
    end
    
    GPL_Obligation -.->|"AGPL Closes<br/>This Loophole"| AGPL_Obligation
```

**Sources:** [LICENSE:8-57](), [LICENSE:540-560]()

### Section 13: Remote Network Interaction

The AGPL's defining feature is Section 13, which states:

> "If you modify the Program, your modified version must prominently offer all users interacting with it remotely through a computer network... an opportunity to receive the Corresponding Source"

This applies when:
- IDA-Skill is modified and deployed on a server
- Users interact with it remotely (e.g., through an AI Agent platform)
- The service does not distribute binaries to users

In such scenarios, you must provide a mechanism (e.g., download link) for users to access the source code.

**Sources:** [LICENSE:540-560]()

---

## Core License Terms

### Definitions

| Term | Definition (from License) | Line Reference |
|------|---------------------------|----------------|
| **The Program** | Any copyrightable work licensed under AGPL-3.0 (IDA-Skill) | [LICENSE:68-69]() |
| **Covered Work** | Either the unmodified Program or a work based on the Program | [LICENSE:77-78]() |
| **Source Code** | Preferred form of the work for making modifications | [LICENSE:102-103]() |
| **Corresponding Source** | All source code needed to generate, install, and run the object code | [LICENSE:122-133]() |
| **Convey** | Any kind of propagation that enables other parties to make or receive copies | [LICENSE:87-89]() |

**Sources:** [LICENSE:61-140]()

### Permissions

```mermaid
graph LR
    subgraph "Section 2: Basic Permissions"
        Run["Run<br/>Unmodified Program"]
        Make["Make and Run<br/>Private Copies"]
        Propagate["Propagate<br/>Covered Works"]
    end
    
    subgraph "Section 4: Verbatim Copies"
        CopySource["Copy Source Code<br/>Verbatim"]
        PublishNotice["Publish Copyright<br/>and License Notices"]
        ChargePrice["May Charge<br/>Any Price"]
    end
    
    subgraph "Section 5: Modified Versions"
        ModifySource["Modify<br/>Source Code"]
        LicenseWhole["License Entire Work<br/>Under AGPL-3.0"]
        StateChanges["Mark Modifications<br/>with Date"]
    end
    
    Run --> Make
    Make --> Propagate
    
    Propagate --> CopySource
    CopySource --> PublishNotice
    PublishNotice --> ChargePrice
    
    Propagate --> ModifySource
    ModifySource --> LicenseWhole
    LicenseWhole --> StateChanges
```

**Sources:** [LICENSE:142-231]()

---

## IDA-Skill License Application

The following diagram shows how the AGPL-3.0 applies to different components and usage patterns of IDA-Skill:

```mermaid
graph TB
    subgraph "IDA-Skill Components"
        Config["config.json"]
        InitScript["init_analysis.py"]
        ExecScript["exec_ida.py"]
        
        subgraph "tools/"
            REAI["tools/reai.py"]
            FindCrypt["tools/findcrypt.py"]
            mkYARA["tools/mkyara.py"]
            Dump["tools/dump.py"]
            ExportCheck["tools/export_check.py"]
        end
        
        subgraph "docs/"
            Docs["*.md methodology files"]
        end
    end
    
    subgraph "License Coverage"
        AllCovered["All Files Licensed<br/>Under AGPL-3.0"]
    end
    
    subgraph "Usage Scenarios"
        LocalUse["Local Analysis<br/>(Security Researcher)"]
        ModifyLocal["Modify for Personal Use<br/>(No Distribution)"]
        DistributeBinary["Distribute Modified Binary"]
        NetworkService["Deploy as Network Service<br/>(AI Agent Platform)"]
    end
    
    Config --> AllCovered
    InitScript --> AllCovered
    ExecScript --> AllCovered
    REAI --> AllCovered
    FindCrypt --> AllCovered
    mkYARA --> AllCovered
    Dump --> AllCovered
    ExportCheck --> AllCovered
    Docs --> AllCovered
    
    AllCovered --> LocalUse
    AllCovered --> ModifyLocal
    AllCovered --> DistributeBinary
    AllCovered --> NetworkService
    
    LocalUse -->|"No Obligations"| NoReq["No Source Sharing<br/>Required"]
    ModifyLocal -->|"Section 2"| NoReq
    DistributeBinary -->|"Section 5 + 6"| MustProvide["Must Provide<br/>Source Code to Recipients"]
    NetworkService -->|"Section 13"| MustProvideNet["Must Provide Source<br/>to Network Users"]
```

**Sources:** [LICENSE:142-231](), [LICENSE:540-560]()

### Scenario-Specific Obligations

| Scenario | Obligation | Relevant Section |
|----------|-----------|------------------|
| Use `init_analysis.py` locally | None | Section 2 |
| Modify `tools/reai.py` for personal use | None | Section 2 |
| Distribute modified `exec_ida.py` | Provide source under AGPL-3.0 | Sections 4-6 |
| Deploy IDA-Skill in cloud AI Agent service | Provide source download mechanism | Section 13 |
| Combine IDA-Skill with proprietary code | Entire work must be AGPL-3.0 | Section 5(c) |

**Sources:** [LICENSE:142-231](), [LICENSE:540-560]()

---

## Copyleft and Derivative Works

### What Constitutes a Derivative Work

Under AGPL-3.0, a "work based on the Program" (derivative work) includes:

```mermaid
graph TD
    Original["IDA-Skill<br/>(Original Program)"]
    
    subgraph "Derivative Works (Must be AGPL-3.0)"
        Modified["Modified init_analysis.py<br/>or exec_ida.py"]
        Extended["New tool in tools/<br/>that imports ida_funcs"]
        Integrated["Application that links<br/>IDA-Skill modules"]
        Combined["Combined work with<br/>IDA-Skill code"]
    end
    
    subgraph "Not Derivative Works"
        Separate["Separate program that<br/>invokes init_analysis.py"]
        Aggregate["Mere aggregation on<br/>same storage medium"]
        SysLib["System Libraries<br/>(IDA Pro itself)"]
    end
    
    Original --> Modified
    Original --> Extended
    Original --> Integrated
    Original --> Combined
    
    Original -.->|"Not based on"| Separate
    Original -.->|"Not based on"| Aggregate
    Original -.->|"Not based on"| SysLib
```

**Sources:** [LICENSE:72-76](), [LICENSE:210-216](), [LICENSE:223-231]()

### Section 5(c): Entire Work Requirement

Section 5(c) states:

> "You must license the entire work, as a whole, under this License to anyone who comes into possession of a copy."

**Practical Implications:**
- If you create a new analysis tool in `tools/new_tool.py` that imports IDA-Skill modules, it must be AGPL-3.0
- If you integrate IDA-Skill into a larger malware analysis platform, the entire platform must be AGPL-3.0
- You cannot combine IDA-Skill with proprietary code unless the result is also licensed under AGPL-3.0

**Sources:** [LICENSE:210-216]()

---

## Source Code Distribution Requirements

### Section 6: Conveying Non-Source Forms

When distributing IDA-Skill in compiled or binary form, you must also provide the "Corresponding Source":

```mermaid
graph LR
    subgraph "Distribution Methods"
        Physical["Physical Medium<br/>(USB Drive)"]
        Written["Written Offer<br/>(Valid 3+ Years)"]
        Network["Network Server<br/>Download"]
        P2P["Peer-to-Peer<br/>Transmission"]
    end
    
    subgraph "Corresponding Source Content"
        AllSource["All Source Files<br/>(*.py, *.md)"]
        ConfigFiles["config.json<br/>Template"]
        BuildScripts["Installation Scripts<br/>(if any)"]
        InterfaceDefs["Interface Definitions<br/>(if any)"]
    end
    
    Physical --> AllSource
    Written --> AllSource
    Network --> AllSource
    P2P --> AllSource
    
    AllSource --> ConfigFiles
    AllSource --> BuildScripts
    AllSource --> InterfaceDefs
```

**Sources:** [LICENSE:233-283]()

### What Must Be Included

The "Corresponding Source" for IDA-Skill includes:
- All Python source files: `init_analysis.py`, `exec_ida.py`, files in `tools/`
- Configuration templates: `config.json`
- Documentation: All `.md` files in `docs/`
- This LICENSE file itself

**Not included** (System Libraries exception):
- IDA Pro binary (`idat64.exe`) - this is a "Major Component" of the operating system's analysis tools
- Python interpreter
- Standard Python libraries

**Sources:** [LICENSE:111-133](), [LICENSE:233-283]()

---

## Warranty Disclaimer and Liability Limitation

### Section 15: No Warranty

The license explicitly disclaims all warranties:

> "THERE IS NO WARRANTY FOR THE PROGRAM, TO THE EXTENT PERMITTED BY APPLICABLE LAW."

This means:
- No guarantee that `init_analysis.py` will successfully analyze any given binary
- No guarantee that `tools/reai.py` will provide accurate function analysis
- No guarantee that `tools/findcrypt.py` will detect all cryptographic constants
- All risk of quality and performance is with the user

**Sources:** [LICENSE:587-597]()

### Section 16: No Liability

> "IN NO EVENT... WILL ANY COPYRIGHT HOLDER... BE LIABLE TO YOU FOR DAMAGES"

This includes:
- Loss of data from faulty analysis scripts
- Inaccurate results from REAI leading to incorrect conclusions
- Failure of tools to integrate with IDA Pro
- Any consequential damages from using IDA-Skill

**Sources:** [LICENSE:598-608]()

---

## License Compatibility

### Compatible with GPL-3.0

Section 13 explicitly permits combining AGPL-3.0 works with GPL-3.0 works:

```mermaid
graph LR
    AGPLWork["IDA-Skill<br/>(AGPL-3.0)"]
    GPLWork["GPL-3.0 Library"]
    Combined["Combined Work"]
    
    AGPLWork --> Combined
    GPLWork --> Combined
    
    Combined --> AGPLPart["IDA-Skill Components<br/>Remain AGPL-3.0"]
    Combined --> GPLPart["GPL Components<br/>Remain GPL-3.0"]
    
    Combined --> NetworkReq["Network Server Provision<br/>Applies to Entire Work"]
```

**Sources:** [LICENSE:553-560]()

### Incompatible Licenses

AGPL-3.0 is **incompatible** with:
- Proprietary licenses
- Apache 2.0 (patent clause conflict)
- GPL-2.0 (version incompatibility)
- Any license with additional restrictions beyond AGPL-3.0

**Sources:** [LICENSE:331-394]()

---

## Termination Conditions

### Section 8: Automatic Termination

Your rights under the license automatically terminate if you:
1. Propagate or modify IDA-Skill in violation of the license
2. Fail to provide source code when required
3. Add further restrictions beyond those in AGPL-3.0

```mermaid
graph TD
    Violation["License Violation<br/>Detected"]
    
    AutoTerm["Automatic Termination<br/>of Rights"]
    
    CeaseViolation["Cease All Violations"]
    
    Provisional["License Reinstated<br/>Provisionally"]
    
    Wait60["Copyright Holder<br/>Has 60 Days to Object"]
    
    Permanent1["Permanent Reinstatement<br/>(No Objection)"]
    
    FirstTime["First Violation<br/>from This Holder"]
    
    Cure30["Cure Within<br/>30 Days"]
    
    Permanent2["Permanent Reinstatement<br/>(Cured)"]
    
    Violation --> AutoTerm
    AutoTerm --> CeaseViolation
    CeaseViolation --> Provisional
    Provisional --> Wait60
    Wait60 --> Permanent1
    
    AutoTerm --> FirstTime
    FirstTime --> Cure30
    Cure30 --> Permanent2
```

**Sources:** [LICENSE:395-421]()

---

## Patent Provisions

### Section 11: Patent License Grant

Each contributor to IDA-Skill grants:
- Non-exclusive, worldwide, royalty-free patent license
- Under the contributor's essential patent claims
- To make, use, sell, modify, and propagate IDA-Skill

This protects users from patent claims by contributors.

### Discriminatory Patent Licenses Prohibited

You cannot:
- Convey IDA-Skill while subject to a discriminatory patent license
- Make payment arrangements with software distributors that grant discriminatory patent licenses

**Sources:** [LICENSE:459-527]()

---

## Applying the License to Contributions

If you create new tools for IDA-Skill or modify existing components, follow these steps:

### 1. Add Copyright Notice to Each File

```python
# Example for new file: tools/my_new_tool.py
"""
IDA-Skill Custom Analysis Tool
Copyright (C) 2024 Your Name

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as published
by the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License
along with this program. If not, see <https://www.gnu.org/licenses/>.
"""
```

**Sources:** [LICENSE:621-647]()

### 2. State Modifications Prominently

For modifications to existing files (e.g., `tools/reai.py`), add:

```python
# Modified by Your Name on 2024-01-15
# Changes: Added support for new LLM provider
```

**Sources:** [LICENSE:202-203]()

### 3. Maintain License Notices

Keep all existing license notices intact when modifying files.

**Sources:** [LICENSE:188-190]()

---

## Compliance Checklist

Use this table to verify AGPL-3.0 compliance for different IDA-Skill usage scenarios:

| Action | Requirements | Status |
|--------|-------------|--------|
| Use locally for personal analysis | None | ✓ Always compliant |
| Modify for personal use (no distribution) | None | ✓ Always compliant |
| Distribute modified `init_analysis.py` | Include LICENSE, provide source | ⚠️ Verify source provided |
| Deploy IDA-Skill on analysis server for team | None (internal use) | ✓ Compliant if no external access |
| Offer IDA-Skill as cloud service to external users | Provide source download mechanism | ⚠️ Verify Section 13 compliance |
| Combine IDA-Skill with proprietary tool | License entire work under AGPL-3.0 or keep separate | ⚠️ Verify separation |
| Create new tool in `tools/` directory | License new tool under AGPL-3.0 | ⚠️ Verify license header |

**Sources:** [LICENSE:1-662]()

---

## Additional Resources

- Full license text: [LICENSE:1-662]()
- Official AGPL-3.0 page: https://www.gnu.org/licenses/agpl-3.0.html
- GNU licenses FAQ: https://www.gnu.org/licenses/gpl-faq.html
- AGPL vs GPL comparison: [LICENSE:37-48]()

For questions about applying the license to your use case, consult the Free Software Foundation's licensing resources or seek legal counsel.

**Sources:** [LICENSE:1-662]()