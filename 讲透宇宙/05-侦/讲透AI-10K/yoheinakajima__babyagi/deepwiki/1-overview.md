<!-- source: DeepWiki mcp.deepwiki.com · repo yoheinakajima/babyagi · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [babyagi/functionz/packs/default/ai_functions.py](babyagi/functionz/packs/default/ai_functions.py)
- [setup.py](setup.py)

</details>



BabyAGI is an experimental prototype framework for building self-building autonomous agents. It provides a system for registering, storing, managing, and executing functions from a database, with capabilities for AI-driven function generation and autonomous operation.

## Purpose and Scope

The purpose of BabyAGI is to create a simple yet powerful framework that can build itself. Its core philosophy is that "the optimal way to build a general autonomous agent is to build the simplest thing that can build itself."

This overview document covers:
- The high-level architecture of BabyAGI
- Core components and their interactions
- Basic usage patterns
- Key technologies

For detailed installation instructions, see [Installation and Configuration](#1.1). For explanations of key concepts and terminology, see [Key Concepts and Terminology](#1.2).

## System Architecture

### High-Level Architecture

BabyAGI is built around a function management framework called "functionz" that handles function registration, storage, execution, and dependency resolution. The system includes AI components for function generation and selection, agent systems for autonomous operation, and a web interface for user interaction.

```mermaid
graph TD
    A["BabyAGI Framework"] --> B["functionz Core"]
    B --> C["Function Registration & Management"]
    B --> D["Function Execution Engine"]
    B --> E["Dependency Resolution"]
    B --> F["Secret Key Management"]
    
    A --> G["Web Interface"]
    G --> H["Dashboard UI"]
    G --> I["API Endpoints"]
    
    A --> J["AI Components"]
    J --> K["LLM Integration"]
    J --> L["Function Generation"]
    J --> M["ReAct Agent"]
    
    K -.-> N["External APIs (OpenAI, etc.)"]
    
    B --> O["Database"]
    O --> P["Function Definitions"]
    O --> Q["Function Logs"]
    O --> R["Execution History"]
```

Sources: [setup.py:16-21](), [README.md:11-15]()

## Core Components

### functionz Framework

The core of BabyAGI is the `functionz` framework, which provides a structured way to register, store, manage, and execute functions. Functions are registered with metadata including descriptions, dependencies, and imports, enabling the system to automatically resolve dependencies and manage execution.

#### Function Registration and Management

Functions in BabyAGI can be registered using the `@register_function()` decorator, which allows for specifying metadata, dependencies, imports, and key dependencies.

```mermaid
flowchart LR
    A["Function Registration"] -->|"@register_function()"| B["Function Database"]
    C["Function Pack Loader"] -->|"load_functions()"| B
    D["Function Execution"] -->|"resolve dependencies"| B
    D -->|"execute"| E["Python Runtime"]
    
    F["Key Dependencies"] -->|"inject"| D
    G["Triggers"] -->|"execute after"| D
    
    H["Function Versioning"] -->|"manage versions"| B
```

Sources: [README.md:65-76](), [README.md:90-102]()

### AI Components

BabyAGI includes AI components that enable function generation, description writing, embedding generation, and function selection. These components leverage Language Learning Models (LLMs) to analyze requirements, generate code, and understand user input.

#### AI Function Generation System

The AI function generation system uses LLMs to analyze user descriptions, identify required functions, determine whether to use existing functions or create new ones, and generate code.

```mermaid
flowchart TD
    A["User Description"] --> B["generate_function_from_description"]
    
    B --> C["Fetch Existing Functions"]
    B --> D["Analyze Internal Functions"]
    B --> E["Determine Required External APIs"]
    B --> F["Handle API Documentation"]
    B --> G["Generate Final Function Code"]
    B --> H["Add Function to Database"]
    
    C -->|"provides context"| G
    D -->|"identifies reusable components"| G
    E -->|"identifies API needs"| F
    F -->|"provides API context"| G
    
    I["LLM Service"] -.->|"powers"| D
    I -.->|"powers"| E
    I -.->|"powers"| F
    I -.->|"powers"| G
    
    J["SerpAPI"] -.->|"search"| F
    K["Web Scraper"] -.->|"extract docs"| F
    
    G --> L["Generated Function"]
    L --> H
```

Sources: [babyagi/functionz/packs/default/ai_functions.py:1-262](), [README.md:202-218]()

### Agent Systems

BabyAGI includes experimental self-building agents that showcase autonomous function creation. These agents can determine whether to use existing functions or create new ones based on user input.

#### Agent Types

The system includes different agent types with different capabilities:

```mermaid
graph TD
    A["User Input"] --> B{"choose_or_create_function"}
    B -->|"existing function"| C["Execute Existing Function"]
    B -->|"new function needed"| D["generate_function_from_description"]
    D --> C
    
    E["react_agent"] --> F["Chain of Thought Reasoning"]
    F --> G["Function Execution"]
    G --> F
    
    H["Self-Build Agent"] --> I["Generate Synthetic Queries"]
    I --> B
    
    J["LLM Integration"] -.->|"powers"| B
    J -.->|"powers"| E
    J -.->|"powers"| H
```

Sources: [README.md:202-237]()

### Web Interface

BabyAGI provides a web-based dashboard for function management, execution monitoring, and secret key management. The dashboard visualizes function relationships and provides access to execution logs.

```mermaid
flowchart LR
    A["User"] --> B["Web Dashboard"]
    A --> C["API Endpoints"]
    
    B --> D["Function Management"]
    C --> D
    
    D --> E["Function Registry"]
    
    F["Function Execution"] --> G["Execution Logs"]
    F --> H["Trigger System"]
    
    E --> F
    H --> F
    
    I["LLM Services"] --> J["Function Generation"]
    J --> E
    
    K["AI Utilities"] --> L["Description Generation"]
    K --> M["Embedding Generation"]
    K --> N["Function Selection"]
    
    L --> E
    M --> E
    N --> F
```

Sources: [README.md:172-186]()

## Basic Usage

BabyAGI can be used to register, manage, and execute functions, as well as to generate new functions based on natural language descriptions.

### Simple Function Registration Example

```python
import babyagi

# Register a simple function
@babyagi.register_function()
def world():
    return "world"

# Register a function that depends on 'world'
@babyagi.register_function(dependencies=["world"])
def hello_world():
    x = world()
    return f"Hello {x}!"

# Execute the function
print(babyagi.hello_world())  # Output: Hello world!

# Run the dashboard
if __name__ == "__main__":
    app = babyagi.create_app('/dashboard')
    app.run(host='0.0.0.0', port=8080)
```

### Function with Metadata Example

```python
@babyagi.register_function(
    imports=["math"],
    dependencies=["circle_area"],
    key_dependencies=["openai_api_key"],
    metadata={
        "description": "Calculates the volume of a cylinder using the circle_area function."
    }
)
def cylinder_volume(radius, height):
    import math
    area = circle_area(radius)
    return area * height
```

Sources: [README.md:33-55](), [README.md:62-102]()

## Pre-loaded Function Packs

BabyAGI includes two pre-loaded function packs:

1. **Default Functions**:
   - Function execution, addition, updating, and retrieval
   - Key management for adding and retrieving secret keys
   - Trigger management
   - Log retrieval with optional filters

2. **AI Functions**:
   - AI description and embedding generation
   - Function selection based on natural language prompts

Sources: [README.md:188-197](), [babyagi/functionz/packs/default/ai_functions.py:1-262]()

## Self-Building Agents

BabyAGI includes two experimental self-building agents:

1. **Process User Input** (`process_user_input` in `code_writing_functions` pack):
   - Determines whether to use an existing function or generate new ones
   - Breaks down complex functions into smaller reusable components
   - Combines components into a final function

2. **Self Build** (`self_build` in `self_build` pack):
   - Takes a user description and generates distinct tasks
   - Processes each task with `process_user_input`
   - Creates new functions when existing ones don't suffice

Sources: [README.md:202-237]()

## Key Technologies

BabyAGI relies on several key technologies:

| Technology | Purpose |
|------------|---------|
| Flask | Web interface (dashboard and API) |
| LiteLLM | Interface with language models |
| Cytoscape.js | Visualization of function relationships |
| SQLite | Underlying database storage |
| Python's dynamic execution | Function management |

Sources: [babyagi/functionz/packs/default/ai_functions.py:4-14](), [README.md:33-42]()

## Summary

BabyAGI is an experimental framework for building self-building autonomous agents. Its core is a function framework called "functionz" that provides a structured way to register, store, manage, and execute functions. The system includes AI components for function generation and selection, agent systems for autonomous operation, and a web interface for user interaction.

The modular architecture allows the system to evolve by creating new functions that build upon existing ones, potentially leading to a self-improving system.

Sources: [README.md:11-15](), [setup.py:16-21]()

---

