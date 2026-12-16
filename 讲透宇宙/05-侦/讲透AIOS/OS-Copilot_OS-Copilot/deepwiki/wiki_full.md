# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/release.md](docs/release.md)
- [docs/roadmap.md](docs/roadmap.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

OS-Copilot is an open-source framework for building generalist computer agents capable of automatically interfacing with comprehensive elements in an operating system. The framework provides a unified interface for app interactions in heterogeneous OS ecosystems including Linux and MacOS. FRIDAY, built using this framework, is a self-improving AI assistant capable of solving general computer tasks by interfacing with terminals, applications, files, and web services.

This document introduces the core concepts, architecture, and capabilities of the OS-Copilot framework and FRIDAY assistant. For detailed installation instructions, see [Installation & Setup](#1.2). For a beginner-friendly guide to running tasks, see [Quick Start Guide](#1.3).

Sources: [README.md:40-42](), [setup.py:12-13]()

## Key Components

The OS-Copilot framework consists of several interdependent components that work together to enable task execution:

```mermaid
graph TD
    User["User"] --> Frontend["Frontend Interface"]
    Frontend --> FridayAgent["FRIDAY Agent"]
    
    subgraph "OS-Copilot Framework"
        FridayAgent --> FridayPlanner["FridayPlanner"]
        FridayAgent --> FridayRetriever["FridayRetriever"]
        FridayAgent --> FridayExecutor["FridayExecutor"]
        FridayAgent --> ToolManager["ToolManager"]
        
        FridayPlanner --> LLM["Language Learning Model"]
        FridayRetriever --> LLM
        FridayExecutor --> LLM
        
        FridayExecutor --> EnvClass["Env System"]
        ToolManager --> ToolRepo["Tool Repository"]
        
        EnvClass --> PythonJupyterEnv["PythonJupyterEnv"]
        EnvClass --> ShellEnv["Shell"]
        EnvClass --> AppleScriptEnv["AppleScript"]
        
        ToolRepo --> BasicTools["Basic Tools"]
        ToolRepo --> APITools["API Tools"]
        ToolRepo --> GeneratedTools["Generated Tools"]
        
        FridayAgent --> SelfLearning["Self-Learning"]
        SelfLearning --> SelfLearner["SelfLearner"]
    end
    
    LLM --> OpenAI["OpenAI Models"]
    LLM --> OLLAMA["OLLAMA Models"]
    
    FridayAgent --> LightFRIDAY["Light FRIDAY"]
    LightFRIDAY --> FridayVision["FRIDAY Vision"]
    
    APITools --> BingSearch["Bing Search"]
    APITools --> WolframAlpha["Wolfram Alpha"]
```

**Core System Architecture Diagram**

Sources: [README.md:40-42]()

### Primary Components

1. **FRIDAY Agent**: The central orchestrator that processes user tasks through planning, retrieval, and execution phases.

2. **Planning System**: Decomposes complex tasks into manageable subtasks using LLM-based planning.

3. **Execution System**: Generates and executes code in appropriate environments, with self-refinement capabilities.

4. **Environment System**: Provides abstractions for executing code in different language environments.

5. **Tool Repository**: Stores and manages tools that FRIDAY can use to accomplish tasks.

6. **Self-Learning System**: Enables FRIDAY to improve itself by learning new tools and capabilities.

For more detailed information on these components, see [Core Components](#2).

Sources: [README.md:40-42](), [setup.py:12-13]()

## Execution Flow

The following diagram illustrates how tasks flow through the OS-Copilot system:

```mermaid
sequenceDiagram
    participant User
    participant FridayAgent as "FridayAgent"
    participant Planner as "FridayPlanner"
    participant Retriever as "FridayRetriever"
    participant ToolManager as "ToolManager"
    participant Executor as "FridayExecutor"
    participant LLM as "Language Model"
    participant Env as "Environment"
    
    User->>FridayAgent: run(task)
    
    FridayAgent->>Planner: planning(task)
    Planner->>LLM: decompose_task(task, tool_descriptions)
    LLM-->>Planner: subtasks list
    Planner-->>FridayAgent: subtasks
    
    loop For each subtask
        FridayAgent->>Retriever: retrieve_tool_name(subtask)
        Retriever->>ToolManager: similarity_search(subtask)
        ToolManager-->>Retriever: relevant tool names
        Retriever-->>FridayAgent: tool names
        
        FridayAgent->>Executor: executing(subtask, task)
        Executor->>LLM: generate_tool(task_name, description, tool_type)
        LLM-->>Executor: code, invocation
        Executor->>Env: execute_tool(code, invoke, node_type)
        Env-->>Executor: execution state
        Executor-->>FridayAgent: execution result
        
        alt Execution needs repair
            FridayAgent->>Executor: judge_tool(code, description, state)
            Executor->>LLM: critique_execution(code, state)
            LLM-->>Executor: judgment
            Executor-->>FridayAgent: judgment result
            
            FridayAgent->>Executor: repair_tool(code, critique)
            Executor->>LLM: generate_improved_code(code, critique)
            LLM-->>Executor: new code
            Executor-->>FridayAgent: repair result
        end
        
        alt Execution requires replanning
            FridayAgent->>Planner: replanning(subtask, reasoning)
            Planner->>LLM: replan_task(reasoning, subtask)
            LLM-->>Planner: new plan
            Planner-->>FridayAgent: new subtasks
        end
    end
    
    FridayAgent-->>User: task result
```

**Task Execution Flow Diagram**

Sources: [README.md:40-42]()

## Tool Management

Tools are fundamental to FRIDAY's capabilities. The Tool Management System oversees the storage, retrieval, and management of various tools:

```mermaid
graph TD
    User["User"] -->|"Adds Custom Tool"| ToolManagerScript["tool_manager.py script"]
    ToolManagerScript -->|"Registers"| ToolManager["ToolManager"]
    
    ToolManager -->|"Stores"| VectorDB["Vector Database"]
    ToolManager -->|"Manages"| ToolFiles["Tool Files"]
    ToolManager -->|"Updates"| ToolRegistry["generated_tools.json"]
    
    subgraph "Tool Types"
        BasicTools["Basic Tools"]
        APITools["API Tools"]
        GeneratedTools["Generated Tools"]
        UserTools["User-defined Tools"]
    end
    
    FridayAgent["FRIDAY Agent"] -->|"Retrieves tools"| ToolManager
    
    ToolManager -->|"Contains"| BasicTools
    ToolManager -->|"Contains"| APITools
    ToolManager -->|"Contains"| GeneratedTools
    ToolManager -->|"Contains"| UserTools
    
    ToolManager -->|"Semantic Search"| VectorDB
    VectorDB -->|"Returns"| RelevantTools["Relevant Tools"]
    
    ToolManager -->|"Embedding"| EmbedFunction["Embedding Function"]
    EmbedFunction -->|"OpenAI/OLLAMA"| EmbedModel["Embedding Model"]
```

**Tool Management System Diagram**

For more information about the tool repository and adding custom tools, see [Tool Repository](#3) and [Adding Custom Tools](#3.2).

Sources: [README.md:40-42]()

## Self-Learning Capabilities

OS-Copilot includes self-improvement mechanisms that allow FRIDAY to learn new skills through structured courses:

```mermaid
graph TD
    subgraph "Self-Learning System"
        SelfLearning["SelfLearning"]
        SelfLearner["SelfLearner"]
        CourseDesign["Course Design"]
        CourseExecution["Course Execution"]
        CoursePersistence["Course Storage"]
    end
    
    User["User"] -->|"Specifies Software/Package"| SelfLearning
    SelfLearning -->|"Designs Course"| SelfLearner
    SelfLearner -->|"Uses"| LLM["Language Learning Model"]
    LLM -->|"Returns"| CourseDesign
    
    SelfLearning -->|"Persists"| CoursePersistence
    CoursePersistence -->|"JSON Files"| CourseDir["courses directory"]
    
    SelfLearning -->|"Executes Lessons"| FridayAgent["FRIDAY Agent"]
    FridayAgent -->|"Executes"| CourseExecution
    CourseExecution -->|"Generates"| Tools["New Tools"]
    Tools -->|"Stored in"| ToolRepo["Tool Repository"]
    
    SelfLearning -->|"Continuous Learning"| ContinuousLearning["Iterative Improvement"]
    ContinuousLearning -->|"Updates"| CourseDesign
```

**Self-Learning System Diagram**

For more details on self-learning functionality, see [Self-Learning System](#2.5).

Sources: [README.md:40-42](), [docs/release.md:5]()

## Variants and Extensions

OS-Copilot provides several variants and extensions to meet different use cases:

1. **Light FRIDAY**: A lightweight version optimized for speed and simplicity.

2. **FRIDAY Vision**: An extension that enables FRIDAY to interact with graphical user interfaces, currently under active development.

For more information on these variants, see [Variants & Extensions](#5).

Sources: [README.md:36](), [docs/release.md:7]()

## System Requirements

- **Operating Systems**: Linux and MacOS (Windows support planned)
- **Python**: Version 3.10 or higher
- **API Keys**: OpenAI API key (for using OpenAI models)

The full list of dependencies can be found in the requirements.txt file.

Sources: [README.md:40-42](), [setup.py:35](), [requirements.txt:1-165]()

## Current Limitations

- Currently supports single-round conversations only (multi-round support is planned)
- May cause data loss or changes to system settings if not used carefully
- Limited to Linux and MacOS operating systems

For upcoming features and improvements, see the project roadmap.

Sources: [README.md:73](), [README.md:130-132](), [docs/roadmap.md:3-10]()

## Community and Support

The OS-Copilot project has an active community that provides support and contributes to ongoing development:

- Discord server for real-time discussions
- Twitter updates and demonstrations
- GitHub contributions

Sources: [README.md:115-118]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/release.md](docs/release.md)
- [docs/roadmap.md](docs/roadmap.md)
- [oscopilot/agents/friday_agent.py](oscopilot/agents/friday_agent.py)
- [oscopilot/modules/executor/friday_executor.py](oscopilot/modules/executor/friday_executor.py)
- [oscopilot/prompts/friday_pt.py](oscopilot/prompts/friday_pt.py)
- [oscopilot/tool_repository/__init__.py](oscopilot/tool_repository/__init__.py)
- [oscopilot/utils/config.py](oscopilot/utils/config.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page describes the high-level architecture of OS-Copilot, explaining the core components and how they interact to form a generalist computer agent system. For installation and setup instructions, see [Installation & Setup](#1.2), and for a quickstart guide, see [Quick Start Guide](#1.3).

## System Overview

OS-Copilot is an open-source framework designed to build generalist computer agents capable of automating tasks across different aspects of an operating system. At its core is the FRIDAY agent, which orchestrates various components to process user tasks, generate executable code, and interact with system resources.

```mermaid
graph TD
    subgraph "User Interface"
        User["User"] --> Query["Task Query"]
        Query --> FridayAgent["FridayAgent"]
    end

    subgraph "Core Components"
        FridayAgent --> Planner["FridayPlanner"]
        FridayAgent --> Retriever["FridayRetriever"] 
        FridayAgent --> Executor["FridayExecutor"]
        
        Planner --> LLM["Language Model"]
        Retriever --> LLM
        Executor --> LLM
        
        Retriever <--> ToolManager["Tool Manager"]
        ToolManager <--> ToolRepo[("Tool Repository")]
    end
    
    subgraph "Execution Environment"
        Executor --> EnvSystem["Environment System"]
        EnvSystem --> PythonEnv["Python/Jupyter Env"]
        EnvSystem --> ShellEnv["Shell Env"]
        EnvSystem --> AppleScriptEnv["AppleScript Env"]
    end
    
    subgraph "External Services"
        LLM <--> OpenAI["OpenAI API"]
        LLM <--> OLLAMA["OLLAMA"]
        ToolRepo <--> APIs["External APIs"]
    end
```

Sources:
- [README.md:41-42]()
- [oscopilot/agents/friday_agent.py:10-16]()
- [oscopilot/utils/config.py:11-16]()

## Component Architecture

The OS-Copilot system is organized into several key components that work together to process and execute user tasks.

### FRIDAY Agent

The `FridayAgent` is the central orchestrator that manages the entire task execution process. It initializes and coordinates the planner, retriever, and executor components, handling the overall flow from task planning to execution and refinement.

```mermaid
classDiagram
    class FridayAgent {
        +planner: FridayPlanner
        +retriever: FridayRetriever
        +executor: FridayExecutor
        +config: Config
        +run(task)
        +planning(task)
        +executing(tool_name, original_task)
        +self_refining(tool_name, execution_state)
        +judging(tool_name, state, code, description)
        +replanning(tool_name, reasoning)
        +repairing(tool_name, code, description, state, critique, status)
    }
```

Sources:
- [oscopilot/agents/friday_agent.py:10-27]()
- [oscopilot/agents/friday_agent.py:45-53]()

### Planning, Retrieval, and Execution System

These three core systems work together to decompose tasks, retrieve relevant tools, and execute the necessary code.

```mermaid
sequenceDiagram
    participant User
    participant FridayAgent as "FridayAgent"
    participant Planner as "Planner"
    participant Retriever as "Retriever"
    participant Executor as "Executor"
    participant LLM as "Language Model"
    participant Env as "Environment"
    
    User->>FridayAgent: run(task)
    FridayAgent->>Planner: planning(task)
    Planner->>LLM: decompose_task(task, tool_descriptions)
    LLM-->>Planner: subtasks list
    Planner-->>FridayAgent: return subtasks
    
    loop For each subtask
        FridayAgent->>Retriever: retrieve relevant tools
        Retriever-->>FridayAgent: tools list
        
        FridayAgent->>Executor: executing(subtask, task)
        Executor->>LLM: generate_tool(task_name, description, tool_type)
        LLM-->>Executor: code, invocation
        Executor->>Env: execute_tool(code, invoke, node_type)
        Env-->>Executor: execution state
        Executor-->>FridayAgent: execution result
        
        FridayAgent->>FridayAgent: self_refining(subtask, execution_state)
        alt Execution needs repair
            FridayAgent->>Executor: repair_tool(code, description, state)
            Executor->>LLM: generate improved code
            LLM-->>Executor: new code
            Executor-->>FridayAgent: repair result
        end
    end
    
    FridayAgent-->>User: task result
```

Sources:
- [oscopilot/agents/friday_agent.py:129-151]() (Planning)
- [oscopilot/agents/friday_agent.py:153-210]() (Execution)
- [oscopilot/agents/friday_agent.py:74-127]() (Self-refining)

### Environment System

The Environment System provides abstractions for executing code in different languages and contexts.

```mermaid
graph TD
    Executor["FridayExecutor"] --> EnvSystem["Environment System"]
    
    EnvSystem --> PythonEnv["PythonJupyterEnv"]
    EnvSystem --> ShellEnv["ShellEnv"]
    EnvSystem --> AppleScriptEnv["AppleScriptEnv"]
    
    PythonEnv --> JupyterKernel["Jupyter Kernel"]
    ShellEnv --> SubprocessEnv["Subprocess"]
    AppleScriptEnv --> SubprocessEnv
```

Sources:
- [oscopilot/modules/executor/friday_executor.py:84-105]()

### Tool Repository and Management

The Tool Repository stores and manages tools that can be used by the FRIDAY agent. Tools can be basic built-in tools, API tools for external services, or generated tools created during task execution.

```mermaid
graph TD
    ToolManager["ToolManager"] --> VectorDB[("Vector Database")]
    ToolManager --> Tools["Tool Storage"]
    
    Tools --> BasicTools["Basic Tools"]
    Tools --> APITools["API Tools"]
    Tools --> GeneratedTools["Generated Tools"]
    
    Retriever["FridayRetriever"] --> ToolManager
    Executor["FridayExecutor"] --> ToolManager
    
    subgraph "Tool Operations"
        Executor --> GenerateTools["Generate Tool"]
        Executor --> RepairTools["Repair Tool"]
        Executor --> StoreTools["Store Tool"]
    end
    
    StoreTools --> GeneratedTools
```

Sources:
- [oscopilot/modules/executor/friday_executor.py:273-304]()
- [oscopilot/tool_repository/__init__.py:1-2]()

## Execution Flow

The execution flow in OS-Copilot follows a specific process from receiving a user task to completing it through a series of steps.

```mermaid
flowchart TD
    Start["User submits task"] --> Init["Initialize FridayAgent"]
    Init --> Plan["Decompose task into subtasks"]
    Plan --> Loop["Process subtask queue"]
    
    Loop --> CheckQueue{{"Subtasks\nremaining?"}}
    CheckQueue -- Yes --> NextTask["Get next subtask"]
    CheckQueue -- No --> End["Return results to user"]
    
    NextTask --> Execute["Execute subtask"]
    Execute --> Refine["Self-refine execution"]
    
    Refine --> NeedsReplan{{"Needs\nreplanning?"}}
    NeedsReplan -- Yes --> Replan["Replan subtask"]
    Replan --> Loop
    
    NeedsReplan -- No --> TaskSuccess{{"Task\ncompleted?"}}
    TaskSuccess -- Yes --> StoreCheck{{"Python code with\nscore >= threshold?"}}
    StoreCheck -- Yes --> Store["Store tool in repository"]
    StoreCheck -- No --> UpdatePlan["Update plan with result"]
    Store --> UpdatePlan
    UpdatePlan --> Loop
    
    TaskSuccess -- No --> End
```

Sources:
- [oscopilot/agents/friday_agent.py:45-72]()
- [oscopilot/agents/friday_agent.py:74-127]()

## Self-Refinement Mechanism

One of the key features of OS-Copilot is its ability to self-refine and improve its execution through a built-in feedback loop.

```mermaid
graph TD
    Execute["Execute Tool"] --> Judging["Judge Execution"]
    Judging --> JudgeResult{{"Judge\nResult"}}
    
    JudgeResult -- "Complete" --> Success["Task Completed"]
    JudgeResult -- "Amend" --> Repair["Repair Tool"]
    JudgeResult -- "Replan" --> Replan["Replan Task"]
    
    Repair --> Retry["Re-execute Tool"]
    Retry --> Judging
    
    Repair -- "Max iterations\nreached" --> Failure["Task Failed"]
    
    Replan --> NewTasks["New Subtasks"]
```

Sources:
- [oscopilot/agents/friday_agent.py:212-238]() (Judging)
- [oscopilot/agents/friday_agent.py:240-261]() (Replanning)
- [oscopilot/agents/friday_agent.py:263-318]() (Repairing)

## Tool Management

Tools in OS-Copilot are managed through a dedicated Tool Manager component that handles storage, retrieval, and organization of tool code and descriptions.

```mermaid
graph TD
    GenerateTool["Generate Tool"] --> Execute["Execute Tool"]
    Execute --> Judge["Judge Tool"]
    
    Judge --> Judgment{{"Judgment"}}
    Judgment -- "Complete" --> ScoreCheck{{"Score ≥ threshold?"}}
    ScoreCheck -- Yes --> Store["Store Tool"]
    
    subgraph "Tool Storage Process"
        Store --> ExtractDesc["Extract Tool Description"]
        ExtractDesc --> SaveTool["Save Tool Info to JSON"]
        SaveTool --> AddTool["Add New Tool to Repository"]
    end
```

Sources:
- [oscopilot/modules/executor/friday_executor.py:273-304]()

## Prompts System

OS-Copilot relies heavily on a structured prompt system to communicate with the underlying language model. These prompts are organized into categories for different aspects of the system.

| Prompt Category | Purpose | Examples |
|----------------|---------|----------|
| `execute_prompt` | Prompts for code generation, execution, and repair | Code generation, tool invocation, error judgment |
| `planning_prompt` | Prompts for task planning and decomposition | Task decomposition, replanning |
| `retrieve_prompt` | Prompts for information retrieval | Finding relevant tools |
| `self_learning_prompt` | Prompts for system self-improvement | Designing learning courses |
| `text_extract_prompt` | Prompts for extracting information | Text data parsing |

Sources:
- [oscopilot/prompts/friday_pt.py:1-21]()
- [oscopilot/prompts/friday_pt.py:27-62]() (Examples of execute prompts)

## Configuration System

The configuration system in OS-Copilot is based on a singleton pattern to ensure consistent access to configuration settings throughout the application.

```mermaid
classDiagram
    class Config {
        -_instance: Config
        -parameters: dict
        +initialize(args)
        +get_parameter(key)
    }
    
    class setup_config {
        +Returns configuration
    }
    
    Config <-- setup_config: creates
```

Sources:
- [oscopilot/utils/config.py:11-44]()
- [oscopilot/utils/config.py:47-104]()

## API Integration

OS-Copilot includes mechanisms for integrating with external APIs, allowing the system to extend its capabilities beyond local operations.

```mermaid
graph TD
    ExecutorClass["FridayExecutor"] --> APITool["api_tool() method"]
    APITool --> ExtractPath["extract_API_Path()"]
    APITool --> GenerateDocs["generate_openapi_doc()"]
    
    APITool --> FormatPrompt["Format API Prompt"]
    FormatPrompt --> SendToLLM["Send to Language Model"]
    SendToLLM --> ExtractCode["Extract Python Code"]
    
    ExtractCode --> ExecuteTool["Execute Tool"]
```

Sources:
- [oscopilot/modules/executor/friday_executor.py:306-331]()

## Extension Points

OS-Copilot provides several ways to extend its functionality:

1. **Custom Tools**: Adding new tools to the tool repository
2. **Environment Extensions**: Supporting new execution environments
3. **LLM Providers**: Integration with different language model providers
4. **Self-Learning**: Enabling the system to improve through learning courses

Sources:
- [README.md:76-85]() (Tutorials mentioning extension points)
- [docs/roadmap.md:3-10]() (Planned extensions)

## System Requirements

OS-Copilot currently supports Linux and MacOS operating systems, with Python 3.10 as the required Python version. It utilizes a range of libraries for functionality, including:

- OpenAI API for language model access
- Jupyter for Python code execution
- Various Python libraries for different functionalities

Sources:
- [README.md:11]() (Python version requirement)
- [setup.py:7-36]() (Package setup and requirements)
- [requirements.txt:1-165]() (Detailed dependencies)

## Architecture Evolution

The OS-Copilot architecture continues to evolve, with recent improvements focusing on:

1. Environment flexibility
2. Tool format simplification
3. Support for additional language models
4. Front-end interface development
5. Visual capabilities through FRIDAY Vision

Sources:
- [docs/release.md:3-19]() (Release history)
- [docs/roadmap.md:3-24]() (Roadmap and completed features)

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env_template](.env_template)
- [README.md](README.md)
- [docs/release.md](docs/release.md)
- [docs/roadmap.md](docs/roadmap.md)
- [examples/LLAMA3/Readme.md](examples/LLAMA3/Readme.md)
- [examples/LLAMA3/test_llama3.py](examples/LLAMA3/test_llama3.py)
- [oscopilot/modules/base_module.py](oscopilot/modules/base_module.py)
- [oscopilot/tool_repository/manager/tool_manager.py](oscopilot/tool_repository/manager/tool_manager.py)
- [oscopilot/utils/llms.py](oscopilot/utils/llms.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and configuring the OS-Copilot framework. It covers system requirements, installation methods, environment configuration, and LLM integration options. For instructions on how to use OS-Copilot after installation, see [Quick Start Guide](#1.3).

## Prerequisites

Before installing OS-Copilot, ensure your system meets the following requirements:

- **Operating System**: macOS or Linux (Windows support is under development)
- **Python**: Version 3.10 or higher
- **Package Manager**: pip and/or conda
- **OpenAI API Key**: Required if using OpenAI models (optional if using local models)
- **Git**: For cloning the repository

Sources: [setup.py:35-36](), [README.md:11](), [docs/roadmap.md:5]()

## Installation Methods

### Option 1: Install from GitHub Repository (Recommended)

This method provides the most up-to-date version with all features:

```bash
# Clone the repository
git clone https://github.com/OS-Copilot/OS-Copilot.git

# Navigate to the project directory
cd OS-Copilot

# Set up a conda environment (recommended)
conda create -n oscopilot_env python=3.10 -y
conda activate oscopilot_env

# Install the package and dependencies
pip install -e .
```

Sources: [README.md:46-60](), [setup.py:1-36]()

### Option 2: Install Using pip

For a simpler installation, you can use pip directly:

```bash
pip install os-copilot
```

Note: The PyPI version may sometimes lag behind the GitHub repository.

Sources: [setup.py:7-36]()

## Configuration

After installation, you need to configure OS-Copilot by setting up environment variables.

### Setting Up the Environment File

1. Create a `.env` file by copying the template:

```bash
cp .env_template .env
```

2. Edit the `.env` file with your preferred editor to configure the following:

```
MODEL_NAME="gpt-3.5-turbo-0125"    # Model name to use
MODEL_TYPE="OpenAI"                # Model provider (OpenAI or OLLAMA)
OPENAI_API_KEY=""                  # Your OpenAI API key
OPENAI_ORGANIZATION=""             # Optional: Your OpenAI organization
```

Sources: [README.md:62-66](), [.env_template:1-21](), [oscopilot/modules/base_module.py:11-12]()

## LLM Integration Options

OS-Copilot supports multiple LLM backends. Below are the configuration details for each option:

### Option 1: OpenAI API (Default)

For using OpenAI's models (like GPT-3.5 or GPT-4):

1. Obtain an API key from [OpenAI](https://platform.openai.com/)
2. Configure your `.env` file:

```
MODEL_NAME="gpt-3.5-turbo-0125"
MODEL_TYPE="OpenAI"
OPENAI_API_KEY="your-api-key-here"
OPENAI_ORGANIZATION="your-org-id-if-applicable"
```

Sources: [.env_template:1-4](), [oscopilot/utils/llms.py:10-15]()

### Option 2: Local LLM with OLLAMA

For using local open-source models like LLAMA3:

1. Install OLLAMA:
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

2. Start OLLAMA server:
```bash
ollama serve
```

3. Pull or run your preferred model:
```bash
ollama pull llama3
```

4. Configure your `.env` file:
```
MODEL_NAME="llama3"
MODEL_TYPE="OLLAMA"
MODEL_SERVER="http://localhost:11434"
EMBED_MODEL_TYPE="OLLAMA"
EMBED_MODEL_NAME="nomic-embed-text"
```

5. If you encounter API connection issues, run:
```bash
export NO_PROXY=localhost,127.0.0.1
```

Sources: [examples/LLAMA3/Readme.md:8-47](), [.env_template:11-21](), [oscopilot/utils/llms.py:73-97]()

## Installation Architecture

The following diagram illustrates the installation architecture and configuration flow for OS-Copilot:

```mermaid
flowchart TD
    subgraph "Installation Process"
        Clone["Clone Repository"]
        SetupEnv["Setup Python Environment"]
        InstallDeps["Install Dependencies"]
        ConfigEnv["Configure .env File"]
        Verify["Verify Installation"]
    end

    subgraph "Configuration Components"
        EnvFile[".env File"]
        APIKeys["API Keys"]
        ModelConfig["Model Configuration"]
        EmbeddingConfig["Embedding Configuration"]
    end

    subgraph "LLM Providers"
        OpenAI["OpenAI API"]
        OLLAMA["Local OLLAMA Server"]
    end

    Clone --> SetupEnv
    SetupEnv --> InstallDeps
    InstallDeps --> ConfigEnv
    ConfigEnv --> Verify

    ConfigEnv --> EnvFile
    EnvFile --> APIKeys
    EnvFile --> ModelConfig
    EnvFile --> EmbeddingConfig

    APIKeys --> OpenAI
    ModelConfig --> OpenAI
    ModelConfig --> OLLAMA
    EmbeddingConfig --> OpenAI
    EmbeddingConfig --> OLLAMA
```

Sources: [README.md:46-66](), [.env_template:1-21](), [oscopilot/utils/llms.py:20-133]()

## Component Integration

This diagram shows how the installation components integrate with the OS-Copilot system:

```mermaid
flowchart TD
    User["User"]
    EnvFile[".env File"]
    
    subgraph "OS-Copilot Core"
        BaseModule["BaseModule"]
        Environment["Env"]
        FRIDAY["FRIDAY Agent"]
    end
    
    subgraph "LLM Integration"
        LLMInterface["LLM Interface"]
        OpenAIClass["OpenAI Class"]
        OLLAMAClass["OLLAMA Class"]
    end
    
    subgraph "External Services"
        OpenAIAPI["OpenAI API"]
        OLLAMAServer["OLLAMA Server"]
    end
    
    subgraph "Tool Management"
        ToolManager["ToolManager"]
        VectorStore["Vector Database"]
        EmbeddingFunction["Embedding Function"]
    end
    
    User -->|"Installs & Configures"| EnvFile
    EnvFile -->|"Loads Configuration"| BaseModule
    EnvFile -->|"Configures"| LLMInterface
    EnvFile -->|"Configures"| ToolManager
    
    BaseModule -->|"Initializes"| Environment
    BaseModule -->|"Initializes"| LLMInterface
    
    LLMInterface -->|"Uses"| OpenAIClass
    LLMInterface -->|"Uses"| OLLAMAClass
    
    OpenAIClass -->|"Calls"| OpenAIAPI
    OLLAMAClass -->|"Calls"| OLLAMAServer
    
    ToolManager -->|"Uses"| VectorStore
    ToolManager -->|"Uses"| EmbeddingFunction
    EmbeddingFunction -->|"Uses"| OpenAIAPI
    EmbeddingFunction -->|"Uses"| OLLAMAServer
    
    FRIDAY -->|"Uses"| BaseModule
    FRIDAY -->|"Uses"| ToolManager
```

Sources: [oscopilot/modules/base_module.py:14-26](), [oscopilot/tool_repository/manager/tool_manager.py:52-83](), [oscopilot/utils/llms.py:20-134]()

## System Requirements

The following table outlines the specific requirements for running OS-Copilot:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python | 3.10+ | Required for all installations |
| RAM | 4GB+ | More recommended for large models |
| Disk Space | 500MB+ | Additional space needed for OLLAMA models |
| Internet Connection | Required | For OpenAI API; optional for local models |
| Operating System | macOS or Linux | Windows support is in development |
| Dependencies | See requirements.txt | Automatically installed with pip |

Sources: [setup.py:35-36](), [requirements.txt:1-165]()

## Verifying Your Installation

To verify that OS-Copilot has been installed correctly, run the quick start script:

```bash
python quick_start.py
```

This will start the FRIDAY agent which should process a simple task if everything is configured correctly.

Sources: [README.md:68-73]()

## Optional API Services

The system supports several optional API services which provide additional functionality:

1. **Bing Search API**:
   - To enable web search capabilities, uncomment and configure the Bing Search API keys in `.env`

2. **Wolfram Alpha API**:
   - For mathematical and computational capabilities, uncomment and configure the Wolfram Alpha App ID in `.env`

Sources: [.env_template:6-9]()

## Troubleshooting

### Common Issues

1. **Connection errors with local OLLAMA**:
   ```bash
   export NO_PROXY=localhost,127.0.0.1
   ```

2. **Missing API key error**:
   - Ensure your `.env` file contains the appropriate API keys and is in the correct location
   - Verify the model type matches your configuration (OpenAI or OLLAMA)

3. **Dependency conflicts**:
   - Use a fresh conda environment to avoid conflicts with existing packages

Sources: [examples/LLAMA3/Readme.md:44-47](), [oscopilot/utils/llms.py:125-133]()

## Next Steps

Once you have completed the installation and setup, refer to the [Quick Start Guide](#1.3) to begin using OS-Copilot.

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [docs/release.md](docs/release.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/source/conf.py](docs/source/conf.py)
- [oscopilot/utils/schema.py](oscopilot/utils/schema.py)
- [oscopilot/utils/test_new_llms.py](oscopilot/utils/test_new_llms.py)
- [quick_start.py](quick_start.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides a beginner-friendly introduction to running your first tasks with the OS-Copilot framework and FRIDAY agent. You'll learn how to set up a basic environment, run a simple task, and understand the fundamental workflow. For more detailed installation instructions, see [Installation & Setup](#1.2).

## Prerequisites

Before starting with OS-Copilot, ensure you have:

- Python 3.10 installed
- Git installed
- OpenAI API key (or access to other supported LLMs)
- Linux or macOS operating system (Windows support is in development)

Sources: [README.md:10-11](), [setup.py:35-35]()

## Installation Steps

Follow these simple steps to install OS-Copilot:

1. **Clone the Repository**
   ```bash
   git clone https://github.com/OS-Copilot/OS-Copilot.git
   ```

2. **Set Up Python Environment**
   ```bash
   conda create -n oscopilot_env python=3.10 -y
   conda activate oscopilot_env
   ```

3. **Install Dependencies**
   ```bash
   cd OS-Copilot
   pip install -e .
   ```

4. **Configure API Key**
   ```bash
   cp .env_template .env
   ```
   Then edit the `.env` file to add your OpenAI API key.

Sources: [README.md:44-66]()

## Running Your First Task

OS-Copilot provides a simple script to get started quickly:

```bash
python quick_start.py
```

By default, this runs a sample task. You can specify your own task by adding the `--query` parameter:

```bash
python quick_start.py --query "Find all PDF files in my Documents folder and list them"
```

Sources: [README.md:68-71](), [quick_start.py:1-11]()

## Understanding the Basic Workflow

When you run a task with FRIDAY, several key components work together:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "FridayAgent" as Agent
    participant "Planner" as FP
    participant "Retriever" as FR
    participant "Executor" as FE
    participant "ToolManager" as TM
    participant "LLM" as LLM

    User->>Agent: task request
    Agent->>FP: planning(task)
    FP->>LLM: decompose task
    LLM-->>FP: subtasks
    FP-->>Agent: subtasks list
    
    loop For each subtask
        Agent->>FR: retrieve relevant tools
        FR->>TM: query tool repository
        TM-->>FR: matching tools
        FR-->>Agent: tool recommendations
        
        Agent->>FE: execute(subtask)
        FE->>LLM: generate code
        LLM-->>FE: executable code
        FE->>FE: run in appropriate environment
        FE-->>Agent: execution result
    end
    
    Agent-->>User: final result
```

This diagram shows how your task flows through the FRIDAY agent system. First, the planner breaks down your complex task into smaller subtasks. For each subtask, the retriever finds relevant tools, and the executor generates and runs code to complete the task.

Sources: [quick_start.py:3-11]()

## Core Components in Quick Start

The basic execution involves these key components:

```mermaid
graph TD
    subgraph "Quick Start Components"
        User["User Input"] --> QuickStart["quick_start.py"]
        QuickStart --> Agent["FridayAgent"]
        
        Agent --> Planner["FridayPlanner"]
        Agent --> Retriever["FridayRetriever"]
        Agent --> Executor["FridayExecutor"]
        Agent --> ToolMgr["ToolManager"]
        
        Planner --> LLM["Language Model"]
        Retriever --> LLM
        Executor --> LLM
        
        Executor --> Env["Environments"]
        ToolMgr --> Tools["Tool Repository"]
    end
    
    Env --> PythonEnv["PythonJupyterEnv"]
    Env --> ShellEnv["ShellEnv"]
    Env --> AppleScript["AppleScriptEnv"]
    
    classDef core stroke-width:2px;
    class Agent,Planner,Retriever,Executor,ToolMgr core;
```

The quick_start.py script initiates these components:

```python
from oscopilot import FridayAgent
from oscopilot import ToolManager
from oscopilot import FridayExecutor, FridayPlanner, FridayRetriever
from oscopilot.utils import setup_config, setup_pre_run

args = setup_config()
if not args.query:
    args.query = "Copy any text file located in the working_dir/document directory that contains the word 'agent' to a new folder named 'agents' "
task = setup_pre_run(args)
agent = FridayAgent(FridayPlanner, FridayRetriever, FridayExecutor, ToolManager, config=args)
agent.run(task=task)
```

Sources: [quick_start.py:1-11]()

## Example Tasks

Here are some example tasks you can try:

| Task Type | Example Command |
|-----------|--------------------|
| File Operations | `python quick_start.py --query "Create a directory called 'data' and move all CSV files into it"` |
| Data Analysis | `python quick_start.py --query "Find all Python files in this project and count the lines of code"` |
| Web Search | `python quick_start.py --query "Search for recent news about AI and save it to a text file"` |
| System Information | `python quick_start.py --query "Show me system information and save it to a file called system_info.txt"` |

## Environment States

When FRIDAY executes a task, it captures environment states to track progress and handle errors:

```mermaid
graph TD
    ExecutionState["ExecutionState"] --> EnvState["EnvState"]
    ExecutionState --> NodeType["node_type"]
    ExecutionState --> Description["description"]
    ExecutionState --> Code["code"]
    ExecutionState --> Result["result"]
    
    EnvState --> Command["command[]"]
    EnvState --> ExecResult["result"]
    EnvState --> Error["error"]
    EnvState --> PWD["pwd"]
    EnvState --> LS["ls"]
```

These execution and environment states help FRIDAY understand the execution context and troubleshoot issues if commands fail.

Sources: [oscopilot/utils/schema.py:45-76]()

## Next Steps

After you've successfully run your first task with FRIDAY, you can:

1. Learn about adding custom tools to FRIDAY - see [Adding Custom Tools](#3.2)
2. Explore how to use the planning system - see [Planning System](#2.2)
3. Understand how the execution system works - see [Execution System](#2.3)
4. Try out FRIDAY's self-learning capabilities - see [Self-Learning System](#2.5)

Sources: [README.md:76-85]()

## Troubleshooting

If you encounter issues:

- Check that your OpenAI API key is correctly set in the `.env` file
- Ensure you have all the required dependencies installed
- Verify you're using Python 3.10
- Join the [Discord community](https://discord.com/invite/rXS2XbgfaD) for support

Remember that OS-Copilot is still in development, and some features may be experimental. Currently, FRIDAY only supports single-round conversations, with multi-round dialogue support in development.

Sources: [README.md:73-73](), [README.md:117-118](), [docs/roadmap.md:6-6]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/release.md](docs/release.md)
- [docs/roadmap.md](docs/roadmap.md)
- [oscopilot/agents/friday_agent.py](oscopilot/agents/friday_agent.py)
- [oscopilot/modules/executor/friday_executor.py](oscopilot/modules/executor/friday_executor.py)
- [oscopilot/prompts/friday_pt.py](oscopilot/prompts/friday_pt.py)
- [oscopilot/tool_repository/__init__.py](oscopilot/tool_repository/__init__.py)
- [oscopilot/utils/config.py](oscopilot/utils/config.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides an overview of the main components that make up the OS-Copilot system. It describes the architectural building blocks, their responsibilities, and how they interact to enable the system's functionality. For details about specific components, see their dedicated pages: [FRIDAY Agent](#2.1), [Planning System](#2.2), [Execution System](#2.3), [Environment System](#2.4), and [Self-Learning System](#2.5).

## System Architecture Overview

OS-Copilot is designed as a modular system where specialized components work together to create an agent capable of understanding, planning, and executing complex tasks in an operating system environment. The core architecture follows a pipeline-based approach where a task flows from planning to execution with retrieval mechanisms to find appropriate tools.

```mermaid
flowchart TB
    subgraph "OS-Copilot Core Components"
        FridayAgent["FridayAgent"]
        Planner["FridayPlanner"]
        Retriever["FridayRetriever"]
        Executor["FridayExecutor"]
        ToolManager["ToolManager"]
        Env["Environment System"]
        LLM["Language Model Interface"]
        SL["Self-Learning System"]
        
        FridayAgent --> Planner
        FridayAgent --> Retriever
        FridayAgent --> Executor
        
        Planner --> LLM
        Retriever --> LLM
        Executor --> LLM
        
        Retriever --> ToolManager
        Executor --> ToolManager
        Executor --> Env
        
        FridayAgent --> SL
    end
    
    User["User"] --> FridayAgent
    FridayAgent --> Result["Task Result"]
```

Sources: [oscopilot/agents/friday_agent.py:10-127](), [README.md:1-152]()

## Component Relationships

The following diagram shows the core components and their key relationships, including initialization and data flow. This illustrates how the OS-Copilot system integrates these components to create a coherent agent system.

```mermaid
classDiagram
    class FridayAgent {
        +planner
        +retriever
        +executor
        +run(task)
        +planning(task)
        +executing(tool_name, original_task)
        +self_refining(tool_name, execution_state)
    }
    
    class FridayPlanner {
        +decompose_task(task, tool_descriptions)
        +replan_task(reasoning, tool_name, tool_descriptions)
        +sub_task_list
        +tool_node
    }
    
    class FridayRetriever {
        +retrieve_tool_name(task)
        +retrieve_tool_description_pair(tool_names)
        +retrieve_tool_code_pair(tool_names)
    }
    
    class FridayExecutor {
        +generate_tool(task_name, description, tool_type, pre_tasks_info, relevant_code)
        +execute_tool(code, invoke, node_type)
        +judge_tool(code, description, state, next_action)
        +repair_tool(code, description, tool_type, state, critique, pre_tasks_info)
        +store_tool(tool_name, code)
    }
    
    class ToolManager {
        +add_new_tool(tool_info)
        +exist_tool(tool_name)
        +get_tool_list()
    }
    
    class Environment {
        +step(language, code)
        +working_dir
    }
    
    class Config {
        +initialize(args)
        +get_parameter(key)
    }
    
    FridayAgent --> FridayPlanner: Uses
    FridayAgent --> FridayRetriever: Uses  
    FridayAgent --> FridayExecutor: Uses
    FridayRetriever --> ToolManager: Uses
    FridayExecutor --> ToolManager: Uses
    FridayExecutor --> Environment: Uses
    FridayAgent --> Config: Uses
```

Sources: [oscopilot/agents/friday_agent.py:10-127](), [oscopilot/modules/executor/friday_executor.py:12-530]()

## Key Components

### FRIDAY Agent

The FRIDAY Agent (`FridayAgent`) is the central orchestrator that coordinates all other components to execute tasks. It manages the workflow from task planning to execution and refinement.

Key responsibilities:
- Task decomposition and planning using the planning component
- Tool retrieval using the retrieval component
- Code execution via the execution component
- Self-refinement through an iterative process of execution, judgment, and repair

For more details on the FRIDAY Agent, see [FRIDAY Agent](#2.1).

Sources: [oscopilot/agents/friday_agent.py:10-42](), [oscopilot/agents/friday_agent.py:45-73]()

### Planning System

The Planning System (`FridayPlanner`) is responsible for breaking down high-level tasks into smaller, executable sub-tasks. It uses a language model to decompose tasks and manage the execution flow.

Key responsibilities:
- Task decomposition into a directed acyclic graph of sub-tasks
- Managing sub-task dependencies
- Replanning when execution encounters environmental issues

For more details, see [Planning System](#2.2).

Sources: [oscopilot/agents/friday_agent.py:129-151](), [oscopilot/prompts/friday_pt.py:312-401]()

### Retrieval System

The Retrieval System (`FridayRetriever`) is responsible for finding relevant tools and code snippets that can help accomplish a task or sub-task.

Key responsibilities:
- Finding relevant tool names based on task descriptions
- Retrieving tool descriptions and code for similar tasks
- Supporting the executor with relevant code examples

Sources: [oscopilot/agents/friday_agent.py:152-210]()

### Execution System

The Execution System (`FridayExecutor`) handles the generation and execution of code to accomplish tasks. It also includes facilities for judging execution success, repairing failed executions, and storing successful tools.

Key responsibilities:
- Generating executable code based on task descriptions
- Executing code in the appropriate environment
- Judging whether code executions successfully completed tasks
- Repairing code that failed to accomplish its task
- Storing successful tools for future use

For more details, see [Execution System](#2.3).

Sources: [oscopilot/modules/executor/friday_executor.py:12-42](), [oscopilot/modules/executor/friday_executor.py:32-126]()

### Tool Management

The Tool Manager (`ToolManager`) maintains a repository of tools that can be used to accomplish tasks. It provides facilities for storing, retrieving, and managing tools.

Key responsibilities:
- Storing and indexing tools with their descriptions and code
- Checking if tools already exist
- Providing relevant tools based on task descriptions

For more details, see [Tool Repository](#3) and [Tool Manager](#3.1).

Sources: [oscopilot/modules/executor/friday_executor.py:273-304](), [oscopilot/tool_repository/__init__.py:1-2]()

### Environment System

The Environment System provides abstractions for executing code in different programming languages and environments.

Key responsibilities:
- Executing Python/Jupyter code
- Running shell commands
- Executing AppleScript (on macOS)
- Capturing execution results and errors

For more details, see [Environment System](#2.4).

Sources: [oscopilot/modules/executor/friday_executor.py:84-129]()

### Self-Learning System

The Self-Learning System enables FRIDAY to learn new capabilities through a structured self-directed learning process.

Key responsibilities:
- Designing courses to learn new software or packages
- Executing lessons to acquire new skills
- Storing generated tools for future use

For more details, see [Self-Learning System](#2.5).

Sources: [oscopilot/utils/config.py:126-138](), [oscopilot/prompts/friday_pt.py:13-16]()

## Task Execution Flow

The following diagram illustrates the execution flow for a typical task, showing how the components interact during the execution process:

```mermaid
sequenceDiagram
    participant User
    participant FridayAgent as "FridayAgent"
    participant Planner as "Planning System"
    participant Retriever as "Retrieval System"
    participant Executor as "Execution System"
    participant ToolManager as "Tool Manager"
    participant Env as "Environment System"
    
    User->>FridayAgent: run(task)
    
    FridayAgent->>Planner: planning(task)
    Planner->>Planner: decompose_task(task, tool_descriptions)
    Planner-->>FridayAgent: sub_tasks_list
    
    loop For each sub_task
        FridayAgent->>Retriever: retrieve relevant tools
        Retriever->>ToolManager: search for tools
        ToolManager-->>Retriever: relevant tools
        Retriever-->>FridayAgent: tool_names, tool_descriptions
        
        FridayAgent->>Executor: execute sub_task
        Executor->>Executor: generate_tool(task_name, description, node_type)
        Executor->>Env: execute_tool(code, invoke, node_type)
        Env-->>Executor: execution_state
        Executor-->>FridayAgent: execution_state
        
        FridayAgent->>FridayAgent: self_refining(tool_name, execution_state)
        
        alt Execution failed
            FridayAgent->>Executor: judge_tool(code, description, state)
            Executor-->>FridayAgent: judgement
            
            alt Task needs repair
                FridayAgent->>Executor: repair_tool(code, description, ...)
                Executor->>Env: execute_tool(new_code, invoke, node_type)
                Env-->>Executor: new_execution_state
                Executor-->>FridayAgent: repairing_result
            else Task needs replanning
                FridayAgent->>Planner: replanning(tool_name, reasoning)
                Planner-->>FridayAgent: new_sub_tasks
            end
        end
        
        alt Tool is reusable (score >= threshold)
            FridayAgent->>Executor: store_tool(tool_name, code)
            Executor->>ToolManager: add_new_tool(tool_info)
        end
    end
    
    FridayAgent-->>User: Final result
```

Sources: [oscopilot/agents/friday_agent.py:45-127](), [oscopilot/agents/friday_agent.py:153-210](), [oscopilot/agents/friday_agent.py:212-238]()

## Configuration System

The Configuration System provides a centralized mechanism for managing system settings. It is implemented as a singleton class (`Config`) that can be accessed from anywhere in the codebase.

Key configuration parameters:
- `generated_tool_repo_path`: Path to the repository of generated tools
- `working_dir`: Directory where tasks are executed
- `max_repair_iterations`: Maximum number of attempts to repair a failed execution
- `score`: Threshold score for storing a tool in the repository

```mermaid
flowchart LR
    SetupConfig["setup_config()"]
    ConfigClass["Config Class"]
    Components["OS-Copilot Components"]
    
    SetupConfig -->|"initialize(args)"| ConfigClass
    ConfigClass -->|"get_parameter(key)"| Components
```

Sources: [oscopilot/utils/config.py:11-44](), [oscopilot/utils/config.py:47-104]()

## Dependencies and Requirements

OS-Copilot relies on various Python libraries to function, including:

| Category | Key Dependencies |
|----------|-----------------|
| Language Models | openai, tiktoken |
| Web and API | aiohttp, fastapi, httpx |
| Data Processing | numpy, pandas, pydantic |
| Vector Database | chromadb |
| Document Processing | beautifulsoup4, pdfminer.six, pdfplumber |
| Visualization | matplotlib, seaborn |
| Development | pytest, sphinx |

The system requires Python 3.10 or higher.

Sources: [requirements.txt:1-165](), [setup.py:1-36]()

## Roadmap and Development

OS-Copilot is under active development with several planned features:

- Windows support
- Multi-round dialogue
- Improved logging system
- Better test coverage
- New benchmarks for computer agents evaluation

Recent completed improvements include:
- New environment class design
- Simplified tool format
- Support for open-source models
- One-click self-directed learning

Sources: [docs/roadmap.md:1-24](), [docs/release.md:1-21]()

---

# Page: FRIDAY Agent

# FRIDAY Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [course_learning.py](course_learning.py)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/agent_doc/LearningModule.rst](docs/source/agent_doc/LearningModule.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [oscopilot/agents/friday2_agent.py](oscopilot/agents/friday2_agent.py)
- [oscopilot/agents/friday_agent.py](oscopilot/agents/friday_agent.py)
- [oscopilot/agents/self_learning.py](oscopilot/agents/self_learning.py)
- [oscopilot/modules/executor/friday_executor.py](oscopilot/modules/executor/friday_executor.py)
- [oscopilot/modules/learner/self_learner.py](oscopilot/modules/learner/self_learner.py)
- [oscopilot/prompts/friday_pt.py](oscopilot/prompts/friday_pt.py)
- [oscopilot/tool_repository/__init__.py](oscopilot/tool_repository/__init__.py)
- [oscopilot/tool_repository/generated_tools/generated_tools.json](oscopilot/tool_repository/generated_tools/generated_tools.json)
- [oscopilot/utils/config.py](oscopilot/utils/config.py)
- [oscopilot/utils/schema.py](oscopilot/utils/schema.py)
- [oscopilot/utils/test_new_llms.py](oscopilot/utils/test_new_llms.py)
- [oscopilot/utils/utils.py](oscopilot/utils/utils.py)
- [quick_start.py](quick_start.py)
- [working_dir/Invoices.xlsx](working_dir/Invoices.xlsx)

</details>



## Purpose and Scope

The FRIDAY Agent is the central orchestration component of the OS-Copilot framework. It coordinates the entire process of understanding user tasks, planning their execution, retrieving appropriate tools, executing code, and refining results when necessary. This document provides a technical overview of the FRIDAY Agent's architecture, execution flow, and core functionality.

For information about related components, see:
- Planning System [Planning System](#2.2)
- Execution System [Execution System](#2.3)
- Environment System [Environment System](#2.4)
- Tool Manager [Tool Manager](#3.1)

## Architecture Overview

FRIDAY Agent is implemented as a class that integrates multiple specialized modules for task planning, tool retrieval, execution, and refinement. It leverages Language Learning Models (LLMs) to generate and understand code, manages the execution flow, and enables self-improvement by learning from successful executions.

```mermaid
graph TD
    User[User] -->|"Submits Task"| FridayAgent["FridayAgent"]
    
    subgraph "FRIDAY Agent Core Components"
        FridayAgent -->|"Plan Task"| Planner["FridayPlanner"]
        FridayAgent -->|"Retrieve Tools"| Retriever["FridayRetriever"]
        FridayAgent -->|"Execute Code"| Executor["FridayExecutor"]
        FridayAgent -->|"Access Tools"| ToolManager["ToolManager"]
    end
    
    Planner -->|"Decompose Tasks"| LLM["Language Learning Model"]
    Retriever -->|"Find Relevant Tools"| ToolRepo["Tool Repository"]
    Executor -->|"Generate & Execute Code"| LLM
    
    Executor -->|"Run Code"| Environment["Execution Environment"]
    Environment -->|"Python/Jupyter"| PythonEnv["PythonJupyterEnv"]
    Environment -->|"Shell"| ShellEnv["Shell"]
    Environment -->|"AppleScript"| AppleScriptEnv["AppleScript"]
    
    ToolManager -->|"Store/Retrieve"| ToolRepo
    ToolRepo -->|"Contains"| BasicTools["Basic Tools"]
    ToolRepo -->|"Contains"| APITools["API Tools"]
    ToolRepo -->|"Contains"| GeneratedTools["Generated Tools"]
    
    FridayAgent -->|"Self-Improvement"| SelfRefining["Self-Refining"]
    SelfRefining -->|"Judge Results"| Judging["judging()"]
    SelfRefining -->|"Fix Issues"| Repairing["repairing()"]
    SelfRefining -->|"Create New Plan"| Replanning["replanning()"]
```

Sources:
- [oscopilot/agents/friday_agent.py:10-43]()
- [quick_start.py:1-11]()

## Class Structure

The `FridayAgent` class inherits from `BaseAgent` and manages various components that work together to accomplish user tasks:

```mermaid
classDiagram
    BaseAgent <|-- FridayAgent
    FridayAgent --> FridayPlanner: uses
    FridayAgent --> FridayRetriever: uses
    FridayAgent --> FridayExecutor: uses
    FridayAgent --> ToolManager: uses
    FridayAgent --> InnerMonologue: contains

    class FridayAgent {
        -config
        -planner
        -retriever
        -executor
        -score
        -task_status
        -inner_monologue
        +run(task)
        +planning(task)
        +executing(tool_name, original_task)
        +self_refining(tool_name, execution_state)
        +judging(tool_name, state, code, description)
        +repairing(tool_name, code, description, state, critique, status)
        +replanning(tool_name, reasoning)
    }
```

Sources:
- [oscopilot/agents/friday_agent.py:10-43]()
- [oscopilot/utils/schema.py:1-80]()

## Execution Flow

The FRIDAY Agent follows a systematic process to handle user tasks, coordinating between different components and applying self-refining techniques as needed.

```mermaid
sequenceDiagram
    participant User
    participant FridayAgent
    participant Planner
    participant Retriever
    participant Executor
    participant ToolManager
    
    User->>FridayAgent: run(task)
    activate FridayAgent
    
    FridayAgent->>Planner: planning(task)
    activate Planner
    Planner->>Retriever: retrieve_tool_name(task)
    Retriever-->>Planner: tool_names
    Planner->>Planner: decompose_task(task, tool_descriptions)
    Planner-->>FridayAgent: sub_tasks_list
    deactivate Planner
    
    loop For each sub_task in sub_tasks_list
        FridayAgent->>FridayAgent: executing(sub_task, original_task)
        activate FridayAgent
        FridayAgent->>Executor: execute code or answer question
        Executor-->>FridayAgent: execution_state
        deactivate FridayAgent
        
        FridayAgent->>FridayAgent: self_refining(sub_task, execution_state)
        activate FridayAgent
        alt If issues detected
            FridayAgent->>FridayAgent: judging(tool_name, state, code, description)
            
            alt If requires amendment
                FridayAgent->>FridayAgent: repairing(tool_name, code, description, state, critique, status)
            else If requires replanning
                FridayAgent->>FridayAgent: replanning(tool_name, critique)
                FridayAgent-->>FridayAgent: isReplan = true
            end
        end
        
        alt If successful Python execution with good score
            FridayAgent->>Executor: store_tool(tool_name, code)
        end
        deactivate FridayAgent
    end
    
    FridayAgent-->>User: Task completed
    deactivate FridayAgent
```

Sources:
- [oscopilot/agents/friday_agent.py:45-70]()
- [oscopilot/agents/friday_agent.py:153-210]()

## Key Methods

### Initialization and Task Execution

The FRIDAY Agent is initialized with several core components and configuration parameters:

```python
def __init__(self, planner, retriever, executor, Tool_Manager, config):
    # Initialize components and configuration
    self.planner = planner(prompt['planning_prompt'])
    self.retriever = retriever(prompt['retrieve_prompt'], tool_manager)
    self.executor = executor(prompt['execute_prompt'], tool_manager, config.max_repair_iterations)
```

The main execution flow is handled by the `run` method, which orchestrates the process of planning, execution, and refinement:

```python
def run(self, task):
    # Reset state
    self.planner.reset_plan()
    self.reset_inner_monologue()
    
    # Plan the task
    sub_tasks_list = self.planning(task)
    
    # Execute each subtask
    while self.planner.sub_task_list:
        sub_task = self.planner.sub_task_list.pop(0)
        execution_state = self.executing(sub_task, task)
        isTaskCompleted, isReplan = self.self_refining(sub_task, execution_state)
        
        # Handle results
        if isReplan: 
            continue
        if isTaskCompleted:
            # Task succeeded
        else:
            # Task failed after max repair attempts
            break
```

Sources:
- [oscopilot/agents/friday_agent.py:17-43]()
- [oscopilot/agents/friday_agent.py:45-70]()

### Planning and Task Decomposition

The `planning` method is responsible for breaking down a high-level task into manageable subtasks:

```python
def planning(self, task):
    retrieve_tool_name = self.retriever.retrieve_tool_name(task)
    retrieve_tool_description_pair = self.retriever.retrieve_tool_description_pair(retrieve_tool_name)
    
    # Decompose task into subtasks
    self.planner.decompose_task(task, retrieve_tool_description_pair)
    return self.planner.sub_task_list
```

This method leverages the retriever to find relevant tools and the planner to decompose the task into a sequence of executable subtasks.

Sources:
- [oscopilot/agents/friday_agent.py:126-151]()

### Execution Process

The `executing` method handles the execution of individual subtasks:

```python
def executing(self, tool_name, original_task):
    tool_node = self.planner.tool_node[tool_name]
    description = tool_node.description
    node_type = tool_node.node_type
    pre_tasks_info = self.planner.get_pre_tasks_info(tool_name)
    
    # Different execution paths based on node type
    if node_type == "Python":
        # Retrieve relevant code and execute Python code
    elif node_type == "QA":
        # Answer questions based on context
    elif node_type == "API":
        # Execute API calls
    else:
        # Execute other types of code (Shell, AppleScript)
    
    return ExecutionState(state, node_type, description, code, result, relevant_code)
```

This method adapts its behavior based on the type of subtask (Python, QA, API, Shell, etc.) and utilizes the executor to generate and run the appropriate code.

Sources:
- [oscopilot/agents/friday_agent.py:153-210]()

## Self-Refining Mechanism

One of the most powerful features of the FRIDAY Agent is its self-refining mechanism, which allows it to evaluate execution results, repair code when needed, and even replan tasks if the original approach isn't working.

```mermaid
graph TD
    Start["self_refining(tool_name, execution_state)"] -->|"Extract state information"| Analysis["Analyze execution state"]
    
    Analysis -->|"For code-based tasks"| Judging["judging(tool_name, state, code, description)"]
    Judging -->|"Status: Complete"| TaskComplete["Mark task as completed"]
    Judging -->|"Status: Amend"| Repair["repairing(tool_name, code, description, state, critique, status)"]
    Judging -->|"Status: Replan"| RePlan["replanning(tool_name, judgement.critique)"]
    
    Repair -->|"Status: Complete"| TaskComplete
    Repair -->|"Status: Replan"| RePlan
    Repair -->|"Status: Amend (after max retries)"| TaskFailed["Mark task as failed"]
    
    RePlan -->|"Generate new subtasks"| NewSubtasks["Set isReplan = true"]
    NewSubtasks --> Return["Return to run() loop"]
    
    TaskComplete -->|"If Python tool with good score"| StoreTool["Store tool in repository"]
    TaskComplete --> UpdatePlanner["Update planner with results"]
    TaskFailed --> Return
    UpdatePlanner --> Return
```

Sources:
- [oscopilot/agents/friday_agent.py:74-127]()

### Judgment and Repair

The `judging` method evaluates the execution of a tool:

```python
def judging(self, tool_name, state, code, description):
    tool_node = self.planner.tool_node[tool_name]
    next_action = tool_node.next_action
    critique, status, score = self.executor.judge_tool(code, description, state, next_action)
    return JudgementResult(status, critique, score)
```

The `repairing` method attempts to fix issues with the code:

```python
def repairing(self, tool_name, code, description, state, critique, status):
    trial_times = 0
    while (trial_times < self.executor.max_iter and status == 'Amend'):
        trial_times += 1
        new_code, invoke = self.executor.repair_tool(code, description, tool_node.node_type, state, critique, pre_tasks_info)
        code = new_code
        state = self.executor.execute_tool(code, invoke, tool_node.node_type)
        critique, status, score = self.executor.judge_tool(code, description, state, next_action)
        if status != 'Amend':
            break
    return RepairingResult(status, code, critique, score, result)
```

Sources:
- [oscopilot/agents/friday_agent.py:212-238]()
- [oscopilot/agents/friday_agent.py:260-318]()

### Replanning

When necessary, the agent can create a new plan to tackle the task differently:

```python
def replanning(self, tool_name, reasoning):
    relevant_tool_name = self.retriever.retrieve_tool_name(reasoning)
    relevant_tool_description_pair = self.retriever.retrieve_tool_description_pair(relevant_tool_name)
    self.planner.replan_task(reasoning, tool_name, relevant_tool_description_pair)
    return self.planner.sub_task_list
```

Sources:
- [oscopilot/agents/friday_agent.py:240-261]()

## Tool Storage and Learning

FRIDAY Agent has the ability to learn from successful executions by storing tools for future use:

```python
# In self_refining method
if node_type == 'Python' and isTaskCompleted and score >= self.score:
    self.executor.store_tool(tool_name, code)
    print("{} has been stored in the tool repository.".format(tool_name))
```

This mechanism allows the agent to build up a library of useful tools over time, enhancing its capabilities with each successful task execution.

Sources:
- [oscopilot/agents/friday_agent.py:116-118]()
- [oscopilot/modules/executor/friday_executor.py:273-304]()

## Configuration and Initialization

FRIDAY Agent is configured via a configuration object that specifies various parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| generated_tool_repo_path | Path to store generated tools | oscopilot/tool_repository/generated_tools |
| max_repair_iterations | Maximum number of repair attempts | 3 |
| score | Minimum score threshold for tool storage | 8 |
| working_dir | Working directory for execution | working_dir |

The agent is typically initialized as follows:

```python
agent = FridayAgent(FridayPlanner, FridayRetriever, FridayExecutor, ToolManager, config=args)
agent.run(task=task)
```

Sources:
- [oscopilot/utils/config.py:47-104]()
- [quick_start.py:1-11]()

## Integration with Self-Learning

FRIDAY Agent can be integrated with the self-learning system to enable continuous learning about specific software or packages:

```python
friday_agent = FridayAgent(FridayPlanner, FridayRetriever, FridayExecutor, ToolManager, config=args)
self_learning = SelfLearning(friday_agent, SelfLearner, ToolManager, args, TextExtractor)
self_learning.continuous_learning(software_name, package_name, demo_file_path)
```

This integration allows the agent to learn and improve its capabilities over time through dedicated learning sessions.

Sources:
- [course_learning.py:1-17]()
- [oscopilot/agents/self_learning.py:8-169]()

## Error Handling and Robustness

FRIDAY Agent incorporates several mechanisms to handle errors and ensure robustness:

1. **API Exception Mechanism**: Methods that interact with external APIs use a retry decorator to handle transient failures:
   ```python
   @api_exception_mechanism(max_retries=3)
   def generate_tool(self, task_name, task_description, tool_type, pre_tasks_info, relevant_code):
   ```

2. **Status Code Handling**: The agent tracks task status using a dedicated enum:
   ```python
   class TaskStatusCode(IntEnum):
       START = 1
       FAILED = 6
       COMPLETED = 7
   ```

3. **Try-Except Blocks**: Critical operations are wrapped in try-except blocks to prevent catastrophic failures:
   ```python
   try:
       self.planner.decompose_task(task, retrieve_tool_description_pair)
   except Exception as e:
       print("api call failed:", str(e))  
       return
   ```

Sources:
- [oscopilot/utils/utils.py:497-544]()
- [oscopilot/utils/schema.py:78-80]()
- [oscopilot/agents/friday_agent.py:142-150]()

## Summary

The FRIDAY Agent is the central orchestration component of OS-Copilot, responsible for coordinating the entire task execution process. It leverages specialized modules for planning, tool retrieval, execution, and self-refinement, and incorporates a powerful learning mechanism to improve over time. Through its sophisticated architecture and execution flow, it can handle a wide variety of tasks across different execution environments and adapt to failures through its self-refining capabilities.

---

# Page: Planning System

# Planning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/GAIA/run_GAIA.py](examples/GAIA/run_GAIA.py)
- [oscopilot/agents/friday_agent.py](oscopilot/agents/friday_agent.py)
- [oscopilot/modules/executor/friday_executor.py](oscopilot/modules/executor/friday_executor.py)
- [oscopilot/modules/planner/friday_planner.py](oscopilot/modules/planner/friday_planner.py)
- [oscopilot/prompts/friday_pt.py](oscopilot/prompts/friday_pt.py)
- [oscopilot/prompts/general_pt.py](oscopilot/prompts/general_pt.py)
- [oscopilot/tool_repository/__init__.py](oscopilot/tool_repository/__init__.py)
- [oscopilot/tool_repository/manager/api_server.py](oscopilot/tool_repository/manager/api_server.py)
- [oscopilot/utils/config.py](oscopilot/utils/config.py)

</details>



The Planning System is a core component of the OS-Copilot framework responsible for decomposing complex user tasks into manageable subtasks and organizing them into an optimized execution plan. It handles task analysis, dependency mapping, execution ordering, and adaptive replanning when execution encounters issues. This document explains the architecture and functionality of the Planning System, how it interacts with other components, and its role in orchestrating task execution within the OS-Copilot framework.

For information about the execution of these tasks, see [Execution System](#2.3).

## Architecture Overview

The Planning System is centered around the `FridayPlanner` class which manages the process of task decomposition and execution flow. It works closely with the FRIDAY Agent to handle task planning, replanning, and execution coordination.

### Core Components Diagram

```mermaid
graph TD
    subgraph "Planning System"
        FP["FridayPlanner"]
        TG["Tool Graph"]
        AN["Action Nodes"]
        TP["Topological Sorter"]
    end

    User["User"] -->|"Task Request"| FA["FridayAgent"]
    FA -->|"planning(task)"| FP
    FA -->|"replanning(tool_name, reasoning)"| FP
    
    FP -->|"Uses"| LLM["Language Learning Model"]
    FP -->|"decompose_task()"| TDec["Task Decomposition"]
    FP -->|"replan_task()"| TReplan["Task Replanning"]
    FP -->|"Creates"| TG
    FP -->|"Creates"| AN
    FP -->|"topological_sort()"| TP
    
    TDec -->|"Updates"| TG
    TReplan -->|"Updates"| TG
    TG -->|"Represents Dependencies"| AN
    TP -->|"Orders"| STO["Subtask Order"]
    
    FA -->|"executing(subtask)"| FE["FridayExecutor"]
    FE -->|"Gets Prerequisite Info"| FP
    
    STO -->|"Provides"| FA
```

Sources: [oscopilot/modules/planner/friday_planner.py:11-16](), [oscopilot/agents/friday_agent.py:10-15](), [oscopilot/agents/friday_agent.py:45-53]()

## Task Decomposition Process

Task decomposition is the primary function of the Planning System. It takes a complex user task and breaks it down into smaller, manageable subtasks with defined dependencies.

### Task Decomposition Workflow

```mermaid
sequenceDiagram
    participant FA as FridayAgent
    participant FP as FridayPlanner
    participant LLM as Language Model
    participant TG as Tool Graph
    
    FA->>FP: planning(task)
    FP->>FP: retrieve_tool_name(task)
    FP->>FP: retrieve_tool_description_pair(tool_names)
    FP->>LLM: decompose_task(task, tool_descriptions)
    Note over LLM: Analyzes task and determines<br/>required subtasks and dependencies
    LLM-->>FP: subtasks JSON with dependencies
    FP->>FP: extract_json_from_string(response)
    FP->>TG: create_tool_graph(decompose_json)
    Note over TG: Builds directed acyclic graph<br/>of subtask dependencies
    FP->>FP: topological_sort()
    Note over FP: Orders subtasks based on dependencies
    FP-->>FA: sub_task_list
```

Sources: [oscopilot/modules/planner/friday_planner.py:34-74](), [oscopilot/agents/friday_agent.py:129-151]()

### Task Decomposition Example

When the Planning System receives a task, it uses LLM-based reasoning to break it down into a series of subtasks with appropriate dependencies. For example, when given a task like "Move txt files containing 'agents' from 'document' folder to 'agents' folder", the decomposition might look like:

```json
{
    "retrieve_files": {
        "description": "For each txt file found in the 'document' folder, read its contents and see if they contain the word 'agents'. Record all txt file names containing 'agents' into a list and return to the next subtask.",
        "dependencies": [],
        "type": "Python"
    },
    "organize_files": {
        "description": "Based on the list of txt files returned by the previous subtask, write a shell command to move these files to the folder named 'agents'.",
        "dependencies": ["retrieve_files"],
        "type": "Shell"
    }
}
```

Sources: [oscopilot/prompts/friday_pt.py:332-351]()

## Task Types and Dependency Management

The Planning System supports various types of subtasks and manages their dependencies through a directed acyclic graph (DAG).

### Supported Task Types

| Task Type | Description | Use Cases |
|-----------|-------------|-----------|
| Python    | Tasks requiring complex data handling, analysis, or cross-platform functionality | Data processing, file operations, algorithm implementation |
| Shell     | Operating system-level tasks for quick file system operations | File management, system configuration, batch processing |
| AppleScript | Tasks specifically for macOS platform automation | Controlling Mac applications, system settings |
| API       | Tasks requiring interaction with external services | Web searches, retrieving external data |
| QA        | Tasks for answering questions or providing information | Information retrieval, explanations |

Sources: [oscopilot/prompts/friday_pt.py:327-331]()

### Dependency Graph Management

The Planning System represents task dependencies using a directed acyclic graph (DAG) where:

1. Each node represents a subtask
2. Directed edges represent dependencies between subtasks
3. A topological sort determines the execution order ensuring prerequisites are completed first

```mermaid
graph TD
    subgraph "Internal Representation"
        TN["tool_node Dictionary"] -->|"Stores"| AN["ActionNode Objects"]
        TG["tool_graph Dictionary"] -->|"Maps"| TD["Task Dependencies"]
        STL["sub_task_list"] -->|"Contains"| OT["Ordered Tasks"]
    end
    
    subgraph "Dependency Management Flow"
        CTG["create_tool_graph()"]
        ANT["add_new_tool()"]
        TS["topological_sort()"]
        GPTS["get_pre_tasks_info()"]
    end
    
    CTG -->|"Populates"| TN
    CTG -->|"Populates"| TG
    ANT -->|"Updates"| TN
    ANT -->|"Updates"| TG
    TG -->|"Input to"| TS
    TS -->|"Creates"| STL
    TN -->|"Used by"| GPTS
    TG -->|"Used by"| GPTS
```

Sources: [oscopilot/modules/planner/friday_planner.py:172-199](), [oscopilot/modules/planner/friday_planner.py:230-281]()

## Execution Flow Control

The Planning System controls the flow of execution by maintaining a sorted list of subtasks and tracking their dependencies and execution status.

### Execution Flow Process

```mermaid
sequenceDiagram
    participant FA as FridayAgent
    participant FP as FridayPlanner
    participant FE as FridayExecutor
    
    FA->>FA: run(task)
    FA->>FP: planning(task)
    FP-->>FA: sub_tasks_list
    
    loop For each subtask in sub_task_list
        FA->>FA: executing(subtask, task)
        Note over FA: Executes current subtask
        FA->>FA: self_refining(subtask, execution_state)
        
        alt Execution successful
            FA->>FP: update_tool(tool_name, result, status=True)
            Note over FP: Marks subtask as completed
        else Execution needs repair
            FA->>FA: repairing(tool_name, code, description, state, critique)
            Note over FA: Attempts to fix execution issues
        else Execution requires replanning
            FA->>FP: replanning(tool_name, reasoning)
            FP->>FP: replan_task(reasoning, tool_name)
            FP->>FP: add_new_tool(new_task_json, current_task)
            FP->>FP: topological_sort()
            FP-->>FA: new sub_task_list
        end
    end
```

Sources: [oscopilot/agents/friday_agent.py:45-73](), [oscopilot/agents/friday_agent.py:74-127]()

## Replanning Mechanism

When execution fails or encounters issues that can't be fixed by simple code repairs, the Planning System can adaptively replan the task execution.

### Replanning Process

```mermaid
graph TD
    subgraph "Replanning Flow"
        JT["judging(tool_name, state, code, description)"] -->|"Returns judgment"| SR["self_refining()"]
        SR -->|"status = 'Replan'"| RP["replanning(tool_name, reasoning)"]
        RP -->|"Calls"| RPT["replan_task()"]
        RPT -->|"Generates"| NTJ["New Task JSON"]
        NTJ -->|"Fed to"| ANT["add_new_tool()"]
        ANT -->|"Appends to"| TG["Tool Graph"]
        TG -->|"Input to"| TS["topological_sort()"]
        TS -->|"Updates"| STL["sub_task_list"]
    end
    
    subgraph "Critical Path"
        CP1["Tool execution fails with environmental issues"] -->|"Triggers"| CP2["Judgment determines replanning needed"]
        CP2 -->|"Initiates"| CP3["Request new plan from LLM"]
        CP3 -->|"Creates"| CP4["New tasks added to graph"]
        CP4 -->|"Results in"| CP5["Updated execution plan"]
    end
```

Sources: [oscopilot/agents/friday_agent.py:240-261](), [oscopilot/modules/planner/friday_planner.py:76-116]()

### Integration with the Larger OS-Copilot System

The Planning System is tightly integrated with other components of the OS-Copilot framework:

```mermaid
graph TD
    subgraph "OS-Copilot Framework"
        FA["FridayAgent"] -->|"Initializes"| FP["FridayPlanner"]
        FA -->|"Initializes"| FR["FridayRetriever"]
        FA -->|"Initializes"| FE["FridayExecutor"]
        
        FP -->|"Tool Dependencies"| TM["ToolManager"]
        FR -->|"Tool Retrieval"| TM
        FE -->|"Tool Execution"| TM
        
        FP -->|"Uses"| LLM["Language Learning Model"]
        FP -->|"Creates"| DAG["Dependency DAG"]
        
        FA -->|"Orchestrates Flow"| E["Execution Loop"]
        E -->|"Uses"| FP
        E -->|"Uses"| FR
        E -->|"Uses"| FE
    end
    
    subgraph "Environments"
        ENV["Env Class"]
        PY["PythonJupyterEnv"]
        SH["Shell"]
        AS["AppleScript"]
    end
    
    FE -->|"Executes via"| ENV
    ENV -->|"Manages"| PY
    ENV -->|"Manages"| SH
    ENV -->|"Manages"| AS
```

Sources: [oscopilot/agents/friday_agent.py:17-39]()

## Code Structure and Key Classes

### FridayPlanner Class

The `FridayPlanner` class is the central component of the Planning System, responsible for task decomposition, dependency management, and execution ordering.

```python
# Key attributes of FridayPlanner
self.tool_num = 0            # Number of tools/subtasks
self.tool_node = {}          # Dictionary of ActionNode objects
self.tool_graph = defaultdict(list)  # Directed graph of task dependencies
self.sub_task_list = []      # Ordered list of subtasks to execute
```

Sources: [oscopilot/modules/planner/friday_planner.py:11-309]()

### Planning System Workflow Through FRIDAY Agent

The FRIDAY Agent coordinates the planning process through these key methods:

```python
# Planning workflow
def planning(self, task):
    retrieve_tool_name = self.retriever.retrieve_tool_name(task)
    retrieve_tool_description_pair = self.retriever.retrieve_tool_description_pair(retrieve_tool_name)
    self.planner.decompose_task(task, retrieve_tool_description_pair)
    return self.planner.sub_task_list

def replanning(self, tool_name, reasoning):
    relevant_tool_name = self.retriever.retrieve_tool_name(reasoning)
    relevant_tool_description_pair = self.retriever.retrieve_tool_description_pair(relevant_tool_name)
    self.planner.replan_task(reasoning, tool_name, relevant_tool_description_pair)
    return self.planner.sub_task_list
```

Sources: [oscopilot/agents/friday_agent.py:129-151](), [oscopilot/agents/friday_agent.py:240-261]()

## Planning System Prompts

The Planning System uses specially crafted prompts to guide the Language Learning Model in decomposing tasks and replanning. These prompts are defined in the `friday_pt.py` file.

### Task Decomposition Prompt

The task decomposition prompt instructs the LLM to:

1. Reason about the given task step by step
2. Break it down into manageable subtasks
3. Identify dependencies between subtasks
4. Determine the appropriate type (Python, Shell, etc.) for each subtask
5. Return a JSON structure with this information

### Task Replanning Prompt

When execution fails, the replanning prompt guides the LLM to:

1. Analyze the reasoning for the failure
2. Design new tasks to resolve the issue
3. Determine dependencies for these new tasks
4. Return a JSON structure with updated task information

Sources: [oscopilot/prompts/friday_pt.py:312-386](), [oscopilot/prompts/friday_pt.py:387-459]()

## Summary

The Planning System is a critical component of the OS-Copilot framework that enables intelligent task decomposition and adaptive execution flow. By breaking down complex tasks into manageable subtasks and understanding their dependencies, it creates an optimized execution plan that can be dynamically adjusted as needed. The system uses Language Learning Models to perform task analysis and decomposition, creating a directed acyclic graph to represent task dependencies and determine execution order.

Through its integration with the FRIDAY Agent, Retriever, and Executor components, the Planning System ensures that tasks are executed in the correct order, with proper handling of dependencies and failures. Its ability to replan tasks when execution issues arise makes it a robust and adaptable system for automating complex workflows.

---

# Page: Execution System

# Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [oscopilot/agents/friday_agent.py](oscopilot/agents/friday_agent.py)
- [oscopilot/environments/applescript_env.py](oscopilot/environments/applescript_env.py)
- [oscopilot/environments/bash_env.py](oscopilot/environments/bash_env.py)
- [oscopilot/environments/env.py](oscopilot/environments/env.py)
- [oscopilot/environments/py_jupyter_env.py](oscopilot/environments/py_jupyter_env.py)
- [oscopilot/environments/subprocess_env.py](oscopilot/environments/subprocess_env.py)
- [oscopilot/modules/executor/friday_executor.py](oscopilot/modules/executor/friday_executor.py)
- [oscopilot/prompts/friday_pt.py](oscopilot/prompts/friday_pt.py)
- [oscopilot/tool_repository/__init__.py](oscopilot/tool_repository/__init__.py)
- [oscopilot/utils/config.py](oscopilot/utils/config.py)
- [oscopilot/utils/schema.py](oscopilot/utils/schema.py)
- [oscopilot/utils/test_new_llms.py](oscopilot/utils/test_new_llms.py)
- [quick_start.py](quick_start.py)
- [test/test_data_loader.py](test/test_data_loader.py)
- [test/test_executor.py](test/test_executor.py)
- [test/test_planner.py](test/test_planner.py)
- [test/test_self_learning.py](test/test_self_learning.py)

</details>



The Execution System is responsible for generating, executing, and refining code to complete user tasks in OS-Copilot. It forms the operational core that translates planned subtasks into executable code, runs that code in appropriate environments, evaluates results, and implements correction cycles when necessary. For information about the environments used for code execution, see [Environment System](#2.4).

## Architecture Overview

The Execution System consists of several interconnected components that work together to transform task descriptions into executable code and handle the execution lifecycle.

```mermaid
flowchart TD
    subgraph "Execution System"
        FExecutor["FridayExecutor"]
        CodeGen["Code Generation"]
        CodeExec["Code Execution"]
        CodeEval["Code Evaluation"]
        CodeRepair["Code Repair"]
        ToolStorage["Tool Storage"]
    end

    FridayAgent --> FExecutor
    FExecutor --> CodeGen
    CodeGen --> CodeExec
    CodeExec --> CodeEval
    CodeEval -->|Success| ToolStorage
    CodeEval -->|Needs Repair| CodeRepair
    CodeRepair --> CodeExec
    CodeEval -->|Needs Replan| FridayAgent

    subgraph "External Components"
        FridayAgent["FridayAgent"]
        EnvSystem["Environment System"]
        ToolManager["ToolManager"]
        LLM["Language Model"]
    end

    CodeGen --> LLM
    CodeExec --> EnvSystem
    CodeEval --> LLM
    CodeRepair --> LLM
    ToolStorage --> ToolManager
```

Sources: [oscopilot/agents/friday_agent.py:154-210](oscopilot/agents/friday_agent.py:154-210), [oscopilot/modules/executor/friday_executor.py:32-129](oscopilot/modules/executor/friday_executor.py:32-129)

## Execution Flow

The Execution System follows a well-defined flow for handling tasks:

```mermaid
sequenceDiagram
    participant FA as FridayAgent
    participant FE as FridayExecutor
    participant LLM as Language Model
    participant Env as Environment System
    participant TM as ToolManager

    FA->>FE: executing(tool_name, original_task)
    FE->>LLM: generate_tool(task_name, description, tool_type)
    LLM-->>FE: code, invoke
    FE->>Env: execute_tool(code, invoke, node_type)
    Env-->>FE: execution_state
    FE->>LLM: judge_tool(code, description, state)
    LLM-->>FE: reasoning, status, score
    
    alt status == "Complete"
        FA->>FE: store_tool(tool_name, code)
        FE->>TM: add_new_tool(tool_info)
    else status == "Amend"
        FA->>FE: repair_tool(code, description, node_type, state, critique)
        FE->>LLM: Generate improved code
        LLM-->>FE: new_code, invoke
        FE->>Env: execute_tool(new_code, invoke, node_type)
        Env-->>FE: execution_state
        loop until Complete or max_iterations
            FE->>LLM: judge_tool(code, description, state)
            LLM-->>FE: reasoning, status, score
        end
    else status == "Replan"
        FA->>FA: replanning(tool_name, critique)
    end
```

Sources: [oscopilot/agents/friday_agent.py:74-127](oscopilot/agents/friday_agent.py:74-127), [oscopilot/agents/friday_agent.py:212-238](oscopilot/agents/friday_agent.py:212-238), [oscopilot/agents/friday_agent.py:263-318](oscopilot/agents/friday_agent.py:263-318)

## Core Components

### FridayExecutor

The `FridayExecutor` class is the central component of the Execution System, responsible for managing the code generation, execution, evaluation, and repair processes.

```mermaid
classDiagram
    class FridayExecutor {
        +generate_tool(task_name, task_description, tool_type, pre_tasks_info, relevant_code)
        +execute_tool(code, invoke, node_type)
        +judge_tool(code, task_description, state, next_action)
        +repair_tool(current_code, task_description, tool_type, state, critique, pre_tasks_info)
        +store_tool(tool, code)
        +api_tool(description, api_path, context)
        +question_and_answer_tool(context, question, current_question)
    }
```

The `FridayExecutor` is initialized with:
- A set of prompts for guiding the LLM
- A tool manager to handle tool-related operations
- A maximum iteration limit for repair attempts

Sources: [oscopilot/modules/executor/friday_executor.py:12-31](oscopilot/modules/executor/friday_executor.py:12-31)

### Code Generation

The code generation process transforms a task description into executable code using the LLM. This is handled by the `generate_tool` method, which:

1. Selects appropriate prompts based on the tool type (Python, Shell, AppleScript)
2. Formats the prompts with task details, system information, and relevant context
3. Sends the prompts to the LLM to generate code
4. Extracts the generated code and invocation command from the LLM response

For Python tools, the generated output includes both:
- A function that implements the required functionality
- An invocation command that calls the function with appropriate parameters

```
function generate_code → code, invoke
```

Sources: [oscopilot/modules/executor/friday_executor.py:32-82](oscopilot/modules/executor/friday_executor.py:32-82), [oscopilot/prompts/friday_pt.py:66-110](oscopilot/prompts/friday_pt.py:66-110)

### Code Execution

The code execution process is handled by the `execute_tool` method, which:

1. Prepares the code for execution (e.g., adding print statements to capture return values)
2. Executes the code in the appropriate environment based on the node type
3. Captures the execution state, including results and any errors

The execution system leverages the Environment System to run code in different language environments:

| Language | Environment Class | Description |
|----------|-------------------|-------------|
| Python | PythonJupyterEnv | Executes Python code using a Jupyter kernel |
| Shell | Shell | Executes shell commands using a subprocess |
| AppleScript | AppleScript | Executes AppleScript on macOS systems |

Sources: [oscopilot/modules/executor/friday_executor.py:84-129](oscopilot/modules/executor/friday_executor.py:84-129), [oscopilot/environments/env.py:54-91](oscopilot/environments/env.py:54-91)

### Code Evaluation

After execution, the code is evaluated by the `judge_tool` method to determine if it successfully completed the task. This involves:

1. Sending a judgement request to the LLM with the code, task description, execution state, and next task info
2. The LLM analyzes the code and its execution results
3. The LLM returns a judgement with:
   - Reasoning about the code's performance
   - Status (Complete, Amend, or Replan)
   - A generality score from 1-10

```json
{
    "reasoning": "Detailed analysis of the code execution",
    "status": "Complete/Amend/Replan",
    "score": 8
}
```

Sources: [oscopilot/modules/executor/friday_executor.py:131-177](oscopilot/modules/executor/friday_executor.py:131-177), [oscopilot/prompts/friday_pt.py:210-261](oscopilot/prompts/friday_pt.py:210-261)

### Code Repair

If the code evaluation indicates that the code needs to be amended, the `repair_tool` method is used to improve it:

1. Formats a repair prompt with the current code, task description, error messages, execution results, etc.
2. Sends the prompt to the LLM to generate improved code
3. Executes the improved code and re-evaluates it
4. Repeats the process until the code succeeds or reaches the maximum repair iterations

The repair process can be visualization as:

```mermaid
graph TD
    Start["Code Needs Repair"] --> FormatPrompt["Format Repair Prompt"]
    FormatPrompt --> SendToLLM["Send to LLM"]
    SendToLLM --> ExtractCode["Extract New Code"]
    ExtractCode --> ExecuteCode["Execute New Code"]
    ExecuteCode --> JudgeCode["Judge Code"]
    
    JudgeCode -->|"Status == Complete"| Success["Repair Successful"]
    JudgeCode -->|"Status == Replan"| Replan["Need Replanning"]
    JudgeCode -->|"Status == Amend"| CheckIter["Check Iteration Count"]
    
    CheckIter -->|"< Max Iterations"| FormatPrompt
    CheckIter -->|"≥ Max Iterations"| Failure["Repair Failed"]
```

Sources: [oscopilot/agents/friday_agent.py:263-318](oscopilot/agents/friday_agent.py:263-318), [oscopilot/modules/executor/friday_executor.py:179-231](oscopilot/modules/executor/friday_executor.py:179-231)

### Tool Storage

When a tool successfully completes its task and receives a high enough generality score, it is stored in the tool repository for future use. The `store_tool` method:

1. Checks if the tool already exists in the repository
2. Extracts the tool's description from its docstring
3. Saves the tool information (name, code, description) to the tool repository

This ensures that well-designed, reusable tools can be retrieved and used for similar tasks in the future.

Sources: [oscopilot/modules/executor/friday_executor.py:273-304](oscopilot/modules/executor/friday_executor.py:273-304), [oscopilot/agents/friday_agent.py:119-121](oscopilot/agents/friday_agent.py:119-121)

## Execution State Management

The Execution System uses several data structures to track the state of code execution:

```mermaid
classDiagram
    class EnvState {
        +command: List[str]
        +result: str
        +error: str
        +pwd: str
        +ls: str
    }
    
    class ExecutionState {
        +state: EnvState
        +node_type: str
        +description: str
        +code: str
        +result: str
        +relevant_code: str
        +get_all_state()
    }
    
    class JudgementResult {
        +status: bool
        +critique: str
        +score: int
    }
    
    class RepairingResult {
        +status: str
        +code: str
        +critique: str
        +score: str
        +result: str
    }
    
    ExecutionState --> EnvState
```

These structures ensure that all relevant information about code execution is captured and passed between components, enabling effective evaluation and refinement.

Sources: [oscopilot/utils/schema.py:8-73](oscopilot/utils/schema.py:8-73)

## Integration with Other Systems

The Execution System integrates with other key components of OS-Copilot:

1. **FridayAgent**: Orchestrates the entire task execution process, including planning, execution, and refinement
2. **Environment System**: Provides language-specific environments for executing code
3. **ToolManager**: Handles the storage and retrieval of tools
4. **Language Model**: Powers the code generation, evaluation, and repair processes

This integration enables a seamless workflow from task planning to execution to refinement, allowing OS-Copilot to effectively complete a wide range of tasks.

Sources: [oscopilot/agents/friday_agent.py:10-16](oscopilot/agents/friday_agent.py:10-16), [oscopilot/agents/friday_agent.py:46-53](oscopilot/agents/friday_agent.py:46-53)

## Prompt Templates for Execution

The Execution System uses a comprehensive set of prompt templates to guide the LLM in generating, evaluating, and repairing code. These templates are defined in the `friday_pt.py` file and include:

- `_SYSTEM_PYTHON_SKILL_AND_INVOKE_GENERATE_PROMPT`: For generating Python code and its invocation
- `_SYSTEM_SHELL_APPLESCRIPT_GENERATE_PROMPT`: For generating Shell and AppleScript code
- `_SYSTEM_PYTHON_SKILL_AMEND_AND_INVOKE_PROMPT`: For repairing Python code
- `_SYSTEM_SHELL_APPLESCRIPT_AMEND_PROMPT`: For repairing Shell and AppleScript code
- `_SYSTEM_TASK_JUDGE_PROMPT`: For evaluating code execution results

These prompts are carefully designed to guide the LLM in producing high-quality, reusable code that effectively completes the specified tasks.

Sources: [oscopilot/prompts/friday_pt.py:28-30](oscopilot/prompts/friday_pt.py:28-30), [oscopilot/prompts/friday_pt.py:66-205](oscopilot/prompts/friday_pt.py:66-205), [oscopilot/prompts/friday_pt.py:210-261](oscopilot/prompts/friday_pt.py:210-261)

## Conclusion

The Execution System is a critical component of OS-Copilot that handles the generation, execution, evaluation, and refinement of code to complete user tasks. By integrating with other system components and leveraging powerful language models, it enables OS-Copilot to effectively execute a wide range of tasks across different programming languages and environments.

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/release.md](docs/release.md)
- [docs/roadmap.md](docs/roadmap.md)
- [oscopilot/environments/applescript_env.py](oscopilot/environments/applescript_env.py)
- [oscopilot/environments/bash_env.py](oscopilot/environments/bash_env.py)
- [oscopilot/environments/env.py](oscopilot/environments/env.py)
- [oscopilot/environments/py_jupyter_env.py](oscopilot/environments/py_jupyter_env.py)
- [oscopilot/environments/subprocess_env.py](oscopilot/environments/subprocess_env.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test/test_data_loader.py](test/test_data_loader.py)
- [test/test_executor.py](test/test_executor.py)
- [test/test_planner.py](test/test_planner.py)
- [test/test_self_learning.py](test/test_self_learning.py)

</details>



The Environment System is a crucial component of the OS-Copilot framework that provides abstractions for executing code across different programming languages. It serves as the execution backend for the FRIDAY agent, enabling it to run Python, shell scripts, and AppleScript code to accomplish various tasks. This page documents the architecture, components, and functionality of the Environment System.

For information about the execution process and code generation, see [Execution System](#2.3).

## Overview

The Environment System encapsulates the complexity of executing code in different languages by providing a unified interface. It handles code preprocessing, execution, output capture, and termination across language environments. The system is designed to be extensible, allowing new language environments to be added with minimal effort.

```mermaid
graph TB
    subgraph "Environment System"
        Env["Env Class"]
        BaseEnv["BaseEnv"]
        SubprocessEnv["SubprocessEnv"]
        
        PythonEnv["PythonJupyterEnv"]
        ShellEnv["Shell"]
        AppleScriptEnv["AppleScript"]
        
        BaseEnv --> Env
        BaseEnv --> PythonEnv
        BaseEnv --> SubprocessEnv
        SubprocessEnv --> ShellEnv
        SubprocessEnv --> AppleScriptEnv
    end
    
    FridayExecutor["FridayExecutor"] --> Env
    Env --> EnvState["EnvState"]
```

Sources: [oscopilot/environments/env.py:1-196](), [oscopilot/environments/base_env.py](), [oscopilot/environments/py_jupyter_env.py:1-599](), [oscopilot/environments/bash_env.py:1-171](), [oscopilot/environments/applescript_env.py:1-98](), [oscopilot/environments/subprocess_env.py:1-267]()

## Core Components

### Base Environment Classes

The Environment System is built on a hierarchy of classes that provide increasingly specialized functionality.

```mermaid
classDiagram
    class BaseEnv {
        +run(code)
        +step(code)
        +stop()
        +terminate()
        +working_dir
    }
    
    class SubprocessEnv {
        +process
        +output_queue
        +start_process()
        +handle_stream_output(stream, is_error_stream)
        +detect_active_line(line)
        +detect_end_of_execution(line)
        +line_postprocessor(line)
        +preprocess_code(code)
    }
    
    class Env {
        +languages
        +_active_languages
        +get_language(language)
        +step(language, code, stream, display)
        +_streaming_run(language, code, display)
        +stop()
        +terminate()
    }
    
    BaseEnv <|-- SubprocessEnv
    BaseEnv <|-- PythonJupyterEnv
    BaseEnv <|-- Env
    
    SubprocessEnv <|-- Shell
    SubprocessEnv <|-- AppleScript
    
    class PythonJupyterEnv {
        +km
        +kc
        +finish_flag
        +_execute_code(code, message_queue)
        +_capture_output(message_queue)
        +detect_active_line(line)
        +preprocess_code(code)
    }
    
    class Shell {
        +start_cmd
        +preprocess_code(code)
        +detect_active_line(line)
        +detect_end_of_execution(line)
    }
    
    class AppleScript {
        +start_cmd
        +preprocess_code(code)
        +add_active_line_indicators(code)
        +detect_active_line(line)
        +detect_end_of_execution(line)
    }
```

Sources: [oscopilot/environments/base_env.py](), [oscopilot/environments/env.py:13-34](), [oscopilot/environments/subprocess_env.py:10-63]()

#### BaseEnv

The `BaseEnv` class serves as the foundation for all environment implementations, defining the core interface for code execution environments.

#### SubprocessEnv

The `SubprocessEnv` class extends `BaseEnv` to provide functionality for executing code in separate processes. It handles process management, output streaming, and error handling.

Sources: [oscopilot/environments/subprocess_env.py:10-267]()

### Main Environment Class

The `Env` class is the primary entry point to the Environment System. It manages a collection of language-specific environments and routes execution requests to the appropriate environment based on the language.

```python
class Env(BaseEnv):
    def __init__(self):
        self.languages = [
            PythonJupyterEnv,
            Shell,
            AppleScript,
        ]
        self._active_languages = {}
```

The `Env` class provides the following key methods:

- `get_language(language)`: Retrieves the appropriate language environment class based on name or alias
- `step(language, code, stream=False, display=False)`: Executes code in the specified language and returns the execution state
- `stop()`: Stops execution in all active language environments
- `terminate()`: Terminates all active language environments

Sources: [oscopilot/environments/env.py:13-196]()

## Language Environments

The Environment System supports multiple language environments, each with its own implementation for executing code in that language.

### Python/Jupyter Environment

The `PythonJupyterEnv` class provides execution capabilities for Python code using Jupyter kernels. It manages an IPython kernel instance and communicates with it to execute code and capture output.

Key features:
- Initializes and manages a Jupyter kernel
- Preprocesses Python code to add line tracking
- Captures all output types (text, images, HTML, etc.)
- Supports execution state tracking and interruption

Sources: [oscopilot/environments/py_jupyter_env.py:21-116](), [oscopilot/environments/py_jupyter_env.py:117-347]()

### Shell Environment

The `Shell` class extends `SubprocessEnv` to provide execution capabilities for shell scripts. It determines the appropriate shell based on the operating system and manages the execution of shell commands.

Key features:
- Supports both Unix shells and Windows Command Prompt
- Preprocesses shell scripts to add line tracking
- Detects multiline commands for proper processing

Sources: [oscopilot/environments/bash_env.py:14-90](), [oscopilot/environments/bash_env.py:91-163]()

### AppleScript Environment

The `AppleScript` class extends `SubprocessEnv` to provide execution capabilities for AppleScript code on macOS systems.

Key features:
- Preprocesses AppleScript code for execution
- Adds active line indicators for execution tracking
- Handles AppleScript-specific output formatting

Sources: [oscopilot/environments/applescript_env.py:5-97]()

## Execution Flow

The Environment System follows a structured flow for executing code:

```mermaid
sequenceDiagram
    participant FE as "FridayExecutor"
    participant E as "Env"
    participant LE as "Language Environment"
    participant P as "Process/Kernel"
    
    FE->>E: step(language, code)
    E->>E: get_language(language)
    E->>LE: step(code)
    LE->>LE: preprocess_code(code)
    LE->>P: Execute code
    
    loop While executing
        P-->>LE: Output line
        LE->>LE: detect_active_line(line)
        LE->>LE: line_postprocessor(line)
    end
    
    LE-->>E: EnvState(command, result, error, pwd, ls)
    E-->>FE: EnvState
```

Sources: [oscopilot/environments/env.py:54-91](), [oscopilot/environments/subprocess_env.py:128-203](), [oscopilot/environments/py_jupyter_env.py:123-166]()

### Code Preprocessing

Before execution, code is preprocessed to add features like line tracking and error handling. Each language environment implements its own preprocessing logic:

| Environment | Preprocessing Features |
|-------------|------------------------|
| Python/Jupyter | Adds line tracking prints, removes whitespace lines |
| Shell | Adds active line indicators, adds end of execution marker |
| AppleScript | Adds active line indicators, wraps code for execution, adds end marker |

Sources: [oscopilot/environments/py_jupyter_env.py:322-347](), [oscopilot/environments/bash_env.py:91-112](), [oscopilot/environments/applescript_env.py:23-50]()

### Output Handling

The Environment System captures and processes various types of output from code execution:

- Console output (stdout/stderr)
- Execution status (active line, execution completion)
- Rich output (images, HTML, etc. for Python/Jupyter)
- Error messages and tracebacks

The output is collected and returned in a structured format using the `EnvState` class:

```python
EnvState(
    command="code that was executed",
    result="output from successful execution",
    error="error message if execution failed",
    pwd="current working directory",
    ls="directory listing"
)
```

Sources: [oscopilot/environments/env.py:67-90](), [oscopilot/environments/py_jupyter_env.py:202-268](), [oscopilot/utils/schema.py]()

## Integration with FRIDAY Agent

The Environment System is used by the FRIDAY agent's execution component to run generated code. The `FridayExecutor` interacts with the `Env` class through its `step` method:

```mermaid
graph LR
    subgraph "FRIDAY Agent"
        FA["FridayAgent"]
        FP["FridayPlanner"]
        FR["FridayRetriever"]
        FE["FridayExecutor"]
    end
    
    subgraph "Environment System"
        Env["Env"]
        PythonEnv["PythonJupyterEnv"]
        ShellEnv["Shell"]
        AppleScriptEnv["AppleScript"]
    end
    
    FA --> FP
    FA --> FR
    FA --> FE
    FE --> Env
    Env --> PythonEnv
    Env --> ShellEnv
    Env --> AppleScriptEnv
    
    FE --"step(language, code)"--> Env
    Env --"EnvState"--> FE
```

When the FRIDAY agent needs to execute code as part of task execution:

1. The `FridayExecutor` generates appropriate code for the task
2. It determines the language needed for the task (Python, Shell, AppleScript)
3. It calls the `Env.step(language, code)` method to execute the code
4. The `Env` class routes the request to the appropriate language environment
5. The language environment executes the code and returns the results
6. The `FridayExecutor` processes the results and determines the next steps

Sources: [oscopilot/environments/env.py:54-91](), [test/test_executor.py:14-44]()

## Recent Improvements

According to the project roadmap and release notes, the Environment System has undergone significant improvements in recent releases:

- Enhanced flexibility in the base environments class
- Refactored code to improve maintainability
- Improved error handling and fault tolerance

These improvements were identified as "IMPORTANT AND URGENT" in the project roadmap, indicating their significance to the overall framework.

Sources: [docs/roadmap.md:17-19](), [docs/release.md:13-17]()

## Adding New Language Environments

To extend the Environment System with support for a new programming language, developers need to:

1. Create a new class that inherits from either `BaseEnv` or `SubprocessEnv`
2. Implement the required methods (`step`, `preprocess_code`, etc.)
3. Add the new environment class to the `languages` list in the `Env` class

The system's modular design makes it straightforward to add support for additional languages as needed.

Sources: [oscopilot/environments/env.py:27-33]()

---

# Page: Self-Learning System

# Self-Learning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [course_learning.py](course_learning.py)
- [docs/release.md](docs/release.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/source/agent_doc/LearningModule.rst](docs/source/agent_doc/LearningModule.rst)
- [oscopilot/agents/friday2_agent.py](oscopilot/agents/friday2_agent.py)
- [oscopilot/agents/self_learning.py](oscopilot/agents/self_learning.py)
- [oscopilot/modules/learner/self_learner.py](oscopilot/modules/learner/self_learner.py)
- [oscopilot/tool_repository/generated_tools/generated_tools.json](oscopilot/tool_repository/generated_tools/generated_tools.json)
- [oscopilot/utils/utils.py](oscopilot/utils/utils.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [working_dir/Invoices.xlsx](working_dir/Invoices.xlsx)

</details>



The Self-Learning System is a core component of OS-Copilot that enables FRIDAY to autonomously learn about new software packages and tools. It designs structured learning courses, executes them step-by-step, and generates reusable tools that enhance FRIDAY's capabilities over time. This page documents the architecture, components, workflow, and usage of the self-learning system.

## Overview

The Self-Learning System allows FRIDAY to acquire knowledge about specific software or packages through a structured learning process. It creates customized courses based on the software name, package name, and optionally, a demonstration file. The system can operate in single-learning mode or continuous learning mode, allowing for progressive skill development.

```mermaid
graph TD
    subgraph "Self-Learning System Components"
        SL["SelfLearning Class"]
        SLR["SelfLearner Module"]
        TE["TextExtractor"]
    end
    
    User["User"] -->|"Provides software/package info"| SL
    SL -->|"Designs course"| SLR
    SL -->|"Extracts content from files"| TE
    SLR -->|"Uses LLM to generate course"| LLM["Language Model"]
    LLM -->|"Returns structured course"| SLR
    SLR -->|"Returns course"| SL
    SL -->|"Executes lessons"| Agent["FRIDAY Agent"]
    SL -->|"Saves course"| CourseFiles["Courses Directory"]
```

Sources: [oscopilot/agents/self_learning.py:8-29](), [oscopilot/modules/learner/self_learner.py:5-26]()

## Architecture

The Self-Learning System consists of two primary components:

1. **SelfLearning Class**: Orchestrates the entire learning process
2. **SelfLearner Module**: Designs courses using language models

The system integrates with other OS-Copilot components:

- Uses the FRIDAY Agent to execute learning tasks
- Utilizes the Tool Manager to manage generated tools
- Optionally employs a TextExtractor to extract content from demonstration files

```mermaid
graph TD
    subgraph "Self-Learning System"
        SL["SelfLearning"]
        SLR["SelfLearner"]
    end
    
    subgraph "Integration Components"
        FA["FRIDAY Agent"]
        TM["Tool Manager"]
        TE["Text Extractor"]
    end
    
    subgraph "Storage"
        CD["Courses Directory"]
        TR["Tool Repository"]
    end
    
    User["User"] -->|"Initiates learning"| SL
    SL -->|"Designs courses"| SLR
    SL -->|"Extracts text"| TE
    SL -->|"Executes lessons"| FA
    SL <-->|"Persists courses"| CD
    SLR -->|"Uses"| TM
    FA -->|"Stores generated tools"| TR
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class SL,SLR,FA,TM,TE,CD,TR plain;
```

Sources: [oscopilot/agents/self_learning.py:22-39](), [course_learning.py:1-17]()

## Key Components

### SelfLearning Class

The `SelfLearning` class is the main entry point for the self-learning system. It's responsible for:

1. Initializing the learning environment
2. Facilitating the course design through the SelfLearner
3. Executing the courses using the FRIDAY agent
4. Persisting the courses to JSON files

| Method | Purpose |
|--------|---------|
| `__init__(agent, learner, tool_manager, config, text_extractor)` | Initializes the self-learning system with necessary components |
| `self_learning(software_name, package_name, demo_file_path)` | Single-stage learning process |
| `continuous_learning(software_name, package_name, demo_file_path)` | Continuous learning process |
| `text_extract(demo_file_path)` | Extracts content from demonstration files |
| `course_design(software_name, package_name, demo_file_path, file_content)` | Designs a course |
| `learn_course(course)` | Executes the lessons in a course |
| `_initialize_learning(software_name, package_name, demo_file_path)` | Common initialization logic |

Sources: [oscopilot/agents/self_learning.py:22-39](), [oscopilot/agents/self_learning.py:71-94](), [oscopilot/agents/self_learning.py:94-118]()

### SelfLearner Module

The `SelfLearner` module designs courses based on software specifications. It inherits from `BaseModule` and uses language models to generate structured lessons.

```python
class SelfLearner(BaseModule):
    def __init__(self, prompt, tool_manager):
        # Initializes with prompts and tool manager
        
    def design_course(self, software_name, package_name, demo_file_path, file_content=None, prior_course=None):
        # Generates a course structure
```

The design_course method uses the language model to create a JSON-structured course based on:
- Software name
- Package name
- Demonstration file (if provided)
- File content (if provided)
- Prior course knowledge (if available)

Sources: [oscopilot/modules/learner/self_learner.py:5-58]()

## Learning Workflow

The Self-Learning System follows a structured workflow:

```mermaid
sequenceDiagram
    participant User
    participant SL as "SelfLearning"
    participant SLR as "SelfLearner"
    participant FA as "FRIDAY Agent"
    participant FS as "File System"
    
    User->>SL: continuous_learning(software, package, demo_file)
    SL->>FS: Check for existing course
    SL->>SL: _initialize_learning()
    
    loop Learning Process
        SL->>SLR: design_course()
        Note right of SLR: Uses LLM to design course
        SLR-->>SL: Return course JSON
        
        loop For each lesson
            SL->>FA: run(lesson)
            Note right of FA: Executes lesson and potentially generates tools
            FA-->>SL: Return execution result
        end
        
        SL->>FS: Save course to JSON file
    end
```

The workflow consists of these key steps:

1. **Initialization**: The system initializes the learning environment and checks for existing courses
2. **Course Design**: The SelfLearner designs a course structure based on the provided parameters
3. **Course Execution**: The FRIDAY agent executes each lesson in the course
4. **Persistence**: The system saves the course to a JSON file for future reference
5. **Continuous Learning** (if enabled): The system repeats the process, building on previous knowledge

Sources: [oscopilot/agents/self_learning.py:71-94](), [oscopilot/agents/self_learning.py:94-118](), [oscopilot/agents/self_learning.py:149-163]()

## Course Structure and Storage

Courses are stored as JSON files in the `courses` directory at the project root. Each course is named after the software and package it covers (e.g., `Excel_DataAnalysis.json`).

The course structure is a dictionary where:
- Keys are lesson names or identifiers
- Values are the lesson content (tasks for FRIDAY to execute)

Example course structure:
```json
{
  "Lesson 1: Introduction to Excel": "I need to learn how to open Excel and understand its interface...",
  "Lesson 2: Basic Formulas": "Show me how to create simple SUM and AVERAGE formulas in Excel...",
  "Lesson 3: Data Analysis": "Demonstrate how to use Excel's data analysis tools for..."
}
```

When operating in continuous learning mode, the system:
1. Loads existing course data if available
2. Designs new lessons based on previous learning
3. Updates the course file with new lessons

Sources: [oscopilot/agents/self_learning.py:41-70](), [oscopilot/utils/utils.py:21-63](), [oscopilot/utils/utils.py:66-79]()

## Usage Example

To use the Self-Learning System:

```python
# Import necessary components
from oscopilot import FridayAgent, FridayPlanner, FridayRetriever, FridayExecutor, SelfLearner, SelfLearning, ToolManager, TextExtractor
from oscopilot.utils import setup_config

# Setup configuration
args = setup_config()
software_name = "Excel"
package_name = "DataAnalysis"
demo_file_path = "working_dir/Invoices.xlsx"

# Initialize FRIDAY agent
friday_agent = FridayAgent(FridayPlanner, FridayRetriever, FridayExecutor, ToolManager, config=args)

# Initialize Self-Learning system
self_learning = SelfLearning(friday_agent, SelfLearner, ToolManager, args, TextExtractor)

# For one-time learning
# self_learning.self_learning(software_name, package_name, demo_file_path)

# For continuous learning
self_learning.continuous_learning(software_name, package_name, demo_file_path)
```

This example demonstrates how to set up and use the Self-Learning System for learning Excel's data analysis capabilities using a sample invoice file.

Sources: [course_learning.py:1-17]()

## Integration with FRIDAY

The Self-Learning System integrates with FRIDAY through the agent's `run()` method, which executes each lesson in a course. This integration enables:

1. **Dynamic Tool Generation**: As FRIDAY learns, it generates new tools that are stored in the tool repository
2. **Skill Acquisition**: FRIDAY gains new capabilities through structured learning
3. **Knowledge Persistence**: Learned skills are stored for future use

The self-learning process enhances FRIDAY's capabilities over time, making it more effective at handling similar tasks in the future.

```mermaid
flowchart TD
    subgraph "Self-Learning System"
        SL["SelfLearning"]
        SLR["SelfLearner"]
    end
    
    subgraph "FRIDAY Components"
        FA["FRIDAY Agent"]
        subgraph "Core Systems"
            FP["FridayPlanner"]
            FR["FridayRetriever"]
            FE["FridayExecutor"]
        end
        TM["ToolManager"]
    end
    
    subgraph "Storage"
        CD["Courses/<software>_<package>.json"]
        TR["generated_tools.json"]
    end
    
    SL -->|"1. Initialize"| SLR
    SL -->|"3. Execute lessons"| FA
    FA -->|"Uses"| FP
    FA -->|"Uses"| FR
    FA -->|"Uses"| FE
    SLR -->|"2. Design course"| CD
    FA -->|"4. Generate tools"| TR
    TR <-->|"Tool retrieval"| TM
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class SL,SLR,FA,FP,FR,FE,TM,CD,TR plain;
```

Sources: [oscopilot/agents/self_learning.py:149-163](), [oscopilot/agents/friday2_agent.py:45-69]()

## Example Learning Scenario

Consider a scenario where a user wants FRIDAY to learn about Excel's data analysis capabilities:

1. The user provides:
   - Software name: "Excel"
   - Package name: "DataAnalysis"
   - Demo file: "Invoices.xlsx"

2. The Self-Learning System:
   - Designs a course with lessons about Excel data analysis
   - Executes each lesson using the FRIDAY agent
   - Stores the generated tools in the tool repository
   - Saves the course for future reference

3. After learning, FRIDAY can:
   - Create pivot tables in Excel
   - Perform data filtering and sorting
   - Generate charts and visualizations
   - Analyze invoice data efficiently

This learning process enables FRIDAY to handle similar tasks in the future without having to generate tools from scratch each time.

Sources: [oscopilot/agents/self_learning.py:71-94](), [working_dir/Invoices.xlsx]()

---

# Page: Tool Repository

# Tool Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env_template](.env_template)
- [examples/LLAMA3/Readme.md](examples/LLAMA3/Readme.md)
- [examples/LLAMA3/test_llama3.py](examples/LLAMA3/test_llama3.py)
- [oscopilot/modules/base_module.py](oscopilot/modules/base_module.py)
- [oscopilot/tool_repository/manager/tool_manager.py](oscopilot/tool_repository/manager/tool_manager.py)
- [oscopilot/utils/llms.py](oscopilot/utils/llms.py)

</details>



## Purpose and Scope

The Tool Repository is a core component of the OS-Copilot framework that stores, manages, and enables retrieval of tools used by the FRIDAY agent to accomplish tasks. This system provides a structured way to organize different types of tools, add new tools, and retrieve the most relevant tools for a given task using semantic search capabilities.

For information about how the Tool Manager specifically works to retrieve and manage these tools, see [Tool Manager](#3.1).

Sources:
- [oscopilot/tool_repository/manager/tool_manager.py:21-50]()

## Repository Architecture

The Tool Repository consists of several key components that work together to provide an efficient tool management system:

```mermaid
graph TD
    subgraph "Tool Repository Architecture"
        TM["ToolManager"]
        VDB["VectorDB (Chroma)"]
        ToolFiles["Tool Files"]
        ToolRegistry["generated_tools.json"]
        
        TM -->|"manages"| VDB
        TM -->|"reads/writes"| ToolFiles
        TM -->|"updates"| ToolRegistry
        VDB -->|"enables semantic search"| EmbedFunction["Embedding Function"]
        
        subgraph "Storage Structure"
            ToolFiles -->|"contains"| CodeFiles["tool_code/*.py"]
            ToolFiles -->|"contains"| DescFiles["tool_description/*.txt"]
        end
        
        subgraph "Embedding Models"
            EmbedFunction -->|"uses"| OpenAIEmbed["OpenAIEmbeddings"]
            EmbedFunction -->|"uses"| OllamaEmbed["OllamaEmbeddings"]
        end
    end
```

The Tool Repository is managed by the `ToolManager` class, which handles the storage and retrieval of tools. Tools are stored in three primary locations:
1. Python code files in the `tool_code` directory
2. Description text files in the `tool_description` directory
3. A master registry in `generated_tools.json`
4. Vector embeddings in a Chroma database for semantic search

Sources:
- [oscopilot/tool_repository/manager/tool_manager.py:51-83]()
- [oscopilot/tool_repository/manager/tool_manager.py:155-209]()

## Tool Types and Organization

The Tool Repository houses several types of tools, each serving different purposes within the OS-Copilot framework:

```mermaid
graph TD
    subgraph "Tool Repository Types"
        ToolRepo["Tool Repository"] -->|"contains"| BasicTools["Basic Tools"]
        ToolRepo -->|"contains"| APITools["API Tools"]
        ToolRepo -->|"contains"| GeneratedTools["Generated Tools"]
        ToolRepo -->|"contains"| UserTools["User-defined Tools"]
        
        APITools -->|"examples"| BingSearch["Bing Search API"]
        APITools -->|"examples"| WolframAlpha["Wolfram Alpha API"]
        
        GeneratedTools -->|"created by"| FRIDAY["FRIDAY Agent"]
        GeneratedTools -->|"created by"| SelfLearning["Self-Learning System"]
        
        UserTools -->|"added via"| CommandLine["tool_manager.py script"]
    end
```

### Tool Storage Format

Each tool in the repository is stored with the following information:

| Component | Location | Purpose |
|-----------|----------|---------|
| Tool Name | Key in `generated_tools.json` | Unique identifier for the tool |
| Tool Code | `tool_code/{tool_name}.py` | Python implementation of the tool |
| Tool Description | `tool_description/{tool_name}.txt` | Natural language description of what the tool does |
| Vector Embedding | Chroma database | Enables semantic search for relevant tools |

Sources:
- [oscopilot/tool_repository/manager/tool_manager.py:200-205]()
- [.env_template:7-9]()

## Tool Lifecycle

The following diagram illustrates how tools move through the Tool Repository system:

```mermaid
sequenceDiagram
    participant User
    participant ToolManager
    participant VectorDB
    participant FileSystem
    participant FRIDAYAgent
    
    User->>ToolManager: Add new tool (tool_name, tool_path)
    ToolManager->>FileSystem: Read tool code from file
    ToolManager->>ToolManager: Extract description
    ToolManager->>VectorDB: Add text embedding
    ToolManager->>FileSystem: Write code to tool_code/
    ToolManager->>FileSystem: Write description to tool_description/
    ToolManager->>FileSystem: Update generated_tools.json
    
    FRIDAYAgent->>ToolManager: retrieve_tool_name(query)
    ToolManager->>VectorDB: similarity_search_with_score(query)
    VectorDB-->>ToolManager: relevant tool names
    ToolManager-->>FRIDAYAgent: tool names
    
    FRIDAYAgent->>ToolManager: get_tool_code(tool_name)
    ToolManager-->>FRIDAYAgent: tool code
    
    User->>ToolManager: Delete tool (tool_name)
    ToolManager->>VectorDB: Delete embedding
    ToolManager->>FileSystem: Delete code file
    ToolManager->>FileSystem: Delete description file
    ToolManager->>FileSystem: Update generated_tools.json
```

Sources:
- [oscopilot/tool_repository/manager/tool_manager.py:155-209]()
- [oscopilot/tool_repository/manager/tool_manager.py:226-258]()
- [oscopilot/tool_repository/manager/tool_manager.py:301-355]()
- [oscopilot/tool_repository/manager/tool_manager.py:373-409]()

## Tool Manager API

The Tool Manager provides the following key methods for interacting with the Tool Repository:

### Adding and Deleting Tools

```mermaid
graph TD
    subgraph "Tool Manager API"
        AddTool["add_new_tool(info)"]
        DeleteTool["delete_tool(tool_name)"]
        ExistTool["exist_tool(tool_name)"]
        
        AddTool -->|"used by"| CLIAdd["Command Line: --add"]
        DeleteTool -->|"used by"| CLIDelete["Command Line: --delete"]
        
        AddTool -->|"requires"| InfoDict["Dictionary with task_name, code, description"]
        DeleteTool -->|"requires"| ToolName["Tool name string"]
        
        AddTool -->|"updates"| ToolFiles["File System + Vector DB + JSON Registry"]
        DeleteTool -->|"updates"| ToolFiles
    end
```

### Retrieving Tools

```mermaid
graph TD
    subgraph "Tool Retrieval API"
        RetrieveName["retrieve_tool_name(query, k)"]
        RetrieveDesc["retrieve_tool_description(tool_name)"]
        RetrieveCode["retrieve_tool_code(tool_name)"]
        GetCode["get_tool_code(tool_name)"]
        
        RetrieveName -->|"uses"| VectorDB["similarity_search_with_score"]
        RetrieveName -->|"returns"| ToolNames["List of relevant tool names"]
        
        RetrieveDesc -->|"requires"| ToolNameList["List of tool names"]
        RetrieveDesc -->|"returns"| DescList["List of tool descriptions"]
        
        RetrieveCode -->|"requires"| ToolNameList
        RetrieveCode -->|"returns"| CodeList["List of tool code strings"]
        
        GetCode -->|"requires"| SingleName["Single tool name"]
        GetCode -->|"returns"| SingleCode["Single tool code string"]
    end
```

Sources:
- [oscopilot/tool_repository/manager/tool_manager.py:134-152]()
- [oscopilot/tool_repository/manager/tool_manager.py:155-209]()
- [oscopilot/tool_repository/manager/tool_manager.py:211-223]()
- [oscopilot/tool_repository/manager/tool_manager.py:226-258]()
- [oscopilot/tool_repository/manager/tool_manager.py:261-278]()
- [oscopilot/tool_repository/manager/tool_manager.py:281-298]()
- [oscopilot/tool_repository/manager/tool_manager.py:301-355]()

## Vector Database and Embedding

The Tool Repository uses a vector database (Chroma) to store embeddings of tool descriptions, enabling semantic search capabilities. This allows the FRIDAY Agent to find the most relevant tools based on natural language queries.

```mermaid
graph TD
    subgraph "Vector Database System"
        Query["Natural Language Query"]
        EmbedFunction["Embedding Function"]
        VectorDB["Chroma Database"]
        ToolDescriptions["Tool Descriptions"]
        RelevantTools["Relevant Tools"]
        
        Query -->|"converted to"| QueryVector["Query Vector"]
        ToolDescriptions -->|"converted to"| DescVectors["Description Vectors"]
        
        EmbedFunction -->|"generates"| QueryVector
        EmbedFunction -->|"generates"| DescVectors
        
        QueryVector -->|"compared with"| VectorDB
        DescVectors -->|"stored in"| VectorDB
        
        VectorDB -->|"returns"| RelevantTools
        
        subgraph "Embedding Models"
            EmbedFunction -->|"can use"| OpenAIEmbed["OpenAIEmbeddings"]
            EmbedFunction -->|"can use"| OllamaEmbed["OllamaEmbeddings"]
        end
    end
```

The system supports two types of embedding models:
1. OpenAI Embeddings (via API)
2. OLLAMA Embeddings (local model)

The model selection is configured via environment variables in the `.env` file:

```
MODEL_TYPE="OpenAI" or "OLLAMA"
EMBED_MODEL_NAME="text-embedding-ada-002" or "nomic-embed-text"
```

Sources:
- [oscopilot/tool_repository/manager/tool_manager.py:64-83]()
- [.env_template:17-20]()
- [examples/LLAMA3/Readme.md:36-42]()

## Command Line Interface

The Tool Repository can be managed through a command-line interface provided by the `tool_manager.py` script. This allows users to add or delete tools from the repository.

### Adding a New Tool

To add a new tool:

```bash
python tool_manager.py --add --tool_name <name> --tool_path <path>
```

This extracts the tool description from the tool code (from a docstring) and adds it to the repository.

### Deleting a Tool

To delete a tool:

```bash
python tool_manager.py --delete --tool_name <name>
```

This removes the tool from the vector database, generated_tools.json, and deletes the associated files.

Sources:
- [oscopilot/tool_repository/manager/tool_manager.py:467-511]()
- [oscopilot/tool_repository/manager/tool_manager.py:373-409]()
- [oscopilot/tool_repository/manager/tool_manager.py:412-425]()

## Integration with FRIDAY

The Tool Repository is a critical component that enables the FRIDAY Agent to find and use the most appropriate tools for completing tasks. The following diagram illustrates how the Tool Repository integrates with the FRIDAY Agent:

```mermaid
graph TD
    subgraph "FRIDAY Agent"
        FridayAgent["FRIDAYAgent"]
        Planner["FridayPlanner"]
        Retriever["FridayRetriever"]
        Executor["FridayExecutor"]
    end
    
    subgraph "Tool Repository"
        ToolManager["ToolManager"]
        VectorDB["Chroma VectorDB"]
        ToolRegistry["generated_tools.json"]
        ToolFiles["Tool Files"]
    end
    
    subgraph "LLM Integration"
        LLM["Language Model"]
        OpenAILLM["OpenAI Models"]
        OLLAMALLM["OLLAMA Models"]
        LLM -->|"can be"| OpenAILLM
        LLM -->|"can be"| OLLAMALLM
    end
    
    FridayAgent -->|"uses"| Retriever
    Retriever -->|"retrieve_tool_name()"| ToolManager
    ToolManager -->|"similarity_search"| VectorDB
    VectorDB -->|"returns relevant tools"| ToolManager
    ToolManager -->|"returns tool names"| Retriever
    
    Executor -->|"get_tool_code()"| ToolManager
    ToolManager -->|"returns tool code"| Executor
    Executor -->|"generates invocation"| LLM
    Executor -->|"executes tool"| Environment["Environment System"]
```

Sources:
- [oscopilot/modules/base_module.py:14-26]()
- [oscopilot/tool_repository/manager/tool_manager.py:226-258]()
- [oscopilot/utils/llms.py:20-70]()
- [oscopilot/utils/llms.py:73-133]()

## Conclusion

The Tool Repository system is a crucial component of the OS-Copilot framework that enables the FRIDAY Agent to access, manage, and utilize a diverse set of tools. Through its integration with vector databases and embedding models, it provides efficient semantic search capabilities, allowing FRIDAY to find the most relevant tools for completing tasks. The system's flexible architecture supports different types of tools and embedding models, making it adaptable to various use cases and deployment scenarios.

---

# Page: Tool Manager

# Tool Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env_template](.env_template)
- [examples/LLAMA3/Readme.md](examples/LLAMA3/Readme.md)
- [examples/LLAMA3/test_llama3.py](examples/LLAMA3/test_llama3.py)
- [oscopilot/modules/base_module.py](oscopilot/modules/base_module.py)
- [oscopilot/tool_repository/manager/tool_manager.py](oscopilot/tool_repository/manager/tool_manager.py)
- [oscopilot/utils/llms.py](oscopilot/utils/llms.py)

</details>



The Tool Manager is a core component of the OS-Copilot framework that manages the collection of tools available to the FRIDAY Agent. It provides a centralized system for storing, retrieving, and organizing tools, making them accessible through semantic search capabilities. This document explains how the Tool Manager works, its architecture, and how it manages the tool repository.

For information about adding custom tools to the system, see [Adding Custom Tools](#3.2).

## 1. Overview

The Tool Manager serves as an intelligent tool repository system that enables the FRIDAY Agent to discover and utilize the most appropriate tools for a given task. It maintains a collection of tools, where each tool consists of code, a description, and other metadata.

Key responsibilities include:
- Storing and organizing tools in a structured repository
- Semantic search capabilities through vector embeddings
- Adding new tools to the system
- Retrieving relevant tools based on natural language queries
- Managing tool metadata

Sources: [oscopilot/tool_repository/manager/tool_manager.py:21-50]()

## 2. Architecture

### 2.1 System Architecture

```mermaid
graph TD
    subgraph "Tool Manager System"
        TM["ToolManager"]
        VDB[(Vector Database)]
        Tools["Tool Collection"]
        FileSystem["File System Storage"]
    end

    subgraph "External Components"
        FRIDAY["FRIDAY Agent"]
        EmbeddingModel["Embedding Model (OpenAI/OLLAMA)"]
        CLI["CLI Tool Interface"]
    end

    FRIDAY -->|"retrieve_tool_name(query)"| TM
    CLI -->|"add_tool/delete_tool"| TM
    
    TM -->|"similarity_search"| VDB
    TM <-->|"read/write"| Tools
    TM <-->|"persist tools"| FileSystem
    TM -->|"embedding requests"| EmbeddingModel
    VDB -->|"return similar tools"| TM
    
    subgraph "File System Structure"
        JSON["generated_tools.json"]
        CodeFiles["tool_code/*.py"]
        DescFiles["tool_description/*.txt"]
    end
    
    FileSystem --> JSON
    FileSystem --> CodeFiles
    FileSystem --> DescFiles
```

The Tool Manager connects the FRIDAY Agent with the tool repository, providing semantic search capabilities to find the most appropriate tools for a given task. It interfaces with an embedding model (either OpenAI or OLLAMA) for creating vector representations of tool descriptions.

Sources: [oscopilot/tool_repository/manager/tool_manager.py:21-83](), [.env_template:1-22]()

### 2.2 Data Flow

```mermaid
sequenceDiagram
    participant FA as "FRIDAY Agent"
    participant TM as "ToolManager"
    participant VDB as "Vector Database (Chroma)"
    participant FS as "File System"
    participant EM as "Embedding Model"
    
    Note over TM: Initialization
    TM->>FS: Load generated_tools.json
    TM->>EM: Initialize embedding function
    TM->>VDB: Initialize vector database
    
    Note over FA,TM: Tool Retrieval Flow
    FA->>TM: retrieve_tool_name(query, k=10)
    TM->>VDB: similarity_search_with_score(query, k)
    VDB->>EM: Generate embeddings for query
    EM->>VDB: Return embeddings
    VDB->>TM: Return matching documents with scores
    TM->>FA: Return relevant tool names
    
    Note over TM,FS: Tool Addition Flow
    TM->>VDB: Check if tool exists
    TM->>EM: Generate embeddings for tool description
    TM->>VDB: Add tool to vector database
    TM->>FS: Write tool code to tool_code directory
    TM->>FS: Write tool description to tool_description directory
    TM->>FS: Update generated_tools.json
    TM->>VDB: Persist vector database
```

This diagram illustrates the key data flows in the Tool Manager system, including initialization, tool retrieval, and tool addition processes.

Sources: [oscopilot/tool_repository/manager/tool_manager.py:52-83](), [oscopilot/tool_repository/manager/tool_manager.py:155-209](), [oscopilot/tool_repository/manager/tool_manager.py:226-258]()

## 3. Implementation Details

### 3.1 ToolManager Class

The `ToolManager` class is the core component that handles all tool management functionality. It maintains a dictionary of tools in memory and persists them to the file system.

Key attributes:
- `generated_tools`: Dictionary mapping tool names to their code and description
- `generated_tool_repo_dir`: Directory where tools are stored
- `vectordb_path`: Path to the vector database
- `vectordb`: Chroma vector database instance for similarity search

Key methods:
| Method | Purpose |
|--------|---------|
| `__init__` | Initializes the tool manager with a repository directory |
| `programs` | Property that returns all tool code concatenated |
| `descriptions` | Property that returns a dictionary of tool names to descriptions |
| `tool_names` | Property that returns all tool names |
| `get_tool_code` | Retrieves code for a specific tool |
| `add_new_tool` | Adds a new tool to the collection |
| `exist_tool` | Checks if a tool exists |
| `retrieve_tool_name` | Retrieves tool names based on similarity search |
| `retrieve_tool_description` | Retrieves descriptions for specified tools |
| `retrieve_tool_code` | Retrieves code for specified tools |
| `delete_tool` | Deletes a tool from the collection |

Sources: [oscopilot/tool_repository/manager/tool_manager.py:21-299]()

### 3.2 Vector Database Integration

The Tool Manager uses Langchain's Chroma vector database for storing and retrieving tool descriptions based on semantic similarity. The vector database enables efficient retrieval of the most relevant tools for a given task description.

```mermaid
graph TD
    subgraph "Vector Database System"
        TDesc["Tool Descriptions"]
        Embed["Embedding Function"]
        Chroma["Chroma Database"]
        Query["Query String"]
    end
    
    TDesc -->|"vectorize"| Embed
    Embed -->|"store vectors"| Chroma
    Query -->|"vectorize"| Embed
    Embed -->|"query vector"| Chroma
    Chroma -->|"similarity results"| Results["Top K Similar Tools"]
    
    subgraph "Embedding Models"
        OpenAI["OpenAIEmbeddings"]
        OLLAMA["OllamaEmbeddings"]
    end
    
    Embed --- OpenAI
    Embed --- OLLAMA
```

The embedding function converts tool descriptions into vector representations that can be efficiently searched. The Tool Manager supports two types of embedding models:
1. OpenAI embeddings (using the OpenAI API)
2. OLLAMA embeddings (for local model deployment)

The choice of embedding model is configured through environment variables.

Sources: [oscopilot/tool_repository/manager/tool_manager.py:67-79](), [.env_template:15-21]()

### 3.3 Tool Storage Structure

The Tool Manager organizes tools in a structured file system:

```mermaid
graph TD
    RepoDir["generated_tool_repo_dir"]
    JSON["generated_tools.json"]
    CodeDir["tool_code/"]
    DescDir["tool_description/"]
    VectorDir["vectordb/"]
    
    RepoDir --> JSON
    RepoDir --> CodeDir
    RepoDir --> DescDir
    RepoDir --> VectorDir
    
    CodeDir --> CodeFiles["*.py files"]
    DescDir --> DescFiles["*.txt files"]
```

- `generated_tools.json`: Central JSON file mapping tool names to their code and descriptions
- `tool_code/`: Directory containing individual Python files for each tool
- `tool_description/`: Directory containing text files with tool descriptions
- `vectordb/`: Directory where the Chroma vector database is persisted

Sources: [oscopilot/tool_repository/manager/tool_manager.py:56-64](), [oscopilot/tool_repository/manager/tool_manager.py:200-206]()

## 4. Key Operations

### 4.1 Tool Retrieval

The most common operation performed by the Tool Manager is retrieving relevant tools based on a natural language query. This is done through the `retrieve_tool_name` method, which performs these steps:

1. Take a query string and maximum number of tools to retrieve (k)
2. Perform similarity search in the vector database
3. Extract tool names from search results
4. Return the list of relevant tool names

This function is typically called by the FRIDAY Agent when processing a task to find the most appropriate tools.

```python
# Example usage:
tool_names = tool_manager.retrieve_tool_name("Open a file and count the lines of code", k=5)
```

Sources: [oscopilot/tool_repository/manager/tool_manager.py:226-258]()

### 4.2 Adding New Tools

New tools can be added to the system through the `add_new_tool` method. This process involves:

1. Taking tool information (name, code, description)
2. Checking if the tool already exists (and removing it if it does)
3. Adding the tool description to the vector database
4. Updating the in-memory tool dictionary
5. Writing the tool code and description to the file system
6. Updating the generated_tools.json file
7. Persisting changes to the vector database

The Tool Manager also provides a command-line interface for adding tools through the `add_tool` function.

Sources: [oscopilot/tool_repository/manager/tool_manager.py:155-209](), [oscopilot/tool_repository/manager/tool_manager.py:373-409]()

### 4.3 Deleting Tools

Tools can be removed from the system through the `delete_tool` method, which:

1. Removes the tool from the vector database
2. Removes the tool from the generated_tools.json file
3. Deletes the tool's code and description files from the file system

The command-line interface also provides a way to delete tools.

Sources: [oscopilot/tool_repository/manager/tool_manager.py:301-356](), [oscopilot/tool_repository/manager/tool_manager.py:412-425]()

## 5. Command-Line Interface

The Tool Manager provides a command-line interface for managing tools, implemented in the `main` function. The CLI supports adding and deleting tools.

Usage examples:
```bash
# Add a new tool
python oscopilot/tool_repository/manager/tool_manager.py --add --tool_name my_tool --tool_path path/to/tool.py

# Delete a tool
python oscopilot/tool_repository/manager/tool_manager.py --delete --tool_name my_tool
```

The CLI leverages helper functions:
- `add_tool`: Extracts description from code docstring and adds the tool
- `delete_tool`: Removes a tool from the repository
- `print_error_and_exit`: Handles error conditions

Sources: [oscopilot/tool_repository/manager/tool_manager.py:467-515]()

## 6. Integration with LLM Systems

The Tool Manager integrates with Language Learning Models through the embedding functionality. It supports both OpenAI and OLLAMA embedding models, which are configured through environment variables:

```
MODEL_NAME="gpt-3.5-turbo-0125"
MODEL_TYPE="OpenAI"  # OpenAI or OLLAMA
OPENAI_API_KEY=""
OPENAI_ORGANIZATION=""

# LLAMA in local server
# MODEL_NAME="llama3"
# MODEL_TYPE="OLLAMA"
# EMBED_MODEL_TYPE="OLLAMA"
# EMBED_MODEL_NAME="nomic-embed-text"
# MODEL_SERVER="http://localhost:11434"
```

For OLLAMA embedding models, the Tool Manager connects to a local OLLAMA server running models like llama3 or nomic-embed-text.

Sources: [.env_template:1-22](), [oscopilot/tool_repository/manager/tool_manager.py:67-79](), [examples/LLAMA3/Readme.md:1-47]()

## 7. Integration with FRIDAY Agent

The FRIDAY Agent interacts with the Tool Manager primarily through the `retrieve_tool_name` method to find relevant tools for a given task. The typical workflow is:

1. FRIDAY Agent receives a task from the user
2. The agent sends a query to the Tool Manager to find relevant tools
3. The Tool Manager returns a list of tool names
4. FRIDAY Agent retrieves tool descriptions or code as needed
5. The agent uses the tools to complete the task

This integration allows FRIDAY to leverage a growing repository of tools and find the most appropriate ones for each task through semantic search.

Sources: [oscopilot/tool_repository/manager/tool_manager.py:226-258]()

---

# Page: Adding Custom Tools

# Adding Custom Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/release.md](docs/release.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/source/tutorials/add_tool.rst](docs/source/tutorials/add_tool.rst)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document explains how to extend OS-Copilot's capabilities by creating and adding custom tools to the FRIDAY agent. Custom tools allow you to enhance FRIDAY's functionality by providing specialized capabilities tailored to your needs. For information about using pre-built API tools, see [API Tools](#3.3).

Sources: [README.md:76-85](), [docs/source/tutorials/add_tool.rst:1-4]()

## Tool System Architecture

The tool system in OS-Copilot is managed by the ToolManager, which stores tools in a vector database for efficient retrieval based on semantic search. When FRIDAY needs to perform a task, it searches for the most relevant tools in this database.

### Tool Management System Diagram

```mermaid
graph TD
    User["User"] -->|"Adds Custom Tool"| TMScript["tool_manager.py script"]
    TMScript -->|"Registers"| TM["ToolManager"]
    
    TM -->|"Stores"| VectorDB[("Vector Database")]
    TM -->|"Manages"| ToolFiles["Tool Files"]
    TM -->|"Updates"| ToolRegistry["generated_tools.json"]
    
    subgraph "Tool Types"
        BasicTools["Basic Tools"]
        APITools["API Tools"]
        GeneratedTools["Generated Tools"]
        UserTools["User-defined Tools"]
    end
    
    FridayAgent["FRIDAY Agent"] -->|"Retrieves tools"| TM
    
    TM -->|"Contains"| BasicTools
    TM -->|"Contains"| APITools
    TM -->|"Contains"| GeneratedTools
    TM -->|"Contains"| UserTools
    
    TM -->|"Semantic Search"| VectorDB
    VectorDB -->|"Returns"| RelevantTools["Relevant Tools"]
    
    TM -->|"Embedding"| EmbedFunction["Embedding Function"]
    EmbedFunction -->|"OpenAI/OLLAMA"| EmbedModel["Embedding Model"]
```

Sources: [docs/release.md:15-17]()

## Creating a Custom Tool

In OS-Copilot, tools are implemented as Python functions (previously they were classes). Each tool function should have a clear name, comprehensive docstrings, and proper parameter documentation.

Here's an example of a well-structured tool function:

```python
def create_folder(working_directory, folder_name):
    """
    Create a folder under the specified working directory or the default working directory.

    Args:
    working_directory (str): The path of the working directory. If not provided, the default working directory will be used.
    folder_name (str): The name of the folder to be created. Default is 'myfold'.

    Returns:
    None
    """
    # Check if the working_directory is provided, if not, use the default working directory
    if working_directory:
        os.chdir(working_directory)

    # Create the folder
    os.makedirs(folder_name)
```

Sources: [docs/source/tutorials/add_tool.rst:73-99](), [docs/release.md:16]()

### Tool Function Structure

To ensure your custom tool works seamlessly with OS-Copilot, follow these structural requirements:

```mermaid
graph TD
    TF["Tool Function"] -->|"Contains"| FN["Function Name"]
    TF -->|"Contains"| DS["Docstring"]
    TF -->|"Contains"| PA["Parameters"]
    TF -->|"Contains"| FB["Function Body"]
    TF -->|"Contains"| RT["Return Value"]
    
    DS -->|"Describes"| FP["Function Purpose"]
    DS -->|"Documents"| PI["Parameter Info"]
    DS -->|"Specifies"| RI["Return Info"]
    
    PA -->|"May Include"| RP["Required Parameters"]
    PA -->|"May Include"| OP["Optional Parameters"]
    
    FB -->|"Implements"| TL["Tool Logic"]
    FB -->|"Handles"| EH["Error Handling"]
```

Sources: [docs/source/tutorials/add_tool.rst:100-125]()

### Tool Function Requirements

1. **Function Name**: Choose a clear, descriptive name that reflects the tool's purpose. It's recommended to use the same name as the file for consistency.
2. **Docstring**: Include a comprehensive docstring that explains what the tool does, its parameters, and what it returns.
3. **Parameters**: Document each parameter with its type and purpose.
4. **Return Value**: Specify what the function returns, even if it's None.
5. **Error Handling**: Include proper error handling to ensure the tool fails gracefully.
6. **Imports**: Include necessary imports at the top of your file.

Sources: [docs/source/tutorials/add_tool.rst:100-125]()

## Adding a Tool to FRIDAY

Once you've created your custom tool function, you can add it to FRIDAY using the `tool_manager.py` script. This script validates your tool, extracts its metadata, creates embeddings for semantic search, and updates the tool registry.

### Tool Addition Workflow

```mermaid
sequenceDiagram
    participant User
    participant TMScript as tool_manager.py
    participant TM as ToolManager
    participant VDB as Vector Database
    participant TR as Tool Registry
    
    User->>TMScript: python tool_manager.py --add --tool_name name --tool_path path
    TMScript->>TM: Add tool
    TM->>TM: Validate tool code
    TM->>TM: Extract tool metadata
    TM->>VDB: Create embeddings
    TM->>TR: Update tool registry
    TM-->>TMScript: Tool added successfully
    TMScript-->>User: Success message
```

Sources: [docs/source/tutorials/add_tool.rst:23-36](), [README.md:87-99]()

### Step-by-Step Instructions

1. Save your tool function in a Python file (e.g., `my_custom_tool.py`).
2. Run the `tool_manager.py` script with the `--add` flag:

```shell
python oscopilot/tool_repository/manager/tool_manager.py --add --tool_name my_custom_tool --tool_path /path/to/my_custom_tool.py
```

Replace `my_custom_tool` with the name you want to give your tool and `/path/to/my_custom_tool.py` with the path to your tool file.

Sources: [docs/source/tutorials/add_tool.rst:37-45](), [README.md:91-95]()

### Using Pre-Built Tools from FRIDAY-Gizmos

OS-Copilot maintains an open-source library of pre-built tools called "FRIDAY-Gizmos" that you can add to your setup. To use these tools:

1. Clone the FRIDAY-Gizmos repository:
```shell
git clone https://github.com/OS-Copilot/FRIDAY-Gizmos.git
```

2. Navigate to the FRIDAY-Gizmos directory:
```shell
cd FRIDAY-Gizmos
```

3. Choose a tool from the repository and add it to FRIDAY using the `tool_manager.py` script as described above.

For example, to add the `create_folder` tool from the Basic directory:
```shell
python oscopilot/tool_repository/manager/tool_manager.py --add --tool_name create_folder --tool_path Basic/create_folder.py
```

Sources: [docs/source/tutorials/add_tool.rst:8-21](), [docs/source/tutorials/add_tool.rst:37-45](), [README.md:87-99]()

## Removing a Tool

If you need to remove a tool from FRIDAY's repository, you can use the `tool_manager.py` script with the `--delete` flag:

```shell
python oscopilot/tool_repository/manager/tool_manager.py --delete --tool_name my_custom_tool
```

Replace `my_custom_tool` with the name of the tool you want to remove.

Sources: [docs/source/tutorials/add_tool.rst:46-72](), [README.md:97-99]()

## Tool Repository Overview

The OS-Copilot tool repository contains various types of tools:

| Tool Type | Description | Examples |
|-----------|-------------|----------|
| Basic Tools | Fundamental tools that perform common operations | File operations, text processing |
| API Tools | Tools that interact with external services and APIs | Bing Search, Wolfram Alpha |
| Generated Tools | Tools created dynamically by FRIDAY during task execution | Task-specific generated code |
| User-defined Tools | Custom tools added by users to extend FRIDAY's capabilities | Your custom tools |

Sources: [README.md:87-99]()

## Best Practices for Tool Development

To create effective and maintainable tools for OS-Copilot, follow these best practices:

1. **Single Responsibility**: Each tool should focus on a single, well-defined task.
2. **Clear Documentation**: Provide comprehensive documentation in the docstring to help FRIDAY understand when and how to use the tool.
3. **Proper Error Handling**: Include error handling to ensure the tool fails gracefully and provides helpful error messages.
4. **Consistent Naming**: Use clear, descriptive names that follow consistent naming conventions.
5. **Parameter Validation**: Validate input parameters to prevent unexpected behavior.
6. **Reusability**: Design tools to be reusable in various contexts.
7. **Contribute Back**: Consider contributing your useful tools to the FRIDAY-Gizmos repository to benefit the entire community.

By following these guidelines, you can create powerful custom tools that enhance FRIDAY's capabilities and help it automate a wider range of tasks.

Sources: [docs/source/tutorials/add_tool.rst:128-137]()

---

# Page: API Tools

# API Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/GAIA/run_GAIA.py](examples/GAIA/run_GAIA.py)
- [oscopilot/modules/planner/friday_planner.py](oscopilot/modules/planner/friday_planner.py)
- [oscopilot/prompts/general_pt.py](oscopilot/prompts/general_pt.py)
- [oscopilot/tool_repository/manager/api_server.py](oscopilot/tool_repository/manager/api_server.py)

</details>



This page documents the API Tools component of the OS-Copilot system. API Tools provide FRIDAY with capabilities to interact with external services, extending the agent's abilities beyond the local machine. Unlike basic tools that operate within the local environment, API Tools allow FRIDAY to access web services, perform searches, process multimedia content, and solve complex mathematical problems.

For information about managing tools in general, see [Tool Manager](#3.1). For adding custom tools, see [Adding Custom Tools](#3.2).

## 1. Available API Tools

The OS-Copilot system includes several API Tools that connect to external services:

| API Tool | Description | Purpose |
|----------|-------------|---------|
| Bing Search | Access to Microsoft Bing search engine | Web search, image search, and web content loading |
| Wolfram Alpha | Integration with Wolfram Alpha computational engine | Mathematical problem solving, data analysis |
| Audio2Text | Audio transcription service | Convert audio files to text transcriptions |
| Image Caption | Image analysis service | Generate descriptive captions for images |

Sources: [oscopilot/tool_repository/manager/api_server.py:10-13](), [oscopilot/tool_repository/manager/api_server.py:35-40]()

## 2. API Server Architecture

The API Tools in OS-Copilot are implemented as a FastAPI server that acts as a middleware between the FRIDAY agent and external services. This architecture enables a clean separation of concerns and provides a unified interface for all API tools.

```mermaid
graph TD
    subgraph "API Server" 
        FastAPI["FastAPI Application"]
        LoggingMiddleware["Logging Middleware"]
        
        FastAPI --- LoggingMiddleware
        
        subgraph "API Routers"
            BingRouter["Bing Router"]
            AudioRouter["Audio2Text Router"]
            ImageRouter["Image Caption Router"]
            WolframRouter["Wolfram Alpha Router"]
        end
        
        FastAPI --- BingRouter
        FastAPI --- AudioRouter
        FastAPI --- ImageRouter
        FastAPI --- WolframRouter
    end
    
    FridayAgent["FRIDAY Agent"] --> FastAPI
    
    BingRouter --> BingAPI["Bing API"]
    AudioRouter --> AudioAPI["Audio Processing API"]
    ImageRouter --> ImageAPI["Image Analysis API"]
    WolframRouter --> WolframAPI["Wolfram Alpha API"]
```

The API server is defined in the `api_server.py` file, which:
1. Creates a FastAPI application
2. Defines a logging middleware to track requests and responses
3. Imports and registers routers for each API service
4. Configures which services are available

The server uses a modular design where each API tool is implemented as a separate router, making it easy to add new services or modify existing ones.

Sources: [oscopilot/tool_repository/manager/api_server.py:1-55]()

## 3. Integration with FRIDAY Agent

The API Tools are integrated with the FRIDAY agent through the planning and execution systems. When planning a task, FRIDAY considers available API tools alongside other tools to create an execution plan.

```mermaid
sequenceDiagram
    participant User
    participant FridayAgent as "FRIDAY Agent"
    participant FridayPlanner as "FRIDAY Planner"
    participant LLM as "Language Model"
    participant APITools as "API Tools"
    participant ExternalAPI as "External Services"
    
    User->>FridayAgent: Submit task
    FridayAgent->>FridayPlanner: Plan task execution
    FridayPlanner->>FridayPlanner: get_open_api_description_pair()
    FridayPlanner->>LLM: Generate plan with API tools
    LLM-->>FridayPlanner: Return execution plan
    FridayPlanner-->>FridayAgent: Return subtasks
    
    loop For each API subtask
        FridayAgent->>APITools: Execute API call
        APITools->>ExternalAPI: Forward request
        ExternalAPI-->>APITools: Return response
        APITools-->>FridayAgent: Return processed result
    end
    
    FridayAgent-->>User: Return final result
```

The integration follows these key steps:
1. During planning, the `FridayPlanner` calls `get_open_api_description_pair()` to retrieve descriptions of available API tools
2. These descriptions are included in the prompt sent to the LLM to create a task execution plan
3. When an API tool is selected for a subtask, the FRIDAY agent invokes it through the tool execution system
4. Results from API calls are integrated into the overall task execution

Sources: [oscopilot/modules/planner/friday_planner.py:4](), [oscopilot/modules/planner/friday_planner.py:53-55]()

## 4. API Tool Implementation Details

### 4.1 Bing Search

The Bing Search API tool provides three main capabilities:
- Web search: Search the web for information
- Image search: Find relevant images on the web
- Web loader: Extract content from specific web pages

This tool is particularly useful for tasks that require up-to-date information from the internet or specific visual content.

### 4.2 Wolfram Alpha

The Wolfram Alpha API tool connects to the Wolfram Alpha computational knowledge engine, allowing FRIDAY to:
- Solve mathematical problems
- Access scientific data
- Perform complex calculations
- Analyze structured data

### 4.3 Audio2Text

The Audio2Text API tool provides audio transcription capabilities, enabling FRIDAY to:
- Convert audio files to text
- Extract information from recorded speech
- Work with audio data in textual form

### 4.4 Image Caption

The Image Caption API tool analyzes images and generates descriptive text, allowing FRIDAY to:
- Understand the content of images
- Generate descriptions of visual data
- Work with visual information in textual form

Sources: [oscopilot/tool_repository/manager/api_server.py:36-39]()

## 5. Using API Tools in Tasks

When working with FRIDAY, API tools can be utilized for various tasks. Here's an example of how the API tools might be used in a practical scenario from the GAIA testing framework:

```mermaid
graph TD
    subgraph "Task Execution Flow"
        UserQuery["User Query"]
        FridayAgent["FRIDAY Agent"]
        TaskPlanning["Task Planning"]
        APIToolExecution["API Tool Execution"]
        ResultProcessing["Result Processing"]
        Answer["Final Answer"]
    end
    
    UserQuery --> FridayAgent
    FridayAgent --> TaskPlanning
    TaskPlanning --> APIToolExecution
    APIToolExecution --> ResultProcessing
    ResultProcessing --> Answer
    
    subgraph "API Tools Used"
        BingSearch["Bing Search"]
        WolframAlpha["Wolfram Alpha"]
        AudioTranscription["Audio2Text"]
        ImageAnalysis["Image Caption"]
    end
    
    APIToolExecution --> BingSearch
    APIToolExecution --> WolframAlpha
    APIToolExecution --> AudioTranscription
    APIToolExecution --> ImageAnalysis
```

In the GAIA example, the agent processes a query, decides which API tools to use, executes them, and then extracts the relevant answer from the results. The system includes post-processing to format the answers according to the question requirements.

Sources: [examples/GAIA/run_GAIA.py:58-64](), [oscopilot/prompts/general_pt.py:2-70]()

## 6. Adding New API Tools

To add a new API tool to the OS-Copilot system, follow these steps:

1. Create a new service module in the `oscopilot/tool_repository/api_tools/` directory
2. Implement a FastAPI router for your service
3. Add your router to the `services` dictionary in `api_server.py`
4. Add your service name to the `server_list` in `api_server.py` to enable it

The structure of a typical API tool service includes:
- A FastAPI router definition
- Endpoint handlers for the service's functionality
- Integration with the external API
- Response formatting logic

Sources: [oscopilot/tool_repository/manager/api_server.py:35-47]()

## 7. API Tool Configuration

The API tools use environment variables for configuration, loaded through the dotenv package. This allows for secure storage of API keys and other sensitive information.

Additionally, a `ConfigManager` class is available for applying proxy settings when needed, though this functionality is commented out in the current implementation.

For proper operation of API tools, ensure the necessary environment variables are set in the `.env` file, particularly API keys for external services.

Sources: [oscopilot/tool_repository/manager/api_server.py:1-7](), [oscopilot/tool_repository/manager/api_server.py:49-50]()

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env_template](.env_template)
- [examples/LLAMA3/Readme.md](examples/LLAMA3/Readme.md)
- [examples/LLAMA3/test_llama3.py](examples/LLAMA3/test_llama3.py)
- [oscopilot/agents/friday_agent.py](oscopilot/agents/friday_agent.py)
- [oscopilot/modules/base_module.py](oscopilot/modules/base_module.py)
- [oscopilot/modules/executor/friday_executor.py](oscopilot/modules/executor/friday_executor.py)
- [oscopilot/prompts/friday_pt.py](oscopilot/prompts/friday_pt.py)
- [oscopilot/tool_repository/__init__.py](oscopilot/tool_repository/__init__.py)
- [oscopilot/tool_repository/manager/tool_manager.py](oscopilot/tool_repository/manager/tool_manager.py)
- [oscopilot/utils/config.py](oscopilot/utils/config.py)
- [oscopilot/utils/llms.py](oscopilot/utils/llms.py)

</details>



This document provides detailed technical information for developers working with the OS-Copilot codebase. It covers the system's configuration, LLM integration, prompt system, architecture of the FRIDAY agent, tool management infrastructure, and environment integration. Unlike the Core Components section that focuses on high-level concepts, this page delves into implementation details, class relationships, and technical workflows.

For an overview of the OS-Copilot framework and FRIDAY assistant, see [Overview](#1). For information about the core components, see [Core Components](#2).

## System Configuration

OS-Copilot uses environment variables for configuration. These variables control which language models are used, authentication credentials, and system behavior.

### Environment Configuration

The environment variables are typically defined in a `.env` file. A template is provided in the repository:

```
MODEL_NAME="gpt-3.5-turbo-0125"     # LLM to use
MODEL_TYPE="OpenAI"                 # Provider (OpenAI or OLLAMA)
OPENAI_API_KEY=""                   # API key for OpenAI
OPENAI_ORGANIZATION=""              # Organization ID for OpenAI
# MODEL_SERVER="http://localhost:11434" # URL for local model server (OLLAMA)
# EMBED_MODEL_TYPE="OLLAMA"         # Embedding model provider
# EMBED_MODEL_NAME="nomic-embed-text" # Embedding model name
```

These environment variables are loaded and used throughout the system to configure components.

Sources: [.env_template:1-22]()

### Configuration System

The `Config` class in `config.py` implements a singleton pattern to manage and provide access to configuration parameters throughout the system:

```mermaid
graph TD
    subgraph "Configuration System"
        EnvFile["'.env' File"] -->|"load_dotenv()"| EnvVars["Environment Variables"]
        EnvVars -->|"Configure"| BaseModule["BaseModule Class"]
        CmdArgs["Command Line Arguments"] -->|"setup_config()"| ConfigClass["Config Singleton"]
        ConfigClass -->|"get_parameter()"| Components["System Components"]
    end
    
    subgraph "Configuration Parameters"
        ModelParams["Model Parameters"]
        ApiParams["API Parameters"]
        ToolRepoParams["Tool Repository Path"]
        WorkingDirParams["Working Directory"]
        LoggingParams["Logging Configuration"]
    end
    
    ConfigClass --> ModelParams
    ConfigClass --> ApiParams
    ConfigClass --> ToolRepoParams
    ConfigClass --> WorkingDirParams
    ConfigClass --> LoggingParams
```

The `setup_config()` function creates and initializes the configuration object from command-line arguments, and sets up logging. Key configuration parameters include:

- `generated_tool_repo_path`: Location of generated tools
- `working_dir`: Working directory for the system
- `max_repair_iterations`: Maximum attempts to repair failed tools
- `score`: Threshold score for storing generated tools

Sources: 
- [oscopilot/utils/config.py:11-138]()
- [oscopilot/modules/base_module.py:10-26]()

## LLM Integration

OS-Copilot supports multiple LLM backends through a common interface. The system currently integrates with:

1. OpenAI API (for GPT models)
2. OLLAMA (for local models like Llama3)

### LLM Classes

The LLM integration is implemented in `llms.py`, which provides classes with a consistent interface:

```mermaid
graph TD
    subgraph "LLM Integration System"
        BaseModule["BaseModule"] -->|"Initializes"| LLMProvider["LLM Provider"]
        
        LLMProvider -->|"MODEL_TYPE='OpenAI'"| OpenAIClass["OpenAI Class"]
        LLMProvider -->|"MODEL_TYPE='OLLAMA'"| OLLAMAClass["OLLAMA Class"]
        
        OpenAIClass -->|"API Call"| OpenAIAPI["OpenAI API"]
        OLLAMAClass -->|"HTTP Request"| OLLAMAServer["OLLAMA Server"]
    end
    
    subgraph "Common Interface"
        OpenAIClass -->|"Implements"| ChatMethod["chat(messages, temperature)"]
        OLLAMAClass -->|"Implements"| ChatMethod
    end
    
    ChatMethod -->|"Returns"| Response["LLM Response"]
    FridayComponents["Friday Components"] -->|"Use"| ChatMethod
```

The `BaseModule` class initializes the appropriate LLM provider based on the environment configuration. Both LLM provider classes implement a `chat()` method that takes a list of messages and returns the model's response.

Sources:
- [oscopilot/utils/llms.py:20-133]()
- [oscopilot/modules/base_module.py:14-26]()
- [examples/LLAMA3/Readme.md:1-53]()

## Prompt System

OS-Copilot uses a structured prompt system to guide the LLM's behavior in different contexts. The prompts are organized in a hierarchical dictionary in `friday_pt.py`.

### Prompt Structure

```mermaid
graph TD
    subgraph "Prompt Dictionary Structure"
        PromptDict["prompt Dictionary"] -->|"Contains"| Categories["Prompt Categories"]
        
        Categories --> ExecutePrompt["execute_prompt"]
        Categories --> PlanningPrompt["planning_prompt"]
        Categories --> RetrievePrompt["retrieve_prompt"]
        Categories --> SelfLearningPrompt["self_learning_prompt"]
        Categories --> TextExtractPrompt["text_extract_prompt"]
        
        ExecutePrompt -->|"Contains"| ShellGenerate["_SYSTEM_SHELL_APPLESCRIPT_GENERATE_PROMPT"]
        ExecutePrompt -->|"Contains"| PythonGenerate["_SYSTEM_PYTHON_SKILL_AND_INVOKE_GENERATE_PROMPT"]
        ExecutePrompt -->|"Contains"| ShellAmend["_SYSTEM_SHELL_APPLESCRIPT_AMEND_PROMPT"]
        ExecutePrompt -->|"Contains"| PythonAmend["_SYSTEM_PYTHON_SKILL_AMEND_AND_INVOKE_PROMPT"]
        ExecutePrompt -->|"Contains"| TaskJudge["_SYSTEM_TASK_JUDGE_PROMPT"]
        ExecutePrompt -->|"Contains"| ToolUsage["_SYSTEM_TOOL_USAGE_PROMPT"]
        ExecutePrompt -->|"Contains"| QA["_SYSTEM_QA_PROMPT"]
        
        PlanningPrompt -->|"Contains"| TaskDecompose["_SYSTEM_TASK_DECOMPOSE_PROMPT"]
        PlanningPrompt -->|"Contains"| TaskReplan["_SYSTEM_TASK_REPLAN_PROMPT"]
    end
```

Each prompt category contains system and user prompts. System prompts define the LLM's role and capabilities, while user prompts contain placeholders for dynamic information that is filled in at runtime.

For example, the `_SYSTEM_PYTHON_SKILL_AND_INVOKE_GENERATE_PROMPT` defines how the LLM should generate Python code, while the corresponding user prompt contains placeholders for task description, working directory, etc.

Sources:
- [oscopilot/prompts/friday_pt.py:1-560]()
- [oscopilot/agents/friday_agent.py:34-36]()

## FRIDAY Agent Architecture

The FRIDAY agent is the central orchestrator in the OS-Copilot system, coordinating the planning, retrieval, and execution components.

### Agent Components and Initialization

```mermaid
graph TD
    subgraph "FridayAgent Initialization"
        FridayAgent["FridayAgent Class"] -->|"Initializes"| Components["Agent Components"]
        
        Components --> Planner["FridayPlanner"]
        Components --> Retriever["FridayRetriever"]
        Components --> Executor["FridayExecutor"]
        
        PromptDict["prompt Dictionary"] -->|"planning_prompt"| Planner
        PromptDict["prompt Dictionary"] -->|"retrieve_prompt"| Retriever
        PromptDict["prompt Dictionary"] -->|"execute_prompt"| Executor
        
        ToolManager["ToolManager"] -->|"Provides Tools"| Retriever
        ToolManager -->|"Provides Tools"| Executor
    end
```

The `FridayAgent` class is initialized with planner, retriever, and executor components, each configured with appropriate prompts from the prompt dictionary. The agent also uses a tool manager to access tools.

Sources:
- [oscopilot/agents/friday_agent.py:10-44]()

### Agent Execution Flow

The execution flow of the FRIDAY agent follows a pattern of planning, execution, and self-refinement:

```mermaid
sequenceDiagram
    participant User
    participant FridayAgent as "FridayAgent"
    participant Planner as "FridayPlanner"
    participant Retriever as "FridayRetriever"
    participant Executor as "FridayExecutor"
    participant ToolManager as "ToolManager"
    
    User->>FridayAgent: run(task)
    activate FridayAgent
    
    FridayAgent->>Planner: planning(task)
    activate Planner
    Planner->>Retriever: retrieve_tool_name(task)
    Retriever-->>Planner: relevant tool names
    Planner->>Retriever: retrieve_tool_description_pair(tool_names)
    Retriever-->>Planner: tool descriptions
    Planner->>Planner: decompose_task(task, tool_descriptions)
    Planner-->>FridayAgent: sub_tasks_list
    deactivate Planner
    
    loop For each sub_task
        FridayAgent->>FridayAgent: executing(sub_task, task)
        activate FridayAgent
        FridayAgent->>Retriever: retrieve_tool_name(description)
        Retriever-->>FridayAgent: relevant code
        FridayAgent->>Executor: generate_tool(task_name, description, node_type, ...)
        Executor-->>FridayAgent: code, invoke
        FridayAgent->>Executor: execute_tool(code, invoke, node_type)
        Executor-->>FridayAgent: execution_state
        deactivate FridayAgent
        
        FridayAgent->>FridayAgent: self_refining(sub_task, execution_state)
        activate FridayAgent
        
        alt Needs Judgment
            FridayAgent->>Executor: judging(tool_name, state, code, description)
            Executor-->>FridayAgent: JudgementResult
            
            alt status = "Amend"
                FridayAgent->>Executor: repairing(tool_name, code, description, state, critique, status)
                Executor-->>FridayAgent: RepairingResult
            else status = "Replan"
                FridayAgent->>Planner: replanning(tool_name, reasoning)
                Planner-->>FridayAgent: new_sub_task_list
            end
        end
        
        alt Tool successful and score >= threshold
            FridayAgent->>Executor: store_tool(tool_name, code)
            Executor->>ToolManager: add_new_tool(info)
        end
        deactivate FridayAgent
    end
    
    FridayAgent-->>User: task result
    deactivate FridayAgent
```

The key stages in this flow are:

1. **Planning**: The agent decomposes the high-level task into sub-tasks
2. **Execution**: Each sub-task is executed by generating and running code
3. **Self-refinement**: The agent evaluates execution results and repairs or replans if necessary

Sources:
- [oscopilot/agents/friday_agent.py:45-128]() - Core execution flow
- [oscopilot/agents/friday_agent.py:129-151]() - Planning process
- [oscopilot/agents/friday_agent.py:153-210]() - Execution process
- [oscopilot/agents/friday_agent.py:74-127]() - Self-refinement process
- [oscopilot/modules/executor/friday_executor.py:32-83]() - Tool generation
- [oscopilot/modules/executor/friday_executor.py:84-130]() - Tool execution

## Tool Management System

The Tool Manager is responsible for storing, retrieving, and managing tools. It uses vector embeddings for semantic search capabilities.

### Tool Manager Architecture

```mermaid
graph TD
    subgraph "Tool Management System"
        ToolManager["ToolManager Class"] -->|"Manages"| GeneratedTools["Generated Tools Dictionary"]
        ToolManager -->|"Uses"| VectorDB["Chroma Vector Database"]
        
        VectorDB -->|"Stores"| Embeddings["Tool Description Embeddings"]
        GeneratedTools -->|"Contains"| ToolEntries["Tool Entries"]
        
        ToolEntries -->|"Has"| ToolName["Tool Name"]
        ToolEntries -->|"Has"| ToolCode["Tool Code"]
        ToolEntries -->|"Has"| ToolDesc["Tool Description"]
    end
    
    subgraph "Storage System"
        GeneratedTools <-->|"Saved/Loaded as"| JSONFile["generated_tools.json"]
        ToolCode <-->|"Saved/Loaded as"| CodeFiles["[tool_name].py Files"]
        ToolDesc <-->|"Saved/Loaded as"| DescFiles["[tool_name].txt Files"]
    end
    
    subgraph "Embedding Models"
        VectorDB -->|"Uses"| EmbedFunc["Embedding Function"]
        EmbedFunc -->|"EMBED_MODEL_TYPE='OpenAI'"| OpenAIEmbed["OpenAIEmbeddings"]
        EmbedFunc -->|"EMBED_MODEL_TYPE='OLLAMA'"| OLLAMAEmbed["OllamaEmbeddings"]
    end
    
    subgraph "Key Methods"
        ToolManager -->|"Provides"| AddTool["add_new_tool(info)"]
        ToolManager -->|"Provides"| RetrieveTool["retrieve_tool_name(query, k)"]
        ToolManager -->|"Provides"| GetCode["retrieve_tool_code(tool_name)"]
        ToolManager -->|"Provides"| GetDesc["retrieve_tool_description(tool_name)"]
        ToolManager -->|"Provides"| DeleteTool["delete_tool(tool)"]
    end
```

The `ToolManager` class provides methods for:

1. **Adding tools**: Storing new tool code, description, and metadata
2. **Retrieving tools**: Finding relevant tools based on semantic similarity
3. **Deleting tools**: Removing tools from the repository

Tools are stored in three locations:
- A JSON file (`generated_tools.json`) containing tool metadata
- Python files containing tool code
- Text files containing tool descriptions

Sources:
- [oscopilot/tool_repository/manager/tool_manager.py:21-356]()
- [oscopilot/modules/executor/friday_executor.py:273-304]()

### Tool Retrieval Flow

```mermaid
sequenceDiagram
    participant Agent as "FridayAgent"
    participant Retriever as "FridayRetriever"
    participant ToolManager as "ToolManager"
    participant VectorDB as "Chroma Vector DB"
    
    Agent->>Retriever: retrieve_tool_name(description)
    activate Retriever
    Retriever->>ToolManager: retrieve_tool_name(query, k)
    activate ToolManager
    ToolManager->>VectorDB: similarity_search_with_score(query, k)
    VectorDB-->>ToolManager: matching documents and scores
    ToolManager-->>Retriever: list of tool names
    deactivate ToolManager
    Retriever-->>Agent: tool names
    deactivate Retriever
    
    Agent->>Retriever: retrieve_tool_code_pair(tool_names)
    activate Retriever
    Retriever->>ToolManager: retrieve_tool_code(tool_names)
    ToolManager-->>Retriever: tool codes
    Retriever-->>Agent: tool code dictionary
    deactivate Retriever
```

When the agent needs to find relevant tools, it queries the Tool Manager, which performs semantic similarity search using the Chroma vector database to find the most relevant tools.

Sources:
- [oscopilot/tool_repository/manager/tool_manager.py:226-258]()
- [oscopilot/agents/friday_agent.py:141-142]()

## Execution System

The Execution System is responsible for generating and running code to accomplish tasks.

### Executor Architecture

```mermaid
graph TD
    subgraph "Execution System"
        FridayExecutor["FridayExecutor Class"] -->|"Uses"| BaseModule["BaseModule"]
        BaseModule -->|"Provides"| LLM["Language Model Interface"]
        BaseModule -->|"Provides"| Environment["Environment Interface"]
        
        FridayExecutor -->|"Uses"| ToolManager["ToolManager"]
        FridayExecutor -->|"Contains"| ExecutionMethods["Execution Methods"]
        
        ExecutionMethods -->|"For Generation"| GenerateTool["generate_tool()"]
        ExecutionMethods -->|"For Execution"| ExecuteTool["execute_tool()"]
        ExecutionMethods -->|"For Evaluation"| JudgeTool["judge_tool()"]
        ExecutionMethods -->|"For Repair"| RepairTool["repair_tool()"]
        ExecutionMethods -->|"For API"| APITool["api_tool()"]
        ExecutionMethods -->|"For QA"| QATool["question_and_answer_tool()"]
    end
    
    subgraph "Execution Flow"
        GenerateTool -->|"Generates"| Code["Code"]
        GenerateTool -->|"Generates"| Invoke["Invocation"]
        Code -->|"Input to"| ExecuteTool
        Invoke -->|"Input to"| ExecuteTool
        ExecuteTool -->|"Produces"| State["Execution State"]
        State -->|"Input to"| JudgeTool
        JudgeTool -->|"Determines"| Status["Complete/Amend/Replan"]
        Status -->|"If Amend"| RepairTool
        RepairTool -->|"Generates New"| Code
    end
```

The `FridayExecutor` class implements methods for:

1. **Code Generation**: Creating code based on task descriptions
2. **Code Execution**: Running code in the appropriate environment
3. **Result Judgment**: Evaluating execution results
4. **Code Repair**: Fixing failed code based on errors and critiques

Sources:
- [oscopilot/modules/executor/friday_executor.py:12-553]()

### Code Generation and Execution Flow

```mermaid
sequenceDiagram
    participant Agent as "FridayAgent"
    participant Executor as "FridayExecutor"
    participant LLM as "Language Model"
    participant Env as "Environment"
    
    Agent->>Executor: generate_tool(task_name, description, tool_type, ...)
    activate Executor
    Executor->>LLM: Send generate prompt
    LLM-->>Executor: Response with code and invocation
    Executor->>Executor: extract_code(), extract_information()
    Executor-->>Agent: code, invoke
    deactivate Executor
    
    Agent->>Executor: execute_tool(code, invoke, node_type)
    activate Executor
    Executor->>Env: step(node_type, code)
    Env-->>Executor: execution state
    Executor-->>Agent: execution state
    deactivate Executor
    
    Agent->>Executor: judge_tool(code, description, state, next_action)
    activate Executor
    Executor->>LLM: Send judge prompt
    LLM-->>Executor: Response with judgment JSON
    Executor->>Executor: extract_json_from_string()
    Executor-->>Agent: reasoning, status, score
    deactivate Executor
    
    alt status = "Amend"
        Agent->>Executor: repair_tool(code, description, tool_type, state, critique, ...)
        activate Executor
        Executor->>LLM: Send repair prompt
        LLM-->>Executor: Response with amended code
        Executor->>Executor: extract_python_code(), extract_information()
        Executor-->>Agent: new_code, invoke
        deactivate Executor
    end
```

This flow illustrates how the executor generates code, executes it, judges the results, and repairs the code if necessary.

Sources:
- [oscopilot/modules/executor/friday_executor.py:32-83]() - Code generation
- [oscopilot/modules/executor/friday_executor.py:84-130]() - Code execution
- [oscopilot/modules/executor/friday_executor.py:132-177]() - Result judgment
- [oscopilot/modules/executor/friday_executor.py:179-231]() - Code repair

## Environment System

The Environment System provides abstractions for executing code in different languages.

```mermaid
graph TD
    subgraph "Environment System"
        BaseModule["BaseModule"] -->|"Initializes"| Env["Env Class"]
        
        Env -->|"Executes"| Languages["Language Environments"]
        Languages -->|"Includes"| PythonEnv["Python/Jupyter Environment"]
        Languages -->|"Includes"| ShellEnv["Shell Environment"]
        Languages -->|"Includes"| AppleScriptEnv["AppleScript Environment"]
        
        Executor["FridayExecutor"] -->|"Uses"| Env
        Executor -->|"step(node_type, code)"| Step["Environment.step()"]
        
        Step -->|"Returns"| State["Execution State"]
        State -->|"Contains"| Result["result"]
        State -->|"Contains"| Error["error"]
        State -->|"Contains"| PWD["pwd (working directory)"]
        State -->|"Contains"| LS["ls (directory listing)"]
    end
```

The environment system enables the executor to run code in different languages (Python, Shell, AppleScript) and retrieve execution results in a consistent format.

Sources:
- [oscopilot/modules/base_module.py:24-26]()
- [oscopilot/modules/executor/friday_executor.py:84-130]()

## Connections Between System Components

This diagram illustrates how the different components in the OS-Copilot system connect and interact:

```mermaid
graph TD
    subgraph "OS-Copilot System Architecture"
        User["User"] -->|"Task"| FridayAgent["FridayAgent<br>(friday_agent.py)"]
        
        FridayAgent -->|"Uses"| Planner["FridayPlanner"]
        FridayAgent -->|"Uses"| Retriever["FridayRetriever"]
        FridayAgent -->|"Uses"| Executor["FridayExecutor<br>(friday_executor.py)"]
        
        Planner -->|"Uses"| LLM1["LLM<br>(llms.py)"]
        Retriever -->|"Uses"| LLM2["LLM<br>(llms.py)"]
        Executor -->|"Uses"| LLM3["LLM<br>(llms.py)"]
        
        Retriever -->|"Uses"| ToolManager["ToolManager<br>(tool_manager.py)"]
        Executor -->|"Uses"| ToolManager
        Executor -->|"Uses"| Env["Environment<br>(Env)"]
        
        Planner -->|"Uses"| PlanningPrompts["Planning Prompts<br>(friday_pt.py)"]
        Retriever -->|"Uses"| RetrievePrompts["Retrieve Prompts<br>(friday_pt.py)"]
        Executor -->|"Uses"| ExecutePrompts["Execute Prompts<br>(friday_pt.py)"]
        
        Config["Config<br>(config.py)"] -->|"Configures"| FridayAgent
        Config -->|"Configures"| Env
        Config -->|"Configures"| LLM1
        Config -->|"Configures"| LLM2
        Config -->|"Configures"| LLM3
        Config -->|"Configures"| ToolManager
    end
```

This diagram shows the relationships between the key code entities in the OS-Copilot system, highlighting how they interact to process tasks and generate results.

Sources:
- [oscopilot/agents/friday_agent.py:10-44]()
- [oscopilot/utils/config.py:11-138]()
- [oscopilot/prompts/friday_pt.py:1-560]()

## Additional Resources

For more detailed information on specific components, refer to the following pages:

- [LLM Integration](#4.1) - Detailed documentation of LLM integration mechanisms
- [Prompt Templates](#4.2) - Comprehensive guide to the prompt templates used throughout the system
- [Schema Definitions](#4.3) - Documentation of key data structures and schemas

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env_template](.env_template)
- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [examples/LLAMA3/Readme.md](examples/LLAMA3/Readme.md)
- [examples/LLAMA3/test_llama3.py](examples/LLAMA3/test_llama3.py)
- [oscopilot/modules/base_module.py](oscopilot/modules/base_module.py)
- [oscopilot/tool_repository/manager/tool_manager.py](oscopilot/tool_repository/manager/tool_manager.py)
- [oscopilot/utils/llms.py](oscopilot/utils/llms.py)
- [oscopilot/utils/schema.py](oscopilot/utils/schema.py)
- [oscopilot/utils/test_new_llms.py](oscopilot/utils/test_new_llms.py)
- [quick_start.py](quick_start.py)

</details>



This page documents how OS-Copilot integrates with various Large Language Models (LLMs) and provides a technical reference for developers working with the LLM subsystem. The document covers both cloud-based LLMs (OpenAI) and locally-hosted models (OLLAMA), as well as the embedding systems used for semantic tool retrieval.

For information about prompt templates used with these LLMs, see [Prompt Templates](#4.2).

## System Architecture

OS-Copilot implements a flexible LLM integration architecture that allows the system to work with different LLM providers. The current implementation supports OpenAI's models and locally hosted models via OLLAMA, with a design that can be extended to support additional providers.

```mermaid
graph TD
    subgraph "LLM Integration System"
        EnvConfig["Environment Configuration<br>.env file"]
        BaseModule["BaseModule"]
        
        subgraph "LLM Implementations"
            OpenAIClass["OpenAI Class"]
            OLLAMAClass["OLLAMA Class"]
        end
        
        subgraph "External Services"
            OpenAIAPI["OpenAI API"]
            LocalServer["OLLAMA Local Server"]
        end
        
        subgraph "Embedding System"
            OpenAIEmbed["OpenAIEmbeddings"]
            OLLAMAEmbed["OllamaEmbeddings"]
            VectorDB["Chroma Vector Database"]
        end
    end
    
    EnvConfig -->|"MODEL_TYPE=OpenAI"| OpenAIClass
    EnvConfig -->|"MODEL_TYPE=OLLAMA"| OLLAMAClass
    EnvConfig -->|"EMBED_MODEL_TYPE"| OpenAIEmbed
    EnvConfig -->|"EMBED_MODEL_TYPE"| OLLAMAEmbed
    
    BaseModule -->|"if MODEL_TYPE=='OpenAI'"| OpenAIClass
    BaseModule -->|"if MODEL_TYPE=='OLLAMA'"| OLLAMAClass
    
    OpenAIClass --> OpenAIAPI
    OLLAMAClass --> LocalServer
    
    OpenAIEmbed --> VectorDB
    OLLAMAEmbed --> VectorDB
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [oscopilot/utils/llms.py:1-153](), [oscopilot/modules/base_module.py:1-111](), [.env_template:1-22]()

## LLM Provider Implementations

The system includes two main LLM provider implementations, located in `oscopilot/utils/llms.py`:

### OpenAI Integration

The `OpenAI` class handles communication with OpenAI's API service:

```mermaid
classDiagram
    class OpenAI {
        +model_name: str
        +__init__()
        +chat(messages, temperature, prefix): str
    }
    
    OpenAI --> "OpenAI API" : Uses
```

This class provides a simplified interface for sending chat completion requests to OpenAI's API. It uses the model specified in the environment configuration and returns the content of the first message in the API response.

Sources: [oscopilot/utils/llms.py:20-71]()

### OLLAMA Integration

The `OLLAMA` class facilitates communication with locally hosted models via OLLAMA:

```mermaid
classDiagram
    class OLLAMA {
        +model_name: str
        +llama_serve: str
        +__init__()
        +chat(messages, temperature): str
    }
    
    OLLAMA --> "Local Model Server" : Communicates with
```

This class sends chat completion requests to the OLLAMA server running locally. It constructs appropriate JSON payloads and processes the responses, returning the generated content.

Sources: [oscopilot/utils/llms.py:73-134](), [examples/LLAMA3/test_llama3.py:1-76]()

## Configuration System

OS-Copilot uses environment variables to configure LLM integration. These are typically set in a `.env` file based on the template provided in `.env_template`:

| Environment Variable | Purpose | Example |
|---------------------|---------|---------|
| `MODEL_NAME` | Specifies the model to use | `"gpt-3.5-turbo-0125"` or `"llama3"` |
| `MODEL_TYPE` | Specifies the LLM provider | `"OpenAI"` or `"OLLAMA"` |
| `OPENAI_API_KEY` | API key for OpenAI | `"sk-..."` |
| `OPENAI_ORGANIZATION` | Organization ID for OpenAI | `"org-..."` |
| `OPENAI_BASE_URL` | Optional custom base URL | `"https://api.openai.com"` |
| `MODEL_SERVER` | URL for local model server | `"http://localhost:11434"` |
| `EMBED_MODEL_TYPE` | Provider for embeddings | `"OpenAI"` or `"OLLAMA"` |
| `EMBED_MODEL_NAME` | Model for embeddings | `"text-embedding-ada-002"` or `"nomic-embed-text"` |

Sources: [.env_template:1-22]()

## LLM Integration in Core Components

### BaseModule Integration

The `BaseModule` class serves as a foundation for many components in the system and handles LLM initialization:

```mermaid
flowchart TD
    subgraph "BaseModule Initialization"
        EnvVars["Environment Variables"]
        ModelType{{"MODEL_TYPE"}}
        InitLLM["Initialize LLM"]
        OpenAILLM["OpenAI LLM"]
        OLLAMALLM["OLLAMA LLM"]
    end
    
    EnvVars --> ModelType
    ModelType -->|"OpenAI"| OpenAILLM
    ModelType -->|"OLLAMA"| OLLAMALLM
    OpenAILLM --> InitLLM
    OLLAMALLM --> InitLLM
```

In the `__init__` method, `BaseModule` checks the `MODEL_TYPE` environment variable and initializes either an `OpenAI` or `OLLAMA` instance accordingly. All modules that inherit from `BaseModule` gain access to LLM capabilities through the `self.llm` attribute.

Sources: [oscopilot/modules/base_module.py:14-26]()

### Tool Manager and Embedding System

The `ToolManager` class uses embeddings to provide semantic search capabilities for tools. It supports both OpenAI and OLLAMA embeddings based on the environment configuration:

```mermaid
flowchart LR
    subgraph "ToolManager Embedding System"
        TM["ToolManager"]
        EmbedType{{"EMBED_MODEL_TYPE"}}
        OpenAIEmbed["OpenAIEmbeddings"]
        OLLAMAEmbed["OllamaEmbeddings"]
        ChromaDB["Chroma Vector Database"]
        SimilaritySearch["similarity_search_with_score()"]
    end
    
    TM --> EmbedType
    EmbedType -->|"OpenAI"| OpenAIEmbed
    EmbedType -->|"OLLAMA"| OLLAMAEmbed
    OpenAIEmbed --> ChromaDB
    OLLAMAEmbed --> ChromaDB
    ChromaDB --> SimilaritySearch
    SimilaritySearch --> TM
```

The embedding function is initialized in the `ToolManager.__init__` method based on the `EMBED_MODEL_TYPE` environment variable. This embedding function is then used with the Chroma vector database to enable semantic search for tool retrieval.

Sources: [oscopilot/tool_repository/manager/tool_manager.py:51-84](), [oscopilot/tool_repository/manager/tool_manager.py:226-258]()

## LLM Request-Response Flow

The following diagram illustrates the typical flow of a request from the system to an LLM and back:

```mermaid
sequenceDiagram
    participant System as "OS-Copilot Component"
    participant BaseModule as "BaseModule"
    participant LLMClass as "OpenAI/OLLAMA Class"
    participant API as "LLM Service"
    
    System->>BaseModule: Inherit BaseModule
    BaseModule->>LLMClass: Initialize based on MODEL_TYPE
    System->>LLMClass: llm.chat(messages, temperature)
    LLMClass->>API: Send request with messages
    API->>LLMClass: Return response
    LLMClass->>System: Return generated content
```

Sources: [oscopilot/utils/llms.py:44-70](), [oscopilot/utils/llms.py:99-133]()

## Setting Up Different LLM Providers

### Using OpenAI

To use OpenAI's models, configure your `.env` file as follows:

```
MODEL_NAME="gpt-3.5-turbo-0125"
MODEL_TYPE="OpenAI"
OPENAI_API_KEY="your-api-key"
OPENAI_ORGANIZATION="your-organization-id"
```

The system will automatically use OpenAI for both LLM interactions and embeddings.

Sources: [.env_template:1-6]()

### Using Local Models with OLLAMA

To use locally hosted models via OLLAMA:

1. Install OLLAMA:
   ```
   curl -fsSL https://ollama.com/install.sh | sh
   ```

2. Start OLLAMA server:
   ```
   ollama serve
   ```

3. Pull the desired model:
   ```
   ollama pull llama3
   ```

4. Configure your `.env` file:
   ```
   MODEL_NAME="llama3"
   MODEL_TYPE="OLLAMA"
   MODEL_SERVER="http://localhost:11434"
   EMBED_MODEL_TYPE="OLLAMA"
   EMBED_MODEL_NAME="nomic-embed-text"
   ```

5. If you encounter connection issues, try:
   ```
   export NO_PROXY=localhost,127.0.0.1
   ```

Sources: [examples/LLAMA3/Readme.md:1-53](), [.env_template:11-21]()

## Testing LLM Integration

The repository includes tools for testing LLM integrations:

1. For OLLAMA models:
   ```
   python examples/LLAMA3/test_llama3.py
   ```

2. For quick start with configured LLM:
   ```
   python quick_start.py
   ```

You can also use the test utilities in `oscopilot/utils/test_new_llms.py` for more advanced testing and experimentation.

Sources: [examples/LLAMA3/Readme.md:26-53](), [quick_start.py:1-12](), [oscopilot/utils/test_new_llms.py:1-772]()

## LLM Integration in Functional Components

The LLM integration permeates throughout the OS-Copilot system, serving various functions:

1. **Planning**: LLMs decompose complex tasks into subtasks
2. **Tool Generation**: LLMs generate code for new tools based on descriptions
3. **Tool Selection**: Embeddings help select appropriate tools for tasks
4. **Code Execution**: LLMs help interpret execution results and repair failed code
5. **Self-Learning**: LLMs help design learning curricula and generate new tools

```mermaid
graph TD
    FridayAgent["FridayAgent"] --> BaseModule["BaseModule"]
    BaseModule --> LLM["LLM Interface"]
    
    subgraph "LLM Usage Areas"
        Planning["Planning System"]
        ToolGen["Tool Generation"]
        ToolSelect["Tool Selection"]
        CodeExec["Code Execution"]
        SelfLearn["Self-Learning"]
    end
    
    LLM --> Planning
    LLM --> ToolGen
    LLM --> ToolSelect
    LLM --> CodeExec
    LLM --> SelfLearn
```

Sources: [oscopilot/modules/base_module.py:14-26](), [quick_start.py:1-12]()

## Error Handling and Troubleshooting

Common issues with LLM integration include:

1. **API Connection Errors**: 
   - Check internet connection
   - Verify API keys in `.env` file
   - For OLLAMA, ensure the local server is running

2. **Local Model Issues**:
   - Ensure OLLAMA is installed and running
   - Verify model has been pulled (`ollama list`)
   - Try exporting `NO_PROXY=localhost,127.0.0.1`

3. **Embedding Errors**:
   - Ensure `EMBED_MODEL_TYPE` and `EMBED_MODEL_NAME` are correctly set
   - For OLLAMA embeddings, verify the embedding model is available

Sources: [examples/LLAMA3/Readme.md:44-47](), [oscopilot/utils/llms.py:131-133]()

## Summary

OS-Copilot's LLM integration provides a flexible framework for working with different LLM providers. The system primarily supports OpenAI for cloud-based models and OLLAMA for locally hosted models, with the ability to extend to other providers. The integration is configured through environment variables and is used throughout the system for various functions, including planning, tool generation, tool selection, code execution, and self-learning.

---

# Page: Prompt Templates

# Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oscopilot/agents/friday_agent.py](oscopilot/agents/friday_agent.py)
- [oscopilot/modules/executor/friday_executor.py](oscopilot/modules/executor/friday_executor.py)
- [oscopilot/prompts/friday_pt.py](oscopilot/prompts/friday_pt.py)
- [oscopilot/tool_repository/__init__.py](oscopilot/tool_repository/__init__.py)
- [oscopilot/utils/config.py](oscopilot/utils/config.py)

</details>



The OS-Copilot framework utilizes a comprehensive system of prompt templates to guide its AI agents across various operational scenarios. These templates are carefully crafted instructions that direct the AI in performing tasks ranging from code generation and amendment to task decomposition, planning, error analysis, and tool usage. This page details the organization, structure, and usage of these prompt templates within the framework.

For information about the actual LLM integration mechanisms used to process these prompts, see [LLM Integration](#4.1).

## Organization of Prompt Templates

Prompt templates in OS-Copilot are centralized in a dictionary called `prompt` defined in the `friday_pt.py` module. This dictionary serves as a repository for all prompts used throughout the system, organized into five main functional categories:

```mermaid
graph TD
    PromptDict["prompt Dictionary"] --> ExecutePrompt["execute_prompt"]
    PromptDict --> PlanningPrompt["planning_prompt"]
    PromptDict --> RetrievePrompt["retrieve_prompt"]
    PromptDict --> SelfLearningPrompt["self_learning_prompt"]
    PromptDict --> TextExtractPrompt["text_extract_prompt"]
    
    ExecutePrompt --> E1["_SYSTEM_PYTHON_SKILL_AND_INVOKE_GENERATE_PROMPT"]
    ExecutePrompt --> E2["_USER_PYTHON_SKILL_AND_INVOKE_GENERATE_PROMPT"]
    ExecutePrompt --> E3["_SYSTEM_SHELL_APPLESCRIPT_GENERATE_PROMPT"]
    ExecutePrompt --> E4["_SYSTEM_TASK_JUDGE_PROMPT"]
    ExecutePrompt --> E5["...other execute prompts"]
    
    PlanningPrompt --> P1["_SYSTEM_TASK_DECOMPOSE_PROMPT"]
    PlanningPrompt --> P2["_USER_TASK_DECOMPOSE_PROMPT"]
    PlanningPrompt --> P3["_SYSTEM_TASK_REPLAN_PROMPT"]
    PlanningPrompt --> P4["...other planning prompts"]
    
    RetrievePrompt --> R1["...retrieve prompts"]
    SelfLearningPrompt --> S1["...self-learning prompts"]
    TextExtractPrompt --> T1["...text extract prompts"]
```

Sources: [oscopilot/prompts/friday_pt.py:1-26](), [oscopilot/prompts/friday_pt.py:27-26]()

## Prompt Categories

### Execute Prompts (`execute_prompt`)

Execute prompts guide the AI in code generation, invocation, amendment, and error judgment for various programming languages:

| Prompt Key | Purpose |
|------------|---------|
| `_SYSTEM_PYTHON_SKILL_AND_INVOKE_GENERATE_PROMPT` | Guides AI in generating Python functions with proper documentation and invocation |
| `_USER_PYTHON_SKILL_AND_INVOKE_GENERATE_PROMPT` | Provides contextual information for Python function generation |
| `_SYSTEM_SHELL_APPLESCRIPT_GENERATE_PROMPT` | Instructs AI on generating shell or AppleScript code |
| `_SYSTEM_PYTHON_SKILL_AMEND_AND_INVOKE_PROMPT` | Helps AI diagnose and fix issues in Python code |
| `_SYSTEM_TASK_JUDGE_PROMPT` | Assists AI in evaluating code against task requirements |

Sources: [oscopilot/prompts/friday_pt.py:28-311]()

### Planning Prompts (`planning_prompt`)

Planning prompts focus on task decomposition, planning, and replanning:

| Prompt Key | Purpose |
|------------|---------|
| `_SYSTEM_TASK_DECOMPOSE_PROMPT` | Guides AI in breaking down a task into a directed acyclic graph of subtasks |
| `_USER_TASK_DECOMPOSE_PROMPT` | Provides context about the system, task, tools, and environment |
| `_SYSTEM_TASK_REPLAN_PROMPT` | Helps AI design new tasks based on execution issues |

Sources: [oscopilot/prompts/friday_pt.py:312-419]()

### Other Categories

- **Retrieve Prompts**: Guide information retrieval and code snippet filtering
- **Self-Learning Prompts**: Support educational course design based on software parameters
- **Text Extract Prompts**: Assist in extracting specific information from text data

Sources: [oscopilot/prompts/friday_pt.py:1-26]()

## Integration with System Components

The prompt templates interface with various system components through initialization and method calls:

```mermaid
graph TD
    subgraph "FridayAgent"
        Agent["FridayAgent"]
        Agent --> Planner["self.planner"]
        Agent --> Retriever["self.retriever"]
        Agent --> Executor["self.executor"]
    end
    
    subgraph "Prompts Module"
        PromptModule["oscopilot.prompts.friday_pt"]
        PromptDict["prompt Dictionary"]
        PromptModule --> PromptDict
        PromptDict --> ExecutePrompt["execute_prompt"]
        PromptDict --> PlanningPrompt["planning_prompt"]
        PromptDict --> RetrievePrompt["retrieve_prompt"]
    end
    
    Agent -. "initializes with" .-> PromptDict
    Planner -. "uses" .-> PlanningPrompt
    Retriever -. "uses" .-> RetrievePrompt
    Executor -. "uses" .-> ExecutePrompt
    
    subgraph "Execution Methods"
        GenerateTool["generate_tool()"]
        JudgeTool["judge_tool()"]
        RepairTool["repair_tool()"]
        QuestionAnswerTool["question_and_answer_tool()"]
    end
    
    Executor --> GenerateTool
    Executor --> JudgeTool
    Executor --> RepairTool
    Executor --> QuestionAnswerTool
    
    ExecutePrompt -. "provides templates for" .-> GenerateTool
    ExecutePrompt -. "provides templates for" .-> JudgeTool
    ExecutePrompt -. "provides templates for" .-> RepairTool
    ExecutePrompt -. "provides templates for" .-> QuestionAnswerTool
    
    LLM["Language Learning Model"]
    GenerateTool --> LLM
    JudgeTool --> LLM
    RepairTool --> LLM
    QuestionAnswerTool --> LLM
```

Sources: [oscopilot/agents/friday_agent.py:34-36](), [oscopilot/modules/executor/friday_executor.py:22-31]()

## Prompt Format and Structure

### System Prompts

System prompts define the AI's role, task, output format, and behavioral guidance. For example:

```
_SYSTEM_PYTHON_SKILL_AND_INVOKE_GENERATE_PROMPT: 
You are a world-class programmer that can complete any task by executing code, 
your goal is to generate the function code that accomplishes the task, along 
with the function call.

Output Format:
```python
def python_function():
    # function code
```
<invoke>python_function(arg1, arg2, ...)</invoke>

The python function you write should follow the following criteria:
1. Function name should be the same as the 'Task Name' provided by the user.
...
```

Sources: [oscopilot/prompts/friday_pt.py:66-94]()

### User Prompts

User prompts contain context information with placeholders that are dynamically filled at runtime:

```
_USER_PYTHON_SKILL_AND_INVOKE_GENERATE_PROMPT:
User's information is as follows:
System Version: {system_version}
System language: simplified chinese
Working Directory: {working_dir}
Task Name: {task_name}
Task Description: {task_description}     
Information of Prerequisite Tasks: {pre_tasks_info}   
Relevant Code: {relevant_code}
...
```

Sources: [oscopilot/prompts/friday_pt.py:95-110]()

## Prompt Processing Flow

The process of using prompts follows a consistent pattern across the system:

```mermaid
sequenceDiagram
    participant "FridayAgent" as Agent
    participant "FridayExecutor" as Executor
    participant "prompt Dictionary" as PromptDict
    participant "send_chat_prompts()" as SendChat
    participant "LLM" as LLM
    participant "Environment" as Env

    Agent->>Executor: executing(tool_name, task)
    
    Note over Executor: Select appropriate prompts
    Executor->>PromptDict: retrieve prompt['execute_prompt'][SYSTEM_KEY]
    PromptDict-->>Executor: return system prompt template
    
    Executor->>PromptDict: retrieve prompt['execute_prompt'][USER_KEY]
    PromptDict-->>Executor: return user prompt template
    
    Note over Executor: Format user prompt
    Executor->>Executor: format user_prompt with context variables
    
    Executor->>SendChat: send_chat_prompts(sys_prompt, user_prompt, llm)
    SendChat->>LLM: API call with formatted prompts
    LLM-->>SendChat: LLM response (e.g., generated code)
    SendChat-->>Executor: return response
    
    Note over Executor: Extract results
    Executor->>Executor: extract_code(response)
    Executor->>Executor: extract_information(response)
    
    Executor->>Env: execute_tool(code, invoke, node_type)
    Env-->>Executor: execution state
    Executor-->>Agent: return execution state
```

Sources: [oscopilot/modules/executor/friday_executor.py:54-82](), [oscopilot/agents/friday_agent.py:153-210]()

## Using Prompt Templates

### Initialization

Modules are initialized with appropriate prompt categories:

```python
self.planner = planner(prompt['planning_prompt'])
self.retriever = retriever(prompt['retrieve_prompt'], tool_manager)
self.executor = executor(prompt['execute_prompt'], tool_manager, config.max_repair_iterations)
```

Sources: [oscopilot/agents/friday_agent.py:34-36]()

### Selecting and Formatting Prompts

Specific prompts are selected and formatted with context-specific information:

```python
sys_prompt = self.prompt['_SYSTEM_PYTHON_SKILL_AND_INVOKE_GENERATE_PROMPT']
user_prompt = self.prompt['_USER_PYTHON_SKILL_AND_INVOKE_GENERATE_PROMPT'].format(
    system_version=self.system_version,
    task_description=task_description,
    working_dir=self.environment.working_dir,
    task_name=task_name,
    pre_tasks_info=pre_tasks_info,
    relevant_code=relevant_code
)
```

Sources: [oscopilot/modules/executor/friday_executor.py:54-74]()

### Sending Prompts and Processing Responses

Prompts are sent to the LLM and responses are processed:

```python
create_msg = send_chat_prompts(sys_prompt, user_prompt, self.llm)
code = self.extract_code(create_msg, tool_type)
if tool_type == 'Python':
    invoke = self.extract_information(create_msg, begin_str='<invoke>', end_str='</invoke>')[0]
```

Sources: [oscopilot/modules/executor/friday_executor.py:76-82]()

## Common Placeholders in User Prompts

| Placeholder | Description | Example Context |
|-------------|-------------|----------------|
| `{system_version}` | Operating system version | "macOS 11.5.2" |
| `{working_dir}` | Base working directory path | "/Users/username/working_dir" |
| `{current_working_dir}` | Current task directory | "/Users/username/working_dir/project" |
| `{task_name}` | Name of the task to be executed | "extract_text_from_file" |
| `{task_description}` | Detailed description of the task | "Read text from file.txt and extract all URLs" |
| `{pre_tasks_info}` | Information from prerequisite tasks | Dictionary of task results |
| `{code_output}` | Output from code execution | "Text successfully extracted from file" |
| `{code_error}` | Error messages from execution | "FileNotFoundError: No such file..." |
| `{files_and_folders}` | Directory contents | List of files and folders |
| `{relevant_code}` | Related code snippets | Dictionary of code examples |

Sources: [oscopilot/prompts/friday_pt.py:95-110](), [oscopilot/prompts/friday_pt.py:186-205]()

## Example: Task Decomposition Prompt Flow

A practical example of prompt usage in task decomposition:

```mermaid
graph TD
    Task["User Task"] --> FridayAgent["FridayAgent.planning()"]
    FridayAgent --> FridayPlanner["FridayPlanner.decompose_task()"]
    
    subgraph "Prompt Templates"
        SystemDecomposePrompt["_SYSTEM_TASK_DECOMPOSE_PROMPT"]
        UserDecomposePrompt["_USER_TASK_DECOMPOSE_PROMPT"]
    end
    
    FridayPlanner --> SystemDecomposePrompt
    FridayPlanner --> UserDecomposePrompt
    
    UserDecomposePrompt -- "Format with" --> TaskContext["Task Context:
    - system_version
    - task
    - tool_list
    - api_list
    - working_dir
    - files_and_folders"]
    
    SystemDecomposePrompt --> LLM["LLM Call"]
    UserDecomposePrompt --> LLM
    
    LLM -- "Returns JSON" --> SubtaskList["Subtasks List:
    {
        'subtask_name': {
            'description': '...',
            'dependencies': [...],
            'type': 'Python|Shell|...'
        },
        ...
    }"]
    
    SubtaskList --> FridayAgent
```

Sources: [oscopilot/prompts/friday_pt.py:314-368](), [oscopilot/agents/friday_agent.py:129-151]()

## Adding and Modifying Prompt Templates

To add or modify prompt templates, edit the `prompt` dictionary in [oscopilot/prompts/friday_pt.py](), following these guidelines:

1. Maintain the existing structure with main categories
2. Use clear naming conventions (e.g., `_SYSTEM_` prefix for system prompts)
3. Include detailed instructions and output format requirements
4. Document any placeholders used in the prompt
5. Consider adding docstrings explaining the prompt's purpose and usage

Sources: [oscopilot/prompts/friday_pt.py:1-26](), [oscopilot/prompts/friday_pt.py:27-589]()

By using this comprehensive system of prompt templates, OS-Copilot effectively bridges the gap between natural language task descriptions and executable code generation, providing consistent guidance to the AI agents across all operational scenarios.

---

# Page: Schema Definitions

# Schema Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [oscopilot/agents/friday_agent.py](oscopilot/agents/friday_agent.py)
- [oscopilot/modules/executor/friday_executor.py](oscopilot/modules/executor/friday_executor.py)
- [oscopilot/prompts/friday_pt.py](oscopilot/prompts/friday_pt.py)
- [oscopilot/tool_repository/__init__.py](oscopilot/tool_repository/__init__.py)
- [oscopilot/utils/config.py](oscopilot/utils/config.py)
- [oscopilot/utils/schema.py](oscopilot/utils/schema.py)
- [oscopilot/utils/test_new_llms.py](oscopilot/utils/test_new_llms.py)
- [quick_start.py](quick_start.py)

</details>



This page documents the key data structures and schemas used throughout the OS-Copilot system. These schemas provide the foundation for data representation, state management, configuration, and communication between different components of the framework. Understanding these schemas is essential for developers who want to extend or modify the OS-Copilot system.

For information about prompt templates that leverage these schemas, see [Prompt Templates](#4.2). For details on how the LLM integrates with these schemas, see [LLM Integration](#4.1).

## Core Schema Overview

The OS-Copilot system relies on several key schema types to maintain state, manage configurations, and facilitate execution:

```mermaid
classDiagram
    class "ExecutionState" {
        +EnvState state
        +str node_type
        +str description
        +str code
        +str result
        +str relevant_code
        +get_all_state()
    }
    
    class "EnvState" {
        +List[str] command
        +str result
        +str error
        +str pwd
        +str ls
        +__str__()
    }
    
    class "JudgementResult" {
        +str status
        +str critique
        +int score
    }
    
    class "RepairingResult" {
        +str status
        +str code
        +str critique
        +str score
        +str result
    }
    
    class "InnerMonologue" {
        +str reasoning
        +str error_type
        +str critique
        +bool isRePlan
        +bool isTaskCompleted
        +str result
    }
    
    class "TaskStatusCode" {
        +START = 1
        +FAILED = 6
        +COMPLETED = 7
    }
    
    class "Config" {
        -dict parameters
        +initialize()
        +get_parameter()
    }
    
    ExecutionState -- EnvState
    FridayAgent -- InnerMonologue
    FridayAgent -- TaskStatusCode
    FridayAgent -- ExecutionState
    FridayAgent -- JudgementResult
    FridayAgent -- RepairingResult
    FridayAgent -- Config
```

Sources: [oscopilot/utils/schema.py:7-80](), [oscopilot/utils/config.py:11-44](), [oscopilot/agents/friday_agent.py:7-41]()

## Execution State Schemas

The execution state schemas represent the core data structures used to track the state of task execution, environment status, and evaluation results.

### ExecutionState

`ExecutionState` is the primary class for storing the complete state of a tool execution, including input code, output results, and relevant context.

```mermaid
flowchart TD
    A["FridayAgent.executing()"] --> B["ExecutionState"]
    B --> C{{"get_all_state()"}}
    C --> D["State Components"]
    D --> E["EnvState: state"]
    D --> F["String: node_type"]
    D --> G["String: description"]
    D --> H["String: code"]
    D --> I["String: result"]
    D --> J["String: relevant_code"]
    
    B --> K["FridayAgent.self_refining()"]
```

Sources: [oscopilot/utils/schema.py:62-76](), [oscopilot/agents/friday_agent.py:153-210]()

### EnvState

`EnvState` represents the state of an execution environment after a command has been executed. It captures command results, errors, current working directory, and directory contents.

```mermaid
flowchart TD
    A["FridayExecutor.execute_tool()"] --> B["Environment.step()"]
    B --> C["EnvState"]
    C --> D["String: result"]
    C --> E["String: error"]
    C --> F["String: pwd"]
    C --> G["String: ls"]
```

Sources: [oscopilot/utils/schema.py:45-59](), [oscopilot/modules/executor/friday_executor.py:84-129]()

### RepairingResult and JudgementResult

These schemas store the results of tool evaluation and repair processes:

| Schema | Purpose | Key Attributes |
|--------|---------|----------------|
| `JudgementResult` | Stores the evaluation of a tool's execution | `status` (Complete/Amend/Replan), `critique`, `score` |
| `RepairingResult` | Stores the result of attempting to repair a tool | `status`, `code`, `critique`, `score`, `result` |

Sources: [oscopilot/utils/schema.py:8-28](), [oscopilot/agents/friday_agent.py:212-317]()

### InnerMonologue and TaskStatusCode

`InnerMonologue` represents the agent's internal reasoning process during execution, while `TaskStatusCode` is an enumeration of task execution states.

```mermaid
flowchart TD
    A["FridayAgent"] --> B["InnerMonologue"]
    B --> C["reasoning"]
    B --> D["error_type"]
    B --> E["critique"]
    B --> F["isRePlan"]
    B --> G["isTaskCompleted"]
    B --> H["result"]
    
    A --> I["TaskStatusCode"]
    I --> J["START = 1"]
    I --> K["FAILED = 6"]
    I --> L["COMPLETED = 7"]
```

Sources: [oscopilot/utils/schema.py:32-80](), [oscopilot/agents/friday_agent.py:38-40]()

## Configuration Schema

The OS-Copilot system uses a singleton `Config` class to manage configuration parameters across the application.

```mermaid
flowchart TD
    A["setup_config()"] --> B["Config.initialize()"]
    B --> C["Config._instance"]
    C --> D["parameters dictionary"]
    
    E["FridayAgent"] --> F["Config.get_parameter()"]
    F --> D
    
    G["Command Line Arguments"] --> A
    H["Environment Variables"] --> A
```

Sources: [oscopilot/utils/config.py:11-126](), [quick_start.py:1-11]()

The `Config` class is initialized with command-line arguments and provides a centralized way to access configuration parameters throughout the application. Key parameters include:

| Parameter | Type | Description |
|-----------|------|-------------|
| `generated_tool_repo_path` | str | Path to the generated tool repository |
| `working_dir` | str | Working directory path |
| `max_repair_iterations` | int | Maximum number of repair attempts |
| `score` | int | Minimum score threshold for storing tools |

Sources: [oscopilot/utils/config.py:47-104]()

## Prompt Schema

The OS-Copilot system uses a structured dictionary-based schema for organizing and accessing prompt templates.

```mermaid
flowchart TD
    A["oscopilot/prompts/friday_pt.py"] --> B["prompt dictionary"]
    B --> C["execute_prompt"]
    B --> D["planning_prompt"]
    B --> E["retrieve_prompt"]
    B --> F["self_learning_prompt"]
    B --> G["text_extract_prompt"]
    
    C --> C1["_SYSTEM_PYTHON_SKILL_AND_INVOKE_GENERATE_PROMPT"]
    C --> C2["_USER_PYTHON_SKILL_AND_INVOKE_GENERATE_PROMPT"]
    C --> C3["_SYSTEM_TASK_JUDGE_PROMPT"]
    C --> C4["...Other execute prompts"]
    
    D --> D1["_SYSTEM_TASK_DECOMPOSE_PROMPT"]
    D --> D2["_USER_TASK_DECOMPOSE_PROMPT"]
    D --> D3["...Other planning prompts"]
    
    H["FridayAgent"] --> I["planner(prompt['planning_prompt'])"]
    H --> J["retriever(prompt['retrieve_prompt'])"]
    H --> K["executor(prompt['execute_prompt'])"]
```

Sources: [oscopilot/prompts/friday_pt.py:1-26](), [oscopilot/agents/friday_agent.py:34-36]()

The prompt schema is organized into several categories:

1. **execute_prompt**: Templates for code generation, invocation, amendment, and error judgment
2. **planning_prompt**: Templates for task planning, decomposition, and re-planning
3. **retrieve_prompt**: Templates for information retrieval and filtering
4. **self_learning_prompt**: Templates for educational course design
5. **text_extract_prompt**: Templates for extracting information from text

Each category contains system prompts (instructions for the AI) and user prompts (templates with placeholders for dynamic information).

Sources: [oscopilot/prompts/friday_pt.py:27-587]()

## Tool Information Schema

The Tool Information Schema defines the structure for storing and managing tools in the OS-Copilot system.

```mermaid
flowchart TD
    A["FridayExecutor.store_tool()"] --> B["Tool Information Schema"]
    B --> C["task_name: String"]
    B --> D["code: String"]
    B --> E["description: String"]
    
    B --> F["ToolManager.add_new_tool()"]
    F --> G["Vector Database"]
    F --> H["JSON Files"]
```

Sources: [oscopilot/modules/executor/friday_executor.py:273-489]()

When a tool is saved, the following information is extracted and stored:

1. **task_name**: The name of the tool/task
2. **code**: The executable Python code for the tool
3. **description**: A description of what the tool does, extracted from code documentation

Sources: [oscopilot/modules/executor/friday_executor.py:468-489]()

## Schema Relationships in System Execution Flow

The following diagram illustrates how these schemas interact during system execution:

```mermaid
sequenceDiagram
    participant User
    participant FridayAgent
    participant FridayPlanner
    participant FridayExecutor
    participant Environment
    
    User->>FridayAgent: run(task)
    activate FridayAgent
    
    FridayAgent->>FridayPlanner: planning(task)
    FridayPlanner-->>FridayAgent: sub_tasks_list
    
    loop For each sub_task
        FridayAgent->>FridayExecutor: executing(tool_name, task)
        FridayExecutor->>Environment: execute_tool(code, invoke, node_type)
        Environment-->>FridayExecutor: EnvState
        FridayExecutor-->>FridayAgent: ExecutionState
        
        FridayAgent->>FridayAgent: self_refining(tool_name, execution_state)
        
        alt Execution needs repair
            FridayAgent->>FridayExecutor: judging(tool_name, state, code, description)
            FridayExecutor-->>FridayAgent: JudgementResult
            
            alt status == "Amend"
                FridayAgent->>FridayExecutor: repairing(tool_name, code, description, state, critique, status)
                FridayExecutor-->>FridayAgent: RepairingResult
            end
            
            alt status == "Replan"
                FridayAgent->>FridayPlanner: replanning(tool_name, reasoning)
                FridayPlanner-->>FridayAgent: new_sub_task_list
            end
        end
        
        alt isTaskCompleted && score >= config.score
            FridayAgent->>FridayExecutor: store_tool(tool_name, code)
        end
    end
    
    FridayAgent-->>User: Completed task
    deactivate FridayAgent
```

Sources: [oscopilot/agents/friday_agent.py:45-127]()

## Key Schema Interfaces

The following table summarizes the key interfaces between schemas and system components:

| System Component | Schema Used | Purpose |
|------------------|-------------|---------|
| FridayAgent | ExecutionState | Track execution progress |
| FridayAgent | InnerMonologue | Store reasoning and results |
| FridayAgent | JudgementResult | Evaluate tool execution |
| FridayAgent | RepairingResult | Track repair attempts |
| FridayAgent | TaskStatusCode | Track overall task status |
| FridayExecutor | EnvState | Track environment execution |
| FridayExecutor | Tool Information | Store generated tools |
| Config | parameters dict | Manage configuration parameters |

Sources: [oscopilot/agents/friday_agent.py:7-127](), [oscopilot/modules/executor/friday_executor.py:273-489](), [oscopilot/utils/config.py:11-44]()

The schema definitions provide a structured way for OS-Copilot components to communicate, maintain state, and persist information, forming the backbone of the system's data architecture.

---

# Page: Variants & Extensions

# Variants & Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/release.md](docs/release.md)
- [docs/roadmap.md](docs/roadmap.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides an overview of alternative implementations and extensions of the core OS-Copilot system. It describes the lightweight version of FRIDAY (Light FRIDAY) and the vision-enabled extension (FRIDAY Vision) that extends the core functionality of OS-Copilot. For information about the core FRIDAY agent, see [FRIDAY Agent](#2.1).

## Overview of Variants

The OS-Copilot framework supports different variants that address specific use cases and requirements. These variants offer different trade-offs in terms of capabilities, performance, and resource requirements.

```mermaid
graph TD
    subgraph "OS-Copilot Variants"
        CoreFriday["FRIDAY Agent"]
        LightFriday["Light FRIDAY"]
        FridayVision["FRIDAY Vision"]
        
        CoreFriday --> LightFriday
        LightFriday --> FridayVision
    end
    
    subgraph "Core Components"
        CoreFriday --> Planner["FridayPlanner"]
        CoreFriday --> Executor["FridayExecutor"]
        CoreFriday --> Tools["Tool Repository"]
        CoreFriday --> Retriever["FridayRetriever"]
    end
    
    subgraph "Variant Features"
        LightFriday --> SimplifiedPlanning["Simplified Planning"]
        LightFriday --> DirectExecution["Direct Execution"]
        
        FridayVision --> VisualPerception["Visual Perception"]
        FridayVision --> ScreenInteraction["Screen Interaction"]
    end
```

Sources: [README.md:36-37](), [docs/release.md:5-6]()

## Light FRIDAY

Light FRIDAY is a lightweight implementation of the FRIDAY agent, designed to provide a faster and simpler experience with reduced computational overhead.

### Architecture and Components

Light FRIDAY uses a simplified architecture compared to the full FRIDAY agent, focusing on direct execution rather than the multi-stage planning and execution pipeline.

```mermaid
graph TD
    subgraph "Light FRIDAY Architecture"
        User["User"] --> LightFridayAgent["LightFridayAgent"]
        
        LightFridayAgent --> LLM["Language Model"]
        LightFridayAgent --> DirectToolExecutor["DirectToolExecutor"]
        
        DirectToolExecutor --> ENV["Environment System"]
        DirectToolExecutor --> ToolRepo["Tool Repository"]
        
        ENV --> PythonEnv["Python/Jupyter Env"]
        ENV --> ShellEnv["Shell Env"]
        ENV --> AppleScriptEnv["AppleScript Env"]
    end
    
    subgraph "Key Differences"
        SimplifiedPlanning["Simplified Planning"] --- LightFridayAgent
        ReducedOverhead["Reduced Computational Overhead"] --- LightFridayAgent
        FasterResponse["Faster Response Times"] --- LightFridayAgent
        DirectExecution["Direct Tool Execution"] --- DirectToolExecutor
    end
```

Sources: [docs/release.md:5-6]()

### Key Features and Advantages

Light FRIDAY offers several advantages over the full FRIDAY agent:

| Feature | Description |
|---------|-------------|
| Simplified Planning | Uses a more direct approach to planning without complex task decomposition |
| Reduced Computational Overhead | Lower memory footprint and computational requirements |
| Faster Response Times | Quicker responses for straightforward tasks |
| Tool Compatibility | Compatible with the same tool repository as the full FRIDAY agent |

### Limitations

Light FRIDAY has some limitations compared to the full FRIDAY agent:

| Limitation | Description |
|------------|-------------|
| Less Complex Task Handling | May struggle with highly complex, multi-step tasks |
| Reduced Self-Learning | Limited self-improvement capabilities compared to full FRIDAY |
| Simpler Planning | Less sophisticated planning for multi-step task decomposition |

### Usage Scenarios

Light FRIDAY is particularly well-suited for:

- Quick, straightforward automation tasks
- Systems with limited computational resources
- Scenarios where response time is prioritized over complex task handling
- Integration into other systems as a component

Sources: [docs/release.md:5-6]()

## FRIDAY Vision

FRIDAY Vision is an extension of Light FRIDAY that adds visual perception capabilities, allowing the agent to interact with graphical user interfaces and process visual information.

### Architecture and Components

```mermaid
graph TD
    subgraph "FRIDAY Vision Architecture"
        User["User"] --> FridayVision["FridayVision"]
        
        FridayVision --> LightFRIDAY["LightFRIDAY"]
        FridayVision --> VisualProcessor["VisualProcessor"]
        
        VisualProcessor --> ScreenCapture["ScreenCapture"]
        VisualProcessor --> ImageAnalysis["ImageAnalysis"]
        VisualProcessor --> ObjectRecognition["ObjectRecognition"]
        
        FridayVision --> GraphicalInteraction["GraphicalInteraction"]
        GraphicalInteraction --> MouseControl["MouseControl"]
        GraphicalInteraction --> KeyboardEmulation["KeyboardEmulation"]
        GraphicalInteraction --> UIElementDetection["UIElementDetection"]
    end
    
    subgraph "Integration with Core"
        LightFRIDAY --> LLM["Language Model"]
        LightFRIDAY --> ToolRepo["Tool Repository"]
        FridayVision --> VisionSpecificTools["Vision-Specific Tools"]
    end
```

Sources: [README.md:36-37]()

### Key Features and Capabilities

FRIDAY Vision extends the capabilities of Light FRIDAY with visual perception and interaction:

| Feature | Description |
|---------|-------------|
| Screen Capture | Ability to capture screenshots for analysis |
| Image Analysis | Processing and understanding visual content |
| Object Recognition | Identifying UI elements and objects in screenshots |
| Mouse and Keyboard Control | Direct interaction with graphical interfaces |
| UI Element Detection | Identifying buttons, fields, and other interactive elements |

### Example Use Cases

FRIDAY Vision is designed for tasks that require interaction with visual interfaces:

- Automating GUI-based applications
- Processing visual information from the screen
- Performing actions based on what's displayed on screen
- Testing graphical interfaces

### Current Development Status

As noted in the README, FRIDAY Vision is still under active development. The current implementation is functional but expected to become more stable in future releases.

| Status | Description |
|--------|-------------|
| Availability | Available in the [examples/friday_vision](https://github.com/OS-Copilot/OS-Copilot/tree/main/examples/friday_vision) directory |
| Development Stage | Under active development |
| Stability | Improving with each release |

Sources: [README.md:36-37]()

## Comparison of Variants

The following table summarizes the key differences between the core FRIDAY agent and its variants:

| Feature | Core FRIDAY | Light FRIDAY | FRIDAY Vision |
|---------|-------------|--------------|---------------|
| Task Complexity | Complex, multi-step | Simpler, direct | Visual + direct |
| Planning System | Full planning | Simplified | Simplified + visual |
| Self-Learning | Extensive | Limited | Limited |
| Resource Usage | Higher | Lower | Medium |
| Visual Capabilities | No | No | Yes |
| GUI Interaction | Limited | Limited | Extensive |
| Development Status | Stable | Stable | Under development |

## Integration Between Variants

The different variants of FRIDAY are designed to be complementary rather than completely separate implementations. Light FRIDAY serves as the foundation for FRIDAY Vision, and both can leverage the same tool repository as the core FRIDAY agent.

```mermaid
graph TD
    subgraph "Integration Architecture"
        CoreFRIDAY["Core FRIDAY Agent"] --> ToolRepo["Shared Tool Repository"]
        LightFRIDAY["Light FRIDAY"] --> ToolRepo
        FridayVision["FRIDAY Vision"] --> ToolRepo
        
        CoreFRIDAY --- CoreComponents["Core Components"]
        CoreComponents --> Planner["Planner"]
        CoreComponents --> Executor["Executor"]
        CoreComponents --> Retriever["Retriever"]
        
        LightFRIDAY --- LightComponents["Light Components"]
        LightComponents --> DirectExecutor["Direct Executor"]
        
        FridayVision --- VisionComponents["Vision Components"]
        VisionComponents --> VisualPerception["Visual Perception"]
        VisionComponents --> GraphicalInteraction["Graphical Interaction"]
    end
```

Sources: [README.md:36-37](), [docs/release.md:5-6]()

## Future Directions

Based on the roadmap and release information, the OS-Copilot team is actively working on enhancing the variants and extensions of the system. Future developments may include:

- More stable releases of FRIDAY Vision
- Enhanced integration between the different variants
- Further optimizations for Light FRIDAY
- Additional specialized variants for specific domains or use cases

Sources: [docs/roadmap.md](), [docs/release.md]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/general-issue-template.md](.github/ISSUE_TEMPLATE/general-issue-template.md)
- [README.md](README.md)
- [docs/release.md](docs/release.md)
- [docs/roadmap.md](docs/roadmap.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides information for developers who want to contribute to OS-Copilot. It covers the development environment setup, project structure, contribution workflow, and best practices. For user documentation, see [Overview](#1) or [Installation & Setup](#1.2).

## Setting Up Development Environment

Before you begin contributing to OS-Copilot, you'll need to set up your development environment:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/OS-Copilot/OS-Copilot.git
   ```

2. **Create a Python environment:**
   OS-Copilot requires Python 3.10.
   ```bash
   conda create -n oscopilot_env python=3.10 -y
   conda activate oscopilot_env
   ```

3. **Install in development mode:**
   ```bash
   cd OS-Copilot
   pip install -e .
   ```

4. **Configure API keys:**
   Copy the template configuration file and fill in your API keys.
   ```bash
   cp .env_template .env
   ```

5. **Install development dependencies:**
   The project uses pytest for testing.
   ```bash
   pip install pytest
   ```

Sources: [README.md:45-61](), [setup.py:1-36](), [requirements.txt:1-165]()

## Project Structure

The OS-Copilot codebase is organized into several key components:

```mermaid
graph TD
    subgraph "Project Structure"
        Root["OS-Copilot Repository"]
        OSCopilot["oscopilot/ (Main Package)"]
        Examples["examples/ (Example Scripts)"]
        Docs["docs/ (Documentation)"]
        Tests["tests/ (Test Suite)"]
        Frontend["frontend/ (Web Interface)"]
    end

    Root --> OSCopilot
    Root --> Examples
    Root --> Docs
    Root --> Tests
    Root --> Frontend

    subgraph "oscopilot Package"
        Core["core/ (Core Components)"]
        Friday["friday/ (FRIDAY Agent)"]
        Tools["tool_repository/ (Tool Repository)"]
        Envs["environments/ (Environment System)"]
        SelfLearn["self_learning/ (Self-Learning System)"]
    end

    OSCopilot --> Core
    OSCopilot --> Friday
    OSCopilot --> Tools
    OSCopilot --> Envs
    OSCopilot --> SelfLearn

    subgraph "Core Components"
        Agent["agent.py (Base Agent Class)"]
        Planner["planner.py (Task Planning)"]
        Executor["executor.py (Code Execution)"]
        Retriever["retriever.py (Tool Retrieval)"]
    end

    Core --> Agent
    Core --> Planner
    Core --> Executor
    Core --> Retriever
```

Sources: [README.md:40-43]()

## Development Workflow

The following diagram illustrates the development workflow for contributing to OS-Copilot:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Fork as "Personal Fork"
    participant Origin as "OS-Copilot Repository"
    participant CI as "CI/Testing"
    participant Issues as "GitHub Issues"

    Dev->>Issues: Check roadmap & open issues
    Dev->>Origin: Fork repository
    Dev->>Fork: Clone fork locally
    Dev->>Fork: Create feature branch
    Dev->>Fork: Make changes
    Dev->>Fork: Run tests locally
    Dev->>Fork: Commit changes
    Dev->>Fork: Push to fork
    Dev->>Origin: Create Pull Request
    Origin->>CI: Run automated tests
    CI->>Origin: Report test results
    Origin->>Dev: Request changes (if needed)
    Dev->>Fork: Address feedback
    Dev->>Fork: Push updates
    Origin->>Origin: Merge PR
```

Sources: [docs/roadmap.md:1-24]()

## Contributing Guidelines

### Selecting Issues to Work On

1. Check the [roadmap](docs/roadmap.md) to see the project's current priorities.
2. Look for open issues on GitHub, especially those labeled for new contributors.
3. If you have a new idea, create a feature request issue first to discuss it.

### Coding Standards

1. Follow PEP 8 style guidelines for Python code.
2. Use meaningful variable and function names.
3. Include docstrings for all functions, classes, and modules.
4. Add comments for complex sections of code.

### Pull Request Process

1. Create a descriptive title for your PR.
2. Reference any related issues using GitHub's #issue_number syntax.
3. Provide a detailed description of changes.
4. Include screenshots or examples if applicable.
5. Ensure all tests pass before submitting.

### Testing

OS-Copilot uses pytest for testing. Always run tests before submitting a PR:

```bash
python -m pytest
```

When adding new features, include appropriate tests.

Sources: [.github/ISSUE_TEMPLATE/feature_request.md:1-21](), [.github/ISSUE_TEMPLATE/bug_report.md:1-25](), [docs/roadmap.md:1-24]()

## Environment System Architecture

The environment system is a critical component for developers to understand:

```mermaid
graph TD
    subgraph "Environment System"
        BaseEnv["Env (Base Class)"]
        PythonEnv["PythonJupyterEnv"]
        ShellEnv["ShellEnv"]
        AppleScriptEnv["AppleScriptEnv"]
        SubprocessEnv["SubprocessEnv (Base for Shell & AppleScript)"]
    end

    BaseEnv --> PythonEnv
    BaseEnv --> SubprocessEnv
    SubprocessEnv --> ShellEnv
    SubprocessEnv --> AppleScriptEnv

    subgraph "Key Methods"
        Init["__init__(configs)"]
        Step["step(code, invoke)"]
        Reset["reset()"]
        Close["close()"]
    end

    BaseEnv --> Init
    BaseEnv --> Step
    BaseEnv --> Reset
    BaseEnv --> Close

    subgraph "Integration"
        FridayExecutor["FridayExecutor"]
        EnvState["EnvState (Execution Result)"]
    end

    FridayExecutor -->|"Uses"| BaseEnv
    BaseEnv -->|"Returns"| EnvState
```

The environment system handles code execution in different languages. When extending OS-Copilot to support new language environments, developers should subclass the `Env` base class and implement the required methods.

Sources: [docs/release.md:13-17]()

## Tool Development

Tools are a key extensibility point in OS-Copilot. Here's how the tool system is structured:

```mermaid
graph TD
    subgraph "Tool System"
        ToolManager["ToolManager"]
        FunctionTools["Function-based Tools"]
        ToolFiles["Tool Files (.py)"]
        VectorDB["Vector Database (Embeddings)"]
        Registry["generated_tools.json (Registry)"]
    end

    ToolManager -->|"Manages"| FunctionTools
    ToolManager -->|"Loads"| ToolFiles
    ToolManager -->|"Updates"| Registry
    ToolManager -->|"Stores in"| VectorDB

    subgraph "Tool Development"
        NewTool["New Tool Function"]
        Docstring["Tool Docstring (Description)"]
        Parameters["Input Parameters"]
        ReturnValue["Return Value"]
    end

    Developer -->|"Creates"| NewTool
    NewTool -->|"Contains"| Docstring
    NewTool -->|"Defines"| Parameters
    NewTool -->|"Specifies"| ReturnValue

    subgraph "Tool Registration"
        ToolScript["tool_manager.py Script"]
        AddCommand["--add Command"]
        DeleteCommand["--delete Command"]
    end

    Developer -->|"Uses"| ToolScript
    ToolScript -->|"Provides"| AddCommand
    ToolScript -->|"Provides"| DeleteCommand
    AddCommand -->|"Registers"| ToolManager
    DeleteCommand -->|"Unregisters from"| ToolManager
```

Sources: [docs/release.md:16](), [README.md:81-82]()

## Issue Reporting Guidelines

When reporting bugs or requesting features:

1. **For bugs:**
   - Provide clear reproduction steps
   - Include OS and Python version
   - Add screenshots or logs if applicable
   - Specify the OS-Copilot version

2. **For feature requests:**
   - Describe the problem the feature would solve
   - Explain your proposed solution
   - List any alternatives you've considered
   - Provide context and use cases

3. **Use the issue templates**:
   - Bug report template
   - Feature request template
   - General issue template

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-25](), [.github/ISSUE_TEMPLATE/feature_request.md:1-21](), [.github/ISSUE_TEMPLATE/general-issue-template.md:1-11]()

## Roadmap and Future Development

The project roadmap includes the following priorities:

| Status | Feature | Details |
|--------|---------|---------|
| 🔄 | Windows Support | Adding support for Windows operating system |
| 🔄 | Multi-round Dialogue | Implementing conversation memory and context |
| 🔄 | Improved Logging | Enhanced logging system for better debugging |
| 🔄 | Unit Testing | Comprehensive test coverage |
| 🔄 | Benchmarking | New benchmark for computer agents evaluation |
| ✅ | Environment Class Redesign | More flexible control of OS |
| ✅ | Tool Format Improvement | Simplified tool definition format |
| ✅ | Open-source Model Support | Support for models beyond OpenAI |

Check the [roadmap.md](docs/roadmap.md) file for the most up-to-date information on planned features and improvements.

Sources: [docs/roadmap.md:1-24]()

## Release Process

OS-Copilot follows a semantic versioning approach. The release process includes:

1. **Version Numbering**: Format is `MAJOR.MINOR.PATCH`
   - MAJOR: Incompatible API changes
   - MINOR: New functionality in backward-compatible manner
   - PATCH: Backward-compatible bug fixes

2. **Release Notes**: Each release is documented in [release.md](docs/release.md)

3. **Contribution Recognition**: Contributors are acknowledged in the README.md

Sources: [docs/release.md:1-20](), [README.md:120-128]()

## Community and Support

Join the OS-Copilot community for support and collaboration:

- **Discord**: Join the Discord server for real-time discussions: [Discord link](https://discord.com/invite/rXS2XbgfaD)
- **Twitter**: Follow [@oscopilot](https://twitter.com/oscopilot) for updates
- **GitHub Issues**: For bug reports and feature requests

Sources: [README.md:113-119](), [README.md:144-147]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/general-issue-template.md](.github/ISSUE_TEMPLATE/general-issue-template.md)
- [README.md](README.md)
- [docs/release.md](docs/release.md)
- [docs/roadmap.md](docs/roadmap.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document outlines how to contribute to the OS-Copilot project. Whether you're fixing bugs, adding features, improving documentation, or suggesting ideas, these guidelines will help ensure a smooth collaboration process. For information about reporting issues, see [Issue Reporting](#6.2).

## Table of Contents

- [Setting Up Your Development Environment](#setting-up-your-development-environment)
- [Contribution Workflow](#contribution-workflow)
- [Code Standards](#code-standards)
- [Issue Reporting Process](#issue-reporting-process)
- [Pull Request Guidelines](#pull-request-guidelines)
- [Documentation](#documentation)
- [Community Participation](#community-participation)
- [Project Roadmap](#project-roadmap)

## Setting Up Your Development Environment

Before contributing to OS-Copilot, you need to set up your local development environment:

1. **Fork and Clone the Repository**
   ```bash
   git clone https://github.com/OS-Copilot/OS-Copilot.git
   cd OS-Copilot
   ```

2. **Create a Virtual Environment**
   ```bash
   conda create -n oscopilot_env python=3.10 -y
   conda activate oscopilot_env
   ```

3. **Install Dependencies**
   ```bash
   pip install -e .
   ```

4. **Configure Environment Variables**
   ```bash
   cp .env_template .env
   # Edit .env with your OpenAI API key and other required variables
   ```

5. **Verify Installation**
   ```bash
   python quick_start.py
   ```

**Contribution Development Flow**

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Branch"]
    C --> D["Set Up Environment"]
    D --> E["Make Changes"]
    E --> F["Run Tests"]
    F --> G["Commit Changes"]
    G --> H["Push Changes"]
    H --> I["Create Pull Request"]
    I --> J["Address Review Feedback"]
    J --> K["PR Merged"]
```

Sources: [README.md:46-71](), [setup.py:1-36]()

## Contribution Workflow

### 1. Find or Create an Issue

Before starting work, check existing issues or create a new one to discuss your proposed changes. This helps prevent duplicate work and ensures your contribution aligns with project goals.

### 2. Branch Strategy

Create a dedicated branch for your work:

```bash
git checkout -b feature/your-feature-name  # For new features
git checkout -b bugfix/issue-description   # For bug fixes
git checkout -b docs/documentation-update  # For documentation
```

### 3. Development Process

**OS-Copilot Component Relationship**

```mermaid
graph TD
    subgraph "Core System Components"
        FridayAgent["FRIDAY Agent"]
        Planner["Planning System"]
        Executor["Execution System"]
        EnvSystem["Environment System"]
        SelfLearning["Self-Learning System"]
        ToolRepo["Tool Repository"]
    end

    subgraph "Developer Contribution Areas"
        CoreDev["Core Framework"]
        ToolDev["Custom Tools"]
        EnvDev["Environment Extensions"]
        DocDev["Documentation"]
        TestDev["Tests & Examples"]
        BugFix["Bug Fixes"]
    end

    CoreDev --> FridayAgent
    CoreDev --> Planner
    CoreDev --> Executor
    CoreDev --> SelfLearning
    
    ToolDev --> ToolRepo
    EnvDev --> EnvSystem
    DocDev --> AllComponents[/"All Components"\]
    TestDev --> AllComponents
    BugFix --> AllComponents
    
    style AllComponents stroke-dasharray: 5 5
```

Sources: [README.md:41-45](), [docs/roadmap.md:3-15]()

## Code Standards

### Python Guidelines

- Use Python 3.10 or higher
- Follow PEP 8 style guidelines
- Write descriptive docstrings for classes and functions
- Include type hints for function parameters and return values

### Commit Message Standards

Format commit messages as follows:
```
<type>(<scope>): <subject>

<body>
```

Types include:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Formatting changes
- `refactor`: Code refactoring
- `test`: Adding or modifying tests
- `chore`: Maintenance tasks

Example:
```
feat(tool-repository): add wolfram alpha tool integration

Implements a new tool that allows FRIDAY to query Wolfram Alpha for computational knowledge.
```

## Issue Reporting Process

When reporting issues, use the appropriate issue template:

- **Bug Reports**: Use the bug report template to provide detailed information about the problem, steps to reproduce, and your environment.
- **Feature Requests**: Use the feature request template to describe new functionality you'd like to see.
- **General Issues**: For other types of issues, use the general template.

**Issue Creation Flow**

```mermaid
graph TD
    A["Identify Issue Type"] --> B{"Bug, Feature, or General?"}
    B -->|"Bug"| C["Use Bug Template"]
    B -->|"Feature"| D["Use Feature Template"]
    B -->|"General"| E["Use General Template"]
    
    C --> F["Provide Steps to Reproduce"]
    C --> G["Add Screenshots/Logs"]
    C --> H["Specify Environment"]
    
    D --> I["Describe Problem"]
    D --> J["Describe Desired Solution"]
    D --> K["List Alternatives Considered"]
    
    E --> L["Describe General Issue"]
    
    F --> M["Submit Issue"]
    G --> M
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-25](), [.github/ISSUE_TEMPLATE/feature_request.md:1-21](), [.github/ISSUE_TEMPLATE/general-issue-template.md:1-11]()

## Pull Request Guidelines

When submitting pull requests:

1. **Reference Related Issues**: Link your PR to relevant issues
2. **Include Comprehensive Descriptions**: Explain what your changes do and why they're needed
3. **Keep PRs Focused**: Address one concern per PR
4. **Update Documentation**: If your changes affect user-facing functionality, update docs accordingly
5. **Add Tests**: Include tests for new functionality
6. **Review CI/CD Results**: Ensure all automated checks pass

**PR Review Process**

```mermaid
sequenceDiagram
    participant Contributor
    participant CI as "CI/CD Pipeline"
    participant Reviewer
    participant Maintainer
    
    Contributor->>+CI: Submit PR
    CI->>CI: Run automated tests
    CI-->>Contributor: Test results
    
    alt Tests Failed
        Contributor->>CI: Fix issues
    end
    
    CI->>+Reviewer: Request review
    Reviewer-->>Contributor: Feedback
    
    alt Changes Requested
        Contributor->>Reviewer: Address feedback
    end
    
    Reviewer->>+Maintainer: Approve PR
    Maintainer->>Maintainer: Final review
    Maintainer-->>Contributor: Merge PR
```

## Documentation

Good documentation is crucial. When contributing:

1. **Update Relevant Docs**: If your changes affect behavior, update documentation
2. **Follow Documentation Style**: Maintain consistency with existing docs
3. **Include Examples**: When documenting features, include example usage
4. **Keep README Updated**: For significant changes, update the README.md

## Community Participation

Join the OS-Copilot community to connect with other contributors:

- **[Discord](https://discord.com/invite/rXS2XbgfaD)**: For real-time discussions and support
- **[Twitter](https://twitter.com/oscopilot)**: For latest news and sharing demos

| Communication Channel | Purpose | When to Use |
|---------------------|---------|------------|
| GitHub Issues | Bug reports, feature requests | Report problems, suggest improvements |
| Pull Requests | Code contributions | Submit code changes |
| Discord | Real-time discussions | Quick questions, community interaction |
| Twitter | Announcements, demos | Share your projects using OS-Copilot |

Sources: [README.md:114-119]()

## Project Roadmap

The OS-Copilot project has several active areas for contribution. Check the roadmap for current priorities:

**Current Focus Areas:**
- Windows support
- Multi-round dialogue
- Improved logging system
- Better bash output presentation
- Unit testing
- New benchmark for computer agents evaluation

| Priority | Feature | Status | Notes |
|----------|---------|--------|-------|
| High | Windows Support | In Progress | Help needed with Windows-specific environment integration |
| High | Multi-round Dialogue | In Progress | Enhancing the agent's conversation capabilities |
| Medium | Improved Logging | Planned | Better debugging and event tracking |
| Medium | Bash Output Beautification | Planned | Improve terminal output readability |
| High | Unit Tests | In Progress | Expanding test coverage |
| Low | Translation of Documentation | Planned | Making docs accessible to global users |

For the complete and up-to-date roadmap, refer to the [roadmap document](docs/roadmap.md).

Sources: [docs/roadmap.md:1-24](), [docs/release.md:1-20]()

---

Remember that by contributing to OS-Copilot, you're agreeing to the project's open-source license terms. All contributors are expected to adhere to the community guidelines and maintain respectful communication.

---

# Page: Issue Reporting

# Issue Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/general-issue-template.md](.github/ISSUE_TEMPLATE/general-issue-template.md)

</details>



This document provides comprehensive guidelines for reporting issues, bugs, and feature requests for the OS-Copilot project. Effective issue reporting is critical for maintaining and improving the project by helping developers understand problems and prioritize work efficiently.

For contribution guidelines and development practices, see [Contributing Guidelines](#6.1).

## Types of Issues

OS-Copilot's issue tracking system supports three distinct types of issues, each with its own template:

### Bug Reports

Bug reports document unexpected behaviors, errors, or failures in the OS-Copilot system. When submitting a bug report, users should include:

- Clear bug description
- Steps to reproduce
- Screenshots and logs
- Environment details (OS, OS-Copilot version, Python version)

### Feature Requests

Feature requests suggest new capabilities or enhancements to existing functionality. These submissions should include:

- Problem statement (what issue the feature would solve)
- Proposed solution
- Alternative approaches considered
- Additional context

### General Issues

This category covers issues that don't fit into bug reports or feature requests, such as documentation improvements, process questions, or integration inquiries.

Sources: [.github/ISSUE_TEMPLATE/bug_report.md](), [.github/ISSUE_TEMPLATE/feature_request.md](), [.github/ISSUE_TEMPLATE/general-issue-template.md]()

## Issue Reporting Process

The following diagram illustrates the recommended process for reporting issues:

```mermaid
flowchart TD
    subgraph "Issue Reporting Process"
        A["Identify Issue"] --> B["Determine Issue Type"]
        B --> C["Select Appropriate Template"]
        C --> D["Complete Required Information"]
        D --> E["Submit Issue"]
        E --> F["Respond to Feedback/Questions"]
    end

    B --> B1["Bug"]
    B --> B2["Feature Request"]
    B --> B3["General Issue"]
    
    B1 --> C1["Use Bug Report Template"]
    B2 --> C2["Use Feature Request Template"]
    B3 --> C3["Use General Issue Template"]
    
    C1 --> D
    C2 --> D
    C3 --> D
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md](), [.github/ISSUE_TEMPLATE/feature_request.md](), [.github/ISSUE_TEMPLATE/general-issue-template.md]()

## Using GitHub Issue Templates

OS-Copilot provides structured templates to ensure that all necessary information is included when reporting issues. The diagram below shows how the template system maps to GitHub implementation files:

```mermaid
graph TD
    subgraph "GitHub Issue Templates"
        BugTemplate["Bug Report Template<br>/ISSUE_TEMPLATE/bug_report.md"]
        FeatureTemplate["Feature Request Template<br>/ISSUE_TEMPLATE/feature_request.md"]
        GeneralTemplate["General Issue Template<br>/ISSUE_TEMPLATE/general-issue-template.md"]
    end
    
    subgraph "Issue Creation Process"
        NewIssue["Create New Issue"] --> TemplateSelection["Select Template"]
        TemplateSelection --> TemplateFilling["Fill Template Fields"]
        TemplateFilling --> SubmitIssue["Submit Issue"]
    end
    
    TemplateSelection --> BugTemplate
    TemplateSelection --> FeatureTemplate
    TemplateSelection --> GeneralTemplate
    
    BugTemplate --> BugFields["Required Fields:<br>- Bug description<br>- Reproduction steps<br>- Screenshots/logs<br>- Environment details"]
    FeatureTemplate --> FeatureFields["Required Fields:<br>- Problem description<br>- Proposed solution<br>- Alternatives<br>- Additional context"]
    GeneralTemplate --> GeneralFields["Required Fields:<br>- Issue description"]
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md](), [.github/ISSUE_TEMPLATE/feature_request.md](), [.github/ISSUE_TEMPLATE/general-issue-template.md]()

## Template Structures

Each issue template has a specific structure designed to capture the most relevant information.

### Bug Report Template

```
[BUG]: Brief descriptive title

**Describe the bug**
A clear and concise description of what the bug is.

**To Reproduce Errors**
Steps to reproduce the behavior:

**Screenshots and Logs**
If applicable, add screenshots and logs to help explain your problem.

**Additional context**
Add any other context about the problem here.
 - OS: [e.g. iOS]
 - OS-Copilot Version
 - Python Version
```

### Feature Request Template

```
[Feature]: Brief descriptive title

### Is your feature request related to a problem? Please describe.
A clear and concise description of what the problem is.

### Describe the solution you'd like
A clear and concise description of what you want to happen.

### Describe alternatives you've considered
A clear and concise description of any alternative solutions or features you've considered.

### Additional context
Add any other context or screenshots about the feature request here.
```

### General Issue Template

```
[General]: Brief descriptive title

Do you have issues other than bugs and features? Describe what you need
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md](), [.github/ISSUE_TEMPLATE/feature_request.md](), [.github/ISSUE_TEMPLATE/general-issue-template.md]()

## Best Practices for Issue Reporting

### Writing Effective Bug Reports

1. **Be specific with the title** - Make the title descriptive and specific to the issue.
2. **Provide clear reproduction steps** - List exact steps to reproduce the bug.
3. **Include system details** - Your OS, OS-Copilot version, and Python version help identify environment-specific issues.
4. **Share logs and screenshots** - Add relevant error messages, logs, and screenshots.
5. **Describe expected vs. actual behavior** - Explain what you expected to happen and what actually happened.

### Writing Effective Feature Requests

1. **Clearly identify the problem** - Explain the issue your feature would solve.
2. **Be specific about the solution** - Describe exactly what you want to happen.
3. **Consider alternatives** - Show you've thought about different approaches.
4. **Provide use cases** - Include examples of how the feature would be used.
5. **Relate to existing functionality** - Explain how it fits with existing features.

### General Tips

1. **One issue per report** - Don't combine multiple issues in a single report.
2. **Check for duplicates** - Search existing issues before creating a new one.
3. **Be responsive** - Reply to questions from maintainers promptly.
4. **Use proper formatting** - Use markdown for code blocks, lists, and emphasized text.
5. **Be respectful and patient** - Understand that maintainers are often volunteers.

## Issue Lifecycle

The following diagram illustrates how issues progress through the system:

```mermaid
stateDiagram-v2
    [*] --> Open: User submits issue
    Open --> Triaged: Maintainer reviews
    
    Triaged --> NeedsMoreInfo: Requires clarification
    NeedsMoreInfo --> Triaged: User provides info
    NeedsMoreInfo --> Closed: No response
    
    Triaged --> Confirmed: Valid issue
    Triaged --> Duplicate: Similar issue exists
    Triaged --> WontFix: Not in scope/by design
    Triaged --> Invalid: Not an issue
    
    Confirmed --> InProgress: Developer working
    InProgress --> ReadyForReview: Fix prepared
    ReadyForReview --> Merged: Fix accepted
    ReadyForReview --> NeedsFixes: Fix requires changes
    NeedsFixes --> ReadyForReview: Updated fix
    
    Merged --> Closed: Issue resolved
    Duplicate --> Closed
    WontFix --> Closed
    Invalid --> Closed
```

## Common Issues and Solutions

Below are some frequently encountered issues when using OS-Copilot:

| Issue Type | Common Problems | Suggested Information to Include |
|------------|-----------------|----------------------------------|
| Installation | Dependency conflicts, version incompatibilities | Python version, pip list output, error messages |
| Configuration | LLM API credentials, tool setup issues | Configuration file excerpts (with sensitive data removed) |
| FRIDAY Agent | Planning or execution failures | Task description, error message, execution logs |
| Tool Repository | Missing tools, tool execution failures | Tool names, error messages, execution environment |
| Environment System | Language execution issues | Environment type, executed code, error output |
| Self-Learning | Course generation failures | Target software, error messages, course configuration |

## Conclusion

Effective issue reporting helps maintainers understand, prioritize, and resolve issues efficiently. By following the guidelines in this document and using the provided templates, you can help improve the OS-Copilot project for everyone.

When creating issues, remember that detailed, well-structured reports lead to faster resolution and better outcomes for the project. Your contributions through issue reporting are valuable to the OS-Copilot community.

Sources: [.github/ISSUE_TEMPLATE/bug_report.md](), [.github/ISSUE_TEMPLATE/feature_request.md](), [.github/ISSUE_TEMPLATE/general-issue-template.md]()