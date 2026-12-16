<!-- source: DeepWiki mcp.deepwiki.com · repo AntonOsika/gpt-engineer · page 5 Technical Reference · fetched 2026-11-13 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gpt_engineer/applications/cli/cli_agent.py](gpt_engineer/applications/cli/cli_agent.py)
- [gpt_engineer/applications/cli/main.py](gpt_engineer/applications/cli/main.py)
- [gpt_engineer/core/ai.py](gpt_engineer/core/ai.py)
- [gpt_engineer/core/base_agent.py](gpt_engineer/core/base_agent.py)
- [gpt_engineer/core/base_execution_env.py](gpt_engineer/core/base_execution_env.py)
- [gpt_engineer/core/base_memory.py](gpt_engineer/core/base_memory.py)
- [gpt_engineer/core/default/steps.py](gpt_engineer/core/default/steps.py)
- [gpt_engineer/core/preprompts_holder.py](gpt_engineer/core/preprompts_holder.py)
- [gpt_engineer/core/token_usage.py](gpt_engineer/core/token_usage.py)
- [gpt_engineer/tools/custom_steps.py](gpt_engineer/tools/custom_steps.py)
- [tests/applications/cli/test_cli_agent.py](tests/applications/cli/test_cli_agent.py)
- [tests/core/default/test_steps.py](tests/core/default/test_steps.py)

</details>



This technical reference provides detailed documentation of the core components that make up the gpt-engineer system. It covers the internal architecture, data structures, and key interfaces that enable AI-assisted code generation and improvement. For user-oriented documentation on how to use the system, see [User Guide](#3).

## 1. System Architecture Overview

The gpt-engineer system is designed around modular components that separate concerns for AI interaction, file processing, code generation, and execution. Here's an overview of the system architecture:

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class CliAgent {
        -ai: AI
        -memory: DiskMemory
        -execution_env: DiskExecutionEnv
        -code_gen_fn
        -process_code_fn
        -improve_fn
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class AI {
        +model_name: str
        +temperature: float
        +token_usage_log: TokenUsageLog
        +start(system, user, step_name) List[Message]
        +next(messages, prompt, step_name) List[Message]
    }
    
    class TokenUsageLog {
        +model_name: str
        +update_log(messages, answer, step_name) None
        +total_tokens() int
        +usage_cost() float
    }
    
    class BaseMemory {
        <<interface>>
        +__getitem__(key) str
        +__setitem__(key, val) None
    }
    
    class DiskMemory {
        +path: Path
        +__getitem__(key) str
        +__setitem__(key, val) None
        +log(key, val) None
    }
    
    class BaseExecutionEnv {
        <<interface>>
        +run(command, timeout) Tuple[str, str, int]
        +upload(files) BaseExecutionEnv
        +download() FilesDict
    }
    
    class DiskExecutionEnv {
        +upload(files) DiskExecutionEnv
        +download() FilesDict
        +run(command, timeout) Tuple[str, str, int]
    }
    
    class FilesDict {
        +__setitem__(key, value) None
        +to_chat() str
    }
    
    BaseAgent <|-- CliAgent
    CliAgent --> AI
    CliAgent --> DiskMemory
    CliAgent --> DiskExecutionEnv
    AI --> TokenUsageLog
    BaseMemory <|-- DiskMemory
    BaseExecutionEnv <|-- DiskExecutionEnv
    DiskExecutionEnv --> FilesDict
```

Sources: [gpt_engineer/applications/cli/cli_agent.py:36-101](). [gpt_engineer/core/ai.py:50-117](). [gpt_engineer/core/base_memory.py:1-16](). [gpt_engineer/core/base_agent.py:17-31](). [gpt_engineer/core/base_execution_env.py:8-42]().

## 2. Core Workflow

The workflow begins with the main CLI entry point, which processes user commands and orchestrates the code generation or improvement process.

```mermaid
flowchart TD
    A["CLI Entry (gpte)"] --> B["Load Environment"]
    B --> C["Create AI Interface"]
    C --> D["Load Prompt"]
    D --> E{"Improvement Mode?"}
    
    E -->|"No (New Code)"| F["Generate Code"]
    E -->|"Yes (Improve)"| G["Select Files"]
    
    F --> H["Generate Entrypoint"]
    H --> I["Execute Code"]
    
    G --> J["Apply Improvements"]
    J --> K["Compare Changes"]
    K --> L["Apply Changes"]
    
    I --> M["Return FilesDict"]
    L --> M
```

Sources: [gpt_engineer/applications/cli/main.py:70-560](). [gpt_engineer/applications/cli/cli_agent.py:152-232]().

## 3. AI Interface

The `AI` class is responsible for managing communication with language models like GPT-4, Claude, or local models. It handles conversation creation, message formatting, token tracking, and communication with LLM providers.

### 3.1 Message Flow

```mermaid
sequenceDiagram
    participant Client as "CliAgent"
    participant AI as "AI Class"
    participant LLM as "Language Model"
    participant TokenTracker as "TokenUsageLog"
    
    Client->>AI: start(system_prompt, user_prompt, step_name)
    Note over AI: Create initial messages
    AI->>LLM: backoff_inference(messages)
    Note over AI: Handle rate limiting with backoff
    LLM-->>AI: response
    AI->>TokenTracker: update_log(messages, response, step_name)
    AI-->>Client: messages with AI response
    
    Client->>AI: next(messages, prompt, step_name)
    Note over AI: Append new prompt to messages
    AI->>LLM: backoff_inference(messages)
    LLM-->>AI: response
    AI->>TokenTracker: update_log(messages, response, step_name)
    AI-->>Client: updated messages with AI response
```

### 3.2 AI Interface Implementation

The `AI` class provides methods to interact with language models:

- `start()`: Initiates a conversation with a system prompt and user message
- `next()`: Advances a conversation with new messages
- `backoff_inference()`: Handles LLM API calls with exponential backoff for rate limiting

The system supports multiple model providers:
- OpenAI (GPT-4, GPT-3.5)
- Azure OpenAI
- Anthropic (Claude)
- Open source models

### 3.3 Token Usage Tracking

Token usage is tracked using the `TokenUsageLog` class, which:

1. Counts tokens in messages and responses
2. Maintains a running total of tokens used
3. Calculates usage costs based on current pricing
4. Handles special token counting for multimodal content (like images)

```mermaid
classDiagram
    class TokenUsage {
        +step_name: str
        +in_step_prompt_tokens: int
        +in_step_completion_tokens: int
        +in_step_total_tokens: int
        +total_prompt_tokens: int
        +total_completion_tokens: int
        +total_tokens: int
    }
    
    class TokenUsageLog {
        -model_name: str
        -_cumulative_prompt_tokens: int
        -_cumulative_completion_tokens: int
        -_cumulative_total_tokens: int
        -_log: List[TokenUsage]
        -_tokenizer: Tokenizer
        +update_log(messages, answer, step_name) None
        +log() List[TokenUsage]
        +total_tokens() int
        +usage_cost() float
    }
    
    class Tokenizer {
        -model_name: str
        -_tiktoken_tokenizer
        +num_tokens(txt) int
        +num_tokens_from_messages(messages) int
        +num_tokens_for_base64_image(image_base64, detail) int
    }
    
    TokenUsageLog --> TokenUsage
    TokenUsageLog --> Tokenizer
```

Sources: [gpt_engineer/core/ai.py:50-379](). [gpt_engineer/core/token_usage.py:31-297]().

## 4. Agent System

The agent system is responsible for orchestrating the code generation and improvement process.

### 4.1 Agent Hierarchy

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class CliAgent {
        -memory: BaseMemory
        -execution_env: BaseExecutionEnv
        -ai: AI
        -code_gen_fn: CodeGenType
        -process_code_fn: CodeProcessor
        -improve_fn: ImproveType
        -preprompts_holder: PrepromptsHolder
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
        +with_default_config() CliAgent
    }
    
    BaseAgent <|-- CliAgent
```

### 4.2 Code Generation Process

The primary code generation steps handled by the agent are:

1. **Code Generation**: Transforms a natural language prompt into code files
2. **Entrypoint Generation**: Creates an executable entrypoint script for the code
3. **Code Execution**: Runs the generated code to verify functionality
4. **Improvement**: Applies improvements to existing code based on feedback

#### 4.2.1 Code Generation Functions

Several functions implement different code generation approaches:

| Function | Purpose | Mode |
|----------|---------|------|
| `gen_code` | Standard code generation | Default |
| `lite_gen` | Simplified generation with minimal prompting | Lite |
| `clarified_gen` | Interactive clarification before generation | Clarify |
| `self_heal` | Automatically fixes failed code | Self-healing |
| `improve_fn` | Applies improvements to existing code | Improve |

```mermaid
flowchart TD
    A["init(prompt)"] --> B["code_gen_fn(ai, prompt, memory, preprompts_holder)"]
    B --> C["gen_entrypoint(ai, prompt, files_dict, memory, preprompts_holder)"]
    C --> D["Combine files_dict & entrypoint"]
    D --> E["process_code_fn(ai, execution_env, files_dict, ...)"]
    E --> F["Return files_dict"]
    
    G["improve(files_dict, prompt)"] --> H["improve_fn(ai, prompt, files_dict, memory, preprompts_holder)"]
    H --> I["Return improved files_dict"]
```

Sources: [gpt_engineer/applications/cli/cli_agent.py:36-232](). [gpt_engineer/core/default/steps.py:63-397](). [gpt_engineer/tools/custom_steps.py:40-233]().

## 5. File Processing and Storage

The file processing and storage system handles how code is stored, parsed, and modified.

### 5.1 FilesDict

`FilesDict` is the core data structure that represents the collection of code files:

```mermaid
classDiagram
    class FilesDict {
        +__init__(d)
        +__getitem__(key) str
        +__setitem__(key, value) None
        +__contains__(key) bool
        +__iter__()
        +to_chat() str
        +to_log() str
        +to_dict() dict
    }
```

### 5.2 Memory System

The memory system provides persistence for code files and logs:

```mermaid
classDiagram
    class BaseMemory {
        <<interface>>
        +__getitem__(key) str
        +__setitem__(key, val) None
    }
    
    class DiskMemory {
        +path: Path
        +__getitem__(key) str
        +__setitem__(key, val) None
        +log(key, val) None
        +archive_logs() None
    }
    
    BaseMemory <|-- DiskMemory
```

### 5.3 Diff Processing

The improvement process uses diffs to represent changes to code:

```mermaid
flowchart TD
    A["AI Response"] --> B["parse_diffs(ai_response)"]
    B --> C["validate_and_correct(diffs)"]
    C --> D["apply_diffs(diffs, files_dict)"]
    D --> E["Updated files_dict"]
```

Sources: [gpt_engineer/core/default/steps.py:315-360](). [gpt_engineer/core/base_memory.py:1-16]().

## 6. Execution Environment

The execution environment handles running generated code to test functionality.

### 6.1 Execution Interface

```mermaid
classDiagram
    class BaseExecutionEnv {
        <<interface>>
        +run(command, timeout) Tuple[str, str, int]
        +popen(command) Popen
        +upload(files) BaseExecutionEnv
        +download() FilesDict
    }
    
    class DiskExecutionEnv {
        +upload(files) DiskExecutionEnv
        +download() FilesDict
        +run(command, timeout) Tuple[str, str, int]
        +popen(command) Popen
    }
    
    BaseExecutionEnv <|-- DiskExecutionEnv
```

### 6.2 Code Execution Process

```mermaid
sequenceDiagram
    participant Agent as "CliAgent"
    participant Exec as "DiskExecutionEnv"
    participant Files as "FilesDict"
    participant User as "User"
    
    Agent->>Exec: upload(files_dict)
    Agent->>User: Display entrypoint script
    User->>Agent: Approve execution
    Agent->>Exec: run("bash run.sh")
    Exec-->>Agent: stdout, stderr, returncode
    Agent->>User: Display execution results
```

Sources: [gpt_engineer/core/base_execution_env.py:8-42](). [gpt_engineer/core/default/steps.py:205-268]().

## 7. Prompt System

The prompt system manages the template prompts (preprompts) used to guide the LLM's code generation.

### 7.1 Preprompts Structure

```mermaid
classDiagram
    class PrepromptsHolder {
        +preprompts_path: Path
        +get_preprompts() Dict[str, str]
    }
    
    class Prompt {
        +text: str
        +image_urls: Optional[Dict[str, str]]
        +entrypoint_prompt: str
        +to_langchain_content() str
    }
    
    PrepromptsHolder --> DiskMemory
```

### 7.2 System Prompt Construction

The system constructs prompts for different operations:

```mermaid
flowchart TD
    A["setup_sys_prompt(preprompts)"] --> B["roadmap + generate + philosophy"]
    C["setup_sys_prompt_existing_code(preprompts)"] --> D["roadmap + improve + philosophy"]
    
    E["gen_code"] --> F["ai.start(setup_sys_prompt, prompt)"]
    G["improve_fn"] --> H["ai.next(setup_sys_prompt_existing_code, files_dict, prompt)"]
```

Sources: [gpt_engineer/core/preprompts_holder.py:7-29](). [gpt_engineer/core/default/steps.py:75-118]().

## 8. Main CLI Interface

The CLI interface is the primary entry point for users to interact with the system.

### 8.1 Command Structure

```mermaid
flowchart TD
    A["gpte command"] --> B["Parse Arguments"]
    B --> C["Configure AI"]
    C --> D{"Mode Selection"}
    
    D -->|"Default"| E["Generate New Code"]
    D -->|"-i/--improve"| F["Improve Existing Code"]
    D -->|"-l/--lite"| G["Lite Generation"]
    D -->|"-c/--clarify"| H["Clarify Requirements"]
    D -->|"-sh/--self-heal"| I["Self-Healing Mode"]
    
    E --> J["CliAgent.init()"]
    F --> K["File Selection"]
    K --> L["CliAgent.improve()"]
    G --> M["Configure lite_gen"]
    M --> J
    H --> N["Configure clarified_gen"]
    N --> J
    I --> O["Configure self_heal"]
    O --> J
```

### 8.2 CLI Parameter Summary

| Parameter | Flag | Description |
|-----------|------|-------------|
| `project_path` | (positional) | Path to the project directory |
| `model` | `-m/--model` | LLM model identifier |
| `temperature` | `-t/--temperature` | Controls randomness in LLM output |
| `improve_mode` | `-i/--improve` | Enable improvement mode |
| `lite_mode` | `-l/--lite` | Enable lite generation mode |
| `clarify_mode` | `-c/--clarify` | Enable clarification mode |
| `self_heal_mode` | `-sh/--self-heal` | Enable self-healing mode |
| `azure_endpoint` | `-a/--azure` | Azure OpenAI endpoint URL |
| `use_custom_preprompts` | `--use-custom-preprompts` | Use custom prompts |
| `prompt_file` | `--prompt_file` | Path to prompt file |
| `skip_file_selection` | `-s/--skip-file-selection` | Skip file selection in improve mode |

Sources: [gpt_engineer/applications/cli/main.py:281-425](). [gpt_engineer/applications/cli/main.py:432-557]().

## 9. Testing and Development

The system includes automated testing for core components.

### 9.1 Test Infrastructure

Tests are organized to match the component structure:

- Agent tests: Verify agent behavior and workflow
- Steps tests: Test individual steps like code generation and improvement
- CLI tests: Test command-line interface functionality

### 9.2 Mock Components

For testing, the system uses mock implementations of key components:

```mermaid
classDiagram
    class MockAI {
        +start(system, user, step_name) List[Message]
        +next(messages, prompt, step_name) List[Message]
    }
    
    class AI {
        +model_name: str
        +temperature: float
        +start(system, user, step_name) List[Message]
        +next(messages, prompt, step_name) List[Message]
    }
    
    AI <|-- MockAI
```

Sources: [tests/core/default/test_steps.py:79-334](). [tests/applications/cli/test_cli_agent.py:19-154]().

## 10. Integration Points

### 10.1 LLM Provider Integration

The system integrates with multiple LLM providers through a unified interface:

```mermaid
flowchart TD
    A["AI Interface"] --> B{"Provider Selection"}
    
    B -->|"OpenAI"| C["ChatOpenAI"]
    B -->|"Azure"| D["AzureChatOpenAI"]
    B -->|"Anthropic"| E["ChatAnthropic"]
    B -->|"Clipboard"| F["ClipboardAI"]
    
    C --> G["Language Model"]
    D --> G
    E --> G
    F --> H["Manual Copy/Paste Interface"]
```

### 10.2 File System Integration

The system integrates with the local file system through the `DiskMemory` and `DiskExecutionEnv` classes:

```mermaid
flowchart TD
    A["CLI Interface"] --> B["DiskMemory"]
    B --> C["Local File System"]
    A --> D["DiskExecutionEnv"]
    D --> E["Local Process Execution"]
    D --> C
```

Sources: [gpt_engineer/core/ai.py:330-379](). [gpt_engineer/applications/cli/main.py:456-465]().

---

