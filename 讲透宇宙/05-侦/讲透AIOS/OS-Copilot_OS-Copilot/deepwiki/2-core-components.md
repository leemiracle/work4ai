<!-- source: DeepWiki mcp.deepwiki.com · repo OS-Copilot/OS-Copilot · page 2 Core Components · fetched 2026-11-16 -->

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

