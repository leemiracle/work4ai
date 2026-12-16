# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

AIWriteX is an AI-powered automation system for WeChat Official Account content generation and publishing. This system combines multi-agent AI collaboration, real-time content acquisition, and automated publishing workflows to create timely, high-quality articles with professional formatting.

This document provides a high-level technical overview of the system architecture, core components, and execution modes. For detailed installation instructions, see [Installation and Dependencies](#2.1). For user interface guidance, see [Main Interface](#3.1). For AI agent implementation details, see [AI Content Generation](#4.1).

## System Architecture Overview

AIWriteX follows a layered architecture with distinct separation between user interface, AI processing, content acquisition, and publishing systems.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        MainGUI["MainGUI<br/>(PySimpleGUI)"]
        ConfigEditor["ConfigEditor<br/>(Settings Management)"]
        ArticleManager["ArticleManager<br/>(Content Management)"]
    end
    
    subgraph "Core AI Engine"
        CrewAIFramework["CrewAI Framework<br/>(Multi-Agent Orchestration)"]
        AIAgents["AI Agents<br/>(researcher, writer, auditor, designer)"]
        TaskPipeline["Task Pipeline<br/>(analyze → write → audit → publish)"]
    end
    
    subgraph "Content Acquisition"
        WebSearchSystem["Web Search System<br/>(Multi-engine search)"]
        HotNewsRetrieval["Hot News Retrieval<br/>(Platform topic extraction)"]
        AIPySearchService["AIPy Search Service<br/>(Enhanced AI search)"]
    end
    
    subgraph "Publishing Output"
        WeChatPublisher["WeChat Publisher<br/>(Official Account API)"]
        ImageGeneration["Image Generation<br/>(Ali/Picsum APIs)"]
        TemplateEngine["Template Engine<br/>(HTML formatting)"]
    end
    
    subgraph "Configuration Data"
        ConfigManagement["Config Management<br/>(config.yaml, aipyapp.toml)"]
        ArticleStorage["Article Storage<br/>(Generated content)"]
        LoggingSystem["Logging System<br/>(Operation tracking)"]
    end
    
    MainGUI --> CrewAIFramework
    MainGUI --> ConfigManagement
    ConfigEditor --> ConfigManagement
    ArticleManager --> ArticleStorage
    ArticleManager --> WeChatPublisher
    
    CrewAIFramework --> AIAgents
    CrewAIFramework --> TaskPipeline
    AIAgents --> WebSearchSystem
    AIAgents --> HotNewsRetrieval
    AIAgents --> AIPySearchService
    
    TaskPipeline --> WeChatPublisher
    TaskPipeline --> ImageGeneration
    TaskPipeline --> TemplateEngine
    TaskPipeline --> ArticleStorage
    
    ConfigManagement --> CrewAIFramework
    ConfigManagement --> WeChatPublisher
    ConfigManagement --> ImageGeneration
```

Sources: [README.md:1-277]()

### Core Processing Pipeline

```mermaid
sequenceDiagram
    participant main_py as "main.py"
    participant MainGUI as "MainGUI"
    participant config_yaml as "config.yaml"
    participant CrewAI as "CrewAI Framework"
    participant researcher as "researcher_agent"
    participant writer as "writer_agent"
    participant auditor as "auditor_agent"
    participant designer as "designer_agent"
    participant WeChat as "WeChat Publisher"
    participant article_storage as "Article Storage"
    
    main_py->>MainGUI: Initialize interface
    MainGUI->>config_yaml: Load configuration
    config_yaml-->>MainGUI: Return settings
    
    MainGUI->>CrewAI: Start content generation
    CrewAI->>researcher: Execute research task
    researcher-->>CrewAI: Topic analysis + references
    
    CrewAI->>writer: Execute writing task
    writer-->>CrewAI: Draft article content
    
    alt auditor enabled
        CrewAI->>auditor: Execute audit task
        auditor-->>CrewAI: Quality-reviewed content
    end
    
    CrewAI->>designer: Execute design task
    designer-->>CrewAI: Formatted HTML article
    
    CrewAI->>article_storage: Save article
    
    alt auto_publish enabled
        CrewAI->>WeChat: Publish article
        WeChat-->>MainGUI: Publication status
    else manual review
        CrewAI-->>MainGUI: Article ready for review
        MainGUI->>WeChat: Manual publish trigger
    end
```

Sources: [README.md:85-86](), [README.md:61]()

## Core Capabilities

### Content Acquisition and Processing

| Capability | Implementation | Configuration |
|------------|---------------|---------------|
| **Hot Topic Extraction** | Multi-platform aggregation from Weibo, Douyin, Zhihu | `platforms` weights in `config.yaml` |
| **Multi-Engine Search** | Baidu, Bing, 360, Sogou search integration | `use_search_service` flag |
| **AI-Enhanced Search** | AIPy service with caching and code generation | `aipyapp.toml` configuration |
| **Content Analysis** | CrewAI researcher agent with web scraping | `aipy_search_max_results`, `aipy_search_min_results` |

### AI Content Generation

| Component | Function | Configuration |
|-----------|----------|---------------|
| **researcher_agent** | Topic analysis and reference gathering | LLM model selection via `api.api_type` |
| **writer_agent** | Article content generation | `min_article_len`, `max_article_len` |
| **auditor_agent** | Quality review and refinement | `need_auditor` enable/disable |
| **designer_agent** | HTML formatting and template application | `use_template`, `template_category` |

### Publishing and Output

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| **WeChat API Integration** | Official Account publishing via API | `wechat.appid`, `wechat.appsecret` |
| **Image Generation** | Ali API or Picsum random images | `img_api.api_type` selection |
| **Template System** | Category-based HTML templates | `template`, `template_category` |
| **Batch Publishing** | Multiple account support with credentials | `wechat` array configuration |

Sources: [README.md:37-64](), [README.md:16-30]()

## Execution Modes

AIWriteX supports three distinct execution modes optimized for different user types and deployment scenarios.

### Mode Comparison

| Mode | Entry Point | Target Users | UI Available | Configuration Method |
|------|-------------|--------------|--------------|---------------------|
| **Development** | `python main.py -d` | Technical users | ✅ PySimpleGUI | File editing + UI |
| **Software** | `AIWriteX_Setup.exe` | Non-technical users | ✅ PySimpleGUI | UI only |
| **CLI** | `python -m src.ai_write_x.crew_main` | Server deployment | ❌ Command line | File editing only |

### Development Mode Features

- Full source code access for customization
- Debug logging and error tracking
- Template and configuration management via UI
- Article management and batch operations

### Software Mode Features

- Pre-compiled executable installation
- Simplified configuration through UI
- Automatic dependency management
- User-friendly error reporting

### CLI Mode Limitations

- No article management interface
- No template management interface
- No image management interface
- Direct CrewAI execution only

Sources: [README.md:77-87](), [README.md:88-99]()

## Key Technologies and Dependencies

### Core Frameworks

| Technology | Version | Purpose |
|------------|---------|---------|
| **CrewAI** | 0.102.0+ | Multi-agent AI orchestration |
| **PySimpleGUI** | 4.60.5+ | Desktop user interface |
| **AIPy** | 0.1.27+ | Enhanced search service |
| **Python** | 3.10+ | Runtime environment |

### AI Model Providers

The system supports multiple LLM providers through configurable API integration:

- **OpenRouter**: Multiple model access with free tier support
- **DeepSeek**: Direct API integration with custom LiteLLM wrapper
- **Other providers**: Extensible through `api.api_type` configuration

### Configuration Management

Configuration is managed through two primary files:

- **`config.yaml`**: Main system configuration including WeChat credentials, API settings, publishing preferences
- **`aipyapp.toml`**: AIPy service configuration for enhanced search capabilities

Sources: [README.md:3](), [README.md:35-72](), [README.md:254-261]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- aipy_work/.gitkeep
- main.py
- pyproject.toml
- requirements.txt

</details>



This document provides a comprehensive guide for setting up and running AIWriteX for the first time. It covers system requirements, installation basics, and the different execution modes available to users. 

For detailed installation instructions and dependency management, see [Installation and Dependencies](#2.1). For comprehensive information about running the application in specific modes, see [Running the Application](#2.2).

## Purpose and Scope

AIWriteX is an AI-powered content generation and publishing system that automates the creation of WeChat Official Account articles. This getting started guide will help you:

- Understand system requirements and prerequisites
- Set up the basic environment needed to run AIWriteX
- Choose the appropriate execution mode for your use case
- Complete your first successful application launch
- Understand the initial configuration needed

## System Requirements

AIWriteX requires a Windows environment with specific Python version constraints and administrative privileges for certain operations.

| Requirement | Specification |
|-------------|---------------|
| Operating System | Windows (required for WeChat API integration) |
| Python Version | 3.10 - 3.12 (as specified in [pyproject.toml:6]()) |
| Administrative Rights | Required for software mode execution |
| Internet Connection | Required for AI APIs and content acquisition |

## Quick Start Workflow

The following diagram shows the essential steps to get AIWriteX running from initial setup to first execution:

**Initial Setup and Launch Process**

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies<br/>requirements.txt"]
    B --> C{"Choose Execution Mode"}
    
    C --> D["Development Mode<br/>python main.py -d"]
    C --> E["Software Mode<br/>AIWriteX_Setup.exe"]
    C --> F["CLI Mode<br/>crew_main"]
    
    D --> G["MainGUI.gui_start()"]
    E --> H["admin_run()<br/>Privilege Check"]
    F --> I["CrewAI Direct"]
    
    G --> J["PySimpleGUI Interface"]
    H --> K["Elevated GUI Launch"]
    I --> L["Command Line Interface"]
    
    J --> M["Configure APIs & Settings"]
    K --> M
    L --> N["Direct AI Processing"]
    
    M --> O["Ready for Content Generation"]
    N --> O
```

Sources: [main.py:93-112](), [main.py:83](), [requirements.txt:1-14](), [pyproject.toml:6]()

## Execution Modes Overview

AIWriteX supports three distinct execution modes, each designed for different user scenarios and technical expertise levels.

**Execution Mode Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["main.py"]
        EXE["AIWriteX_Setup.exe"]
        CLI["crew_main"]
    end
    
    subgraph "Mode Detection Logic"
        ARGV["sys.argv Analysis<br/>main.py:106-112"]
        ADMIN["is_admin()<br/>main.py:86-90"]
        PRIV["admin_run()<br/>main.py:97-101"]
    end
    
    subgraph "Execution Paths"
        DEV["Development Mode<br/>run() main.py:93-94"]
        SOFT["Software Mode<br/>ShellExecuteW Elevation"]
        CREW["CLI Mode<br/>Direct CrewAI"]
    end
    
    subgraph "Core Components"
        GUI["MainGUI.gui_start()<br/>src.ai_write_x.gui.MainGUI"]
        CORE["CrewAI Engine"]
        CONFIG["Configuration System"]
    end
    
    MAIN --> ARGV
    EXE --> ADMIN
    
    ARGV --> DEV
    ADMIN --> PRIV
    PRIV --> SOFT
    CLI --> CREW
    
    DEV --> GUI
    SOFT --> GUI
    CREW --> CORE
    
    GUI --> CONFIG
    CORE --> CONFIG
```

Sources: [main.py:104-112](), [main.py:83](), [main.py:86-101]()

### Mode Selection Guide

| Mode | Command | Use Case | Technical Level |
|------|---------|----------|-----------------|
| Development | `python main.py -d` | Testing, debugging, development | High |
| Software | `AIWriteX_Setup.exe` | End-user operation, production use | Low |
| CLI | `crew_main` | Automated workflows, server deployment | Medium |

## First Run Setup

When launching AIWriteX for the first time, the system requires initial configuration before content generation can begin.

### Essential Configuration Elements

```mermaid
graph LR
    subgraph "Configuration Files"
        YAML["config.yaml<br/>Main Settings"]
        TOML["aipyapp.toml<br/>AIPy Configuration"]
        ENV[".env<br/>Sensitive Credentials"]
    end
    
    subgraph "Configuration Categories"
        API["API Keys<br/>LLM, Image, WeChat"]
        PLAT["Platform Settings<br/>Topic Sources"]
        SYS["System Settings<br/>Processing Options"]
        TEMP["Template Settings<br/>Article Formatting"]
    end
    
    subgraph "Runtime Components"
        CONFIG["Config Singleton<br/>Runtime Management"]
        GUI["ConfigEditor<br/>GUI Management"]
        VALID["Validation Logic"]
    end
    
    YAML --> CONFIG
    TOML --> CONFIG
    ENV --> CONFIG
    
    CONFIG --> API
    CONFIG --> PLAT
    CONFIG --> SYS
    CONFIG --> TEMP
    
    API --> VALID
    PLAT --> VALID
    SYS --> VALID
    TEMP --> VALID
    
    GUI --> CONFIG
    VALID --> GUI
```

Sources: [.gitignore:1](), [.gitignore:12](), [main.py:80]()

### Initial Launch Checklist

Before attempting content generation, ensure these components are properly configured:

1. **API Credentials**: LLM provider keys, WeChat Official Account credentials
2. **Content Sources**: Platform weights for hot topic acquisition  
3. **Publishing Settings**: Template preferences and output directories
4. **System Preferences**: Processing modes and automation levels

## Expected Behaviors on First Run

### Development Mode Launch
When running `python main.py -d`, the system bypasses administrative privilege checks and launches directly into the PySimpleGUI interface. This mode is intended for developers and provides immediate access to all features without elevation prompts.

### Software Mode Launch  
The executable version performs administrative privilege verification using [main.py:86-90]() and may prompt for elevation via [main.py:97-101](). This ensures proper system access for WeChat API integration and file system operations.

### Configuration State Detection
The application automatically detects missing or incomplete configuration files and guides users through the setup process via the `ConfigEditor` interface.

## Next Steps

After successfully launching AIWriteX:

1. **Complete Configuration**: Use the configuration editor to set up all required API keys and preferences. See [Configuration Management](#3.2) for detailed guidance.

2. **Explore the Interface**: Familiarize yourself with the main interface components and workflow. See [Main Interface](#3.1) for comprehensive usage instructions.

3. **Generate First Article**: Test the AI content generation pipeline with default settings. See [AI Content Generation](#4.1) for technical details on the process.

4. **Set Up Publishing**: Configure WeChat Official Account integration for automated publishing. See [WeChat Publishing System](#4.3) for implementation details.

The system is designed to provide immediate functionality after basic configuration, with advanced features available through progressive configuration and customization.

Sources: [main.py:1-113](), [requirements.txt:1-14](), [pyproject.toml:1-18](), [.gitignore:1-17]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- aipy_work/.gitkeep
- pyproject.toml
- requirements.txt

</details>



This document covers the installation requirements, dependencies, and setup procedures for AIWriteX. It provides the technical specifications needed to run the AI-powered WeChat content generation system, including Python version requirements, core dependencies, and installation methods.

For information about running the application after installation, see [Running the Application](#2.2). For development environment setup, see [Development Environment](#5.2).

## Python Version Requirements

AIWriteX requires Python version **3.10 or higher**, but **below 3.13**. This constraint is specified in [pyproject.toml:6]() and ensures compatibility with the CrewAI framework and other critical dependencies.

| Requirement | Version Range | Reason |
|-------------|---------------|---------|
| Python | `>=3.10,<3.13` | CrewAI framework compatibility |
| setuptools | `>=65.5.0` | Modern build system support |

**Sources:** [pyproject.toml:6]()

## Core Dependencies Architecture

The following diagram shows how the main dependencies map to AIWriteX's system components:

```mermaid
graph TB
    subgraph "UI_Layer" ["User Interface Layer"]
        PySimpleGUI["PySimpleGUI==4.60.5"]
    end
    
    subgraph "AI_Engine" ["AI Processing Engine"]
        crewai["crewai==0.102.0"]
        crewai_tools["crewai_tools==0.25.8"]
        pydantic["pydantic==2.10.5"]
    end
    
    subgraph "Content_Acquisition" ["Content Acquisition"]
        beautifulsoup4["beautifulsoup4==4.13.4"]
        Requests["Requests==2.32.3"]
        aipyapp["aipyapp==0.1.28"]
    end
    
    subgraph "AI_Services" ["AI Service APIs"]
        dashscope["dashscope==1.22.1"]
    end
    
    subgraph "Config_Management" ["Configuration & Data"]
        PyYAML["PyYAML==6.0.1"]
        tomlkit["tomlkit==0.13.2"]
        python_dateutil["python_dateutil==2.8.2"]
    end
    
    subgraph "System_Support" ["System Support"]
        Cython["Cython==3.0.0"]
        setuptools["setuptools==65.5.0"]
        rich["rich==14.0.0"]
    end
    
    PySimpleGUI --> MainGUI
    crewai --> CrewAI_Framework
    crewai_tools --> AI_Agents
    beautifulsoup4 --> Web_Scraping
    Requests --> HTTP_Requests
    aipyapp --> AIPy_Search
    dashscope --> Ali_LLM_API
    PyYAML --> config_yaml
    tomlkit --> aipyapp_toml
```

**Sources:** [requirements.txt:1-14](), [pyproject.toml:7]()

## Dependency Categories

### AI and Machine Learning
- **`crewai==0.102.0`** - Core multi-agent AI framework for orchestrating AI agents
- **`crewai_tools==0.25.8`** - Additional tools and utilities for CrewAI agents
- **`dashscope==1.22.1`** - Alibaba's AI service SDK for LLM integration
- **`pydantic==2.10.5`** - Data validation and serialization for AI agent communication

### User Interface
- **`PySimpleGUI==4.60.5`** - Desktop GUI framework for `MainGUI`, `ConfigEditor`, and `ArticleManager` classes

### Web and Content Processing
- **`beautifulsoup4==4.13.4`** - HTML parsing for web scraping and content extraction
- **`Requests==2.32.3`** - HTTP client for API calls and web requests
- **`aipyapp==0.1.28`** - Enhanced AI-powered search service integration

### Configuration and Data Management
- **`PyYAML==6.0.1`** - YAML parsing for `config.yaml` configuration files
- **`tomlkit==0.13.2`** - TOML parsing for `aipyapp.toml` configuration
- **`python_dateutil==2.8.2`** - Date/time processing for content scheduling

### System and Build Support
- **`Cython==3.0.0`** - Performance optimization for compute-intensive operations
- **`setuptools==65.5.0`** - Build system and package management
- **`rich==14.0.0`** - Enhanced console output and logging formatting

**Sources:** [requirements.txt:1-14]()

## Installation Methods

### Method 1: Using pip with requirements.txt

```bash
# Clone the repository
git clone https://github.com/iniwap/AIWriteX
cd AIWriteX

# Install dependencies
pip install -r requirements.txt
```

### Method 2: Using pip with pyproject.toml

```bash
# Install the package and dependencies
pip install -e .
```

### Method 3: Individual Package Installation

For debugging or selective installation:

```bash
pip install crewai==0.102.0 crewai_tools==0.25.8
pip install PySimpleGUI==4.60.5
pip install beautifulsoup4==4.13.4 Requests==2.32.3
pip install PyYAML==6.0.1 tomlkit==0.13.2
# ... continue with remaining packages
```

**Sources:** [requirements.txt:1-14](), [pyproject.toml:7]()

## Installation Flow and Verification

Installation Flow Diagram:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Pip as "pip"
    participant PyPI as "PyPI Registry"
    participant System as "Local System"
    
    User->>System: "Check Python version >=3.10,<3.13"
    System-->>User: "Version verified"
    
    User->>Pip: "pip install -r requirements.txt"
    Pip->>PyPI: "Download crewai==0.102.0"
    PyPI-->>Pip: "Package downloaded"
    Pip->>PyPI: "Download PySimpleGUI==4.60.5"
    PyPI-->>Pip: "Package downloaded"
    Pip->>PyPI: "Download remaining packages"
    PyPI-->>Pip: "All packages downloaded"
    
    Pip->>System: "Install all dependencies"
    System-->>Pip: "Installation complete"
    Pip-->>User: "Success: All packages installed"
    
    User->>System: "python -c 'import crewai, PySimpleGUI'"
    System-->>User: "Import verification passed"
```

### Verification Commands

After installation, verify the setup:

```bash
# Verify Python version
python --version

# Verify core imports
python -c "import crewai; print(crewai.__version__)"
python -c "import PySimpleGUI as sg; print(sg.version)"
python -c "import yaml, tomlkit, requests, bs4"
```

### Common Installation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `crewai` import fails | Python version < 3.10 | Upgrade Python to 3.10+ |
| `PySimpleGUI` display issues | Missing system GUI libraries | Install system GUI dependencies |
| `Cython` compilation errors | Missing build tools | Install build essentials/Visual Studio |
| `dashscope` authentication | Missing API credentials | Configure in `config.yaml` |

**Sources:** [pyproject.toml:6](), [requirements.txt:2](), [requirements.txt:9]()

## Project Scripts Configuration

The [pyproject.toml:9-14]() defines several entry point scripts that become available after installation:

- **`ai_write_x`** - Main application entry point (`ai_write_x.main:run`)
- **`run_crew`** - CrewAI execution entry point (`ai_write_x.main:run`)
- **`train`** - Model training script (`ai_write_x.main:train`)
- **`replay`** - Task replay functionality (`ai_write_x.main:replay`)
- **`test`** - Test suite runner (`ai_write_x.main:test`)

These scripts provide command-line access to different application modes after installation.

**Sources:** [pyproject.toml:9-14]()

---

# Page: Running the Application

# Running the Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- main.py

</details>



This document covers the different ways to start and execute AIWriteX, including development mode, software mode, and CLI mode. It explains the entry points, execution flows, and configuration requirements for each mode.

For information about configuring the application after startup, see [Configuration Management](#3.2). For details about the user interface once running, see [Main Interface](#3.1).

## Execution Modes Overview

AIWriteX supports three distinct execution modes, each designed for different user types and use cases:

| Mode | Target Users | Entry Point | GUI Available | Configuration Method |
|------|-------------|-------------|---------------|---------------------|
| **Development Mode** | Technical users, developers | `python main.py -d` | Yes | Direct file editing + GUI |
| **Software Mode** | Non-technical users | `AIWriteX_Setup.exe` | Yes | GUI only |
| **CLI Mode** | Automation, servers | `python -m src.ai_write_x.crew_main` | No | Direct file editing only |

### Mode Selection Logic

```mermaid
flowchart TD
    Start["Application Start"]
    CheckArgs["Check sys.argv length"]
    HasArgs{"len(sys.argv) > 1?"}
    CheckDFlag{"sys.argv[1] == '-d'?"}
    DevMode["Development Mode<br/>run()"]
    AdminMode["Admin Privilege Check<br/>admin_run()"]
    CheckAdmin{"is_admin()?"}
    DirectRun["Direct Execution<br/>run()"]
    ElevatePriv["Request Admin Privileges<br/>ctypes.windll.shell32.ShellExecuteW"]
    
    Start --> CheckArgs
    CheckArgs --> HasArgs
    HasArgs -->|Yes| CheckDFlag
    HasArgs -->|No| AdminMode
    CheckDFlag -->|Yes| DevMode
    CheckDFlag -->|No| AdminMode
    AdminMode --> CheckAdmin
    CheckAdmin -->|Yes| DirectRun
    CheckAdmin -->|No| ElevatePriv
    
    DevMode --> MainGUI["MainGUI.gui_start()"]
    DirectRun --> MainGUI
```

Sources: [main.py:104-112](), [main.py:86-112]()

## Development Mode

Development mode is designed for technical users who want full control over the environment and configuration.

### Prerequisites

Before running in development mode, ensure the following dependencies are installed:

```bash
pip install -r requirements.txt
pip install PySimpleGUI-4.60.5-py3-none-any.whl
```

### Configuration Requirements

Development mode requires manual configuration of two key files:

- **`config.yaml`**: Main application settings including WeChat credentials and API keys
- **`aipyapp.toml`**: AIPy search service configuration

Critical configuration items that must be set:
- WeChat Official Account `appid` and `appsecret`
- LLM provider API keys (OpenRouter, DeepSeek, etc.)

### Execution Commands

```bash
# With GUI interface (recommended)
python main.py -d

# Without GUI interface (CLI only)
python -m src.ai_write_x.crew_main
```

### Development Mode Entry Point

```mermaid
graph LR
    MainPy["main.py"]
    ArgParse["Argument Parsing<br/>sys.argv[1] == '-d'"]
    RunFunc["run() function"]
    MainGUI["MainGUI.gui_start()"]
    
    MainPy --> ArgParse
    ArgParse --> RunFunc
    RunFunc --> MainGUI
```

Sources: [main.py:107-108](), [main.py:93-94](), [README.md:77-86]()

## Software Mode

Software mode provides a packaged executable for non-technical users who prefer not to manage Python environments.

### Installation Process

1. Download `AIWriteX_Setup.exe` from the provided cloud storage links
2. Run the installer with administrative privileges
3. Launch the installed application

### Available Distributions

| Platform | Download Link | Extract Code | Version | Status |
|----------|---------------|--------------|---------|---------|
| 百度网盘 | [Download Link](https://pan.baidu.com/s/11MVGpnRPoBBcaSErA8DbpA) | itnx | V2.1.3 | ✅ Latest |
| 移动云盘 | [Download Link](https://caiyun.139.com/w/i/2oxwFrbm3E0qx) | mr8z | V2.1.3 | ✅ Latest |

### Configuration in Software Mode

Configuration is handled entirely through the GUI interface:
1. Open the application
2. Navigate to configuration management
3. Set required WeChat credentials and API keys
4. Click "开始执行" (Start Execution)

Sources: [README.md:88-99]()

## CLI Mode Execution

CLI mode runs the CrewAI engine directly without any user interface, suitable for server deployments and automation.

### Direct CLI Execution

```bash
python -m src.ai_write_x.crew_main
```

### CLI Mode Limitations

- **No UI interface**: All configuration must be done via direct file editing
- **No article management**: Cannot use built-in article, template, or image management features
- **Limited feedback**: Relies on console output and log files for status information

### CLI vs GUI Feature Comparison

```mermaid
graph TB
    subgraph CLI["CLI Mode (crew_main)"]
        CrewAICore["CrewAI Core Engine"]
        ConfigFiles["config.yaml<br/>aipyapp.toml"]
        LogOutput["Console & Log Output"]
    end
    
    subgraph GUI["GUI Mode (MainGUI)"]
        MainInterface["MainGUI Interface"]
        ConfigEditor["ConfigEditor"]
        ArticleManager["ArticleManager"]
        TemplateManager["TemplateManager"]
        CrewAIGUI["CrewAI Engine"]
    end
    
    ConfigFiles --> CrewAICore
    CrewAICore --> LogOutput
    
    MainInterface --> ConfigEditor
    MainInterface --> ArticleManager  
    MainInterface --> TemplateManager
    MainInterface --> CrewAIGUI
```

Sources: [README.md:86](), [README.md:109]()

## Administrative Privileges

### Privilege Requirements

The application requests administrative privileges in certain execution modes to ensure proper system access and file operations.

### Privilege Check Implementation

The `is_admin()` function determines current privilege level:

```python
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception as e:
        return False
```

### Privilege Elevation Process

When administrative privileges are required but not available, the application uses Windows shell elevation:

```mermaid
sequenceDiagram
    participant User as "User"
    participant App as "Application"
    participant System as "Windows Shell"
    
    User->>App: "Start Application"
    App->>App: "Check is_admin()"
    
    alt Admin privileges available
        App->>App: "run() directly"
    else Admin privileges needed
        App->>System: "ShellExecuteW with 'runas'"
        System->>User: "UAC Prompt"
        User->>System: "Approve/Deny"
        System->>App: "Restart with admin rights"
        App->>App: "run() with privileges"
    end
```

Sources: [main.py:86-101]()

## Application Startup Flow

### Complete Startup Sequence

```mermaid
flowchart TD
    Start["Application Start"]
    ImportModules["Import Dependencies<br/>PySimpleGUI, CrewAI, etc."]
    IORedirect["I/O Redirection Setup<br/>Handle --noconsole mode"]
    ArgCheck["Command Line Argument Check"]
    
    DevBranch["Development Mode<br/>-d flag"]
    SoftwareBranch["Software Mode<br/>No arguments"]
    
    PrivilegeCheck["Administrative Privilege Check<br/>is_admin()"]
    
    ElevatePriv["Request Privilege Elevation<br/>UAC Prompt"]
    DirectRun["Direct Execution"]
    
    GUIStart["MainGUI.gui_start()"]
    ConfigLoad["Load Configuration Files"]
    InterfaceRender["Render User Interface"]
    
    Start --> ImportModules
    ImportModules --> IORedirect
    IORedirect --> ArgCheck
    
    ArgCheck --> DevBranch
    ArgCheck --> SoftwareBranch
    
    DevBranch --> DirectRun
    SoftwareBranch --> PrivilegeCheck
    
    PrivilegeCheck -->|Admin Available| DirectRun
    PrivilegeCheck -->|Admin Needed| ElevatePriv
    ElevatePriv --> DirectRun
    
    DirectRun --> GUIStart
    GUIStart --> ConfigLoad
    ConfigLoad --> InterfaceRender
```

Sources: [main.py:104-112](), [main.py:56-77](), [main.py:83]()

## Execution Environment Setup

### I/O Redirection for GUI Mode

The application includes special handling for GUI execution environments where standard I/O streams may not be available:

```python
# Handle missing stdout/stderr in --noconsole mode
if sys.stdout is None or not hasattr(sys.stdout, "write"):
    sys.stdout = StringIO()
if sys.stderr is None or not hasattr(sys.stderr, "write"):
    sys.stderr = StringIO()
```

This prevents crashes when running in packaged software mode where console output streams are not available.

### OS Write Function Safety

To prevent file descriptor errors in GUI mode, the application wraps the `os.write` function:

```python
def safe_os_write(fd, data):
    try:
        return original_os_write(fd, data)
    except OSError as e:
        if e.errno == 9 and fd == 1:  # Bad file descriptor on stdout
            return len(data)  # Pretend write succeeded
        raise
```

Sources: [main.py:56-77]()

## Entry Point Summary

| Entry Method | Function Called | GUI Available | Admin Required | Use Case |
|--------------|-----------------|---------------|----------------|----------|
| `python main.py -d` | `run()` | Yes | No | Development |
| `python main.py` | `admin_run()` | Yes | Yes | Software testing |
| `AIWriteX_Setup.exe` | `admin_run()` | Yes | Yes | End user |
| `python -m src.ai_write_x.crew_main` | Direct CrewAI | No | No | Server/CLI |

The primary GUI interface is always accessed through `MainGUI.gui_start()`, which serves as the central hub for all application functionality including configuration management, article generation, and publishing workflows.

Sources: [main.py:93-112](), [README.md:77-99]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- src/ai_write_x/config/config.py
- src/ai_write_x/config/config.yaml
- src/ai_write_x/gui/ArticleManager.py
- src/ai_write_x/gui/ConfigEditor.py
- src/ai_write_x/gui/MainGUI.py
- src/ai_write_x/tools/wx_publisher.py

</details>



This document provides comprehensive guidance for end users on how to use AIWriteX's features and interfaces. It covers the main graphical user interface, configuration management, article management, and publishing workflows.

For technical architecture details, see [Architecture Overview](#5.1). For installation and setup instructions, see [Getting Started](#2). For configuration file reference, see [Configuration Reference](#6.1).

## Overview

AIWriteX provides three primary user interfaces for content generation and publishing:

- **Main Interface** (`MainGUI`) - Primary control center for content generation
- **Configuration Management** (`ConfigEditor`) - Settings and API configuration
- **Article Management** (`ArticleManager`) - Content review, editing, and publishing

## User Interface Architecture

The following diagram shows how users interact with the system through the main interface components:

```mermaid
graph TB
    User["User"]
    MainGUI["MainGUI<br/>(MainGUI.py)"]
    ConfigEditor["ConfigEditor<br/>(ConfigEditor.py)"]
    ArticleManager["ArticleManager<br/>(ArticleManager.py)"]
    
    subgraph "Core Operations"
        StartBtn["Start Execution<br/>(-START_BTN-)"]
        StopBtn["Stop Execution<br/>(-STOP_BTN-)"]
        TopicInput["Custom Topic<br/>(-TOPIC_INPUT-)"]
        TemplateSelect["Template Selection<br/>(-TEMPLATE_CATEGORY-)"]
    end
    
    subgraph "Configuration"
        ConfigMenu["Configuration Menu<br/>(配置管理)"]
        WeChatTab["WeChat Credentials<br/>(-TAB_WECHAT-)"]
        APITab["API Settings<br/>(-TAB_API-)"]
        BaseTab["Basic Settings<br/>(-TAB_BASE-)"]
    end
    
    subgraph "Article Management" 
        ArticleTable["Article Table<br/>(-TABLE-)"]
        PublishBtn["Publish Selected<br/>(-PUBLISH_SELECTED-)"]
        EditAction["Edit Action<br/>(编辑)"]
        PreviewAction["Preview Action<br/>(预览)"]
    end
    
    User --> MainGUI
    MainGUI --> ConfigEditor
    MainGUI --> ArticleManager
    
    MainGUI --> StartBtn
    MainGUI --> StopBtn
    MainGUI --> TopicInput
    MainGUI --> TemplateSelect
    
    ConfigEditor --> ConfigMenu
    ConfigEditor --> WeChatTab
    ConfigEditor --> APITab
    ConfigEditor --> BaseTab
    
    ArticleManager --> ArticleTable
    ArticleManager --> PublishBtn
    ArticleManager --> EditAction
    ArticleManager --> PreviewAction
```

Sources: [src/ai_write_x/gui/MainGUI.py:40-626](), [src/ai_write_x/gui/ConfigEditor.py:10-1096](), [src/ai_write_x/gui/ArticleManager.py:25-774]()

## Main Interface Workflow

The primary user workflow follows this sequence through the `MainGUI` class:

```mermaid
sequenceDiagram
    participant User as "User"
    participant MainGUI as "MainGUI"
    participant Config as "Config.get_instance()"
    participant CrewThread as "crew_thread"
    participant UpdateQueue as "update_queue"
    
    User->>MainGUI: Launch Application
    MainGUI->>Config: load_config()
    Config-->>MainGUI: Configuration loaded
    
    User->>MainGUI: Configure custom topic (-CUSTOM_TOPIC-)
    MainGUI->>MainGUI: Enable/disable input fields
    
    User->>MainGUI: Select template category (-TEMPLATE_CATEGORY-)
    MainGUI->>MainGUI: Update template options
    
    User->>MainGUI: Click Start (-START_BTN-)
    MainGUI->>Config: validate_config()
    Config-->>MainGUI: Validation result
    
    MainGUI->>CrewThread: Start ai_write_x_main()
    MainGUI->>MainGUI: Disable start button
    
    loop Content Generation
        CrewThread->>UpdateQueue: Send progress updates
        MainGUI->>UpdateQueue: process_queue()
        UpdateQueue-->>MainGUI: Display status updates
    end
    
    CrewThread-->>MainGUI: Task completion
    MainGUI->>MainGUI: Enable start button
```

Sources: [src/ai_write_x/gui/MainGUI.py:432-515](), [src/ai_write_x/gui/MainGUI.py:301-361]()

### Key Interface Elements

| Element | Key | Purpose |
|---------|-----|---------|
| Custom Topic Input | `-TOPIC_INPUT-` | Manual topic specification |
| Template Category | `-TEMPLATE_CATEGORY-` | Template category selection |
| Template Selection | `-TEMPLATE-` | Specific template choice |
| Reference URLs | `-URLS_INPUT-` | Article reference links |
| Reference Ratio | `-REFERENCE_RATIO-` | Content borrowing percentage |
| Start Button | `-START_BTN-` | Begin content generation |
| Stop Button | `-STOP_BTN-` | Terminate running task |
| Status Display | `-STATUS-` | Real-time log output |

Sources: [src/ai_write_x/gui/MainGUI.py:79-231]()

## Configuration Management

The `ConfigEditor` provides tabbed configuration management across six categories:

### Configuration Tab Structure

```mermaid
graph TB
    ConfigEditor["ConfigEditor"]
    
    subgraph "Configuration Tabs"
        BaseTab["Base Settings<br/>(-TAB_BASE-)"]
        PlatformTab["Hot Search Platforms<br/>(-TAB_PLATFORM-)"]
        WeChatTab["WeChat Credentials<br/>(-TAB_WECHAT-)"]
        APITab["LLM API Settings<br/>(-TAB_API-)"]
        ImgAPITab["Image API Settings<br/>(-TAB_IMG_API-)"]
        AIPyTab["AIPy Configuration<br/>(-TAB_AIPY-)"]
    end
    
    subgraph "Base Settings Controls"
        AutoPublish["Auto Publish<br/>(-AUTO_PUBLISH-)"]
        UseTemplate["Use Template<br/>(-USE_TEMPLATE-)"]
        NeedAuditor["Need Auditor<br/>(-NEED_AUDITOR-)"]
        UseCompress["Use Compress<br/>(-USE_COMPRESS-)"]
    end
    
    subgraph "WeChat Management"
        AddWechat["Add Credential<br/>(-ADD_WECHAT-)"]
        DeleteWechat["Delete Credential<br/>(-DELETE_WECHAT_*)"]
        WechatAppID["WeChat AppID<br/>(-WECHAT_APPID_*)"]
        WechatSecret["WeChat Secret<br/>(-WECHAT_SECRET_*)"]
    end
    
    subgraph "API Configuration"
        APIType["API Type<br/>(-API_TYPE-)"]
        APITabGroup["API Tab Group<br/>(-API_TAB_GROUP-)"]
        APIKeys["API Keys<br/>(-*_API_KEYS-)"]
        Models["Models<br/>(-*_MODEL-)"]
    end
    
    ConfigEditor --> BaseTab
    ConfigEditor --> PlatformTab  
    ConfigEditor --> WeChatTab
    ConfigEditor --> APITab
    ConfigEditor --> ImgAPITab
    ConfigEditor --> AIPyTab
    
    BaseTab --> AutoPublish
    BaseTab --> UseTemplate
    BaseTab --> NeedAuditor
    BaseTab --> UseCompress
    
    WeChatTab --> AddWechat
    WeChatTab --> DeleteWechat
    WeChatTab --> WechatAppID
    WeChatTab --> WechatSecret
    
    APITab --> APIType
    APITab --> APITabGroup
    APITab --> APIKeys
    APITab --> Models
```

Sources: [src/ai_write_x/gui/ConfigEditor.py:606-622](), [src/ai_write_x/gui/ConfigEditor.py:300-476](), [src/ai_write_x/gui/ConfigEditor.py:67-151](), [src/ai_write_x/gui/ConfigEditor.py:205-253]()

### Configuration Save Operations

The configuration system uses specific save handlers for each tab:

| Save Button | Handler | Configuration Section |
|-------------|---------|----------------------|
| `-SAVE_BASE-` | Base settings | `use_template`, `auto_publish`, `need_auditor` |
| `-SAVE_PLATFORMS-` | Platform weights | `platforms` array |
| `-SAVE_WECHAT-` | WeChat credentials | `wechat.credentials` array |
| `-SAVE_API-` | API settings | `api` configuration |
| `-SAVE_IMG_API-` | Image API | `img_api` configuration |
| `-SAVE_AIPY-` | AIPy settings | `aipy_config` TOML file |

Sources: [src/ai_write_x/gui/ConfigEditor.py:842-1096]()

## Article Management Interface

The `ArticleManager` class provides comprehensive article management through a table-based interface:

### Article Management Architecture

```mermaid
graph TB
    ArticleManager["ArticleManager"]
    
    subgraph "Article Operations"
        ArticleTable["Article Table<br/>(-TABLE-)"]
        SearchInput["Search Input<br/>(-SEARCH-)"]
        RefreshBtn["Refresh Button<br/>(-REFRESH-)"]
        BatchDelete["Batch Delete<br/>(-BATCH_DELETE-)"]
    end
    
    subgraph "Right-Click Actions"
        EditAction["Edit Action<br/>(编辑)"]
        PreviewAction["Preview Action<br/>(预览)"]
        PublishAction["Publish Action<br/>(发布)"]
        DeleteAction["Delete Action<br/>(删除)"]
        ImageConfig["Image Config<br/>(配图)"]
    end
    
    subgraph "Publishing Configuration"
        ConfigList["Config List<br/>(-CONFIGS-)"]
        TempCredentials["Temp Credentials<br/>(_temp_credentials)"]
        AddConfig["Add Config<br/>(-ADD_CONFIG-)"]
        PublishSelected["Publish Selected<br/>(-PUBLISH_SELECTED-)"]
    end
    
    subgraph "Article Processing"
        ExtractHTML["extract_html()"]
        ExtractMarkdown["extract_markdown_content()"]
        ExtractText["extract_text_content()"]
        PublishBackground["_publish_articles_background()"]
    end
    
    ArticleManager --> ArticleTable
    ArticleManager --> SearchInput
    ArticleManager --> RefreshBtn
    ArticleManager --> BatchDelete
    
    ArticleTable --> EditAction
    ArticleTable --> PreviewAction  
    ArticleTable --> PublishAction
    ArticleTable --> DeleteAction
    ArticleTable --> ImageConfig
    
    ArticleManager --> ConfigList
    ArticleManager --> TempCredentials
    ArticleManager --> AddConfig
    ArticleManager --> PublishSelected
    
    PublishSelected --> ExtractHTML
    PublishSelected --> ExtractMarkdown
    PublishSelected --> ExtractText
    PublishSelected --> PublishBackground
```

Sources: [src/ai_write_x/gui/ArticleManager.py:273-400](), [src/ai_write_x/gui/ArticleManager.py:504-608](), [src/ai_write_x/gui/ArticleManager.py:651-706]()

### Article Table Structure

The article table displays the following columns populated by `_build_table_data()`:

| Column | Data Source | Description |
|--------|-------------|-------------|
| 序号 | Index + 1 | Sequential number |
| 标题 | `article["title"]` | Article title |
| 创建时间 | `article["create_time"]` | File creation timestamp |
| 文件大小 | `article["size"]` | File size in KB |
| 格式 | `article["format"]` | File format (HTML/Markdown/Text) |
| 发布状态 | `article["status_text"]` | Publication status |

Sources: [src/ai_write_x/gui/ArticleManager.py:85-131](), [src/ai_write_x/gui/ArticleManager.py:440-455]()

## Publishing Workflow

The publishing system integrates with WeChat Official Accounts through the `WeixinPublisher` class:

### Publishing Process Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant ArticleManager as "ArticleManager"  
    participant WeixinPublisher as "WeixinPublisher"
    participant WeChatAPI as "WeChat API"
    participant PublishRecord as "publish_records.json"
    
    User->>ArticleManager: Select articles and credentials
    User->>ArticleManager: Click Publish (-PUBLISH_SELECTED-)
    
    ArticleManager->>ArticleManager: _handle_publish()
    ArticleManager->>ArticleManager: _publish_articles_background()
    
    loop For Each Article
        ArticleManager->>ArticleManager: Extract content (extract_html/markdown/text)
        ArticleManager->>WeixinPublisher: pub2wx(title, digest, article, appid, secret, author)
        
        WeixinPublisher->>WeixinPublisher: _ensure_access_token()
        WeixinPublisher->>WeChatAPI: Get access token
        WeChatAPI-->>WeixinPublisher: Access token
        
        WeixinPublisher->>WeixinPublisher: generate_img() or use current_preview_cover
        WeixinPublisher->>WeixinPublisher: upload_image()
        WeixinPublisher->>WeChatAPI: Upload cover image
        WeChatAPI-->>WeixinPublisher: media_id
        
        alt Account not verified
            WeixinPublisher->>WeixinPublisher: add_draft()
            WeixinPublisher->>WeChatAPI: Upload draft
            WeChatAPI-->>WeixinPublisher: draft_media_id
            
            WeixinPublisher->>WeixinPublisher: publish()
            WeixinPublisher->>WeChatAPI: Submit for publishing
            WeChatAPI-->>WeixinPublisher: publish_id
        else Account verified
            WeixinPublisher->>WeixinPublisher: media_uploadnews()
            WeixinPublisher->>WeChatAPI: Upload news material
            WeChatAPI-->>WeixinPublisher: news_media_id
            
            opt Mass send enabled
                WeixinPublisher->>WeixinPublisher: message_mass_sendall()
                WeixinPublisher->>WeChatAPI: Mass send message
            end
        end
        
        WeixinPublisher-->>ArticleManager: Publication result
        ArticleManager->>PublishRecord: _save_publish_record()
    end
    
    ArticleManager->>ArticleManager: _handle_publish_results()
    ArticleManager-->>User: Display results dialog
```

Sources: [src/ai_write_x/tools/wx_publisher.py:409-544](), [src/ai_write_x/gui/ArticleManager.py:651-706](), [src/ai_write_x/gui/ArticleManager.py:221-253]()

### WeChat API Integration Points

The `WeixinPublisher` class provides these key methods for WeChat integration:

| Method | API Endpoint | Purpose |
|--------|--------------|---------|
| `_ensure_access_token()` | `/cgi-bin/token` | Obtain access token |
| `upload_image()` | `/cgi-bin/media/upload` | Upload cover images |
| `add_draft()` | `/cgi-bin/draft/add` | Create article draft |
| `publish()` | `/cgi-bin/freepublish/submit` | Publish draft |
| `media_uploadnews()` | `/cgi-bin/media/uploadnews` | Upload news material |
| `message_mass_sendall()` | `/cgi-bin/message/mass/sendall` | Mass send to users |

Sources: [src/ai_write_x/tools/wx_publisher.py:69-101](), [src/ai_write_x/tools/wx_publisher.py:184-238](), [src/ai_write_x/tools/wx_publisher.py:240-261](), [src/ai_write_x/tools/wx_publisher.py:263-298](), [src/ai_write_x/tools/wx_publisher.py:338-373](), [src/ai_write_x/tools/wx_publisher.py:376-406]()

## Configuration File Structure

The system uses two primary configuration files managed by the `Config` singleton:

### Primary Configuration (`config.yaml`)

| Section | Key Properties | Purpose |
|---------|----------------|---------|
| `platforms` | `name`, `weight` | Hot search platform weights |
| `wechat.credentials` | `appid`, `appsecret`, `author` | WeChat account credentials |
| `api` | `api_type`, provider configs | LLM API configuration |
| `img_api` | `api_type`, `ali`, `picsum` | Image generation APIs |
| Base settings | `use_template`, `auto_publish`, `need_auditor` | System behavior |

### AIPy Configuration (`aipyapp.toml`)

| Section | Key Properties | Purpose |
|---------|----------------|---------|
| Global | `workdir`, `record`, `default_llm_provider` | AIPy settings |
| `llm.*` | `type`, `model`, `api_key`, `base_url` | LLM provider configs |

Sources: [src/ai_write_x/config/config.py:50-188](), [src/ai_write_x/config/config.py:189-256](), [src/ai_write_x/config/config.yaml:1-149]()

## Error Handling and Validation

The system provides comprehensive error handling through the `Config.validate_config()` method:

### Validation Checks

| Check | Error Message Format | Critical |
|-------|---------------------|----------|
| API Key | "未配置API KEY，请打开配置填写{api_type}的api_key" | Yes |
| API Model | "未配置Model，请打开配置填写{api_type}的model" | Yes |
| WeChat Credentials | "未配置有效的微信公众号appid和appsecret" | If auto_publish |
| AIPy API Key | "AIPy未配置有效的llm提供商的api_key" | If use_search_service |
| Platform Weights | "平台权重之和 {total} 不等于 1" | Warning only |

Sources: [src/ai_write_x/config/config.py:543-590]()

---

# Page: Main Interface

# Main Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- src/ai_write_x/gui/MainGUI.py

</details>



The Main Interface is the primary graphical user interface for AIWriteX, implemented as a PySimpleGUI-based desktop application. This interface provides users with centralized access to AI content generation, configuration management, article publishing, and system monitoring functionality. The interface serves as the entry point for non-technical users to interact with the underlying CrewAI-powered content generation system.

For configuration management through the interface, see [Configuration Management](#3.2). For article publishing and management features, see [Article Management](#3.3).

## Interface Architecture

The main interface is implemented in the `MainGUI` class, which orchestrates the user experience and coordinates with backend systems for content generation and publishing workflows.

### UI Component Structure

```mermaid
graph TB
    subgraph "MainGUI Window"
        MenuBar["Menu Bar"]
        BgImage["Background Image"]
        
        subgraph "Input Controls"
            TopicInput["Custom Topic Input (-TOPIC_INPUT-)"]
            TopicCheck["Topic Checkbox (-CUSTOM_TOPIC-)"]
            TemplateCategory["Template Category (-TEMPLATE_CATEGORY-)"]
            TemplateSelect["Template Selection (-TEMPLATE-)"]
            URLInput["Reference URLs (-URLS_INPUT-)"]
            RatioSelect["Reference Ratio (-REFERENCE_RATIO-)"]
        end
        
        subgraph "Action Controls"
            StartBtn["Start Button (-START_BTN-)"]
            StopBtn["Stop Button (-STOP_BTN-)"]
        end
        
        subgraph "Logging System"
            LogLimit["Log Limit Spinner (-LOG_LIMIT-)"]
            LogButtons["Log Control Buttons"]
            StatusArea["Status Multiline (-STATUS-)"]
        end
    end
    
    subgraph "Integration Points"
        ConfigEditor["ConfigEditor"]
        ArticleManager["ArticleManager"] 
        TemplateManager["TemplateManager"]
        CrewAIEngine["ai_write_x_main"]
    end
    
    MenuBar --> ConfigEditor
    MenuBar --> ArticleManager
    MenuBar --> TemplateManager
    StartBtn --> CrewAIEngine
    
    TopicCheck --> TopicInput
    TopicCheck --> URLInput
    TopicCheck --> RatioSelect
    TopicCheck --> TemplateCategory
    TopicCheck --> TemplateSelect
    
    TemplateCategory --> TemplateSelect
```

Sources: [src/ai_write_x/gui/MainGUI.py:40-241]()

### Menu System Organization

```mermaid
graph LR
    subgraph "Menu Structure"
        Config["配置 Menu"]
        Publish["发布 Menu"] 
        Template["模板 Menu"]
        Logs["日志 Menu"]
        Help["帮助 Menu"]
    end
    
    subgraph "Config Submenu"
        ConfigMgmt["配置管理"]
        CrewAIFile["CrewAI文件"]
        AIPyFile["AIPy文件"]
    end
    
    subgraph "Publish Submenu"
        ArticleMgmt["文章管理"]
    end
    
    subgraph "Template Submenu"
        TemplateMgmt["模板管理"]
    end
    
    subgraph "Dynamic Log Menu"
        LogFiles["Recent .log files"]
        MoreLogs["更多..."]
    end
    
    subgraph "Help Submenu"
        HelpDialog["帮助"]
        AboutDialog["关于"]
        Website["官网"]
    end
    
    Config --> ConfigMgmt
    Config --> CrewAIFile
    Config --> AIPyFile
    
    Publish --> ArticleMgmt
    Template --> TemplateMgmt
    Logs --> LogFiles
    Logs --> MoreLogs
    Help --> HelpDialog
    Help --> AboutDialog  
    Help --> Website
```

Sources: [src/ai_write_x/gui/MainGUI.py:71-77](), [src/ai_write_x/gui/MainGUI.py:261-279]()

## User Workflow and Controls

### Content Generation Workflow

The interface supports two primary content generation modes: automatic topic discovery and custom topic specification.

#### Automatic Mode Operation

In automatic mode, the system retrieves trending topics from configured platforms and generates content automatically:

1. User clicks "开始执行" (`-START_BTN-`) without enabling custom topic
2. System validates configuration via `Config.validate_config()`
3. Background thread launches `ai_write_x_main` with `_stop_event` control
4. Progress updates appear in the status area (`-STATUS-`) via message queue

#### Custom Topic Mode Operation  

Custom topic mode allows users to specify content parameters manually:

```mermaid
sequenceDiagram
    participant User as "User"
    participant TopicCheck as "Custom Topic Checkbox"
    participant Controls as "Input Controls"
    participant ConfigSystem as "Config System"
    participant CrewAI as "CrewAI Engine"
    
    User->>TopicCheck: Enable custom topic
    TopicCheck->>Controls: Enable input fields
    User->>Controls: Enter topic, URLs, ratio
    User->>Controls: Select template category/template
    User->>ConfigSystem: Click start button
    ConfigSystem->>ConfigSystem: Validate inputs
    ConfigSystem->>CrewAI: Launch ai_write_x_main thread
    CrewAI-->>User: Status updates via queue
```

Sources: [src/ai_write_x/gui/MainGUI.py:396-404](), [src/ai_write_x/gui/MainGUI.py:432-515]()

### Input Validation and Error Handling

The interface implements comprehensive input validation:

| Control | Validation Rule | Error Response |
|---------|----------------|----------------|
| Custom Topic | Non-empty when enabled | Popup error dialog |
| Reference URLs | Valid HTTP/HTTPS format | URL format validation |
| URL Separation | Pipe-delimited format | Invalid URL detection |
| Template Category | Valid category selection | Template availability check |
| Configuration | Complete API credentials | Config validation popup |

Sources: [src/ai_write_x/gui/MainGUI.py:444-466](), [src/ai_write_x/gui/MainGUI.py:433-441]()

## Real-time Status and Logging

### Message Queue Processing

The interface processes real-time updates from backend systems through a dedicated message queue:

```mermaid
graph TB
    subgraph "Message Queue System"
        UpdateQueue["_update_queue"]
        ProcessQueue["process_queue()"]
        LogBuffer["_log_buffer (deque)"]
    end
    
    subgraph "Message Types"
        Progress["progress"]
        Status["status"] 
        Warning["warning"]
        Error["error"]
    end
    
    subgraph "Display Components"
        StatusArea["Status Multiline"]
        UILogFile["UI Log File"]
        MenuUpdate["Dynamic Menu Update"]
    end
    
    UpdateQueue --> ProcessQueue
    ProcessQueue --> LogBuffer
    
    Progress --> ProcessQueue
    Status --> ProcessQueue
    Warning --> ProcessQueue
    Error --> ProcessQueue
    
    LogBuffer --> StatusArea
    LogBuffer --> UILogFile
    UILogFile --> MenuUpdate
```

Sources: [src/ai_write_x/gui/MainGUI.py:301-361](), [src/ai_write_x/gui/MainGUI.py:44-49]()

### Log Management Features

The interface provides dynamic log management capabilities:

- **Log Limit Control**: Configurable display buffer via `_log_buffer` with `maxlen` parameter
- **File Persistence**: Automatic saving to UI-specific log files via `__save_ui_log()`
- **Dynamic Menu Updates**: Real-time log file discovery and menu population
- **Log Clearing**: Buffer reset and display clearing functionality

Sources: [src/ai_write_x/gui/MainGUI.py:564-569](), [src/ai_write_x/gui/MainGUI.py:246-259]()

## Thread Management and Process Control

### Task Execution Threading

The interface manages AI content generation through controlled threading:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> ValidatingConfig: Start Button Clicked
    ValidatingConfig --> ConfigError: Validation Failed
    ValidatingConfig --> Starting: Validation Passed
    ConfigError --> Idle: User Acknowledges Error
    Starting --> Running: Thread Created
    Running --> Completed: Task Finished
    Running --> Terminated: Stop Button Clicked
    Running --> ErrorState: Task Error
    Completed --> Idle: UI Reset
    Terminated --> Idle: UI Reset
    ErrorState --> Idle: Error Handled
```

Key thread management components:

- **Thread Control**: `_crew_thread` manages AI task execution lifecycle  
- **Stop Signal**: `_stop_event` provides graceful termination mechanism
- **State Tracking**: `_is_running` flag coordinates UI state updates
- **Timeout Handling**: 2-second join timeout prevents UI blocking

Sources: [src/ai_write_x/gui/MainGUI.py:500-505](), [src/ai_write_x/gui/MainGUI.py:515-533]()

## Integration with Backend Systems

### Configuration System Integration

The interface integrates closely with the `Config` singleton for persistent settings management:

- **Config Loading**: Automatic configuration loading on startup with error tolerance
- **Validation Integration**: Real-time config validation before task execution  
- **Custom Parameters**: Runtime override of config parameters for single-use execution
- **File Access**: Direct editing access to `config.yaml` and `aipyapp.toml` files

Sources: [src/ai_write_x/gui/MainGUI.py:54-58](), [src/ai_write_x/gui/MainGUI.py:433-441]()

### Template System Integration

Template selection integrates with the file-based template management system:

```mermaid
graph LR
    subgraph "Template Selection Flow"
        CategoryCombo["Template Category Combo"]
        TemplateCombo["Template Selection Combo"]
        TemplateUtils["utils.get_templates_by_category()"]
        ConfigOverride["Runtime Config Override"]
    end
    
    CategoryCombo --> TemplateUtils
    TemplateUtils --> TemplateCombo
    TemplateCombo --> ConfigOverride
    
    subgraph "Template Categories"
        RandomCat["随机分类"]
        SpecificCat["Specific Categories"]
        DefaultCats["DEFAULT_TEMPLATE_CATEGORIES"]
    end
    
    CategoryCombo --> RandomCat
    CategoryCombo --> SpecificCat
    DefaultCats --> SpecificCat
```

Sources: [src/ai_write_x/gui/MainGUI.py:404-432](), [src/ai_write_x/gui/MainGUI.py:60-66]()

The main interface serves as the central coordination point for AIWriteX, providing an accessible graphical frontend to the sophisticated AI content generation pipeline while maintaining robust error handling and real-time feedback capabilities.

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- src/ai_write_x/config/config.py
- src/ai_write_x/config/config.yaml
- src/ai_write_x/gui/ArticleManager.py
- src/ai_write_x/gui/ConfigEditor.py
- src/ai_write_x/tools/wx_publisher.py

</details>



Configuration Management handles all application settings through a centralized system that manages multiple configuration files, provides a graphical interface for editing settings, and ensures proper validation of required parameters. This system controls platform weights, API credentials, publishing settings, and search service configurations.

For information about the main user interface that accesses these configurations, see [Main Interface](#3.1). For details about article generation settings that depend on these configurations, see [Article Management](#3.3).

## Configuration Architecture

The configuration system operates through a singleton pattern with thread-safe access to two primary configuration files and a comprehensive GUI editor.

### Configuration File Structure

```mermaid
graph TB
    subgraph "Configuration Files"
        ConfigYAML["config.yaml<br/>Main Settings"]
        AipyTOML["aipyapp.toml<br/>AIPy LLM Settings"]
    end
    
    subgraph "Configuration Sections"
        Platforms["platforms<br/>Platform Weights"]
        WeChat["wechat.credentials<br/>Official Account Settings"]
        APISection["api<br/>LLM Provider Settings"]
        ImgAPI["img_api<br/>Image Generation APIs"]
        Templates["template settings<br/>Article Generation"]
        SearchSettings["search settings<br/>AIPy Configuration"]
    end
    
    subgraph "Core Classes"
        ConfigClass["Config<br/>Singleton Manager"]
        ConfigEditor["ConfigEditor<br/>GUI Interface"]
    end
    
    ConfigYAML --> Platforms
    ConfigYAML --> WeChat
    ConfigYAML --> APISection
    ConfigYAML --> ImgAPI
    ConfigYAML --> Templates
    
    AipyTOML --> SearchSettings
    
    ConfigClass --> ConfigYAML
    ConfigClass --> AipyTOML
    ConfigEditor --> ConfigClass
    
    ConfigClass --> Platforms
    ConfigClass --> WeChat
    ConfigClass --> APISection
    ConfigClass --> ImgAPI
    ConfigClass --> Templates
    ConfigClass --> SearchSettings
```

**Sources:** [src/ai_write_x/config/config.py:35-668](), [src/ai_write_x/config/config.yaml:1-149]()

### Configuration Access Flow

```mermaid
sequenceDiagram
    participant App as "Application Component"
    participant Config as "Config.get_instance()"
    participant Lock as "threading.Lock"
    participant Files as "Configuration Files"
    
    App->>Config: Request configuration
    Config->>Lock: Acquire lock
    Lock-->>Config: Lock acquired
    
    alt Configuration not loaded
        Config->>Files: load_config()
        Files-->>Config: Configuration data
        Config->>Config: Parse YAML/TOML
    end
    
    Config->>Config: Access via property
    Config->>Lock: Release lock
    Lock-->>Config: Lock released
    Config-->>App: Configuration value
```

**Sources:** [src/ai_write_x/config/config.py:269-274](), [src/ai_write_x/config/config.py:509-541]()

## Configuration Categories

### Platform Configuration

The `platforms` section defines weighted random selection of hot topic sources from various social media platforms.

| Configuration Key | Purpose | Default Weight |
|------------------|---------|----------------|
| `微博` | Weibo hot topics | 0.3 |
| `抖音` | Douyin trending content | 0.20 |
| `小红书` | Xiaohongshu topics | 0.12 |
| `今日头条` | Toutiao headlines | 0.1 |
| `百度热点` | Baidu hot topics | 0.08 |

The platform weights must sum to 1.0 or the system defaults to Weibo as the source.

**Sources:** [src/ai_write_x/config/config.yaml:1-23](), [src/ai_write_x/config/config.py:51-63]()

### WeChat Official Account Settings

WeChat credentials support multiple accounts with publishing controls for verified accounts:

```yaml
wechat:
  credentials:
    - appid: "wx_app_id"
      appsecret: "wx_app_secret" 
      author: "Author Name"
      call_sendall: false
      sendall: true
      tag_id: 0
```

- `call_sendall`: Enables mass sending functionality (verified accounts only)
- `sendall`: Controls whether to send to all users vs specific tag groups
- `tag_id`: Target user group ID when `sendall` is false

**Sources:** [src/ai_write_x/config/config.yaml:24-43](), [src/ai_write_x/config/config.py:64-91]()

### API Provider Configuration

The system supports multiple LLM providers with key rotation and model selection:

```mermaid
graph LR
    subgraph "API Configuration"
        APIType["api_type<br/>Selected Provider"]
        
        subgraph "Provider Settings"
            OpenRouter["OpenRouter<br/>Free Models"]
            Deepseek["Deepseek<br/>Commercial API"]
            Qwen["Qwen<br/>Alibaba Models"]
            Gemini["Gemini<br/>Google Models"]
            Grok["Grok<br/>X.AI Models"]
        end
        
        subgraph "Provider Parameters"
            APIKey["api_key[]<br/>Key Array"]
            KeyIndex["key_index<br/>Selected Key"]
            Model["model[]<br/>Model Array"]
            ModelIndex["model_index<br/>Selected Model"]
            APIBase["api_base<br/>Base URL"]
        end
    end
    
    APIType --> OpenRouter
    APIType --> Deepseek
    APIType --> Qwen
    APIType --> Gemini
    APIType --> Grok
    
    OpenRouter --> APIKey
    OpenRouter --> KeyIndex
    OpenRouter --> Model
    OpenRouter --> ModelIndex
    OpenRouter --> APIBase
```

**Sources:** [src/ai_write_x/config/config.yaml:44-127](), [src/ai_write_x/config/config.py:92-169]()

### Image Generation Settings

Image generation supports two providers:

- **Ali (Alibaba)**: Requires API key and model specification (`wanx2.0-t2i-turbo`)
- **Picsum**: Random images without API requirements

**Sources:** [src/ai_write_x/config/config.yaml:128-135](), [src/ai_write_x/config/config.py:170-174]()

### Article Generation Settings

Core settings controlling article generation behavior:

| Setting | Purpose | Default |
|---------|---------|---------|
| `use_template` | Use predefined HTML templates | `true` |
| `template_category` | Template category selection | `""` (random) |
| `need_auditor` | Enable AI auditor agent | `false` |
| `use_compress` | Compress templates to reduce tokens | `true` |
| `min_article_len` | Minimum article length | 1000 |
| `max_article_len` | Maximum article length | 2000 |
| `article_format` | Output format (html/markdown/txt) | `html` |
| `auto_publish` | Automatically publish articles | `true` |

**Sources:** [src/ai_write_x/config/config.yaml:136-148](), [src/ai_write_x/config/config.py:175-188]()

## Configuration Editor Interface

The `ConfigEditor` class provides a tabbed GUI interface for managing all configuration categories:

```mermaid
graph TB
    subgraph "ConfigEditor Tabs"
        BaseTab["基础 Tab<br/>Core Settings"]
        PlatformTab["热搜平台 Tab<br/>Platform Weights"]
        WeChatTab["微信公众号 Tab<br/>Account Credentials"]
        APITab["大模型API Tab<br/>LLM Provider Settings"]
        ImgAPITab["图片生成API Tab<br/>Image Generation"]
        AipyTab["AIPy Tab<br/>Search Service Config"]
    end
    
    subgraph "Tab Functions"
        BaseTab --> ArticleSettings["Article Generation<br/>Template Settings<br/>Publishing Options"]
        PlatformTab --> WeightManagement["Platform Weight Editor<br/>Validation & Save"]
        WeChatTab --> CredentialManagement["Credential Add/Delete<br/>Publishing Options<br/>Scrollable List"]
        APITab --> ProviderTabs["Sub-tabs per Provider<br/>Key Management<br/>Model Selection"]
        ImgAPITab --> ImageConfig["Provider Selection<br/>API Key Management"]
        AipyTab --> SearchConfig["LLM Provider Config<br/>Dynamic Provider Loading"]
    end
    
    ConfigEditor --> BaseTab
    ConfigEditor --> PlatformTab  
    ConfigEditor --> WeChatTab
    ConfigEditor --> APITab
    ConfigEditor --> ImgAPITab
    ConfigEditor --> AipyTab
```

**Sources:** [src/ai_write_x/gui/ConfigEditor.py:10-26](), [src/ai_write_x/gui/ConfigEditor.py:606-622]()

### Dynamic Configuration Updates

The configuration editor provides real-time updates and validation:

```mermaid
flowchart TD
    UserInput["User Input"] --> EventHandler["Event Handler"]
    EventHandler --> Validation["Input Validation"]
    
    Validation --> Valid{Valid Input?}
    Valid -->|Yes| UpdateMemory["Update Config Memory"]
    Valid -->|No| ShowError["Display Error Popup"]
    
    UpdateMemory --> SaveConfig["save_config()"]
    SaveConfig --> Success{Save Success?}
    
    Success -->|Yes| RefreshUI["Refresh UI Elements"]
    Success -->|No| ErrorMessage["Show Error Message"]
    
    RefreshUI --> UpdateTabs["update_tab()"]
    ErrorMessage --> UserInput
    ShowError --> UserInput
```

**Sources:** [src/ai_write_x/gui/ConfigEditor.py:666-918](), [src/ai_write_x/gui/ConfigEditor.py:624-665]()

## Configuration Validation

The `Config` class implements comprehensive validation through the `validate_config()` method:

### Validation Rules

1. **API Key Validation**: Ensures selected LLM provider has non-empty API key
2. **Model Validation**: Verifies model selection for chosen provider  
3. **Image API Validation**: Validates image generation API settings (except Picsum)
4. **WeChat Validation**: Checks for valid AppID/AppSecret when auto-publish enabled
5. **AIPy Validation**: Verifies AIPy API key when search service enabled
6. **Platform Weight Validation**: Warns if platform weights don't sum to 1.0

```mermaid
flowchart TD
    ValidateConfig["validate_config()"] --> CheckAPIKey["Check API Key"]
    CheckAPIKey --> CheckModel["Check Model"]
    CheckModel --> CheckImageAPI["Check Image API"]
    CheckImageAPI --> CheckAutoPublish{auto_publish?}
    
    CheckAutoPublish -->|Yes| CheckWeChat["Check WeChat Credentials"]
    CheckAutoPublish -->|No| CheckSearchService{use_search_service?}
    
    CheckWeChat --> CheckSearchService
    CheckSearchService -->|Yes| CheckAipyKey["Check AIPy API Key"]
    CheckSearchService -->|No| CheckPlatformWeights["Check Platform Weights"]
    
    CheckAipyKey --> CheckPlatformWeights
    CheckPlatformWeights --> ValidationResult["Return Result"]
    
    CheckAPIKey --> ValidationError["Set error_message"]
    CheckModel --> ValidationError
    CheckImageAPI --> ValidationError
    CheckWeChat --> ValidationError
    CheckAipyKey --> ValidationError
    
    ValidationError --> ValidationResult
```

**Sources:** [src/ai_write_x/config/config.py:543-590]()

## AIPy Integration

AIPy configuration is managed separately through `aipyapp.toml` and integrates with the `aipyapp` package's `ConfigManager`:

### AIPy Configuration Structure

```yaml
workdir: "aipy_work"
record: true
default_llm_provider: "openrouter"
llm:
  openrouter:
    type: "openai"
    model: "deepseek/deepseek-chat-v3-0324:free"
    api_key: ""
    base_url: "https://openrouter.ai/api/v1"
    enable: true
    timeout: 30
    max_tokens: 8192
```

The system automatically updates AIPy settings when configuration changes are saved through `__update_aipy_config()`.

**Sources:** [src/ai_write_x/config/config.py:189-256](), [src/ai_write_x/config/config.py:604-626]()

## Thread Safety and Singleton Pattern

The configuration system ensures thread-safe access through:

- **Singleton Pattern**: Single `Config` instance via `get_instance()`
- **Thread Locking**: `threading.Lock` protects configuration access
- **Property-based Access**: Thread-safe property methods for configuration values

```python
@classmethod
def get_instance(cls):
    with cls._lock:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
```

**Sources:** [src/ai_write_x/config/config.py:35-38](), [src/ai_write_x/config/config.py:269-274]()

---

# Page: Article Management

# Article Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ai_write_x/config/config.py
- src/ai_write_x/config/config.yaml
- src/ai_write_x/gui/ArticleManager.py
- src/ai_write_x/gui/ConfigEditor.py
- src/ai_write_x/tools/wx_publisher.py

</details>



Article Management is the user-facing system for managing generated articles, providing functionality to view, edit, preview, publish, and delete articles in AIWriteX. This system bridges the gap between AI-generated content and WeChat Official Account publishing, offering both manual content curation and automated publishing workflows.

For information about the AI content generation process that creates these articles, see [AI Content Generation](#4.1). For WeChat publishing technical details, see [WeChat Publishing System](#4.3).

## Article Lifecycle Overview

The article management system handles the complete lifecycle of generated articles from storage through publication. Articles are stored in multiple formats and can be processed through various publishing workflows.

```mermaid
graph TD
    subgraph "Article Storage"
        HTML["HTML Articles<br/>(.html files)"]
        MD["Markdown Articles<br/>(.md files)"]
        TXT["Text Articles<br/>(.txt files)"]
    end
    
    subgraph "ArticleManager Operations"
        LIST["_get_articles()<br/>List & Filter"]
        EDIT["_edit_article()<br/>External Editor"]
        PREVIEW["_view_article()<br/>Browser Preview"]
        CONFIG["Image Configuration<br/>Cover Image Setup"]
        DELETE["_delete_article()<br/>File Removal"]
    end
    
    subgraph "Publishing Pipeline"
        EXTRACT["Content Extraction<br/>extract_html/markdown/text"]
        FORMAT["Format Processing<br/>get_format_article()"]
        WECHAT["WeChat Publishing<br/>pub2wx()"]
        RECORDS["Publishing Records<br/>publish_records.json"]
    end
    
    HTML --> LIST
    MD --> LIST
    TXT --> LIST
    
    LIST --> EDIT
    LIST --> PREVIEW
    LIST --> CONFIG
    LIST --> DELETE
    LIST --> EXTRACT
    
    EXTRACT --> FORMAT
    FORMAT --> WECHAT
    WECHAT --> RECORDS
```

**Sources:** [src/ai_write_x/gui/ArticleManager.py:85-131](), [src/ai_write_x/gui/ArticleManager.py:221-253]()

## ArticleManager Class Architecture

The `ArticleManager` class serves as the central controller for article operations, providing a GUI interface and coordinating with various subsystems.

```mermaid
graph TB
    subgraph "ArticleManager Class"
        INIT["__init__()<br/>Window Initialization"]
        ARTICLES["_articles<br/>Article List Cache"]
        CONFIG["_config<br/>Config Instance"]
        CREDS["_credentials<br/>WeChat Credentials"]
        TEMP["_temp_credentials<br/>Temporary Configs"]
        PUBLISH["_publishing<br/>State Flag"]
    end
    
    subgraph "Core Operations"
        GET_ART["_get_articles()<br/>File System Scan"]
        EDIT_ART["_edit_article()<br/>External Editor Launch"]
        VIEW_ART["_view_article()<br/>Browser Preview"]
        PUB_ART["_publish_article()<br/>Publishing Logic"]
        DEL_ART["_delete_article()<br/>File Deletion"]
    end
    
    subgraph "Publishing Management"
        PUB_STATUS["_get_publish_status()<br/>Record Lookup"]
        SAVE_REC["_save_publish_record()<br/>History Tracking"]
        PUB_BG["_publish_articles_background()<br/>Async Publishing"]
        HANDLE_RES["_handle_publish_results()<br/>Result Processing"]
    end
    
    subgraph "UI Components"
        TABLE["Article Table<br/>-TABLE- key"]
        CONFIGS["Config Listbox<br/>-CONFIGS- key"]
        HISTORY["Publish History<br/>-PUBLISH_HISTORY- key"]
        SEARCH["Search Input<br/>-SEARCH- key"]
    end
    
    INIT --> ARTICLES
    INIT --> CONFIG
    INIT --> CREDS
    
    GET_ART --> TABLE
    PUB_STATUS --> HISTORY
    PUB_ART --> PUB_BG
    PUB_BG --> HANDLE_RES
    HANDLE_RES --> SAVE_REC
    
    TABLE --> EDIT_ART
    TABLE --> VIEW_ART
    TABLE --> PUB_ART
    TABLE --> DEL_ART
```

**Sources:** [src/ai_write_x/gui/ArticleManager.py:25-34](), [src/ai_write_x/gui/ArticleManager.py:457-608]()

## WeChat Publishing Integration

The article management system integrates with the WeChat publishing infrastructure through the `WeixinPublisher` class and `pub2wx()` function.

```mermaid
sequenceDiagram
    participant AM as "ArticleManager"
    participant CONFIG as "Config"
    participant EXTRACT as "Content Extraction"
    participant PUB as "pub2wx()"
    participant WXP as "WeixinPublisher"
    participant API as "WeChat API"
    
    AM->>CONFIG: Get credentials & settings
    AM->>EXTRACT: Extract title/digest from content
    EXTRACT->>AM: Return structured content
    
    AM->>PUB: pub2wx(title, digest, article, appid, secret, author)
    PUB->>WXP: Create WeixinPublisher instance
    PUB->>WXP: generate_img() or use current_preview_cover
    WXP->>API: upload_image() for cover
    API-->>WXP: Return media_id
    
    PUB->>WXP: Process article images
    WXP->>API: upload_image() for each image
    API-->>WXP: Return URLs
    
    alt Account not verified
        WXP->>API: add_draft() - Upload to drafts
        API-->>WXP: Return draft media_id
        WXP->>API: publish() - Publish draft
        API-->>WXP: Return publish_id
    else Account verified
        WXP->>API: media_uploadnews() - Upload news
        API-->>WXP: Return media_id
        opt Mass sending enabled
            WXP->>API: message_mass_sendall()
            API-->>WXP: Return result
        end
    end
    
    WXP-->>PUB: Return PublishResult
    PUB-->>AM: Return (result_message, article, success)
    AM->>AM: _save_publish_record()
```

**Sources:** [src/ai_write_x/tools/wx_publisher.py:409-543](), [src/ai_write_x/gui/ArticleManager.py:221-253]()

## File Format Support

The system supports multiple article formats with different processing pipelines for content extraction and publishing.

| Format | Extension | Extraction Function | Format Processing | Publishing Support |
|--------|-----------|-------|-----------------|-------------------|
| HTML | `.html` | `extract_html()` | No conversion needed | Full support |
| Markdown | `.md` | `extract_markdown_content()` | `get_format_article()` | Requires format processing |
| Text | `.txt` | `extract_text_content()` | `get_format_article()` | Requires format processing |

The format processing behavior is controlled by the `format_publish` configuration setting:

```mermaid
graph TD
    subgraph "Content Processing Flow"
        ARTICLE["Article Content"]
        EXT_CHECK{"File Extension?"}
        HTML_PROC["Direct Publishing<br/>No conversion"]
        FORMAT_CHECK{"format_publish<br/>enabled?"}
        FORMAT_PROC["get_format_article()<br/>Convert to HTML"]
        PUBLISH["pub2wx() Publishing"]
    end
    
    ARTICLE --> EXT_CHECK
    EXT_CHECK -->|".html"| HTML_PROC
    EXT_CHECK -->|".md/.txt"| FORMAT_CHECK
    
    FORMAT_CHECK -->|"true"| FORMAT_PROC
    FORMAT_CHECK -->|"false"| PUBLISH
    
    HTML_PROC --> PUBLISH
    FORMAT_PROC --> PUBLISH
```

**Sources:** [src/ai_write_x/gui/ArticleManager.py:663-677](), [src/ai_write_x/gui/ArticleManager.py:229-232]()

## Publishing Records System

Article publishing history is tracked through a JSON-based records system that maintains detailed information about each publishing attempt.

```mermaid
graph TB
    subgraph "Publishing Records Structure"
        JSON["publish_records.json"]
        TITLE_KEY["Article Title<br/>(Key)"]
        RECORDS["Record Array<br/>(Value)"]
    end
    
    subgraph "Record Fields"
        APPID["appid<br/>WeChat App ID"]
        AUTHOR["author<br/>Publisher Name"]
        TIME["publish_time<br/>Timestamp"]
        SUCCESS["success<br/>Boolean"]
        ERROR["error<br/>Error Message (if failed)"]
    end
    
    subgraph "Status Derivation"
        GET_STATUS["_get_publish_status()"]
        PUBLISHED["Published<br/>(latest success=true)"]
        FAILED["Failed<br/>(latest success=false)"]
        UNPUB["Unpublished<br/>(no records)"]
    end
    
    JSON --> TITLE_KEY
    TITLE_KEY --> RECORDS
    RECORDS --> APPID
    RECORDS --> AUTHOR
    RECORDS --> TIME
    RECORDS --> SUCCESS
    RECORDS --> ERROR
    
    GET_STATUS --> PUBLISHED
    GET_STATUS --> FAILED
    GET_STATUS --> UNPUB
```

The records are managed through two key functions:
- `_get_publish_status()` [src/ai_write_x/gui/ArticleManager.py:36-53]() - Retrieves status from records
- `_save_publish_record()` [src/ai_write_x/gui/ArticleManager.py:55-83]() - Persists new publishing attempts

**Sources:** [src/ai_write_x/gui/ArticleManager.py:36-83](), [src/ai_write_x/gui/ArticleManager.py:402-438]()

## Configuration Integration

Article management integrates with the configuration system to control publishing behavior and WeChat credentials.

### Key Configuration Properties

| Property | Type | Purpose | Default |
|----------|------|---------|---------|
| `auto_publish` | Boolean | Automatic publishing after generation | `true` |
| `format_publish` | Boolean | Format non-HTML articles for publishing | `true` |
| `article_format` | String | Default article format | `"html"` |
| `wechat_credentials` | Array | WeChat Official Account configurations | Multiple entries |
| `current_preview_cover` | String | Custom cover image path | `""` |

### WeChat Credentials Structure

Each credential entry contains:
- `appid` - WeChat Application ID
- `appsecret` - WeChat Application Secret  
- `author` - Article author name
- `call_sendall` - Enable mass sending
- `sendall` - Send to all users vs tagged users
- `tag_id` - User tag ID for targeted sending

**Sources:** [src/ai_write_x/config/config.py:294-298](), [src/ai_write_x/config/config.py:437-449](), [src/ai_write_x/gui/ArticleManager.py:133-143]()

## User Interface Components

The `ArticleManager` creates a comprehensive GUI with multiple functional areas:

### Main Interface Layout

```mermaid
graph TB
    subgraph "Left Panel - Article Management"
        SEARCH_BAR["Search Input & Buttons"]
        ARTICLE_TABLE["Article Table<br/>- Title, Time, Size, Format, Status"]
        BATCH_OPS["Batch Operations<br/>- Publish Selected<br/>- Batch Delete"]
    end
    
    subgraph "Right Panel - Configuration"
        WECHAT_LIST["WeChat Config Selection<br/>(Multi-select Listbox)"]
        TEMP_CONFIG["Temporary Config Addition<br/>- AppID/Secret/Author inputs"]
        PUBLISH_HIST["Publishing History Display<br/>(Selected article records)"]
    end
    
    subgraph "Context Actions"
        RIGHT_CLICK["Right-click Menu<br/>- 配图/编辑/预览/发布/删除"]
        DOUBLE_CLICK["Double-click Preview"]
    end
    
    SEARCH_BAR --> ARTICLE_TABLE
    ARTICLE_TABLE --> BATCH_OPS
    ARTICLE_TABLE --> RIGHT_CLICK
    ARTICLE_TABLE --> DOUBLE_CLICK
    ARTICLE_TABLE --> PUBLISH_HIST
    
    WECHAT_LIST --> BATCH_OPS
    TEMP_CONFIG --> WECHAT_LIST
```

**Sources:** [src/ai_write_x/gui/ArticleManager.py:273-400](), [src/ai_write_x/gui/ArticleManager.py:471-608]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ai_write_x/config/config.py
- src/ai_write_x/config/config.yaml
- src/ai_write_x/gui/ArticleManager.py
- src/ai_write_x/gui/ConfigEditor.py
- src/ai_write_x/tools/wx_publisher.py
- tests/test.py
- tests/test_aipy_search.py

</details>



This document provides a technical overview of the core systems that power AIWriteX's functionality. It covers the foundational architectural components, their code implementations, and how they integrate to deliver AI-powered content generation and publishing capabilities.

For detailed information about specific AI agents and content generation workflows, see [AI Content Generation](#4.1). For web search and topic acquisition details, see [Content Acquisition](#4.2). For WeChat API integration specifics, see [WeChat Publishing System](#4.3).

## System Architecture Overview

The core systems are built around five primary components that work together to automate content creation and publishing:

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["Config<br/>(Singleton)"]
        ConfigYAML["config.yaml"]
        AIPyTOML["aipyapp.toml"]
    end
    
    subgraph "AI Processing Engine"
        CrewAI["CrewAI Framework"]
        LLM["LLM Providers<br/>(OpenRouter, Deepseek, etc.)"]
        Agents["AI Agents<br/>(researcher, writer, auditor)"]
    end
    
    subgraph "Content Systems"
        HotNews["Hot News Retrieval"]
        WebSearch["Multi-Engine Search"]
        AIPySearch["AIPy Search Service"]
        TemplateEngine["Template Processing"]
    end
    
    subgraph "Publishing Infrastructure"
        WeixinPublisher["WeixinPublisher"]
        ImageGen["Image Generation<br/>(Ali/Picsum APIs)"]
        WeChatAPI["WeChat Official Account API"]
    end
    
    subgraph "User Interface"
        MainGUI["MainGUI"]
        ConfigEditor["ConfigEditor"]
        ArticleManager["ArticleManager"]
    end
    
    Config --> CrewAI
    Config --> WeixinPublisher
    Config --> ImageGen
    ConfigYAML --> Config
    AIPyTOML --> Config
    
    CrewAI --> LLM
    CrewAI --> Agents
    Agents --> HotNews
    Agents --> WebSearch
    Agents --> AIPySearch
    Agents --> TemplateEngine
    
    WeixinPublisher --> WeChatAPI
    WeixinPublisher --> ImageGen
    
    MainGUI --> CrewAI
    ConfigEditor --> Config
    ArticleManager --> WeixinPublisher
    
    style Config fill:#e1f5fe
    style CrewAI fill:#e8f5e8
    style WeixinPublisher fill:#fff3e0
```

**Sources:** [src/ai_write_x/config/config.py:35-668](), [src/ai_write_x/tools/wx_publisher.py:38-544](), [src/ai_write_x/gui/ConfigEditor.py:10-1172](), [src/ai_write_x/gui/ArticleManager.py:25-774]()

## Configuration Management System

The configuration system is built around the `Config` singleton class that manages all system settings through YAML and TOML configuration files.

### Core Configuration Architecture

```mermaid
graph LR
    subgraph "Configuration Files"
        ConfigYAML["config.yaml<br/>Main Settings"]
        AIPyTOML["aipyapp.toml<br/>AIPy Settings"]
    end
    
    subgraph "Config Class Properties"
        Platforms["platforms<br/>Hot topic sources"]
        WeChatCreds["wechat_credentials<br/>Publishing accounts"]
        APIConfig["api_type, api_key<br/>LLM configuration"]
        TemplateConfig["use_template, template_category<br/>Content formatting"]
        PublishConfig["auto_publish, format_publish<br/>Publishing behavior"]
    end
    
    subgraph "Runtime Management"
        ConfigInstance["Config.get_instance()"]
        ThreadLock["_lock<br/>Thread safety"]
        LoadConfig["load_config()"]
        SaveConfig["save_config()"]
        ValidateConfig["validate_config()"]
    end
    
    ConfigYAML --> ConfigInstance
    AIPyTOML --> ConfigInstance
    ConfigInstance --> Platforms
    ConfigInstance --> WeChatCreds
    ConfigInstance --> APIConfig
    ConfigInstance --> TemplateConfig
    ConfigInstance --> PublishConfig
    
    ConfigInstance --> LoadConfig
    ConfigInstance --> SaveConfig
    ConfigInstance --> ValidateConfig
    ThreadLock --> ConfigInstance
```

The `Config` class provides thread-safe access to system settings through properties that automatically validate data access:

| Property | Purpose | Configuration Section |
|----------|---------|----------------------|
| `platforms` | Hot topic source weights | `platforms` array |
| `wechat_credentials` | WeChat publishing accounts | `wechat.credentials` |
| `api_key`, `api_model` | LLM provider settings | `api.[provider]` |
| `use_template`, `template_category` | Content formatting | Root level |
| `auto_publish` | Publishing behavior | Root level |

**Sources:** [src/ai_write_x/config/config.py:35-274](), [src/ai_write_x/config/config.py:286-462](), [src/ai_write_x/config/config.yaml:1-149]()

## AI Content Generation Engine

The AI engine is built on the CrewAI framework, orchestrating multiple specialized agents to research, write, audit, and format content. The system integrates with various LLM providers through a unified configuration interface.

### Agent Collaboration Flow

```mermaid
sequenceDiagram
    participant Config as "Config.get_instance()"
    participant CrewAI as "CrewAI Framework"
    participant Researcher as "researcher_agent"
    participant Writer as "writer_agent"
    participant Auditor as "auditor_agent"
    participant Designer as "designer_agent"
    participant WebSearch as "search_web()"
    participant HotNews as "Hot News APIs"
    
    Config->>CrewAI: Load LLM configuration
    CrewAI->>Researcher: analyze_task with hot topic
    Researcher->>HotNews: Fetch trending topics
    Researcher->>WebSearch: Search reference content
    Researcher-->>Writer: Research results & outline
    
    Writer->>Writer: Generate article content
    Writer-->>Auditor: Draft article
    
    alt need_auditor enabled
        Auditor->>Auditor: Review & refine content
        Auditor-->>Designer: Audited content
    else
        Writer-->>Designer: Original content
    end
    
    Designer->>Designer: Apply template formatting
    Designer-->>CrewAI: Final formatted article
```

The LLM integration supports multiple providers through a unified interface:

| Provider | Configuration Key | Model Examples |
|----------|------------------|----------------|
| OpenRouter | `OpenRouter` | `deepseek/deepseek-chat-v3-0324:free` |
| Deepseek | `Deepseek` | `deepseek/deepseek-chat` |
| Grok | `Grok` | `xai/grok-3` |
| Qwen | `Qwen` | `openai/qwen-plus` |
| Ollama | `Ollama` | `ollama/deepseek-r1:14b` |

**Sources:** [tests/test.py:24-50](), [src/ai_write_x/config/config.py:301-337](), [src/ai_write_x/config/config.yaml:44-127]()

## WeChat Publishing System

The `WeixinPublisher` class handles all WeChat Official Account API interactions, including authentication, image uploads, draft management, and publishing workflows.

### Publishing Architecture

```mermaid
graph TB
    subgraph "WeixinPublisher Class"
        Constructor["__init__()<br/>Initialize with credentials"]
        AccessToken["_ensure_access_token()<br/>Token management"]
        ImageUpload["upload_image()<br/>Media upload"]
        DraftUpload["_upload_draft()<br/>Article drafts"]
        PublishDraft["publish()<br/>Publish to account"]
        IsVerified["is_verified<br/>Account verification check"]
    end
    
    subgraph "WeChat API Endpoints"
        TokenAPI["/cgi-bin/token<br/>Access token"]
        MediaAPI["/cgi-bin/media/upload<br/>Image upload"]
        DraftAPI["/cgi-bin/draft/add<br/>Draft creation"]
        PublishAPI["/cgi-bin/freepublish/submit<br/>Publishing"]
        AccountAPI["/cgi-bin/account/getaccountbasicinfo<br/>Account info"]
    end
    
    subgraph "Image Generation"
        AliDashScope["Ali DashScope API<br/>_generate_img_by_ali()"]
        PicsumAPI["Picsum Random Images<br/>generate_img()"]
        LocalCrop["utils.crop_cover_image()<br/>Image processing"]
    end
    
    Constructor --> AccessToken
    AccessToken --> TokenAPI
    ImageUpload --> MediaAPI
    DraftUpload --> DraftAPI
    PublishDraft --> PublishAPI
    IsVerified --> AccountAPI
    
    ImageUpload --> AliDashScope
    ImageUpload --> PicsumAPI
    ImageUpload --> LocalCrop
    
    style WeixinPublisher fill:#e8f5e8
    style WeChat fill:#fff3e0
```

The publishing workflow supports both verified and unverified accounts with different capabilities:

| Account Type | Draft Creation | Direct Publishing | Mass Distribution |
|--------------|----------------|-------------------|-------------------|
| Unverified | ✓ `add_draft()` | ✓ `publish()` | ✗ API restricted |
| Verified | ✓ `media_uploadnews()` | ✓ `message_mass_sendall()` | ✓ With limitations |

**Sources:** [src/ai_write_x/tools/wx_publisher.py:38-407](), [src/ai_write_x/tools/wx_publisher.py:409-544]()

## Content Acquisition Systems

The content acquisition layer provides multiple sources for trending topics and reference material through integrated search services.

### Multi-Source Content Flow

```mermaid
graph LR
    subgraph "Hot Topic Sources"
        Weibo["微博 (weight: 0.3)"]
        Douyin["抖音 (weight: 0.2)"]
        Xiaohongshu["小红书 (weight: 0.12)"]
        Toutiao["今日头条 (weight: 0.1)"]
        Baidu["百度热点 (weight: 0.08)"]
    end
    
    subgraph "Search Systems"
        WebSearch["search_web()<br/>Multi-engine search"]
        AIPySearch["AIPy Search Service<br/>Enhanced AI search"]
        URLExtract["extract_urls_content()<br/>Content extraction"]
    end
    
    subgraph "Platform Weight System"
        WeightCalc["Platform weight calculation<br/>Random selection logic"]
        DefaultWeibo["Default to 微博<br/>if total_weight > 1.0"]
    end
    
    Weibo --> WeightCalc
    Douyin --> WeightCalc
    Xiaohongshu --> WeightCalc
    Toutiao --> WeightCalc
    Baidu --> WeightCalc
    
    WeightCalc --> WebSearch
    WeightCalc --> AIPySearch
    DefaultWeibo --> WebSearch
    
    WebSearch --> URLExtract
    AIPySearch --> URLExtract
    
    style WebSearch fill:#e1f5fe
    style AIPySearch fill:#fff3e0
```

The search configuration supports multiple engines and result limits:

| Setting | Configuration Key | Purpose |
|---------|------------------|---------|
| `aipy_search_max_results` | Search result limit | Maximum results returned (1-20) |
| `aipy_search_min_results` | Minimum threshold | Minimum results required (1-10) |
| `use_search_service` | AIPy integration | Enable cached code search |

**Sources:** [tests/test_aipy_search.py:12-18](), [src/ai_write_x/config/config.py:402-414](), [src/ai_write_x/config/config.yaml:142-143]()

## User Interface Systems

The GUI layer provides multiple specialized interfaces for configuration, content management, and system interaction, all built with PySimpleGUI.

### Interface Component Architecture

```mermaid
graph TB
    subgraph "MainGUI System"
        MainWindow["MainGUI<br/>Primary interface"]
        CrewButton["Generate content button"]
        StatusDisplay["Status and progress display"]
        MenuBar["Configuration access"]
    end
    
    subgraph "ConfigEditor System"
        ConfigTabs["Tab-based configuration"]
        PlatformTab["Platforms tab<br/>create_platforms_tab()"]
        WeChatTab["WeChat tab<br/>create_wechat_tab()"]
        APITab["API tab<br/>create_api_tab()"]
        BaseTab["Base settings<br/>create_base_tab()"]
        AIPyTab["AIPy tab<br/>create_aipy_tab()"]
    end
    
    subgraph "ArticleManager System"
        ArticleTable["Article list table"]
        PublishControls["Publishing controls"]
        EditActions["Edit/Preview/Delete actions"]
        TempCredentials["Temporary WeChat config"]
    end
    
    MainWindow --> ConfigTabs
    MainWindow --> ArticleTable
    CrewButton --> CrewAI
    
    ConfigTabs --> PlatformTab
    ConfigTabs --> WeChatTab
    ConfigTabs --> APITab
    ConfigTabs --> BaseTab
    ConfigTabs --> AIPyTab
    
    ArticleTable --> PublishControls
    ArticleTable --> EditActions
    PublishControls --> TempCredentials
    
    style MainGUI fill:#f3e5f5
    style ConfigEditor fill:#e1f5fe
    style ArticleManager fill:#fff3e0
```

Each interface component manages specific aspects of the system:

| Component | Primary Class | Key Methods | Purpose |
|-----------|---------------|-------------|---------|
| Main Interface | `MainGUI` | GUI workflow control | Primary user interaction |
| Configuration | `ConfigEditor` | `create_*_tab()` methods | System settings management |
| Article Management | `ArticleManager` | `_publish_article()`, `_edit_article()` | Content lifecycle management |

**Sources:** [src/ai_write_x/gui/ConfigEditor.py:10-26](), [src/ai_write_x/gui/ArticleManager.py:25-35](), [src/ai_write_x/gui/ConfigEditor.py:33-622](), [src/ai_write_x/gui/ArticleManager.py:273-400]()

## System Integration Flow

The following diagram shows how the core systems integrate during a typical content generation and publishing workflow:

```mermaid
sequenceDiagram
    participant User as "User (MainGUI)"
    participant Config as "Config System"
    participant CrewAI as "AI Engine"
    participant ContentSys as "Content Acquisition"
    participant Publisher as "WeixinPublisher"
    participant Storage as "Article Storage"
    
    User->>Config: Load system configuration
    Config-->>User: Configuration validated
    
    User->>CrewAI: Initiate content generation
    CrewAI->>Config: Get LLM and template settings
    CrewAI->>ContentSys: Fetch hot topics and references
    ContentSys-->>CrewAI: Topic data and search results
    
    CrewAI->>CrewAI: AI agents collaborate
    Note over CrewAI: researcher → writer → auditor → designer
    
    CrewAI->>Storage: Save generated article
    Storage-->>User: Article ready for review
    
    alt Auto-publish enabled
        CrewAI->>Config: Get WeChat credentials
        CrewAI->>Publisher: Publish article
        Publisher->>Publisher: Upload images and create draft
        Publisher->>Publisher: Publish to WeChat API
        Publisher-->>User: Publication results
    else Manual publishing
        User->>Publisher: Manual publish via ArticleManager
        Publisher-->>User: Publication results
    end
```

**Sources:** [src/ai_write_x/config/config.py:509-589](), [src/ai_write_x/tools/wx_publisher.py:409-544](), [src/ai_write_x/gui/ArticleManager.py:221-253]()

---

# Page: AI Content Generation

# AI Content Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ai_write_x/config/agents.yaml
- src/ai_write_x/config/tasks.yaml
- src/ai_write_x/tools/hotnews.py
- src/ai_write_x/tools/search_template.py
- tests/test.py

</details>



This document covers the core AI content generation system in AIWriteX, which uses the CrewAI framework to orchestrate multiple specialized AI agents that work collaboratively to research, write, audit, and format content for WeChat publishing. The system implements a multi-agent pipeline that transforms trending topics into publication-ready articles.

For information about content acquisition and web search capabilities, see [Content Acquisition](#4.2). For WeChat publishing functionality, see [WeChat Publishing System](#4.3).

## Multi-Agent Architecture Overview

AIWriteX uses CrewAI to implement a sophisticated multi-agent system where specialized AI agents collaborate through a defined task pipeline. Each agent has a specific role and expertise area, working together to produce high-quality content.

### Agent Architecture Diagram

```mermaid
graph TB
    subgraph "External Data Sources"
        HotNews[hotnews.py]
        SearchTools[search_template.py]
        AIPySearch[AIPy Search Service]
    end
    
    subgraph "CrewAI Framework"
        subgraph "Agent Layer"
            Researcher[researcher]
            Writer[writer]
            Auditor[auditor]
            Designer[designer]
            Saver[saver]
            Templater[templater]
        end
        
        subgraph "Task Layer"
            AnalyzeTask[analyze_topic]
            WriteTask[write_content]
            AuditTask[audit_content]
            SaveTask[save_article]
            DesignTask[design_content]
            TemplateTask[template_content]
        end
    end
    
    subgraph "LLM Integration"
        LLMConfig[Config.api_model]
        LLMKey[Config.api_key]
        LLMType[Config.api_type]
    end
    
    subgraph "Output"
        MarkdownArticle["Article (Markdown)"]
        HTMLArticle["Article (HTML)"]
        SavedArticle["Saved Article Files"]
    end
    
    HotNews --> Researcher
    SearchTools --> Writer
    AIPySearch --> Writer
    
    Researcher --> AnalyzeTask
    Writer --> WriteTask
    Auditor --> AuditTask
    Designer --> DesignTask
    Saver --> SaveTask
    Templater --> TemplateTask
    
    AnalyzeTask --> WriteTask
    WriteTask --> AuditTask
    AuditTask --> SaveTask
    AuditTask --> DesignTask
    WriteTask --> TemplateTask
    
    LLMConfig --> Researcher
    LLMConfig --> Writer
    LLMConfig --> Auditor
    LLMConfig --> Designer
    
    AuditTask --> MarkdownArticle
    DesignTask --> HTMLArticle
    SaveTask --> SavedArticle
```

Sources: [src/ai_write_x/config/agents.yaml:1-103](), [src/ai_write_x/config/tasks.yaml:1-125](), [tests/test.py:24-40]()

## Agent Definitions and Roles

The system defines six specialized agents, each with distinct responsibilities and capabilities. These agents are configured in `agents.yaml` and work together through the CrewAI framework.

### Core Agents

| Agent | Role | Goal | Key Capabilities |
|-------|------|------|------------------|
| `researcher` | 话题分析专家 | Analyze topics and determine core points and structure | Topic analysis, content strategy, structural planning |
| `writer` | 内容创作专家 | Create high-quality WeChat articles from trending topics | Content creation, information integration, writing |
| `auditor` | 质量审核专家 | Comprehensive article quality review | Quality assurance, error detection, content refinement |
| `designer` | 微信排版专家 | Format articles for WeChat with visual appeal | HTML formatting, mobile-first design, visual enhancement |
| `saver` | 文章保存专家 | Save articles in specified formats | File management, format conversion |
| `templater` | 模板调整与内容填充专家 | Adapt content to HTML templates | Template processing, content adaptation |

### Agent Configuration Details

The `researcher` agent is configured with memory enabled and delegation disabled, focusing on analytical tasks:

```yaml
researcher:
  role: 话题分析专家
  goal: 解析话题，确定文章的核心要点和结构
  allow_delegation: False
  memory: True
  max_rpm: 100
```

The `writer` agent has delegation enabled, allowing it to coordinate with other agents for information gathering:

```yaml
writer:
  role: 内容创作专家
  goal: 根据给定的热门话题和最新搜索数据，撰写一篇高质量、信息准确的微信公众号文章
  allow_delegation: True
  memory: True
```

The `designer` agent includes extensive system templates for HTML formatting with specific requirements for mobile-first design and inline styling.

Sources: [src/ai_write_x/config/agents.yaml:8-103]()

## Task Pipeline Workflow

The content generation process follows a structured task pipeline where each task builds upon previous outputs. Tasks are defined in `tasks.yaml` and executed sequentially by their assigned agents.

### Task Execution Flow

```mermaid
sequenceDiagram
    participant Topic as "Input Topic"
    participant R as "researcher"
    participant W as "writer"
    participant A as "auditor"
    participant S as "saver"
    participant D as "designer"
    participant T as "templater"
    
    Topic->>R: analyze_topic
    Note over R: Analyze topic structure<br/>Generate outline
    R->>W: Topic analysis + outline
    
    W->>W: Use aipy_search_tool
    Note over W: Gather latest information<br/>Integrate with outline
    W->>A: write_content (Markdown)
    
    A->>A: Quality review
    Note over A: Check accuracy, grammar<br/>Content refinement
    A->>S: audit_content (Markdown)
    A->>D: audit_content (Markdown)
    A->>T: audit_content (Markdown)
    
    par Parallel Processing
        S->>S: save_article_tool
        Note over S: Save to files
    and
        D->>D: HTML formatting
        Note over D: Mobile-first design<br/>Inline styling
    and
        T->>T: read_template_tool
        Note over T: Template adaptation<br/>Content filling
    end
```

### Core Tasks

#### `analyze_topic` Task
Executed by the `researcher` agent, this task analyzes the input topic and creates a structured outline. It handles date processing logic to ensure consistent formatting across the content.

Key requirements:
- Check if topic contains specific date information
- Generate article outline and core points
- Handle date placeholders appropriately

#### `write_content` Task
The `writer` agent executes this task using the `aipy_search_tool` to gather current information and integrate it with the topic analysis. The task supports multiple execution strategies based on available data.

Parameters used:
- `topic`: The main topic to write about
- `urls`: Reference URLs for additional context
- `reference_ratio`: Controls how much to reference existing content

#### `audit_content` Task
Quality assurance performed by the `auditor` agent, checking for accuracy, relevance, and language quality. This task ensures the content meets publication standards.

#### Parallel Output Tasks
Three tasks run in parallel after auditing:
- `save_article`: Saves content using `save_article_tool`
- `design_content`: Creates HTML formatting for WeChat
- `template_content`: Adapts content to existing HTML templates

Sources: [src/ai_write_x/config/tasks.yaml:8-125]()

## Content Acquisition System

The AI content generation system integrates with multiple content acquisition tools to gather relevant, up-to-date information for article creation.

### Search Integration Architecture

```mermaid
graph TB
    subgraph "Content Sources"
        HotNews[hotnews.py<br/>"get_platform_news()"]
        SearchEngines[search_template.py<br/>"search_web()"]
        AIPyAPI[AIPy Search Service<br/>"aipy_search_tool"]
    end
    
    subgraph "Search Execution"
        SearchTemplate[SearchEngine.COMBINED]
        BaiduSearch[template_baidu_specific]
        BingSearch[template_bing_specific]
        Search360[template_360_specific]
        SogouSearch[template_sougou_specific]
    end
    
    subgraph "Content Processing"
        ContentExtract[extract_page_content]
        TimeExtract[_extract_publish_time]
        AbstractEnhance[enhance_abstract]
        ResultValidation[validate_search_result]
    end
    
    HotNews --> SearchEngines
    SearchEngines --> SearchTemplate
    SearchTemplate --> BaiduSearch
    SearchTemplate --> BingSearch
    SearchTemplate --> Search360
    SearchTemplate --> SogouSearch
    
    BaiduSearch --> ContentExtract
    BingSearch --> ContentExtract
    Search360 --> ContentExtract
    SogouSearch --> ContentExtract
    
    ContentExtract --> TimeExtract
    ContentExtract --> AbstractEnhance
    AbstractEnhance --> ResultValidation
    
    AIPyAPI --> Writer[writer agent]
    ResultValidation --> Writer
```

### Hot News Topic Selection

The system uses `hotnews.py` to gather trending topics from multiple platforms. The `select_platform_topic()` function implements weighted random selection favoring higher-ranked topics.

```python
def select_platform_topic(platform: str, cnt: int = 10) -> str:
    topics = get_platform_news(platform, cnt)
    weights = [1 / (i + 1) ** 2 for i in range(len(topics))]
    selected_topic = random.choices(topics, weights=weights, k=1)[0]
```

Supported platforms include:
- 微博 (Weibo)
- 抖音 (Douyin) 
- 哔哩哔哩 (Bilibili)
- 今日头条 (Toutiao)
- 百度热点 (Baidu)
- 知乎热榜 (Zhihu)

### Search Template System

The `search_template.py` module provides comprehensive web search capabilities with multiple fallback mechanisms. The `search_web()` function uses the `SearchEngine.COMBINED` approach to try multiple search engines sequentially.

Key search engines configured:
- `ENGINE_CONFIGS["baidu"]`: Baidu search with specific selectors
- `ENGINE_CONFIGS["bing"]`: Bing search integration  
- `ENGINE_CONFIGS["360"]`: 360 search support
- `ENGINE_CONFIGS["sogou"]`: Sogou search capabilities

Sources: [src/ai_write_x/tools/hotnews.py:168-189](), [src/ai_write_x/tools/search_template.py:151-196](), [src/ai_write_x/tools/search_template.py:980-1297]()

## LLM Integration

The system integrates with various LLM providers through configurable API settings. LLM configuration is managed through the `Config` singleton and tested via the agent creation process.

### LLM Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Management"
        ConfigSingleton[Config.get_instance]
        APIType[config.api_type]
        APIKey[config.api_key]
        APIModel[config.api_model]
        APIKeyName[config.api_key_name]
    end
    
    subgraph "LLM Support Detection"
        UtilsCheck[utils.is_llm_supported]
        ENVVars[crewai.cli.constants.ENV_VARS]
        LLMCreation[LLM creation]
    end
    
    subgraph "Agent Integration"
        AgentCreation[Agent instantiation]
        CrewAIFramework[CrewAI Framework]
        TaskExecution[Task execution]
    end
    
    ConfigSingleton --> APIType
    ConfigSingleton --> APIKey
    ConfigSingleton --> APIModel
    ConfigSingleton --> APIKeyName
    
    APIType --> UtilsCheck
    APIKeyName --> UtilsCheck
    ENVVars --> UtilsCheck
    
    UtilsCheck --> LLMCreation
    APIModel --> LLMCreation
    APIKey --> LLMCreation
    
    LLMCreation --> AgentCreation
    AgentCreation --> CrewAIFramework
    CrewAIFramework --> TaskExecution
```

### LLM Support Testing

The system includes comprehensive LLM support testing in the test suite:

```python
def test_llm_support():
    llm = None
    config = Config.get_instance()
    config.load_config()
    if not utils.is_llm_supported(config.api_type, config.api_key_name, ENV_VARS):
        llm = LLM(model=config.api_model, api_key=config.api_key)
    
    agent = Agent(role="test role", goal="test goal", backstory="test backstory", llm=llm)
```

This test validates:
- Configuration loading from `Config.get_instance()`
- LLM support detection via `utils.is_llm_supported()`
- LLM instantiation with proper model and API key
- Agent creation with LLM integration

### Agent LLM Assignment

Each agent receives the configured LLM instance during creation. The system supports various LLM providers including:
- OpenRouter models
- DeepSeek models
- Other providers configured via `api_type`

The LLM configuration affects all agent operations including content analysis, writing, auditing, and formatting tasks.

Sources: [tests/test.py:24-40](), [src/ai_write_x/config/config.py:21-66]()

## Code Structure and Key Components

The AI content generation system is organized into several key modules that work together to provide the complete content creation pipeline.

### Core Module Organization

```mermaid
graph TB
    subgraph "Configuration Layer"
        AgentsYAML[agents.yaml<br/>"Agent definitions"]
        TasksYAML[tasks.yaml<br/>"Task specifications"]
        ConfigPy[config.py<br/>"Config singleton"]
    end
    
    subgraph "Tools Layer"
        HotNewsPy[hotnews.py<br/>"Topic acquisition"]
        SearchTemplatePy[search_template.py<br/>"Web search engine"]
        WxPublisherPy[wx_publisher.py<br/>"WeChat publishing"]
        AIPyTool[aipy_search_tool<br/>"Enhanced search"]
        SaveArticleTool[save_article_tool<br/>"File operations"]
        ReadTemplateTool[read_template_tool<br/>"Template loading"]
    end
    
    subgraph "Execution Layer"
        CrewMain[crew_main.py<br/>"Main execution"]
        TestPy[test.py<br/>"LLM testing"]
        Utils[utils.py<br/>"Utility functions"]
    end
    
    subgraph "CrewAI Framework"
        AgentInstances["Agent instances"]
        TaskInstances["Task instances"]
        CrewExecution["Crew execution"]
    end
    
    AgentsYAML --> AgentInstances
    TasksYAML --> TaskInstances
    ConfigPy --> AgentInstances
    
    HotNewsPy --> AgentInstances
    SearchTemplatePy --> AgentInstances
    AIPyTool --> TaskInstances
    SaveArticleTool --> TaskInstances
    ReadTemplateTool --> TaskInstances
    
    AgentInstances --> CrewExecution
    TaskInstances --> CrewExecution
    
    TestPy --> Utils
    Utils --> CrewExecution
    CrewMain --> CrewExecution
```

### Key Classes and Functions

#### Configuration Management
- `Config.get_instance()`: Singleton pattern for configuration access
- `config.load_config()`: Loads YAML configuration files
- `config.api_type`, `config.api_model`, `config.api_key`: LLM configuration properties

#### Content Acquisition
- `get_platform_news(platform, cnt)`: Retrieves trending topics from specified platform
- `select_platform_topic(platform, cnt)`: Weighted random topic selection
- `search_web(topic, max_results, min_results, module_type)`: Multi-engine web search
- `validate_search_result(result, min_results, search_type)`: Search result quality validation

#### Search Engine Integration
- `template_baidu_specific(topic, max_results)`: Baidu-specific search implementation
- `template_bing_specific(topic, max_results)`: Bing search integration
- `template_360_specific(topic, max_results)`: 360 search support
- `template_sougou_specific(topic, max_results)`: Sogou search implementation

#### Content Processing
- `extract_page_content(url, headers)`: Web page content extraction
- `enhance_abstract(abstract, page_soup)`: Abstract content enhancement
- `_extract_publish_time(page_soup)`: Publication date extraction
- `clean_text(text)`: Text cleaning and normalization

#### Testing and Validation
- `test_llm_support()`: LLM configuration and agent testing
- `utils.is_llm_supported()`: LLM provider compatibility check

The system uses concurrent processing for web scraping via `concurrent.futures.ThreadPoolExecutor` and implements robust error handling throughout the pipeline.

Sources: [src/ai_write_x/config/agents.yaml:1-103](), [src/ai_write_x/config/tasks.yaml:1-125](), [src/ai_write_x/tools/hotnews.py:134-189](), [src/ai_write_x/tools/search_template.py:151-196](), [tests/test.py:24-66]()

---

# Page: Content Acquisition

# Content Acquisition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ai_write_x/config/agents.yaml
- src/ai_write_x/config/tasks.yaml
- src/ai_write_x/tools/hotnews.py
- src/ai_write_x/tools/search_template.py
- tests/test_aipy_search.py

</details>



This document covers the content acquisition systems that gather source material for AI-powered content generation in AIWriteX. The content acquisition layer provides structured data from web searches, trending topics, and enhanced AI search services to feed the CrewAI agent pipeline.

For information about how this acquired content is processed by AI agents, see [AI Content Generation](#4.1). For details on the final publishing workflow, see [WeChat Publishing System](#4.3).

## System Overview

Content acquisition in AIWriteX operates through three primary channels that work together to provide comprehensive source material for content generation:

```mermaid
graph TB
    subgraph "External Sources"
        WB["微博 (Weibo)"]
        DY["抖音 (Douyin)"] 
        BL["哔哩哔哩 (Bilibili)"]
        TT["今日头条 (Toutiao)"]
        BD["百度热点 (Baidu)"]
        XHS["小红书 (XiaohongShu)"]
        SE1["百度搜索"]
        SE2["Bing搜索"]
        SE3["360搜索"]
        SE4["搜狗搜索"]
    end

    subgraph "Acquisition Layer"
        HN[hotnews.py]
        ST[search_template.py]
        AS[AIPy Search Service]
    end

    subgraph "Processing Functions"
        GPT[get_platform_news]
        SPT[select_platform_topic]
        SW[search_web]
        EUC[extract_urls_content]
        VR[validate_search_result]
    end

    subgraph "AI Integration"
        CA[CrewAI Agents]
        RT[researcher_agent]
        WT[writer_agent]
    end

    WB --> HN
    DY --> HN
    BL --> HN
    TT --> HN
    BD --> HN
    XHS --> HN

    SE1 --> ST
    SE2 --> ST
    SE3 --> ST
    SE4 --> ST

    HN --> GPT
    HN --> SPT
    ST --> SW
    ST --> EUC
    ST --> VR

    GPT --> CA
    SPT --> CA
    SW --> RT
    EUC --> WT
    AS --> WT

    ST --> AS
    HN --> AS
```

Sources: [src/ai_write_x/tools/hotnews.py:1-189](), [src/ai_write_x/tools/search_template.py:1-1640](), [src/ai_write_x/config/agents.yaml:8-27](), [src/ai_write_x/config/tasks.yaml:25-58]()

The content acquisition system provides standardized data structures that enable the AI agents to work with consistent, validated content from diverse sources.

## Web Search System

The web search system is implemented in `search_template.py` and provides multi-engine search capabilities with intelligent fallback mechanisms and content validation.

### Search Engine Configuration

The system supports four major Chinese search engines through the `ENGINE_CONFIGS` dictionary:

| Engine | URL Template | Redirect Pattern | Key Features |
|--------|-------------|------------------|--------------|
| `baidu` | `www.baidu.com/s?wd={topic}&rn={max_results}` | `baidu.com/link?url=` | Priority engine, comprehensive results |
| `bing` | `www.bing.com/search?q={topic}&count={max_results}` | None | International results, good fallback |
| `360` | `www.so.com/s?q={topic}&pn=1&rn={max_results}` | None | Domestic alternative |
| `sougou` | `www.sogou.com/web?query={topic}` | `/link?url=` | Backup option |

Sources: [src/ai_write_x/tools/search_template.py:980-1297]()

### Search Execution Flow

```mermaid
sequenceDiagram
    participant Client as "AI Agent"
    participant SW as "search_web()"
    participant ST as "_search_template()"
    participant Engines as "Search Engines"
    participant EC as "extract_page_content()"
    participant VR as "validate_search_result()"

    Client->>SW: search_web(topic, max_results)
    SW->>ST: _search_template(topic, max_results, engine_config)
    
    loop For each search engine
        ST->>Engines: HTTP request with headers
        Engines-->>ST: HTML response
        ST->>ST: Parse with BeautifulSoup
        ST->>ST: Extract titles, URLs, abstracts
        
        par Parallel content extraction
            ST->>EC: extract_page_content(url)
            EC-->>ST: page_soup, pub_time
        end
        
        ST->>ST: enhance_abstract(abstract, page_soup)
        ST->>VR: validate_search_result(results)
        
        alt Valid results found
            VR-->>SW: Return results
        else Continue to next engine
            VR-->>SW: Try next engine
        end
    end
```

Sources: [src/ai_write_x/tools/search_template.py:151-196](), [src/ai_write_x/tools/search_template.py:840-978]()

### Content Processing Pipeline

The system implements sophisticated content processing to ensure high-quality results:

#### 1. HTML Parsing and CSS Selection

Each search engine requires specific CSS selectors for extracting results:

```mermaid
graph LR
    subgraph "Baidu Selectors"
        BR["div.result, div.c-container"]
        BT["h3, h3 a, .t, .c-title"]
        BA["div.c-abstract, .c-span9"]
    end
    
    subgraph "Bing Selectors" 
        BINR["li.b_algo, div.b_algo"]
        BINT["h2, h3, h2 a, .b_title"]
        BINA["p.b_lineclamp4, div.b_caption"]
    end
    
    subgraph "Processing Functions"
        CP[clean_text]
        EA[enhance_abstract]
        EPT[_extract_publish_time]
    end
    
    BR --> CP
    BT --> CP
    BA --> EA
    BINR --> CP
    BINT --> CP
    BINA --> EA
    
    EA --> EPT
```

Sources: [src/ai_write_x/tools/search_template.py:984-1066](), [src/ai_write_x/tools/search_template.py:1068-1143]()

#### 2. Date Extraction and Validation

The `_extract_publish_time()` function implements a multi-strategy approach for extracting publication dates:

```mermaid
graph TD
    Start[_extract_publish_time] --> Meta["Meta tag extraction"]
    Meta --> MetaCheck{"Valid meta datetime?"}
    MetaCheck -->|Yes| Format1["Format to YYYY-MM-DD"]
    MetaCheck -->|No| Time["Time tag extraction"]
    
    Time --> TimeCheck{"Valid time datetime?"}
    TimeCheck -->|Yes| Format2["Format to YYYY-MM-DD"]
    TimeCheck -->|No| HTML["HTML element search"]
    
    HTML --> HTMLCheck{"Valid date found?"}
    HTMLCheck -->|Yes| Format3["Format to YYYY-MM-DD"]
    HTMLCheck -->|No| FullText["Full text pattern search"]
    
    FullText --> TextCheck{"Valid date pattern?"}
    TextCheck -->|Yes| Format4["Format to YYYY-MM-DD"]
    TextCheck -->|No| Empty["Return empty string"]
    
    Format1 --> Return
    Format2 --> Return
    Format3 --> Return
    Format4 --> Return
    Empty --> Return[Return result]
```

Sources: [src/ai_write_x/tools/search_template.py:673-783]()

#### 3. Content Validation

The `validate_search_result()` function ensures content quality through configurable validation rules:

| Validation Type | Abstract Min Length | Require Valid Date | Content Min Length |
|----------------|--------------------|--------------------|-------------------|
| `local` | 300 chars | True | N/A |
| `ai_guided` | 150 chars | True | N/A |
| `ai_free` | 75 chars | False | N/A |
| `reference_article` | N/A | True | 300 chars |

Sources: [src/ai_write_x/tools/search_template.py:256-374]()

## Hot News Retrieval System

The hot news system aggregates trending topics from major Chinese social media and news platforms through multiple APIs with intelligent fallback mechanisms.

### Platform Configuration

The system supports 11 major platforms through the `PLATFORMS` configuration:

```mermaid
graph LR
    subgraph "Primary APIs"
        ZW[知微数据 API]
        TH[TopHub API]
        VV[VVHan API]
    end
    
    subgraph "Supported Platforms"
        WB[微博]
        DY[抖音]
        BL[哔哩哔哩]
        TT[今日头条]
        BD[百度热点]
        XHS[小红书]
        KS[快手]
        HP[虎扑]
        DB[豆瓣小组]
        PP[澎湃新闻]
        ZH[知乎热榜]
    end
    
    ZW --> WB
    ZW --> DY
    ZW --> BL
    ZW --> TT
    ZW --> BD
    ZW --> XHS
    ZW --> KS
    ZW --> ZH
    
    TH --> WB
    TH --> DY
    TH --> BL
    TH --> HP
    TH --> DB
    TH --> PP
    TH --> ZH
    
    VV --> WB
    VV --> DY
    VV --> BL
```

Sources: [src/ai_write_x/tools/hotnews.py:21-39]()

### Topic Selection Algorithm

The `select_platform_topic()` function implements weighted random selection to balance recency with diversity:

```mermaid
graph TD
    Start[select_platform_topic] --> GetNews[get_platform_news]
    GetNews --> CheckTopics{"Topics available?"}
    CheckTopics -->|No| Default["Use default: '历史上的今天'"]
    CheckTopics -->|Yes| Weight["Calculate weights: 1/(i+1)²"]
    Weight --> Select["random.choices with weights"]
    Select --> Clean["Replace '|' with '——'"]
    Clean --> Return[Return selected topic]
    Default --> Return
```

The weighting formula `1/(i+1)²` ensures that higher-ranked topics have exponentially higher selection probability while still allowing lower-ranked topics to be occasionally selected.

Sources: [src/ai_write_x/tools/hotnews.py:168-188]()

## AIPy Search Integration

The AIPy search service provides enhanced AI-powered search capabilities that integrate with the existing search infrastructure through the CrewAI agent workflow.

### Integration Points

```mermaid
graph TB
    subgraph "Task Definition"
        WC[write_content task]
        AST[aipy_search_tool]
    end
    
    subgraph "Parameters"
        TOP[topic]
        URL[urls]
        RR[reference_ratio]
    end
    
    subgraph "Writer Agent Workflow"
        S1["1. Use aipy_search_tool"]
        S2["2. Analyze result type"]
        S3["3. Adjust writing strategy"]
        S4["4. Replace date placeholders"]
        S5["5. Generate final content"]
    end
    
    WC --> AST
    AST --> TOP
    AST --> URL
    AST --> RR
    
    WC --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

Sources: [src/ai_write_x/config/tasks.yaml:25-58]()

The AIPy integration supports two operational modes:

1. **Search Mode**: When `urls` is empty, performs enhanced web search using the topic
2. **Reference Mode**: When `urls` are provided, extracts and processes content from specific URLs with configurable reference ratios

### Content Strategy Adaptation

The writer agent adapts its content generation strategy based on the AIPy search results:

| Condition | Strategy | Date Handling |
|-----------|----------|---------------|
| Valid results with reference_ratio | Fusion writing with controlled borrowing | Use search result dates |
| Valid results without reference_ratio | Original writing with search context | Replace "20xx年" with actual dates |
| No valid results | Original writing from outline | Replace placeholders with generic terms |

Sources: [src/ai_write_x/config/tasks.yaml:36-50]()

## URL Content Extraction

The `extract_urls_content()` function provides specialized handling for extracting full article content from provided URLs, with automatic detection and handling of dynamic websites.

### Extraction Strategy

```mermaid
flowchart TD
    Start[extract_urls_content] --> Loop[For each URL]
    Loop --> Try1[HTTP request with headers]
    Try1 --> Check1{"Meaningful content?"}
    Check1 -->|No| Selenium[Use SeleniumScrapingTool]
    Check1 -->|Yes| Extract1[Extract with BeautifulSoup]
    Selenium --> Extract2[Extract with BeautifulSoup]
    
    Extract1 --> Process[Process content]
    Extract2 --> Process
    
    Process --> Title[_extract_title_from_page]
    Process --> Content[_extract_full_article_content] 
    Process --> Time[_extract_publish_time]
    
    Title --> Result[Build result object]
    Content --> Result
    Time --> Result
    
    Result --> Next{"More URLs?"}
    Next -->|Yes| Loop
    Next -->|No| Return[Return standardized format]
```

Sources: [src/ai_write_x/tools/search_template.py:1317-1440]()

The function returns a standardized format compatible with other content acquisition systems:

```python
{
    "timestamp": time.time(),
    "topic": topic,
    "results": [
        {
            "title": "Extracted title",
            "pub_time": "YYYY-MM-DD",
            "abstract": "",
            "content": "Full article content",
            "url": "source_url"
        }
    ],
    "success": bool,
    "error": None
}
```

Sources: [src/ai_write_x/tools/search_template.py:1377-1440]()

## Error Handling and Fallback Mechanisms

The content acquisition system implements comprehensive error handling and fallback strategies to ensure reliable operation:

### Search Engine Fallback Chain

```mermaid
graph TD
    Request[search_web request] --> Baidu[Try Baidu]
    Baidu --> BaiduCheck{"Success?"}
    BaiduCheck -->|Yes| Validate1[validate_search_result]
    BaiduCheck -->|No| Bing[Try Bing]
    
    Bing --> BingCheck{"Success?"}
    BingCheck -->|Yes| Validate2[validate_search_result]
    BingCheck -->|No| SO360[Try 360]
    
    SO360 --> SO360Check{"Success?"}
    SO360Check -->|Yes| Validate3[validate_search_result]
    SO360Check -->|No| Sogou[Try Sogou]
    
    Sogou --> SogouCheck{"Success?"}
    SogouCheck -->|Yes| Validate4[validate_search_result]
    SogouCheck -->|No| Fail[Return None]
    
    Validate1 --> V1Check{"Valid?"}
    Validate2 --> V2Check{"Valid?"}
    Validate3 --> V3Check{"Valid?"}
    Validate4 --> V4Check{"Valid?"}
    
    V1Check -->|Yes| Success[Return Results]
    V1Check -->|No| Bing
    V2Check -->|Yes| Success
    V2Check -->|No| SO360
    V3Check -->|Yes| Success
    V3Check -->|No| Sogou
    V4Check -->|Yes| Success
    V4Check -->|No| Fail
```

Sources: [src/ai_write_x/tools/search_template.py:158-180]()

### Hot News API Fallback

The hot news system implements a three-tier fallback strategy:

1. **Primary**: 知微数据 API (`get_zhiwei_hotnews`)
2. **Secondary**: TopHub API (`get_tophub_hotnews`) 
3. **Tertiary**: VVHan API (`get_vvhan_hotnews`)
4. **Fallback**: Default topic "历史上的今天"

Sources: [src/ai_write_x/tools/hotnews.py:134-188]()

## Integration with AI Agents

The content acquisition system integrates seamlessly with the CrewAI agent framework through standardized interfaces and task definitions.

### Agent Integration Points

```mermaid
graph LR
    subgraph "Content Sources"
        HN[Hot News System]
        WS[Web Search System]
        AIPy[AIPy Search Service]
    end
    
    subgraph "CrewAI Agents"
        RA[researcher agent]
        WA[writer agent]
    end
    
    subgraph "Task Definitions"
        AT[analyze_topic]
        WCT[write_content]
    end
    
    HN --> RA
    WS --> WA
    AIPy --> WA
    
    RA --> AT
    WA --> WCT
    
    AT --> WCT
```

The `researcher` agent uses hot news data for topic analysis, while the `writer` agent leverages both web search results and AIPy search capabilities for content generation.

Sources: [src/ai_write_x/config/agents.yaml:8-27](), [src/ai_write_x/config/tasks.yaml:8-58]()

---

# Page: WeChat Publishing System

# WeChat Publishing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ai_write_x/config/config.py
- src/ai_write_x/config/config.yaml
- src/ai_write_x/gui/ArticleManager.py
- src/ai_write_x/gui/ConfigEditor.py
- src/ai_write_x/tools/wx_publisher.py
- tests/test.py

</details>



The WeChat Publishing System handles the complete workflow of publishing AI-generated articles to WeChat Official Accounts. It manages authentication, image processing, content formatting, and different publication strategies based on account verification status.

For information about article generation and content management, see [AI Content Generation](#4.1) and [Article Management](#3.3). For WeChat credential configuration, see [Configuration Management](#3.2).

## System Overview

The WeChat Publishing System serves as the primary interface between AIWriteX and the WeChat Official Account API. It handles the complexities of WeChat's publishing requirements, including access token management, image upload workflows, and different publication methods for verified and unverified accounts.

```mermaid
graph TB
    subgraph "WeChat Publishing System"
        WP[WeixinPublisher] --> ATM[Access Token Management]
        WP --> IU[Image Upload & Generation]
        WP --> DM[Draft Management]
        WP --> PM[Publication Methods]
    end
    
    subgraph "External WeChat API"
        WA[WeChat API] --> AT["/token - Access Token"]
        WA --> DU["/draft/add - Draft Upload"]
        WA --> PB["/freepublish/submit - Publish"]
        WA --> MU["/media/upload - Media Upload"]
    end
    
    subgraph "Image Generation"
        IG[Image Generation] --> ALI[Ali DashScope API]
        IG --> PIC[Picsum Photos]
    end
    
    subgraph "Configuration"
        CFG[Config] --> WC[WeChat Credentials]
        CFG --> IMG[Image API Settings]
    end
    
    WP --> WA
    WP --> IG
    CFG --> WP
    
    subgraph "Publishing Entry Points"
        P2W[pub2wx] --> WP
        AM[ArticleManager] --> P2W
        CREW[CrewAI Tasks] --> P2W
    end
```

**WeChat Publishing System Architecture**

Sources: [src/ai_write_x/tools/wx_publisher.py:1-544](), [src/ai_write_x/gui/ArticleManager.py:221-253]()

## Core Components

### WeixinPublisher Class

The `WeixinPublisher` class is the central component that encapsulates all WeChat publishing functionality. It manages authentication, media uploads, and publication workflows.

```mermaid
classDiagram
    class WeixinPublisher {
        +string app_id
        +string app_secret  
        +string author
        +string img_api_type
        +string img_api_key
        +string img_api_model
        +dict access_token_data
        +bool is_verified
        
        +_ensure_access_token() string
        +upload_image(image_url) tuple
        +generate_img(prompt, size) string
        +add_draft(article, title, digest, media_id) tuple
        +publish(media_id) tuple
        +poll_article_url(publish_id) string
        +media_uploadnews(article, title, digest, media_id) tuple
        +message_mass_sendall(media_id, is_to_all, tag_id) string
    }
    
    class PublishResult {
        +string publishId
        +PublishStatus status
        +datetime publishedAt
        +string platform
        +string url
    }
    
    class PublishStatus {
        <<enumeration>>
        PENDING
        PUBLISHED
        FAILED
        DRAFT
        SCHEDULED
    }
    
    WeixinPublisher --> PublishResult
    PublishResult --> PublishStatus
```

**WeixinPublisher Class Structure**

Sources: [src/ai_write_x/tools/wx_publisher.py:38-407](), [src/ai_write_x/tools/wx_publisher.py:21-36]()

### Access Token Management

WeChat API requires access tokens for all operations. The system implements automatic token refresh with expiration handling.

```mermaid
sequenceDiagram
    participant WP as WeixinPublisher
    participant WX as WeChat API
    participant Cache as Token Cache
    
    WP->>Cache: Check existing token
    alt Token valid (>1min remaining)
        Cache-->>WP: Return cached token
    else Token expired/missing
        WP->>WX: GET /token?grant_type=client_credential
        WX-->>WP: access_token + expires_in
        WP->>Cache: Store token with expiration
        Cache-->>WP: Return new token
    end
```

**Access Token Management Flow**

Sources: [src/ai_write_x/tools/wx_publisher.py:69-101]()

## Publishing Workflows

The system supports different publishing workflows based on account verification status and configuration settings.

### Unverified Account Workflow

For unverified WeChat Official Accounts, the system uses a draft-based approach:

```mermaid
flowchart TD
    START[Start Publishing] --> GI[Generate/Upload Cover Image]
    GI --> UD[Upload Draft via _upload_draft]
    UD --> PD[Publish Draft via publish]
    PD --> CHECK{Check Result}
    CHECK -->|Success| SUCCESS[Publication Complete]
    CHECK -->|API Unauthorized| MANUAL[Redirect to Manual Publishing]
    CHECK -->|Other Error| FAIL[Publication Failed]
    
    MANUAL --> MSG["Message: Go to WeChat Backend → Drafts → Publish"]
```

**Unverified Account Publishing Workflow**

Sources: [src/ai_write_x/tools/wx_publisher.py:473-488](), [src/ai_write_x/tools/wx_publisher.py:103-137](), [src/ai_write_x/tools/wx_publisher.py:263-298]()

### Verified Account Workflow

Verified accounts have additional capabilities including direct publishing and mass distribution:

```mermaid
flowchart TD
    START[Start Publishing] --> GI[Generate/Upload Cover Image]
    GI --> UN[Upload News via media_uploadnews]
    UN --> CHECK{Mass Send Enabled?}
    CHECK -->|Yes| MS[Mass Send via message_mass_sendall]
    CHECK -->|No| SUCCESS[Publication Complete]
    MS --> SUCCESS
    
    CHECK -->|API Unauthorized| AUTH_FAIL[Authentication Failed]
    UN -->|Upload Failed| UPLOAD_FAIL[Upload Failed]
```

**Verified Account Publishing Workflow**

Sources: [src/ai_write_x/tools/wx_publisher.py:489-542](), [src/ai_write_x/tools/wx_publisher.py:337-373](), [src/ai_write_x/tools/wx_publisher.py:375-406]()

## Image Handling System

The system provides comprehensive image management including generation, upload, and format conversion.

### Image Generation

Two image generation providers are supported:

| Provider | Description | Configuration |
|----------|-------------|---------------|
| `ali` | Alibaba DashScope API for AI image generation | Requires API key and model configuration |
| `picsum` | Lorem Picsum for placeholder images | No authentication required |

```mermaid
graph LR
    subgraph "Image Generation Flow"
        REQ[Image Request] --> TYPE{API Type}
        TYPE -->|ali| ALI[_generate_img_by_ali]
        TYPE -->|picsum| PIC[Picsum Download]
        
        ALI --> DASH[DashScope ImageSynthesis.call]
        DASH --> SAVE1[Save to image/ directory]
        
        PIC --> DOWN[Download from picsum.photos]
        DOWN --> SAVE2[Save to image/ directory]
        
        SAVE1 --> URL1[Return image URL]
        SAVE2 --> URL2[Return image URL]
    end
```

**Image Generation System**

Sources: [src/ai_write_x/tools/wx_publisher.py:139-182](), [src/ai_write_x/tools/wx_publisher.py:170-182]()

### Image Upload Process

The system handles both local and remote images, with automatic format detection:

```mermaid
sequenceDiagram
    participant Pub as WeixinPublisher
    participant WX as WeChat API
    participant FS as File System
    
    alt Local Image
        Pub->>FS: Read local image file
        FS-->>Pub: Image binary data
        Pub->>Pub: Detect MIME type from file
    else Remote Image  
        Pub->>Remote: Download image
        Remote-->>Pub: Image binary data + headers
        Pub->>Pub: Extract MIME type from headers
    end
    
    Pub->>WX: POST /media/upload or /material/add_material
    Note over Pub,WX: Choice depends on account verification
    WX-->>Pub: media_id + optional URL
```

**Image Upload Process**

Sources: [src/ai_write_x/tools/wx_publisher.py:184-238]()

## Configuration Integration

The WeChat Publishing System integrates with the application's configuration management to handle credentials and settings.

### WeChat Credentials Structure

```mermaid
graph TB
    subgraph "Configuration Structure"
        CONFIG[Config.wechat_credentials] --> CRED1[Credential 1]
        CONFIG --> CRED2[Credential 2]  
        CONFIG --> CRED3[Credential N]
        
        CRED1 --> APPID1[appid]
        CRED1 --> SECRET1[appsecret]
        CRED1 --> AUTHOR1[author]
        CRED1 --> SEND1[call_sendall]
        CRED1 --> ALL1[sendall]
        CRED1 --> TAG1[tag_id]
    end
    
    subgraph "Publisher Usage"
        PUB[WeixinPublisher] --> APPID1
        PUB --> SECRET1
        PUB --> AUTHOR1
        
        MASS[Mass Send Logic] --> SEND1
        MASS --> ALL1
        MASS --> TAG1
    end
```

**WeChat Configuration Integration**

Sources: [src/ai_write_x/config/config.yaml:24-43](), [src/ai_write_x/config/config.py:294-298](), [src/ai_write_x/config/config.py:491-507]()

### Configuration Properties

The system exposes WeChat configuration through dedicated properties:

| Property | Purpose | Source Method |
|----------|---------|---------------|
| `get_sendall_by_appid()` | Check if mass send is enabled for account | [config.py:491-495]() |
| `get_call_sendall_by_appid()` | Check if mass send calling is enabled | [config.py:497-501]() |
| `get_tagid_by_appid()` | Get tag ID for targeted mass send | [config.py:503-507]() |

Sources: [src/ai_write_x/config/config.py:491-507]()

## Publication Entry Point

The `pub2wx` function serves as the main entry point for publishing articles, coordinating all system components:

```mermaid
flowchart TD
    START[pub2wx Function] --> INIT[Initialize WeixinPublisher]
    INIT --> COVER{Cover Image Set?}
    COVER -->|Yes| CROP[Crop Cover Image 900x384]
    COVER -->|No| GEN[Generate Image from Title/Digest]
    
    CROP --> UPLOAD[Upload Cover Image]
    GEN --> UPLOAD
    
    UPLOAD --> EXTRACT[Extract Article Images]
    EXTRACT --> LOOP[Upload Each Article Image]
    LOOP --> REPLACE[Replace URLs in Article]
    
    REPLACE --> VERIFY{Account Verified?}
    VERIFY -->|No| DRAFT[Draft Workflow]
    VERIFY -->|Yes| NEWS[News Upload Workflow]
    
    DRAFT --> RESULT[Return Result]
    NEWS --> RESULT
```

**pub2wx Function Flow**

Sources: [src/ai_write_x/tools/wx_publisher.py:409-543]()

The function handles:
- Cover image processing and upload
- Article image extraction and replacement
- Account verification detection
- Appropriate workflow selection
- Error handling and user feedback

Sources: [src/ai_write_x/tools/wx_publisher.py:409-543](), [src/ai_write_x/gui/ArticleManager.py:221-253]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/PULL_REQUEST_TEMPLATE.md
- .gitignore
- .vscode/settings.json
- NOTICE
- main.py

</details>



This page provides an overview of development resources and guidelines for contributors who want to extend or modify AIWriteX. It covers the essential information needed to get started with development, including entry points, environment setup, and legal requirements.

For detailed technical architecture information, see [Architecture Overview](#5.1). For comprehensive development environment setup, see [Development Environment](#5.2). For legal requirements and contribution processes, see [Contributing Guidelines](#5.3).

## Entry Points and Execution Modes

AIWriteX supports multiple execution modes designed for different development and deployment scenarios. The primary entry point is `main.py`, which handles privilege management and mode selection.

### Execution Flow

```mermaid
graph TD
    main_py["main.py"] --> mode_check{"Command line args?"}
    mode_check -->|"-d flag"| dev_mode["run()"]
    mode_check -->|"Other args"| admin_mode["admin_run()"]
    mode_check -->|"No args"| admin_mode
    
    admin_mode --> admin_check{"is_admin()"}
    admin_check -->|"True"| run_func["run()"]
    admin_check -->|"False"| elevate["ShellExecuteW elevation"]
    elevate --> restart["Restart with admin"]
    
    dev_mode --> gui_start["MainGUI.gui_start()"]
    run_func --> gui_start
    
    gui_start --> maingui["src.ai_write_x.gui.MainGUI"]
```

**Development Mode**: Use `python main.py -d` to bypass privilege elevation during development.

**Software Mode**: Default execution requires administrator privileges for system-level operations.

**CLI Mode**: Alternative entry through `crew_main` for direct AI processing without GUI.

Sources: [main.py:104-112](), [main.py:86-102](), [main.py:93-94]()

### Development Environment Integration

The codebase includes VS Code configuration optimized for Python development with specific formatting and linting rules.

```mermaid
graph LR
    vscode_settings[".vscode/settings.json"] --> theme["Atom One Dark"]
    vscode_settings --> flake8_config["flake8 max-line-length=100"]
    vscode_settings --> format_on_save["formatOnSave: true"] 
    vscode_settings --> black_formatter["black-formatter line-length=100"]
    
    flake8_config --> code_quality["Code Quality"]
    black_formatter --> code_formatting["Code Formatting"]
    format_on_save --> auto_format["Automatic Formatting"]
```

Sources: [.vscode/settings.json:1-6]()

## Development Dependencies and Environment

### Runtime Dependencies

The application requires extensive Python packages for AI processing, GUI development, and web integration. Key dependency categories include:

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| AI Framework | `crewai`, `crewai-tools` | Multi-agent AI orchestration |
| GUI | `PySimpleGUI` | Desktop interface |
| Web Processing | `requests`, `BeautifulSoup`, `selenium` | Content acquisition |
| Data Processing | `yaml`, `tomlkit`, `json` | Configuration management |
| Image Processing | `PIL`, `dashscope` | Image generation and manipulation |

### Output Directory Structure

```mermaid
graph TD
    project_root["/"] --> output_dir["output/"]
    output_dir --> article_dir["article/"]
    output_dir --> exe_dir["exe/"]
    
    project_root --> image_dir["image/"]
    image_dir --> preview_kept["preview/ (kept in git)"]
    image_dir --> other_ignored["* (ignored)"]
    
    project_root --> aipy_work["aipy_work/"]
    aipy_work --> aipy_ignored["* (ignored)"]
    aipy_work --> gitkeep_kept[".gitkeep (kept)"]
    
    project_root --> logs_dir["logs/"]
    logs_dir --> log_files["*.log (ignored)"]
```

Sources: [.gitignore:8-17]()

## Legal and Licensing Framework

AIWriteX operates under a dual licensing structure that developers must understand before contributing.

### License Structure

```mermaid
graph TD
    apache_license["Apache License 2.0"] --> base_rights["Base Rights"]
    notice_file["NOTICE"] --> additional_terms["Additional Terms"]
    
    base_rights --> modify["Modify Code"]
    base_rights --> personal_use["Personal Use"]
    
    additional_terms --> non_commercial["Non-commercial Use Only"]
    additional_terms --> no_distribution["No Distribution Without Authorization"]
    additional_terms --> no_saas["No Third-party Services"]
    additional_terms --> attribution_required["Attribution Required"]
    
    non_commercial --> personal_profit["Personal Profit OK"]
    no_distribution --> contact_required["Contact: iniwaper@gmail.com"]
```

### Contribution Requirements

All pull requests must satisfy specific legal and technical requirements defined in the PR template:

- Acknowledgment of `LICENSE` and `NOTICE` terms
- Confirmation of non-commercial compliance
- Preservation of license files
- Local testing validation

Sources: [NOTICE:1-48](), [.github/PULL_REQUEST_TEMPLATE.md:1-18]()

## Development Workflow Integration

### Console Output Handling

The codebase includes specialized handling for GUI mode execution where standard console output may not be available:

```python
# Console redirection for GUI mode
if sys.stdout is None or not hasattr(sys.stdout, "write"):
    sys.stdout = StringIO()
```

This prevents crashes when the AI processing components attempt to write to console output in GUI-only environments.

### AIPy Integration Fixes

The code includes specific workarounds for the `aipyapp` package integration:

```python
# Safe os.write wrapper for GUI mode
def safe_os_write(fd, data):
    try:
        return original_os_write(fd, data)  
    except OSError as e:
        if e.errno == 9 and fd == 1:  # Bad file descriptor on stdout
            return len(data)  # Simulate successful write
        raise
```

Sources: [main.py:56-77]()

## Next Steps for Developers

### Architecture Understanding
Start with [Architecture Overview](#5.1) to understand the system's technical design patterns, CrewAI integration, and component relationships.

### Environment Setup  
Follow [Development Environment](#5.2) for complete setup instructions including VS Code configuration, dependency management, and debugging setup.

### Contributing Process
Review [Contributing Guidelines](#5.3) for detailed legal requirements, coding standards, and the contribution workflow process.

### Key Development Areas

| Component | Entry Point | Purpose |
|-----------|-------------|---------|
| GUI System | `src.ai_write_x.gui.MainGUI` | User interface development |
| AI Processing | CrewAI agents and tasks | Content generation logic |  
| Configuration | YAML/TOML config files | System behavior customization |
| Publishing | WeChat API integration | Content distribution |

Sources: [main.py:83](), [main.py:48-49]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- README.md
- main.py
- src/ai_write_x/gui/MainGUI.py

</details>



This document provides a comprehensive technical overview of AIWriteX's system architecture, covering the core components, their relationships, and integration patterns. It focuses on the code-level structure and design patterns that enable automated AI-powered content generation and WeChat publishing.

For information about user-facing configuration options, see [Configuration Reference](#6.1). For details about the AI content generation workflow, see [AI Content Generation](#4.1). For WeChat integration specifics, see [WeChat Publishing System](#4.3).

## System Architecture Layers

AIWriteX follows a layered architecture pattern with clear separation of concerns across five primary layers:

```mermaid
graph TB
    subgraph "User Interface Layer"
        MainGUI["MainGUI<br/>PySimpleGUI Interface"]
        ConfigEditor["ConfigEditor<br/>Settings Management"]
        ArticleManager["ArticleManager<br/>Content Management"]
        TemplateManager["TemplateManager<br/>Template Management"]
    end
    
    subgraph "Core AI Engine"
        CrewAIFramework["CrewAI Framework<br/>Multi-Agent Orchestration"]
        AIAgents["AI Agents<br/>researcher, writer, auditor, designer"]
        TaskPipeline["Task Pipeline<br/>analyze → write → audit → publish"]
        crew_main["crew_main<br/>Core Execution Engine"]
    end
    
    subgraph "Content Acquisition Layer"
        WebSearchSystem["Web Search System<br/>Multi-engine search"]
        HotNewsRetrieval["Hot News Retrieval<br/>Platform scrapers"]
        AIPySearchService["AIPy Search Service<br/>Enhanced AI search"]
        URLContentExtractor["URL Content Extractor<br/>Reference processing"]
    end
    
    subgraph "Publishing & Output Layer"
        WeChatPublisher["WeChat Publisher<br/>Official Account API"]
        ImageGeneration["Image Generation<br/>Ali/Picsum APIs"]
        TemplateEngine["Template Engine<br/>HTML formatting"]
        ArticleStorage["Article Storage<br/>Generated content"]
    end
    
    subgraph "Configuration & Infrastructure"
        ConfigSingleton["Config Singleton<br/>Runtime configuration"]
        LoggingSystem["Logging System<br/>Operation tracking"]
        CommModule["comm module<br/>Queue management"]
    end
    
    MainGUI --> CrewAIFramework
    MainGUI --> ConfigSingleton
    ConfigEditor --> ConfigSingleton
    ArticleManager --> ArticleStorage
    ArticleManager --> WeChatPublisher
    TemplateManager --> TemplateEngine
    
    CrewAIFramework --> AIAgents
    CrewAIFramework --> TaskPipeline
    crew_main --> CrewAIFramework
    
    AIAgents --> WebSearchSystem
    AIAgents --> HotNewsRetrieval
    AIAgents --> AIPySearchService
    AIAgents --> URLContentExtractor
    
    TaskPipeline --> WeChatPublisher
    TaskPipeline --> ImageGeneration
    TaskPipeline --> TemplateEngine
    TaskPipeline --> ArticleStorage
    
    ConfigSingleton --> CrewAIFramework
    ConfigSingleton --> WeChatPublisher
    ConfigSingleton --> ImageGeneration
    
    LoggingSystem --> CommModule
    CommModule --> MainGUI
```

**Sources:** [main.py:1-113](), [src/ai_write_x/gui/MainGUI.py:1-626](), [README.md:1-277]()

## Core Component Architecture

The system's core components implement specific architectural patterns for modularity and extensibility:

```mermaid
graph LR
    subgraph "Application Entry Points"
        main_py["main.py<br/>Admin privilege check"]
        gui_start["MainGUI.gui_start()<br/>UI entry point"]
        crew_main_module["crew_main module<br/>CLI entry point"]
    end
    
    subgraph "Configuration Management"
        Config["Config class<br/>Singleton pattern"]
        config_yaml["config.yaml<br/>Main settings"]
        aipyapp_toml["aipyapp.toml<br/>AIPy settings"]
        validate_config["validate_config()<br/>Configuration validation"]
    end
    
    subgraph "GUI Components"
        MainGUIClass["MainGUI class<br/>Main interface controller"]
        ConfigEditorClass["ConfigEditor class<br/>Settings editor"]
        ArticleManagerClass["ArticleManager class<br/>Content manager"]
        TemplateManagerClass["TemplateManager class<br/>Template manager"]
    end
    
    subgraph "Core AI Processing"
        ai_write_x_main["ai_write_x_main()<br/>Main execution function"]
        CrewAIAgents["CrewAI Agents<br/>researcher, writer, auditor, designer"]
        TaskExecution["Task Execution<br/>Sequential processing pipeline"]
    end
    
    main_py --> gui_start
    main_py --> crew_main_module
    gui_start --> MainGUIClass
    
    MainGUIClass --> ConfigEditorClass
    MainGUIClass --> ArticleManagerClass
    MainGUIClass --> TemplateManagerClass
    MainGUIClass --> ai_write_x_main
    
    Config --> config_yaml
    Config --> aipyapp_toml
    Config --> validate_config
    
    ConfigEditorClass --> Config
    ai_write_x_main --> Config
    ai_write_x_main --> CrewAIAgents
    CrewAIAgents --> TaskExecution
```

**Sources:** [main.py:86-113](), [src/ai_write_x/gui/MainGUI.py:40-95](), [src/ai_write_x/gui/MainGUI.py:620-625]()

## Multi-Agent AI Processing Architecture

The CrewAI-based processing system implements a collaborative multi-agent architecture:

```mermaid
sequenceDiagram
    participant GUI as "MainGUI"
    participant crew_main as "ai_write_x_main"
    participant Config as "Config Singleton"
    participant CrewAI as "CrewAI Framework"
    participant researcher as "Researcher Agent"
    participant writer as "Writer Agent"
    participant auditor as "Auditor Agent"
    participant designer as "Designer Agent"
    participant WeChat as "WeChat Publisher"
    participant Storage as "Article Storage"
    
    GUI->>crew_main: "Start execution thread"
    crew_main->>Config: "Load and validate configuration"
    Config-->>crew_main: "Configuration data"
    
    crew_main->>CrewAI: "Initialize agent crew"
    CrewAI->>researcher: "Execute research task"
    researcher-->>CrewAI: "Research results"
    
    CrewAI->>writer: "Execute writing task"
    writer-->>CrewAI: "Draft content"
    
    alt "need_auditor enabled"
        CrewAI->>auditor: "Execute audit task"
        auditor-->>CrewAI: "Refined content"
    end
    
    CrewAI->>designer: "Execute design task"
    designer-->>CrewAI: "Formatted article"
    
    CrewAI->>Storage: "Save generated article"
    
    alt "auto_publish enabled"
        CrewAI->>WeChat: "Publish to WeChat"
        WeChat-->>GUI: "Publication results"
    else "Manual review required"
        CrewAI-->>GUI: "Article ready for review"
    end
```

**Sources:** [src/ai_write_x/gui/MainGUI.py:500-505](), [src/ai_write_x/gui/MainGUI.py:432-514]()

## Configuration and Data Management

The system uses a centralized configuration management pattern with runtime validation:

```mermaid
graph TD
    subgraph "Configuration Files"
        config_yaml_file["config.yaml<br/>Main configuration"]
        aipyapp_toml_file["aipyapp.toml<br/>AIPy configuration"]
    end
    
    subgraph "Configuration Processing"
        ConfigClass["Config class<br/>Singleton instance"]
        load_config["load_config()<br/>File parsing"]
        validate_config_method["validate_config()<br/>Validation logic"]
        get_instance["get_instance()<br/>Singleton access"]
    end
    
    subgraph "Configuration Categories"
        PlatformConfig["platforms<br/>Topic source weights"]
        WeChatConfig["wechat<br/>Account credentials"]
        APIConfig["api<br/>LLM provider settings"]
        TemplateConfig["template<br/>Formatting settings"]
        SystemConfig["System settings<br/>Publishing & processing"]
    end
    
    subgraph "Runtime Configuration"
        custom_topic["custom_topic<br/>UI override"]
        custom_template["custom_template<br/>UI override"]
        urls["urls<br/>Reference links"]
        reference_ratio["reference_ratio<br/>Content borrowing ratio"]
    end
    
    config_yaml_file --> ConfigClass
    aipyapp_toml_file --> ConfigClass
    ConfigClass --> load_config
    ConfigClass --> validate_config_method
    ConfigClass --> get_instance
    
    load_config --> PlatformConfig
    load_config --> WeChatConfig
    load_config --> APIConfig
    load_config --> TemplateConfig
    load_config --> SystemConfig
    
    get_instance --> custom_topic
    get_instance --> custom_template
    get_instance --> urls
    get_instance --> reference_ratio
```

**Sources:** [README.md:33-72](), [src/ai_write_x/gui/MainGUI.py:54-66](), [src/ai_write_x/gui/MainGUI.py:433-489]()

## Data Flow and Processing Pipeline

The system implements a sequential data processing pipeline with error handling and logging:

```mermaid
graph LR
    subgraph "Input Sources"
        HotTopics["Hot Topics<br/>Platform scrapers"]
        SearchEngines["Search Engines<br/>Multi-provider"]
        CustomInput["Custom Input<br/>User-provided topics/URLs"]
        AIPyService["AIPy Service<br/>Enhanced search"]
    end
    
    subgraph "Data Processing"
        ContentAcquisition["Content Acquisition<br/>Topic and reference gathering"]
        ResearchAgent["Research Agent<br/>Content analysis"]
        WritingAgent["Writing Agent<br/>Content generation"]
        AuditAgent["Audit Agent<br/>Quality control"]
        DesignAgent["Design Agent<br/>Template application"]
    end
    
    subgraph "Output Processing"
        TemplateApplication["Template Application<br/>HTML formatting"]
        ImageGeneration["Image Generation<br/>Cover and content images"]
        WeChatFormatting["WeChat Formatting<br/>Platform-specific processing"]
        ArticleSaving["Article Saving<br/>Local storage"]
        WeChatPublishing["WeChat Publishing<br/>API integration"]
    end
    
    subgraph "System Infrastructure"
        LoggingQueue["Logging Queue<br/>comm module"]
        ErrorHandling["Error Handling<br/>Graceful degradation"]
        ConfigValidation["Config Validation<br/>Runtime checks"]
    end
    
    HotTopics --> ContentAcquisition
    SearchEngines --> ContentAcquisition
    CustomInput --> ContentAcquisition
    AIPyService --> ContentAcquisition
    
    ContentAcquisition --> ResearchAgent
    ResearchAgent --> WritingAgent
    WritingAgent --> AuditAgent
    AuditAgent --> DesignAgent
    
    DesignAgent --> TemplateApplication
    DesignAgent --> ImageGeneration
    TemplateApplication --> WeChatFormatting
    ImageGeneration --> WeChatFormatting
    WeChatFormatting --> ArticleSaving
    WeChatFormatting --> WeChatPublishing
    
    LoggingQueue --> ErrorHandling
    ConfigValidation --> ErrorHandling
```

**Sources:** [src/ai_write_x/gui/MainGUI.py:301-361](), [README.md:16-30]()

## Integration Points and External Services

The system integrates with multiple external services through well-defined interfaces:

| Integration Type | Service | Implementation | Configuration |
|------------------|---------|----------------|---------------|
| **AI Providers** | OpenRouter, DeepSeek | `api.api_type`, `api.OpenRouter.*` | [config.yaml] |
| **WeChat API** | Official Account API | `wechat.*` credentials | [config.yaml] |
| **Image Generation** | Ali API, Picsum | `img_api.api_type` | [config.yaml] |
| **Search Enhancement** | AIPy Service | `aipyapp.toml` | [aipyapp.toml] |
| **Content Sources** | Weibo, Douyin, Zhihu | `platforms.*` weights | [config.yaml] |

```mermaid
graph TB
    subgraph "AIWriteX Core"
        ConfigManager["Config Manager<br/>Centralized settings"]
        APIInterface["API Interface<br/>External service calls"]
        ErrorHandler["Error Handler<br/>Failure management"]
    end
    
    subgraph "AI Services"
        OpenRouter["OpenRouter API<br/>Multi-model access"]
        DeepSeek["DeepSeek API<br/>Direct integration"]
        AIPyAPI["AIPy API<br/>Enhanced search"]
    end
    
    subgraph "Publishing Services"
        WeChatAPI["WeChat Official Account API<br/>Publishing and management"]
        AliImageAPI["Ali Image Generation API<br/>Cover image creation"]
        PicsumAPI["Picsum API<br/>Random image fallback"]
    end
    
    subgraph "Content Sources"
        WeiboAPI["Weibo Hot Topics<br/>Social media trends"]
        DouyinAPI["Douyin Trends<br/>Video platform"]
        ZhihuAPI["Zhihu Discussions<br/>Q&A platform"]
        SearchAPIs["Search Engine APIs<br/>Baidu, Bing, 360, Sogou"]
    end
    
    ConfigManager --> APIInterface
    APIInterface --> OpenRouter
    APIInterface --> DeepSeek
    APIInterface --> AIPyAPI
    APIInterface --> WeChatAPI
    APIInterface --> AliImageAPI
    APIInterface --> PicsumAPI
    APIInterface --> WeiboAPI
    APIInterface --> DouyinAPI
    APIInterface --> ZhihuAPI
    APIInterface --> SearchAPIs
    
    ErrorHandler --> ConfigManager
    ErrorHandler --> APIInterface
```

**Sources:** [README.md:35-71](), [README.md:254-262]()

## Execution Modes and Entry Points

AIWriteX supports multiple execution modes with different privilege requirements and user interfaces:

```mermaid
graph TD
    subgraph "Entry Points"
        python_main["python main.py -d<br/>Development mode"]
        exe_mode["AIWriteX_Setup.exe<br/>Software mode"]
        cli_mode["python -m src.ai_write_x.crew_main<br/>CLI mode"]
    end
    
    subgraph "Privilege Management"
        is_admin["is_admin()<br/>Windows admin check"]
        admin_run["admin_run()<br/>Elevation handler"]
        run_function["run()<br/>Direct execution"]
    end
    
    subgraph "UI Components"
        MainGUIRun["MainGUI().run()<br/>GUI event loop"]
        gui_start_func["gui_start()<br/>GUI initialization"]
        crew_main_direct["crew_main direct<br/>Non-GUI execution"]
    end
    
    subgraph "Core Execution"
        ai_write_x_main_func["ai_write_x_main()<br/>Core AI pipeline"]
        threading_support["Threading support<br/>Background processing"]
        stop_event["stop_event<br/>Graceful termination"]
    end
    
    python_main --> run_function
    exe_mode --> admin_run
    cli_mode --> crew_main_direct
    
    admin_run --> is_admin
    is_admin --> run_function
    run_function --> gui_start_func
    gui_start_func --> MainGUIRun
    crew_main_direct --> ai_write_x_main_func
    
    MainGUIRun --> threading_support
    threading_support --> ai_write_x_main_func
    threading_support --> stop_event
```

**Sources:** [main.py:86-113](), [src/ai_write_x/gui/MainGUI.py:500-527](), [README.md:77-100]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .vscode/settings.json

</details>



This document covers the setup and configuration of development tools for contributors to AIWriteX. It includes VS Code configuration, code formatting standards, linting rules, and recommended development workflow practices.

For information about the overall system architecture and component relationships, see [Architecture Overview](#5.1). For guidelines on contributing code and legal requirements, see [Contributing Guidelines](#5.3).

## Purpose and Scope

This page provides technical setup instructions for developers who want to:
- Contribute code to the AIWriteX project
- Extend AIWriteX functionality
- Debug and develop new features
- Maintain code quality standards

The configuration described here ensures consistent code formatting, linting, and development experience across all contributors.

## VS Code Configuration

AIWriteX includes a pre-configured VS Code workspace with standardized settings for development consistency.

### Workspace Settings

The project includes VS Code settings that automatically configure the development environment:

| Setting | Value | Purpose |
|---------|-------|---------|
| `workbench.colorTheme` | "Atom One Dark" | Consistent visual theme |
| `flake8.args` | `["--max-line-length=100"]` | Python linting configuration |
| `editor.formatOnSave` | `true` | Automatic code formatting |
| `black-formatter.args` | `["--line-length","100"]` | Python formatter settings |

The workspace automatically enables format-on-save functionality and configures both `flake8` linting and `black` formatting with a 100-character line length limit.

**Sources:** [.vscode/settings.json:1-6]()

### Development Environment Setup Flow

```mermaid
flowchart TD
    VSCode["VS Code Installation"]
    Extensions["Required Extensions"]
    WorkspaceSettings[".vscode/settings.json"]
    FlakeLint["flake8 Linting"]
    BlackFormat["black Formatting"]
    DevReady["Development Ready"]
    
    VSCode --> Extensions
    Extensions --> WorkspaceSettings
    WorkspaceSettings --> FlakeLint
    WorkspaceSettings --> BlackFormat
    FlakeLint --> DevReady
    BlackFormat --> DevReady
    
    Extensions --> PythonExt["Python Extension"]
    Extensions --> FlakeExt["Flake8 Extension"]  
    Extensions --> BlackExt["Black Formatter"]
```

**Sources:** [.vscode/settings.json:1-6]()

## Code Quality Pipeline

The development environment enforces code quality through automated tools that run during development and on save.

### Linting Configuration

The project uses `flake8` for Python code linting with the following configuration:
- Maximum line length: 100 characters
- Automatic execution on file save
- Integration with VS Code error highlighting

### Formatting Standards

`black` is configured as the primary code formatter with:
- Line length limit: 100 characters  
- Automatic formatting on file save
- Consistent code style across all Python files

### Code Quality Tool Chain

```mermaid
graph LR
    DevCode["Developer Code"]
    VSCodeSave["VS Code Save Action"]
    BlackFormatter["black --line-length 100"]
    FlakeLinter["flake8 --max-line-length=100"]
    FormattedCode["Formatted Code"]
    LintReport["Lint Issues"]
    
    DevCode --> VSCodeSave
    VSCodeSave --> BlackFormatter
    VSCodeSave --> FlakeLinter
    BlackFormatter --> FormattedCode
    FlakeLinter --> LintReport
    
    subgraph "Automated on Save"
        BlackFormatter
        FlakeLinter
    end
```

**Sources:** [.vscode/settings.json:3-5]()

## Required Extensions

To fully utilize the configured development environment, install these VS Code extensions:

| Extension | Purpose | Configuration |
|-----------|---------|---------------|
| Python | Core Python development support | Automatic detection |
| Flake8 | Python linting | Configured via workspace settings |
| Black Formatter | Code formatting | 100-character line length |

## Development Workflow

### Setup Process

1. **Clone Repository**: Clone the AIWriteX repository to your local machine
2. **Open in VS Code**: Open the project folder in VS Code
3. **Install Extensions**: VS Code will prompt to install recommended extensions
4. **Verify Configuration**: The workspace settings will automatically apply

### Daily Development

1. **Edit Code**: Make changes to Python files
2. **Automatic Formatting**: Code is formatted on save using `black`
3. **Lint Feedback**: `flake8` provides real-time error highlighting
4. **Quality Assurance**: All code adheres to 100-character line limit

### Code Style Standards

The development environment enforces these standards:
- **Line Length**: Maximum 100 characters
- **Formatting**: PEP 8 compliance via `black`
- **Linting**: PEP 8 style guide enforcement via `flake8`
- **Consistency**: Automatic formatting ensures uniform code style

**Sources:** [.vscode/settings.json:1-6]()

## Additional Development Tools

### Recommended Setup

While not explicitly configured in the workspace, developers may benefit from:
- **Git Integration**: Built-in VS Code Git support
- **Debugging**: Python debugger configuration for CrewAI workflows
- **Terminal Integration**: Integrated terminal for running CLI commands
- **File Explorer**: Project navigation and file management

### Environment Variables

Developers should configure appropriate environment variables for:
- API keys for testing LLM integrations
- WeChat development credentials
- AIPy service configuration

For detailed configuration options, see [Configuration Reference](#6.1).

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/PULL_REQUEST_TEMPLATE.md
- LICENSE
- NOTICE
- src/ai_write_x/gui/MainGUI.py

</details>



This document outlines the legal requirements, licensing terms, and contribution process for the AIWriteX project. It covers the dual-licensing framework, contribution restrictions, and the technical workflow for submitting code changes.

For information about setting up the development environment and tools, see [Development Environment](#5.2). For details about the overall system architecture, see [Architecture Overview](#5.1).

## Legal Framework

AIWriteX operates under a dual-licensing model that combines the Apache License 2.0 with additional restrictive terms defined in the NOTICE file. Understanding this framework is essential for any contributor.

### License Structure

```mermaid
graph TD
    AL2["Apache License 2.0<br/>Base License"]
    NOTICE["NOTICE File<br/>Additional Terms"]
    
    AL2 --> NCU["Non-Commercial Use<br/>✓ Freely Allowed"]
    AL2 --> MOD["Modifications<br/>✓ Permitted"]
    AL2 --> DIST["Distribution<br/>❌ Restricted by NOTICE"]
    
    NOTICE --> AUTH["Written Authorization Required"]
    NOTICE --> SVC["Service Provision Restrictions"]
    NOTICE --> TERM["Termination Clauses"]
    
    AUTH --> NPDIST["Non-Profit Distribution<br/>Free Authorization Available"]
    AUTH --> COMDIST["Commercial Distribution<br/>Paid Authorization Required"]
    
    SVC --> SAAS["SaaS Services<br/>❌ Prohibited"]
    SVC --> API["API Hosting<br/>❌ Prohibited"]
    
    TERM --> RETAIN["Must Retain<br/>LICENSE + NOTICE"]
    TERM --> ATTR["Copyright Attribution<br/>Required"]
```

**Title: AIWriteX Legal Framework**

Sources: [LICENSE:1-204](), [NOTICE:1-48]()

### Contribution Categories

The licensing framework creates distinct categories of permissible contributions:

| Contribution Type | Permitted | Authorization Required | Restrictions |
|-------------------|-----------|----------------------|--------------|
| Bug Fixes | ✓ | No | Must retain copyright notices |
| Feature Additions | ✓ | No | Cannot enable commercial distribution |
| Documentation | ✓ | No | Must follow attribution requirements |
| Code Refactoring | ✓ | No | Cannot remove LICENSE/NOTICE files |
| Distribution/Sharing | ❌ | Yes | Requires written authorization |
| Service Provision | ❌ | Yes | SaaS/API hosting prohibited |
| Personal Use | ✓ | No | Individual profit allowed |

Sources: [NOTICE:10-48](), [LICENSE:66-137]()

## Copyright and Attribution Requirements

All contributions must maintain the existing copyright structure embedded in the codebase. The copyright information is consistently applied across source files:

```mermaid
graph LR
    SRC["Source Files"] --> COPY["Copyright Notice"]
    COPY --> AUTHOR["__author__<br/>iniwaper@gmail.com"]
    COPY --> COPYRIGHT["__copyright__<br/>Copyright (C) 2025 iniwap"]
    
    LICENSE_FILE["LICENSE File"] --> APACHE["Apache 2.0 Terms"]
    NOTICE_FILE["NOTICE File"] --> ADDITIONAL["Additional Restrictions"]
    
    CONTRIB["Contributor"] --> RETAIN["Must Retain All<br/>Copyright Notices"]
    CONTRIB --> NOMODIFY["Cannot Modify<br/>Attribution"]
    
    RETAIN --> AUTHOR
    RETAIN --> COPYRIGHT
    RETAIN --> APACHE
    RETAIN --> ADDITIONAL
```

**Title: Copyright Attribution Requirements**

Sources: [src/ai_write_x/gui/MainGUI.py:33-34](), [LICENSE:189-201](), [NOTICE:31-38]()

## Contribution Process

The project uses a structured contribution workflow enforced through GitHub Pull Request templates and validation checks.

### Pull Request Workflow

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant FORK as "Forked Repository"
    participant PR as "Pull Request System"
    participant TEMPLATE as "PR Template Validation"
    participant REVIEW as "Code Review"
    participant MAIN as "Main Repository"
    
    DEV->>FORK: "Fork repository"
    DEV->>FORK: "Create feature branch"
    DEV->>FORK: "Make changes"
    
    DEV->>PR: "Submit Pull Request"
    PR->>TEMPLATE: "Load PR Template"
    TEMPLATE->>DEV: "Present compliance checklist"
    
    DEV->>TEMPLATE: "✓ LICENSE agreement"
    DEV->>TEMPLATE: "✓ NOTICE compliance"
    DEV->>TEMPLATE: "✓ No file removal"
    DEV->>TEMPLATE: "✓ Local testing complete"
    
    TEMPLATE->>REVIEW: "Validation passed"
    REVIEW->>MAIN: "Merge approved changes"
```

**Title: Contribution Workflow Process**

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-18]()

### Required Validation Checks

The Pull Request template enforces four mandatory validation checks that all contributors must complete:

1. **License Agreement Compliance**
   - Must read and agree to both LICENSE and NOTICE terms
   - Cannot proceed without explicit acknowledgment

2. **Non-Commercial Restriction Adherence**
   - Changes must not violate NOTICE commercial restrictions
   - No modifications enabling unauthorized distribution

3. **File Integrity Protection**
   - LICENSE and NOTICE files cannot be deleted or modified
   - Copyright notices must remain intact

4. **Testing Requirements**
   - Local testing must be completed before submission
   - Changes must be verified as functional

Sources: [.github/PULL_REQUEST_TEMPLATE.md:7-12]()

## License Compliance Validation

The project implements systematic validation to ensure contribution compliance across different aspects of the codebase.

### Compliance Check Matrix

```mermaid
graph TD
    CONTRIB["Contribution Submitted"] --> CHECKS["Compliance Validation"]
    
    CHECKS --> LEGAL["Legal Compliance"]
    CHECKS --> TECH["Technical Compliance"]
    CHECKS --> DOC["Documentation Compliance"]
    
    LEGAL --> LICCHECK["LICENSE File Intact"]
    LEGAL --> NOTCHECK["NOTICE File Intact"]
    LEGAL --> COPYCHECK["Copyright Notices Present"]
    
    TECH --> TESTPASS["Tests Pass"]
    TECH --> BUILDPASS["Build Successful"]
    TECH --> NOBREAK["No Breaking Changes"]
    
    DOC --> ATTR["Attribution Maintained"]
    DOC --> CHANGE["Change Description"]
    DOC --> REASON["Justification Provided"]
    
    LICCHECK --> APPROVE["Approved for Merge"]
    NOTCHECK --> APPROVE
    COPYCHECK --> APPROVE
    TESTPASS --> APPROVE
    BUILDPASS --> APPROVE
    NOBREAK --> APPROVE
    ATTR --> APPROVE
    CHANGE --> APPROVE
    REASON --> APPROVE
    
    LEGAL --> REJECT["Rejected"]
    TECH --> REJECT
    DOC --> REJECT
```

**Title: Contribution Compliance Validation Matrix**

Sources: [.github/PULL_REQUEST_TEMPLATE.md:5-18](), [NOTICE:41-43]()

## Restricted Modifications

Certain types of modifications are explicitly prohibited to maintain license compliance and project integrity:

### Prohibited Changes

| File/Component | Restriction Type | Rationale |
|----------------|------------------|-----------|
| `LICENSE` | Cannot modify/delete | Apache 2.0 requirement [LICENSE:94-105]() |
| `NOTICE` | Cannot modify/delete | Additional terms enforcement [NOTICE:31-38]() |
| Copyright headers | Cannot remove/alter | Attribution requirement [src/ai_write_x/gui/MainGUI.py:33-34]() |
| Distribution mechanisms | Cannot add without authorization | Commercial restriction [NOTICE:16-22]() |
| Service endpoints | Cannot enable third-party access | Service provision restriction [NOTICE:16-22]() |

### Permitted Modifications

- Bug fixes and improvements to existing functionality
- New features that don't enable unauthorized distribution
- Documentation updates and clarifications
- Code refactoring and optimization
- Test additions and improvements
- Configuration enhancements for personal use

Sources: [NOTICE:10-28](), [LICENSE:130-137]()

## Contact and Authorization Process

For contributions requiring authorization (distribution, commercial use, service provision), contact the copyright holder:

**Contact Information:**
- Primary: iniwaper@gmail.com
- Secondary: 522765228@qq.com

**Authorization Types:**
- Non-profit distribution: Free authorization available
- Commercial distribution: Paid authorization required
- Service provision: Individual assessment required

**Process:**
1. Submit detailed request describing intended use
2. Provide justification for authorization need
3. Await written authorization before proceeding
4. Maintain authorization documentation with project

Sources: [NOTICE:21-22](), [NOTICE:4]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- src/ai_write_x/config/config.py
- src/ai_write_x/config/config.yaml
- src/ai_write_x/gui/ArticleManager.py
- src/ai_write_x/gui/ConfigEditor.py
- src/ai_write_x/tools/wx_publisher.py
- tests/test_aipy_search.py

</details>



This section provides comprehensive technical reference materials for AIWriteX developers and advanced users. It covers configuration options, API interfaces, core classes, data structures, and project organization details.

For user-focused configuration guidance, see [Configuration Management](#3.2). For development setup information, see [Development Environment](#5.2). For architectural concepts, see [Architecture Overview](#5.1).

## Configuration System Reference

AIWriteX uses a dual configuration system with `config.yaml` for main application settings and `aipyapp.toml` for AIPy search service configuration.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Files"
        CY["config.yaml<br/>Main Settings"]
        AT["aipyapp.toml<br/>AIPy Settings"]
    end
    
    subgraph "Config Class Management"
        CS["Config.get_instance()<br/>Singleton Pattern"]
        CM["ConfigManager<br/>AIPy Config Handler"]
    end
    
    subgraph "Configuration Categories"
        PC["platforms[]<br/>Hot topic sources"]
        WC["wechat.credentials[]<br/>WeChat API settings"]
        AC["api<br/>LLM provider configs"]
        IG["img_api<br/>Image generation APIs"]
        BC["Base configs<br/>Templates, publishing, formats"]
    end
    
    subgraph "Runtime Access"
        PT["Properties<br/>@property methods"]
        VL["Validation<br/>validate_config()"]
        SV["Persistence<br/>save_config()"]
    end
    
    CY --> CS
    AT --> CM
    CS --> PC
    CS --> WC  
    CS --> AC
    CS --> IG
    CS --> BC
    CS --> PT
    PT --> VL
    CS --> SV
    SV --> CY
```

**Core Configuration Class**

The `Config` class implements a thread-safe singleton pattern for managing all application configuration:

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `get_instance()` | Returns singleton Config instance | [src/ai_write_x/config/config.py:270-274]() |
| `load_config()` | Load settings from YAML/TOML files | [src/ai_write_x/config/config.py:509-541]() |
| `validate_config()` | Validate required settings before execution | [src/ai_write_x/config/config.py:543-589]() |
| `save_config()` | Persist configuration changes | [src/ai_write_x/config/config.py:627-661]() |

**Configuration Properties**

The Config class exposes configuration values through property methods:

| Property Group | Key Properties | Purpose |
|---------------|----------------|---------|
| Platform Settings | `platforms`, platform weights | Hot topic source selection |
| WeChat Integration | `wechat_credentials`, `auto_publish` | WeChat API publishing |
| LLM Configuration | `api_type`, `api_key`, `api_model` | AI model selection |
| Template System | `use_template`, `template_category` | Article formatting |
| Search Integration | `use_search_service`, `aipy_search_max_results` | Content acquisition |

Sources: [src/ai_write_x/config/config.py:35-668](), [src/ai_write_x/config/config.yaml:1-149]()

## Core API and Class Reference

### WeChat Publishing System

```mermaid
graph LR
    subgraph "Publishing Pipeline"
        PA["pub2wx()<br/>Main Entry Point"]
        WP["WeixinPublisher<br/>Core Publisher Class"]
        UI["upload_image()<br/>Media Upload"]
        AD["add_draft()<br/>Draft Creation"]
        PB["publish()<br/>Article Publishing"]
    end
    
    subgraph "API Endpoints"
        AT["_ensure_access_token()<br/>Token Management"]
        UD["_upload_draft()<br/>Draft API"]
        MU["media_uploadnews()<br/>News Upload"]
        MS["message_mass_sendall()<br/>Batch Send"]
    end
    
    subgraph "Data Models"
        PR["PublishResult<br/>@dataclass"]
        PS["PublishStatus<br/>Enum"]
        IM["Image Generation<br/>Ali/Picsum APIs"]
    end
    
    PA --> WP
    WP --> UI
    WP --> AD
    WP --> PB
    WP --> AT
    AD --> UD
    PB --> MU
    PB --> MS
    WP --> PR
    PR --> PS
    WP --> IM
```

**WeixinPublisher Class**

| Method | Purpose | API Endpoint | Return Type |
|--------|---------|--------------|-------------|
| `__init__(app_id, app_secret, author)` | Initialize publisher instance | N/A | None |
| `upload_image(image_url)` | Upload cover/content images | `/cgi-bin/media/upload` | `(media_id, url, error)` |
| `add_draft(article, title, digest, media_id)` | Create article draft | `/cgi-bin/draft/add` | `(PublishResult, error)` |
| `publish(media_id)` | Publish draft to WeChat | `/cgi-bin/freepublish/submit` | `(PublishResult, error)` |
| `generate_img(prompt, size)` | Generate cover images | Ali API or Picsum | `image_url` |

**Data Models**

```python
# PublishStatus enumeration
class PublishStatus(Enum):
    PENDING = "pending"
    PUBLISHED = "published" 
    FAILED = "failed"
    DRAFT = "draft"
    SCHEDULED = "scheduled"

# PublishResult data class
@dataclass
class PublishResult:
    publishId: str
    status: PublishStatus
    publishedAt: datetime
    platform: str
    url: Optional[str] = None
```

Sources: [src/ai_write_x/tools/wx_publisher.py:1-544]()

### Configuration Management Interface

```mermaid
graph TB
    subgraph "GUI Configuration System"
        CE["ConfigEditor<br/>Main Config Interface"]
        AM["ArticleManager<br/>Content Management"]
        IC["ImageConfig<br/>Cover Image Setup"]
    end
    
    subgraph "Configuration Tabs"
        BT["create_base_tab()<br/>Core Settings"]
        PT["create_platforms_tab()<br/>Platform Weights"]  
        WT["create_wechat_tab()<br/>WeChat Credentials"]
        AT["create_api_tab()<br/>LLM Provider APIs"]
        IT["create_img_api_tab()<br/>Image Generation"]
        AY["create_aipy_tab()<br/>Search Service"]
    end
    
    subgraph "Data Operations"
        UT["update_tab()<br/>Dynamic UI Updates"]
        CT["clear_tab()<br/>UI Cleanup"]
        SV["Save Operations<br/>-SAVE_* events"]
        RS["Reset Operations<br/>-RESET_* events"]
    end
    
    CE --> BT
    CE --> PT
    CE --> WT
    CE --> AT
    CE --> IT
    CE --> AY
    CE --> UT
    UT --> CT
    CE --> SV
    CE --> RS
```

**ConfigEditor Class Methods**

| Method | Purpose | Event Handling |
|--------|---------|----------------|
| `create_base_tab()` | Generate core settings UI | Template, publishing, format options |
| `create_wechat_tab()` | WeChat credentials management | Add/delete credentials, validation |
| `create_api_tab()` | LLM provider configuration | API key, model selection |
| `update_tab(tab_key, new_layout)` | Dynamic tab content updates | Real-time UI refresh |
| `run()` | Main event loop | All `-SAVE_*`, `-RESET_*` events |

**ArticleManager Class Methods**

| Method | Purpose | File Operations |
|--------|---------|-----------------|
| `_get_articles()` | Scan article directory | Support HTML, Markdown, TXT |
| `_publish_article(article, credentials)` | Multi-account publishing | Batch publication handling |
| `_get_publish_status(title)` | Check publication history | JSON record management |
| `_handle_publish(articles, values)` | Async publish coordination | Background operation management |

Sources: [src/ai_write_x/gui/ConfigEditor.py:1-1221](), [src/ai_write_x/gui/ArticleManager.py:1-774]()

## Template and Content System

### Template Management Architecture

| Component | File Location | Purpose |
|-----------|---------------|---------|
| Template Categories | `DEFAULT_TEMPLATE_CATEGORIES` | Predefined content categories |
| Template Files | `template/` directory | HTML formatting templates |
| Template Utilities | `utils.py` functions | Template discovery and loading |
| Content Extraction | `utils.extract_*()` methods | Parse different content formats |

### Template Category Mapping

```python
DEFAULT_TEMPLATE_CATEGORIES = {
    "TechDigital": "科技数码",
    "FinanceInvestment": "财经投资", 
    "EducationLearning": "教育学习",
    "HealthWellness": "健康养生",
    "FoodTravel": "美食旅行",
    "FashionLifestyle": "时尚生活",
    "CareerDevelopment": "职场发展",
    "EmotionPsychology": "情感心理",
    "EntertainmentGossip": "娱乐八卦",
    "NewsCurrentAffairs": "新闻时事",
    "Others": "其他"
}
```

### Content Format Support

| Format | File Extension | Extraction Method | Publishing Support |
|--------|----------------|-------------------|-------------------|
| HTML | `.html` | `extract_html()` | Native WeChat support |
| Markdown | `.md` | `extract_markdown_content()` | Format conversion required |
| Plain Text | `.txt` | `extract_text_content()` | Format conversion required |

Sources: [src/ai_write_x/config/config.py:12-25](), [src/ai_write_x/gui/ArticleManager.py:664-677]()

## API Integration Reference

### LLM Provider Configuration

The system supports multiple LLM providers through a unified configuration interface:

| Provider | Configuration Key | Default Model | API Base URL |
|----------|-------------------|---------------|--------------|
| OpenRouter | `OpenRouter` | `deepseek-chat-v3-0324:free` | `https://openrouter.ai/api/v1` |
| DeepSeek | `Deepseek` | `deepseek-chat` | `https://api.deepseek.com/v1` |
| Qwen | `Qwen` | `qwen-plus` | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| Gemini | `Gemini` | `gemini-1.5-flash` | `https://generativelanguage.googleapis.com/v1beta/openai/` |
| Grok | `Grok` | `grok-3` | `https://api.x.ai/v1/chat/completions` |
| Ollama | `Ollama` | `deepseek-r1:14b` | `http://localhost:11434` |
| SiliconFlow | `SiliconFlow` | `deepseek-chat` | `https://api.siliconflow.cn/v1` |

### Image Generation APIs

| Provider | Configuration | Model Options | Size Support |
|----------|---------------|---------------|--------------|
| Alibaba Cloud | `ali.api_key`, `ali.model` | `wanx2.0-t2i-turbo` | Custom dimensions |
| Picsum | No configuration required | Random stock photos | Standard web sizes |

### WeChat API Integration

| API Endpoint | Purpose | Authentication | Rate Limits |
|--------------|---------|----------------|-------------|
| `/cgi-bin/token` | Access token retrieval | App credentials | 2000 calls/day |
| `/cgi-bin/draft/add` | Draft creation | Access token | Limited by account type |
| `/cgi-bin/freepublish/submit` | Article publishing | Access token | Account-dependent |
| `/cgi-bin/media/upload` | Image upload | Access token | 10000 images/day |
| `/cgi-bin/message/mass/sendall` | Batch distribution | Verified accounts only | Monthly limits |

Sources: [src/ai_write_x/config/config.yaml:44-127](), [src/ai_write_x/tools/wx_publisher.py:38-407]()

## File System and Project Structure

### Directory Organization

```mermaid
graph TD
    subgraph "Project Root"
        SRC["src/ai_write_x/"]
        TPL["template/"]
        CFG["config/"]
        OUT["Output Directories"]
    end
    
    subgraph "Source Structure"
        CONFIG["config/<br/>config.py, *.yaml"]
        GUI["gui/<br/>UI components"]
        TOOLS["tools/<br/>Publishing, search"]
        UTILS["utils/<br/>Utilities, logging"]
        CREW["crew_main.py<br/>AI workflow entry"]
    end
    
    subgraph "Runtime Directories"
        ART["articles/<br/>Generated content"]
        IMG["image/<br/>Cover images"]
        LOG["logs/<br/>Application logs"]
        AIPY["aipy_work/<br/>Search cache"]
    end
    
    SRC --> CONFIG
    SRC --> GUI
    SRC --> TOOLS
    SRC --> UTILS
    SRC --> CREW
    OUT --> ART
    OUT --> IMG
    OUT --> LOG
    OUT --> AIPY
```

### Key File Locations

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Main Configuration | `src/ai_write_x/config/config.py` | Configuration management singleton |
| WeChat Publisher | `src/ai_write_x/tools/wx_publisher.py` | WeChat API integration |
| Article Manager | `src/ai_write_x/gui/ArticleManager.py` | Content management interface |
| Config Editor | `src/ai_write_x/gui/ConfigEditor.py` | Settings management UI |
| Template Engine | `src/ai_write_x/utils/utils.py` | Template processing utilities |
| AI Workflow | `src/ai_write_x/crew_main.py` | CrewAI orchestration entry point |

### Output File Patterns

| Content Type | File Pattern | Location | Format |
|--------------|--------------|----------|--------|
| Generated Articles | `{topic}_{timestamp}.html` | `articles/` | HTML/Markdown/TXT |
| Cover Images | `{random_id}.jpg` | `image/` | JPEG/PNG |
| Application Logs | `UI_{date}.log` | `logs/` | Plain text |
| Publishing Records | `publish_records.json` | `articles/` | JSON |
| Search Cache | `{topic}_cache.py` | `aipy_work/` | Python code |

### Configuration File Schemas

**config.yaml Structure**
- `platforms[]`: Hot topic source configurations with weights
- `wechat.credentials[]`: WeChat API credentials and publishing settings  
- `api`: LLM provider configurations with API keys and models
- `img_api`: Image generation service settings
- Publishing and template preferences

**aipyapp.toml Structure**
- `workdir`: AIPy working directory path
- `default_llm_provider`: Selected LLM service
- `llm.{provider}`: Per-provider API configuration
- Search service parameters

Sources: [README.md:1-277](), [src/ai_write_x/config/config.py:479-489](), [src/ai_write_x/gui/ArticleManager.py:85-131]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- src/ai_write_x/config/config.py
- src/ai_write_x/config/config.yaml
- src/ai_write_x/gui/ArticleManager.py
- src/ai_write_x/gui/ConfigEditor.py
- src/ai_write_x/tools/wx_publisher.py

</details>



This document provides a complete reference for all configuration options available in AIWriteX. It covers both the main configuration file (`config.yaml`) and the AIPy configuration file (`aipyapp.toml`), including their structure, parameters, and relationships to system components.

For information about using the configuration editor interface, see [Configuration Management](#3.2). For details about the overall system architecture, see [Architecture Overview](#5.1).

## Configuration Files Overview

AIWriteX uses two primary configuration files to control system behavior:

- **config.yaml** - Main system configuration including API keys, WeChat credentials, templates, and processing options
- **aipyapp.toml** - AIPy search service configuration for enhanced content acquisition

### Configuration File Locations

```mermaid
graph TB
    ConfigManager["Config.__get_config_path()"] --> DevMode["Development Mode"]
    ConfigManager --> ReleaseMode["Release Mode"]
    
    DevMode --> DevPath["src/ai_write_x/config/config.yaml<br/>src/ai_write_x/config/aipyapp.toml"]
    ReleaseMode --> RelPath["config/config.yaml<br/>config/aipyapp.toml"]
    
    RelPath --> ResourceCopy["utils.copy_file()<br/>from resources"]
```

**Configuration File Resolution Flow**

Sources: [src/ai_write_x/config/config.py:479-489]()

## Main Configuration (config.yaml)

The main configuration file controls all core system functionality through the `Config` singleton class.

### Configuration Structure

```mermaid
graph TB
    subgraph "config.yaml Structure"
        ConfigYAML["config.yaml"] --> Platforms["platforms[]<br/>Topic source weights"]
        ConfigYAML --> WeChat["wechat.credentials[]<br/>Official Account settings"]
        ConfigYAML --> API["api<br/>LLM provider configurations"]  
        ConfigYAML --> ImgAPI["img_api<br/>Image generation settings"]
        ConfigYAML --> Templates["Template Settings<br/>use_template, template_category, template"]
        ConfigYAML --> Processing["Processing Options<br/>need_auditor, use_compress"]
        ConfigYAML --> Search["Search Settings<br/>use_search_service, aipy_search_*"]
        ConfigYAML --> Article["Article Settings<br/>min/max_article_len, article_format"]
        ConfigYAML --> Publishing["Publishing Settings<br/>auto_publish, format_publish"]
    end
```

**Main Configuration Categories**

Sources: [src/ai_write_x/config/config.py:50-188](), [src/ai_write_x/config/config.yaml:1-149]()

### Platform Configuration

Controls the weighted selection of trending topic sources.

| Parameter | Type | Description | Default Range |
|-----------|------|-------------|---------------|
| `platforms[].name` | string | Platform name identifier | Fixed platform names |
| `platforms[].weight` | float | Selection probability weight | 0.0 - 1.0 |

**Platform Weight Validation:**
- Total weights should equal 1.0 (tolerance: ±0.01)
- Individual weights: 0.0 ≤ weight ≤ 1.0
- If total > 1.0, defaults to Weibo (微博) selection

```yaml
platforms:
  - name: 微博
    weight: 0.3
  - name: 抖音  
    weight: 0.20
  - name: 小红书
    weight: 0.12
```

Sources: [src/ai_write_x/config/config.yaml:1-23](), [src/ai_write_x/config/config.py:287-291]()

### WeChat Configuration

Manages multiple WeChat Official Account credentials and publishing settings.

```mermaid
graph LR
    WeChat["wechat.credentials[]"] --> AppID["appid*<br/>WeChat App ID"]
    WeChat --> AppSecret["appsecret*<br/>WeChat App Secret"]  
    WeChat --> Author["author<br/>Article author name"]
    WeChat --> CallSendall["call_sendall<br/>Enable mass sending"]
    WeChat --> Sendall["sendall<br/>Send to all users"]
    WeChat --> TagID["tag_id<br/>User tag group ID"]
```

**WeChat Credential Structure**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `appid` | string | Yes | WeChat Official Account App ID |
| `appsecret` | string | Yes | WeChat Official Account App Secret |
| `author` | string | No | Article author display name |
| `call_sendall` | boolean | No | Enable mass sending (verified accounts only) |
| `sendall` | boolean | No | Send to all users vs. tagged users |
| `tag_id` | integer | No | User tag group ID (required when `sendall=false`) |

**Mass Sending Logic:**
- `call_sendall=false`: No mass sending (manual publish required)
- `call_sendall=true, sendall=true`: Send to all users
- `call_sendall=true, sendall=false`: Send to specific tag group (`tag_id` required)

Sources: [src/ai_write_x/config/config.yaml:24-43](), [src/ai_write_x/config/config.py:294-298](), [src/ai_write_x/tools/wx_publisher.py:523-541]()

### API Configuration

Manages multiple LLM provider configurations with key rotation and model selection.

```mermaid
graph TB
    subgraph "API Provider Structure"
        APIConfig["api"] --> APIType["api_type<br/>Active provider"]
        APIConfig --> Providers["Provider Configs"]
        
        Providers --> OpenRouter["OpenRouter<br/>openrouter.ai"]
        Providers --> Deepseek["Deepseek<br/>api.deepseek.com"]
        Providers --> Qwen["Qwen<br/>dashscope.aliyuncs.com"]
        Providers --> Gemini["Gemini<br/>generativelanguage.googleapis.com"]
        Providers --> Grok["Grok<br/>api.x.ai"]
        Providers --> Ollama["Ollama<br/>localhost:11434"]
        Providers --> SiliconFlow["SiliconFlow<br/>api.siliconflow.cn"]
        
        OpenRouter --> ORKeys["api_key[]<br/>key_index"]
        OpenRouter --> ORModels["model[]<br/>model_index"]
        OpenRouter --> ORBase["api_base"]
    end
```

**API Provider Configuration**

Each provider contains the following structure:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `key` | string | Environment variable name | `"OPENROUTER_API_KEY"` |
| `key_index` | integer | Index of active API key | `0` |
| `api_key[]` | array | List of API keys for rotation | `["key1", "key2"]` |
| `model_index` | integer | Index of active model | `0` |
| `model[]` | array | List of available models | `["deepseek/deepseek-chat"]` |
| `api_base` | string | Provider API base URL | `"https://openrouter.ai/api/v1"` |

**Key and Model Resolution:**
```python
# Active API key resolution
api_key = config["api"][api_type]["api_key"][key_index]
# Active model resolution  
model = config["api"][api_type]["model"][model_index]
```

Sources: [src/ai_write_x/config/config.yaml:44-127](), [src/ai_write_x/config/config.py:314-337]()

### Image API Configuration

Controls image generation for article covers and content images.

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `img_api.api_type` | string | `"ali"`, `"picsum"` | Image generation provider |
| `img_api.ali.api_key` | string | - | Alibaba Cloud API key |
| `img_api.ali.model` | string | `"wanx2.0-t2i-turbo"` | Alibaba image model |
| `img_api.picsum.api_key` | string | - | Not required (placeholder) |
| `img_api.picsum.model` | string | - | Not required (placeholder) |

**Image Generation Flow:**
- `api_type="picsum"`: Uses free random images from picsum.photos
- `api_type="ali"`: Uses Alibaba Cloud image synthesis API

Sources: [src/ai_write_x/config/config.yaml:128-135](), [src/ai_write_x/tools/wx_publisher.py:139-182]()

### Template Configuration

Controls article template selection and processing.

| Parameter | Type | Description | Behavior |
|-----------|------|-------------|----------|
| `use_template` | boolean | Enable template usage | `true`: Use templates, `false`: AI generates format |
| `template_category` | string | Template category filter | Empty: random category |
| `template` | string | Specific template name | Empty: random template from category |

**Template Selection Logic:**
1. If `use_template=false`: AI generates article format directly
2. If `template_category` empty: Random category selection
3. If `template` empty: Random template from selected category
4. Otherwise: Use specified template from specified category

Sources: [src/ai_write_x/config/config.yaml:136-138](), [src/ai_write_x/config/config.py:361-379]()

### Processing Options

Controls AI processing pipeline behavior.

| Parameter | Type | Description | Impact |
|-----------|------|-------------|--------|
| `need_auditor` | boolean | Enable content auditing agent | Higher quality, more token usage |
| `use_compress` | boolean | Compress templates before AI processing | Lower tokens, potential parsing issues |

**Processing Pipeline Flow:**
```mermaid
sequenceDiagram
    participant R as "Researcher Agent"
    participant W as "Writer Agent" 
    participant A as "Auditor Agent"
    participant D as "Designer Agent"
    
    R->>W: Research results
    W->>A: Draft article
    
    alt need_auditor=true
        A->>D: Audited content
    else need_auditor=false
        W->>D: Raw content
    end
    
    D->>D: Apply template (compressed if use_compress=true)
```

**Template Compression and Processing**

Sources: [src/ai_write_x/config/config.yaml:139-140](), [src/ai_write_x/config/config.py:382-393]()

### Search Configuration

Controls content acquisition and AIPy search service integration.

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `use_search_service` | boolean | - | Enable AIPy code caching search |
| `aipy_search_max_results` | integer | 1-20 | Maximum search results returned |
| `aipy_search_min_results` | integer | 1-10 | Minimum search results required |

**Search Service Modes:**
- `use_search_service=false`: Local search + AIPy search, consistent performance
- `use_search_service=true`: Cached code search, slower initially, faster subsequently

Sources: [src/ai_write_x/config/config.yaml:141-143](), [src/ai_write_x/config/config.py:396-414]()

### Article Settings

Controls article generation parameters and output format.

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `min_article_len` | integer | 500+ | Minimum article length in characters |
| `max_article_len` | integer | 5000 | Maximum article length in characters |
| `article_format` | string | `"html"`, `"markdown"`, `"txt"` | Output format |
| `format_publish` | boolean | - | Format non-HTML for WeChat publishing |

**Article Format Processing:**
- `article_format="html"`: Direct WeChat publishing support
- `article_format="markdown"/"txt"` + `format_publish=true`: Convert to WeChat-compatible format
- `article_format="markdown"/"txt"` + `format_publish=false`: Raw format (may display poorly)

Sources: [src/ai_write_x/config/config.yaml:144-148](), [src/ai_write_x/config/config.py:417-449]()

### Publishing Settings

Controls automatic publishing behavior.

| Parameter | Type | Description |
|-----------|------|-------------|
| `auto_publish` | boolean | Enable automatic WeChat publishing after generation |

**Publishing Flow:**
```mermaid
graph LR
    Generate["Article Generation"] --> AutoCheck{"auto_publish?"}
    AutoCheck -->|true| AutoPub["Automatic Publishing"]
    AutoCheck -->|false| Manual["Manual Review Required"]
    
    AutoPub --> WeChat["WeChat Official Account"]
    Manual --> ArticleManager["Article Manager Interface"]
```

**Auto-Publishing Behavior**

Sources: [src/ai_write_x/config/config.yaml:146](), [src/ai_write_x/config/config.py:438-442]()

## AIPy Configuration (aipyapp.toml)

The AIPy configuration file controls the enhanced search service functionality.

### AIPy Configuration Structure

```mermaid
graph TB
    subgraph "aipyapp.toml Structure"
        AIPyTOML["aipyapp.toml"] --> WorkDir["workdir<br/>AIPy working directory"]
        AIPyTOML --> Record["record<br/>Console output logging"]
        AIPyTOML --> DefaultLLM["default_llm_provider<br/>Active LLM provider"]
        AIPyTOML --> LLMProviders["llm<br/>Provider configurations"]
        
        LLMProviders --> OpenRouterLLM["openrouter"]
        LLMProviders --> GrokLLM["grok"] 
        LLMProviders --> QwenLLM["qwen"]
        LLMProviders --> GeminiLLM["gemini"]
        LLMProviders --> OllamaLLM["ollama"]
        LLMProviders --> DeepseekLLM["deepseek"]
        
        OpenRouterLLM --> ORConfig["type: openai<br/>model<br/>api_key<br/>base_url<br/>enable<br/>default<br/>timeout<br/>max_tokens"]
    end
```

**AIPy Configuration Categories**

### Global AIPy Settings

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `workdir` | string | AIPy working directory path | `"aipy_work"` |
| `record` | boolean | Enable console output recording | `true` |
| `default_llm_provider` | string | Active LLM provider name | `"openrouter"` |

### LLM Provider Configuration

Each LLM provider in the `llm` section contains:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `type` | string | Provider type | `"openai"`, `"ollama"` |
| `model` | string | Model identifier | `"deepseek/deepseek-chat-v3-0324:free"` |
| `api_key` | string | Provider API key | Required for external providers |
| `base_url` | string | API endpoint URL | `"https://openrouter.ai/api/v1"` |
| `enable` | boolean | Enable this provider | `true`/`false` |
| `default` | boolean | Default provider flag | `true`/`false` |
| `timeout` | integer | Request timeout (seconds) | `30` |
| `max_tokens` | integer | Maximum token limit | `8192` |

Sources: [src/ai_write_x/config/config.py:189-256](), [src/ai_write_x/gui/ConfigEditor.py:477-604]()

## Configuration Management

### Config Singleton Pattern

The configuration system uses a thread-safe singleton pattern to ensure consistent access across the application.

```mermaid
graph TB
    subgraph "Config Singleton Management"
        GetInstance["Config.get_instance()"] --> Lock["threading.Lock"]
        Lock --> Instance{"_instance exists?"}
        Instance -->|No| Create["Create new Config()"]
        Instance -->|Yes| Return["Return existing instance"]
        Create --> Initialize["Load config.yaml + aipyapp.toml"]
        Initialize --> Return
    end
    
    subgraph "Configuration Access"
        Properties["Property Methods"] --> APIKey["api_key"]
        Properties --> APIModel["api_model"] 
        Properties --> WeChatCreds["wechat_credentials"]
        Properties --> Platforms["platforms"]
    end
```

**Thread-Safe Configuration Access**

### Configuration Loading and Validation

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Config as "Config Singleton"
    participant YAML as "config.yaml"
    participant TOML as "aipyapp.toml"
    
    App->>Config: get_instance()
    Config->>Config: load_config()
    Config->>YAML: Read configuration
    YAML-->>Config: Configuration data
    Config->>TOML: Read AIPy config
    TOML-->>Config: AIPy configuration
    Config->>Config: validate_config()
    Config-->>App: Ready configuration
```

**Configuration Lifecycle Management**

### Configuration Validation Rules

The `validate_config()` method enforces the following requirements:

1. **API Configuration**: `api_key` and `model` must be non-empty for selected provider
2. **Image API**: If not using `picsum`, `api_key` and `model` required
3. **WeChat Credentials**: If `auto_publish=true`, at least one valid credential required
4. **AIPy Configuration**: If `use_search_service=true`, valid `api_key` required
5. **Platform Weights**: Should sum to approximately 1.0 (±0.01 tolerance)

Sources: [src/ai_write_x/config/config.py:269-274](), [src/ai_write_x/config/config.py:509-590]()

## Configuration Editor Integration

The configuration system integrates with the GUI configuration editor through dynamic form generation and validation.

```mermaid
graph TB
    subgraph "Configuration Editor Flow"
        ConfigEditor["ConfigEditor.__init__()"] --> LoadConfig["Config.get_instance()"]
        LoadConfig --> CreateTabs["Create configuration tabs"]
        CreateTabs --> PlatformTab["Platform weights"]
        CreateTabs --> WeChatTab["WeChat credentials"]
        CreateTabs --> APITab["API providers"]  
        CreateTabs --> BaseTab["Basic settings"]
        CreateTabs --> AIPyTab["AIPy settings"]
        
        PlatformTab --> SavePlatform["-SAVE_PLATFORMS-"]
        WeChatTab --> SaveWeChat["-SAVE_WECHAT-"]
        APITab --> SaveAPI["-SAVE_API-"]
        
        SavePlatform --> ValidateAndSave["Validate and save_config()"]
        SaveWeChat --> ValidateAndSave
        SaveAPI --> ValidateAndSave
    end
```

**Configuration Editor Architecture**

The editor provides real-time validation and dynamic updates:

- **Platform Weight Validation**: Ensures weights stay within 0.0-1.0 range and provides warnings for totals ≠ 1.0
- **WeChat Credential Management**: Dynamic credential addition/removal with tag ID validation
- **API Provider Switching**: Tab-based interface with provider-specific parameter sets
- **Template Category Filtering**: Dynamic template list updates based on category selection

Sources: [src/ai_write_x/gui/ConfigEditor.py:10-26](), [src/ai_write_x/gui/ConfigEditor.py:779-840]()

## Configuration File Examples

### Minimal Working Configuration

```yaml
# config.yaml - Minimal setup
platforms:
  - name: 微博
    weight: 1.0

wechat:
  credentials:
    - appid: "your_wechat_appid"
      appsecret: "your_wechat_appsecret"  
      author: "Your Name"
      call_sendall: false
      sendall: true
      tag_id: 0

api:
  api_type: OpenRouter
  OpenRouter:
    key_index: 0
    api_key: ["your_openrouter_key"]
    model_index: 0
    
img_api:
  api_type: picsum
  
auto_publish: true
article_format: html
```

### Production Configuration

For production deployments with multiple providers and accounts:

```yaml
# Multiple WeChat accounts with different settings
wechat:
  credentials:
    - appid: "certified_account_id"
      appsecret: "certified_secret"
      author: "Main Author"
      call_sendall: true
      sendall: true
      tag_id: 0
    - appid: "personal_account_id" 
      appsecret: "personal_secret"
      author: "Personal Blog"
      call_sendall: false
      sendall: true
      tag_id: 0

# Multiple API keys for load balancing
api:
  api_type: OpenRouter
  OpenRouter:
    key_index: 0
    api_key: ["primary_key", "backup_key", "tertiary_key"]
    model_index: 0
```

Sources: [src/ai_write_x/config/config.yaml:1-149]()

---

# Page: API and Function Reference

# API and Function Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ai_write_x/config/config.py
- src/ai_write_x/config/config.yaml
- src/ai_write_x/gui/ArticleManager.py
- src/ai_write_x/gui/ConfigEditor.py
- src/ai_write_x/tools/wx_publisher.py
- tests/test.py
- tests/test_aipy_search.py

</details>



This document provides a comprehensive technical reference for the key classes, functions, and APIs available in the AIWriteX system. It is intended for developers and advanced users who need to understand the codebase architecture, extend functionality, or integrate with the system programmatically.

For high-level system architecture information, see [Architecture Overview](#5.1). For configuration file format details, see [Configuration Reference](#6.1).

## Configuration System API

The configuration system is built around a singleton `Config` class that manages all application settings and provides thread-safe access to configuration data.

### Config Class

The `Config` class implements the singleton pattern and provides access to all system configuration through properties and methods.

```mermaid
classDiagram
    class Config {
        -_instance: Config
        -_lock: threading.Lock
        -config: dict
        -aipy_config: dict
        -_aipy_settings: object
        +get_instance()$ Config
        +load_config() bool
        +save_config(config, aipy_config) bool
        +validate_config() bool
        +get_config() dict
        +platforms: list
        +wechat_credentials: list
        +api_type: str
        +api_key: str
        +api_model: str
    }
    
    class ConfigEditor {
        -config: Config
        -window: sg.Window
        +create_layout() list
        +run() void
        +create_platforms_tab() list
        +create_wechat_tab() list
        +create_api_tab() list
    }
    
    Config ||--o ConfigEditor : uses
```

**Core Methods:**

- `Config.get_instance()` - Returns the singleton Config instance [src/ai_write_x/config/config.py:270-274]()
- `Config.load_config()` - Loads configuration from YAML and TOML files [src/ai_write_x/config/config.py:509-541]()
- `Config.save_config(config, aipy_config=None)` - Saves configuration to files [src/ai_write_x/config/config.py:627-661]()
- `Config.validate_config()` - Validates current configuration for completeness [src/ai_write_x/config/config.py:543-589]()

**Key Properties:**

The Config class exposes configuration values through properties that provide thread-safe access with automatic validation:

| Property | Type | Description |
|----------|------|-------------|
| `platforms` | list | Hot search platform configurations with weights |
| `wechat_credentials` | list | WeChat Official Account credentials |
| `api_type` | str | Selected LLM API provider |
| `api_key` | str | Current API key based on selected provider |
| `api_model` | str | Current model based on selected provider |
| `use_template` | bool | Whether to use article templates |
| `auto_publish` | bool | Whether to automatically publish articles |

**Sources:** [src/ai_write_x/config/config.py:35-668]()

### Configuration File Structure

The system uses two main configuration files managed by the Config class:

```mermaid
graph TD
    config_yaml["config.yaml<br/>Main Configuration"] --> platforms["platforms[]<br/>Platform weights"]
    config_yaml --> wechat["wechat.credentials[]<br/>WeChat API credentials"]
    config_yaml --> api["api.{provider}<br/>LLM API settings"]
    config_yaml --> img_api["img_api<br/>Image generation APIs"]
    config_yaml --> settings["System Settings<br/>templates, publishing, etc."]
    
    aipyapp_toml["aipyapp.toml<br/>AIPy Configuration"] --> llm_providers["llm.{provider}<br/>Search LLM providers"]
    aipyapp_toml --> aipy_settings["AIPy Settings<br/>workdir, record, etc."]
```

**Sources:** [src/ai_write_x/config/config.yaml:1-149](), [src/ai_write_x/config/config.py:50-256]()

## WeChat Publishing API

The WeChat publishing system provides comprehensive integration with WeChat Official Account APIs for content publishing.

### WeixinPublisher Class

The core class for WeChat API integration, handling authentication, media upload, and article publishing.

```mermaid
classDiagram
    class WeixinPublisher {
        +BASE_URL: str
        -app_id: str
        -app_secret: str
        -author: str
        -access_token_data: dict
        +is_verified: bool
        +_ensure_access_token() str
        +upload_image(image_url) tuple
        +generate_img(prompt, size) str
        +add_draft(article, title, digest, media_id) tuple
        +publish(media_id) tuple
        +poll_article_url(publish_id) str
    }
    
    class PublishResult {
        +publishId: str
        +status: PublishStatus
        +publishedAt: datetime
        +platform: str
        +url: str
    }
    
    class PublishStatus {
        <<enumeration>>
        PENDING
        PUBLISHED
        FAILED
        DRAFT
        SCHEDULED
    }
    
    WeixinPublisher --> PublishResult : returns
    PublishResult --> PublishStatus : uses
```

**Key Methods:**

- `WeixinPublisher.__init__(app_id, app_secret, author)` - Initialize publisher with credentials [src/ai_write_x/tools/wx_publisher.py:41-51]()
- `WeixinPublisher.upload_image(image_url)` - Upload image to WeChat, returns media_id [src/ai_write_x/tools/wx_publisher.py:184-238]()
- `WeixinPublisher.add_draft(article, title, digest, media_id)` - Create draft article [src/ai_write_x/tools/wx_publisher.py:240-261]()
- `WeixinPublisher.publish(media_id)` - Publish draft to WeChat Official Account [src/ai_write_x/tools/wx_publisher.py:263-298]()

**Sources:** [src/ai_write_x/tools/wx_publisher.py:38-407]()

### Publishing Function

The `pub2wx` function provides a high-level interface for publishing articles to WeChat Official Accounts.

```mermaid
flowchart TD
    pub2wx["pub2wx()<br/>Main Publishing Function"] --> get_cover["Get/Generate Cover Image"]
    get_cover --> upload_cover["Upload Cover<br/>publisher.upload_image()"]
    upload_cover --> process_images["Process Article Images<br/>Replace URLs with WeChat URLs"]
    process_images --> check_verified{"Account Verified?"}
    
    check_verified -->|No| add_draft["Add Draft<br/>publisher.add_draft()"]
    add_draft --> publish_draft["Publish Draft<br/>publisher.publish()"]
    
    check_verified -->|Yes| upload_news["Upload News<br/>publisher.media_uploadnews()"]
    upload_news --> mass_send["Mass Send<br/>publisher.message_mass_sendall()"]
    
    publish_draft --> return_result["Return Result"]
    mass_send --> return_result
```

**Function Signature:**
```python
def pub2wx(title, digest, article, appid, appsecret, author) -> tuple[str, str, bool]
```

**Parameters:**
- `title` (str): Article title
- `digest` (str): Article summary/description  
- `article` (str): Full article content (HTML)
- `appid` (str): WeChat Official Account App ID
- `appsecret` (str): WeChat Official Account App Secret
- `author` (str): Article author name

**Returns:** Tuple of (result_message, processed_article, success_flag)

**Sources:** [src/ai_write_x/tools/wx_publisher.py:409-543]()

## GUI Components API

The graphical user interface is built using PySimpleGUI with modular components for different functionality areas.

### ConfigEditor Class

Provides a comprehensive configuration management interface with tabbed sections for different configuration categories.

```mermaid
classDiagram
    class ConfigEditor {
        -config: Config
        -window: sg.Window
        -platform_count: int
        -wechat_count: int
        +__init__()
        +create_layout() list
        +run() void
        +create_platforms_tab() list
        +create_wechat_tab() list
        +create_api_tab() list
        +create_img_api_tab() list
        +create_base_tab() list
        +create_aipy_tab() list
        +update_tab(tab_key, new_layout) void
    }
    
    class TabComponents {
        <<interface>>
        create_platforms_tab()
        create_wechat_tab() 
        create_api_tab()
        create_img_api_tab()
        create_base_tab()
        create_aipy_tab()
    }
    
    ConfigEditor ..|> TabComponents : implements
```

**Key Methods:**

- `ConfigEditor.create_platforms_tab()` - Creates platform weight configuration UI [src/ai_write_x/gui/ConfigEditor.py:33-65]()
- `ConfigEditor.create_wechat_tab()` - Creates WeChat credentials management UI [src/ai_write_x/gui/ConfigEditor.py:67-150]()
- `ConfigEditor.create_api_tab()` - Creates LLM API configuration interface [src/ai_write_x/gui/ConfigEditor.py:205-253]()
- `ConfigEditor.run()` - Main event loop with configuration save/load handling [src/ai_write_x/gui/ConfigEditor.py:666-1172]()

**Sources:** [src/ai_write_x/gui/ConfigEditor.py:10-1172]()

### ArticleManager Class

Manages article display, editing, publishing, and batch operations through a table-based interface.

```mermaid
classDiagram
    class ArticleManager {
        -_publishing: bool
        -_window: sg.Window
        -_articles: list
        -_config: Config
        -_credentials: list
        -_temp_credentials: list
        +__init__()
        +run() void
        +_get_articles() list
        +_publish_article(article, title, digest, credentials, ext, format_publish) list
        +_handle_publish(articles, values) void
        +_edit_article(path, title) void
        +_view_article(path, title) void
        +_delete_article(path, title) void
    }
    
    class ArticleOperations {
        <<interface>>
        _edit_article()
        _view_article()
        _publish_article()
        _delete_article()
    }
    
    ArticleManager ..|> ArticleOperations : implements
```

**Key Methods:**

- `ArticleManager._get_articles()` - Scans article directory and returns metadata [src/ai_write_x/gui/ArticleManager.py:85-131]()
- `ArticleManager._publish_article()` - Publishes article to specified WeChat accounts [src/ai_write_x/gui/ArticleManager.py:221-253]()
- `ArticleManager._handle_publish()` - Coordinates publishing workflow with UI feedback [src/ai_write_x/gui/ArticleManager.py:723-760]()

**Sources:** [src/ai_write_x/gui/ArticleManager.py:25-774]()

## Search and Content Acquisition API

The system provides multiple search interfaces for content acquisition and research.

### Search Template Functions

Core search functionality for web content acquisition.

```mermaid
graph LR
    search_web["search_web(query)<br/>Multi-engine search"] --> search_engines["Search Engines<br/>Baidu, Bing, 360, Sogou"]
    search_engines --> extract_urls["extract_urls_content(urls)<br/>Content extraction"]
    extract_urls --> processed_content["Processed Content<br/>Clean text + metadata"]
    
    aipy_search["AIPy Search Service<br/>Enhanced AI search"] --> local_cache["Local Code Cache<br/>use_search_service"]
    aipy_search --> search_results["Structured Results<br/>min/max results filtering"]
```

**Key Functions:**

- `search_web(query)` - Performs multi-engine web search and returns results [src/ai_write_x/tools/search_template.py:12]()
- `extract_urls_content(urls)` - Extracts and processes content from URL list [src/ai_write_x/tools/search_template.py:12]()

**Sources:** [tests/test_aipy_search.py:12-17]()

## Utility Functions API

The utility module provides common functions used throughout the application for file operations, content processing, and system integration.

### Content Processing Functions

Functions for handling different content formats and conversions.

```mermaid
flowchart TD
    content_input["Article Content<br/>HTML/Markdown/Text"] --> format_detection{"Detect Format"}
    
    format_detection -->|HTML| extract_html["utils.extract_html()<br/>Extract title, digest"]
    format_detection -->|Markdown| extract_markdown["utils.extract_markdown_content()<br/>Parse markdown structure"]
    format_detection -->|Text| extract_text["utils.extract_text_content()<br/>Plain text processing"]
    
    extract_html --> format_output["Formatted Output<br/>Title + Digest"]
    extract_markdown --> format_output
    extract_text --> format_output
    
    format_output --> get_format_article["utils.get_format_article()<br/>Convert for publishing"]
```

**Key Functions:**

| Function | Purpose | Usage |
|----------|---------|--------|
| `utils.extract_html()` | Extract title and digest from HTML content | Article processing |
| `utils.extract_markdown_content()` | Parse markdown files for metadata | Content extraction |
| `utils.get_format_article()` | Convert non-HTML formats for publishing | Publishing pipeline |
| `utils.crop_cover_image()` | Resize images for WeChat cover requirements | Image processing |
| `utils.download_and_save_image()` | Download and cache images locally | Media management |

**Sources:** [src/ai_write_x/gui/ArticleManager.py:668-675](), [src/ai_write_x/tools/wx_publisher.py:415-470]()

### File System Functions

Utility functions for managing application directories and file operations.

```mermaid
graph TD
    utils_module["utils Module"] --> get_current_dir["get_current_dir(subdir)<br/>Get/create app directories"]
    utils_module --> get_article_dir["get_article_dir()<br/>Article storage location"]
    utils_module --> get_res_path["get_res_path(path, base)<br/>Resource file resolution"]
    utils_module --> open_url["open_url(url)<br/>Cross-platform URL opening"]
    
    get_current_dir --> directories["Application Directories<br/>articles/, image/, templates/"]
    get_article_dir --> article_storage["Article Storage<br/>HTML, MD, TXT files"]
    get_res_path --> resource_files["Resource Files<br/>UI assets, templates"]
    open_url --> external_apps["External Applications<br/>Browsers, editors"]
```

**Common Directory Functions:**
- `utils.get_current_dir(subdir)` - Returns application subdirectory path
- `utils.get_article_dir()` - Returns article storage directory  
- `utils.get_res_path(path, base)` - Resolves resource file paths for packaged/development modes

**Sources:** [src/ai_write_x/gui/ArticleManager.py:38](), [src/ai_write_x/tools/wx_publisher.py:140](), [src/ai_write_x/gui/ConfigEditor.py:31]()

## Testing and Development API

The system includes test utilities and development helpers for extending functionality.

### Test Functions

Core testing functions demonstrate API usage patterns.

```mermaid
classDiagram
    class TestFunctions {
        +test_llm_support() void
        +test_aipy_search() void
        +test_wx_publisher() void
    }
    
    class TestDependencies {
        Config
        WeixinPublisher
        search_web
        utils
    }
    
    TestFunctions --> TestDependencies : uses
```

**Key Test Functions:**

- `test_llm_support()` - Validates LLM API configuration and connectivity [tests/test.py:24-50]()
- Test WeChat publisher initialization and verification [tests/test.py:56-65]()
- Test search functionality [tests/test_aipy_search.py:15-17]()

**Sources:** [tests/test.py:1-66](), [tests/test_aipy_search.py:1-17]()

This API reference provides the essential interfaces for integrating with and extending the AIWriteX system. Each component is designed to work independently while maintaining cohesive integration through the central Config singleton and standardized error handling patterns.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- .vscode/settings.json
- aipy_work/.gitkeep
- image/preview/left.jpg
- image/preview/right.jpg
- output/article/.gitkeep
- output/exe/.gitkeep
- pyproject.toml
- requirements.txt

</details>



This document provides a comprehensive overview of the AIWriteX project's file organization, directory structure, and asset management. It covers the layout of source code, configuration files, output directories, templates, and build artifacts that comprise the complete system.

For information about configuring these components, see [Configuration Reference](#6.1). For details about the development environment setup, see [Development Environment](#5.2).

## Purpose and Scope

The AIWriteX project follows a modular structure that separates concerns between user interface components, AI processing engines, content acquisition systems, and publishing workflows. The project structure supports both development and production deployment modes, with clear separation between source code, configuration, generated content, and build artifacts.

## Root Project Organization

The project follows a standard Python application structure with additional directories for AI-specific components and generated content:

```mermaid
graph TD
    root["AIWriteX Root Directory"]
    
    subgraph "Core Application"
        ai_write_x["ai_write_x/"]
        src["src/"]
        crew_main["crew_main.py"]
        main_py["main.py"]
    end
    
    subgraph "Configuration"
        config_yaml["config.yaml"]
        aipyapp_toml["aipyapp.toml"]
        pyproject["pyproject.toml"]
        requirements["requirements.txt"]
    end
    
    subgraph "Output & Generated"
        output["output/"]
        knowledge["knowledge/"]
        aipy_work["aipy_work/"]
    end
    
    subgraph "Development"
        vscode[".vscode/"]
        gitattributes[".gitattributes"]
        gitignore[".gitignore"]
    end
    
    root --> ai_write_x
    root --> src
    root --> crew_main
    root --> main_py
    root --> config_yaml
    root --> aipyapp_toml
    root --> pyproject
    root --> requirements
    root --> output
    root --> knowledge
    root --> aipy_work
    root --> vscode
    root --> gitattributes
    root --> gitignore
```

**Sources: [.gitattributes:1-3](), [requirements.txt:1-14](), [pyproject.toml:1-19](), [.vscode/settings.json:1-7](), [output/article/.gitkeep:1](), [output/exe/.gitkeep:1](), [aipy_work/.gitkeep:1]()**

## Core Application Structure

The main application code is organized into several key entry points and modules:

| Component | File/Directory | Purpose |
|-----------|----------------|---------|
| Main Entry | `main.py` | Primary application entry point for GUI mode |
| CrewAI Entry | `crew_main.py` | Command-line entry point for AI processing |
| Core Package | `ai_write_x/` | Main Python package containing core modules |
| Source Directory | `src/` | Additional source code and utilities |

```mermaid
graph LR
    subgraph "Entry Points"
        main_py["main.py"]
        crew_main_py["crew_main.py"]
    end
    
    subgraph "Core Package Structure"
        ai_write_x_pkg["ai_write_x/"]
        main_module["ai_write_x.main"]
        crew_module["ai_write_x.crew"]
        agents["ai_write_x.agents"]
        tools["ai_write_x.tools"]
    end
    
    subgraph "Script Commands"
        run_crew["run_crew"]
        train_cmd["train"]
        replay_cmd["replay"]
        test_cmd["test"]
    end
    
    main_py --> ai_write_x_pkg
    crew_main_py --> ai_write_x_pkg
    
    ai_write_x_pkg --> main_module
    ai_write_x_pkg --> crew_module
    ai_write_x_pkg --> agents
    ai_write_x_pkg --> tools
    
    main_module --> run_crew
    main_module --> train_cmd
    main_module --> replay_cmd
    main_module --> test_cmd
```

**Sources: [pyproject.toml:9-14]()**

## Configuration System Structure

The project uses multiple configuration files for different aspects of the system:

| Configuration File | Purpose | Format |
|-------------------|---------|--------|
| `config.yaml` | Main application settings, API keys, WeChat credentials | YAML |
| `aipyapp.toml` | AIPy search service configuration | TOML |
| `pyproject.toml` | Python project metadata and build configuration | TOML |
| `requirements.txt` | Python dependencies | Plain text |

The configuration system supports:
- Platform-specific settings for content sources
- WeChat Official Account integration parameters  
- AI model provider configurations
- Template and formatting options
- Publishing and workflow controls

**Sources: [pyproject.toml:1-8](), [requirements.txt:1-14]()**

## Output and Generated Content Structure

The `output/` directory contains all generated content and build artifacts:

```mermaid
graph TD
    output_root["output/"]
    
    subgraph "Content Generation"
        article_dir["article/"]
        generated_articles["Generated article files"]
        article_metadata["Article metadata and templates"]
    end
    
    subgraph "Build Artifacts"
        exe_dir["exe/"]
        setup_exe["AIWriteX_Setup.exe"]
        build_files["Compiled application files"]
    end
    
    subgraph "Working Directories"
        temp_files["Temporary processing files"]
        cache_data["Cached content and images"]
    end
    
    output_root --> article_dir
    output_root --> exe_dir
    
    article_dir --> generated_articles
    article_dir --> article_metadata
    
    exe_dir --> setup_exe
    exe_dir --> build_files
    
    output_root --> temp_files
    output_root --> cache_data
```

**Sources: [output/article/.gitkeep:1](), [output/exe/.gitkeep:1](), [.gitattributes:2]()**

## Knowledge Base and External Content

The project maintains external content and documentation in dedicated directories:

| Directory | Contents | Purpose |
|-----------|----------|---------|
| `knowledge/` | HTML documentation files | Reference materials and help content |
| `aipy_work/` | AIPy service working files | Search result caching and processing |

The `knowledge/` directory is configured as documentation in Git attributes, indicating it contains reference materials that are linguistically treated as documentation rather than code.

**Sources: [.gitattributes:1](), [aipy_work/.gitkeep:1]()**

## Development Environment Structure

The development environment is configured through several files:

```mermaid
graph LR
    subgraph "IDE Configuration"
        vscode_dir[".vscode/"]
        settings_json["settings.json"]
        theme_config["Color theme: Atom One Dark"]
        formatter_config["Black formatter with 100 char limit"]
        linter_config["Flake8 with 100 char limit"]
    end
    
    subgraph "Git Configuration"
        gitattributes[".gitattributes"]
        lfs_config["LFS for large files"]
        linguist_config["Documentation file detection"]
    end
    
    subgraph "Python Environment"
        pyproject_toml["pyproject.toml"]
        python_version["Python >=3.10,<3.13"]
        build_system["Hatchling build backend"]
        dependencies["CrewAI tools and framework"]
    end
    
    vscode_dir --> settings_json
    settings_json --> theme_config
    settings_json --> formatter_config
    settings_json --> linter_config
    
    gitattributes --> lfs_config
    gitattributes --> linguist_config
    
    pyproject_toml --> python_version
    pyproject_toml --> build_system
    pyproject_toml --> dependencies
```

**Sources: [.vscode/settings.json:1-7](), [.gitattributes:1-3](), [pyproject.toml:6-7](), [pyproject.toml:16-18]()**

## Dependency Management

The project maintains dependencies through multiple mechanisms:

### Core Dependencies
The main application dependencies are defined in `requirements.txt` and include:

- **AI Framework**: `crewai==0.102.0` with `crewai_tools==0.25.8`
- **UI Framework**: `PySimpleGUI==4.60.5` 
- **Configuration**: `PyYAML==6.0.1`, `tomlkit==0.13.2`
- **Web Processing**: `beautifulsoup4==4.13.4`, `Requests==2.32.3`
- **AI Services**: `dashscope==1.22.1`, `aipyapp==0.1.28`
- **Data Handling**: `pydantic==2.10.5`, `python_dateutil==2.8.2`
- **Development**: `rich==14.0.0` for enhanced CLI output

### Build Dependencies
The `pyproject.toml` specifies additional metadata:
- Python version constraint: `>=3.10,<3.13`
- Build system using Hatchling
- CrewAI tools integration with version constraint `>=0.102.0,<1.0.0`

**Sources: [requirements.txt:1-14](), [pyproject.toml:6-7](), [pyproject.toml:16-18]()**

## Build and Deployment Structure

The project supports multiple deployment modes through its build configuration:

| Script Command | Module Target | Purpose |
|----------------|---------------|---------|
| `ai_write_x` | `ai_write_x.main:run` | Main application launcher |
| `run_crew` | `ai_write_x.main:run` | CrewAI execution mode |
| `train` | `ai_write_x.main:train` | AI model training |
| `replay` | `ai_write_x.main:replay` | Task replay functionality |
| `test` | `ai_write_x.main:test` | Testing and validation |

The executable build process creates distributable files in the `output/exe/` directory, with the main installer being `AIWriteX_Setup.exe`.

**Sources: [pyproject.toml:9-14](), [.gitattributes:2]()**