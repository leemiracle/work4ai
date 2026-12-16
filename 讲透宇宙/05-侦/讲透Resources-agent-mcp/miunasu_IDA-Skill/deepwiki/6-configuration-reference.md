<!-- source: DeepWiki mcp.deepwiki.com · repo miunasu/IDA-Skill · page 6 Configuration Reference · fetched 2026-11-16 -->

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

