<!-- source: DeepWiki mcp.deepwiki.com · repo OS-Copilot/OS-Copilot · page 3 Tool Repository · fetched 2026-11-16 -->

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

