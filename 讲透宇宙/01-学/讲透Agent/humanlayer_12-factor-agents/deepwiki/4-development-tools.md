<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/12-factor-agents · page 4 Development Tools · fetched 2026-11-13 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/create-12-factor-agent/template/.gitignore](packages/create-12-factor-agent/template/.gitignore)
- [packages/create-12-factor-agent/template/baml_src/agent.baml](packages/create-12-factor-agent/template/baml_src/agent.baml)
- [packages/create-12-factor-agent/template/baml_src/tool_calculator.baml](packages/create-12-factor-agent/template/baml_src/tool_calculator.baml)
- [packages/create-12-factor-agent/template/package-lock.json](packages/create-12-factor-agent/template/package-lock.json)
- [packages/create-12-factor-agent/template/package.json](packages/create-12-factor-agent/template/package.json)
- [packages/create-12-factor-agent/template/src/agent.ts](packages/create-12-factor-agent/template/src/agent.ts)
- [packages/create-12-factor-agent/template/src/cli.ts](packages/create-12-factor-agent/template/src/cli.ts)
- [packages/create-12-factor-agent/template/src/index.ts](packages/create-12-factor-agent/template/src/index.ts)
- [packages/create-12-factor-agent/template/src/server.ts](packages/create-12-factor-agent/template/src/server.ts)
- [packages/create-12-factor-agent/template/src/state.ts](packages/create-12-factor-agent/template/src/state.ts)
- [packages/walkthroughgen/readme.md](packages/walkthroughgen/readme.md)
- [packages/walkthroughgen/src/cli.ts](packages/walkthroughgen/src/cli.ts)
- [packages/walkthroughgen/test/e2e/test-e2e.ts](packages/walkthroughgen/test/e2e/test-e2e.ts)
- [packages/walkthroughgen/test/utils/console-mock.ts](packages/walkthroughgen/test/utils/console-mock.ts)

</details>



This section covers the tools and utilities provided for building, testing, and documenting 12-factor agents. These development tools streamline the creation of reliable agent systems by providing scaffolding, documentation generation, and testing frameworks.

For information about implementing agents using these tools, see [Implementation Guide](#5). For workshop tutorials that demonstrate these tools in action, see [Workshop Tutorials](#6).

## Overview

The 12-factor agents project includes several development tools designed to support the complete agent development lifecycle:

```mermaid
graph TB
    subgraph "Development Tools Ecosystem"
        A["walkthroughgen CLI"]
        B["create-12-factor-agent Template"]
        C["Testing Frameworks"]
        D["BAML Integration"]
    end
    
    subgraph "Input Sources"
        E["walkthrough.yaml"]
        F["Template Files"]
        G["BAML Definitions"]
    end
    
    subgraph "Generated Outputs"
        H["Markdown Documentation"]
        I["Working Directories"]
        J["Agent Projects"]
        K["Test Suites"]
    end
    
    E --> A
    F --> B
    G --> D
    
    A --> H
    A --> I
    B --> J
    C --> K
    D --> J
```

**Development Tools Architecture**

Sources: [packages/walkthroughgen/src/cli.ts:1-594](), [packages/create-12-factor-agent/template/package.json:1-25](), [packages/walkthroughgen/test/e2e/test-e2e.ts:1-216]()

## Walkthroughgen Documentation System

The `walkthroughgen` tool generates comprehensive documentation and working project directories from YAML configuration files. It serves as the primary documentation generation system for the 12-factor agents methodology. For details, see [Walkthroughgen Tool](#4.1).

### Core Architecture

```mermaid
graph LR
    subgraph "CLI Interface"
        cli["cli()"]
        generate["generate command"]
    end
    
    subgraph "Data Processing"
        WalkthroughData["WalkthroughData interface"]
        Section["Section interface"]
        parseYAML["yaml.load()"]
    end
    
    subgraph "Content Generation"
        generateSectionMarkdown["generateSectionMarkdown()"]
        generateRichSectionMarkdown["generateRichSectionMarkdown()"]
        applyStepsToWorkingDir["applyStepsToWorkingDir()"]
        formatMinimalDiff["formatMinimalDiff()"]
    end
    
    subgraph "Output Targets"
        markdown["Markdown Files"]
        folders["Section Folders"]
        final["Final Project State"]
    end
    
    cli --> generate
    generate --> parseYAML
    parseYAML --> WalkthroughData
    WalkthroughData --> Section
    Section --> generateSectionMarkdown
    Section --> generateRichSectionMarkdown
    Section --> applyStepsToWorkingDir
    generateRichSectionMarkdown --> formatMinimalDiff
    generateSectionMarkdown --> markdown
    generateRichSectionMarkdown --> folders
    applyStepsToWorkingDir --> final
```

**Walkthroughgen Processing Pipeline**

Sources: [packages/walkthroughgen/src/cli.ts:7-37](), [packages/walkthroughgen/src/cli.ts:115-146](), [packages/walkthroughgen/src/cli.ts:148-207]()

### Key Data Structures

| Interface | Purpose | Key Fields |
|-----------|---------|------------|
| `WalkthroughData` | Top-level configuration | `title`, `text`, `sections`, `targets` |
| `Section` | Tutorial sections | `title`, `text`, `name`, `steps` |
| `Step` | Individual actions | `text`, `file`, `command`, `dir`, `results` |

The `targets` array supports multiple output formats, including `markdown` files and `folders` for section-by-section code states [packages/walkthroughgen/src/cli.ts:25-36]().

## Agent Templates and Scaffolding

The `create-12-factor-agent` template provides a complete starter project implementing the 12-factor agent patterns. For details, see [Agent Templates and Scaffolding](#4.2).

### Template Structure

```mermaid
graph TB
    subgraph "Template Project Layout"
        pkg["package.json"]
        git[".gitignore"] 
        src_dir["src/"]
        baml_dir["baml_src/"]
    end
    
    subgraph "Source Files"
        agent["src/agent.ts"]
        cli["src/cli.ts"]
        server["src/server.ts"]
        state["src/state.ts"]
        index["src/index.ts"]
    end
    
    subgraph "BAML Definitions"
        agent_baml["baml_src/agent.baml"]
        tools_baml["baml_src/tool_calculator.baml"]
    end
    
    subgraph "Core Classes"
        Thread["Thread class"]
        FileSystemThreadStore["FileSystemThreadStore class"]
        Event["Event interface"]
    end
    
    src_dir --> agent
    src_dir --> cli
    src_dir --> server
    src_dir --> state
    src_dir --> index
    
    baml_dir --> agent_baml
    baml_dir --> tools_baml
    
    agent --> Thread
    state --> FileSystemThreadStore
    agent --> Event
```

**Agent Template Architecture**

Sources: [packages/create-12-factor-agent/template/src/agent.ts:1-114](), [packages/create-12-factor-agent/template/src/state.ts:1-49](), [packages/create-12-factor-agent/template/baml_src/agent.baml:1-167]()

### Core Agent Components

The template implements key 12-factor agent patterns:

| Component | File | Key Functions | Purpose |
|-----------|------|---------------|---------|
| `Thread` | `src/agent.ts` | `serializeForLLM()`, `awaitingHumanResponse()` | Event sequence management [packages/create-12-factor-agent/template/src/agent.ts:8-47]() |
| `agentLoop()` | `src/agent.ts` | Main processing loop | Factor 8: Control flow [packages/create-12-factor-agent/template/src/agent.ts:89-114]() |
| `handleNextStep()` | `src/agent.ts` | Tool execution | Factor 1: Tool calls [packages/create-12-factor-agent/template/src/agent.ts:51-87]() |
| `FileSystemThreadStore` | `src/state.ts` | `create()`, `get()`, `update()` | Factor 5: State management [packages/create-12-factor-agent/template/src/state.ts:15-49]() |

## Testing and Validation

The development tools include comprehensive testing frameworks for both the tools themselves and generated agent projects. For details, see [Testing and Validation](#4.3).

### End-to-End Testing Framework

The `walkthroughgen` package includes a suite of E2E tests in `test-e2e.ts` that validate CLI behavior, markdown generation, and directory scaffolding [packages/walkthroughgen/test/e2e/test-e2e.ts:7-216]().

### BAML Testing Integration

The template includes BAML tests for validating LLM function behavior, ensuring the agent correctly identifies intents like `multiply` or `request_more_information` [packages/create-12-factor-agent/template/baml_src/agent.baml:61-166]().

```mermaid
graph TD
    subgraph "BAML Validation"
        HelloWorld["test HelloWorld"]
        MathOp["test MathOperation"]
        LongMath["test LongMath"]
    end
    
    subgraph "Assertions"
        intent_check["@@assert(intent, ...)"]
        msg_check["@@assert(answer, ...)"]
    end
    
    HelloWorld --> intent_check
    MathOp --> intent_check
    LongMath --> intent_check
    LongMath --> msg_check
```

**BAML Test Structure**

Sources: [packages/create-12-factor-agent/template/baml_src/agent.baml:61-130]()

---

