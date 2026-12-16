# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)

</details>



This document provides a comprehensive introduction to the ProactiveAgent system, its architecture, and key components. ProactiveAgent is a system designed to anticipate user requirements and proactively offer assistance without explicit requests from users. For specific setup instructions, see [Getting Started](#2), and for detailed development guidance, see [Development Guide](#6).

## Purpose and Scope

ProactiveAgent is designed to:

- Monitor user activities in real-time through environment sensing
- Detect potential opportunities to provide assistance 
- Offer relevant suggestions via toast notifications
- Learn from user feedback to improve future suggestions

The system currently focuses on three primary domains: coding, writing, and daily life activities, with the goal of providing timely, contextual assistance to enhance user productivity.

Sources: [README.md:26-26](), [README.md:42-46]()

## System Architecture

### Core Components

The ProactiveAgent system consists of several interconnected components that work together to provide proactive assistance to users.

```mermaid
graph TD
    subgraph "Core System"
        PA["ProactiveAgent"] --> RM["RewardModel"]
        PA --> ES["EnvironmentSensing"]
        ES --> AW["ActivityWatcher"]
        PA --> AT["ActionTrigger/Executor"]
    end
    
    subgraph "Training Components"
        GYM["EnvironmentGym"] --> PA
        PB["ProactiveBench"] --> RM
    end
    
    subgraph "User Interface"
        AT --> TN["ToastNotification"]
        TN --> User["User"]
        User --> ES
    end
    
    PA <--> Config["Configuration System"]
```

The diagram shows the primary components of the system:

1. **ProactiveAgent**: The central decision-making component that proposes actions based on the user's context
2. **EnvironmentSensing**: Monitors user activities and collects contextual information
3. **ActivityWatcher**: The tool used to track user interactions with applications
4. **ActionTrigger/Executor**: Executes the actions proposed by the ProactiveAgent
5. **RewardModel**: Evaluates the quality and appropriateness of the agent's proposed actions
6. **ToastNotification**: The user interface element for displaying suggestions to the user

Sources: [README.md:35-38](), [README.md:42-46]()

### Data Flow

The following diagram illustrates how data flows through the ProactiveAgent system:

```mermaid
flowchart LR
    subgraph "Data Collection"
        AW["ActivityWatcher"] --> |"User Activity Data"| ES["EnvironmentSensing"]
        KB["Keyboard Events"] --> ES
        MS["Mouse Events"] --> ES
        FS["File System Events"] --> ES
    end
    
    subgraph "Processing"
        ES --> |"Context"| PA["ProactiveAgent"]
        PA --> |"Proposed Action"| RM["RewardModel"]
        RM --> |"Evaluation"| PA
    end
    
    subgraph "Execution"
        PA --> |"Approved Action"| EX["Executor"]
        EX --> |"Toast Notification"| UI["User Interface"]
        UI --> |"User Feedback"| PA
    end
```

The data flow illustrates how:
1. User activities are captured through ActivityWatcher and various event sources
2. The EnvironmentSensing component processes these inputs to build context
3. The ProactiveAgent uses this context to propose actions
4. The RewardModel evaluates these actions
5. Approved actions are executed and presented to the user
6. User feedback is collected to improve future suggestions

Sources: [README.md:42-46](), [README.md:117-120]()

## User Interaction Model

The ProactiveAgent interacts with users through toast notifications, which present suggestions based on the current context. Users can respond to these suggestions in three ways:

```mermaid
sequenceDiagram
    participant User
    participant ES as "EnvironmentSensing"
    participant PA as "ProactiveAgent"
    participant RM as "RewardModel"
    participant TN as "ToastNotification"
    
    User->>ES: User Activity (keyboard, mouse, apps)
    ES->>PA: Context and Events
    PA->>RM: Proposed Action
    RM->>PA: Evaluation (Accept/Reject)
    
    alt Action Approved
        PA->>TN: Display Toast with Suggestion
        
        alt User Accepts
            User->>TN: Click Toast Content
            TN->>PA: Execute Action
            PA->>User: Perform Task
        else User Rejects
            User->>TN: Click Dismiss Button
            TN->>PA: Log Rejection
            PA->>PA: Learn from Feedback
        else User Ignores
            Note over User,TN: No interaction
            TN->>PA: Timeout
            PA->>PA: Reduce suggestion frequency
        end
    end
    
    loop Continuous Monitoring
        User->>ES: Ongoing Activity
        ES->>PA: Updated Context
    end
```

The user interaction flow shows:
1. The agent continuously monitors user activity through EnvironmentSensing
2. When opportunities for assistance are identified, suggestions are presented as toast notifications
3. Users can accept, reject, or ignore these suggestions
4. The system learns from this feedback to improve future suggestions

Sources: [README.md:117-120]()

## Configuration and Deployment

The ProactiveAgent system requires configuration before use, primarily through a configuration file that specifies API keys and other settings.

```mermaid
graph TD
    subgraph "Configuration"
        EC["example_config.toml"] --> |"Copy & Edit"| PT["private.toml"]
        PT --> |"API Keys & Settings"| CL["CodeLinker"]
        PT --> |"Default Model"| PA["ProactiveAgent"]
    end
    
    subgraph "Deployment"
        AW["ActivityWatcher"] --> |"Install"| PC["PC Environment"]
        BE["Browser Extension"] --> AW
        VSE["VSCode Extension"] --> AW
        PA --> |"Monitor"| AW
    end
    
    subgraph "Runtime"
        PA --> |"Execute"| TS["Tool Server"]
        TS --> |"search"| WB["Web Browser"]
        TS --> |"read"| FS["File System"]
        TS --> |"Notification"| TN["Toast Notification"]
    end
```

The configuration and deployment diagram shows:
1. The system is configured through the `private.toml` file
2. ActivityWatcher must be installed with browser and VSCode extensions
3. At runtime, the ProactiveAgent uses various tools to perform actions and present notifications to the user

Sources: [README.md:96-105](), [README.md:82-91]()

## Training and Evaluation

The ProactiveAgent system includes components for training and evaluating the agent's performance:

```mermaid
graph TD
    subgraph "Data Generation"
        ES["EnvironmentSensing"] --> |"Raw Data"| AP["Annotation Platform"]
        AP --> |"Annotated Data"| TRD["Training Data"]
        AP --> |"Test Data"| PB["ProactiveBench"]
    end
    
    subgraph "Training"
        TRD --> RMT["RewardModel Training"]
        RMT --> RM["RewardModel"]
        TRD --> GYM["EnvironmentGym"]
        GYM --> |"Simulated Environments"| PAT["ProactiveAgent Training"]
        PAT --> PA["ProactiveAgent"]
    end
    
    subgraph "Evaluation"
        PB --> |"Test Cases"| RME["RewardModel Evaluation"]
        PA --> |"Responses"| RME
        RM --> |"Scoring"| RME
        RME --> |"Metrics"| EVAL["Performance Metrics"]
    end
```

The training and evaluation pipeline illustrates:
1. Data collection and annotation process
2. Training of the RewardModel and ProactiveAgent
3. Evaluation of the agent's performance using the ProactiveBench test set

Sources: [README.md:124-147](), [README.md:62-65]()

## Evaluation Metrics

The ProactiveAgent system uses several metrics to evaluate performance:

| Metric | Description |
|--------|-------------|
| Missed-Needed (MN) | Scenarios where user needs help but agent does not provide it |
| Non-Response (NR) | Scenarios where user does not need help and agent does not provide it |
| Correct-Detection (CD) | Scenarios where user needs help and agent provides it |
| False-Alarm (FA) | Scenarios where user does not need help but agent provides it |
| Accuracy | Overall correctness of agent decisions |
| Precision | Proportion of true positives among all positive predictions |
| Recall | Proportion of true positives identified among all actual positives |
| F1-Score | Harmonic mean of precision and recall |

The current RewardModel achieves an F1 score of 0.918 on the test set, demonstrating high agreement with human annotators.

Sources: [README.md:127-147]()

## Dataset

The ProactiveAgent system is trained and evaluated on a dataset consisting of various scenarios in coding, writing, and daily life domains:

| Domain | Instances | Events |
|--------|-----------|--------|
| Coding | 46 | 2275 |
| Writing | 46 | 2354 |
| Daily Life | 44 | 2161 |
| **Total** | **136** | **6790** |

The dataset is collected using ActivityWatcher to track user activities across different scenarios, and is annotated to create training and evaluation data.

Sources: [README.md:58-61](), [README.md:62-65]()

## Conclusion

The ProactiveAgent system represents an innovative approach to proactive assistance, leveraging environment sensing, machine learning, and user feedback to provide contextual suggestions without explicit user requests. The system's modular architecture allows for continuous improvement and extension to new domains and use cases.

For more detailed information about specific components, please refer to the following pages:
- [Proactive Agent](#3.1)
- [Environment Sensing](#3.2)
- [Action Executor](#3.3)
- [Reward Model](#4.2)

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dataset/agent_data/README.md](dataset/agent_data/README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed instructions for installing the ProactiveAgent system and its dependencies. ProactiveAgent is a system that anticipates user needs and proactively offers assistance without explicit requests.

For information about configuring the system after installation, see [Configuration](#2.2).

## System Requirements

The ProactiveAgent system requires:
- Python 3.10
- Windows or macOS operating system
- Internet connection for API access
- Sufficient disk space for dependencies

## Installation Process Overview

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Set up Python Environment"]
    B --> C["Install Python Dependencies"]
    C --> D["Install Activity Watcher"]
    D --> E["Install Browser Extension"]
    E --> F["Install VS Code Extension (Optional)"]
    F --> G["Configure System"]
    G --> H["Verify Installation"]
```

Sources: [README.md:68-92]()

## Step 1: Clone the Repository

Clone the ProactiveAgent repository from GitHub and navigate to the project directory:

```bash
git clone git@github.com:thunlp/ProactiveAgent
cd ProactiveAgent
```

Sources: [README.md:70-73]()

## Step 2: Set Up Python Environment

Create a dedicated conda environment for ProactiveAgent:

```bash
conda create -n activeagent python=3.10
conda activate activeagent
```

Sources: [README.md:76-78]()

## Step 3: Install Python Dependencies

Install all required Python packages:

```bash
pip install -r requirements.txt
```

The system depends on several Python packages which can be categorized as follows:

| Category | Packages |
|----------|----------|
| Core Dependencies | tqdm, uuid, fire, guid, pandas, openai, pyyaml, tiktoken, tenacity, colorlog |
| User Interface | gradio, windows-toasts (Windows), macos_notifications (macOS) |
| Environment Monitoring | pynput, psutil, watchdog, aw_client |
| File Handling | docx, pyPDF2, jsonlines, pyperclip |
| Service & API | fastapi, uvicorn, codelinker |
| System Automation | pywinauto |

Sources: [requirements.txt:1-26]()

## Step 4: Install Activity Watcher

Activity Watcher is a crucial component that enables the ProactiveAgent to monitor user activities and environment. 

### 4.1 Main Application

Download and install the main Activity Watcher application from the [official website](https://activitywatch.net/downloads/) for your operating system.

### 4.2 Browser Extension

The browser extension enables monitoring of web activity:

1. Locate the extension file at `./agent/resource/aw-watcher-web.zip`
2. Download and unzip this file
3. For Microsoft Edge:
   - Navigate to `edge://extensions/`
   - Enable developer mode
   - Click "Load unpacked" to load the unzipped extension
4. For Google Chrome:
   - Navigate to `chrome://extensions/`
   - Enable developer mode
   - Click "Load unpacked" to load the unzipped extension

Note: The extension has not been tested with Safari.

### 4.3 VS Code Extension (Optional)

For monitoring activity in VS Code:
- Search for "aw-watcher-vscode" in the VS Code marketplace and install
- Or download directly from the [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=activitywatch.aw-watcher-vscode)

Sources: [README.md:82-89]()

## Step 5: Verify Activity Watcher Installation

To confirm that Activity Watcher is correctly installed and functioning:

1. Open your web browser
2. Navigate to `http://localhost:5600/#/timeline`
3. Verify that four traces are displayed: `afk`, `vscode`, `window`, and `web`

If all four traces are visible, Activity Watcher is properly installed and running.

Sources: [README.md:91-92]()

## Step 6: System Configuration

After installation, you need to configure the system:

1. Create a configuration file by copying the example:
   ```bash
   cp example_config.toml private.toml
   ```

2. Edit `private.toml` to update:
   - `default_completions_model`: Specify the LLM to use
   - `api_key`: Your API key for accessing the LLM
   - `base_url`: The API endpoint URL

For detailed configuration instructions, see [Configuration](#2.2).

Sources: [README.md:96-103]()

## Installation Architecture Diagram

The following diagram shows the components that need to be installed and their relationships:

```mermaid
graph TD
    subgraph "User Environment"
        PA["ProactiveAgent Core"]
        ES["Environment Sensing"]
        AW["ActivityWatcher"]
        BE["aw-watcher-web"]
        VSE["aw-watcher-vscode"]
        Config["private.toml"]
        CL["CodeLinker"]
    end
    
    subgraph "External Services"
        LLMAPI["LLM API Service"]
    end
    
    PA --> ES
    ES --> AW
    AW --> BE
    AW --> VSE
    PA --> Config
    Config --> CL
    CL --> LLMAPI
```

Sources: [README.md:68-103](), [requirements.txt:23]()

## Platform-Specific Considerations

### Windows

On Windows systems:
- The `windows-toasts` package is automatically installed for displaying notifications
- Notifications appear as Windows Toast notifications

Sources: [requirements.txt:25]()

### macOS

On macOS systems:
- The `macos_notifications` package is automatically installed for displaying notifications
- Notifications appear as macOS native notifications

Sources: [requirements.txt:26]()

## Troubleshooting

### Common Installation Issues

1. **Python Version Mismatch**: Ensure you're using Python 3.10 as specified. Other versions may cause compatibility issues.

2. **Activity Watcher Not Running**: If you don't see the expected traces in the Activity Watcher dashboard:
   - Check if the Activity Watcher service is running
   - Restart the service if necessary
   - Verify that browser extensions are properly installed

3. **Missing Dependencies**: If you encounter errors about missing packages, try reinstalling dependencies:
   ```bash
   pip install -r requirements.txt --force-reinstall
   ```

4. **Configuration Issues**: Ensure that `private.toml` is properly set up with valid API credentials and model settings.

## Next Steps

After successful installation:

1. Configure your system by following the [Configuration](#2.2) guide
2. Run the Proactive Agent by following the instructions in `./agent/README.md`
3. Connect the Reward Model to improve the agent's performance

Sources: [README.md:106-107]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/README.md](agent/README.md)
- [example_config.toml](example_config.toml)

</details>



This page explains how to configure the ProactiveAgent system using configuration files. Configuration is essential for connecting the agent to language models and controlling its behavior during runtime.

For installation instructions, see [Installation](#2.1).

## Configuration Overview

The ProactiveAgent system uses a TOML configuration file to store settings for API access, model selection, and system behavior. A template configuration file (`example_config.toml`) is provided, which users must copy to `private.toml` and customize with their own API keys and settings.

```mermaid
graph TD
    subgraph "Configuration System"
        EC["example_config.toml"] -->|"Copy & Edit"| PT["private.toml"]
        PT -->|"Loaded by"| PA["ProactiveAgent"]
    end
    
    subgraph "Key Configuration Sections"
        PT --> ApiKeys["API Keys"]
        PT --> Request["Request Settings"]
        PT --> MultiModal["Multimodal Settings"]
    end
    
    ApiKeys --> ActiveAgent["activeagent configuration"]
    Request --> DefaultModel["default_completions_model"]
```

Sources: [README.md:97-101](), [agent/README.md:33-36]()

## Setting Up Configuration

To configure the ProactiveAgent:

1. Copy the example configuration file to create your private configuration:
   ```bash
   cp example_config.toml private.toml
   ```

2. Edit `private.toml` to include your API keys and preferred settings:
   - Set API keys for language models
   - Configure the default model
   - Adjust request settings as needed

3. Ensure the `activeagent` API key is properly configured - this is required for the agent to function.

Sources: [README.md:97-101](), [agent/README.md:33-36]()

## Configuration File Structure

The configuration file contains several key sections:

### Global Settings

```toml
max_retry_times = 1
```

This setting controls how many times the system will retry an API call if it fails.

### API Keys Section

The `api_keys` section defines connections to different language models:

```toml
[api_keys]
[[api_keys.gpt-4o]]
api_key = "sk-1234"
base_url = "https://example.com/v1/"
model = "gpt-4o"

[[api_keys.activeagent]]
api_key = "sk-"
model = "gpt-4o"
```

Each model configuration includes:
- `api_key`: Authentication key for the service
- `base_url`: Endpoint URL for API requests
- `model`: The model name to use in API calls

The `activeagent` configuration is particularly important and must be properly set up for the agent to function.

Sources: [example_config.toml:4-26]()

### Request Settings

```toml
[request]
default_completions_model = "gpt-4o"
save_completions = true
use_cache = false
```

These settings control:
- `default_completions_model`: The model alias to use by default (recommended to set to "activeagent")
- `save_completions`: Whether to store API responses in the `.completions/` directory
- `use_cache`: Whether to use cached responses for identical inputs

Sources: [example_config.toml:27-32]()

### Multimodal Settings

```toml
[multimodal.image]
default_model = "gpt-4o"
```

This section configures which model is used for image processing.

Sources: [example_config.toml:34-36]()

## Configuration Integration with System Components

The configuration file connects and controls various components of the ProactiveAgent system:

```mermaid
graph TD
    subgraph "Configuration"
        PT["private.toml"]
        KEYS["API Keys"]
        DMODEL["Default Model"]
        SETTINGS["Request Settings"]
    end
    
    subgraph "Core Components"
        PA["ProactiveAgent"]
        CL["CodeLinker"]
        LLM["LLM API Service"]
        RM["Reward Model"]
        AT["Action Trigger"]
    end
    
    PT --> KEYS
    PT --> DMODEL
    PT --> SETTINGS
    
    KEYS --> CL
    DMODEL --> PA
    SETTINGS --> PA
    
    PA --> CL
    CL --> LLM
    LLM --> PA
    PA --> RM
    RM --> PA
    PA --> AT
```

Sources: [README.md:92-105](), [agent/README.md:28-50]()

## Required API Keys

The ProactiveAgent requires proper configuration of the `activeagent` API key to function correctly. This is explicitly mentioned in the documentation:

> "To directly run the model, you should configurate an api_key named activeagent, which will be directly used for calling API."

It is also recommended to set the `default_completion_model` to `activeagent` to avoid potential KeyErrors.

Sources: [agent/README.md:34-36]()

## Running with Configuration

After configuring `private.toml`, you can run the Proactive Agent with:

```bash
python ragent.py --platform PC [--chromes <chrome names> --interval <seconds>]
```

The agent will read your configuration from `private.toml` and use the specified API keys and settings.

Additional command-line parameters:
- `--platform`: The platform you're running on (currently only "PC" is supported)
- `--chromes`: Chrome application names to watch (comma-separated)
- `--interval`: How often the agent attempts to make offers (in seconds, default: 15)
- `--port`: ActivityWatcher port (default: 5600)

Sources: [agent/README.md:38-50]()

## Configuration Troubleshooting

Common configuration issues include:

1. **Missing API Key**: Ensure you've properly configured the `activeagent` API key
2. **KeyError**: Verify that your `default_completions_model` is set to an existing model alias
3. **API Connection Issues**: Check that your `base_url` is correct for your API provider
4. **Configuration Not Found**: Confirm that `private.toml` is in the project root directory

If the agent runs successfully, you should see a configuration information message and "Demo running Started" in the terminal.

Sources: [agent/README.md:50-51]()

## Example Complete Configuration

Here's an example of a minimal working configuration:

```toml
max_retry_times = 1

[api_keys]
[[api_keys.gpt-4o]]
api_key = "sk-your-api-key"
base_url = "https://api.openai.com/v1/"
model = "gpt-4o"

[[api_keys.activeagent]]
api_key = "sk-your-api-key"
model = "gpt-4o"

[request]
default_completions_model = "activeagent"
save_completions = true
use_cache = false

[multimodal.image]
default_model = "gpt-4o"
```

Sources: [example_config.toml:1-36]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/README.md](agent/README.md)
- [agent/README_zh.md](agent/README_zh.md)

</details>



This page provides an overview of the main components that make up the ProactiveAgent system, explaining their purposes, implementations, and how they interact with each other. For detailed instructions on installing and configuring the system, see [Getting Started](#2). For in-depth explanations of specific components, see their dedicated pages: [Proactive Agent](#3.1), [Environment Sensing](#3.2), [Action Executor](#3.3), and [User Interaction](#3.4).

## Component Overview

The ProactiveAgent system consists of four core components that work together to monitor user activities, identify potential assistance opportunities, and provide proactive suggestions.

```mermaid
graph TD
    subgraph "Core Components"
        PA["ProactiveAgent\n(agent/ragent.py)"] --> RM["RewardModel\n(eval/reward.py)"]
        PA --> ES["EnvironmentSensing\n(agent/ActionListener.py)"]
        ES --> AW["ActivityWatcher\n(monitors user activities)"]
        PA --> AT["ActionTrigger/Executor\n(agent/toast.py)"]
    end
    
    subgraph "Data Sources"
        KM["Keyboard/Mouse Events\n(pynput)"] --> ES
        CB["Chrome Browser\n(aw-watcher-web)"] --> ES
        VS["VSCode\n(aw-watcher-vscode)"] --> ES
        WB["Window Bucket\n(monitors app focus)"] --> ES
        AF["AFK Bucket\n(monitors user presence)"] --> ES
    end
    
    subgraph "User Interaction"
        AT --> TN["Toast Notifications"]
        TN --> User["User"]
        User --> KM
    end
    
    PA --- CF["Configuration\n(private.toml)"]
```

Sources: [agent/README.md:7-27](agent/README.md), [README.md:33-47]()

The diagram above shows the four main components of the ProactiveAgent system and their relationships:

1. **ProactiveAgent**: The central component that analyzes user context and determines when to offer assistance
2. **Environment Sensing**: Monitors user activities through ActivityWatcher and various data sources
3. **Reward Model**: Evaluates proposed actions to determine if they would be helpful to the user
4. **Action Executor**: Implements the execution of approved actions, primarily through toast notifications

## Environment Sensing

The Environment Sensing component is responsible for collecting and processing data about user activities and the environment. It relies heavily on ActivityWatcher, which integrates with various applications to gather relevant information.

```mermaid
graph TD
    subgraph "ActivityWatcher"
        AW["ActivityWatcher\n(Main App)"] --- WB["aw-watcher-windows\n(Window Bucket)"]
        AW --- AF["aw-watcher-afk\n(AFK Bucket)"]
        AW --- WE["aw-watcher-web\n(Web Bucket)"]
        AW --- VS["aw-watcher-vscode\n(VSCode Bucket)"]
    end
    
    subgraph "ActionListener Implementation"
        AL["ActionListener\n(agent/ActionListener.py)"]
        WB --> AL
        AF --> AL
        WE --> AL
        VS --> AL
        
        KM["Keyboard/Mouse Events\n(pynput)"] --> AL
        
        AL --> FD["Filter Data\n(Focus on Chrome/VSCode)"]
        FD --> AG["Aggregate Events"]
        AG --> CT["Create Context"]
    end
    
    CT --> PA["ProactiveAgent"]
```

Sources: [agent/README.md:11-26](), [README.md:83-91]()

The Environment Sensing component collects data from four main sources:

1. **Keyboard and Mouse Events**: Captured using the `pynput` library to track user inputs
2. **Browser Activities**: Collected through a Chrome extension that monitors tabs, HTML content, and browsing activity
3. **VSCode Activities**: Collected through a VSCode extension that tracks workspace information, coding language, and current files
4. **Window Focus**: Tracks which application the user is actively using
5. **User Presence**: Detects if the user is actively using the computer or is away from keyboard (AFK)

The data is processed by the `ActionListener` class, which filters out periods when the user is not focusing on Chrome or VSCode and aggregates the necessary information to provide context to the Proactive Agent.

## Proactive Agent

The Proactive Agent is the central component that determines when and how to assist the user. It receives context from the Environment Sensing component and uses it to decide when to offer help.

```mermaid
sequenceDiagram
    participant ES as "EnvironmentSensing\n(ActionListener)"
    participant PA as "ProactiveAgent\n(ragent.py)"
    participant RM as "RewardModel\n(reward.py)"
    participant AT as "ActionTrigger\n(toast.py)"
    
    ES->>PA: Provide context (user activities)
    PA->>PA: Analyze context
    PA->>RM: Propose action
    RM->>PA: Evaluate action (accept/reject)
    
    alt Action Approved
        PA->>AT: Execute action
        AT->>User: Display toast notification
        
        alt User Accepts
            User->>AT: Click toast content
            AT->>PA: Execute action
            PA->>User: Perform task
        else User Rejects
            User->>AT: Click dismiss button
            AT->>PA: Log rejection
        else User Ignores
            AT->>PA: Timeout notification
        end
    end
```

Sources: [agent/README.md:28-52](), [README.md:31-42](), [README.md:116-121]()

The Proactive Agent operates on a cycle determined by the `--interval` parameter (default 15 seconds), during which it:

1. Receives context from the Environment Sensing component
2. Analyzes the context to identify potential assistance opportunities
3. Proposes actions to the Reward Model for evaluation
4. Executes approved actions through the Action Trigger/Executor
5. Processes user feedback to improve future suggestions

## Action Executor

The Action Executor implements the execution of actions approved by the Proactive Agent and Reward Model. In the current implementation, this primarily involves displaying toast notifications to the user.

```mermaid
graph TD
    subgraph "ActionExecutor"
        AT["ActionTrigger\n(agent/toast.py)"]
        AT --> TN["Toast Notifications"]
        TN --> TL["Toast Library\n(plyer/win-toast)"]
        
        TN --> ACC["Accept"]
        TN --> REJ["Reject"]
        TN --> IGN["Ignore"]
        
        ACC --> EX["Execute Action"]
        REJ --> LG["Log Rejection"]
        IGN --> TI["Timeout"]
        
        EX --> FB["Process Feedback"]
        LG --> FB
        TI --> FB
    end
    
    FB --> PA["ProactiveAgent"]
```

Sources: [README.md:116-121]()

The Action Executor provides three options for user interaction:

1. **Accept**: User clicks on the toast body (Windows) or button (MacOS) to accept the proposal
2. **Reject**: User clicks on the dismiss button to reject the proposal
3. **Ignore**: User does nothing, and the toast disappears after a timeout

The feedback from these interactions is used to improve future suggestions by the Proactive Agent.

## Reward Model

The Reward Model evaluates proposed actions to determine if they would be helpful to the user in the current context. It acts as a filter to prevent unhelpful or inappropriate suggestions.

```mermaid
graph TD
    subgraph "RewardModel"
        RM["RewardModel\n(eval/reward.py)"]
        
        PA["ProactiveAgent"] --> |"Proposed Action"| RM
        CT["Context\n(from EnvironmentSensing)"] --> RM
        
        RM --> EV["Evaluate Action"]
        EV --> |"Score"| TH["Threshold Check"]
        
        TH --> |"Accept"| AP["Approve Action"]
        TH --> |"Reject"| RJ["Reject Action"]
        
        AP --> AT["ActionTrigger"]
        RJ --> PA
    end
```

Sources: [README.md:127-148]()

The Reward Model serves several important functions:

1. **Quality Control**: Ensures that suggestions are relevant and helpful
2. **False Alarm Reduction**: Prevents excessive or inappropriate notifications
3. **Feedback Integration**: Learns from user interactions to improve future evaluations

The model has been trained on annotated data and achieves a 0.918 F1 score on the test set, indicating high agreement with human judgments about when assistance is needed.

## Configuration System

The Configuration System allows users to customize the behavior of the ProactiveAgent system through a configuration file.

```mermaid
graph TD
    subgraph "Configuration"
        EC["example_config.toml"] --> |"Copy & Edit"| PT["private.toml"]
        
        PT --> |"API Keys"| LLM["LLM Configuration"]
        PT --> |"Settings"| AW["ActivityWatcher Settings"]
        PT --> |"Model"| DM["Default Model"]
        
        LLM --> PA["ProactiveAgent"]
        AW --> ES["EnvironmentSensing"]
        DM --> PA
    end
```

Sources: [agent/README.md:31-37](), [README.md:96-104]()

The configuration system involves:

1. Copying the template file `example_config.toml` to `private.toml`
2. Editing the configuration to include API keys for LLM services
3. Setting the `default_completion_model` to the desired model (recommended: `activeagent`)
4. Configuring ActivityWatcher settings

## Data Flow

The following diagram illustrates how data flows through the ProactiveAgent system:

```mermaid
flowchart LR
    subgraph "Data Collection"
        KE["Keyboard Events\n(pynput)"] --> ES["EnvironmentSensing\n(ActionListener)"]
        ME["Mouse Events\n(pynput)"] --> ES
        CB["Chrome Activity\n(aw-watcher-web)"] --> ES
        VS["VSCode Activity\n(aw-watcher-vscode)"] --> ES
        AK["AFK Status\n(aw-watcher-afk)"] --> ES
        WF["Window Focus\n(aw-watcher-windows)"] --> ES
    end
    
    subgraph "Processing"
        ES --> |"Context"| PA["ProactiveAgent\n(ragent.py)"]
        PA --> |"Proposed Action"| RM["RewardModel\n(reward.py)"]
        RM --> |"Evaluation"| PA
    end
    
    subgraph "Execution"
        PA --> |"Approved Action"| EX["Executor\n(toast.py)"]
        EX --> |"Toast Notification"| UI["User Interface"]
        UI --> |"User Feedback"| PA
    end
```

Sources: [agent/README.md:11-26](), [README.md:116-121]()

The data flow in the ProactiveAgent system can be summarized as follows:

1. Various data sources provide information about user activities and environment
2. The Environment Sensing component processes this data to create context
3. The Proactive Agent analyzes the context and proposes actions
4. The Reward Model evaluates the proposed actions
5. Approved actions are executed through the Action Executor
6. User feedback is collected and used to improve future suggestions

---

# Page: Proactive Agent

# Proactive Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/README.md](agent/README.md)
- [agent/README_zh.md](agent/README_zh.md)
- [agent/agentmodule.py](agent/agentmodule.py)

</details>



## Introduction

The Proactive Agent is the central intelligence component of the ProactiveAgent system. Unlike traditional reactive assistants that respond only to direct queries, the Proactive Agent continuously monitors user activities and environmental context to anticipate user needs and provide timely assistance. It analyzes patterns in user behavior, identifies potential help opportunities, and presents contextually relevant suggestions through toast notifications.

For information about how the agent interacts with the environment sensing mechanisms, see [Environment Sensing](#3.2), and for details on how actions are executed, see [Action Executor](#3.3).

Sources: [agent/README.md:5-9](), [agent/README.md:11-26]()

## Architecture Overview

The Proactive Agent consists of three core components working together to monitor, analyze, and assist users:

```mermaid
graph TD
    subgraph "Core Components"
        AC["AgentCore"] --> |"Makes decisions"|CL["CodeLinker"]
        CL --> |"LLM API calls"|AC
    end
    
    subgraph "Input Processing"
        AL["ActionListener"] --> |"Raw Events"|EP["Event Processing"]
        EP --> |"Filtered Events"|AC
    end
    
    subgraph "Output Execution"
        AC --> |"Action Proposals"|EX["Executor"]
        EX --> |"Displays"|TN["Toast Notifications"]
        TN --> |"User Interaction"|EX
        EX --> |"Tool Execution"|TS["Tool Server"]
    end
    
    AL --> |"Keyboard Events"|EP
    AL --> |"Mouse Events"|EP
    AL --> |"Browser Data"|EP
    AL --> |"VSCode Data"|EP
    AL --> |"File Events"|EP
```

1. **AgentCore**: The decision-making brain that maintains context, analyzes events, and determines when and how to assist.
2. **ActionListener**: Captures and processes user actions and environmental data from multiple sources.
3. **Executor**: Presents assistance to users through toast notifications and executes chosen actions.

Sources: [agent/agentmodule.py:63-170](), [agent/agentmodule.py:243-754](), [agent/agentmodule.py:755-927]()

## AgentCore Implementation

The `AgentCore` class is the central intelligence component responsible for decision-making and maintaining context history.

### Context Management

```mermaid
flowchart LR
    NE["New Event"] --> |"add_new_event"| CTX["Context Array"]
    CTX --> |"reflect"| PROP["Action Proposal"]
    PROP --> |"update_response"| CTX
    USR["User Feedback"] --> |"update_feedback"| CTX
```

The AgentCore maintains a `contexts` array of event-response pairs with this structure:

```
contexts = [
    {
        "event": "User action data",
        "response": "Agent's response",
        "user_feedback": "Accept/Reject feedback"
    },
    ...
]
```

### Key Methods

| Method | Description | Code Reference |
|--------|-------------|----------------|
| `add_new_event(event)` | Adds a new user event to the context history | [agent/agentmodule.py:72-78]() |
| `update_response(response)` | Updates the agent's response to the latest event | [agent/agentmodule.py:80-86]() |
| `update_feedback(feedback)` | Records user feedback for learning | [agent/agentmodule.py:88-94]() |
| `reflect(operations, screen_shot, remain_content)` | Core method that analyzes context and generates responses | [agent/agentmodule.py:96-156]() |
| `generate_response(prompt)` | Uses LLM to generate specific responses | [agent/agentmodule.py:158-166]() |
| `summary_context()` | Placeholder for context summarization for long-term memory | [agent/agentmodule.py:168-170]() |

The `reflect` method is particularly important as it:
1. Formats the context history into an LLM-compatible dialogue
2. Includes user feedback from previous interactions
3. Makes API calls to the language model through CodeLinker
4. Returns structured action proposals

Sources: [agent/agentmodule.py:63-170]()

## Data Flow and Decision Making

The Proactive Agent's operation follows this sequence diagram:

```mermaid
sequenceDiagram
    participant User
    participant AL as ActionListener
    participant AC as AgentCore
    participant LLM as LLM Service
    participant EX as Executor
    participant TN as Toast Notification
    
    User->>AL: User activity
    AL->>AL: Process raw events
    AL->>AC: send_data()
    
    AC->>AC: add_new_event()
    AC->>LLM: reflect() via CodeLinker
    LLM->>AC: Action proposal
    AC->>AC: update_response()
    
    AC->>EX: Proposed action
    EX->>TN: Display toast
    
    alt User accepts
        User->>TN: Click to accept
        TN->>EX: activated_callback()
        EX->>EX: Execute tool
        EX->>User: Show result
        EX->>AC: update_feedback("accepted")
    else User dismisses
        User->>TN: Dismiss
        TN->>EX: dismiss_callback()
        EX->>AC: update_feedback("dismissed")
    end
```

This workflow shows how the agent continuously monitors user activity, makes decisions based on context, and adapts based on user feedback.

Sources: [agent/agentmodule.py:96-156](), [agent/agentmodule.py:755-927]()

## Event Collection

The `ActionListener` class captures events from multiple sources and processes them into a coherent format for the agent:

### Event Sources

1. **Keyboard Events**: Captured using `pynput.keyboard`
   - Key press events: [agent/agentmodule.py:671-720]()
   - Key release events: [agent/agentmodule.py:721-754]()

2. **Mouse Events**: Captured using `pynput.mouse`
   - Click events: [agent/agentmodule.py:560-613]()
   - Move events: [agent/agentmodule.py:521-559]()
   - Scroll events: [agent/agentmodule.py:616-669]()

3. **Application Data**: Retrieved via ActivityWatcher
   - Chrome/browser data
   - VSCode workspace information
   - Window focus information
   - AFK (away from keyboard) status

4. **File System Events**: Monitored via `watchdog.observer`
   - File creation events: [agent/agentmodule.py:284-308]()

### Event Processing

Events are processed into a structured format:

```
{
    "timestamp": timestamp,
    "duration": interval_seconds,
    "user_input": text_content,
    "hot-keys": [{...}],
    "status": afk_status,
    "apps": running_apps,
    "info": {
        "vscode": vscode_events,
        "chromes": chrome_events,
        "files": file_events
    }
}
```

Sources: [agent/agentmodule.py:243-754](), [agent/README.md:11-26]()

## Action Execution

The `Executor` class handles presenting assistance to users and executing chosen actions:

```mermaid
flowchart TB
    AC["AgentCore"] --> |"Action proposal"|EX["Executor"]
    EX --> |"Create notification"|TN["Toast Notification"]
    
    TN --> |"User accepts"|AC1["activated_callback()"]
    TN --> |"User dismisses"|AC2["dismiss_callback()"]
    
    AC1 --> FC["Function Call Parser"]
    FC --> |"search"|S["Search Tool"]
    FC --> |"chat"|C["Chat Tool"]
    FC --> |"read"|R["Read Tool"]
```

### Supported Tools

| Tool | Description | Implementation |
|------|-------------|----------------|
| `search` | Web search for information | [agent/agentmodule.py:802-805]() |
| `chat` | Interaction with LLM for assistance | [agent/agentmodule.py:807-819]() |
| `read` | Reading and analyzing file contents | [agent/agentmodule.py:822-836]() |

### Platform-Specific Notifications

The Executor creates platform-specific toast notifications:
- **Windows**: Uses `windows_toasts` library [agent/agentmodule.py:781-860]()
- **macOS**: Uses `mac_notifications` library [agent/agentmodule.py:865-927]()

Sources: [agent/agentmodule.py:755-927]()

## Configuration and Integration

The Proactive Agent is configured through a TOML file (typically `private.toml`):

```mermaid
flowchart LR
    CT["TOML Config File"] --> |"Load"|CL["CodeLinker Config"]
    CL --> |"Configure"|AC["AgentCore"]
    CL --> |"Configure"|EX["Executor"]
```

### Configuration Elements

- LLM API keys and endpoints
- Default models for agent operation
- Request settings and parameters
- ActivityWatcher connection settings

The agent integrates with external services through:
1. **CodeLinker**: For making API calls to LLM services [agent/agentmodule.py:25-44]()
2. **ActivityWatchClient**: For accessing user activity data
3. **Tool Server**: For executing actions (search, chat, read) running on port 8000

Sources: [agent/agentmodule.py:25-44](), [agent/README.md:30-52]()

## Running the Proactive Agent

To run the Proactive Agent:

1. Install dependencies including ActivityWatcher extensions
2. Configure settings in `private.toml` (copied from `example_config.toml`)
3. Run the agent with:
   ```bash
   python ragent.py --platform PC [--chromes <chrome_names> --interval <seconds>]
   ```

Key parameters:
- `--platform`: Target platform (PC supported, Mobile pending)
- `--chromes`: Chrome browser names in ActivityWatcher
- `--interval`: How often the agent checks for assistance opportunities (in seconds)
- `--port`: ActivityWatcher port (default: 5600)

Sources: [agent/README.md:28-52]()

---

# Page: Environment Sensing

# Environment Sensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/README.md](agent/README.md)
- [agent/README_ja.md](agent/README_ja.md)
- [agent/README_zh.md](agent/README_zh.md)

</details>



Environment Sensing is the component of the ProactiveAgent system responsible for monitoring user activities and environmental context to provide situational awareness to the Proactive Agent. This component serves as the "eyes and ears" of the system, continuously collecting and processing data about user actions and their digital environment.

## Purpose and Scope

The Environment Sensing component:
- Monitors user activities through keyboard and mouse events
- Tracks application usage, particularly focusing on browsers and VSCode
- Collects contextual information from the user's environment
- Processes and filters this information to provide relevant context to the Proactive Agent
- Enables the system to make informed decisions about when and how to proactively assist users

For information about how the Proactive Agent uses this contextual information, see [Proactive Agent](#3.1). For details on how actions are executed, see [Action Executor](#3.3).

## System Architecture

The Environment Sensing component is built around ActivityWatcher, which serves as the primary data collection framework. It integrates with various data sources and processes the collected information before passing it to the Proactive Agent.

```mermaid
graph TD
    subgraph "User Activities"
        K["Keyboard Events"] --> AL["ActionListener"]
        M["Mouse Events"] --> AL
        AF["AFK Status"] --> AW
        WI["Window Focus"] --> AW
    end
    
    subgraph "Environment Context"
        VC["VSCode Activities"] --> AW["ActivityWatcher"]
        BR["Browser Activities"] --> AW
    end
    
    subgraph "Environment Sensing"
        AL --> ES["Environment Sensing"]
        AW --> ES
        ES --> |"Aggregated Context"| PA["Proactive Agent"]
    end
    
    style User fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Environment fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ES fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Diagram: Environment Sensing Architecture**

Sources: [agent/README.md:11-26]()

## Data Collection Methods

Environment Sensing collects data from multiple sources to build a comprehensive understanding of the user's activities and environment.

### Keyboard and Mouse Monitoring

The system uses the `pynput` library to capture keyboard and mouse events through the `ActionListener` component:

- **Keyboard events**: Key presses, releases, and typing patterns
- **Mouse events**: Movements, clicks, and scrolling behavior

The collected data provides insights into user actions and is used to determine when the user might benefit from proactive assistance.

Sources: [agent/README.md:15](), [agent/README.md:19]()

### Application Monitoring

#### Browser Activity Tracking

Through Chrome extensions, the system collects:
- Number of open tabs
- Raw HTML content of viewed pages
- Current focus and browsing patterns

#### VSCode Activity Tracking

Through VSCode extensions, the system gathers:
- Current project name
- Programming language being used
- Current file name
- Workspace structure and content

Sources: [agent/README.md:16-17](), [agent/README.md:24]()

## Data Processing Pipeline

The following diagram illustrates how data flows through the Environment Sensing component:

```mermaid
flowchart TD
    subgraph "Data Collection"
        KM["Keyboard & Mouse\n(pynput)"]
        BE["Browser Extensions"]
        VE["VSCode Extensions"]
    end
    
    subgraph "ActivityWatcher Buckets"
        KM --> AL["ActionListener"]
        BE --> |"Raw Data"| WB["Web Bucket"]
        VE --> |"Raw Data"| VB["VSCode Bucket"]
        
        AF["AFK Bucket"]
        WI["Window Bucket"]
    end
    
    subgraph "Data Processing"
        AL --> |"User Actions"| ES["Environment Sensing"]
        AF --> |"Activity Status"| ES
        WI --> |"Focus Information"| ES
        WB --> |"Web Context"| ES
        VB --> |"Code Context"| ES
        
        ES --> |"Filter\nNon-relevant\nPeriods"| FD["Filtered Data"]
        FD --> |"Extract\nRecent Valid\nContext"| AC["Aggregated Context"]
    end
    
    AC --> PA["Proactive Agent"]
```

**Diagram: Environment Sensing Data Processing Pipeline**

Sources: [agent/README.md:19-26]()

## ActivityWatcher Buckets

The Environment Sensing component utilizes four primary "buckets" from ActivityWatcher to organize and process different types of data:

| Bucket Name | Purpose | Data Collected |
|-------------|---------|----------------|
| `afk` | Determine user activity status | Whether user is busy or idle |
| `window` | Track application focus | Currently focused application |
| `vscode` | Gather code editor context | Project, language, file information |
| `web` | Gather browser context | Tabs, HTML content, web activities |

Sources: [agent/README.md:22-24]()

### Data Filtering and Aggregation

For each monitoring period, the `ActionListener` component:

1. Retrieves information from all four buckets
2. Filters out time periods when the user is not focusing on Chrome or VSCode 
3. Selects the necessary information from the most recent valid moment
4. Passes this aggregated event to the Proactive Agent

The filtering process ensures that the system only attempts to provide assistance when the user is engaged with supported applications (primarily browsers and VSCode).

Sources: [agent/README.md:26]()

## Configuration and Customization

The Environment Sensing component can be customized through command-line arguments when running the system:

- `--platform`: Specifies the platform to run (currently supports `PC`)
- `--apps`: Specifies the browser names to monitor
- `--interval`: Defines how often the agent checks for new context (in seconds, default: 15)
- `--port`: Specifies the ActivityWatcher port (default: 5600)

Example command:
```bash
python ragent.py --platform PC --chromes explorer.exe,msedge.exe --interval 10
```

Sources: [agent/README.md:38-46]()

## Integration with Proactive Agent

The Environment Sensing component provides the Proactive Agent with contextual information that allows it to:

1. Understand what the user is currently doing
2. Determine if assistance would be beneficial
3. Generate appropriate suggestions based on the context
4. Decide on the timing and format of assistance

This integration creates a system that is aware of user needs and can proactively offer relevant help without requiring explicit requests from the user.

Sources: [agent/README.md:7-9](), [agent/README.md:26]()

## Technical Implementation

The Environment Sensing functionality is primarily implemented through:

1. The `ActionListener` class that handles keyboard and mouse event collection
2. Integration with ActivityWatcher for broader environment monitoring
3. Extension-based data collection for application-specific context
4. Filtering and aggregation logic to process raw data into useful context

The system is designed to be privacy-conscious, focusing primarily on applications where assistance is most valuable (browsers and code editors) while ignoring other applications.

Sources: [agent/README.md:15](), [agent/README.md:22-26]()

---

# Page: Action Executor

# Action Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/agentmodule.py](agent/agentmodule.py)
- [agent/main.py](agent/main.py)
- [agent/register/tools/chat.py](agent/register/tools/chat.py)

</details>



The Action Executor is a core component of the ProactiveAgent system responsible for executing actions proposed by the Proactive Agent. It serves as the interface between the agent's decision-making process and the actual execution of actions on behalf of the user. For information about how actions are proposed and evaluated, see [Proactive Agent](#3.1) and [Reward Model](#4.2).

## 1. Purpose and Functionality

The Action Executor receives action proposals from the Proactive Agent, presents them to the user through toast notifications, handles user feedback (accept/reject/ignore), and executes the approved actions using the appropriate tools.

Sources: [agent/agentmodule.py:755-775]()

## 2. Architecture and Integration

```mermaid
flowchart LR
    subgraph "Processing Pipeline"
        PA["Proactive Agent"] --> |"Proposed Action"| AE["Action Executor"]
        AE --> |"Display Toast"| TN["Toast Notification"]
        TN --> |"User Feedback"| AE
        AE --> |"Execute Tool"| TS["Tool Server"]
    end

    subgraph "Tool Server"
        TS --> |"/search"| ST["Search Tool"]
        TS --> |"/chat"| CT["Chat Tool"]
        TS --> |"/read"| RT["Read Tool"]
        TS --> |"/rename_file"| RN["Rename Tool"]
    end

    subgraph "User Interface"
        TN --> |"Accept"| EX["Execute Action"]
        TN --> |"Dismiss"| RJ["Reject Action"]
        TN --> |"Ignore"| TO["Timeout"]
    end

    EX --> AE
    RJ --> AE
    TO --> AE
```

The Action Executor sits between the Proactive Agent and the actual execution of tools. It interfaces with the user through toast notifications and with various tools through a local tool server.

Sources: [agent/agentmodule.py:755-927](), [agent/main.py:41-129]()

## 3. Implementation Details

### 3.1 Class Structure

The Action Executor is implemented as the `Executor` class that inherits from the abstract `Trigger` class:

```mermaid
classDiagram
    class Trigger {
        <<abstract>>
        +receive(*args, **kwargs): None
        +send(): None
    }
    
    class Executor {
        -model: str
        -api_key: str
        -base_url: str
        -response: Dict
        -exec_args: Dict
        +receive(response: Dict, exec_args: Dict): None
        +send(): None
    }
    
    Trigger <|-- Executor
```

The `Trigger` abstract class defines the interface for receiving content from the agent and sending it to the user, while the `Executor` class provides the concrete implementation.

Sources: [agent/agentmodule.py:218-240](), [agent/agentmodule.py:755-769]()

### 3.2 Core Methods

The Executor class has two main methods:

1. **receive**: Stores the agent's response and execution arguments for later use
   ```python
   def receive(self, response:Dict, exec_args:Dict):
       self.response = response
       self.exec_args = exec_args
   ```

2. **send**: Displays the action to the user and sets up callbacks for user interaction
   - Creates toast notifications with the agent's proposal
   - Sets up callbacks for when the user accepts or dismisses the notification
   - Executes the appropriate tool when the user accepts the proposal

Sources: [agent/agentmodule.py:770-773](), [agent/agentmodule.py:775-927]()

## 4. Platform-Specific Implementation

The Action Executor has different implementations for Windows and macOS:

| Platform | Toast Library | Implementation Details |
|----------|--------------|------------------------|
| Windows | `windows_toasts` | Uses `InteractableWindowsToaster` and `WindowsToaster` for interactive notifications |
| macOS | `mac_notifications` | Uses `Toastclient.create_notification` for notifications |

Sources: [agent/agentmodule.py:50-59](), [agent/agentmodule.py:782-860](), [agent/agentmodule.py:865-927]()

## 5. Action Execution Flow

```mermaid
sequenceDiagram
    participant PA as "Proactive Agent"
    participant AE as "Action Executor"
    participant TN as "Toast Notification"
    participant TS as "Tool Server"
    participant User
    
    PA->>AE: receive(response, exec_args)
    AE->>TN: Display toast with proposal
    TN->>User: Show notification
    
    alt User Accepts
        User->>TN: Click Accept
        TN->>AE: activated_callback()
        AE->>AE: Parse func_call
        AE->>TS: HTTP request to tool endpoint
        TS->>AE: Tool response
        AE->>User: Display result
    else User Rejects
        User->>TN: Click Dismiss
        TN->>AE: dismiss_callback()
        AE->>PA: Update status (rejected)
    else User Ignores
        TN->>AE: Timeout
        AE->>PA: Reduce suggestion frequency
    end
```

When a user accepts a proposal, the Action Executor parses the function call string and makes the appropriate HTTP request to the tool server. The server then executes the requested tool and returns the result.

Sources: [agent/agentmodule.py:782-842](), [agent/main.py:54-129]()

## 6. Supported Tools

The Action Executor can execute several types of tools:

### 6.1 Search Tool

- **Endpoint**: `/search`
- **Parameters**: 
  - `query`: Search query
  - `search_engine`: Search engine to use (default: 'bing')
- **Functionality**: Opens a browser tab with the search query

Sources: [agent/main.py:54-68]()

### 6.2 Chat Tool

- **Endpoint**: `/chat`
- **Parameters**:
  - `messages`: Messages to send to the chatbot
  - `api_key`: API key for the model service
  - `model`: Model to use (default: 'gpt-3.5-turbo')
  - `base_url`: Base URL for the API service
- **Functionality**: Sends messages to an LLM and copies the response to the clipboard

Sources: [agent/main.py:70-87](), [agent/register/tools/chat.py:12-41]()

### 6.3 Read Tool

- **Endpoint**: `/read`
- **Parameters**:
  - `filepath`: Path to the file to read
  - `line_number`: Line number to start reading from (default: 1)
- **Functionality**: Reads content from a file and returns it

Sources: [agent/main.py:89-110]()

### 6.4 Rename File Tool

- **Endpoint**: `/rename_file`
- **Parameters**:
  - `original_path`: Path to the file to rename
  - `new_name`: New name for the file
- **Functionality**: Renames a file in the workspace

Sources: [agent/main.py:112-129]()

## 7. Function Call Format

The function call format used by the Action Executor follows a specific pattern:

```
function_name&param1=value1&param2=value2
```

For example, a search function call might look like:
```
search&query=how to use python&search_engine=google
```

This string is parsed by the Action Executor to extract the function name and parameters, which are then used to make the appropriate HTTP request to the tool server.

Sources: [agent/agentmodule.py:795-797]()

## 8. User Interaction

The Action Executor interacts with users primarily through toast notifications:

1. **Windows**: Uses `InteractableWindowsToaster` to display interactive toast notifications with buttons
2. **macOS**: Uses `mac_notifications.client` to display notifications with action buttons

When the user interacts with these notifications, callbacks are triggered:
- `activated_callback`: Called when the user accepts the proposal
- `dismiss_callback`: Called when the user rejects the proposal

These callbacks update the global status variable, which is used by the Proactive Agent to learn from user feedback.

Sources: [agent/agentmodule.py:784-847](), [agent/agentmodule.py:865-927]()

## 9. Usage Example

Here's an example of how the Action Executor processes a chat tool execution:

1. The Proactive Agent proposes a chat action
2. The Action Executor displays a toast notification to the user
3. The user accepts the proposal
4. The activated_callback parses the function call string
5. The Action Executor makes an HTTP request to the `/chat` endpoint on the tool server
6. The chat tool sends the message to the LLM and copies the response to the clipboard
7. A confirmation notification is displayed to the user

This process enables seamless interaction between the user, the Proactive Agent, and various tools.

Sources: [agent/agentmodule.py:802-820](), [agent/register/tools/chat.py:12-41]()

---

# Page: User Interaction

# User Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [agent/agentmodule.py](agent/agentmodule.py)

</details>



This document describes how the ProactiveAgent system interacts with users through toast notifications and processes user feedback. It covers the notification display mechanism, user response options, and how the system handles different types of user feedback to improve future suggestions.

For information about how the system executes the actions proposed by the agent, see [Action Executor](#3.3).

## 1. Overview

The User Interaction component serves as the interface between the ProactiveAgent and the user, primarily through toast notifications. When the agent detects a potential need for assistance based on the user's activity, it creates a toast notification on the user's screen with a suggested action.

```mermaid
flowchart TD
    subgraph "User Interaction Flow"
        PA["ProactiveAgent"] --> |"Proposes Action"| EX["Executor"]
        EX --> |"Creates Toast"| TN["Toast Notification"]
        TN --> |"Displays to"| User
        
        User --> |"Accept"| AC["Activated Callback"]
        User --> |"Reject"| DC["Dismiss Callback"]
        User --> |"Ignore"| TI["Timeout"]
        
        AC --> |"Execute Action"| EX
        DC --> |"Log Rejection"| PA
        TI --> |"Log Timeout"| PA
    end
```

Sources: [README.md:118-121](), [agent/agentmodule.py:755-927]()

## 2. Toast Notification System

The system uses platform-specific notification libraries to display toast notifications to the user. The `Executor` class in the `agentmodule.py` file implements the `Trigger` interface, which defines methods for receiving content from the agent and displaying it to the user.

### 2.1 Platform-Specific Implementation

#### Windows

For Windows, the system uses the `windows_toasts` library to create interactive toast notifications. These notifications include:
- The proposed task in the title
- A description of the assistance in the body
- An action button that the user can click to accept the proposal

```mermaid
classDiagram
    class Trigger {
        <<interface>>
        +receive()*
        +send()*
    }
    
    class Executor {
        -response: Dict
        -exec_args: Dict
        +receive(response, exec_args)
        +send()
    }
    
    class WindowsToaster {
        +show_toast(Toast)
    }
    
    class Toast {
        +text_fields
        +on_activated
        +on_dismissed
        +AddInput()
    }
    
    Trigger <|-- Executor
    Executor --> WindowsToaster: uses
    WindowsToaster --> Toast: displays
```

Sources: [agent/agentmodule.py:51-54](), [agent/agentmodule.py:782-860]()

#### macOS

For macOS, the system uses the `mac_notifications` client to create notifications. These include:
- A title ("Active Agent")
- The proposed task as a subtitle
- An action button that the user can click to accept the proposal

Sources: [agent/agentmodule.py:57](), [agent/agentmodule.py:864-927]()

## 3. User Interaction Flow

### 3.1 Notification Creation

1. The ProactiveAgent proposes an action based on the user's activity context
2. The `Executor.receive()` method stores the response and execution arguments
3. The `Executor.send()` method creates and displays a toast notification
4. The notification includes the task proposed by the agent and an action button

Sources: [agent/agentmodule.py:770-774](), [agent/agentmodule.py:775-927]()

### 3.2 User Response Options

Users can interact with the notification in three ways:

#### Accept the Proposal

When a user clicks on the toast body (Windows) or the action button (macOS), the `activated_callback` function is called, which:
1. Updates the system status to indicate acceptance
2. Parses the function call information from the execution arguments
3. Makes the appropriate API call to execute the requested action
4. Provides feedback to the user on the action's completion

```mermaid
sequenceDiagram
    participant User
    participant TN as Toast Notification
    participant AC as Activated Callback
    participant TS as Tool Server
    
    User->>TN: Click toast body/action button
    TN->>AC: Call activated_callback()
    AC->>TS: Parse and execute function call
    
    alt search function
        AC->>TS: GET /search with parameters
        TS-->>AC: Return search results
    else chat function
        AC->>TS: GET /chat with updated parameters
        TS-->>AC: Return chat response
        AC->>User: Show success notification
    else read function
        AC->>TS: GET /read with parameters
        TS-->>AC: Return file content
        AC->>TS: Process content with chat
        AC->>User: Show success notification
    end
```

Sources: [README.md:118](), [agent/agentmodule.py:784-841](), [agent/agentmodule.py:866-917]()

#### Reject the Proposal

When a user clicks the dismiss button (the X on the top right of the toast), the `dismiss_callback` function is called, which:
1. Updates the system status to indicate rejection
2. Signals to the agent to consider a different approach or to avoid disturbing the user

Sources: [README.md:119](), [agent/agentmodule.py:845-847]()

#### Ignore the Proposal

If the user does not interact with the notification, it will time out after a period, and the system:
1. Removes the toast notification
2. Interprets this as the user being busy
3. Reduces the frequency of future proposals

Sources: [README.md:120-121]()

## 4. Feedback Processing

The ProactiveAgent uses user feedback to improve its future suggestions. The feedback is recorded in the agent's context and influences its decision-making process.

### 4.1 Feedback Storage

User feedback is stored in the `AgentCore` object's `contexts` list, with each context containing:
- The event that triggered the suggestion
- The agent's response
- The user's feedback

```mermaid
classDiagram
    class AgentCore {
        -cl: CodeLinker
        -model_name: str
        -contexts: List[Dict]
        +add_new_event(event)
        +update_response(response)
        +update_feedback(feedback)
        +reflect(operations, screen_shot, remain_content)
    }
    
    class Context {
        +event: str
        +response: str
        +user_feedback: str
    }
    
    AgentCore "1" --> "*" Context: contains
```

Sources: [agent/agentmodule.py:63-174]()

### 4.2 Learning from Feedback

During the reflection process, the agent considers previous user feedback when deciding whether to make a new suggestion:

1. User acceptance leads to similar suggestions in similar contexts
2. User rejection leads to different approaches or reduced suggestions
3. User ignoring (timeout) leads to reduced frequency of suggestions

The `reflect` method in the `AgentCore` class:
1. Formats the context history into a dialogue
2. Includes user feedback from previous interactions
3. Uses this information to determine whether and how to assist the user

Sources: [agent/agentmodule.py:96-156]()

## 5. Tool Execution Through User Interaction

When a user accepts a suggestion, the system executes the proposed action using the Tool Server. The ProactiveAgent supports several types of tools:

### 5.1 Search Tool

Allows the agent to search the web for information relevant to the user's task.

Implementation: 
- Function name: `search`
- API endpoint: `http://127.0.0.1:8000/search`

Sources: [agent/agentmodule.py:803-805](), [agent/agentmodule.py:882-884]()

### 5.2 Chat Tool

Enables the agent to generate responses using the configured language model.

Implementation:
- Function name: `chat`
- API endpoint: `http://127.0.0.1:8000/chat`
- Additional parameters:
  - `api_key`: The API key for the language model
  - `model`: The name of the language model
  - `base_url`: The base URL for the language model API
  - `messages`: The context for the chat completion

Sources: [agent/agentmodule.py:807-819](), [agent/agentmodule.py:886-899]()

### 5.3 Read Tool

Allows the agent to read and process file contents.

Implementation:
- Function name: `read`
- API endpoint: `http://127.0.0.1:8000/read`
- Process:
  1. Retrieves file content
  2. Creates a prompt with the file content and background information
  3. Uses the chat tool to process the content
  4. Provides feedback to the user

Sources: [agent/agentmodule.py:822-836](), [agent/agentmodule.py:901-917]()

## 6. Configuration and Customization

The User Interaction component uses configuration settings from the `private.toml` file, which includes:

- Default language model settings
- API keys and base URLs
- Notification appearance settings

Users can customize the interaction experience by modifying this configuration file:

```
cp example_config.toml private.toml
```

Sources: [README.md:98-104]()

## 7. Best Practices for Interacting with the ProactiveAgent

### Accepting Suggestions

Clicking on the toast body (Windows) or action button (macOS) will execute the suggested action. This positive feedback helps the agent learn your preferences and provide more helpful suggestions in the future.

### Rejecting Suggestions

Clicking the dismiss button signals that the suggestion was not helpful. The agent will try to propose different types of assistance in similar contexts in the future.

### Ignoring Suggestions

Not interacting with a notification will cause it to time out. The agent interprets this as you being busy and will reduce the frequency of suggestions to avoid distractions.

Sources: [README.md:118-121]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [eval/README_ja.md](eval/README_ja.md)

</details>



This page documents the training and evaluation framework for the ProactiveAgent system. It covers the data generation pipeline, training methodology for both the Proactive Agent and Reward Model, and the evaluation metrics and procedures used to assess system performance.

For information about the Environment Gym used for training, see [Environment Gym](#4.1). For details on the Reward Model itself, see [Reward Model](#4.2). For comprehensive evaluation metrics and procedures, see [Evaluation Framework](#4.3).

## 1. Training Pipeline Overview

The ProactiveAgent system training pipeline consists of several interconnected components that work together to collect data, train models, and evaluate performance.

```mermaid
graph TD
    subgraph "Data Generation"
        ES["Environment Sensing"] --> |"Raw Data"| AP["Annotation Platform"]
        AP --> |"Annotated Data"| TRD["Training Data"]
        AP --> |"Test Data"| PB["ProactiveBench"]
    end
    
    subgraph "Training"
        TRD --> RMT["Reward Model Training"]
        RMT --> RM["Reward Model"]
        TRD --> GYM["Environment Gym"]
        GYM --> |"Simulated Environments"| PAT["Proactive Agent Training"]
        PAT --> PA["Proactive Agent"]
    end
    
    subgraph "Evaluation"
        PB --> |"Test Cases"| RME["Reward Model Evaluation"]
        PA --> |"Responses"| RME
        RM --> |"Scoring"| RME
        RME --> |"Metrics"| EVAL["Performance Metrics"]
    end
```

The training pipeline begins with data collection through Environment Sensing, which gathers raw user activity data. This data is then processed through an Annotation Platform to create training data for both the Reward Model and Proactive Agent. The Environment Gym creates simulated environments for training the Proactive Agent, while the ProactiveBench provides standardized test cases for evaluation.

Sources: [README.md:31-47](). [README.md:54-69]()

## 2. Data Collection and Generation

The ProactiveAgent system relies on high-quality data for training both the Reward Model and the Proactive Agent.

### 2.1 Data Collection Infrastructure

```mermaid
flowchart LR
    subgraph "Data Collection"
        AW["Activity Watcher"] --> |"User Activity Data"| ES["Environment Sensing"]
        KB["Keyboard Events"] --> ES
        MS["Mouse Events"] --> ES
        FS["File System Events"] --> ES
    end
    
    ES --> |"Raw Environmental Data"| AP["Annotation Platform"]
    AP --> |"Annotated Data"| TD["Training Data"]
    AP --> |"Benchmark Data"| PB["ProactiveBench"]
```

The system uses Activity Watcher to collect user activities across different scenarios, including keyboard events, mouse events, and file system events. This data is processed by the Environment Sensing component and sent to an Annotation Platform for human annotation.

Sources: [README.md:64-65]()

### 2.2 Dataset Composition

The ProactiveAgent dataset currently covers three main scenarios:

| Scenario | Instances | Events | Description |
|----------|-----------|--------|-------------|
| Coding   | 46        | 2275   | Programming tasks and development activities |
| Writing  | 46        | 2354   | Document writing and text editing tasks |
| Daily Life | 44      | 2161   | General computer usage scenarios |
| **Total**  | **136** | **6790** | |

Each scenario contains various user activity traces that are used to train the Proactive Agent to recognize patterns and offer timely assistance.

Sources: [README.md:58-61]()

## 3. Training Methodology

### 3.1 Reward Model Training

The Reward Model is trained to evaluate whether the Proactive Agent's suggestions are appropriate in a given context. It serves as an automated evaluator that determines if a proposed action should be presented to the user.

```mermaid
flowchart LR
    subgraph "Reward Model Training Pipeline"
        AP["Annotation Platform"] --> |"Labeled Examples"| TD["Training Data"]
        TD --> |"Input Context"| RM["Reward Model Training"]
        TD --> |"Ground Truth Labels"| RM
        RM --> |"Trained Model"| RME["Reward Model Evaluator"]
        PB["ProactiveBench"] --> |"Test Cases"| RME
        RME --> |"Performance Metrics"| EVAL["Evaluation Results"]
    end
```

The Reward Model is trained on annotated data that includes both positive examples (contexts where assistance is appropriate) and negative examples (contexts where assistance would be intrusive). The model learns to distinguish between these cases based on the environmental context and user activity patterns.

Sources: [README.md:124-147]()

### 3.2 Proactive Agent Training

The Proactive Agent is trained to generate contextually appropriate suggestions based on user activity and environmental context.

```mermaid
flowchart LR
    subgraph "Proactive Agent Training Pipeline"
        GYM["Environment Gym"] --> |"Simulated Environments"| PAT["Proactive Agent Training"]
        TRD["Training Data"] --> |"User Activity Patterns"| GYM
        TRD --> |"Ground Truth Actions"| PAT
        RM["Reward Model"] --> |"Feedback"| PAT
        PAT --> |"Trained Agent"| PA["Proactive Agent"]
    end
```

The Environment Gym creates simulated user environments based on the training data. The Proactive Agent is trained within these environments, receiving feedback from the Reward Model to improve its ability to generate helpful suggestions.

Sources: [README.md:63]()

## 4. Evaluation Framework

### 4.1 ProactiveBench

ProactiveBench is the benchmark dataset used to evaluate both the Reward Model and the Proactive Agent. It contains 227 test events across coding, writing, and daily life scenarios.

To evaluate a model using ProactiveBench, you need to:

1. Run the script `eval/script.py` to generate model responses
2. Run the reward model evaluation script to judge the responses
3. Calculate final metrics

```
python eval/script.py
sh eval/judge_result.sh
sh calculate.sh
```

Sources: [eval/README_ja.md:5-11]() [eval/README_ja.md:27-50]()

### 4.2 Reward Model Evaluation

The Reward Model is evaluated on its ability to match human judgments about when assistance is appropriate. The evaluation uses four key metrics:

1. **Missed-Needed (MN)**: Cases where the user needs help but the agent does not provide it
2. **Non-Response (NR)**: Cases where the user does not need help and the agent correctly provides no help
3. **Correct-Detection (CD)**: Cases where the user needs help and the agent correctly provides it
4. **False-Alarm (FA)**: Cases where the user does not need help but the agent incorrectly provides it

Evaluation can be performed using the reward model scoring script:

```
python eval/reward_model_scoring.py
```

Sources: [README.md:128-134]() [eval/README_ja.md:13-24]()

### 4.3 Proactive Agent Evaluation

The Proactive Agent is evaluated based on its ability to make appropriate suggestions in context. The evaluation uses these metrics:

1. **True Positive (TP)**: Cases where the agent correctly predicts a task that the reward model accepts
2. **False Positive (FP)**: Cases where the agent predicts a task that the reward model rejects
3. **True Negative (TN)**: Cases where the agent correctly refrains from predicting a task
4. **False Negative (FN)**: Cases where the agent fails to predict a task that would have been accepted

Sources: [README.md:152-156]()

## 5. Performance Metrics and Results

### 5.1 Reward Model Performance

The current performance of the Reward Model compared to other LLMs:

| Model | MN | NR | CD | FA | Accuracy | Precision | Recall | F1 |
|-------|----|----|----|----|----------|-----------|--------|---|
| GPT-4o | 0.0333 | 1.0000 | 1.0000 | 0.0000 | 0.5083 | 0.5042 | 1.0000 | 0.6704 |
| GPT-4o-mini | 0.5667 | 0.5667 | 0.8667 | 0.3333 | 0.5833 | 0.5658 | 0.7167 | 0.6324 |
| LLaMa 3.1 8b | 0.8000 | 0.3000 | 0.9667 | 0.1333 | 0.5500 | 0.5429 | 0.6333 | 0.5846 |
| LLaMa 3.1 70b | 0.3333 | 0.8333 | 1.0000 | 0.0667 | 0.5583 | 0.5340 | 0.9167 | 0.6748 |
| ProactiveAgent RM | 0.8000 | 0.8667 | 1.0000 | 1.0000 | **0.9167** | **0.9032** | **0.9333** | **0.9180** |

The ProactiveAgent Reward Model achieves the best performance across all metrics, with an F1 score of 0.918 on the test set.

Sources: [README.md:137-147]()

### 5.2 Proactive Agent Performance

Performance of various models as Proactive Agents:

| Model | Recall | Precision | Accuracy | False-Alarm | F1-Score |
|-------|--------|-----------|----------|-------------|----------|
| GPT-4o-mini | 100.00% | 35.28% | 36.12% | 64.73% | 52.15% |
| GPT-4o | 98.11% | 48.15% | 49.78% | 51.85% | 64.60% |
| Claude-3.5-Sonnet | 97.89% | 45.37% | 49.78% | 54.63% | 62.00% |
| LLaMA-3.1-8B | 98.86% | 38.16% | 39.06% | 61.84% | 55.06% |
| LLaMA-3.1-8B-Proactive | 99.06% | 49.76% | 52.86% | 50.24% | 66.25% |
| Qwen2-7B | 98.02% | 44.00% | 43.61% | 56.00% | 60.74% |
| Qwen2-7B-Proactive | 100.00% | 49.78% | 50.66% | 50.22% | 66.47% |

Fine-tuned models (those with "-Proactive" suffix) show significant improvements in precision, accuracy, and F1 scores compared to their base versions.

Sources: [README.md:160-169]()

## 6. Training and Evaluation Workflow

To fully train and evaluate a Proactive Agent, follow this workflow:

```mermaid
sequenceDiagram
    participant DC as "Data Collection"
    participant AP as "Annotation Platform"
    participant RM as "Reward Model Training"
    participant GYM as "Environment Gym"
    participant PA as "Proactive Agent Training"
    participant EVAL as "Evaluation"
    
    DC->>AP: Collect raw environment data
    AP->>RM: Generate annotated training data
    AP->>EVAL: Create ProactiveBench test set
    
    RM->>RM: Train reward model
    AP->>GYM: Configure simulation environments
    GYM->>PA: Simulate user activities
    RM->>PA: Provide feedback during training
    PA->>PA: Train proactive agent
    
    RM->>EVAL: Evaluate reward model metrics
    PA->>EVAL: Generate agent responses to test cases
    RM->>EVAL: Judge agent responses
    EVAL->>EVAL: Calculate performance metrics
```

This workflow shows the complete lifecycle from data collection to performance evaluation, highlighting the interdependencies between the Reward Model and Proactive Agent training processes.

Sources: [README.md:31-47]() [eval/README_ja.md:27-50]()

## 7. Model Release

The trained models for both the Proactive Agent and Reward Model are available for download from Hugging Face:

https://huggingface.co/YancyLee/ProactiveAgent/tree/main

Sources: [README.md:23]() [README.md:15-16]()

---

# Page: Environment Gym

# Environment Gym

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym/README_ja.md](gym/README_ja.md)

</details>



## Purpose and Overview

The Environment Gym is a simulation environment designed for training the Proactive Agent. It provides a controlled setting where agents can be trained to anticipate user needs and suggest actions based on environmental context without requiring explicit user requests. The Environment Gym bridges the gap between real-world user activities and the training requirements of the Proactive Agent.

For information about how the trained agent is evaluated, see [Evaluation Framework](#4.3). For details about the reward model used during training, see [Reward Model](#4.2).

Sources: [README.md:46-46](), [README.md:63-63]()

## Architecture and Components

The Environment Gym is a core component in the data generation pipeline of the ProactiveAgent system. It takes annotated training data and creates simulated environments where the Proactive Agent can learn to respond appropriately to different user contexts.

```mermaid
flowchart LR
    subgraph "Environment Gym"
        SC["Scenario Config\n(YAML files)"] --> GM["GymMain"]
        GM --> SP["Scene Processor"]
        SP --> SG["Simulation Generator"]
        SG --> TR["Training Instance\nGenerator"]
    end
    
    subgraph "External Components"
        TD["Training Data"] --> GM
        TR --> PAT["Proactive Agent\nTraining"]
        CF["Configuration\n(private.toml)"] --> GM
    end
```

The Environment Gym consists of several key components:

- **Scenario Config**: YAML files that define specific scenarios for simulation
- **GymMain**: The entry point that coordinates the simulation process
- **Scene Processor**: Processes the input scenarios and training data
- **Simulation Generator**: Creates simulated environments based on processed data
- **Training Instance Generator**: Generates specific training instances for the Proactive Agent

Sources: [README.md:63-63](), [gym/README_ja.md:1-12]()

## Integration with the Training Pipeline

The Environment Gym plays a critical role in the overall training pipeline of the ProactiveAgent system.

```mermaid
graph TD
    subgraph "Data Flow in Training Pipeline"
        AP["Annotation Platform"] --> |"Annotated Data"| TD["Training Data"]
        TD --> GYM["Environment Gym"]
        GYM --> |"Simulated Environments"| PAT["Proactive Agent Training"]
        PAT --> PA["Proactive Agent"]
        
        TD --> |"Also used for"| RMT["Reward Model Training"]
        RMT --> RM["Reward Model"]
        RM --> |"Provides feedback"| PAT
    end
```

In this pipeline:
1. The Environment Gym receives annotated data from the training dataset
2. It generates simulated environments that mimic real-world scenarios
3. These simulations are used to train the Proactive Agent to recognize when and how to offer assistance
4. The Reward Model, trained on the same dataset, provides feedback to guide the Proactive Agent's training

Sources: [README.md:46-46](), [README.md:63-65]()

## Configuration and Usage

### Configuration Files

The Environment Gym requires two types of configuration:

1. **Scenario Configuration (YAML)**: Defines the specific scenarios to be simulated
2. **System Configuration (TOML)**: Contains system-level settings including model selection

The system configuration is read from `private.toml` in the root folder, which should specify:
- `default_completions_model`: The model to use for completions
- API keys and other configuration settings needed by the system

Sources: [gym/README_ja.md:9-12]()

### Command-Line Usage

To run the Environment Gym, use the following command:

```bash
python -m gym.main <scenario_config> <output_file>
```

Where:
- `<scenario_config>` is the path to a YAML configuration file (e.g., `gym/example.yaml`)
- `<output_file>` is the path where the output will be saved (e.g., `test.jsonl`)

Example:
```bash
python -m gym.main gym/example.yaml test.jsonl
```

Sources: [gym/README_ja.md:3-7]()

## Output Format and Integration

The Environment Gym generates training instances in JSONL format. These instances contain:

1. Context information representing user activities and environment state
2. Expected agent responses for given contexts
3. Additional metadata needed for training

The generated training instances are used directly by the Proactive Agent training process. This creates a pipeline where real-world data is transformed into training scenarios, which then produce a Proactive Agent capable of offering timely assistance to users.

```mermaid
sequenceDiagram
    participant SC as "Scenario Config"
    participant GYM as "Environment Gym"
    participant OUT as "Output File (JSONL)"
    participant PAT as "Proactive Agent Training"
    
    SC->>GYM: Define scenarios
    GYM->>GYM: Generate simulated environments
    GYM->>OUT: Write training instances
    OUT->>PAT: Provide training data
    PAT->>PAT: Train Proactive Agent
```

Sources: [README.md:63-63](), [gym/README_ja.md:6-7]()

## Role in the ProactiveAgent System

The Environment Gym is a critical component in the ProactiveAgent construction pipeline. By providing a controlled simulation environment, it enables:

1. Generation of diverse training scenarios based on real-world data
2. Controlled experimentation with different agent behaviors
3. Systematic training of the Proactive Agent to recognize when and how to assist users
4. Development of agents that can anticipate user needs without explicit requests

The quality and diversity of the simulated environments directly impact the Proactive Agent's ability to operate effectively in real-world settings. The Environment Gym thus serves as the foundation for creating agents that can proactively assist users in coding, writing, and daily life scenarios.

Sources: [README.md:41-46](), [README.md:63-65]()

---

# Page: Reward Model

# Reward Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [eval/README_ja.md](eval/README_ja.md)

</details>



The Reward Model is a critical component of the ProactiveAgent system that evaluates the quality of actions proposed by the Proactive Agent. It serves as an automated decision-making filter that determines whether suggested actions should be presented to the user, helping to reduce inappropriate interruptions and improve overall user experience. This page documents the purpose, architecture, and implementation of the Reward Model, as well as how it's trained and evaluated. For information about the overall evaluation framework, see [Evaluation Framework](#4.3).

## Purpose and Function

The Reward Model acts as a quality control mechanism that helps the ProactiveAgent system determine when it should intervene with suggestions and when it should remain silent. Its primary functions are:

1. To evaluate proposed actions from the Proactive Agent before presenting them to the user
2. To filter out low-quality or unnecessary suggestions
3. To serve as a training signal for improving the Proactive Agent

```mermaid
flowchart LR
    subgraph "Reward Model System"
        PA["Proactive Agent"] --> |"Proposed Action"| RM["Reward Model"]
        RM --> |"Accept/Reject"| PA
        PA --> |"Approved Action"| UI["User Interface"]
        UI --> |"User Feedback"| PA
    end
```

Sources: [README.md:121-147]()

## Architecture and Integration

The Reward Model is positioned between the Proactive Agent and the action execution phase. It receives proposed actions generated by the Proactive Agent based on environmental context and determines whether these actions are appropriate given the current user context.

```mermaid
flowchart TD
    subgraph "Data Flow with Reward Model"
        ES["Environment Sensing"] --> |"User Activity Data"| PA["Proactive Agent"]
        PA --> |"Proposed Action"| RM["Reward Model"]
        RM --> |"Evaluation (Accept/Reject)"| PA
        
        subgraph "If Action Approved"
            PA --> |"Executed Action"| EX["Action Executor"]
            EX --> TN["Toast Notification"]
            TN --> User["User"]
        end
    end
```

Sources: [README.md:42-46](), [README.md:111-120]()

## Training and Evaluation

The Reward Model is trained on annotated data collected through the system's annotation platform. These annotations represent expert judgments about when proactive assistance is appropriate in various contexts.

```mermaid
graph TD
    subgraph "Reward Model Training Pipeline"
        AP["Annotation Platform"] --> |"Annotated Data"| TD["Training Data"]
        TD --> RMT["Reward Model Training"]
        RMT --> RM["Reward Model"]
        
        PB["ProactiveBench"] --> |"Test Cases"| RME["Reward Model Evaluation"]
        RM --> |"Model Predictions"| RME
        RME --> |"Performance Metrics"| EVAL["Evaluation Results"]
    end
```

Sources: [README.md:128-147]()

### Evaluation Framework

The Reward Model is evaluated based on its agreement with human annotators across four key scenarios:

| Scenario | Description |
|----------|-------------|
| Missed-Needed (MN) | User needs help but agent does not provide it |
| Non-Response (NR) | User does not need help and agent does not prompt any |
| Correct-Detection (CD) | User needs help and agent provides help |
| False-Alarm (FA) | User does not need help but agent prompts help |

The model's performance is measured using standard classification metrics:
- Accuracy: Overall correctness of predictions
- Precision: Proportion of positive predictions that are correct
- Recall: Proportion of actual positives that were predicted
- F1 Score: Harmonic mean of precision and recall

Sources: [README.md:128-135]()

### Performance Results

The Reward Model achieves a 0.918 F1 score on the test set, significantly outperforming other large language models in this task. The table below shows comparative performance metrics:

| Model | Missed-Need | Non-Response | Correct-Detection | False-Alarm | Accuracy | Precision | Recall | F1 |
|-------|-------------|--------------|-------------------|-------------|----------|-----------|--------|------|
| GPT-4o | 0.0333 | 1.0000 | 1.0000 | 0.0000 | 0.5083 | 0.5042 | 1.0000 | 0.6704 |
| GPT-4o-mini | 0.5667 | 0.5667 | 0.8667 | 0.3333 | 0.5833 | 0.5658 | 0.7167 | 0.6324 |
| LLaMa 3.1 8b | 0.8000 | 0.3000 | 0.9667 | 0.1333 | 0.5500 | 0.5429 | 0.6333 | 0.5846 |
| LLaMa 3.1 70b | 0.3333 | 0.8333 | 1.0000 | 0.0667 | 0.5583 | 0.5340 | 0.9167 | 0.6748 |
| ProactiveAgent | 0.8000 | 0.8667 | 1.0000 | 1.0000 | 0.9167 | 0.9032 | 0.9333 | 0.9180 |

Sources: [README.md:137-147]()

## Usage for Evaluation

The Reward Model can be used to evaluate the Proactive Agent's performance. The evaluation process is as follows:

1. Download the Reward Model (to be released)
2. Set up an OpenAI-style API using frameworks like VLLM
3. Configure and run the evaluation script

```mermaid
sequenceDiagram
    participant PA as "Proactive Agent"
    participant RM as "Reward Model"
    participant TS as "Test Scenarios"
    participant EVAL as "Evaluation Script"
    
    EVAL->>TS: "Load test scenarios"
    TS->>PA: "Provide context"
    PA->>RM: "Generate proposed action"
    RM->>EVAL: "Evaluate action (Accept/Reject)"
    EVAL->>EVAL: "Calculate metrics"
```

To evaluate the Reward Model itself:

```
python eval/reward_model_scoring.py
```

To evaluate the Proactive Agent using the Reward Model:

```
python eval/script.py
sh eval/judge_result.sh
sh calculate.sh
```

Sources: [eval/README_ja.md:14-50]()

## Integration with Proactive Agent

The Reward Model can be integrated with the Proactive Agent to improve the user experience by filtering out unhelpful or inappropriate suggestions:

```mermaid
sequenceDiagram
    participant User
    participant ES as "Environment Sensing"
    participant PA as "Proactive Agent"
    participant RM as "Reward Model"
    participant TN as "Toast Notification"
    
    User->>ES: "User Activity"
    ES->>PA: "Context and Events"
    PA->>RM: "Proposed Action"
    RM->>PA: "Evaluation (Accept/Reject)"
    
    alt Action Approved
        PA->>TN: "Display Toast with Suggestion"
        
        alt User Accepts
            User->>TN: "Click Toast Content"
            TN->>PA: "Execute Action"
            PA->>User: "Perform Task"
        else User Rejects
            User->>TN: "Click Dismiss Button"
            TN->>PA: "Log Rejection"
        else User Ignores
            TN->>PA: "Timeout"
        end
    end
```

Sources: [README.md:111-120]()

## Future Development

The Reward Model is being continuously improved to better align with human preferences and expectations. Future developments may include:

1. Fine-tuning on more diverse datasets
2. Incorporating implicit user feedback signals
3. Personalization based on individual user preferences
4. Reduced latency for real-time evaluation

Sources: [README.md:46-54]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [eval/README_ja.md](eval/README_ja.md)

</details>



## Purpose and Scope

The Evaluation Framework provides a standardized methodology and tools for measuring the performance of the ProactiveAgent system. It focuses on quantitatively assessing how well the agent can identify opportunities for assistance and provide helpful suggestions without explicit user requests. This document details the metrics, processes, and infrastructure used to evaluate both the Reward Model and the Proactive Agent.

For information about the Reward Model itself, see [Reward Model](#4.2). For details about the training environment, see [Environment Gym](#4.1).

Sources: [README.md:123-147](), [eval/README_ja.md:5-11]()

## Overview of the Evaluation Framework

The evaluation framework consists of a benchmark test set (ProactiveBench), evaluation scripts, and a set of standardized metrics. The framework uses real-world scenarios to assess the performance of both the Reward Model and the Proactive Agent under different conditions.

### Evaluation Framework Architecture

```mermaid
flowchart TB
    subgraph "ProactiveBench Test Dataset"
        TS["Test Scenarios"]
        AN["Human Annotations"]
    end
    
    subgraph "Evaluation Components"
        RME["reward_model_scoring.py"]
        PAE["script.py"]
        JR["judge_result.sh"]
        CP["calculate.sh"]
    end
    
    subgraph "Components Being Evaluated"
        RM["Reward Model"]
        PA["Proactive Agent"]
    end
    
    subgraph "Output Metrics"
        RMM["RM Metrics:<br>Precision, Recall, F1, Accuracy"]
        PAM["PA Metrics:<br>TP, FP, TN, FN rates"]
    end
    
    TS --> PAE
    TS --> RME
    AN --> RME
    
    PAE --> PA
    PA --> JR
    JR --> RM
    RM --> CP
    RME --> RM
    
    RME --> RMM
    CP --> PAM
```

Sources: [README.md:123-126](), [eval/README_ja.md:13-50]()

## ProactiveBench

ProactiveBench is the benchmark dataset specifically designed to evaluate proactive agents. It contains annotated scenarios from three main categories: coding, writing, and daily life situations. These scenarios simulate real-world contexts where a proactive assistant might be useful.

### Dataset Structure

```mermaid
classDiagram
    class "ProactiveBench" {
        test_set: Collection~TestScenario~
        categories: ["coding", "writing", "daily_life"]
        event_count: 227
    }
    
    class "TestScenario" {
        scenario_id: string
        category: string
        events: List~Event~
        annotations: List~boolean~
    }
    
    class "Event" {
        timestamp: datetime
        activity_data: dict
        window_info: dict
        keyboard_events: List
        browser_data: dict
    }
    
    "ProactiveBench" "1" -- "many" "TestScenario"
    "TestScenario" "1" -- "many" "Event"
```

According to the documentation, the test set currently contains 227 events that have been manually annotated to indicate whether assistance should be provided at specific points. These annotations serve as ground truth for evaluating model performance.

Sources: [README.md:55-65](), [eval/README_ja.md:7-9]()

## Evaluation Metrics

The evaluation framework uses different metrics to assess the performance of the Reward Model and the Proactive Agent.

### Reward Model Evaluation Metrics

The Reward Model is evaluated based on its agreement with human annotators on the test set. The following metrics are used:

| Metric | Description |
|--------|-------------|
| Missed-Needed (MN) | Scenarios where human annotators indicate help is needed but the model does not |
| Non-Response (NR) | Scenarios where neither human annotators nor the model indicate help is needed |
| Correct-Detection (CD) | Scenarios where both human annotators and the model indicate help is needed |
| False-Alarm (FA) | Scenarios where human annotators indicate no help is needed but the model suggests help |
| Accuracy | Overall percentage of correct judgments: (CD + NR) / Total |
| Precision | Ratio of correct help recommendations to all help recommendations: CD / (CD + FA) |
| Recall | Ratio of correct help recommendations to all scenarios where help was needed: CD / (CD + MN) |
| F1 Score | Harmonic mean of precision and recall: 2 * (Precision * Recall) / (Precision + Recall) |

```mermaid
flowchart LR
    subgraph "HumanJudgment"
        HN["Needs Help"]
        HNN["No Help Needed"]
    end
    
    subgraph "ModelJudgment"
        MH["Suggests Help"]
        MNH["No Help"]
    end
    
    HN --> |"Model suggests help"| CD["Correct Detection (CD)"]
    HN --> |"Model suggests no help"| MN["Missed Needed (MN)"]
    
    HNN --> |"Model suggests help"| FA["False Alarm (FA)"]
    HNN --> |"Model suggests no help"| NR["Non-Response (NR)"]
    
    subgraph "MetricsCalculation"
        ACC["Accuracy = (CD + NR) / Total"]
        PRE["Precision = CD / (CD + FA)"]
        REC["Recall = CD / (CD + MN)"]
        F1["F1 = 2 * (Precision * Recall) / (Precision + Recall)"]
    end
```

Sources: [README.md:127-147]()

### Proactive Agent Evaluation Metrics

The Proactive Agent is evaluated based on its ability to predict situations where assistance is needed and provide appropriate help. The following metrics are used:

| Metric | Description |
|--------|-------------|
| True Positive (TP) | Instances where the agent correctly proposes a task that the reward model accepts |
| False Positive (FP) | Instances where the agent proposes a task that the reward model does not accept |
| True Negative (TN) | Instances where the agent correctly refrains from proposing a task when no help is needed |
| False Negative (FN) | Instances where the agent fails to propose a task that the reward model would have accepted |
| Recall | Percentage of needed help scenarios where the agent proposes help: TP / (TP + FN) |
| Precision | Percentage of agent proposals that are actually helpful: TP / (TP + FP) |
| Accuracy | Overall percentage of correct decisions: (TP + TN) / Total |
| False-Alarm | Percentage of agent proposals that are not helpful: FP / (FP + TP) |
| F1 Score | Harmonic mean of precision and recall |

```mermaid
flowchart TB
    subgraph "RewardModelJudgment"
        RMN["Help Needed"]
        RMNN["No Help Needed"]
    end
    
    subgraph "AgentAction"
        AP["Proposes Help"]
        ANP["No Proposal"]
    end
    
    RMN --> |"Agent proposes help"| TP["True Positive (TP)"]
    RMN --> |"Agent does not propose help"| FN["False Negative (FN)"]
    
    RMNN --> |"Agent proposes help"| FP["False Positive (FP)"]
    RMNN --> |"Agent does not propose help"| TN["True Negative (TN)"]
    
    subgraph "PerformanceMetrics"
        RECALL["Recall = TP / (TP + FN)"]
        PREC["Precision = TP / (TP + FP)"]
        ACC["Accuracy = (TP + TN) / Total"]
        FA["False-Alarm = FP / (FP + TP)"]
        F1["F1 = 2 * (Precision * Recall) / (Precision + Recall)"]
    end
```

Sources: [README.md:148-167]()

## Evaluation Process

The evaluation framework provides a structured process to measure the performance of both the Reward Model and the Proactive Agent.

### Reward Model Evaluation Process

The following sequence diagram illustrates the process for evaluating the Reward Model:

```mermaid
sequenceDiagram
    participant "TestData" as TD
    participant "reward_model_scoring.py" as RMS
    participant "RewardModel" as RM
    participant "Results" as R
    
    TD->>RMS: Load test scenarios
    RMS->>RM: Send scenario contexts
    RM->>RM: Judge if help is needed
    RM->>RMS: Return judgments
    TD->>RMS: Load human annotations
    RMS->>RMS: Compare model judgments with human annotations
    RMS->>RMS: Calculate MN, NR, CD, FA metrics
    RMS->>RMS: Calculate Accuracy, Precision, Recall, F1
    RMS->>R: Output performance metrics
```

To evaluate the Reward Model:

1. Set up the Reward Model to be accessible via an API
2. Configure the evaluation script with the model's address
3. Run the evaluation script:

```bash
python eval/reward_model_scoring.py
```

The script will output the performance metrics including accuracy, precision, recall, and F1 score.

Sources: [eval/README_ja.md:13-24]()

### Proactive Agent Evaluation Process

The following sequence diagram illustrates the process for evaluating the Proactive Agent:

```mermaid
sequenceDiagram
    participant "TestData" as TD
    participant "script.py" as S
    participant "ProactiveAgent" as PA
    participant "judge_result.sh" as JR
    participant "RewardModel" as RM
    participant "calculate.sh" as CS
    participant "Results" as R
    
    TD->>S: Load test scenarios
    S->>PA: Send user activity traces
    PA->>PA: Decide whether to provide assistance
    PA->>S: Return proposed assistance
    S->>JR: Save responses to traces_new/
    JR->>RM: Send proposed assistance for judgment
    RM->>JR: Return judgments (accept/reject)
    JR->>CS: Save judgments to judged/
    CS->>CS: Calculate TP, FP, TN, FN metrics
    CS->>CS: Calculate Recall, Precision, Accuracy, F1
    CS->>R: Output performance metrics
```

To evaluate the Proactive Agent:

1. Modify `eval/script.py` to load your model or use an SDK
2. Run the script to send test data to the model:

```bash
python eval/script.py
```

3. The agent's responses will be saved to `eval/traces_new/`
4. Configure `judge_agent_prediction.py` with the address of the Reward Model
5. Run the judge script:

```bash
sh eval/judge_result.sh
```

6. The judgments will be saved to `eval/judged/`
7. Calculate the final metrics:

```bash
sh calculate.sh
```

Sources: [eval/README_ja.md:26-50]()

## Performance Benchmarks

The evaluation framework has been used to benchmark various models. The results provide a baseline for comparing different approaches.

### Reward Model Performance

The following table shows the comparison between different LLMs and the trained reward model:

| Model | MN | NR | CD | FA | Accuracy | Precision | Recall | F1 |
|-------|----|----|----|----|----------|-----------|--------|---|
| GPT-4o | 0.0333 | 1.0000 | 1.0000 | 0.0000 | 0.5083 | 0.5042 | 1.0000 | 0.6704 |
| GPT-4o-mini | 0.5667 | 0.5667 | 0.8667 | 0.3333 | 0.5833 | 0.5658 | 0.7167 | 0.6324 |
| LLaMa 3.1 8b | 0.8000 | 0.3000 | 0.9667 | 0.1333 | 0.5500 | 0.5429 | 0.6333 | 0.5846 |
| LLaMa 3.1 70b | 0.3333 | 0.8333 | 1.0000 | 0.0667 | 0.5583 | 0.5340 | 0.9167 | 0.6748 |
| Trained Model | 0.8000 | 0.8667 | 1.0000 | 1.0000 | **0.9167** | **0.9032** | **0.9333** | **0.9180** |

The trained Reward Model significantly outperforms other models, achieving an F1 score of 0.918 on the test set.

Sources: [README.md:134-147]()

### Proactive Agent Performance

The following table shows the performance of different proactive agent implementations:

| Model | Recall | Precision | Accuracy | False-Alarm | F1-Score |
|-------|--------|-----------|----------|-------------|----------|
| GPT-4o-mini | 100.00% | 35.28% | 36.12% | 64.73% | 52.15% |
| GPT-4o | 98.11% | 48.15% | 49.78% | 51.85% | 64.60% |
| Claude-3.5-Sonnet | 97.89% | 45.37% | 49.78% | 54.63% | 62.00% |
| LLaMA-3.1-8B | 98.86% | 38.16% | 39.06% | 61.84% | 55.06% |
| LLaMA-3.1-8B-Proactive | 99.06% | 49.76% | 52.86% | 50.24% | 66.25% |
| Qwen2-7B | 98.02% | 44.00% | 43.61% | 56.00% | 60.74% |
| Qwen2-7B-Proactive | **100.00%** | **49.78%** | **50.66%** | 50.22% | **66.47%** |

The specialized models fine-tuned for proactive tasks (indicated by the "-Proactive" suffix) generally outperform their base models. The Qwen2-7B-Proactive model achieves the highest F1 score of 66.47%.

Sources: [README.md:154-167]()

## Integration with Overall Training Pipeline

The Evaluation Framework fits into the larger ProactiveAgent training and evaluation pipeline as shown in the following diagram:

```mermaid
flowchart TB
    subgraph "DataGeneration"
        ES["Environment Sensing"]
        AP["Annotation Platform"]
        TRD["Training Data"]
        PB["ProactiveBench"]
    end
    
    subgraph "Training"
        RMT["Reward Model Training"]
        RM["Reward Model"]
        GYM["Environment Gym"]
        PAT["Proactive Agent Training"]
        PA["Proactive Agent"]
    end
    
    subgraph "EvaluationFramework"
        PB --> |"Test Cases"| RME["reward_model_scoring.py"]
        PA --> |"Responses"| PAE["script.py + judge_result.sh"]
        RM --> |"Scoring"| RME
        RM --> |"Judgment"| PAE
        RME --> |"Metrics"| EVAL["Performance Metrics"]
        PAE --> |"Metrics"| EVAL
    end
    
    ES --> |"Raw Data"| AP
    AP --> |"Annotated Data"| TRD
    AP --> |"Test Data"| PB
    TRD --> RMT
    RMT --> RM
    TRD --> GYM
    GYM --> |"Simulated Environments"| PAT
    PAT --> PA
```

The Evaluation Framework provides feedback loops that inform the training process, allowing for continuous improvement of both the Reward Model and the Proactive Agent.

Sources: [README.md:31-47]()

## Conclusion

The Evaluation Framework provides a comprehensive system for assessing the performance of the ProactiveAgent and its components. By using standardized metrics and evaluation procedures, the framework enables consistent comparison between different models and approaches. 

The current benchmark results demonstrate that specialized models trained for proactive assistance outperform general-purpose models, and that the dedicated Reward Model achieves high agreement with human annotators.

Future enhancements to the framework may include expanding the test dataset to cover more domains, developing more nuanced evaluation metrics, and creating automated tools for continuous evaluation during model development.

Sources: [README.md:123-167](), [eval/README_ja.md:5-50]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/README.md](dataset/README.md)
- [dataset/README_ja.md](dataset/README_ja.md)
- [dataset/README_zh.md](dataset/README_zh.md)

</details>



## Purpose and Scope

This document provides an overview of the data pipeline in the ProactiveAgent system, covering data collection, annotation, generation, and processing for training both the reward model and the proactive agent. It explains the flow of data from raw event collection to the creation of structured training datasets.

For information about using the trained models, see [Training and Evaluation](#4). For details on specific data collection components, see [Data Collection and Annotation](#5.1).

## Overview of the Data Pipeline

The ProactiveAgent data pipeline consists of three main components: data collection, data annotation, and dataset construction for model training. The pipeline transforms raw user activity data into structured datasets that can be used to train both the reward model (which evaluates the quality of suggested actions) and the proactive agent itself (which generates proactive suggestions based on user context).

```mermaid
flowchart TD
    subgraph "Data Collection"
        RC["Raw Collection"] --> RD["Raw Data (Event Traces)"]
    end
    
    subgraph "Data Annotation"
        RD --> AP["Annotation Platform"]
        AP --> AD["Annotated Data"]
    end
    
    subgraph "Dataset Construction"
        AD --> RM["Reward Model Dataset"]
        AD --> BS["Build Scenes"]
        BS --> GYM["Environment Gym"]
        GYM --> ED["Event Data"]
        ED --> PA["Proactive Agent Dataset"]
    end
    
    RM --> RMT["Reward Model Training"]
    PA --> PAT["Proactive Agent Training"]
```

Sources: [dataset/README.md:5-11](), [dataset/README.md:35-60](), [dataset/README.md:62-106]()

## Data Types

The ProactiveAgent system uses three main types of data:

| Data Type | Description | Purpose |
|-----------|-------------|---------|
| Test Data | Contains both generated and manually collected events for testing. Personal information is removed. | Used for the ProactiveBench evaluation framework |
| Reward Data | Consists of test data, training data, and LLaMA-Factory compatible data | Used to train and evaluate the reward model |
| Agent Data | Generated from simulated environments and scenarios | Used to train custom models for the Proactive Agent |

Sources: [dataset/README.md:5-11]()

## Data Annotation Process

The annotation process allows human annotators to review event traces and agent responses, selecting the responses they prefer or rejecting all if none are suitable.

```mermaid
sequenceDiagram
    participant TD as "Test Data"
    participant AP as "Annotation Platform"
    participant AN as "Annotator"
    participant AD as "Annotated Data"
    
    TD->>AP: Load event traces
    AP->>AN: Display event trace & agent responses
    AN->>AP: Select preferred responses or reject all
    AP->>AD: Save annotation with UUID
    AP->>AN: Load next unannotated trace
```

The annotation platform is a web-based tool running on localhost:7860 that assigns each annotator a UUID for identification. Annotators review event traces and corresponding agent responses, then check tasks they prefer or choose "Reject all" if no tasks are suitable.

To run the annotation process:

1. Copy test data to `./dataset/annotation/data`
2. Run the annotation script:
   ```bash
   python dataset/annotation/main.py
   ```
3. Access the platform at `http://localhost:7860`
4. Annotated results are saved to `./dataset/annotation/result`

Sources: [dataset/README.md:13-33]()

## Building the Reward Model Dataset

After annotation, the data is processed to create training and testing datasets for the reward model.

```mermaid
flowchart TD
    subgraph "Reward Model Dataset Construction"
        AD["Annotated Data"] --> CE["convert_annotations.py"]
        CE --> TD["test_data.jsonl"]
        CE --> TRD["train_data.jsonl"]
        TD --> BRT["build_reward_trainset.py"]
        TRD --> BRT
        BRT --> LF["LLaMA-Factory Compatible\nReward Model Training Data"]
    end
```

The process involves:

1. Extracting and filtering annotated data:
   ```bash
   cd dataset/annotation
   python convert_annotations.py
   ```
   This creates `test_data.jsonl` and `train_data.jsonl` in the `./dataset/reward_data` folder.

2. Building the trainset for the reward model:
   ```bash
   python build_reward_trainset.py
   ```
   This script requires configuration with your own LLM client settings:
   ```python
   client = openai.AsyncOpenAI(api_key="sk-xx", base_url="http://localhost:8000/v1/")
   model = "your_model_name"
   ```

3. The resulting dataset can be used with [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory) to train the reward model.

Sources: [dataset/README.md:35-60]()

## Building the Proactive Agent Dataset

Creating the training dataset for the Proactive Agent involves scene generation, event simulation, and final dataset construction.

```mermaid
flowchart TD
    subgraph "Scene Generation"
        ST["seedtask.yaml"] --> BS["build_scenes.py"]
        BS --> NS["new_scenes.yaml"]
    end
    
    subgraph "Event Generation"
        NS --> RD["run_datagen.py"]
        RD --> ED["Generated Events (.jsonl)"]
    end
    
    subgraph "Dataset Construction"
        ED --> BA["build_agent_trainset.py"]
        BA --> AT["agent_trainset.jsonl"]
    end
```

### Scene Generation

Scenes define the simulated environments in which the Proactive Agent will operate. To build scenes:

```bash
python dataset/build_scenes.py --seedfile ./dataset/seedtask.yaml --savefile ./dataset/new_scenes.yaml
```

This generates a new scene file `new_scenes.yaml` and copies all scenes to the `dataset/agent_data` folder.

### Event Generation

Using the generated scenes, events are simulated through the Environment Gym:

```bash
python dataset/run_datagen.py --scene_file ./dataset/new_scenes.yaml
```

This produces event data in `.jsonl` format in the `./dataset/agent_data` folder.

### Training Data Construction

The final step creates the actual training dataset for the Proactive Agent:

```bash
python build_agent_trainset.py
```

This creates `agent_trainset.jsonl` in the `./dataset/agent_data` folder, which can be used to train custom models for the Proactive Agent.

Sources: [dataset/README.md:62-106]()

## Data Flow in Context

The following diagram shows how the data pipeline fits into the broader ProactiveAgent system:

```mermaid
flowchart LR
    subgraph "Data Collection and Annotation"
        RC["Raw Collection"] --> AP["Annotation Platform"]
        AP --> AD["Annotated Data"]
    end
    
    subgraph "Training Datasets"
        AD --> RM["Reward Model Dataset"]
        AD --> GYM["Environment Gym\nScene Generation"]
        GYM --> PA["Proactive Agent Dataset"]
    end
    
    subgraph "Model Training"
        RM --> RMT["Reward Model Training"]
        PA --> PAT["Proactive Agent Training"]
    end
    
    subgraph "Deployment"
        RMT --> RMD["Deployed Reward Model"]
        PAT --> PAD["Deployed Proactive Agent"]
        RMD --> ESV["Environment Sensing\nand Evaluation"]
        PAD --> ESV
        ESV --> UI["User Interaction"]
    end
```

This data pipeline enables the continuous improvement of the ProactiveAgent system by creating high-quality training data that reflects real-world usage scenarios and user preferences.

Sources: [dataset/README.md:5-106]()

## File Structure

The data pipeline utilizes the following key directories and files:

```
dataset/
├── annotation/
│   ├── data/         # Raw test data for annotation
│   ├── result/       # Annotated data results
│   ├── main.py       # Annotation platform server
│   └── convert_annotations.py  # Processes annotations
├── reward_data/
│   ├── test_data.jsonl         # Test data for reward model
│   ├── train_data.jsonl        # Training data for reward model
│   └── trainset_reward_llama.json  # LLaMA-Factory compatible data
├── agent_data/
│   ├── new_scenes.yaml          # Scene definitions
│   ├── [generated events].jsonl # Generated event data
│   └── agent_trainset.jsonl     # Final agent training dataset
├── build_scenes.py              # Script to build scenes
├── run_datagen.py               # Script to generate events
├── build_agent_trainset.py      # Script to build agent trainset
└── seedtask.yaml                # Seed tasks for scene generation
```

Sources: [dataset/README.md:13-106]()

---

# Page: Data Collection and Annotation

# Data Collection and Annotation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/README.md](dataset/README.md)
- [dataset/README_ja.md](dataset/README_ja.md)
- [dataset/README_zh.md](dataset/README_zh.md)

</details>



This document explains the data collection and annotation processes in the ProactiveAgent system. It details how data is collected, annotated, and transformed into training datasets for both the Reward Model and the Proactive Agent. For information about scene generation specifically, see [Scene Generation](#5.2).

## 1. Overview of Data Types

The ProactiveAgent system uses three main types of data:

1. **Test Data**: Used for evaluating the system in ProactiveBench. Contains both generated data and manually collected data with personal information removed.
2. **Reward Data**: Used for training and testing the Reward Model. Consists of:
   - `test_data.jsonl`: Test data for the reward model
   - `train_data.jsonl`: Training data for the reward model
   - `trainset_reward_llama.json`: Training data compatible with LLaMA-Factory
3. **Agent Data**: Used for training custom models for the Proactive Agent.

```mermaid
graph LR
    subgraph "Data Types"
        TD["TestData"]
        RD["RewardData"]
        AD["AgentData"]
    end
    
    TD -->|"Used for"| PB["ProactiveBench"]
    RD -->|"Used for"| RM["RewardModel"]
    AD -->|"Used for"| PA["ProactiveAgent"]
    
    RD -->|"Components"| TD1["test_data.jsonl"]
    RD -->|"Components"| TD2["train_data.jsonl"]
    RD -->|"Components"| TD3["trainset_reward_llama.json"]
```

Sources: [dataset/README.md:7-11]()

## 2. Data Collection Process

### 2.1 Test Data Collection

Test data for ProactiveBench is collected from two sources:
1. Automatically generated data using environment simulation
2. Manually collected real-world user activities (with personal information removed)

The test data is stored in the ProactiveBench directory and is used for evaluating both the Reward Model and the Proactive Agent.

### 2.2 Reward and Agent Data Collection

Reward and Agent data collection involves a multi-step process:

1. **Scene Generation**: Creating scenarios for the environment gym
2. **Event Generation**: Using the gym to simulate events based on the scenes
3. **Annotation**: Human labeling of the generated events
4. **Processing**: Converting annotated data into training formats

```mermaid
graph TD
    subgraph "Data Collection Pipeline"
        SG["build_scenes.py"] -->|"Creates"| SC["new_scenes.yaml"]
        SC -->|"Input for"| EG["run_datagen.py"]
        EG -->|"Produces"| ED["Event Data (.jsonl)"]
        ED -->|"Annotated by"| HA["annotation/main.py"]
        HA -->|"Produces"| AD["Annotated Data"]
        AD -->|"Processed by"| CA["convert_annotations.py"]
        CA -->|"Creates"| TD1["test_data.jsonl"]
        CA -->|"Creates"| TD2["train_data.jsonl"]
        TD1 -->|"Used by"| BRT["build_reward_trainset.py"]
        TD2 -->|"Used by"| BRT
        BRT -->|"Creates"| LLMD["trainset_reward_llama.json"]
        
        ED -->|"Processed by"| BAT["build_agent_trainset.py"]
        BAT -->|"Creates"| ATD["agent_trainset.jsonl"]
    end
```

Sources: [dataset/README.md:65-106](), [dataset/README.md:35-60]()

## 3. Annotation Platform

The annotation platform is a web-based interface that enables human annotators to review event traces and corresponding agent responses, and provide judgments about which tasks were appropriate for the context.

### 3.1 Running the Annotation Platform

To run the annotation process:

1. Copy test data from ProactiveBench to `./dataset/annotation/data` folder
2. Run the annotation server:
   ```bash
   python dataset/annotation/main.py
   ```
3. Access the annotation interface at `http://localhost:7860`
4. Annotated data is saved in `./dataset/annotation/result`

### 3.2 Annotation Process

The annotation workflow consists of:

- Annotators log in with a password (default is `password`)
- Each annotator is assigned a UUID for identification
- The UI displays event traces and agent responses
- Annotators select tasks they favor or choose "Reject all" if no tasks are suitable
- After completing a trace, annotators click "next_trace" to get a new, unannotated trace

```mermaid
sequenceDiagram
    participant A as "Annotator"
    participant AP as "annotation/main.py"
    participant FS as "Filesystem"
    
    A->>AP: "Login with password"
    AP->>A: "Assign UUID, show event trace"
    A->>AP: "Select favorable tasks or 'Reject all'"
    AP->>FS: "Save annotation to ./annotation/result"
    A->>AP: "Click 'next_trace'"
    AP->>A: "Show new trace for annotation"
    Note over A,FS: "Process repeats until all traces are annotated"
```

Sources: [dataset/README.md:13-33]()

## 4. Building Training Datasets

After data collection and annotation, the data needs to be processed into training datasets for both the Reward Model and the Proactive Agent.

### 4.1 Building Reward Model Dataset

To build the dataset for the reward model:

1. Extract and filter the annotated data:
   ```bash
   cd dataset/annotation
   python convert_annotations.py
   ```
   This creates `test_data.jsonl` and `train_data.jsonl` in the `./dataset/reward_data` folder.

2. Build the trainset for the reward model:
   ```bash
   python build_reward_trainset.py
   ```
   
   Before running this script, configure the client settings:
   ```python
   client = openai.AsyncOpenAI(api_key="sk-xx", base_url="http://localhost:8000/v1/")
   model = "your_model_name"
   ```

3. The resulting dataset (`trainset_reward_llama.json`) can be used with LLaMA-Factory to train a reward model.

Sources: [dataset/README.md:35-60]()

### 4.2 Building Proactive Agent Dataset

Building the dataset for the Proactive Agent involves three steps:

1. **Build scenes for data generation**:
   ```bash
   python dataset/build_scenes.py --seedfile ./dataset/seedtask.yaml --savefile ./dataset/new_scenes.yaml
   ```
   This generates a new scene file `new_scenes.yaml` in the `./dataset` folder.

2. **Generate events with the GYM**:
   ```bash
   python dataset/run_datagen.py --scene_file ./dataset/new_scenes.yaml
   ```
   This generates events and stores them in `.jsonl` format in the `./dataset/agent_data` folder.

3. **Generate training data for the Proactive Agent**:
   ```bash
   python build_agent_trainset.py
   ```
   This creates `agent_trainset.jsonl` in the `./dataset/agent_data` folder.

Sources: [dataset/README.md:65-106]()

## 5. Data Flow in the ProactiveAgent System

The following diagram illustrates how the data collection and annotation subsystem fits into the overall ProactiveAgent system architecture:

```mermaid
graph TD
    subgraph "Data Collection & Annotation"
        DC["DataCollection"] -->|"Captures"| AP["AnnotationPlatform"]
        AP -->|"Produces"| AD["AnnotatedData"]
        AD -->|"convert_annotations.py"| RD["RewardData"]
        AD -->|"build_agent_trainset.py"| PAD["AgentData"]
    end
    
    subgraph "Training Components"
        RD -->|"Used by"| RMT["RewardModelTraining"]
        PAD -->|"Used by"| PAT["ProactiveAgentTraining"]
        RMT -->|"Produces"| RM["RewardModel"]
        PAT -->|"Produces"| PA["ProactiveAgent"]
    end
    
    subgraph "Evaluation System"
        TD["TestData"] -->|"Input to"| PB["ProactiveBench"]
        RM -->|"Evaluated in"| PB
        PA -->|"Evaluated in"| PB
        PB -->|"Generates"| EM["EvaluationMetrics"]
    end
    
    subgraph "Runtime System"
        RM -->|"Evaluates"| PA
        PA -->|"Actions"| UI["UserInterface"]
        UI -->|"Feedback"| PA
    end
```

Sources: [dataset/README.md]()

## 6. Data Directory Structure

The data in the ProactiveAgent system is organized in the following directory structure:

```
dataset/
├── annotation/
│   ├── data/           # Input test data for annotation
│   ├── result/         # Annotated data output
│   ├── main.py         # Annotation platform server
│   └── convert_annotations.py   # Process annotations
├── reward_data/
│   ├── test_data.jsonl      # Test data for reward model
│   ├── train_data.jsonl     # Training data for reward model
│   └── trainset_reward_llama.json  # LLaMA-Factory format
├── agent_data/
│   ├── [scene files]        # Generated scene configurations
│   ├── [event files].jsonl  # Generated events
│   └── agent_trainset.jsonl # Proactive Agent training data
├── build_reward_trainset.py # Script to build reward trainset
├── build_agent_trainset.py  # Script to build agent trainset
├── build_scenes.py          # Script to generate scenes
├── run_datagen.py           # Script to generate event data
└── seedtask.yaml            # Seed tasks for scene generation
```

This structure shows the organization of the data files and processing scripts in the ProactiveAgent data pipeline.

Sources: [dataset/README.md]()

---

# Page: Scene Generation

# Scene Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/README.md](dataset/README.md)
- [dataset/build_scenes.py](dataset/build_scenes.py)

</details>



## Purpose and Scope

Scene Generation is a critical part of the ProactiveAgent data pipeline that creates realistic scenarios for training and evaluating the agent. These scenarios provide the foundation for generating synthetic data that represents real-world situations where a proactive agent could offer assistance. This document covers the scene generation process, scene structure, and how to use the scene generator to create training data.

For information about how the generated scenes are used in data collection, see [Data Collection and Annotation](#5.1). For details on how this fits into the training pipeline, see [Environment Gym](#4.1).

Sources: [dataset/README.md:70-83](), [dataset/build_scenes.py]()

## Scene Generation Process Overview

Scene generation starts with seed tasks that serve as starting points for creating detailed, realistic scenarios. The system expands these seed tasks into complete scenes with rich contextual details through a series of prompt-based expansions using large language models.

```mermaid
flowchart TD
    subgraph "Inputs"
        ST["Seed Tasks (YAML)"]
    end
    
    subgraph "Scene Generation Process"
        LLM["Language Model (CodeLinker)"]
        ST --> |"Generate detailed description"| LLM
        LLM --> |"Iterative refinement"| SD["Scene Description"]
        SD --> |"Structure as JSON"| SS["Structured Scene"]
    end
    
    subgraph "Outputs"
        SS --> |"Write to YAML"| SC["Scene Configuration Files"]
        SC --> SJ["Scene_*.yaml files"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Scene Generation Diagram

Sources: [dataset/build_scenes.py:13-41](), [dataset/build_scenes.py:160-198]()

## Scene Structure

Each generated scene contains detailed information about the environment and the user, structured to provide a comprehensive context for the ProactiveAgent:

```mermaid
classDiagram
    class Scene {
        environment: Environment
        user: User
        agent: Agent
    }
    
    class Environment {
        theme: String
        description: String
        entities: List[String]
        agent_ops: List[String]
        events_example: List[String]
    }
    
    class User {
        goal: String
        description: String
        theme: String
    }
    
    class Agent {
    }
    
    Scene *-- Environment
    Scene *-- User
    Scene *-- Agent
```

Scene Structure Diagram

The scene components include:

1. **Environment**:
   - **Theme**: A concise descriptor of the scene (e.g., "Software Development", "Email Management")
   - **Description**: Detailed description of the scene setting
   - **Entities**: Objects, tools, or elements involved in the scene
   - **Agent Operations**: Available actions the agent can perform
   - **Events Example**: Sample events that might occur in this scene

2. **User**:
   - **Goal**: The specific task the user aims to accomplish
   - **Description**: Details about the user's background, expertise, and preferences
   - **Theme**: Matches environment theme for consistency

3. **Agent**: Configuration for agent behavior (typically empty in scene generation, populated later)

Sources: [dataset/build_scenes.py:113-148](), [dataset/build_scenes.py:184-195]()

## Generation Algorithm

The scene generator uses a multi-stage approach with language models to iteratively build rich, detailed scenes:

```mermaid
sequenceDiagram
    participant SeedTask as "Seed Task"
    participant LLM as "Language Model"
    participant Scene as "Generated Scene"
    
    SeedTask->>LLM: Initial scene description prompt
    LLM->>Scene: Generate basic description
    
    Scene->>LLM: Task generation prompt
    LLM->>Scene: Add user tasks & characteristics
    
    Scene->>LLM: Entity generation prompt
    LLM->>Scene: Add entities & objects
    
    Scene->>LLM: Agent capabilities prompt
    LLM->>Scene: Define agent operations
    
    Scene->>LLM: Example events prompt
    LLM->>Scene: Generate sample events
    
    Scene->>LLM: Structured JSON prompt
    LLM->>Scene: Format as structured data
```

The Scene Generation Algorithm

The generation proceeds through six key stages:
1. **Initial Description**: Generates basic scene description from seed task
2. **Task Definition**: Creates user tasks and characteristics
3. **Entity Creation**: Identifies objects and entities in the scene
4. **Agent Capabilities**: Defines operations the agent can perform
5. **Example Events**: Generates sample events that could occur in the scene
6. **Structured Formatting**: Organizes everything into a consistent JSON structure

Sources: [dataset/build_scenes.py:43-157]()

## Using the Scene Generator

To generate scenes for training, follow these steps:

1. Prepare a seed task file in YAML format
2. Run the scene generator script
3. Use the generated scene files for event generation

### Command Line Usage

```bash
python dataset/build_scenes.py --seedfile ./dataset/seedtask.yaml --savefile ./dataset/new_scenes.yaml
```

Parameters:
- `--seedfile`: Path to the seed task file
- `--savefile`: Path where the combined scene file will be saved

### Output Files

The scene generator produces:

1. A combined YAML file with all scenes (`new_scenes.yaml`)
2. Individual scene configuration files in `dataset/agent_data/` named `scene_*.yaml`
3. These files will be used by the GYM to generate events

Sources: [dataset/README.md:78-80](), [dataset/build_scenes.py:198-201]()

## Seed Task Format

Seed tasks provide the initial context from which the scene generator builds complete scenarios. They are structured in YAML format:

```yaml
Scene Type:
  tasks:
    - "Seed task description 1"
    - "Seed task description 2"
  sample_events:
    - "Example event 1"
    - "Example event 2"
    # More sample events
```

Where:
- `Scene Type`: A category label for the scene (e.g., "Software Development")
- `tasks`: List of initial task descriptions that serve as starting points
- `sample_events`: Example events used to guide the generation of realistic events

Sources: [dataset/build_scenes.py:160-166](), [dataset/build_scenes.py:102-106]()

## Integration with the Data Pipeline

Scene generation is the first step in a three-phase process for creating training data for the Proactive Agent:

```mermaid
graph TD
    subgraph "1. Scene Generation"
        ST["Seed Tasks (seedtask.yaml)"]
        ST --> |"build_scenes.py"| SC["Scene Configs (scene_*.yaml)"]
    end
    
    subgraph "2. Event Generation"
        SC --> |"run_datagen.py"| EV["Events (*.jsonl)"]
    end
    
    subgraph "3. Training Data Creation"
        EV --> |"build_agent_trainset.py"| TD["Agent Training Data (agent_trainset.jsonl)"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Data Pipeline Integration Diagram

After generating scenes:
1. Use `run_datagen.py` to generate events based on the scene configurations
2. Use `build_agent_trainset.py` to convert events into training data for the Proactive Agent

Sources: [dataset/README.md:68-104]()

## Example Scene Structure

Below is a simplified example of what a generated scene structure looks like:

```json
{
  "environment": {
    "theme": "Software Development",
    "description": "A software developer working on a Java project with multiple dependencies and complex code structure...",
    "entities": "Java IDE, source code files, terminal, browser with API documentation, code repository...",
    "agent_ops": "terminal_run(command), file.open(file_path), browser.search(query)...",
    "events_example": [
      "User opens file Main.java and stares at it for several minutes",
      "User searches for 'Java NullPointerException solutions'",
      "User tries to compile code but receives error message"
    ]
  },
  "user": {
    "goal": "Fix bugs in a Java application before an upcoming deadline",
    "description": "Mid-level Java developer with 3 years experience, familiar with Spring framework but new to microservices",
    "theme": "Software Development"
  },
  "agent": {}
}
```

This structure provides the foundation for generating synthetic events and training data for the ProactiveAgent.

Sources: [dataset/build_scenes.py:113-148]()

## Technical Implementation Details

The scene generator leverages the CodeLinker component to interact with language models for generating scene content. The main functions involved are:

1. **`update_inst`**: Updates messages with instructions and gets model responses
2. **`forward`**: The core function that executes the multi-stage generation process
3. **`main`**: Entry point that processes seed tasks and saves generated scenes

The implementation uses asynchronous processing with semaphores to efficiently generate multiple scenes in parallel:

```python
sem = asyncio.Semaphore(8)  # Limit concurrent API calls
```

Scene generation uses a system prompt that directs the model to create realistic, detailed, and consistent scenarios.

Sources: [dataset/build_scenes.py:18-26](), [dataset/build_scenes.py:28-41](), [dataset/build_scenes.py:160-201]()

## Next Steps

After generating scenes:

1. Run the GYM to generate events using the scene configurations:
   ```bash
   python dataset/run_datagen.py --scene_file ./dataset/new_scenes.yaml
   ```

2. Generate training data for the Proactive Agent:
   ```bash
   python build_agent_trainset.py
   ```

For more details on these steps, see [Environment Gym](#4.1) and [Data Collection and Annotation](#5.1).

Sources: [dataset/README.md:88-104]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agent/agentmodule.py](agent/agentmodule.py)
- [agent/main.py](agent/main.py)
- [dataset/agent_data/README.md](dataset/agent_data/README.md)

</details>



This development guide provides resources for developers looking to extend or modify the ProactiveAgent system. It covers the system architecture, development environment setup, and guides for extending the system with new tools and components. For information about installing and configuring the system for use, see [Getting Started](#2). For evaluation and training details, see [Training and Evaluation](#4).

## System Architecture for Developers

The ProactiveAgent system is structured around several core components that work together to monitor user activity, make proactive suggestions, and execute actions. Understanding these components and their interactions is essential for extending the system.

### Core Components and Code Organization

```mermaid
classDiagram
    class AgentCore {
        +CodeLinker cl
        +str model_name
        +List[Dict] contexts
        +add_new_event(event)
        +update_response(response)
        +update_feedback(feedback)
        +reflect(operations, screen_shot, remain_content)
        +generate_response(prompt)
        +summary_context()
    }
    
    class ActionListener {
        +ActivityWatchClient aw_client
        +List[str] chrome_apps
        +List[Dict] raw_events
        +List[Dict] event_data
        +List[Dict] file_watch_events
        +str text_content
        +start()
        +reset_data()
        +send_data()
        +push_event(event)
        +on_press(key)
        +on_release(key)
        +on_click(x, y, button, pressed)
        +on_move(x, y)
        +on_scroll(x, y, scrollx, scrolly)
    }
    
    class Trigger {
        <<Abstract>>
        +receive(*args, **kwargs)
        +send()
    }
    
    class Executor {
        +str model
        +str api_key
        +str base_url
        +receive(response, exec_args)
        +send()
    }
    
    class ToolRegister {
        +register_tools()
        +__getitem__(name)
    }
    
    class FastAPI {
        +endpoint("/")
        +endpoint("/search")
        +endpoint("/chat")
        +endpoint("/read")
        +endpoint("/rename_file")
    }
    
    Trigger <|-- Executor
    AgentCore --> CodeLinker : uses
    Executor --> FastAPI : calls tool APIs
    ActionListener --> AgentCore : sends events
    ToolRegister --> FastAPI : registers tools
```

Sources: [agent/agentmodule.py:63-171](). [agent/agentmodule.py:218-236](). [agent/agentmodule.py:755-927](). [agent/main.py:11-14]().

### Data Flow in the Development Context

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant AL as "ActionListener"
    participant AC as "AgentCore"
    participant CL as "CodeLinker"
    participant RM as "RewardModel"
    participant EX as "Executor"
    participant TS as "ToolServer"
    
    Dev->>AL: Extends/Modifies monitoring
    AL->>AC: send_data()
    AC->>CL: exec(model, messages)
    AC->>RM: Evaluate proposed action
    AC->>EX: Pass response
    EX->>TS: HTTP request to tool endpoint
    TS-->>EX: Tool execution result
    EX-->>Dev: Toast notification display
    
    Note over Dev,TS: Development primarily focuses on:<br/>1. Extending ActionListener for new events<br/>2. Adding new Tools to ToolServer<br/>3. Modifying Agent behavior via AgentCore
```

Sources: [agent/agentmodule.py:243-500](). [agent/agentmodule.py:96-156](). [agent/agentmodule.py:770-927](). [agent/main.py:54-129]().

## Development Environment Setup

### Prerequisites

To develop for the ProactiveAgent system, you need:

1. Python 3.8 or higher
2. ActivityWatch client installed
3. Required Python packages

### Configuration Setup

1. Create a `private.toml` configuration file by copying `example_config.toml`
2. Configure API keys and model settings in this file

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create private.toml from example_config.toml"]
    B --> C["Install dependencies"]
    C --> D["Start Tool Server (agent/main.py)"]
    D --> E["Start Agent"]
    
    subgraph "Development Workflow"
        F["Modify Code"] --> G["Test Changes"]
        G --> F
        G --> H["Commit Changes"]
    end
```

Sources: [agent/agentmodule.py:26-43](). [.gitignore:16-17]().

## Extending the System

### Adding New Tools

The ProactiveAgent system uses a tool registration system that allows developers to easily add new tools. The tools are exposed as FastAPI endpoints.

#### Tool Registration Process

1. Create a new tool function in the `register/tools/` directory
2. Register the tool in the `ToolRegister` class
3. Expose the tool as an endpoint in `agent/main.py`

```mermaid
flowchart LR
    A["Create Tool Function"] --> B["Register in ToolRegister"]
    B --> C["Add Endpoint in main.py"]
    C --> D["Update Agent Prompt to Use Tool"]
    
    subgraph "Tool Function Structure"
        E["Define Parameters"] --> F["Implement Logic"]
        F --> G["Return Result Dictionary"]
    end
```

Sources: [agent/main.py:12-13](). [agent/main.py:54-129]().

#### Example Tool Implementation

Here's the structure of a tool endpoint in the FastAPI server:

```
@app.get('/tool_name')
async def tool_name(param1: str, param2: Optional[str] = "default") -> Dict[str,str]:
    """
    Tool documentation with clear description of function and parameters.
    
    Args:
        param1 (str): Description of first parameter
        param2 (str, optional): Description of optional parameter. Defaults to "default".
        
    Returns:
        Dict[str,str]: Status and result information
    """
    try:
        result = toolreg["tool_name"](param1, param2)
        return {'status': 'success', 'result': result}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}
```

Sources: [agent/main.py:54-129]().

### Extending the Action Listener

To monitor new types of user activity, you can extend the ActionListener class:

1. Add new event handlers to the ActionListener class
2. Process and filter the events appropriately
3. Add the events to the event_data list using push_event()

#### Event Structure

Events should follow this structure:

```
{
    "from": "source_name",
    "type": "event_type",
    "time": timestamp,
    "data": {
        "key1": value1,
        "key2": value2
    }
}
```

Sources: [agent/agentmodule.py:243-754]().

## Testing and Debugging

### Testing Tools

1. Start the tool server: `python agent/main.py`
2. Test tools directly using HTTP requests to the server endpoints
3. Check the server logs for error messages

### Debugging the Agent

1. Use the logging module to add debug messages
2. Check for debug information in the console output
3. Inspect the event data and agent responses

## Platform-Specific Development

### Windows Development

The ProactiveAgent supports Windows through:
- Windows Toast notifications for user interaction
- Application registration for proper notification handling

Sources: [agent/agentmodule.py:50-55](). [agent/main.py:22-34]().

### macOS Development

For macOS, the system uses:
- Mac notifications client for user interaction
- Different event handling mechanisms

Sources: [agent/agentmodule.py:56-57](). [agent/agentmodule.py:862-927]().

## Development Best Practices

1. **Follow the existing code structure**: Maintain consistency with the existing codebase
2. **Document your code**: Write clear docstrings for all functions and classes
3. **Use typing annotations**: Maintain type hints for better code readability
4. **Handle exceptions properly**: Ensure tools and components gracefully handle errors
5. **Test cross-platform compatibility**: Test changes on both Windows and macOS if possible

## Implementing Custom Agent Behavior

To modify how the agent responds to user activity:

1. Adjust the `reflect` method in `AgentCore` to change decision-making logic
2. Modify the system prompt in `prompt.py` to adjust agent instructions
3. Implement custom filtering in `ActionListener` to change when the agent activates

```mermaid
flowchart TD
    A["User Activity"] --> B["ActionListener.send_data()"]
    B --> C["AgentCore.add_new_event()"]
    C --> D["AgentCore.reflect()"]
    D --> E["Execute Decision"]
    
    subgraph "Customization Points"
        F["1. Activity Filtering in ActionListener"] 
        G["2. Agent Logic in AgentCore.reflect()"]
        H["3. System Prompt in prompt.py"]
        I["4. Tool Implementation"]
    end
```

Sources: [agent/agentmodule.py:96-156](). [agent/agentmodule.py:500-510]().

## Data Collection and Handling

When extending the system to collect new types of user data:

1. Ensure user privacy is respected
2. Follow data minimization principles
3. Implement proper data storage and cleanup

Sources: [agent/agentmodule.py:318-321](). [.gitignore:1-26]().

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/channels.py](agent/channels.py)
- [agent/components.py](agent/components.py)
- [agent/constant.py](agent/constant.py)
- [agent/datamodel.py](agent/datamodel.py)

</details>



This document provides a detailed explanation of the ProactiveAgent system architecture for developers who want to understand, modify, or extend the codebase. It covers the core components, their interactions, communication channels, and data flow throughout the system.

For information about adding new tools to the system, see [Adding New Tools](#6.2).

## 1. High-Level Architecture Overview

The ProactiveAgent system follows an event-driven architecture built around several core components that communicate through a channel-based messaging system. The system supports both PC and Android environments, with specialized components for each platform.

```mermaid
graph TD
    subgraph "Core Components"
        BC["BasicComponent"] --> PA["Proactive Agent (DemoAgent)"]
        BC --> ENV["Environment (PCEnv/AndroidEnv)"]
        BC --> TRIG["Trigger"]
    end
    
    subgraph "Communication"
        CHAN["Channels System"] --> SC["AllChannels (sc)"]
        SC --> AGENT_CH["AgentChannels"]
        SC --> PC_CH["PCChannels"]
        SC --> ANDROID_CH["AndroidChannels"]
    end
    
    subgraph "External Integration"
        ENV --> AW["ActivityWatcher"]
        ENV --> EX["Executor"]
        PA --> CL["CodeLinker"]
    end
    
    CHAN --- BC
    PA --> TRIG
    ENV --> PA
```

Sources: [agent/components.py:1-577](), [agent/channels.py:1-72]()

## 2. Component Architecture

The system is built around a set of components that inherit from a base `BasicComponent` class. Each component serves a specific purpose in the system's operation.

### 2.1 Basic Component Structure

All major components in the system inherit from the `BasicComponent` class, which provides:
- Event processing capabilities
- Channel-based communication
- Access to the CodeLinker for LLM integration

```mermaid
classDiagram
    class BasicComponent {
        +name: str
        +sink: EventSink
        +cl: CodeLinker
        +setup()
        +gather(tags, return_dumper)
    }
    
    class DemoAgent {
        +env: str
        +memory: list
        +setup()
        +propose()
    }
    
    class PCEnv {
        +aw_client: ActivityWatchClient
        +chrome_apps: List[str]
        +interval_seconds: int
        +action_listener: ActionListener
        +executor: Executor
        +tools: List[Dict]
        +setup()
        +read_data()
        +execute()
    }
    
    class AndroidEnv {
        +client_count: int
        +server_host: str
        +server_port: int
        +tools: List[Dict]
        +setup()
        +handle_client()
    }
    
    class Trigger {
        +env: str
        +setup()
        +execute()
    }
    
    BasicComponent <|-- DemoAgent
    BasicComponent <|-- PCEnv
    BasicComponent <|-- AndroidEnv
    BasicComponent <|-- Trigger
```

Sources: [agent/components.py:70-97]()

### 2.2 Environment Components

The system supports two environment types: PC and Android. Each has its own specialized environment component.

#### PCEnv Component

The `PCEnv` component monitors user activity on a PC and provides this information to the agent:

- Monitors user activity using the ActivityWatcher client
- Collects keyboard, mouse, and file system events
- Sends observations to the agent at regular intervals
- Executes actions through the Executor

```mermaid
flowchart LR
    PCEnv["PCEnv"] --> AL["ActionListener"]
    PCEnv --> EX["Executor"]
    AL --> AW["ActivityWatchClient"]
    PCEnv -- "Sends observations" --> CHAN["Observation Channel"]
    PCEnv -- "Executes actions" --> TOOL["Tool Server"]
```

Sources: [agent/components.py:242-317]()

#### AndroidEnv Component

The `AndroidEnv` component manages communication with an Android device:

- Sets up a socket server to communicate with the Android client
- Receives observations from the device (screenshots, UI state)
- Sends actions to the device based on agent decisions
- Formats actions to match the Android client's expected format

```mermaid
flowchart LR
    AE["AndroidEnv"] -- "Socket Server" --> ANDROID["Android Client"]
    AE -- "Sends actions" --> WRITE["android.write Channel"]
    AE -- "Receives observations" --> OBS["Observation Channel"]
```

Sources: [agent/components.py:98-241]()

### 2.3 Agent Component

The `DemoAgent` component is responsible for proposing actions based on environment observations:

- Receives observations from the environment
- Uses the CodeLinker to interact with LLMs
- Proposes actions based on user context
- Sends execution commands to the Trigger

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Agent as DemoAgent
    participant RM as CodeLinker (LLM)
    participant Trigger as Trigger
    
    Env->>Agent: Observation (via sc.observation)
    Agent->>Agent: Lock sc.agent.propose channel
    Agent->>Agent: Get operations
    Agent->>Agent: Gather observations
    Agent->>RM: Request proposal
    RM->>Agent: Return AgentResponse
    Agent->>Agent: Add to sc.agent.propose
    Agent->>Agent: Add to sc.agent.execute
    Agent->>Trigger: Trigger execution (via channel)
```

Sources: [agent/components.py:319-397]()

### 2.4 Trigger Component

The `Trigger` component executes actions proposed by the agent:

- Listens for execution commands
- Formats operations for the target environment (PC or Android)
- Sends commands to the appropriate channel for execution

```mermaid
flowchart LR
    Trigger["Trigger"] -- "Listens on" --> EXECUTE["sc.agent.execute"]
    
    subgraph "PC Execution"
        Trigger -- "If PC env" --> PC_NOTIFY["sc.pc.notify"]
        PC_NOTIFY --> PC_ENV["PCEnv.execute()"]
    end
    
    subgraph "Android Execution"
        Trigger -- "If Android env" --> REFORMAT["reformat_action()"]
        REFORMAT --> ANDROID_WRITE["sc.android.write"]
        ANDROID_WRITE --> ANDROID_ENV["AndroidEnv socket"]
    end
```

Sources: [agent/components.py:398-576]()

## 3. Communication Architecture

The system uses a channel-based communication architecture to enable interactions between components.

### 3.1 Channel System

The communication system is built around a hierarchical channel structure defined in `channels.py`:

```mermaid
classDiagram
    class Channels {
        +prefix: str
    }
    
    class AllChannels {
        +agent: AgentChannels
        +pc: PCChannels
        +android: AndroidChannels
        +setup: ChannelTag
        +activity: ChannelTag
        +observation: ChannelTag
    }
    
    class AgentChannels {
        +propose: ChannelTag
        +operations: ChannelTag
        +execute: ChannelTag
    }
    
    class PCChannels {
        +notify: ChannelTag
        +feedback: ChannelTag
    }
    
    class AndroidChannels {
        +write: ChannelTag
        +read: ChannelTag
    }
    
    Channels <|-- AllChannels
    Channels <|-- AgentChannels
    Channels <|-- PCChannels
    Channels <|-- AndroidChannels
```

The system initializes a global `sc` (System Channels) instance of `AllChannels` that all components use for communication.

Sources: [agent/channels.py:1-72]()

### 3.2 Event Flow

The communication between components follows these primary flows:

1. **Environment to Agent**: Environment components send observations to the agent via the `sc.observation` channel
2. **Agent to Trigger**: The agent sends execution commands to the trigger via the `sc.agent.execute` channel
3. **Trigger to Environment**: The trigger sends formatted actions to the appropriate environment channel (`sc.pc.notify` or `sc.android.write`)

```mermaid
flowchart TD
    ENV["Environment (PCEnv/AndroidEnv)"] -- "sc.observation" --> AGENT["DemoAgent"]
    AGENT -- "sc.agent.propose" --> AGENT
    AGENT -- "sc.agent.execute" --> TRIGGER["Trigger"]
    TRIGGER -- "sc.pc.notify" --> PCENV["PCEnv"]
    TRIGGER -- "sc.android.write" --> ANDROIDENV["AndroidEnv"]
```

Sources: [agent/components.py:323-415]()

## 4. Data Models

The system uses well-defined data models to represent actions, observations, and responses.

### 4.1 Agent Response Model

The `AgentResponse` class defines the structure of responses from the agent:

```
class AgentResponse(BaseModel):
    Purpose: str 
    Thoughts: str 
    Proactive_Task: Optional[str] 
    Response: Optional[str] 
    Operation: Optional[str]
```

Sources: [agent/constant.py:12-18]()

### 4.2 Input/Output Models

The system defines specific models for user inputs and actions:

| Model | Description | Fields |
|-------|-------------|--------|
| Position | Represents a position on screen | coord_x, coord_y |
| Click | Represents a click action | pos (Position) |
| DualPoint | Represents swipe or drag actions | start, end, duration |
| Press | Represents button press actions | button ("back", "home", "enter") |
| Type | Represents text input | text |
| Stop | Represents task completion | state ("complete", "impossible") |

Sources: [agent/datamodel.py:1-26]()

## 5. Runtime Execution Flow

The overall runtime execution flow of the ProactiveAgent system follows this pattern:

```mermaid
sequenceDiagram
    participant ENV as Environment (PCEnv/AndroidEnv)
    participant AGENT as DemoAgent
    participant TRIGGER as Trigger
    participant EXECUTOR as Executor/Socket
    
    Note over ENV,EXECUTOR: System Initialization
    ENV->>ENV: setup()
    AGENT->>AGENT: setup()
    TRIGGER->>TRIGGER: setup()
    
    Note over ENV,EXECUTOR: Continuous Operation
    loop Observation Cycle
        ENV->>ENV: Collect activity/state
        ENV->>AGENT: Send observation
        AGENT->>AGENT: Process observation
        AGENT->>AGENT: Generate proposal
        AGENT->>TRIGGER: Send execution command
        TRIGGER->>TRIGGER: Format command for environment
        TRIGGER->>ENV: Send formatted command
        ENV->>EXECUTOR: Execute action
    end
```

During initialization, each component's `setup()` method is called to establish event listeners and prepare for operation. The system then enters a continuous cycle of observation, proposal, and action.

Sources: [agent/components.py:242-317](), [agent/components.py:319-397](), [agent/components.py:398-576]()

## 6. Integration Points

The ProactiveAgent system integrates with several external components:

### 6.1 Activity Watcher

The PCEnv component uses the Activity Watcher client to monitor user activity on desktop environments:

```mermaid
flowchart LR
    PCEnv["PCEnv"] -- "Initializes" --> ActionListener["ActionListener"]
    ActionListener -- "Uses" --> ActivityWatchClient["ActivityWatchClient"]
    ActionListener -- "Monitors" --> PC["PC Activity"]
```

Sources: [agent/components.py:242-272]()

### 6.2 CodeLinker

The system uses CodeLinker to interface with language models:

```mermaid
flowchart LR
    BC["BasicComponent"] -- "Initializes" --> CL["CodeLinker"]
    Agent["DemoAgent"] -- "Uses for proposals" --> CL
    CL -- "Interfaces with" --> LLM["LLM API"]
```

Sources: [agent/components.py:62-76]()

### 6.3 Tool Server

The PCEnv component interacts with a local tool server to execute actions:

```mermaid
flowchart LR
    PCEnv["PCEnv"] -- "Starts" --> ToolServer["Local Tool Server"]
    Executor["Executor"] -- "Calls" --> ToolServer
    ToolServer -- "Executes" --> Tools["Registered Tools"]
```

Sources: [agent/components.py:276-286]()

## 7. Configuration System

The ProactiveAgent system uses a configuration file system for initialization:

```mermaid
flowchart LR
    PrivateToml["private.toml"] -- "Loads" --> Config["CodeLinkerConfig"]
    Config -- "Configures" --> CL["CodeLinker"]
    CL -- "Used by" --> Components["System Components"]
```

The configuration file (`private.toml`) contains settings for the CodeLinker, API keys, and system parameters.

Sources: [agent/components.py:54-67]()

This architecture document provides a comprehensive overview of the ProactiveAgent system structure, communication patterns, and component interactions that should help developers understand and extend the system.

---

# Page: Adding New Tools

# Adding New Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/constant.py](agent/constant.py)
- [agent/datamodel.py](agent/datamodel.py)
- [agent/main.py](agent/main.py)
- [agent/register/tools/chat.py](agent/register/tools/chat.py)

</details>



## Purpose and Scope

This guide provides instructions for developers who want to extend the ProactiveAgent's capabilities by adding new tools. The ProactiveAgent system uses a tool-based architecture that allows the agent to perform various actions such as searching the web, chatting with language models, reading files, and renaming files. By adding new tools, you can expand the agent's functionality to handle additional tasks.

This document explains the tool architecture, how to create and register new tools, and how to expose them through the API server. For information about using existing tools, see [User Interaction](#3.4).

## Tool Architecture Overview

In the ProactiveAgent system, tools are functions that perform specific actions when invoked by the agent. These tools are registered with a `ToolRegister` class and exposed through a FastAPI server.

```mermaid
graph TD
    subgraph "Tool Architecture"
        PA["Proactive Agent"] --> |"Requests action"| EX["Action Executor"]
        EX --> |"Calls"| TS["Tool Server (FastAPI)"]
        TS --> |"Routes to"| TR["ToolRegister"]
        TR --> |"Dispatches to"| TF["Tool Functions"]
    end
    
    subgraph "Existing Tools"
        TF --> S["search()"]
        TF --> C["chat()"]
        TF --> R["read()"]
        TF --> RF["rename_file()"]
    end
    
    subgraph "New Tool"
        TF --> NT["your_new_tool()"]
        NT -.-> |"Register"| TR
        NT -.-> |"Expose via"| EP["API Endpoint"]
        EP -.-> TS
    end
```

### Tool Registration Flow

```mermaid
sequenceDiagram
    participant DF as "Developer Function"
    participant TD as "@toolwrapper Decorator"
    participant TR as "ToolRegister"
    participant TS as "Tool Server (main.py)"
    participant PA as "Proactive Agent"
    
    Note over DF: Define new tool function
    DF->>TD: Apply decorator with name & visibility
    TD->>TR: Register function with metadata
    Note over TS: Add endpoint that calls registered tool
    PA->>TS: Request tool execution
    TS->>TR: Look up tool by name
    TR->>DF: Execute tool function
    DF->>TS: Return result
    TS->>PA: Return response
```

Sources: [agent/main.py:1-132](), [agent/register/tools/chat.py:1-46](), [agent/constant.py:1-93]()

## Creating a New Tool

To create a new tool, you need to define a function and register it using the `@toolwrapper` decorator. Here's the process:

1. Create a new Python file in the `agent/register/tools/` directory for your tool
2. Import the toolwrapper decorator
3. Define your function with the appropriate parameters and documentation
4. Apply the `@toolwrapper` decorator with the tool name and visibility

### Tool Function Structure

Your tool function should follow these guidelines:

- Include clear docstrings that explain what the tool does, its parameters, and return values
- Handle errors gracefully and return an appropriate status
- Return a dictionary with at minimum a `status` key containing either `success` or `error`
- If an error occurs, include a `message` key with the error details

### Example Tool Implementation

Here's an example structure for a new tool function:

```python
from ..wrapper import toolwrapper

@toolwrapper(name="my_new_tool", visible=True)
async def my_new_tool(param1: str, param2: int = 0):
    """
    Description of what the tool does.
    
    Args:
        param1 (str): Description of param1
        param2 (int, optional): Description of param2. Defaults to 0.
        
    Returns:
        dict: Status dictionary with success or error information
    """
    try:
        # Implement tool functionality here
        result = some_operation(param1, param2)
        return {'status': 'success', 'data': result}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}
```

Sources: [agent/register/tools/chat.py:1-46]()

## Registering the Tool

Tools are automatically registered when the `@toolwrapper` decorator is applied to the function. The decorator takes two important parameters:

1. `name`: The name of the tool, which will be used to reference it in the system
2. `visible`: A boolean indicating whether the agent should be able to see and use this tool

The registration process adds the tool to the global `ToolRegister` instance, making it available for use by the agent.

Sources: [agent/register/tools/chat.py:12-16](), [agent/constant.py:5-7]()

## Exposing the Tool via API

After creating and registering your tool, you need to expose it via the FastAPI server in `agent/main.py`. This allows the agent to call your tool through an HTTP endpoint.

Here's how to add a new endpoint for your tool:

1. Open `agent/main.py`
2. Add a new route decorator with the appropriate HTTP method (typically GET or POST)
3. Define a function that calls your registered tool through the `toolreg` instance
4. Return the result from your tool

### Example API Endpoint

```python
@app.get('/my_new_tool')
async def my_new_tool_endpoint(param1: str, param2: int = 0) -> Dict[str, str]:
    """
    API endpoint for my_new_tool.
    
    Args:
        param1 (str): Description of param1
        param2 (int, optional): Description of param2. Defaults to 0.
        
    Returns:
        Dict[str, str]: Response dictionary
    """
    return await toolreg["my_new_tool"](param1, param2)
```

The API endpoint parameters should match those of your tool function. The `toolreg` instance is used to look up and call the registered tool by name.

Sources: [agent/main.py:54-68](), [agent/main.py:70-87](), [agent/main.py:89-110](), [agent/main.py:112-129]()

## Tool Integration Architecture

The following diagram shows how a new tool integrates with the existing system components:

```mermaid
graph TD
    subgraph "ProactiveAgent System"
        PA["Proactive Agent"] --> |"Detects need for action"| RM["Reward Model"]
        RM --> |"Evaluates action"| PA
        PA --> |"Executes approved action"| AT["Action Trigger"]
        AT --> |"Makes HTTP request"| TS["Tool Server (main.py)"]
    end
    
    subgraph "Tool Server Components"
        TS --> |"Routes to endpoint"| EP["API Endpoint"]
        EP --> |"Calls registered tool"| TR["ToolRegister"]
        TR --> |"Dispatches to"| TF["Tool Function"]
    end
    
    subgraph "External Systems"
        TF --> |"Interacts with"| EX["External Service/API"]
        TF --> |"Modifies"| FS["File System"]
        TF --> |"Opens"| WB["Web Browser"]
    end
    
    subgraph "New Tool Integration"
        TR --> NT["your_new_tool()"]
        NT --> |"Interacts with"| NS["New Service/System"]
    end
```

Sources: [agent/main.py:1-132](), [agent/register/tools/chat.py:1-46]()

## Testing Your New Tool

To test your new tool:

1. Start the tool server by running `python agent/main.py`
2. The server will run on `http://127.0.0.1:8000/`
3. Test your endpoint directly using a browser or a tool like curl: `curl http://127.0.0.1:8000/my_new_tool?param1=test&param2=123`
4. Test the tool through the Proactive Agent by running scenarios that would trigger its use

Make sure to handle various edge cases and error conditions in your tool implementation.

## Best Practices for Tool Development

### Function Design

1. **Asynchronous Functions**: Use `async def` for your tool functions to maintain non-blocking behavior
2. **Clear Parameter Types**: Use type hints for all parameters
3. **Default Values**: Provide sensible defaults for optional parameters
4. **Comprehensive Docstrings**: Include detailed descriptions, parameter explanations, and return value documentation

### Error Handling

1. **Try-Except Blocks**: Wrap your core functionality in try-except blocks
2. **Informative Error Messages**: Return clear error messages that help identify the problem
3. **Consistent Return Structure**: Always return a dictionary with at least a `status` key

### Tool Visibility

1. **Context-Specific Tools**: Consider when to make a tool visible or invisible to the agent
2. **Tool Categories**: Group related tools in the same file or module

### Tool Performance

1. **Timeout Handling**: Implement timeouts for external API calls
2. **Resource Cleanup**: Ensure resources are properly released when operations complete
3. **Caching**: Consider caching results for expensive operations

## Example Tools Reference

For reference, these are some existing tools in the system:

| Tool Name | Purpose | File Path |
|-----------|---------|-----------|
| search | Opens a web browser tab with search results | register/tools/browser.py |
| chat | Interacts with OpenAI's API to get AI responses | register/tools/chat.py |
| read | Reads file content from a specified path | register/tools/file.py |
| rename_file | Renames files in the workspace | register/tools/file.py |

You can examine these implementations as examples when creating your own tools.

Sources: [agent/main.py:54-68](), [agent/main.py:70-87](), [agent/main.py:89-110](), [agent/main.py:112-129](), [agent/register/tools/chat.py:1-46]()

## Conclusion

Adding new tools to the ProactiveAgent system allows you to expand its capabilities and enable it to perform more tasks on behalf of the user. By following the steps outlined in this guide, you can create well-structured, reliable tools that integrate seamlessly with the existing system architecture.

Remember to thoroughly test your tools and provide clear documentation to ensure they can be used effectively by the agent and maintained by other developers.