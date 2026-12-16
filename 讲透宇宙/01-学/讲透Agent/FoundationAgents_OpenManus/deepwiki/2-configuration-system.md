<!-- source: DeepWiki mcp.deepwiki.com · repo FoundationAgents/OpenManus · page 2 Configuration System · fetched 2026-11-13 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/config.py](app/config.py)
- [config/config.example-daytona.toml](config/config.example-daytona.toml)
- [config/config.example-model-jiekouai.toml](config/config.example-model-jiekouai.toml)
- [config/config.example.toml](config/config.example.toml)

</details>



The Configuration System in OpenManus manages all runtime parameters through a centralized `config.toml` file and a singleton `Config` class. This system handles LLM provider settings, browser configurations, search engine preferences, sandbox settings, MCP server connections, and multi-agent workflow options. All configuration values are validated using Pydantic models to ensure type safety and proper defaults.

For information about specific configuration subsections, see:
- Configuration architecture and loading patterns: Page 2.1
- LLM provider configuration details: Page 2.2
- Browser and search engine settings: Page 2.3
- Sandbox and MCP server configuration: Page 2.4

## Architecture Overview

The configuration system implements a thread-safe singleton pattern that loads settings from `config.toml` at initialization and exposes them through typed properties. The `Config` class serves as the single source of truth for all system parameters.

### Configuration System Structure

```mermaid
graph TB
    subgraph "Configuration Files"
        ConfigTOML["config.toml<br/>(Primary)"]
        ExampleTOML["config.example.toml<br/>(Fallback)"]
        MCPJSON["mcp.json<br/>(MCP Servers)"]
    end
    
    subgraph "Config Singleton (app/config.py)"
        ConfigClass["Config<br/>━━━━━━━━━━━━<br/>+ _instance<br/>+ _lock<br/>+ _initialized<br/>+ _config: AppConfig"]
        
        LoadMethods["Loading Methods<br/>━━━━━━━━━━━━<br/>+ _get_config_path()<br/>+ _load_config()<br/>+ _load_initial_config()"]
        
        Properties["Properties<br/>━━━━━━━━━━━━<br/>+ llm<br/>+ sandbox<br/>+ browser_config<br/>+ search_config<br/>+ mcp_config<br/>+ run_flow_config<br/>+ workspace_root<br/>+ root_path"]
    end
    
    subgraph "Pydantic Models (app/config.py)"
        AppConfig["AppConfig<br/>━━━━━━━━━━━━<br/>+ llm: Dict[str, LLMSettings]<br/>+ sandbox: SandboxSettings<br/>+ browser_config: BrowserSettings<br/>+ search_config: SearchSettings<br/>+ mcp_config: MCPSettings<br/>+ run_flow_config: RunflowSettings<br/>+ daytona_config: DaytonaSettings"]
        
        LLMSettings["LLMSettings<br/>━━━━━━━━━━━━<br/>+ model: str<br/>+ base_url: str<br/>+ api_key: str<br/>+ max_tokens: int<br/>+ temperature: float<br/>+ api_type: str<br/>+ api_version: str"]
        
        BrowserSettings["BrowserSettings<br/>━━━━━━━━━━━━<br/>+ headless: bool<br/>+ disable_security: bool<br/>+ extra_chromium_args: List[str]<br/>+ chrome_instance_path: str<br/>+ wss_url: str<br/>+ cdp_url: str<br/>+ proxy: ProxySettings"]
        
        OtherModels["Other Models:<br/>━━━━━━━━━━━━<br/>SearchSettings<br/>SandboxSettings<br/>DaytonaSettings<br/>MCPSettings<br/>RunflowSettings<br/>ProxySettings"]
    end
    
    subgraph "Consumers"
        Agents["Agent Classes<br/>━━━━━━━━━━━━<br/>Manus<br/>BrowserAgent<br/>MCPAgent<br/>SandboxManus<br/>DataAnalysis"]
        
        LLMClass["LLM Class<br/>━━━━━━━━━━━━<br/>__init__(config_name)"]
        
        Tools["Tool Classes<br/>━━━━━━━━━━━━<br/>BrowserUseTool<br/>WebSearch<br/>SandboxToolsBase"]
        
        EntryPoints["Entry Points<br/>━━━━━━━━━━━━<br/>main.py<br/>run_mcp.py<br/>run_flow.py"]
    end
    
    ConfigTOML -->|"1. Read TOML"| LoadMethods
    ExampleTOML -.->|"Fallback if config.toml missing"| LoadMethods
    MCPJSON -->|"MCPSettings.load_server_config()"| LoadMethods
    
    LoadMethods -->|"2. Parse & Validate"| AppConfig
    
    AppConfig --> LLMSettings
    AppConfig --> BrowserSettings
    AppConfig --> OtherModels
    
    LoadMethods -->|"3. Store"| ConfigClass
    ConfigClass -->|"4. Expose via properties"| Properties
    
    Properties -->|"config.llm"| LLMClass
    Properties -->|"config.browser_config"| Tools
    Properties -->|"config.search_config"| Tools
    Properties -->|"config.mcp_config"| Agents
    Properties -->|"config.run_flow_config"| EntryPoints
    Properties -->|"config.sandbox"| Tools
    Properties -->|"config.daytona"| Agents
    
    Agents -->|"Import: from app.config import config"| ConfigClass
    LLMClass -->|"Import: from app.config import config"| ConfigClass
    Tools -->|"Import: from app.config import config"| ConfigClass
    EntryPoints -->|"Import: from app.config import config"| ConfigClass
```

**Sources:** [app/config.py:197-372](), [config/config.example.toml:1-114]()

### Singleton Pattern Implementation

The `Config` class uses thread-safe lazy initialization with double-checked locking to ensure only one instance exists across the application:

```mermaid
sequenceDiagram
    participant Thread1
    participant Thread2
    participant ConfigClass as "Config Class"
    participant Lock as "_lock"
    participant Instance as "_instance"
    
    Thread1->>ConfigClass: config = Config()
    ConfigClass->>ConfigClass: Check _instance is None
    ConfigClass->>Lock: Acquire lock
    Lock-->>ConfigClass: Lock acquired
    ConfigClass->>ConfigClass: Double-check _instance
    ConfigClass->>Instance: Create new Config instance
    ConfigClass->>ConfigClass: _load_initial_config()
    ConfigClass->>ConfigClass: Set _initialized = True
    ConfigClass->>Lock: Release lock
    ConfigClass-->>Thread1: Return instance
    
    Thread2->>ConfigClass: config = Config()
    ConfigClass->>ConfigClass: Check _instance is None
    Note over ConfigClass: _instance already exists
    ConfigClass-->>Thread2: Return existing instance
```

**Sources:** [app/config.py:197-216]()

## Configuration File Structure

The primary configuration file is `config.toml`, located at `config/config.toml`. If this file does not exist, the system falls back to `config/config.example.toml`.

### TOML Sections and Hierarchy

| Section | Purpose | Pydantic Model | Details |
|---------|---------|----------------|---------|
| `[llm]` | Base LLM settings for all agents | `LLMSettings` | Page 2.2 |
| `[llm.vision]` | Override for vision-capable models | `LLMSettings` | Page 2.2 |
| `[llm.*]` | Custom named configurations | `LLMSettings` | Page 2.2 |
| `[browser]` | Browser automation settings | `BrowserSettings` | Page 2.3 |
| `[browser.proxy]` | Proxy configuration for browser | `ProxySettings` | Page 2.3 |
| `[search]` | Web search engine preferences | `SearchSettings` | Page 2.3 |
| `[sandbox]` | Local Docker sandbox settings | `SandboxSettings` | Page 2.4 |
| `[daytona]` | Daytona cloud sandbox settings | `DaytonaSettings` | Page 2.4 |
| `[mcp]` | MCP server reference | `MCPSettings` | Page 2.4 |
| `[runflow]` | Multi-agent workflow flags | `RunflowSettings` | Page 2.4 |

**Sources:** [config/config.example.toml:1-114](), [app/config.py:19-192]()

### File Resolution Logic

```mermaid
graph LR
    Start["Application Start"] --> GetPath["Config._get_config_path()"]
    GetPath --> CheckConfig{"config/config.toml<br/>exists?"}
    CheckConfig -->|Yes| UseConfig["Use config.toml"]
    CheckConfig -->|No| CheckExample{"config/config.example.toml<br/>exists?"}
    CheckExample -->|Yes| UseExample["Use config.example.toml"]
    CheckExample -->|No| Error["Raise FileNotFoundError"]
    
    UseConfig --> Load["Config._load_config()"]
    UseExample --> Load
    Load --> Parse["tomllib.load()"]
    Parse --> Return["Return dict"]
```

**Sources:** [app/config.py:218-231]()

## Pydantic Validation Models

All configuration sections are validated through Pydantic `BaseModel` subclasses, providing type checking, default values, and documentation.

### Core Model Relationships

```mermaid
classDiagram
    class BaseModel {
        <<pydantic>>
    }
    
    class AppConfig {
        +Dict[str, LLMSettings] llm
        +SandboxSettings sandbox
        +BrowserSettings browser_config
        +SearchSettings search_config
        +MCPSettings mcp_config
        +RunflowSettings run_flow_config
        +DaytonaSettings daytona_config
    }
    
    class LLMSettings {
        +str model
        +str base_url
        +str api_key
        +int max_tokens
        +int max_input_tokens
        +float temperature
        +str api_type
        +str api_version
    }
    
    class BrowserSettings {
        +bool headless
        +bool disable_security
        +List[str] extra_chromium_args
        +str chrome_instance_path
        +str wss_url
        +str cdp_url
        +ProxySettings proxy
        +int max_content_length
    }
    
    class SearchSettings {
        +str engine
        +List[str] fallback_engines
        +int retry_delay
        +int max_retries
        +str lang
        +str country
    }
    
    class MCPSettings {
        +str server_reference
        +Dict[str, MCPServerConfig] servers
        +load_server_config() Dict
    }
    
    class MCPServerConfig {
        +str type
        +str url
        +str command
        +List[str] args
    }
    
    class RunflowSettings {
        +bool use_data_analysis_agent
    }
    
    class SandboxSettings {
        +bool use_sandbox
        +str image
        +str work_dir
        +str memory_limit
        +float cpu_limit
        +int timeout
        +bool network_enabled
    }
    
    class DaytonaSettings {
        +str daytona_api_key
        +str daytona_server_url
        +str daytona_target
        +str sandbox_image_name
        +str sandbox_entrypoint
        +str VNC_password
    }
    
    class ProxySettings {
        +str server
        +str username
        +str password
    }
    
    BaseModel <|-- AppConfig
    BaseModel <|-- LLMSettings
    BaseModel <|-- BrowserSettings
    BaseModel <|-- SearchSettings
    BaseModel <|-- MCPSettings
    BaseModel <|-- MCPServerConfig
    BaseModel <|-- RunflowSettings
    BaseModel <|-- SandboxSettings
    BaseModel <|-- DaytonaSettings
    BaseModel <|-- ProxySettings
    
    AppConfig --> LLMSettings
    AppConfig --> BrowserSettings
    AppConfig --> SearchSettings
    AppConfig --> MCPSettings
    AppConfig --> RunflowSettings
    AppConfig --> SandboxSettings
    AppConfig --> DaytonaSettings
    BrowserSettings --> ProxySettings
    MCPSettings --> MCPServerConfig
```

**Sources:** [app/config.py:19-192]()

### Field Validation and Defaults

Each Pydantic model uses `Field()` descriptors to specify defaults and descriptions:

| Model | Key Fields with Defaults |
|-------|--------------------------|
| `LLMSettings` | `max_tokens=4096`, `temperature=1.0`, `max_input_tokens=None` |
| `BrowserSettings` | `headless=False`, `disable_security=True`, `max_content_length=2000` |
| `SearchSettings` | `engine="Google"`, `fallback_engines=["DuckDuckGo", "Baidu", "Bing"]`, `retry_delay=60`, `max_retries=3` |
| `SandboxSettings` | `use_sandbox=False`, `image="python:3.12-slim"`, `memory_limit="512m"`, `timeout=300` |
| `RunflowSettings` | `use_data_analysis_agent=False` |

**Sources:** [app/config.py:19-125]()

## Configuration Loading Lifecycle

The configuration loading process involves multiple stages: file resolution, TOML parsing, inheritance handling, and Pydantic validation.

### Loading Sequence

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Config as "Config Singleton"
    participant FS as "File System"
    participant TOML as "tomllib"
    participant Pydantic as "Pydantic Models"
    
    App->>Config: Import: from app.config import config
    Config->>Config: __new__() - Check _instance
    Config->>Config: __init__() - Check _initialized
    Config->>Config: _load_initial_config()
    
    Config->>Config: _get_config_path()
    Config->>FS: Check config/config.toml exists
    alt config.toml exists
        FS-->>Config: config.toml path
    else config.toml missing
        Config->>FS: Check config/config.example.toml exists
        FS-->>Config: config.example.toml path
    end
    
    Config->>Config: _load_config()
    Config->>FS: Open config file
    FS-->>Config: File handle
    Config->>TOML: tomllib.load(f)
    TOML-->>Config: raw_config dict
    
    Config->>Config: Extract base [llm] section
    Config->>Config: Extract [llm.*] overrides
    Config->>Config: Build default_settings
    
    loop For each [llm.*] override
        Config->>Config: Merge with default_settings
    end
    
    Config->>Config: Process [browser] section
    alt [browser.proxy] exists
        Config->>Pydantic: ProxySettings(**proxy_config)
        Pydantic-->>Config: ProxySettings instance
    end
    Config->>Pydantic: BrowserSettings(**browser_config)
    Pydantic-->>Config: BrowserSettings instance
    
    Config->>Config: Process [search] section
    Config->>Pydantic: SearchSettings(**search_config)
    Pydantic-->>Config: SearchSettings instance
    
    Config->>Config: Process [sandbox] section
    Config->>Pydantic: SandboxSettings(**sandbox_config)
    Pydantic-->>Config: SandboxSettings instance
    
    Config->>Config: Process [daytona] section
    Config->>Pydantic: DaytonaSettings(**daytona_config)
    Pydantic-->>Config: DaytonaSettings instance
    
    Config->>Config: Process [mcp] section
    Config->>MCPSettings: load_server_config()
    MCPSettings->>FS: Read config/mcp.json
    FS-->>MCPSettings: MCP servers dict
    MCPSettings-->>Config: Dict[str, MCPServerConfig]
    Config->>Pydantic: MCPSettings(servers=...)
    Pydantic-->>Config: MCPSettings instance
    
    Config->>Config: Process [runflow] section
    Config->>Pydantic: RunflowSettings(**runflow_config)
    Pydantic-->>Config: RunflowSettings instance
    
    Config->>Pydantic: AppConfig(**config_dict)
    Pydantic->>Pydantic: Validate all fields
    Pydantic-->>Config: AppConfig instance
    
    Config->>Config: Store in self._config
    Config->>Config: Set _initialized = True
    
    Config-->>App: Singleton ready
```

**Sources:** [app/config.py:233-329]()

## LLM Configuration with Inheritance

The LLM configuration system implements an inheritance model where a base `[llm]` section provides defaults, and subsections like `[llm.vision]` or `[llm.fast]` override specific parameters. For complete details on LLM configuration, multi-provider support, and usage patterns, see Page 2.2.

### Inheritance Model

```mermaid
graph TB
    subgraph "config.toml Structure"
        BaseLLM["[llm]<br/>━━━━━━━━━━━━<br/>model = 'claude-3-7-sonnet'<br/>base_url = 'https://api.anthropic.com/v1/'<br/>api_key = 'YOUR_API_KEY'<br/>max_tokens = 8192<br/>temperature = 0.0"]
        
        VisionLLM["[llm.vision]<br/>━━━━━━━━━━━━<br/>model = 'claude-3-7-sonnet'<br/>← Inherits other fields"]
        
        CustomLLM["[llm.custom_name]<br/>━━━━━━━━━━━━<br/>api_type = 'ollama'<br/>model = 'llama3.2'<br/>base_url = 'http://localhost:11434/v1'<br/>← Inherits api_key, max_tokens, temperature"]
    end
    
    subgraph "Python Processing (_load_initial_config)"
        ExtractBase["Extract base_llm<br/>━━━━━━━━━━━━<br/>{k:v for k,v if not isinstance(v, dict)}"]
        
        ExtractOverrides["Extract llm_overrides<br/>━━━━━━━━━━━━<br/>{k:v for k,v if isinstance(v, dict)}"]
        
        BuildDefaults["Build default_settings<br/>━━━━━━━━━━━━<br/>model: base_llm.get('model')<br/>base_url: base_llm.get('base_url')<br/>api_key: base_llm.get('api_key')<br/>max_tokens: base_llm.get('max_tokens', 4096)<br/>temperature: base_llm.get('temperature', 1.0)<br/>api_type: base_llm.get('api_type', '')<br/>api_version: base_llm.get('api_version', '')"]
        
        MergeLoop["For each override:<br/>━━━━━━━━━━━━<br/>{**default_settings, **override_config}"]
    end
    
    subgraph "AppConfig.llm Dictionary"
        DefaultKey["'default': LLMSettings<br/>━━━━━━━━━━━━<br/>From base [llm] section"]
        
        VisionKey["'vision': LLMSettings<br/>━━━━━━━━━━━━<br/>Merged with defaults"]
        
        CustomKey["'custom_name': LLMSettings<br/>━━━━━━━━━━━━<br/>Merged with defaults"]
    end
    
    BaseLLM --> ExtractBase
    BaseLLM --> ExtractOverrides
    VisionLLM --> ExtractOverrides
    CustomLLM --> ExtractOverrides
    
    ExtractBase --> BuildDefaults
    BuildDefaults --> MergeLoop
    ExtractOverrides --> MergeLoop
    
    BuildDefaults --> DefaultKey
    MergeLoop --> VisionKey
    MergeLoop --> CustomKey
```

**Sources:** [app/config.py:233-329](), [config/config.example.toml:2-56]()

### Usage in Code

Agents and tools access LLM configurations by name using `config.llm`:

```mermaid
graph LR
    ConfigLLM["config.llm<br/>Dict[str, LLMSettings]"] --> Default["'default'<br/>Used by most agents"]
    ConfigLLM --> Vision["'vision'<br/>Used for image analysis"]
    ConfigLLM --> Custom["'custom_name'<br/>Application-specific"]
    
    Default --> LLMInit["LLM('default')<br/>or<br/>LLM()"]
    Vision --> BrowserContext["BrowserContextHelper<br/>Uses vision model for<br/>screenshot analysis"]
    Custom --> AgentInit["Agent.__init__<br/>config_name='custom_name'"]
```

**Sources:** [app/config.py:332-333]()

### Multi-Provider Examples

The configuration system supports multiple LLM providers through the `api_type` field. See Page 2.2 for complete provider-specific configuration details.

| Provider | `api_type` | Key Configuration Fields |
|----------|------------|-------------------------|
| OpenAI | (default) | `model`, `base_url="https://api.openai.com/v1"`, `api_key` |
| Anthropic | (default) | `model`, `base_url="https://api.anthropic.com/v1/"`, `api_key` |
| Azure OpenAI | `"azure"` | `model`, `base_url` (includes deployment), `api_key`, `api_version` |
| AWS Bedrock | `"aws"` | `model` (Bedrock modelID), `api_key` (placeholder) |
| Ollama | `"ollama"` | `model`, `base_url="http://localhost:11434/v1"`, `api_key="ollama"` |
| Jiekou.AI | `"jiekou"` | `model`, `base_url="https://api.jiekou.ai/openai"`, `api_key` |

**Sources:** [config/config.example.toml:2-56](), [config/config.example-model-jiekouai.toml:1-18]()

## Browser Configuration

Browser settings control Playwright automation behavior, including headless mode, security features, and proxy settings. For complete browser configuration details and connection modes, see Page 2.3.

### BrowserSettings Structure

```mermaid
classDiagram
    class BrowserSettings {
        +bool headless
        +bool disable_security
        +List[str] extra_chromium_args
        +Optional[str] chrome_instance_path
        +Optional[str] wss_url
        +Optional[str] cdp_url
        +Optional[ProxySettings] proxy
        +int max_content_length
    }
    
    class ProxySettings {
        +str server
        +Optional[str] username
        +Optional[str] password
    }
    
    BrowserSettings --> ProxySettings
    
    note for BrowserSettings "Defaults:\nheadless=False\ndisable_security=True\nmax_content_length=2000"
    
    note for ProxySettings "Only created if\n[browser.proxy] section\nexists in config.toml"
```

**Sources:** [app/config.py:69-92]()

### Browser Configuration Loading

The browser configuration loading process includes special handling for nested proxy settings:

```mermaid
graph TB
    Start["Process [browser] section"] --> CheckExists{"browser_config<br/>exists?"}
    CheckExists -->|No| NoConfig["browser_settings = None"]
    CheckExists -->|Yes| ExtractProxy["Extract proxy_config<br/>from browser_config['proxy']"]
    
    ExtractProxy --> CheckProxy{"proxy_config exists<br/>and has 'server'?"}
    CheckProxy -->|Yes| CreateProxy["ProxySettings(<br/>server, username, password<br/>)"]
    CheckProxy -->|No| NoProxy["proxy_settings = None"]
    
    CreateProxy --> FilterParams["Filter valid browser params<br/>━━━━━━━━━━━━<br/>k in BrowserSettings.__annotations__"]
    NoProxy --> FilterParams
    
    FilterParams --> AddProxy{"proxy_settings<br/>exists?"}
    AddProxy -->|Yes| AddToParams["valid_browser_params['proxy']<br/>= proxy_settings"]
    AddProxy -->|No| CheckEmpty{"valid_browser_params<br/>is empty?"}
    AddToParams --> CreateBrowser["BrowserSettings(<br/>**valid_browser_params<br/>)"]
    
    CheckEmpty -->|Yes| NoConfig
    CheckEmpty -->|No| CreateBrowser
    
    CreateBrowser --> Store["browser_settings stored<br/>in AppConfig"]
    NoConfig --> Store
```

**Sources:** [app/config.py:251-282]()

### Connection Modes

The browser can connect in three ways:

| Mode | Configuration Field | Use Case |
|------|---------------------|----------|
| New Browser Instance | None | Default mode - launches new Chromium instance |
| Existing Chrome | `chrome_instance_path` | Connect to user's Chrome browser |
| WebSocket | `wss_url` | Connect to remote browser via WebSocket |
| CDP | `cdp_url` | Connect via Chrome DevTools Protocol |

**Sources:** [config/config.example.toml:58-72]()

## Search Configuration

Search settings define web search behavior, including engine selection, fallback order, and retry policies. For complete search configuration details and fallback mechanisms, see Page 2.3.

### SearchSettings Model

```mermaid
classDiagram
    class SearchSettings {
        +str engine
        +List[str] fallback_engines
        +int retry_delay
        +int max_retries
        +str lang
        +str country
    }
    
    note for SearchSettings "Defaults:\nengine='Google'\nfallback_engines=['DuckDuckGo', 'Baidu', 'Bing']\nretry_delay=60\nmax_retries=3\nlang='en'\ncountry='us'"
    
    class WebSearchTool {
        <<uses>>
        search(query)
    }
    
    SearchSettings --> WebSearchTool : "Accessed via\nconfig.search_config"
```

**Sources:** [app/config.py:39-61](), [config/config.example.toml:80-93]()

### Fallback Mechanism

The search system uses the configuration to implement a sophisticated fallback strategy:

```mermaid
graph TD
    Start["WebSearch.search(query)"] --> Primary["Try config.search_config.engine"]
    Primary -->|Success| Return["Return results"]
    Primary -->|Failure| Fallback["Try config.search_config.fallback_engines[0]"]
    Fallback -->|Success| Return
    Fallback -->|Failure| Next["Try next fallback engine"]
    Next -->|More engines| Fallback
    Next -->|All failed| Wait["Sleep config.search_config.retry_delay"]
    Wait --> CheckRetries{"retry_count <<br/>config.search_config.max_retries?"}
    CheckRetries -->|Yes| Primary
    CheckRetries -->|No| Error["Raise exception"]
```

**Sources:** [app/config.py:39-61]()

## Sandbox and Daytona Configuration

Two sandbox systems are supported: local Docker sandboxes and Daytona cloud sandboxes. For complete sandbox configuration details and usage patterns, see Page 2.4.

### SandboxSettings (Local Docker)

```mermaid
classDiagram
    class SandboxSettings {
        +bool use_sandbox
        +str image
        +str work_dir
        +str memory_limit
        +float cpu_limit
        +int timeout
        +bool network_enabled
    }
    
    note for SandboxSettings "Defaults:\nuse_sandbox=False\nimage='python:3.12-slim'\nwork_dir='/workspace'\nmemory_limit='512m'\ncpu_limit=1.0\ntimeout=300\nnetwork_enabled=False"
    
    class PythonExecute {
        <<uses>>
        execute(code)
    }
    
    SandboxSettings --> PythonExecute : "Controls execution<br/>environment"
```

**Sources:** [app/config.py:94-106](), [config/config.example.toml:96-104]()

### DaytonaSettings (Cloud Sandboxes)

```mermaid
classDiagram
    class DaytonaSettings {
        +str daytona_api_key
        +Optional[str] daytona_server_url
        +Optional[str] daytona_target
        +Optional[str] sandbox_image_name
        +Optional[str] sandbox_entrypoint
        +Optional[str] VNC_password
    }
    
    note for DaytonaSettings "Defaults:\nserver_url='https://app.daytona.io/api'\ntarget='us'\nimage='whitezxj/sandbox:0.1.0'\nVNC_password='123456'"
    
    class SandboxManus {
        <<uses>>
        initialize_sandbox_tools()
    }
    
    class SandboxToolsBase {
        <<uses>>
        _ensure_sandbox()
    }
    
    DaytonaSettings --> SandboxManus : "Accessed via\nconfig.daytona"
    DaytonaSettings --> SandboxToolsBase : "Accessed via\nconfig.daytona"
```

**Sources:** [app/config.py:108-125](), [config/config.example-daytona.toml:98-106]()

## MCP Configuration

MCP settings define the reference to the local MCP server module and load external server configurations from `mcp.json`. For complete MCP configuration details and server setup, see Page 2.4.

### MCPSettings and Loading

```mermaid
graph TB
    subgraph "config.toml"
        MCPSection["[mcp]<br/>━━━━━━━━━━━━<br/>server_reference = 'app.mcp.server'"]
    end
    
    subgraph "config/mcp.json"
        MCPJSON["&#123;<br/>  'mcpServers': &#123;<br/>    'server_id': &#123;<br/>      'type': 'sse',<br/>      'url': 'http://...'<br/>    &#125;<br/>  &#125;<br/>&#125;"]
    end
    
    subgraph "MCPSettings Class"
        ServerRef["server_reference: str"]
        Servers["servers: Dict[str, MCPServerConfig]"]
        LoadMethod["load_server_config()"]
    end
    
    subgraph "MCPServerConfig"
        Type["type: str<br/>(sse or stdio)"]
        URL["url: Optional[str]<br/>(for SSE)"]
        Command["command: Optional[str]<br/>(for stdio)"]
        Args["args: List[str]<br/>(for stdio)"]
    end
    
    MCPSection -->|"server_reference"| ServerRef
    MCPJSON -->|"Read JSON file"| LoadMethod
    LoadMethod -->|"Parse mcpServers"| Servers
    Servers --> Type
    Servers --> URL
    Servers --> Command
    Servers --> Args
```

**Sources:** [app/config.py:127-172](), [config/config.example.toml:106-109]()

### MCP JSON Loading Process

The `MCPSettings.load_server_config()` static method reads `config/mcp.json` and converts each server entry to an `MCPServerConfig` instance:

```mermaid
sequenceDiagram
    participant Init as "_load_initial_config()"
    participant MCP as "MCPSettings"
    participant FS as "File System"
    participant JSON as "json module"
    
    Init->>MCP: load_server_config()
    MCP->>FS: Check config/mcp.json exists
    alt mcp.json exists
        FS-->>MCP: File path
        MCP->>FS: Open file
        FS-->>MCP: File handle
        MCP->>JSON: json.load(f)
        JSON-->>MCP: data dict
        
        loop For each server in mcpServers
            MCP->>MCP: Create MCPServerConfig(<br/>type, url, command, args<br/>)
        end
        
        MCP-->>Init: Dict[server_id, MCPServerConfig]
    else mcp.json missing
        FS-->>MCP: None
        MCP-->>Init: Empty dict {}
    end
```

**Sources:** [app/config.py:148-171]()

### MCP Configuration Usage

Agents access MCP configuration to connect to servers:

| Consumer | Access Pattern | Purpose |
|----------|---------------|---------|
| `Manus` | `config.mcp_config.servers` | Auto-connect to configured MCP servers |
| `MCPAgent` | `config.mcp_config.servers` | Connect to all MCP servers at initialization |
| `SandboxManus` | `config.mcp_config.servers` | Connect to MCP servers in sandbox context |
| `run_mcp.py` | `config.mcp_config.server_reference` | Get module path for local MCP server |

**Sources:** [app/config.py:352-354]()

## Runflow Configuration

Runflow settings control multi-agent workflows, currently supporting the data analysis agent flag. For multi-agent workflow configuration details, see Page 2.4.

### RunflowSettings Model

```mermaid
classDiagram
    class RunflowSettings {
        +bool use_data_analysis_agent
    }
    
    note for RunflowSettings "Default:\nuse_data_analysis_agent=False"
    
    class RunFlowPy {
        <<entry point>>
        main()
    }
    
    class DataAnalysisAgent {
        <<agent>>
        Specialized for data tasks
    }
    
    RunflowSettings --> RunFlowPy : "Accessed in\nrun_flow.py"
    RunFlowPy -.->|"Conditionally creates"| DataAnalysisAgent
```

**Sources:** [app/config.py:63-67](), [config/config.example.toml:110-114]()

The `use_data_analysis_agent` flag determines whether the `DataAnalysis` agent is added to the multi-agent workflow in `run_flow.py`.

## Global Configuration Access

The configuration singleton is imported throughout the codebase using a consistent pattern:

```python
from app.config import config

# Access properties
llm_settings = config.llm["default"]
browser_cfg = config.browser_config
search_cfg = config.search_config
```

### Property Access Methods

| Property | Return Type | Purpose |
|----------|------------|---------|
| `config.llm` | `Dict[str, LLMSettings]` | All LLM configurations by name |
| `config.sandbox` | `SandboxSettings` | Local Docker sandbox settings |
| `config.daytona` | `DaytonaSettings` | Daytona cloud sandbox settings |
| `config.browser_config` | `Optional[BrowserSettings]` | Browser automation settings |
| `config.search_config` | `Optional[SearchSettings]` | Web search settings |
| `config.mcp_config` | `MCPSettings` | MCP server configuration |
| `config.run_flow_config` | `RunflowSettings` | Multi-agent workflow settings |
| `config.workspace_root` | `Path` | Workspace directory path |
| `config.root_path` | `Path` | Project root directory path |

**Sources:** [app/config.py:331-369]()

### Path Constants

The config module also provides path constants used throughout the application:

```python
PROJECT_ROOT = get_project_root()  # /path/to/OpenManus
WORKSPACE_ROOT = PROJECT_ROOT / "workspace"  # /path/to/OpenManus/workspace
```

**Sources:** [app/config.py:10-17]()

---

