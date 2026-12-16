<!-- source: DeepWiki mcp.deepwiki.com · repo miunasu/IDA-Skill · page 3 Integrated Analysis Tools · fetched 2026-11-16 -->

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

