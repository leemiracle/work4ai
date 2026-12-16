<!-- source: DeepWiki mcp.deepwiki.com · repo h2oai/h2ogpt · page 5 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openai_server/agent_prompting.py](openai_server/agent_prompting.py)
- [openai_server/agent_tools/driverless_ai_data_science.py](openai_server/agent_tools/driverless_ai_data_science.py)
- [openai_server/agent_utils.py](openai_server/agent_utils.py)
- [openai_server/autogen_2agent_backend.py](openai_server/autogen_2agent_backend.py)
- [openai_server/autogen_agents.py](openai_server/autogen_agents.py)
- [openai_server/autogen_multi_agent_backend.py](openai_server/autogen_multi_agent_backend.py)
- [openai_server/autogen_utils.py](openai_server/autogen_utils.py)
- [openai_server/openai_client.py](openai_server/openai_client.py)
- [openai_server/test_autogen_utils.py](openai_server/test_autogen_utils.py)
- [openai_server/test_backend_utils.py](openai_server/test_backend_utils.py)
- [reqs_optional/requirements_optional_agents.txt](reqs_optional/requirements_optional_agents.txt)

</details>



The Agent System is a core component of h2oGPT that provides advanced autonomous agent capabilities through integration with Microsoft's AutoGen framework. It allows h2oGPT to execute code, use specialized tools, and solve complex tasks through multi-agent collaboration. Unlike standard LLM chat interfaces, agents can perform actions such as generating and executing code, creating visualizations, searching the web, and processing data.

For information about the overall Document Q&A system, see [Document Q&A System](#4).

## Architecture Overview

The h2oGPT Agent System consists of multiple components working together to provide advanced agent capabilities. The system implements different agent configurations to address various use cases, with robust security measures to ensure safe code execution.

```mermaid
graph TD
    subgraph "Agent System Entry Points"
        OAIAPI["OpenAI-Compatible API"]
        OAIAPI --> AgentBackend["Agent Backend"]
        AgentBackend --> TwoAgent["2-Agent System"]
        AgentBackend --> MultiAgent["Multi-Agent System"]
    end

    subgraph "2-Agent System"
        TwoAgent --> CodeWriterAgent["Code Writer Agent"]
        TwoAgent --> CodeExecutorAgent["Code Executor Agent"]
        CodeWriterAgent --> |"Generate Code"| CodeExecutorAgent
        CodeExecutorAgent --> |"Execute & Return Results"| CodeWriterAgent
    end

    subgraph "Multi-Agent System"
        MultiAgent --> MainGCM["Main Group Chat Manager"]
        MainGCM --> ChatAgent["Chat Agent"]
        MainGCM --> CodeGCM["Code Group Chat Manager"]
        MainGCM --> HumanProxy["Human Proxy Agent"]
        
        CodeGCM --> CWA_Multi["Code Writer Agent"]
        CodeGCM --> CEA_Multi["Code Executor Agent"]
    end
    
    subgraph "Execution Environment"
        CodeExecutorAgent --> H2OExecutor["H2OLocalCommandLineCodeExecutor"]
        CEA_Multi --> H2OExecutor
        H2OExecutor --> CodeSanitization["Code Sanitization"]
        H2OExecutor --> OutputGuardrails["Output Guardrails"]
        H2OExecutor --> ResourceLimits["Resource Limits"]
    end
    
    subgraph "Agent Tools"
        CodeWriterAgent --> AgentTools["Agent Tools"]
        CWA_Multi --> AgentTools
        
        AgentTools --> ImageAnalysis["Ask Question About Image"] 
        AgentTools --> MermaidRenderer["Mermaid Diagram Renderer"]
        AgentTools --> ImageGeneration["Image Generation"]
        AgentTools --> WebSearch["Web Search"]
        AgentTools --> DocumentQuery["Document Q&A"]
        AgentTools --> AiderCoder["Aider Code Assistant"]
        AgentTools --> AudioTrans["Audio Transcription"]
    end
    
    H2OExecutor --> |"Execution Results"| CodeExecutorAgent
    H2OExecutor --> |"Execution Results"| CEA_Multi
```

Sources:
- [openai_server/autogen_2agent_backend.py:1-320]()
- [openai_server/autogen_multi_agent_backend.py:1-210]()
- [openai_server/agent_prompting.py:12-199]()
- [openai_server/autogen_utils.py:52-197]()

## Agent Types

h2oGPT's agent system supports two primary configurations: a two-agent system and a multi-agent system. Each configuration is designed for different use cases and complexity levels.

### Two-Agent System

The two-agent system is the default configuration, consisting of two specialized agents:

1. **Code Writer Agent**: Generates code to solve tasks based on user queries
2. **Code Executor Agent**: Executes the code safely and returns results

This configuration is ideal for most tasks requiring code generation and execution. The agents work together in a turn-based conversation, with the Code Writer generating code and the Executor running it and providing feedback.

```mermaid
sequenceDiagram
    participant User
    participant CodeWriter as "Code Writer Agent"
    participant CodeExecutor as "Code Executor Agent"
    
    User->>CodeWriter: Submit Query
    activate CodeWriter
    CodeWriter->>CodeWriter: Plan approach
    CodeWriter->>CodeExecutor: Generate code block
    deactivate CodeWriter
    
    activate CodeExecutor
    CodeExecutor->>CodeExecutor: Sanitize code
    CodeExecutor->>CodeExecutor: Execute code
    CodeExecutor->>CodeExecutor: Check output for sensitive info
    CodeExecutor->>CodeWriter: Return execution results
    deactivate CodeExecutor
    
    activate CodeWriter
    CodeWriter->>CodeWriter: Analyze results
    CodeWriter->>CodeWriter: Refine approach if needed
    CodeWriter->>User: Provide final answer
    deactivate CodeWriter
```

Sources:
- [openai_server/autogen_2agent_backend.py:177-224]()
- [openai_server/autogen_utils.py:53-68]()
- [openai_server/agent_prompting.py:13-199]()

### Multi-Agent System

The multi-agent system expands on the two-agent concept by incorporating more specialized agents in a group chat configuration:

1. **Main Group Chat Manager**: Coordinates the overall conversation and agent selection
2. **Chat Agent**: Specializes in natural language responses without code generation
3. **Code Group Chat Manager**: Manages a subgroup containing:
   - Code Writer Agent: Generates code
   - Code Executor Agent: Executes code safely
4. **Human Proxy Agent**: Represents the user in the group chat

This configuration is suitable for more complex tasks that may require a mix of coding and non-coding responses.

```mermaid
sequenceDiagram
    participant User
    participant HumanProxy as "Human Proxy Agent"
    participant MainGCM as "Main Group Chat Manager"
    participant ChatAgent as "Chat Agent"
    participant CodeGCM as "Code Group Chat Manager"
    participant CodeWriter as "Code Writer Agent"
    participant CodeExecutor as "Code Executor Agent"
    
    User->>HumanProxy: Submit Query
    HumanProxy->>MainGCM: Forward Query
    
    MainGCM->>MainGCM: Select appropriate agent
    
    alt Task requires code
        MainGCM->>CodeGCM: Forward task
        CodeGCM->>CodeWriter: Request code
        CodeWriter->>CodeExecutor: Generate code block
        CodeExecutor->>CodeWriter: Return execution results
        CodeWriter->>CodeGCM: Provide solution
        CodeGCM->>MainGCM: Return solution
    else Task is general knowledge
        MainGCM->>ChatAgent: Forward task
        ChatAgent->>MainGCM: Provide response
    end
    
    MainGCM->>HumanProxy: Return solution
    HumanProxy->>User: Final response
```

Sources:
- [openai_server/autogen_multi_agent_backend.py:76-149]()
- [openai_server/autogen_agents.py:5-209]()

## Code Execution Environment

The code execution environment is a critical component of the agent system, providing secure execution of generated code. The `H2OLocalCommandLineCodeExecutor` class extends AutoGen's `LocalCommandLineCodeExecutor` with additional security features.

### Security Features

The code execution environment includes multiple layers of security:

1. **Code Sanitization**: Prevents execution of dangerous operations such as:
   - File deletion or modification
   - System command execution
   - Network access control
   - Environment variable access
   - Package installation restrictions

2. **Output Guardrails**: Prevents sensitive information from being returned:
   - Scans for API keys and credentials
   - Checks for environment variable values
   - Filters out potentially sensitive outputs

3. **Resource Limits**:
   - Memory usage restrictions
   - Stream length limitations
   - Execution timeout controls
   - Tool usage frequency limits

```mermaid
flowchart TD
    subgraph "Code Execution Flow"
        CodeBlock["Code Block"] --> |"Submit"| Executor["H2OLocalCommandLineCodeExecutor"]
        
        Executor --> CodeSanitize["Code Sanitization"]
        CodeSanitize --> DangerCheck{"Contains\nDangerous\nOperations?"}
        
        DangerCheck -->|"Yes"| RejectCode["Reject Code"]
        DangerCheck -->|"No"| ExecSetup["Setup Execution"]
        
        ExecSetup --> FileCheck["Extract Filename"]
        FileCheck --> CreateFile["Create File"]
        CreateFile --> RunCode["Execute Code"]
        
        RunCode --> OutputCheck["Check Output"]
        OutputCheck --> SensitiveCheck{"Contains\nSensitive\nData?"}
        
        SensitiveCheck -->|"Yes"| FilterOutput["Filter/Block Output"]
        SensitiveCheck -->|"No"| ReturnResults["Return Results"]
    end

    subgraph "Security Patterns"
        RejectCode --- ShellPatterns["Shell Patterns:\n- rm, sudo, chmod\n- curl | bash\n- Command substitution"]
        RejectCode --- PythonPatterns["Python Patterns:\n- os.system, subprocess\n- eval, exec\n- __import__\n- API keys"]
    end
```

Sources:
- [openai_server/autogen_utils.py:53-643]()
- [openai_server/test_autogen_utils.py:9-461]()

## Agent Tools

The agent system provides a variety of tools that expand the capabilities of agents beyond simple code execution. These tools are made available to agents through system prompts and helper functions.

### Available Tools

1. **Image Analysis**: Allows agents to analyze and describe images
2. **Mermaid Diagram Renderer**: Helps agents create diagrams using Mermaid syntax
3. **Image Generation**: Enables creation of images from text descriptions
4. **Web Search**: Provides access to search engines and web content
5. **Document Q&A**: Lets agents query documents provided by users
6. **Audio Transcription**: Transcribes audio files to text
7. **Aider Code Assistant**: Helper for modifying existing codebases

```mermaid
flowchart LR
    subgraph "Tool Integration"
        Agent["Agent"] --> |"Uses"| ToolHelpers["Tool Helpers"]
        
        ToolHelpers --> |"Register"| AskQuestionImage["ask_question_about_image"]
        ToolHelpers --> |"Register"| MermaidRenderer["mermaid_renderer"]
        ToolHelpers --> |"Register"| ImageGen["image_generation"]
        ToolHelpers --> |"Register"| WebSearch["web_search"]
        ToolHelpers --> |"Register"| DocumentQA["ask_question_about_documents"]
        ToolHelpers --> |"Register"| AudioTrans["audio_transcription"]
        ToolHelpers --> |"Register"| AiderCoder["aider_code_generation"]
        
        AskQuestionImage --> |"API Call"| VisionAPI["Vision API"]
        ImageGen --> |"API Call"| GenAPI["Image Generation API"]
        WebSearch --> |"API Call"| SearchAPI["Search API"]
        AudioTrans --> |"API Call"| STTAPI["Speech-to-Text API"]
    end
    
    subgraph "Tool Usage Flow"
        AgentTools["Agent System Prompt"] --> |"Includes"| ToolDocumentation["Tool Documentation"]
        ToolDocumentation --> |"Instructs"| CodeWriter["Code Writer Agent"]
        CodeWriter --> |"Generate"| ToolUsageCode["Tool Usage Code"]
        ToolUsageCode --> |"Execute"| ToolExecution["Tool Execution"]
        ToolExecution --> |"Results"| AgentAnalysis["Agent Analysis"]
    end
```

Sources:
- [openai_server/agent_prompting.py:375-435]()
- [openai_server/agent_tools/driverless_ai_data_science.py:10-660]()
- [openai_server/agent_utils.py:190-408]()

### Tool Configuration and Registration

Tools are registered in the system through helper functions that generate usage instructions based on environment variables and available APIs. The tools are then made available to agents via their system prompts.

```mermaid
sequenceDiagram
    participant AP as "agent_prompting.py"
    participant E as "Environment Variables"
    participant OC as "OpenAI Client"
    participant SP as "System Prompt"
    
    AP->>E: Check for tool-specific env vars
    AP->>OC: Check for available models
    
    alt Vision API Available
        AP->>SP: Add ask_question_about_image helper
    end
    
    alt Image Gen API Available
        AP->>SP: Add image_generation helper
    end
    
    alt Audio API Available
        AP->>SP: Add audio_transcription helper
    end
    
    alt Search API Available
        AP->>SP: Add web_search helper
    end
    
    AP->>SP: Add mermaid_renderer helper
    AP->>SP: Add aider_coder helper
```

Sources:
- [openai_server/agent_prompting.py:375-435]()
- [openai_server/agent_prompting.py:543-563]()

## Agent Prompting System

The agent prompting system is responsible for creating the system messages that guide agent behavior. It's a crucial component that determines how agents interpret and respond to user queries.

### System Prompt Structure

The agent system prompt for the Code Writer Agent is highly structured and includes:

1. **General Instructions**: Basic guidance for the agent
2. **Query Understanding Instructions**: How to interpret user queries
3. **Code Generation Instructions**: Rules for generating code
4. **Task Solving Instructions**: Steps for solving problems
5. **Reasoning Instructions**: Approach for reasoning tasks
6. **Tool Documentation**: How to use available tools

```mermaid
flowchart TD
    subgraph "System Prompt Generation"
        SP["agent_system_prompt()"] --> |"Generate"| SystemMessage["System Message"]
        
        SystemMessage --> QueryUnderstanding["Query Understanding\nInstructions"]
        SystemMessage --> CodeGen["Code Generation\nInstructions"]
        SystemMessage --> TaskSolving["Task Solving\nInstructions"]
        SystemMessage --> Reasoning["Reasoning\nInstructions"]
        SystemMessage --> ToolDocs["Tool Documentation"]
        
        QueryUnderstanding --> CodeDecision["When to use code"]
        CodeGen --> CodeFormat["Code formatting rules"]
        CodeGen --> CodeAvoid["Code patterns to avoid"]
        TaskSolving --> StepByStep["Step-by-step approach"]
        Reasoning --> Verification["Solution verification"]
        ToolDocs --> ToolUsage["Tool usage examples"]
    end
    
    subgraph "Context Preparation"
        CP["get_chat_doc_context()"] --> Context["Document Context"]
        
        Context --> DocumentFiles["Document Files"]
        Context --> Images["Image Files"]
        Context --> ChatHistory["Chat History"]
        
        DocumentFiles --> FilePaths["File Paths"]
        Images --> ImgMetadata["Image Metadata"]
    end
```

Sources:
- [openai_server/agent_prompting.py:13-199]()
- [openai_server/agent_prompting.py:209-372]()

### Agent Behavior Configuration

The agent system can be configured with different accuracy levels that affect tool usage limits and agent behavior:

| Accuracy Level | Description | Tool Usage | Planning |
|---------------|-------------|------------|----------|
| Quick | Fastest results with minimal verification | Severely limited (1 per tool) | Disabled |
| Basic | Basic verification and quality checks | Limited (2-3 per tool) | Disabled |
| Standard | Balanced approach with verification | Reasonable limits (5 per tool) | Model dependent |
| Maximum | Highest quality with thorough verification | Minimal limits (10+ per tool) | Enabled |

Sources:
- [openai_server/autogen_2agent_backend.py:102-137]()

## Agent Interaction with h2oGPT

The agent system integrates with the broader h2oGPT system through the OpenAI-compatible API interface. This enables seamless usage of agents through standard API calls.

```mermaid
sequenceDiagram
    participant C as "Client"
    participant API as "OpenAI-Compatible API"
    participant BE as "Backend"
    participant AB as "Agent Backend"
    participant AS as "Agent System"
    participant FS as "File System"
    
    C->>API: POST /v1/chat/completions
    Note over API: Request with use_agent=true
    
    API->>BE: Process request
    BE->>AB: Forward to agent backend
    
    AB->>AS: Initialize agent system
    AS->>AS: Set up agents
    AS->>AS: Process query
    
    loop Agent Interaction
        AS->>AS: Generate and execute code
        AS->>FS: Save output files
    end
    
    AS->>AB: Return results and files
    AB->>BE: Process files
    
    BE->>API: Format response
    API->>C: Return response with file_ids
```

Sources:
- [openai_server/openai_client.py:451-649]()
- [openai_server/agent_utils.py:190-340]()

## Agent Execution Flow

The complete flow from user query to agent response involves multiple steps across different components:

```mermaid
flowchart TD
    subgraph "User Interaction"
        Query["User Query"] --> OAPI["OpenAI API Request"]
        OAPI --> AgentBackend["Agent Backend"]
    end
    
    subgraph "Agent Setup"
        AgentBackend --> AgentType{"Agent Type?"}
        AgentType -->|"2-Agent"| TwoAgent["run_autogen_2agent()"]
        AgentType -->|"Multi-Agent"| MultiAgent["run_autogen_multi_agent()"]
        
        TwoAgent --> ExecutorSetup["Set up Code Executor"]
        TwoAgent --> SystemPrompt["Generate System Prompt"]
        TwoAgent --> AgentInitialize["Initialize Agents"]
        
        MultiAgent --> MExecutorSetup["Set up Code Executor"]
        MultiAgent --> MSystemPrompt["Generate System Prompt"]
        MultiAgent --> MAgentInitialize["Initialize Agents"]
    end
    
    subgraph "Agent Execution"
        AgentInitialize --> InitiateChat["Initiate Chat"]
        MAgentInitialize --> MInitiateChat["Initiate Group Chat"]
        
        InitiateChat --> AgentInteraction["Agent Interaction Loop"]
        MInitiateChat --> MAgentInteraction["Multi-Agent Interaction"]
        
        AgentInteraction --> Results["Results & Files"]
        MAgentInteraction --> MResults["Results & Files"]
    end
    
    subgraph "Result Processing"
        Results --> ProcessFiles["Process Files"]
        MResults --> MProcessFiles["Process Files"]
        
        ProcessFiles --> FileIDs["Generate File IDs"]
        MProcessFiles --> MFileIDs["Generate File IDs"]
        
        FileIDs --> Response["Format Response"]
        MFileIDs --> MResponse["Format Response"]
    end
    
    Response --> UserOutput["Return to User"]
    MResponse --> UserOutput
```

Sources:
- [openai_server/autogen_2agent_backend.py:13-320]()
- [openai_server/autogen_multi_agent_backend.py:14-210]()
- [openai_server/agent_utils.py:190-340]()

## Security and Guardrails

The h2oGPT agent system implements comprehensive security measures to ensure safe code execution and prevent potential misuse.

### Code Execution Guardrails

The code execution environment uses multiple security layers:

1. **Pattern-Based Sanitization**: Blocks code containing dangerous patterns:
   - Shell commands: `rm`, `sudo`, `chmod`, piping to `bash`, etc.
   - Python functions: `os.system()`, `subprocess`, `eval()`, `exec()`, etc.
   - Network operations: Starting servers, sending emails, etc.
   - Environmental access: Environment variables, system information, etc.

2. **Resource Limits**:
   - Memory usage caps (default: 16GB)
   - Stream length restrictions (default: 4096 characters)
   - Execution timeout limits

3. **Sensitive Data Protection**:
   - Output scanning for API keys and credentials
   - Environment variable value filtering
   - Blocking of protected tokens and identifiers

```mermaid
flowchart TD
    subgraph "Security Layers"
        CodeInput["Code Input"] --> PreCheck["Pre-Execution Checks"]
        PreCheck --> ShellPatterns["Shell Pattern Detection"]
        PreCheck --> PythonPatterns["Python Pattern Detection"]
        PreCheck --> SensitiveTokens["Sensitive Token Detection"]
        
        ShellPatterns --> |"Dangerous Patterns"| Block["Block Execution"]
        PythonPatterns --> |"Dangerous Patterns"| Block
        SensitiveTokens --> |"Sensitive Data"| Block
        
        PreCheck --> |"Safe Code"| Execute["Execute Code"]
        Execute --> OutputCheck["Post-Execution Checks"]
        OutputCheck --> EnvVarCheck["Environment Variable Check"]
        OutputCheck --> APIKeyCheck["API Key Detection"]
        OutputCheck --> SensitiveOutputCheck["Sensitive Output Check"]
        
        EnvVarCheck --> |"Contains Values"| FilterOutput["Filter Output"]
        APIKeyCheck --> |"Contains Keys"| FilterOutput
        SensitiveOutputCheck --> |"Contains Sensitive Data"| FilterOutput
        
        FilterOutput --> SafeOutput["Safe Output"]
        OutputCheck --> |"Safe Output"| SafeOutput
    end
```

Sources:
- [openai_server/autogen_utils.py:120-196]()
- [openai_server/autogen_utils.py:528-642]()
- [openai_server/test_autogen_utils.py:9-461]()

### Tool Usage Controls

The agent system implements controls on tool usage frequency:

1. **Hard Limits**: Maximum number of times a tool can be used
2. **Soft Limits**: Warnings when tool usage exceeds recommended limits
3. **Accuracy Level Controls**: Different limits based on selected accuracy level

Sources:
- [openai_server/autogen_utils.py:436-526]()
- [openai_server/autogen_2agent_backend.py:102-137]()

## Integration with AutoGen Framework

The h2oGPT agent system extends the Microsoft AutoGen framework with custom components and security enhancements.

### Custom Components

The system extends several AutoGen classes:

1. **H2OCodeBlock**: Extends `CodeBlock` with execution control
2. **H2OLocalCommandLineCodeExecutor**: Extends `LocalCommandLineCodeExecutor` with enhanced security
3. **H2OConversableAgent**: Extends `ConversableAgent` with h2oGPT-specific functionality
4. **H2OGroupChatManager**: Extends AutoGen's group chat components

```mermaid
classDiagram
    class CodeBlock {
        +code: str
        +language: str
    }
    
    class LocalCommandLineCodeExecutor {
        +execute_code()
        +sanitize_command()
    }
    
    class ConversableAgent {
        +initiate_chat()
        +send()
        +receive()
    }
    
    class GroupChatManager {
        +initiate_chat()
        +group_chat()
    }
    
    class H2OCodeBlock {
        +code: str
        +language: str
        +execute: bool
    }
    
    class H2OLocalCommandLineCodeExecutor {
        +execute_code()
        +sanitize_command()
        +text_guardrail()
        +output_guardrail()
        +truncate_output()
        +update_agent_tool_usages()
    }
    
    class H2OConversableAgent {
        +initiate_chat()
        +send()
        +receive()
        +h2ogpt_extensions()
    }
    
    class H2OGroupChatManager {
        +initiate_chat()
        +group_chat()
        +h2ogpt_extensions()
    }
    
    CodeBlock <|-- H2OCodeBlock
    LocalCommandLineCodeExecutor <|-- H2OLocalCommandLineCodeExecutor
    ConversableAgent <|-- H2OConversableAgent
    GroupChatManager <|-- H2OGroupChatManager
```

Sources:
- [openai_server/autogen_utils.py:53-68]()
- [openai_server/autogen_utils.py:59-87]()
- [openai_server/autogen_agents.py:5-209]()

## Conclusion

The h2oGPT Agent System provides a flexible, secure framework for executing code and using tools to solve complex tasks. By integrating with the AutoGen framework and adding robust security measures, it enables powerful agent capabilities while maintaining safety and control.

Key strengths of the system include:

1. **Flexibility**: Support for both simple 2-agent and complex multi-agent configurations
2. **Security**: Comprehensive code sanitization and output guardrails
3. **Tool Integration**: Rich set of tools extending agent capabilities
4. **Configuration Options**: Adjustable accuracy levels and behavior settings

The agent system represents a significant enhancement to h2oGPT's capabilities, enabling complex task solving beyond standard LLM chat interfaces.

---

