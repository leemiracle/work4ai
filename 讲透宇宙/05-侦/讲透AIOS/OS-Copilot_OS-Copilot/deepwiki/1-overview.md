<!-- source: DeepWiki mcp.deepwiki.com · repo OS-Copilot/OS-Copilot · page 1 Overview · fetched 2026-11-16 -->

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

