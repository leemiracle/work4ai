<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Mini-Agent · page 7 Configuration Reference · fetched 2026-12-14 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/config.py](mini_agent/config.py)
- [mini_agent/config/config-example.yaml](mini_agent/config/config-example.yaml)

</details>



## Purpose and Scope

This page provides a high-level reference for Mini Agent's configuration system, including the configuration files, their locations, and the overall object structure. Mini Agent uses a hierarchical configuration system with three primary files that control different aspects of the agent's behavior:

- `config.yaml` - Core agent, LLM, and tool settings.
- `mcp.json` - Model Context Protocol (MCP) tool server definitions.
- `system_prompt.md` - Agent system prompt and behavior instructions.

For detailed information about specific configuration aspects:
- For the configuration loading mechanism and `Config` class structure, see [Configuration System](#7.1).
- For complete `config.yaml` options documentation, see [config.yaml Reference](#7.2).
- For MCP server configuration and transport types, see [MCP Configuration](#7.3).
- For customizing agent behavior and placeholder injection, see [System Prompt Customization](#7.4).

Sources: [mini_agent/config.py:1-221](), [mini_agent/config/config-example.yaml:1-61]()

## Configuration Files Overview

Mini Agent's configuration system uses three files that work together to define the agent's capabilities and behavior:

| File | Purpose | Managed By | Location Priority |
|------|---------|------------|-------------------|
| `config.yaml` | Core configuration: API keys, model selection, tool toggles, agent limits | User required | Priority search (dev → user → package) |
| `mcp.json` | MCP server definitions with commands, arguments, and environment variables | User optional | Same directory as `config.yaml` |
| `system_prompt.md` | System prompt template defining agent personality and instructions | User customizable | Same directory as `config.yaml` |

All three files are typically located in the same directory, determined by the priority search mechanism.

**Configuration File Relationships**

```mermaid
graph TB
    subgraph "Configuration_Files" [Configuration Files]
        ConfigYAML["config.yaml"]
        McpJSON["mcp.json"]
        SystemPrompt["system_prompt.md"]
    end
    
    subgraph "Code_Entity_Space" [Code Entity Space: mini_agent/config.py]
        Config["class Config"]
        LLMConfig["class LLMConfig"]
        AgentConfig["class AgentConfig"]
        ToolsConfig["class ToolsConfig"]
        MCPConfig["class MCPConfig"]
        RetryConfig["class RetryConfig"]
    end
    
    subgraph "Runtime_Components" [Runtime Components]
        Agent["class Agent<br/>mini_agent/agent.py"]
        LLMWrapper["LLM Client Wrapper<br/>mini_agent/llm_wrapper.py"]
        MCPLoader["MCPServerConnection<br/>mini_agent/mcp_loader.py"]
    end
    
    ConfigYAML -->|"Config.from_yaml()"| Config
    Config --> LLMConfig
    Config --> AgentConfig
    Config --> ToolsConfig
    ToolsConfig --> MCPConfig
    LLMConfig --> RetryConfig
    
    McpJSON -.->|"Path from ToolsConfig.mcp_config_path"| MCPLoader
    SystemPrompt -.->|"Path from AgentConfig.system_prompt_path"| Agent
    
    Config -->|"Provides LLMConfig"| LLMWrapper
    Config -->|"Provides AgentConfig"| Agent
    Config -->|"Provides ToolsConfig"| MCPLoader
```

Sources: [mini_agent/config.py:66-164](), [mini_agent/config/config-example.yaml:1-61]()

## Configuration File Locations

Mini Agent searches for configuration files in a specific priority order. This allows developers to use local overrides without modifying the global user configuration or the default package settings.

**Priority Search Order**

```mermaid
graph TD
    Start([Configuration Load Request]) --> Search1{{"1. Development Config<br/>./mini_agent/config/"}}
    
    Search1 -->|"Exists"| LoadDev["Load from<br/>./mini_agent/config/"]
    Search1 -->|"Not Found"| Search2{{"2. User Config<br/>~/.mini-agent/config/"}}
    
    Search2 -->|"Exists"| LoadUser["Load from<br/>~/.mini-agent/config/"]
    Search2 -->|"Not Found"| Search3{{"3. Package Config<br/>&lt;package&gt;/mini_agent/config/"}}
    
    Search3 -->|"Exists"| LoadPkg["Load from<br/>&lt;package&gt;/mini_agent/config/"]
    Search3 -->|"Not Found"| Error["FileNotFoundError"]
    
    LoadDev --> Success([Configuration Loaded])
    LoadUser --> Success
    LoadPkg --> Success
```

**Implementation Details**

The priority search is implemented in the `Config.find_config_file()` method [mini_agent/config.py:177-206]():

1.  **Development Mode** (`./mini_agent/config/`): Highest priority. Used when running from the source repository [mini_agent/config.py:192-194]().
2.  **User Config** (`~/.mini-agent/config/`): Medium priority. Created by setup scripts for persistent user settings [mini_agent/config.py:197-199]().
3.  **Package Config** (`<package>/mini_agent/config/`): Lowest priority. Provides default fallback configuration bundled with the installation [mini_agent/config.py:202-204]().

Sources: [mini_agent/config.py:176-221](), [mini_agent/config/config-example.yaml:3-11]()

## Configuration Structure

The configuration is parsed into a hierarchy of Pydantic model classes defined in `mini_agent/config.py`.

### Configuration Sections

| Section | Class | Key Fields | Purpose |
|---------|-------|------------|---------|
| **LLM** | `LLMConfig` | `api_key`, `api_base`, `model`, `provider` | API credentials and model selection [mini_agent/config.py:22-30]() |
| **Agent** | `AgentConfig` | `max_steps`, `workspace_dir`, `system_prompt_path` | Execution limits and workspace paths [mini_agent/config.py:32-38]() |
| **Tools** | `ToolsConfig` | `enable_file_tools`, `enable_mcp`, `mcp_config_path` | Feature toggles for tool categories [mini_agent/config.py:48-64]() |
| **Retry** | `RetryConfig` | `max_retries`, `exponential_base` | LLM API call resilience settings [mini_agent/config.py:12-20]() |
| **MCP** | `MCPConfig` | `connect_timeout`, `execute_timeout` | Timeout settings for MCP servers [mini_agent/config.py:40-46]() |

Sources: [mini_agent/config.py:12-72](), [mini_agent/config/config-example.yaml:13-61]()

## Configuration Loading Process

The `Config.load()` method is the standard entry point for retrieving the active configuration.

**Loading Logic (Natural Language to Code Entity Mapping)**

```mermaid
flowchart TD
    Start([Start]) --> Load["Config.load()"]
    Load --> GetPath["Config.get_default_config_path()"]
    GetPath --> Find["Config.find_config_file('config.yaml')"]
    Find --> PathExists{Path found?}
    
    PathExists -- No --> Err[Raise FileNotFoundError]
    PathExists -- Yes --> FromYaml["Config.from_yaml(path)"]
    
    FromYaml --> Read["yaml.safe_load(f)"]
    Read --> ValidKey{api_key valid?}
    
    ValidKey -- No --> ValErr[Raise ValueError]
    ValidKey -- Yes --> Build[Instantiate Pydantic Models]
    
    Build --> Retry["RetryConfig(...)"]
    Build --> LLM["LLMConfig(...)"]
    Build --> Agent["AgentConfig(...)"]
    Build --> Tools["ToolsConfig(...)"]
    
    Retry --> LLM
    LLM --> Final["Config(llm, agent, tools)"]
    Agent --> Final
    Tools --> Final
    
    Final --> Return([Return Config Object])
```

Sources: [mini_agent/config.py:73-164]()

## Default Values Reference

Mini Agent provides defaults for most optional fields. If a field is omitted from `config.yaml`, these values are used:

| Field | Default |
|-------|---------|
| `api_base` | `"https://api.minimax.io"` |
| `model` | `"MiniMax-M2.5"` |
| `provider` | `"anthropic"` |
| `max_steps` | `50` |
| `workspace_dir` | `"./workspace"` |
| `enable_skills` | `true` |
| `connect_timeout` | `10.0` (seconds) |
| `execute_timeout` | `60.0` (seconds) |

Sources: [mini_agent/config.py:12-64](), [mini_agent/config/config-example.yaml:13-61]()

---

