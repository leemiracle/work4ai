<!-- source: DeepWiki mcp.deepwiki.com · repo smol-ai/developer · page 1 Smol Developer Overview · fetched 2026-11-19 -->

# Smol Developer Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [readme.md](readme.md)

</details>



This document provides an introduction to the Smol Developer system, explaining its purpose, architecture, and capabilities. Smol Developer is an AI-powered code generation tool that transforms natural language prompts into fully functional codebases.

For information about installation and setup, see [Installation and Setup](#2). For detailed usage instructions, see [Usage Modes](#3).

## What is Smol Developer?

Smol Developer is a "junior developer" agent (aka `smol dev`) that scaffolds entire codebases from product specifications provided in natural language. It's designed as a human-centric tool for coherent whole program synthesis, allowing developers to quickly bootstrap projects from high-level descriptions.

The system follows a philosophy of "engineering with prompts, rather than prompt engineering," enabling developers to iteratively refine code generation through natural language interaction.

```mermaid
graph TD
    A["Natural Language Prompt"] --> B["Smol Developer"]
    B --> C["Complete Codebase"]
    
    subgraph "Key Capabilities"
        D["Whole Program Synthesis"]
        E["Multi-file Coherence"]
        F["API Implementation"]
        G["Human-in-the-loop Refinement"]
    end
```

Sources: [readme.md:14-23]()

## Core Value Proposition

Smol Developer replaces rigid, one-shot project starters (like `create-react-app`) with a flexible system that can generate codebases for virtually any technology stack or use case. It allows developers to:

1. Scaffold an entire codebase from a natural language product specification
2. Integrate code generation capabilities into their own applications

Unlike traditional code generation tools, Smol Developer maintains coherence across multiple files and properly implements dependencies, creating working applications rather than disconnected code snippets.

Sources: [readme.md:18-25]()

## System Architecture

Smol Developer employs a three-phase architecture to transform natural language prompts into complete codebases:

```mermaid
flowchart TD
    subgraph "Smol Developer Pipeline"
        A["Natural Language Prompt"] --> B["Planning Phase"]
        B --> C["File Path Specification Phase"]
        C --> D["Code Generation Phase"]
        D --> E["Generated Codebase"]
    
        subgraph "Planning Phase"
            B --> B1["Generate shared dependencies"]
            B1 --> B2["Create shared_deps.md"]
        end
        
        subgraph "File Path Specification Phase"
            C --> C1["Determine file structure"]
            C1 --> C2["Generate list of files"]
        end
        
        subgraph "Code Generation Phase"
            D --> D1["For each file path"]
            D1 --> D2["Generate code content"]
            D2 --> D3["Write to file"]
        end
    end
```

Sources: [readme.md:86-103]()

### 1. Planning Phase

In this initial phase, Smol Developer analyzes the user's prompt and creates a coherent plan for the codebase. It identifies the shared dependencies across files, ensuring that the generated code will work together as a complete system. The output of this phase is stored in a `shared_deps.md` file.

### 2. File Path Specification Phase

Based on the plan and shared dependencies, Smol Developer determines what files need to be created. It generates a list of file paths that will form the structure of the codebase.

### 3. Code Generation Phase

For each file in the specified list, Smol Developer generates the actual code content. It ensures that each file adheres to the shared dependencies established in the planning phase, maintaining consistency across the entire codebase.

Sources: [readme.md:90-103]()

## Usage Modes

Smol Developer offers three distinct ways to use its code generation capabilities:

```mermaid
graph TD
    subgraph "Smol Developer Usage Modes"
        A["User"] --> B["Git Repo Mode"]
        A --> C["Library Mode"]
        A --> D["API Mode"]
        
        B --> B1["main.py"]
        B1 --> B2["Generated Files in Local Directory"]
        
        C --> C1["smol_dev Python Package"]
        C1 --> C2["Custom Applications"]
        
        D --> D1["Agent Protocol API"]
        D1 --> D2["Remote Clients"]
    end
```

Sources: [readme.md:27-162]()

### 1. Git Repo Mode

In this mode, users interact with Smol Developer directly through the command line, using the `main.py` script:

```
python main.py "a HTML/JS/CSS Tic Tac Toe Game"
```

This approach allows for human-in-the-loop development, where the user iteratively refines the prompt based on the generated code.

Sources: [readme.md:29-75](), [main.py:11-50]()

### 2. Library Mode

Smol Developer can be imported as a Python package (`smol_dev`) and integrated into other applications:

```python
from smol_dev.prompts import plan, specify_file_paths, generate_code_sync

prompt = "a HTML/JS/CSS Tic Tac Toe Game"
shared_deps = plan(prompt)
file_paths = specify_file_paths(prompt, shared_deps)

for file_path in file_paths:
    code = generate_code_sync(prompt, shared_deps, file_path)
    # Do something with the generated code
```

This mode enables developers to embed Smol Developer's capabilities within their own tools and workflows.

Sources: [readme.md:75-104](), [main.py:3-5]()

### 3. API Mode

Smol Developer can be run as an API server using the Agent Protocol standard, allowing remote clients to request code generation:

```
curl --request POST \
  --url http://localhost:8000/agent/tasks \
  --header 'Content-Type: application/json' \
  --data '{
	"input": "Write simple script in Python. It should write '\''Hello world!'\'' to hi.txt"
}'
```

This mode is suitable for integrating Smol Developer into larger systems or providing code generation as a service.

Sources: [readme.md:106-162]()

## Code to System Mapping

The following diagram maps the high-level system concepts to their actual code implementations:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt"]
        H["Generated Codebase"]
    end
    
    subgraph "Code Entity Space"
        B["plan()"]
        C["specify_file_paths()"]
        D["generate_code_sync()"]
        E["main()"]
        F["smol_dev.prompts"]
        G["smol_dev.utils"]
    end
    
    A --> E
    E --> B
    B --> C
    C --> D
    D --> H
    
    B --> F
    C --> F
    D --> F
    E --> G
```

Sources: [main.py:3-5](), [main.py:46-50](), [readme.md:86-103]()

## Internal Workflow

This diagram details the internal workflow of Smol Developer, showing how it processes user prompts into code:

```mermaid
sequenceDiagram
    participant User
    participant MainPy as "main.py"
    participant Plan as "plan()"
    participant FilePathSpec as "specify_file_paths()"
    participant CodeGen as "generate_code_sync()"
    participant OpenAI as "OpenAI API"
    participant Filesystem as "File System"
    
    User->>MainPy: Provide prompt
    
    MainPy->>Plan: Pass prompt
    Plan->>OpenAI: Request planning
    OpenAI-->>Plan: Return shared dependencies
    Plan-->>MainPy: Return shared dependencies
    
    MainPy->>FilePathSpec: Pass prompt and shared dependencies
    FilePathSpec->>OpenAI: Request file paths
    OpenAI-->>FilePathSpec: Return file paths
    FilePathSpec-->>MainPy: Return file paths
    
    loop For each file path
        MainPy->>CodeGen: Pass prompt, shared dependencies, file path
        CodeGen->>OpenAI: Request code generation
        OpenAI-->>CodeGen: Return generated code
        CodeGen-->>MainPy: Return generated code
        MainPy->>Filesystem: Write code to file
    end
    
    MainPy-->>User: Complete codebase
```

Sources: [readme.md:86-103](), [main.py:46-50]()

## Key Innovations

Smol Developer incorporates several innovative approaches to code generation:

| Innovation | Description | Implementation |
|------------|-------------|----------------|
| Markdown-based Prompting | Uses Markdown to mix natural language and code examples in prompts | All prompt interfaces |
| Shared Dependencies Planning | Creates a plan for shared dependencies before generating individual files | `plan()` function |
| Copy and Paste Programming | Allows pasting API examples and error messages into prompts for correction | Human-in-the-loop workflow |
| Multi-file Coherence | Ensures consistent naming and dependencies across multiple generated files | `shared_deps.md` approach |
| Low Activation Energy for APIs | Makes it easy to implement unfamiliar APIs without studying documentation | Leverages LLM knowledge |

Sources: [readme.md:202-225]()

## Limitations and Future Directions

While powerful, Smol Developer has some limitations:

1. **Generation Time**: Currently takes 2-4 minutes to generate a program with GPT-4, even with parallelization
2. **Context Window Constraints**: Could benefit from larger context windows to incorporate API documentation
3. **Environment Dependencies**: Current system doesn't handle installing its own dependencies

Future directions being explored include:

- File-specific prompt extensions
- Bootstrapping prompts from existing codebases
- Self-healing capabilities through error detection
- Alternative LLM backends
- Git integration for branch-based generation

Sources: [readme.md:229-254]()

## Relationship to Other Wiki Pages

For more detailed information about specific aspects of Smol Developer, see:

- [Core Architecture](#1.1) - Detailed explanation of the three-phase architecture
- [Installation and Setup](#2) - Instructions for installing and configuring the system
- [Usage Modes](#3) - Comprehensive documentation on the three usage modes
- [Examples](#5) - Sample applications created with Smol Developer

Sources: [readme.md:164-189]()

---

