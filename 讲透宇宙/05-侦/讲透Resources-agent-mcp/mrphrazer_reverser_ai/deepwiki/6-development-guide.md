<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/reverser_ai · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.json](plugin.json)
- [setup.py](setup.py)

</details>



This guide is designed for developers who want to extend or modify ReverserAI. It provides detailed information about the codebase structure, design principles, and guidelines for adding new features. For information about using ReverserAI as an end-user, see [Overview](#1) and [Installation and Setup](#1.1).

## Project Structure Overview

ReverserAI follows a modular architecture that separates core LLM functionality from tool-specific integration. This design enables extending the system to additional reverse engineering platforms beyond Binary Ninja.

```mermaid
graph TB
    subgraph "Project Structure"
        Root["ReverserAI Repository Root"]
        Root --> GPTFolder["gpt/"]
        Root --> BNFolder["binary_ninja/"]
        Root --> Scripts["scripts/"]
        Root --> Config["example_config.toml"]
        Root --> Setup["setup.py"]
        
        subgraph "GPT Module"
            GPTFolder --> Agent["agent.py<br>(LLM_Agent)"]
            GPTFolder --> FunctionNameGPT["function_name_gpt.py<br>(FunctionNameGPT)"]
        end
        
        subgraph "Binary Ninja Integration"
            BNFolder --> Plugin["plugin.py<br>(Plugin Registration)"]
            BNFolder --> Manager["binja_manager.py<br>(BinjaFunctionNameGPTManager)"]
            BNFolder --> Wrapper["function_name_gpt_wrapper.py<br>(FunctionNameGPTWrapper)"]
            BNFolder --> Tasks["bg_tasks.py<br>(Background Tasks)"]
            BNFolder --> Utils["utils.py<br>(BN Helper Functions)"]
        end
        
        subgraph "Scripts"
            Scripts --> Downloader["model_download.py"]
            Scripts --> Namer["gpt_function_namer.py"]
        end
    end
```

Sources: [README.md:136-146]()

### Core Modules

The codebase is organized into two main modules:

1. **GPT Module (`gpt/`)**: Contains generic LLM functionality, independent of any specific reverse engineering platform:
   - `agent.py`: Implements `LLM_Agent` for model initialization and inference
   - `function_name_gpt.py`: Implements `FunctionNameGPT` for generating function name suggestions

2. **Binary Ninja Integration (`binary_ninja/`)**: Contains Binary Ninja-specific integration:
   - `plugin.py`: Entry point for Binary Ninja plugin
   - `binja_manager.py`: Singleton manager for coordinating GPT operations
   - `function_name_gpt_wrapper.py`: Adapts GPT module to work with Binary Ninja
   - `bg_tasks.py`: Background task implementation for non-blocking UI operations
   - `utils.py`: Utility functions for Binary Ninja operations

3. **Scripts and Configuration**:
   - `scripts/model_download.py`: Tool for downloading model files
   - `scripts/gpt_function_namer.py`: Command-line interface for function naming
   - `example_config.toml`: Example configuration template

Sources: [README.md:136-146]()

## Key Components and Relationships

The following diagram illustrates the relationships between key classes in ReverserAI:

```mermaid
classDiagram
    class LLM_Agent {
        -model_identifier: str
        -model: llama_cpp.Llama
        +load_model()
        +query(prompt: str): str
    }
    
    class FunctionNameGPT {
        -llm_agent: LLM_Agent
        +suggest_name(hlil_str: str): str
        -build_prompt(hlil_str: str): str
        -filter_output(response: str): str
    }
    
    class BinjaFunctionNameGPTManager {
        -function_gpt: FunctionNameGPTWrapper
        -instance: BinjaFunctionNameGPTManager
        +get_instance(): BinjaFunctionNameGPTManager
        +get_function_name(func: Function): str
    }
    
    class FunctionNameGPTWrapper {
        -function_name_gpt: FunctionNameGPT
        +get_function_name(func: Function): str
        -extract_hlil(func: Function): str
    }
    
    class BackgroundTask {
        +run()
        +cancel()
    }
    
    class RenameFunctionTask {
        -func: Function
        -manager: BinjaFunctionNameGPTManager
        +run()
    }
    
    class RenameAllFunctionsTask {
        -manager: BinjaFunctionNameGPTManager
        -bv: BinaryView
        +run()
    }
    
    LLM_Agent <-- FunctionNameGPT
    FunctionNameGPT <-- FunctionNameGPTWrapper
    FunctionNameGPTWrapper <-- BinjaFunctionNameGPTManager
    BinjaFunctionNameGPTManager <-- RenameFunctionTask
    BinjaFunctionNameGPTManager <-- RenameAllFunctionsTask
    BackgroundTask <|-- RenameFunctionTask
    BackgroundTask <|-- RenameAllFunctionsTask
```

Sources: [README.md:136-146]()

## Development Environment Setup

To set up a development environment for ReverserAI:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/mrphrazer/reverser_ai.git
   cd reverser_ai
   ```

2. **Install dependencies**:
   ```bash
   pip3 install -r requirements.txt
   ```

3. **For development without installation**:
   - Add the repository to your Python path
   - Or install in development mode: `pip3 install -e .`

4. **Testing with Binary Ninja**:
   - Symlink the repository to your Binary Ninja plugins folder
   - Or develop directly in the plugins folder

Sources: [README.md:36-49](), [setup.py:1-22]()

## Extension Points

ReverserAI's modular design provides several extension points for developers who want to add new features or integrate with other platforms.

```mermaid
graph TB
    subgraph "Extension Points"
        EP["ReverserAI Extension Points"]
        
        EP --> Models["Add New LLM Models"]
        EP --> Platforms["Add Support for New Platforms"]
        EP --> Analysis["Add New Analysis Capabilities"]
        EP --> Interface["Extend User Interface"]
        
        Models --> ModelImpl["Implement in agent.py"]
        Platforms --> PlatformImpl["Create new platform/ folder"]
        Platforms --> WrapperImpl["Implement platform-specific wrapper"]
        Analysis --> AnalysisImpl["Add new GPT specialization"]
        Interface --> UIImpl["Extend platform UI integration"]
    end
```

Sources: [README.md:147-160]()

### Adding New LLM Models

To add support for a new LLM model:

1. Modify `agent.py` to add support for the new model
2. Update model download scripts to support fetching the new model
3. Add configuration options for the new model

### Supporting New Reverse Engineering Platforms

ReverserAI is designed to be extended to other platforms like IDA Pro and Ghidra:

1. Create a new platform-specific folder (e.g., `ida/` or `ghidra/`)
2. Implement platform-specific wrappers similar to `FunctionNameGPTWrapper`
3. Create appropriate platform integration code (plugins, scripts, etc.)

The diagram below illustrates the structure for extending to new platforms:

```mermaid
graph TB
    subgraph "Platform Extension Architecture"
        GPT["GPT Module<br>(Platform-Independent)"]
        
        GPT --> BN["Binary Ninja Integration"]
        GPT --> IDA["IDA Integration<br>(Future)"]
        GPT --> Ghidra["Ghidra Integration<br>(Future)"]
        
        subgraph "Common Components"
            GPT --> LLMAgent["LLM_Agent"]
            GPT --> FNameGPT["FunctionNameGPT"]
        end
        
        subgraph "Platform-Specific Components"
            BN --> BNWrapper["FunctionNameGPTWrapper"]
            BN --> BNManager["BinjaFunctionNameGPTManager"]
            
            IDA --> IDAWrapper["IDAFunctionNameGPTWrapper"]
            IDA --> IDAManager["IDAFunctionNameGPTManager"]
            
            Ghidra --> GhidraWrapper["GhidraFunctionNameGPTWrapper"]
            Ghidra --> GhidraManager["GhidraFunctionNameGPTManager"]
        end
    end
```

Sources: [README.md:8-9](), [README.md:27-33](), [README.md:157-158]()

## Adding New Features

When adding new features to ReverserAI, follow these general guidelines:

1. **Maintain modular design**: Keep platform-independent code separate from platform-specific code
2. **Use the existing patterns**: Follow the established patterns for components like background tasks and wrappers
3. **Consider performance**: Local LLM operations can be resource-intensive, so implement background processing

### Development Workflow

The typical workflow for implementing a new feature:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Core as Core GPT Module
    participant Platform as Platform Integration
    participant UI as User Interface
    
    Dev->>Core: 1. Implement core functionality
    Note over Core: Platform-independent logic
    Dev->>Platform: 2. Implement platform adapter
    Note over Platform: Connect core to platform API
    Dev->>Platform: 3. Add background task (if needed)
    Note over Platform: Prevent UI blocking
    Dev->>UI: 4. Add UI integration
    Note over UI: Register commands, menu items
    Dev->>Core: 5. Add configuration options
    Note over Dev, Core: Test across platforms
```

Sources: [README.md:136-146]()

### Adding New Analysis Capabilities

To add a new analysis capability (e.g., function description generation):

1. Create a new specialized GPT class in the `gpt/` folder (e.g., `function_description_gpt.py`)
2. Implement appropriate prompt engineering and output filtering
3. Create a platform-specific wrapper in the appropriate platform folder
4. Add configuration options and UI integration

### Example: Adding a New Background Task

Here's an example structure for adding a new background task in Binary Ninja:

```mermaid
graph TD
    subgraph "New Background Task Implementation"
        NewTask["New Background Task"]
        
        NewTask --> Inherit["1. Inherit from BackgroundTask"]
        Inherit --> Implement["2. Implement run() method"]
        Implement --> AddManager["3. Add to BinjaFunctionNameGPTManager"]
        AddManager --> Register["4. Register command in plugin.py"]
        Register --> Config["5. Add configuration if needed"]
    end
```

Sources: [README.md:136-146]()

## Contributing Guidelines

If you're interested in contributing to ReverserAI:

1. **Follow the existing code style**: Maintain consistency with the current codebase
2. **Document your changes**: Add appropriate comments and update documentation
3. **Test thoroughly**: Ensure your changes work across different environments
4. **Submit pull requests**: Follow standard GitHub workflow for contributions

### Coding Standards

- Use meaningful variable and function names
- Include docstrings for new functions and classes
- Avoid direct dependencies on specific platforms in core modules
- Implement proper error handling, especially for LLM operations

Sources: [README.md:147-160]()

## Future Development Areas

Based on the project's roadmap, these areas are prime candidates for future development:

1. **Enhanced LLM interaction**: Implementing more efficient interaction methods and parameters
2. **Network-based LLM hosting**: Adding support for remote LLM servers to overcome local hardware limitations
3. **Model fine-tuning**: Creating specialized models for reverse engineering tasks
4. **Extended functionality**: Adding code explanations, analysis, and bug detection capabilities
5. **Platform support**: Extending to IDA, Ghidra, and other reverse engineering tools

```mermaid
graph LR
    subgraph "Future Development Roadmap"
        Current["Current ReverserAI<br>Function Naming"]
        
        Current --> LLM["Enhanced LLM<br>Interaction"]
        Current --> Remote["Network-based<br>LLM Hosting"]
        Current --> Models["Fine-tuned<br>Models"]
        
        LLM --> NewFeatures["New Features"]
        Remote --> NewFeatures
        Models --> NewFeatures
        
        NewFeatures --> CodeExplain["Code<br>Explanation"]
        NewFeatures --> VulnDetect["Vulnerability<br>Detection"]
        NewFeatures --> TypeInference["Type<br>Inference"]
        
        Current --> Platforms["New Platform<br>Support"]
        Platforms --> IDA["IDA Pro"]
        Platforms --> Ghidra["Ghidra"]
    end
```

Sources: [README.md:147-160]()

---

