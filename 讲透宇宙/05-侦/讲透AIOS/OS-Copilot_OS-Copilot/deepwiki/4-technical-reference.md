<!-- source: DeepWiki mcp.deepwiki.com · repo OS-Copilot/OS-Copilot · page 4 Technical Reference · fetched 2026-11-16 -->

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

