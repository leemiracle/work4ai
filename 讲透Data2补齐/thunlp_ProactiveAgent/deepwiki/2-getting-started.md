<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ProactiveAgent · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example_config.toml](example_config.toml)
- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive guide to help you set up and start using the ProactiveAgent system. You'll learn how to install the necessary components, configure the system, and begin using the proactive assistance features. For detailed information about installation specifics, see [Installation](#2.1). For in-depth configuration options, see [Configuration](#2.2).

## Prerequisites

Before you begin, ensure you have the following:

- Python 3.10 or higher
- Conda package manager (recommended)
- Git
- A compatible operating system (Windows or macOS)
- API keys for language models (e.g., OpenAI API key)

## Installation Overview

Installing the ProactiveAgent system involves three main steps:

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Python Dependencies"]
    B --> C["Install Activity Watcher"]
    C --> D["Verify Installation"]
```

### Step 1: Clone the Repository

```bash
git clone git@github.com:thunlp/ProactiveAgent
cd ProactiveAgent
```

### Step 2: Install Python Dependencies

```bash
conda create -n activeagent python=3.10
conda activate activeagent
pip install -r requirements.txt
```

Sources: [README.md:70-80]()

### Step 3: Install Activity Watcher

Activity Watcher is a crucial component for the environment sensing capabilities of ProactiveAgent. It tracks user activities across applications to provide context for the agent.

```mermaid
flowchart TD
    A["Activity Watcher Installation"] --> B["Main App"]
    A --> C["Browser Extension"]
    A --> D["VSCode Extension"]
    
    B --> E["Download from activitywatch.net"]
    C --> F["Unzip aw-watcher-web.zip"]
    C --> G["Load in browser"]
    D --> H["Install from VS Code Marketplace"]
    
    G --> I["chrome://extensions/\nor edge://extensions/"]
    I --> J["Enable Developer Mode"]
    J --> K["Load Unpacked Extension"]
    
    E --> L["Verify Installation"]
    K --> L
    H --> L
    
    L --> M["Check http://localhost:5600/#/timeline"]
    M --> N["Confirm 4 traces:\nafk, vscode, window, web"]
```

1. **Main Application**:
   - Download from [Activity Watcher's official website](https://activitywatch.net/downloads/)
   - Install according to your operating system

2. **Browser Extension**:
   - Use the extension in `./agent/resource/aw-watcher-web.zip`
   - Unzip the file and load it as an unpacked extension:
     - For Edge: Navigate to `edge://extensions/`, enable developer mode, and click "load unpacked"
     - For Chrome: Navigate to `chrome://extensions/`, enable developer mode, and click "load unpacked"
     - Not tested with Safari

3. **VSCode Extension**:
   - Install from [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=activitywatch.aw-watcher-vscode)
   - Or search for "aw-watcher-vscode" in the VS Code extensions tab

4. **Verify Installation**:
   - Open your browser and navigate to `http://localhost:5600/#/timeline`
   - Confirm you can see four traces: `afk`, `vscode`, `window`, and `web`

Sources: [README.md:82-91]()

## Configuration

After installation, you need to configure the ProactiveAgent system:

```mermaid
flowchart LR
    A["Copy example_config.toml"] --> B["Edit private.toml"]
    B --> C["Set API credentials"]
    B --> D["Configure default model"]
    B --> E["Adjust system settings"]
```

1. **Create Configuration File**:
   ```bash
   cp example_config.toml private.toml
   ```

2. **Edit Configuration**:
   Edit `private.toml` to set:
   - `default_completions_model`: Specify which model to use
   - `api_key`: Your API key for the language model
   - `base_url`: API endpoint URL

The configuration file structure includes:

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| `api_keys` | API credentials | `api_key`, `base_url`, `model` |
| `request` | Request settings | `default_completions_model`, `save_completions`, `use_cache` |
| `multimodal` | Image processing | `default_model` |

Sources: [README.md:96-101](), [example_config.toml:1-36]()

## Running the Proactive Agent

```mermaid
sequenceDiagram
    participant User
    participant PA as "Proactive Agent"
    participant ES as "Environment Sensing"
    participant Toast as "Toast Notification"
    
    User->>ES: User Activity
    ES->>PA: Context Data
    PA->>PA: Process & Decide
    PA->>Toast: Display Suggestion
    
    alt User Accepts
        User->>Toast: Click Toast Body
        Toast->>PA: Accept Signal
        PA->>User: Execute Action
    else User Rejects
        User->>Toast: Click Dismiss Button
        Toast->>PA: Reject Signal
        PA->>PA: Adjust Strategy
    else User Ignores
        User->>User: No Action
        Toast->>PA: Timeout
        PA->>PA: Reduce Suggestion Frequency
    end
```

### Basic Usage

1. Navigate to the agent directory:
   ```bash
   cd agent
   ```

2. Follow the specific instructions in the agent directory (refer to [agent/README.md]())

3. **Interacting with Suggestions**:
   - The agent will display toast notifications with suggestions
   - You can:
     - **Accept**: Click on the toast body (Windows) or the button (macOS)
     - **Reject**: Click the dismiss button (X on the top right)
     - **Ignore**: Do nothing (the toast will disappear after a timeout)

Your interaction teaches the agent your preferences, improving future suggestions.

Sources: [README.md:106-121]()

## System Components Interaction

This diagram shows how the main components interact when you use the ProactiveAgent system:

```mermaid
graph TD
    subgraph "User Environment"
        User["User"]
        AW["ActivityWatcher"]
        KB["Keyboard Events"]
        MS["Mouse Events"]
        FS["File System Events"]
        TN["Toast Notifications"]
    end
    
    subgraph "ProactiveAgent Core"
        ES["EnvironmentSensing"]
        PA["ProactiveAgent"]
        RM["RewardModel"]
        EX["ActionExecutor"]
    end
    
    User --> KB
    User --> MS
    User --> FS
    KB --> AW
    MS --> AW
    FS --> AW
    AW --> ES
    ES --> PA
    PA --> RM
    RM --> PA
    PA --> EX
    EX --> TN
    TN --> User
```

This system continuously monitors your activities through Activity Watcher and various event listeners, processes this information through the Proactive Agent, evaluates potential actions using the Reward Model, and presents helpful suggestions via toast notifications.

Sources: [README.md:31-48]()

## Next Steps

After setting up and using the basic features of ProactiveAgent, you can:

1. Explore the [Core Components](#3) to understand how the system works in detail
2. Learn about the [Training and Evaluation](#4) framework if you're interested in the technology behind ProactiveAgent
3. Check the [Development Guide](#6) if you want to extend or modify the system

## Dependencies

ProactiveAgent relies on several Python packages, including:

- Core functionality: `openai`, `aw_client`, `codelinker`
- User interface: `windows-toasts` (Windows) or `macos_notifications` (macOS)
- Activity monitoring: `pynput`, `psutil`, `watchdog`
- Utilities: `tqdm`, `uuid`, `pandas`, `pyperclip`

For the complete list, refer to [requirements.txt:1-26]().

Sources: [requirements.txt:1-26]()

---

