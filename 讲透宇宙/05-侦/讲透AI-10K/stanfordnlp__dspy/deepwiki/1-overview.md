<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/dspy · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs/api/utils/disable_litellm_logging.md](docs/docs/api/utils/disable_litellm_logging.md)
- [docs/docs/api/utils/enable_litellm_logging.md](docs/docs/api/utils/enable_litellm_logging.md)
- [docs/docs/faqs.md](docs/docs/faqs.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/docs/learn/optimization/optimizers.md](docs/docs/learn/optimization/optimizers.md)
- [docs/docs/learn/optimization/overview.md](docs/docs/learn/optimization/overview.md)
- [docs/docs/roadmap.md](docs/docs/roadmap.md)

</details>



## Purpose and Scope

This page provides a high-level introduction to DSPy, a framework for programming—rather than prompting—language models [README.md:7-18](). It covers the core philosophy, architectural layers, and high-level capabilities of the system. 

As a parent page, this overview introduces the fundamental pillars of DSPy and links to dedicated child pages for detailed exploration:
- **[Introduction & Core Concepts](#1.1)** — Explain DSPy's declarative programming model, the compile-then-run philosophy, and fundamental concepts like Signatures, Modules, and Optimizers.
- **[Use Cases & Applications](#1.2)** — Showcase common use cases like RAG, agents, classification, and multi-hop reasoning, with examples from the documentation [README.md:16]().
- **[Installation & Quick Start](#1.3)** — Guide users through installation via pip, basic configuration, and a simple first program [README.md:27-38]().
- **[Community & Resources](#1.4)** — Link to documentation site, Discord, GitHub, and explain the documentation system [README.md:9-18]().

**Sources:** [README.md:7-38]()

---

## What is DSPy?

DSPy (Declarative Self-improving Python) is a framework that enables **programming language models through compositional code** rather than manual prompt engineering [README.md:16-18](). The core philosophy distinguishes it from traditional prompting approaches by shifting from ad-hoc string manipulation to modular software engineering [README.md:16]().

| Traditional Prompting | DSPy Programming |
|----------------------|-----------------|
| Hand-crafted string templates | Declarative `Signature` definitions |
| Brittle, model-specific prompts | Portable, model-agnostic modules |
| Manual few-shot example curation | Automatic example synthesis via optimizers |
| Trial-and-error iteration | Metric-driven compilation |

The framework emphasizes writing compositional Python code and using optimizers to teach language models to deliver high-quality outputs [README.md:16-18](). For a deeper breakdown of the programming model, see [Introduction & Core Concepts](#1.1).

Title: "DSPy Compile-Then-Run Philosophy"
```mermaid
graph LR
    User["UserDefinesTask<br/>(dspy.Signature)"]
    Module["ModuleComposition<br/>(dspy.Module)"]
    Optimizer["OptimizationProcess<br/>(dspy.MIPROv2, dspy.GEPA)"]
    Runtime["RuntimeExecution<br/>(dspy.LM)"]
    
    User --> Module
    Module --> Optimizer
    Optimizer -->|"OptimizedArtifacts"| Runtime
    Module -.->|"DirectExecution"| Runtime
```

**Sources:** [README.md:7-18](), [docs/docs/faqs.md:10-22]()

---

## System Architecture

DSPy is organized into distinct layers responsible for different levels of abstraction, ranging from user-facing APIs and core programming abstractions down to execution engines and optimization algorithms.

Title: "Architectural Layers of DSPy"
```mermaid
graph TB
    subgraph UI["User Interface Layer"]
        API["dspy.__init__.py<br/>PublicAPI"]
        Settings["dspy.settings<br/>GlobalConfiguration"]
    end
    
    subgraph Core["Core Abstractions"]
        Sig["dspy.Signature<br/>TaskDefinition"]
        Mod["dspy.Module<br/>dspy.Predict, dspy.ChainOfThought"]
    end
    
    subgraph Exec["Execution Layer"]
        LM["dspy.LM<br/>LanguageModelClient"]
        Cache["DSPY_CACHE<br/>RequestCaching"]
    end
    
    subgraph Opt["Optimization System"]
        Eval["dspy.Evaluate<br/>MetricEvaluation"]
        Tel["dspy.teleprompt<br/>Optimizers"]
    end
    
    API --> Sig
    API --> Mod
    API --> Settings
    Mod --> LM
    LM --> Cache
    Tel --> Eval
    Tel --> Mod
```

For detailed architectural specifics, see the core architecture documentation.

**Sources:** [README.md:16-18](), [docs/docs/faqs.md:14-26]()

---

## Core Programming Model

DSPy programs are constructed around a few foundational abstractions:
1. **Signatures**: Declarative specifications of input and output roles for a task [docs/docs/faqs.md:22-23]().
2. **Modules**: Composable Python classes representing building blocks like `dspy.Predict` or `dspy.ChainOfThought` [docs/docs/faqs.md:22-23]().
3. **Optimizers**: Algorithms (formerly called teleprompters) that automatically tune prompts and weights based on user-defined evaluation metrics [docs/docs/learn/optimization/optimizers.md:5-9]().

For a full explanation of these concepts, see [Introduction & Core Concepts](#1.1).

**Sources:** [docs/docs/faqs.md:20-27](), [docs/docs/learn/optimization/optimizers.md:5-15]()

---

## Data Flow Through the System

The following diagram bridges natural language space to code entity space, illustrating how data flows from user-defined modules and datasets through optimization and runtime execution.

Title: "Data Flow from Program Definition to Execution"
```mermaid
flowchart TB
    subgraph Input["Code Entity Space"]
        UserMod["dspy.Module<br/>(ProgramStructure)"]
        UserSig["dspy.Signature<br/>(TaskInterface)"]
        TrainSet["dspy.Example[]<br/>(TrainingData)"]
    end
    
    subgraph Compile["Optimization Phase"]
        Boot["BootstrapFewShot<br/>GenerateTraces"]
        Eval["dspy.Evaluate<br/>MetricValidation"]
    end
    
    subgraph Runtime["Runtime Execution Space"]
        Format["Adapter.format()<br/>PromptConstruction"]
        LMCall["dspy.LM.__call__()<br/>ModelInference"]
        Parse["Adapter.parse()<br/>ResponseParsing"]
    end
    
    UserMod --> Boot
    UserSig --> Format
    TrainSet --> Boot
    Boot --> Eval
    Eval --> OptProg["OptimizedProgram"]
    
    OptProg --> Format
    Format --> LMCall
    LMCall --> Parse
    Parse --> Final["dspy.Prediction"]
```

**Sources:** [README.md:16-18](), [docs/docs/learn/optimization/optimizers.md:11-33]()

---

## High-Level Capabilities

DSPy supports a wide array of application domains and advanced execution patterns:
- **Modular Pipelines & RAG**: Build sophisticated retrieval-augmented generation and multi-hop reasoning loops [README.md:16-18]().
- **Automatic Optimization**: Systematically tune instructions and few-shot examples using optimizers like `dspy.MIPROv2`, `dspy.GEPA`, and `dspy.BootstrapFewShot` [docs/docs/learn/optimization/optimizers.md:40-64]().
- **Multi-Provider Integration**: Native support for various language model engines and providers with bundled native clients [README.md:40-42]().

To explore practical implementations, proceed to [Use Cases & Applications](#1.2).

**Sources:** [README.md:16-42](), [docs/docs/learn/optimization/optimizers.md:40-64]()

---

## Getting Started & Child Pages

To continue learning about DSPy, explore the following child sections and pages:
- **[Introduction & Core Concepts](#1.1)** — Declarative programming model and compile-then-run philosophy.
- **[Use Cases & Applications](#1.2)** — RAG, agents, classification, and multi-hop reasoning examples.
- **[Installation & Quick Start](#1.3)** — Pip installation, basic configuration, and first program [README.md:27-38]().
- **[Community & Resources](#1.4)** — Documentation site, Discord, GitHub, and community resources [README.md:9-18]().

**Sources:** [README.md:9-38](), [docs/docs/faqs.md:10-23]()

---

