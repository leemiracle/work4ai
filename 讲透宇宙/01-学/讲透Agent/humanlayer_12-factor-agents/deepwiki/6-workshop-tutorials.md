<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/12-factor-agents · page 6 Workshop Tutorials · fetched 2026-11-13 -->

# Workshop Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [workshops/2025-05-17/.gitignore](workshops/2025-05-17/.gitignore)
- [workshops/2025-05-17/walkthrough.md](workshops/2025-05-17/walkthrough.md)
- [workshops/2025-05-17/walkthrough.yaml](workshops/2025-05-17/walkthrough.yaml)
- [workshops/2025-05/sections/01-cli-and-agent/README.md](workshops/2025-05/sections/01-cli-and-agent/README.md)
- [workshops/2025-05/sections/11-humanlayer-approval/README.md](workshops/2025-05/sections/11-humanlayer-approval/README.md)
- [workshops/2025-05/sections/final/README.md](workshops/2025-05/sections/final/README.md)
- [workshops/2025-05/walkthrough.md](workshops/2025-05/walkthrough.md)
- [workshops/2025-05/walkthrough.yaml](workshops/2025-05/walkthrough.yaml)
- [workshops/2025-05/walkthrough/06-agent.baml](workshops/2025-05/walkthrough/06-agent.baml)
- [workshops/2025-07-16/walkthrough/05-agent.py](workshops/2025-07-16/walkthrough/05-agent.py)
- [workshops/2025-07-16/walkthrough/07-agent.py](workshops/2025-07-16/walkthrough/07-agent.py)
- [workshops/2025-07-16/walkthrough_python_enhanced.yaml](workshops/2025-07-16/walkthrough_python_enhanced.yaml)

</details>



The Workshop Tutorials system provides hands-on, step-by-step tutorials for learning 12-factor agent development through interactive coding experiences. This system generates educational content in multiple formats (Jupyter notebooks, TypeScript projects) from declarative YAML configurations, enabling learners to build agents from scratch while following best practices.

For implementation details of specific agent patterns, see [Implementation Guide](#5). For development tooling beyond tutorials, see [Development Tools](#4).

## Purpose and Scope

The workshop system transforms educational content from high-level specifications into executable, interactive tutorials. It supports both Python (via Jupyter notebooks for Google Colab) and TypeScript (via project scaffolding) implementations, ensuring learners can follow the 12-factor methodology in their preferred environment.

Key capabilities:
- **Multi-format generation**: From single YAML specifications to multiple output formats like Markdown and IPYNB [workshops/2025-05/walkthrough.yaml:4-18](), [workshops/2025-07-16/walkthrough_python_enhanced.yaml:3-4]().
- **Interactive execution**: Notebooks and projects that learners can run and modify.
- **Progressive complexity**: Structured learning path from "Hello World" to full agents with human-in-the-loop integration [workshops/2025-05/walkthrough.yaml:28-293]().
- **Environment simulation**: Testing infrastructure that mimics production deployment environments.

## Workshop System Architecture

The architecture bridges high-level tutorial definitions with executable code entities, ensuring that every step in the natural language guide corresponds to a valid state in the code entity space.

```mermaid
graph TB
    subgraph "Natural Language Space (Tutorials)"
        A["walkthrough.yaml"] --> B["Chapter 0: Setup"]
        B --> C["Chapter 1: Loop"]
        C --> D["Chapter 2: Tools"]
    end
    
    subgraph "Code Entity Space (Implementation)"
        B --> B1["package.json / main.py"]
        C --> C1["agent_loop() / DetermineNextStep"]
        D --> D1["CalculatorTools / DoneForNow"]
    end

    subgraph "Generation & Delivery"
        B1 --> G["walkthroughgen_py.py"]
        C1 --> H["walkthrough.md / IPYNB"]
        G --> H
    end

    style A stroke-dasharray: 5 5
    style B1 font-family:monospace
    style C1 font-family:monospace
    style D1 font-family:monospace
```

**Sources:** [workshops/2025-05/walkthrough.yaml:1-19](), [workshops/2025-07-16/walkthrough_python_enhanced.yaml:1-5](), [workshops/2025-07-16/walkthrough/05-agent.py:4-75]()

## Content Configuration System

The workshop system uses YAML-driven configuration to define tutorial structure and progression. It maps conceptual "Steps" to specific file operations and shell commands.

```mermaid
graph LR
    subgraph "Tutorial Definition"
        S["sections[]"] -- "contains" --> ST["steps[]"]
    end
    
    subgraph "Code Actions"
        ST -- "file/fetch_file" --> F["src/index.ts / baml_src/agent.baml"]
        ST -- "command" --> CMD["npx baml-cli generate"]
        ST -- "run_main" --> EXE["agent_loop() execution"]
    end

    subgraph "Entity Mapping"
        F -- "defines" --> CL["class DoneForNow"]
        CMD -- "produces" --> BC["baml_client/"]
    end
```

**Sources:** [workshops/2025-05/walkthrough.yaml:19-133](), [workshops/2025-07-16/walkthrough_python_enhanced.yaml:5-132]()

## Python Workshop Tutorial

The Python workshop provides a complete Jupyter-based experience, optimized for Google Colab. It guides users through building a calculator agent that demonstrates the core 12-factor principles.

- **Structure**: A 7-chapter walkthrough defined in `walkthrough_python_enhanced.yaml` [workshops/2025-07-16/walkthrough_python_enhanced.yaml:6-136]().
- **Key Patterns**: Uses `agent_loop` with configurable serialization (JSON vs XML) [workshops/2025-07-16/walkthrough/07-agent.py:4-53]().
- **BAML Integration**: Demonstrates defining `DetermineNextStep` functions and `CalculatorTools` classes in `.baml` files [workshops/2025-05/walkthrough/06-agent.baml:1-19]().

For details, see [Python Workshop Tutorial](#6.1).

**Sources:** [workshops/2025-07-16/walkthrough/05-agent.py:4-77](), [workshops/2025-07-16/walkthrough/07-agent.py:4-104]()

## TypeScript Workshop Tutorial

The TypeScript workshop series (May 2025) covers the evolution from a bare repository to a production-ready agent with Express servers and HumanLayer integration.

- **CLI Interface**: Implements a `cli.ts` entry point to interact with the `agentLoop` [workshops/2025-05/walkthrough/01-cli.ts:255-274]().
- **Human-in-the-Loop**: Integrates the `humanlayer` SDK to handle approvals for sensitive operations like `divide` via email [workshops/2025-05/sections/11-humanlayer-approval/README.md:84-124]().
- **Tool Logic**: Moves from simple message responses to structured `tool_call` and `tool_response` events [workshops/2025-05/walkthrough/06-agent.baml:83-118]().

For details, see [TypeScript Workshop Tutorial](#6.2).

**Sources:** [workshops/2025-05/walkthrough.yaml:28-165](), [workshops/2025-05/walkthrough/01-agent.ts:303-326](), [workshops/2025-05/sections/11-humanlayer-approval/README.md:1-125]()

## Related Workshop Content

For specific tutorial implementations:
- Python/Jupyter tutorial details: [Python Workshop Tutorial](#6.1)
- TypeScript project tutorials: [TypeScript Workshop Tutorial](#6.2)

For underlying development infrastructure:
- BAML integration patterns: [BAML Integration](#5.1)
- Testing methodologies: [Testing and Validation](#4.3)
- Agent scaffolding: [Agent Templates and Scaffolding](#4.2)

---

