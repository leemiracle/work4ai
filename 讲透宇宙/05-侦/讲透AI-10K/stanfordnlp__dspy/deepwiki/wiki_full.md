# Page: Overview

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

# Page: Introduction & Core Concepts

# Introduction & Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/utils/disable_litellm_logging.md](docs/docs/api/utils/disable_litellm_logging.md)
- [docs/docs/api/utils/enable_litellm_logging.md](docs/docs/api/utils/enable_litellm_logging.md)
- [docs/docs/faqs.md](docs/docs/faqs.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/docs/learn/index.md](docs/docs/learn/index.md)
- [docs/docs/learn/optimization/optimizers.md](docs/docs/learn/optimization/optimizers.md)
- [docs/docs/learn/optimization/overview.md](docs/docs/learn/optimization/overview.md)
- [docs/docs/learn/programming/language_models.md](docs/docs/learn/programming/language_models.md)
- [docs/docs/learn/programming/modules.md](docs/docs/learn/programming/modules.md)
- [docs/docs/learn/programming/overview.md](docs/docs/learn/programming/overview.md)
- [docs/docs/roadmap.md](docs/docs/roadmap.md)

</details>



This page explains DSPy's core philosophy and fundamental abstractions. It covers the framework's declarative programming paradigm for language models, the compile-then-run lifecycle, and the three primary constructs—Signatures, Modules, and Optimizers—that enable systematic development of reliable language model pipelines [docs/docs/learn/programming/overview.md:16-18](), [docs/docs/learn/optimization/optimizers.md:5-10]().

---

## Core Philosophy: Programming, Not Prompting

DSPy reframes language model interaction from ad-hoc prompt engineering to systematic program development. Instead of manually maintaining brittle string templates, developers write compositional Python code that declares what the system should accomplish [docs/docs/learn/programming/overview.md:5-10](). DSPy then automatically generates and optimizes the prompts and model weights needed to achieve high-quality outputs [docs/docs/learn/optimization/optimizers.md:5-10]().

### The Compile-Then-Run Model

DSPy introduces a compilation paradigm for language model programs, analogous to traditional programming and machine learning frameworks:

1.  **Write Declarative Code:** Define program structure using `dspy.Signature` [docs/docs/learn/programming/modules.md:18-18]() and `dspy.Module` [docs/docs/learn/programming/modules.md:7-13]().
2.  **Compile with Optimizer:** Run algorithmic optimizers to tune prompts or fine-tune weights based on a programmatic evaluation metric [docs/docs/learn/optimization/optimizers.md:5-10]().
3.  **Deploy Optimized Artifact:** Execute the compiled program in production. The DSPy runtime handles prompt construction, model calls, and structured parsing [docs/docs/learn/programming/overview.md:16-18]().

This separates the **declarative task logic** (what the system does) from the **optimized implementation** (how the specific LM is prompted or tuned) [docs/docs/learn/programming/overview.md:16-18]().

**Compile-Then-Run Workflow Diagram**

```mermaid
graph TB
    subgraph "Write Phase"
        W1["Define Signature: dspy.Signature"]
        W2["Implement Module: dspy.Module"]
        W3["Test Zero-Shot: dspy.Predict"]
    end
    
    subgraph "Compile Phase"
        C1["Prepare Data: dspy.Example"]
        C2["Define Metric: Callable[[Example, Prediction], float]"]
        C3["Run Optimizer: dspy.Optimizer"]
        C4["Save State: dump_state"]
    end
    
    subgraph "Run Phase"
        R1["Load Program: load_state"]
        R2["Serve Predictions: forward()"]
        R3["Monitor Execution: inspect_history"]
    end
    
    W1 --> W2
    W2 --> W3
    W3 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> R1
    R1 --> R2
    R2 --> R3
    
    R3 -.-> C1
```

**Sources:** [docs/docs/learn/index.md:7-15](), [docs/docs/learn/programming/overview.md:16-18](), [docs/docs/learn/optimization/optimizers.md:5-10]()

---

## The Three Core Abstractions

DSPy's architecture centers on three complementary abstractions that separate concerns and enable systematic development [docs/docs/faqs.md:16-18]().

**Natural Language to Code Entity Space Mapping**

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        TaskDescription["Task Specification & Objectives"]
        PromptLogic["Prompt Composition & Strategies"]
        PromptTuning["Prompt & Weight Improvement"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SigClass["dspy.Signature"]
        ModClass["dspy.Module"]
        OptClass["dspy.Optimizer"]
    end

    TaskDescription --> SigClass
    PromptLogic --> ModClass
    PromptTuning --> OptClass

    SigClass --> ModClass
    ModClass --> OptClass
    OptClass -.-> ModClass
```

**Sources:** [docs/docs/learn/programming/overview.md:16-18](), [docs/docs/learn/programming/modules.md:7-13](), [docs/docs/learn/optimization/optimizers.md:5-10]()

---

## Abstraction 1: Signatures

A **Signature** is a declarative specification of a task's input and output structure. It defines what fields the language model receives and what it should produce, along with optional descriptions and type constraints [docs/docs/learn/programming/modules.md:18-18]().

### Defining Signatures

Signatures can be expressed using two notations:

**String Notation** for concise definitions [docs/docs/learn/programming/modules.md:23-26]():
```python
classify = dspy.Predict("sentence -> sentiment: bool")
```

**Class Notation** for structured definitions with metadata and docstrings [docs/docs/learn/programming/modules.md:140-146]():
```python
class Classify(dspy.Signature):
    """Classify sentiment of a given sentence."""
    
    sentence: str = dspy.InputField()
    sentiment: Literal['positive', 'negative', 'neutral'] = dspy.OutputField()
```

### Key Components

| Component | Purpose | File Reference |
| :--- | :--- | :--- |
| `dspy.InputField` | Declares input parameters and descriptions | [docs/docs/learn/programming/modules.md:143-143]() |
| `dspy.OutputField` | Declares expected outputs and type constraints | [docs/docs/learn/programming/modules.md:144-145]() |
| Type Hints | Enforce output structure (e.g., `float`, `list[str]`) | [docs/docs/learn/programming/modules.md:101-101]() |

**Signature System Architecture**

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Task Definition Space"]
        InputSpec["Input Fields & Descriptions"]
        OutputSpec["Output Fields & Constraints"]
    end
    
    subgraph CodeEntitySpace["Signature Code Entities"]
        SigBase["dspy.Signature"]
        FieldInput["dspy.InputField"]
        FieldOutput["dspy.OutputField"]
    end
    
    InputSpec --> FieldInput
    OutputSpec --> FieldOutput
    FieldInput --> SigBase
    FieldOutput --> SigBase
```

**Sources:** [docs/docs/learn/programming/modules.md:18-160]()

---

## Abstraction 2: Modules

A **Module** is a building block for programs that use language models. Each built-in module abstracts a specific prompting or execution strategy (such as Chain of Thought or ReAct) and is generalized to handle any `dspy.Signature` [docs/docs/learn/programming/modules.md:7-13]().

### Core Module Types

| Module Class | Purpose | File Reference |
| :--- | :--- | :--- |
| `dspy.Predict` | Basic predictor; handles instructions and few-shot demonstrations | [docs/docs/learn/programming/modules.md:80-80]() |
| `dspy.ChainOfThought` | Teaches the LM to think step-by-step by injecting a reasoning field | [docs/docs/learn/programming/modules.md:82-82]() |
| `dspy.ReAct` | Agent loop that invokes external tools to fulfill a signature | [docs/docs/learn/programming/modules.md:84-84]() |
| `dspy.ProgramOfThought` | Generates code to be executed via a sandboxed interpreter | [docs/docs/learn/programming/modules.md:85-86]() |
| `dspy.RLM` | Recursive Language Model for exploring large contexts via a REPL | [docs/docs/learn/programming/modules.md:88-88]() |

**Module Hierarchy & Execution**

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Execution Strategy"]
        Strategy["Reasoning & Control Flow"]
    end
    
    subgraph CodeEntitySpace["Module Classes"]
        BaseMod["dspy.Module"]
        PredictMod["dspy.Predict"]
        CoTMod["dspy.ChainOfThought"]
        ReactMod["dspy.ReAct"]
        PotMod["dspy.ProgramOfThought"]
    end
    
    Strategy --> BaseMod
    BaseMod --> PredictMod
    BaseMod --> CoTMod
    BaseMod --> ReactMod
    BaseMod --> PotMod
```

**Sources:** [docs/docs/learn/programming/modules.md:7-95]()

---

## Abstraction 3: Optimizers

An **Optimizer** (formerly referred to as a teleprompter) is an algorithm that tunes the parameters of a DSPy program—specifically the prompts, instructions, few-shot demonstrations, and/or language model weights—to maximize a user-defined evaluation metric [docs/docs/learn/optimization/optimizers.md:5-10]().

### Optimization Strategies

*   **Few-Shot Bootstrapping:** Algorithms like `dspy.BootstrapFewShot` generate successful execution traces and select high-scoring demonstrations [docs/docs/learn/optimization/optimizers.md:46-46]().
*   **Instruction Optimization:** Algorithms like `dspy.MIPROv2` search the space of natural language instructions and few-shot examples using Bayesian optimization [docs/docs/learn/optimization/optimizers.md:59-60]().
*   **Reflective Prompt Evolution:** Algorithms like `dspy.GEPA` use reflection-based optimization to iteratively refine prompts based on execution trajectories [docs/docs/learn/optimization/optimizers.md:63-63]().

**Optimizer Compilation Flow**

```mermaid
graph TD
    subgraph Inputs["Optimizer Inputs"]
        Program["student: dspy.Module"]
        Metric["metric: Callable"]
        Data["trainset: list[dspy.Example]"]
    end
    
    subgraph CompilePhase["Optimization Engine"]
        Bootstrap["Bootstrap Execution Traces"]
        Propose["Propose Instructions & Demos"]
        Search["Evaluate Candidate Programs"]
    end
    
    subgraph Output["Optimizer Output"]
        Optimized["compiled_program: dspy.Module"]
    end
    
    Program --> Bootstrap
    Metric --> Bootstrap
    Data --> Bootstrap
    Bootstrap --> Propose
    Propose --> Search
    Search --> Optimized
```

**Sources:** [docs/docs/learn/optimization/optimizers.md:5-64]()

---

# Page: Use Cases & Applications

# Use Cases & Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/community/built-with-dspy.md](docs/docs/community/built-with-dspy.md)
- [docs/docs/community/community-resources.md](docs/docs/community/community-resources.md)
- [docs/docs/community/use-cases.md](docs/docs/community/use-cases.md)
- [docs/docs/production/index.md](docs/docs/production/index.md)
- [docs/docs/static/img/logos/aws.svg](docs/docs/static/img/logos/aws.svg)
- [docs/docs/static/img/logos/databricks-wordmark.svg](docs/docs/static/img/logos/databricks-wordmark.svg)
- [docs/docs/static/img/logos/databricks.svg](docs/docs/static/img/logos/databricks.svg)
- [docs/docs/static/img/logos/dropbox-wordmark.svg](docs/docs/static/img/logos/dropbox-wordmark.svg)
- [docs/docs/static/img/logos/dropbox.svg](docs/docs/static/img/logos/dropbox.svg)
- [docs/docs/static/img/logos/microsoft-ai.svg](docs/docs/static/img/logos/microsoft-ai.svg)
- [docs/docs/static/img/logos/nubank.svg](docs/docs/static/img/logos/nubank.svg)
- [docs/docs/stylesheets/extra.css](docs/docs/stylesheets/extra.css)
- [docs/docs/tutorials/agents/index.ipynb](docs/docs/tutorials/agents/index.ipynb)
- [docs/docs/tutorials/audio/index.ipynb](docs/docs/tutorials/audio/index.ipynb)
- [docs/docs/tutorials/classification_finetuning/index.ipynb](docs/docs/tutorials/classification_finetuning/index.ipynb)
- [docs/docs/tutorials/custom_module/index.ipynb](docs/docs/tutorials/custom_module/index.ipynb)
- [docs/docs/tutorials/custom_module/mlflow-tracing-custom-module.png](docs/docs/tutorials/custom_module/mlflow-tracing-custom-module.png)
- [docs/docs/tutorials/customer_service_agent/index.ipynb](docs/docs/tutorials/customer_service_agent/index.ipynb)
- [docs/docs/tutorials/customer_service_agent/mlflow-tracing-customer-service-agent.png](docs/docs/tutorials/customer_service_agent/mlflow-tracing-customer-service-agent.png)
- [docs/docs/tutorials/email_extraction/index.md](docs/docs/tutorials/email_extraction/index.md)
- [docs/docs/tutorials/email_extraction/mlflow-tracing-email-extraction.png](docs/docs/tutorials/email_extraction/mlflow-tracing-email-extraction.png)
- [docs/docs/tutorials/entity_extraction/index.ipynb](docs/docs/tutorials/entity_extraction/index.ipynb)
- [docs/docs/tutorials/games/index.ipynb](docs/docs/tutorials/games/index.ipynb)
- [docs/docs/tutorials/gepa_aime/index.ipynb](docs/docs/tutorials/gepa_aime/index.ipynb)
- [docs/docs/tutorials/gepa_aime/mlflow-tracing-gepa-aime.png](docs/docs/tutorials/gepa_aime/mlflow-tracing-gepa-aime.png)
- [docs/docs/tutorials/gepa_aime/mlflow-tracking-gepa-aime-optimization.png](docs/docs/tutorials/gepa_aime/mlflow-tracking-gepa-aime-optimization.png)
- [docs/docs/tutorials/gepa_facilitysupportanalyzer/index.ipynb](docs/docs/tutorials/gepa_facilitysupportanalyzer/index.ipynb)
- [docs/docs/tutorials/gepa_facilitysupportanalyzer/mlflow-tracing-gepa-support.png](docs/docs/tutorials/gepa_facilitysupportanalyzer/mlflow-tracing-gepa-support.png)
- [docs/docs/tutorials/gepa_papillon/index.ipynb](docs/docs/tutorials/gepa_papillon/index.ipynb)
- [docs/docs/tutorials/image_generation_prompting/index.ipynb](docs/docs/tutorials/image_generation_prompting/index.ipynb)
- [docs/docs/tutorials/math/index.ipynb](docs/docs/tutorials/math/index.ipynb)
- [docs/docs/tutorials/multihop_search/index.ipynb](docs/docs/tutorials/multihop_search/index.ipynb)
- [docs/docs/tutorials/rag/index.ipynb](docs/docs/tutorials/rag/index.ipynb)

</details>



This page showcases common use cases and application patterns in DSPy, demonstrating how the framework's core abstractions (`dspy.Signature`, `dspy.Module`, and teleprompters) apply to real-world AI tasks. Each use case includes architectural patterns, relevant modules, and code references from the documentation.

---

## Overview of DSPy Applications

DSPy supports a wide range of AI applications through its modular, composable architecture. The framework is in production at companies like **Shopify, Databricks, Dropbox, and AWS** [docs/docs/community/use-cases.md:1-14](). It excels at tasks that benefit from systematic prompt optimization and structured workflows, particularly:

- **Multi-step reasoning** (e.g., Multi-hop search) [docs/docs/tutorials/multihop_search/index.ipynb:7-11]().
- **Tool-augmented workflows** (e.g., ReAct agents) [docs/docs/tutorials/agents/index.ipynb:7-11]().
- **Structured metadata extraction** (e.g., Shopify's 550x cost reduction via GEPA) [docs/docs/community/use-cases.md:20-25]().
- **Domain-specific reasoning** (e.g., Math, Law, Medical reports) [docs/docs/community/use-cases.md:56-57]().

Sources: [docs/docs/community/use-cases.md:1-71](), [docs/docs/tutorials/rag/index.ipynb:7-11]()

---

## Mathematical Reasoning

### Overview
Mathematical reasoning involves solving quantitative problems through step-by-step logic. DSPy's `dspy.ChainOfThought` module is the standard for these tasks, as it forces the LM to produce a `reasoning` trace before the final `answer` [docs/docs/tutorials/math/index.ipynb:159-161]().

### Architecture Pattern
```mermaid
flowchart LR
    Input["question: str"] --> CoT["dspy.Predict(ChainOfThought)"]
    CoT --> Reasoning["reasoning: str"]
    CoT --> Answer["answer: str"]
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        CoT_Class["dspy.predict.chain_of_thought.ChainOfThought"]
        Sig["'question -> answer'"]
    end
    
    Sig -.configures.-> CoT_Class
```
**Diagram: Mathematical Reasoning Flow**

Sources: [docs/docs/tutorials/math/index.ipynb:1-162]()

### Example Implementation
The documentation demonstrates solving algebra questions from the MATH benchmark [docs/docs/tutorials/math/index.ipynb:101-131](). For high precision, `dspy.ChainOfThought` is initialized with a signature string or class to define the task structure [docs/docs/tutorials/math/index.ipynb:159-160]().

```python
module = dspy.ChainOfThought("question -> answer")
response = module(question="If x + y = 10 and x - y = 2, what is x?")
```

Sources: [docs/docs/tutorials/math/index.ipynb:1-162]()

---

## Retrieval-Augmented Generation (RAG)

### Overview
RAG systems enhance LM responses by retrieving relevant context from external knowledge bases. DSPy provides native integration for retrievers like `dspy.ColBERTv2` and `dspy.retrievers.Embeddings` [docs/docs/tutorials/rag/index.ipynb:11-12](), [docs/docs/tutorials/multihop_search/index.ipynb:153-162]().

### Architecture Pattern
```mermaid
flowchart TD
    Question["question: str"] --> Retriever["dspy.retrieve.retrieve.Retrieve"]
    Retriever --> Context["context: list[str]"]
    Context --> RAGModule["dspy.predict.chain_of_thought.ChainOfThought"]
    Question --> RAGModule
    RAGModule --> Response["response: str"]
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        ColBERT["dspy.retrieve.colbertv2_retriever.ColBERTv2"]
        ColBERT -.implements.-> Retriever
    end
```
**Diagram: RAG System Architecture**

Sources: [docs/docs/tutorials/rag/index.ipynb:1-220](), [docs/docs/tutorials/multihop_search/index.ipynb:153-162]()

### Implementation
A basic RAG module typically includes a retrieval step followed by a generation step using a signature like `context, question -> response` [docs/docs/tutorials/rag/index.ipynb:205-220]().

```python
import dspy
lm = dspy.LM('openai/gpt-4o-mini')
dspy.configure(lm=lm)
retriever = dspy.ColBERTv2(url='http://20.102.90.50:2017/wiki17_abstracts')
```

Sources: [docs/docs/tutorials/rag/index.ipynb:1-220]()

---

## Agent Systems & Fine-tuning

### Overview
Agents use tools and reasoning loops to solve complex tasks. DSPy's `dspy.ReAct` module implements this by consuming a signature and a list of tool functions [docs/docs/tutorials/agents/index.ipynb:192-205](), [docs/docs/tutorials/customer_service_agent/index.ipynb:13-21]().

### Architecture Pattern
```mermaid
flowchart TD
    Question["claim: str"] --> ReAct["dspy.predict.react.ReAct"]
    
    subgraph ReActLoop ["ReAct Loop"]
        ReAct --> Reason["Reasoning"]
        Reason --> Action["Action (Tool Call)"]
        Action --> Tool1["search_wikipedia"]
        Action --> Tool2["lookup_wikipedia"]
        Tool1 --> Observation["Observation"]
        Tool2 --> Observation
        Observation --> Reason
    end
    
    Reason --> Final["Final Answer"]
```
**Diagram: ReAct Agent Architecture**

Sources: [docs/docs/tutorials/agents/index.ipynb:1-205](), [docs/docs/tutorials/customer_service_agent/index.ipynb:9-21]()

### Fine-tuning Agents
DSPy allows optimizing the *language model weights* (fine-tuning) within a module. For example, an agent can be taught to play games by fine-tuning a small model like `gpt-4o-mini` using trajectories from a larger teacher model like `gpt-4o` [docs/docs/tutorials/games/index.ipynb:9-13](), [docs/docs/tutorials/games/index.ipynb:73-74](). This is often implemented via `dspy.BootstrapFinetune`.

Sources: [docs/docs/tutorials/games/index.ipynb:7-200]()

---

## Information & Entity Extraction

### Overview
Extraction tasks involve structuring unstructured text into specific fields. DSPy signatures can define multiple output fields or specific types to enforce structure, including `pydantic.BaseModel` for complex schemas [docs/docs/tutorials/entity_extraction/index.ipynb:143-146](), [docs/docs/tutorials/email_extraction/index.md:91-95]().

### Implementation Example
In email extraction, signatures are used to classify intent and extract entities like financial amounts or dates [docs/docs/tutorials/email_extraction/index.md:102-123]().

```python
class ClassifyEmail(dspy.Signature):
    """Classify the type and urgency of an email."""
    email_subject: str = dspy.InputField()
    email_body: str = dspy.InputField()
    email_type: EmailType = dspy.OutputField()
    urgency: UrgencyLevel = dspy.OutputField()
```

Sources: [docs/docs/tutorials/entity_extraction/index.ipynb:1-156](), [docs/docs/tutorials/email_extraction/index.md:64-145]()

---

## Multi-Hop Reasoning

### Overview
Multi-hop reasoning requires sequential steps where the output of one step informs the next, such as generating new search queries based on previously retrieved context [docs/docs/tutorials/multihop_search/index.ipynb:7-11]().

### Architecture Pattern
```mermaid
flowchart TD
    Claim["claim: str"] --> QueryGen["dspy.Predict(QueryGenSig)"]
    QueryGen --> Search1["dspy.retrieve.retrieve.Retrieve"]
    Search1 --> Context1["Context 1"]
    Context1 --> QueryGen2["dspy.Predict(QueryGenSig)"]
    QueryGen2 --> Search2["dspy.retrieve.retrieve.Retrieve"]
    Search2 --> Context2["Context 2"]
    Context2 --> Final["dspy.ChainOfThought(AnswerSig)"]
    Final --> Answer["answer"]
```
**Diagram: Multi-Hop Retrieval Flow**

Sources: [docs/docs/tutorials/multihop_search/index.ipynb:1-230](), [docs/docs/tutorials/agents/index.ipynb:84-107]()

---

## Production Deployment

### Lightweight & Production-Grade Options
DSPy programs can be deployed as REST APIs using FastAPI or managed through MLflow for versioning and tracking [docs/docs/tutorials/rag/index.ipynb:28-65]().

- **FastAPI:** Uses `dspy.asyncify` to convert programs for high-throughput async execution. `dspy.streamify` is used for streaming intermediate outputs.
- **MLflow:** Provides native integration for visualizing traces, logging models via `mlflow.dspy.log_model()`, and autologging [docs/docs/tutorials/rag/index.ipynb:58-63]().

### Serialization
Programs can be saved as state-only (JSON/Pickle) or as whole programs using `dspy.Module.save` and `dspy.Module.load` mechanisms.

Sources: [docs/docs/tutorials/rag/index.ipynb:28-65]()

---

# Page: Installation & Quick Start

# Installation & Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.internal_dspyai/internals/build-and-release.md](.github/.internal_dspyai/internals/build-and-release.md)
- [.github/.internal_dspyai/internals/release-checklist.md](.github/.internal_dspyai/internals/release-checklist.md)
- [.github/.internal_dspyai/pyproject.toml](.github/.internal_dspyai/pyproject.toml)
- [.github/.tmp/.generated-actions/run-pypi-publish-in-docker-container/action.yml](.github/.tmp/.generated-actions/run-pypi-publish-in-docker-container/action.yml)
- [README.md](README.md)
- [dspy/__metadata__.py](dspy/__metadata__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose & Scope
This page guides users through installing DSPy, configuring language model clients, and writing their first declarative language model program. It covers package prerequisites, installation options, global settings configuration, core execution flows, basic and typed signatures, introductory optimization, and installation verification.

---

## Prerequisites
DSPy requires:
- **Python 3.10 or higher** (up to 3.16). [pyproject.toml:16-16]()
- An API key for a supported language model provider (such as OpenAI or Anthropic) or a local model server.

Sources: [pyproject.toml:16-16]()

---

## Installation

### Basic Installation
Install the latest stable version of DSPy from PyPI:

```bash
pip install dspy
```

To install the latest development version directly from the repository main branch:

```bash
pip install git+https://github.com/stanfordnlp/dspy.git
```

This installs core dependencies including `pydantic` for schema validation, `orjson` for fast serialization, `diskcache` for automatic request caching, `cachetools`, and `gepa` for reflective optimization. [pyproject.toml:23-39]()

### Optional Dependencies
DSPy provides optional dependency extras for various integrations and toolchains:

| Feature | Installation Command | Purpose |
|---------|---------------------|---------|
| OpenAI | `pip install dspy[openai]` | OpenAI API integration. [pyproject.toml:42-42]() |
| Anthropic | `pip install dspy[anthropic]` | Anthropic client support. [pyproject.toml:43-43]() |
| Weaviate | `pip install dspy[weaviate]` | Weaviate vector database integration. [pyproject.toml:44-44]() |
| MCP | `pip install dspy[mcp]` | Model Context Protocol support. [pyproject.toml:45-45]() |
| Deno | `pip install dspy[deno]` | Sandboxed JavaScript/TypeScript execution. [pyproject.toml:46-46]() |
| LangChain | `pip install dspy[langchain]` | LangChain Core compatibility. [pyproject.toml:47-47]() |
| Optuna | `pip install dspy[optuna]` | Bayesian optimization for `MIPROv2`. [pyproject.toml:48-48]() |
| LiteLLM | `pip install dspy[litellm]` | LiteLLM compatibility layer. [pyproject.toml:50-53]() |

Sources: [pyproject.toml:23-77](), [README.md:27-38]()

---

## Configuration

### Configuration Architecture
DSPy utilizes a global configuration store (`dspy.settings`) to manage the default language model (`dspy.LM`) and associated execution parameters. The configuration bridges user declarations to underlying provider engines.

```mermaid
flowchart TB
    subcode["Code Entity Space"]
        UserScript["User Script"]
        LMClass["dspy.LM"]
        ConfigFunc["dspy.configure()"]
        GlobalSettings["dspy.settings"]
    end

    subnl["Natural Language & Provider Space"]
        ProviderAPI["Provider Endpoints (OpenAI, Anthropic, Local)"]
    end

    UserScript -->|"initializes"| LMClass
    UserScript -->|"invokes"| ConfigFunc
    ConfigFunc -->|"binds lm"| GlobalSettings
    LMClass -->|"dispatches requests"| ProviderAPI
```

**Configuration Architecture and Settings Flow**  
Sources: [pyproject.toml:30-30]()

### Setting Up Your Language Model
Initialize a model using the `dspy.LM` class and configure it globally with `dspy.configure`.

```python
import dspy

# Configure an OpenAI model
lm = dspy.LM("openai/gpt-4o-mini", api_key="YOUR_API_KEY")
dspy.configure(lm=lm)
```

Sources: [dspy/__metadata__.py:1-8]()

---

## Quick Start: Your First Program

### Execution Flow: Natural Language to Code Entity Space
DSPy translates declarative signatures into structured executions, mapping natural language specifications to programmatic module calls.

```mermaid
flowchart LR
    subcode["Code Entity Space"]
        Ex["dspy.Example"]
        Mod["dspy.ChainOfThought"]
        Sig["dspy.Signature"]
        Adp["ChatAdapter"]
        Engine["dspy.LM"]
        Pred["dspy.Prediction"]
    end

    subnl["Natural Language Space"]
        Q["User Question / Prompt Spec"]
        A["Generated Answer & Reasoning"]
    end

    Q -->|"wrapped in"| Ex
    Ex -->|"passed to"| Mod
    Mod -->|"evaluates"| Sig
    Sig -->|"formats via"| Adp
    Adp -->|"queries"| Engine
    Engine -->|"returns text"| Adp
    Adp -->|"parses into"| Pred
    Pred -->|"exposes"| A
```

**Data Flow from Natural Language Specification to Code Entities**  
Sources: [README.md:16-19]()

### Basic QA with Chain of Thought
```python
import dspy

# 1. Configure Language Model
dspy.configure(lm=dspy.LM("openai/gpt-4o-mini"))

# 2. Define Module with an inline Signature
qa = dspy.ChainOfThought("question -> answer")

# 3. Execute
response = qa(question="What is the capital of France?")

print(f"Reasoning: {response.reasoning}")
print(f"Answer: {response.answer}")
```

### Typed Signatures
For robust typing and schema validation, signatures can be defined as Python classes inheriting from `dspy.Signature`.

```python
class FactoidQA(dspy.Signature):
    """Answer questions with concise factual responses."""

    question: str = dspy.InputField()
    answer: str = dspy.OutputField(desc="between 1 and 5 words")

generate_answer = dspy.ChainOfThought(FactoidQA)
pred = generate_answer(question="What planet is closest to the Sun?")
print(pred.answer)
```

Sources: [README.md:16-19]()

---

## Advanced Quick Start: Optimization

DSPy allows programs to be compiled and optimized automatically against validation datasets and evaluation metrics.

### Simple Optimization Flow
```python
import dspy
from dspy.teleprompt import LabeledFewShot

# 1. Define training examples
trainset = [
    dspy.Example(question="What is 2 + 2?", answer="4").with_inputs("question")
]

# 2. Define program
program = dspy.Predict("question -> answer")

# 3. Compile with LabeledFewShot optimizer
optimizer = LabeledFewShot(k=1)
compiled_program = optimizer.compile(student=program, trainset=trainset)

# 4. Save compiled artifact
compiled_program.save("math_program.json")
```

### Defining a Metric
An optimizer relies on a scoring metric function to evaluate prediction quality.

```python
def accuracy_metric(example, prediction) -> float:
    return 1.0 if example.answer.strip() == prediction.answer.strip() else 0.0

evaluate = dspy.Evaluate(devset=trainset, metric=accuracy_metric)
score = evaluate(compiled_program)
print(f"Evaluation Score: {score}")
```

Sources: [pyproject.toml:23-39]()

---

## Testing Your Installation
Verify that DSPy is correctly initialized and communicating with backend engines and internal caching mechanisms (`diskcache`):

```python
import dspy
from dspy.__metadata__ import __version__

lm = dspy.LM("openai/gpt-4o-mini")
dspy.configure(lm=lm)

# Verify direct LM call and diskcache utility
result = lm("Confirm DSPy installation status.")
print(result)
print(f"Active DSPy Version: {__version__}")
```

Sources: [dspy/__metadata__.py:4-4](), [pyproject.toml:31-35]()

---

# Page: Community & Resources

# Community & Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/community/built-with-dspy.md](docs/docs/community/built-with-dspy.md)
- [docs/docs/community/community-resources.md](docs/docs/community/community-resources.md)
- [docs/docs/community/use-cases.md](docs/docs/community/use-cases.md)
- [docs/docs/production/index.md](docs/docs/production/index.md)
- [docs/docs/static/img/logos/aws.svg](docs/docs/static/img/logos/aws.svg)
- [docs/docs/static/img/logos/databricks-wordmark.svg](docs/docs/static/img/logos/databricks-wordmark.svg)
- [docs/docs/static/img/logos/databricks.svg](docs/docs/static/img/logos/databricks.svg)
- [docs/docs/static/img/logos/dropbox-wordmark.svg](docs/docs/static/img/logos/dropbox-wordmark.svg)
- [docs/docs/static/img/logos/dropbox.svg](docs/docs/static/img/logos/dropbox.svg)
- [docs/docs/static/img/logos/microsoft-ai.svg](docs/docs/static/img/logos/microsoft-ai.svg)
- [docs/docs/static/img/logos/nubank.svg](docs/docs/static/img/logos/nubank.svg)
- [docs/docs/stylesheets/extra.css](docs/docs/stylesheets/extra.css)
- [docs/docs/tutorials/build_ai_program/index.md](docs/docs/tutorials/build_ai_program/index.md)
- [docs/docs/tutorials/conversation_history/index.md](docs/docs/tutorials/conversation_history/index.md)
- [docs/docs/tutorials/core_development/index.md](docs/docs/tutorials/core_development/index.md)
- [docs/docs/tutorials/index.md](docs/docs/tutorials/index.md)
- [docs/docs/tutorials/jev_decisions/index.md](docs/docs/tutorials/jev_decisions/index.md)
- [docs/docs/tutorials/optimize_ai_program/index.md](docs/docs/tutorials/optimize_ai_program/index.md)
- [docs/docs/tutorials/rl_ai_program/index.md](docs/docs/tutorials/rl_ai_program/index.md)
- [docs/mkdocs.yml](docs/mkdocs.yml)

</details>



This page provides links to DSPy's official community channels, details the documentation system architecture, and catalogues the extensive ecosystem of production use cases, research, and community-maintained tools.

## Official Channels

DSPy maintains several primary hubs for development, support, and documentation. The project is led by Omar Khattab at Stanford and Databricks `[docs/docs/roadmap.md:36-36]()`.

| Channel | Purpose | Location |
|---------|---------|----------|
| **GitHub Repository** | Source code, issues, and PRs | [stanfordnlp/dspy](https://github.com/stanfordnlp/dspy) |
| **Discord Server** | Real-time support and research discussion | [Join Discord](https://discord.gg/XCGy2WDCQB) |
| **Documentation Site** | Official guides and API reference | [dspy.ai](https://dspy.ai) |

**Community Interaction Flow**

```mermaid
graph TD
    User["User"]
    
    subgraph "Official_Hubs"
        GitHub["GitHub Repository<br/>stanfordnlp/dspy"]
        Discord["Discord Community<br/>Q&A & Research"]
        Docs["dspy.ai<br/>Documentation Site"]
    end
    
    subgraph "Development_Lifecycle"
        Issues["Issues / Bug Reports"]
        PRs["Pull Requests"]
        Optimizers["Optimizers & Research<br/>dspy/teleprompt/"]
    end
    
    User --> GitHub
    User --> Discord
    User --> Docs
    
    GitHub --> Issues
    GitHub --> PRs
    Docs --> Optimizers
    Discord --> Optimizers
```

Sources: `[docs/docs/roadmap.md:11-13]()`, `[docs/README.md:1-1]()`

## Documentation System Architecture

The DSPy documentation is built using `MkDocs` with the `Material` theme `[docs/README.md:16-16]()`. It is designed for both human consumption and LLM-based development via a specialized `/llms.txt` file generated by `mkdocs-llmstxt` `[docs/README.md:77-79]()`.

### Build Configuration & Dependencies
The documentation pipeline relies on several technical components to bridge the gap between code and documentation:
- **mkdocstrings-python**: Extracts documentation directly from Python source code `[docs/requirements.txt:6-7]()`.
- **mkdocs-jupyter**: Renders `.ipynb` files, allowing tutorials to function as executable notebooks `[docs/requirements.txt:3-3]()`.
- **Static Generation**: The site is built into the `site` directory using `mkdocs build` `[docs/README.md:46-49]()`.
- **API Automation**: Two internal scripts, `generate_api_docs.py` and `generate_api_summary.py`, are used to index the codebase before the MkDocs build `[docs/README.md:32-35]()`.

### Documentation Source to Entity Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Guide["Conceptual Guides"]
        Tut["Hands-on Tutorials"]
        Case["Production Use Cases"]
    end

    subgraph "Code_Entity_Space"
        SIG["dspy.Signature"]
        MOD["dspy.Module"]
        OPT["dspy.teleprompt.Optimizer"]
        LM["dspy.LM"]
    end

    Guide -.-> SIG
    Guide -.-> MOD
    Tut -.-> OPT
    Tut -.-> LM
    Case -.-> MOD
```

Sources: `[docs/requirements.txt:1-10]()`, `[docs/README.md:16-55]()`, `[docs/vercel.json:1-18]()`

## Ecosystem & Learning Resources

DSPy has a rapidly growing ecosystem of research papers, production implementations, and community-maintained tools.

### Production Implementations
DSPy is utilized in production by high-scale organizations to optimize LM pipelines `[docs/docs/community/use-cases.md:1-14]()`.
- **Shopify**: Scaled DSPy + `GEPA` for structured metadata extraction, reducing costs by ~550x `[docs/docs/community/use-cases.md:20-25]()`.
- **Dropbox**: Optimized the "Dash" relevance judge for ranking and offline evaluation `[docs/docs/community/use-cases.md:27-32]()`.
- **Microsoft AI**: Curated pretraining data for MAI-Thinking-1 using DSPy + `GEPA` `[docs/docs/community/use-cases.md:44-44]()`.
- **AWS**: Migrates prompts from larger to smaller models on Amazon Nova while maintaining performance `[docs/docs/community/use-cases.md:45-45]()`.
- **Moody's**: Leverages DSPy to optimize RAG systems and agentic workflows `[docs/docs/community/use-cases.md:60-60]()`.

### Research & Community Ports
The framework is propelled by academic research from the Stanford NLP group and industry collaborators `[docs/docs/roadmap.md:32-35]()`.
- **Research Papers**: Notable works include **STORM** for Wikipedia-like article generation and **MIPRO** for prompt optimization `[docs/docs/community/built-with-dspy.md:9-14]()`.
- **Language Ports**: The community has created native implementations in languages including **Rust** (`DSRs`), **Go** (`dspy-go`), **TypeScript** (`dspy.ts`), and **Elixir** (`dspy.ex`) `[docs/docs/community/built-with-dspy.md:60-70]()`.

**Research to Code Mapping**

```mermaid
graph TD
    subgraph "Research_Concept"
        DSP["Demonstrate-Search-Predict"]
        Assert["LM Assertions"]
        Prog["Modular Programming"]
    end

    subgraph "DSPy_Implementation"
        TPROMPT["dspy.teleprompt.BootstrapFewShot"]
        ASSERT_MOD["dspy.Suggest / dspy.Assert"]
        MOD_SYS["dspy.Module / dspy.Predict"]
    end

    DSP --> TPROMPT
    Assert --> ASSERT_MOD
    Prog --> MOD_SYS
```

Sources: `[docs/docs/community/use-cases.md:1-71]()`, `[docs/docs/roadmap.md:9-49]()`, `[docs/docs/community/built-with-dspy.md:1-72]()`

## Deployment & Production Tooling
DSPy provides native integrations for productionizing LM programs `[docs/docs/production/index.md:1-4]()`:
- **Observability**: Integration with **MLflow Tracing** based on OpenTelemetry `[docs/docs/production/index.md:11-17]()`.
- **Reproducibility**: Logging of programs, metrics, and environments via MLflow `[docs/docs/production/index.md:19-25]()`.
- **Scalability**: Native support for thread-safety and asynchronous execution using `asyncify` utilities `[docs/docs/production/index.md:35-41]()`.

Sources: `[docs/docs/production/index.md:1-43]()`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dspy/__init__.py](dspy/__init__.py)
- [dspy/adapters/__init__.py](dspy/adapters/__init__.py)
- [dspy/adapters/types/__init__.py](dspy/adapters/types/__init__.py)
- [dspy/primitives/base_module.py](dspy/primitives/base_module.py)
- [dspy/primitives/module.py](dspy/primitives/module.py)
- [dspy/utils/saving.py](dspy/utils/saving.py)
- [tests/primitives/test_base_module.py](tests/primitives/test_base_module.py)
- [tests/primitives/test_module.py](tests/primitives/test_module.py)
- [tests/typing/saving.py](tests/typing/saving.py)
- [tests/utils/test_saving.py](tests/utils/test_saving.py)

</details>



This document provides a technical overview of DSPy's layered architecture, explaining how the framework's major subsystems—Signatures, Modules, Language Model Clients, Adapters, and Data Primitives—fit together to enable declarative programming over foundation models.

**Scope**: This page covers the architectural patterns and component interactions that form DSPy's core. As a parent page, it provides a high-level overview. For detailed subsystem implementations, see:
- Package organization and public API: [Package Structure & Public API](#2.1)
- Language model integration and engine mechanics: [Language Model Integration](#2.2)
  - Engine layer and vendored `lm15`: [Engine Layer & Vendored lm15](#2.2.1)
  - Model metadata, costs, and capabilities: [Model Metadata, Costs & Capabilities](#2.2.2)
- Task definition and signature system: [Signatures & Task Definition](#2.3)
- Adapter architecture and format/parse flows: [Adapter System](#2.4)
- Base classes, module lifecycle, and composition: [Module System & Base Classes](#2.5)
- Data handling, examples, and predictions: [Example & Data Primitives](#2.6)

## Three-Layer Architecture

DSPy is organized into three distinct layers that separate concerns between declarative task definition, translation/execution, and global infrastructure/optimization:

```mermaid
graph TB
    subgraph "Logic Layer (Public API)"
        Signature["dspy.Signature<br/>(signatures/signature.py)"]
        Module["dspy.Module<br/>(primitives/module.py)"]
        Predict["dspy.Predict<br/>(predict/predict.py)"]
        ChainOfThought["dspy.ChainOfThought<br/>(predict/chain_of_thought.py)"]
    end
    
    subgraph "Execution Layer (Translation)"
        LM["dspy.LM<br/>(clients/lm.py)"]
        LMRequest["dspy.LMRequest<br/>(core/types.py)"]
        LMResponse["dspy.LMResponse<br/>(core/types.py)"]
        Adapter["Adapter<br/>(adapters/base.py)"]
        ChatAdapter["ChatAdapter<br/>(adapters/chat_adapter.py)"]
        JSONAdapter["JSONAdapter<br/>(adapters/json_adapter.py)"]
    end
    
    subgraph "Infrastructure & Optimization"
        Teleprompter["Teleprompter<br/>(teleprompt/teleprompt.py)"]
        Evaluate["Evaluate<br/>(evaluate/evaluate.py)"]
        Settings["dspy.settings<br/>(dsp/utils/settings.py)"]
        Cache["DSPY_CACHE<br/>(dspy/clients/__init__.py)"]
        UsageTracker["track_usage<br/>(utils/usage_tracker.py)"]
    end
    
    Signature --> Module
    Module --> Predict
    Predict --> Adapter
    
    Adapter --> LMRequest
    LMRequest --> LM
    LM --> LMResponse
    LMResponse --> Adapter
    
    Teleprompter --> Evaluate
    Module --> Settings
    LM --> Cache
    LM --> UsageTracker
```

**Sources**: [dspy/__init__.py:1-45](), [dspy/primitives/module.py:40-67](), [dspy/adapters/__init__.py:1-18]()

### User-Facing Layer
The top layer exposes declarative abstractions for defining tasks. Users interact with `Signature` objects to define the task interface and `Module` objects (`dspy.Module`) to define the program logic and structure [dspy/primitives/module.py:40-67]().

### Execution Layer
The middle layer handles the transition from Python objects to model-specific formats. Adapters like `ChatAdapter`, `JSONAdapter`, `XMLAdapter`, and `TwoStepAdapter` bridge the gap between `Signatures`, inputs, and structured LLM requests/responses [dspy/adapters/__init__.py:1-18]().

### Infrastructure & Optimization
The bottom layer provides global services, including `dspy.settings` for context management [dspy/__init__.py:52-54](), caching mechanisms [dspy/__init__.py:61-70](), usage tracking [dspy/__init__.py:43](), and evaluation/teleprompting frameworks.

## Request Lifecycle: Code to Model Space

The following diagram traces a prediction request through the architecture, showing how Python entities map to the internal execution and communication system.

```mermaid
sequenceDiagram
    participant Code as "Python Code (dspy.Module)"
    participant Adapter as "dspy.Adapter"
    participant Request as "dspy.LMRequest"
    participant LM as "dspy.LM (BaseLM)"
    participant Response as "dspy.LMResponse"
    
    Code->>Adapter: "call(signature, inputs)"
    Note over Adapter: "format() logic"
    Adapter->>Request: "Instantiate with request payload"
    Request->>LM: "forward(request)"
    
    Note over LM: "Provider Execution (OpenAI/Anthropic/LiteLLM)"
    
    LM->>Response: "Instantiate with output data"
    Response-->>Adapter: "Return typed response"
    Note over Adapter: "parse() logic"
    Adapter-->>Code: "Return Prediction object"
```

**Sources**: [dspy/__init__.py:13-13](), [dspy/primitives/module.py:94-110]()

---

## Subsystems Overview

### 2.1. Package Structure & Public API
The main package entry point `dspy/__init__.py` exposes the public API by importing and re-exporting prediction modules, primitives, retrievers, signatures, teleprompters, and evaluation utilities [dspy/__init__.py:1-45](). It also manages global configuration singletons (`configure`, `load_settings`, `context`) and deferred cache initialization [dspy/__init__.py:51-70]().
For details, see [Package Structure & Public API](#2.1).

**Sources**: [dspy/__init__.py:1-70]()

### 2.2. Language Model Integration
Language model integration unifies access across various backend providers via the `LM` class and underlying engine layers. It manages provider requests, capabilities, cost accounting, and model metadata.
For details, see [Language Model Integration](#2.2).

**Sources**: [dspy/__init__.py:3-4]()

#### 2.2.1. Engine Layer & Vendored lm15
The engine infrastructure (`dspy/clients/engines`) handles backend execution across provider clients, leveraging the vendored `lm15` provider stack (`openai`, `anthropic`, `gemini`, router, registry, and serde).
For details, see [Language Model Integration](#2.2).

**Sources**: [dspy/__init__.py:3-3]()

#### 2.2.2. Model Metadata, Costs & Capabilities
DSPy tracks bundled model metadata, provenance, token cost accounting, and feature capability detection to support backend selection and request constraints.
For details, see [Language Model Integration](#2.2).

**Sources**: [dspy/__init__.py:3-4]()

### 2.3. Signatures & Task Definition
Signatures define the input/output contract for tasks using `InputField` and `OutputField` declarations. They support concise string signatures (e.g., `"question -> answer"`) as well as rich class-based definitions with field descriptions and validation types.
For details, see [Signatures & Task Definition](#2.3).

**Sources**: [dspy/__init__.py:7-7]()

### 2.4. Adapter System
The Adapter architecture (`ChatAdapter`, `JSONAdapter`, `TwoStepAdapter`, `XMLAdapter`, `BAMLAdapter`) governs how structured signatures and inputs are formatted into prompts or message payloads, and how raw model outputs are parsed back into `Prediction` objects and custom types (`Image`, `Audio`, `ToolCalls`, `Reasoning`, etc.) [dspy/__init__.py:13-13]().
For details, see [Adapter System](#2.4).

**Sources**: [dspy/__init__.py:13-13]()

### 2.5. Module System & Base Classes
`dspy.Module` (built on `BaseModule`) serves as the foundational base class for all DSPy programs [dspy/primitives/module.py:40-67](). It manages module lifecycles (`forward`/`aforward`, `__call__`/`acall`), recursive parameter and sub-module traversal via `named_parameters()` and `named_sub_modules()` [dspy/primitives/base_module.py:24-107](), and state persistence (`save`, `load`, `dump_state`, `load_state`) [dspy/primitives/base_module.py:157-172]().
For details, see [Module System & Base Classes](#2.5).

**Sources**: [dspy/primitives/module.py:40-130](), [dspy/primitives/base_module.py:24-172]()

### 2.6. Example & Data Primitives
`dspy.Example` provides flexible data containers for training and evaluation items with distinct input/output field separation, while `Prediction` handles structured module outputs [dspy/primitives/module.py:8-9]().
For details, see [Example & Data Primitives](#2.6).

**Sources**: [dspy/primitives/module.py:8-9]()

---

# Page: Package Structure & Public API

# Package Structure & Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dspy/__init__.py](dspy/__init__.py)
- [dspy/adapters/__init__.py](dspy/adapters/__init__.py)
- [dspy/adapters/types/__init__.py](dspy/adapters/types/__init__.py)
- [dspy/utils/__init__.py](dspy/utils/__init__.py)
- [dspy/utils/annotation.py](dspy/utils/annotation.py)
- [tests/utils/test_annotation.py](tests/utils/test_annotation.py)

</details>



## Purpose and Scope

This document describes the structural organization of the `dspy` package, including its directory layout, module hierarchy, and the public API surface exposed through `dspy/__init__.py` [dspy/__init__.py:1-70](). It explains how the package aggregates functionality from multiple submodules into a unified interface, the data types supported, and the singleton-based configuration system.

For information about specific subsystems (Signatures, Modules, LM Clients, Adapters), see their dedicated pages under [Core Architecture]().

---

## Package Directory Structure

The `dspy` package follows a modular architecture with clear separation of concerns across functional domains:

```mermaid
graph TB
    Root["dspy (root package)"]
    
    Root --> Init["__init__.py (Public API)"]
    Root --> Metadata["__metadata__.py (Version info)"]
    
    Root --> Predict["predict/ (Prediction modules)"]
    Root --> Primitives["primitives/ (Base abstractions)"]
    Root --> Signatures["signatures/ (Task definitions)"]
    Root --> Clients["clients/ (LM providers)"]
    Root --> Adapters["adapters/ (Format translation)"]
    
    Root --> Teleprompt["teleprompt/ (Optimizers)"]
    Root --> Evaluate["evaluate/ (Evaluation)"]
    
    Root --> Retrievers["retrievers/ (Retrieval wrappers)"]
    
    Root --> Utils["utils/ (Cross-cutting)"]
    Root --> Streaming["streaming/ (Stream handling)"]
    Root --> DSP["dsp/ (Legacy utilities)"]
    
    Predict --> PredictFiles["Predict, ChainOfThought, ReAct, Flex"]
    Primitives --> PrimFiles["Module, Example, Prediction"]
    Signatures --> SigFiles["Signature, InputField, OutputField"]
    Clients --> ClientFiles["LM, BaseLM, DSPY_CACHE"]
    Adapters --> AdapterFiles["ChatAdapter, JSONAdapter, TwoStepAdapter, Types"]
    
    style Init stroke-width:4px
```

**Sources:** [dspy/__init__.py:1-47](), [dspy/adapters/__init__.py:1-38]()

---

## Public API Aggregation

The `dspy/__init__.py` file serves as the primary entry point for the public API, importing and re-exporting symbols from submodules to provide a flat, user-friendly namespace [dspy/__init__.py:1-47]().

### Natural Language Space to Code Entity Space Mapping (Core Abstractions)

This diagram associates high-level system concepts with the specific code entities exposed in the public API for task definition and reasoning.

```mermaid
graph LR
    subgraph NL_Space["Natural Language Space"]
        Task["Define a Task"]
        Logic["Reasoning Logic"]
        Data["Input/Output Data"]
        Format["Output Structure"]
        Opt["Program Optimization"]
    end

    subgraph Code_Space["Code Entity Space"]
        Sig["dspy.Signature"]
        CoT["dspy.ChainOfThought"]
        Ex["dspy.Example"]
        Adap["dspy.JSONAdapter"]
        Tele["dspy.BootstrapFewShot"]
    end

    Task -.-> Sig
    Logic -.-> CoT
    Data -.-> Ex
    Format -.-> Adap
    Opt -.-> Tele
```

**Sources:** [dspy/__init__.py:4-9](), [dspy/adapters/__init__.py:1-18]()

### Natural Language Space to Code Entity Space Mapping (Execution & Configuration)

This second mapping diagram links runtime configuration, caching, and evaluation concepts directly to their underlying code symbols.

```mermaid
graph LR
    subgraph NL_Config_Space["Natural Language Configuration Space"]
        GlobalSettings["Global Settings & Context"]
        RequestCaching["Persistent Request Caching"]
        BatchEval["Automated Evaluation"]
        StreamOutput["Streaming Responses"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        Cfg["dspy.configure / dspy.settings"]
        CacheObj["dspy.cache"]
        EvalCls["dspy.Evaluate"]
        StreamFn["dspy.streamify"]
    end

    GlobalSettings -.-> Cfg
    RequestCaching -.-> CacheObj
    BatchEval -.-> EvalCls
    StreamOutput -.-> StreamFn
```

**Sources:** [dspy/__init__.py:11-12](), [dspy/__init__.py:42-55]()

---

## Wildcard and Explicit Imports

The `__init__.py` uses wildcard imports for major subsystems, allowing them to control their public surface via `__all__` [dspy/__init__.py:4-9]().

```python
from dspy.predict import *
from dspy.primitives import *
from dspy.retrievers import *
from dspy.signatures import *
from dspy.teleprompt import *
```

Core infrastructure, utilities, and the adapter system are imported explicitly to ensure type safety and visibility [dspy/__init__.py:11-14]():

```python
from dspy.evaluate import Evaluate
from dspy.clients import *
from dspy.adapters import Adapter, ChatAdapter, JSONAdapter, XMLAdapter, TwoStepAdapter, Image, Audio, BoundingBox, File, History, Type, Tool, ToolCalls, ToolCallResults, Code, Reasoning
from dspy.primitives.sandbox_serializable import SandboxSerializable
```

The package also exposes specialized exception hierarchies for robust error handling [dspy/__init__.py:15-37]():

```python
from dspy.utils.exceptions import (
    AdapterParseError, ContextWindowExceededError, DSPyError, LMAuthError, LMBillingError,
    LMConfigurationError, LMError, LMInvalidRequestError, LMNotConfiguredError, LMProviderError,
    LMRateLimitError, LMServerError, LMTimeoutError, LMTransportError, LMUnexpectedError,
    LMUnsupportedFeatureError, LMUnsupportedModelError, is_retryable_lm_error,
)
```

**Sources:** [dspy/__init__.py:1-47]()

---

## Utility Functions and Singletons

The module exposes global settings and creates convenient aliases for optimization, caching, and usage tracking [dspy/__init__.py:38-70]():

| Category | Symbols | Purpose |
|----------|---------|---------|
| **Settings** | `configure`, `context`, `load_settings` | Manage global state via `settings` [dspy/__init__.py:52-54]() |
| **Async/Sync** | `asyncify`, `syncify` | Utilities for execution mode conversion [dspy/__init__.py:39-40]() |
| **Optimization** | `BootstrapRS` | Alias for `BootstrapFewShotWithRandomSearch` [dspy/__init__.py:56]() |
| **Caching** | `cache` | Lazy-loaded cache proxy via `__getattr__` [dspy/__init__.py:61-70]() |
| **Observability**| `track_usage`, `enable_logging`, `disable_logging` | Monitor token usage and framework logs [dspy/__init__.py:38,43]() |
| **Persistence** | `load` | Utility to load saved modules/states [dspy/__init__.py:41]() |
| **Streaming** | `streamify` | Utility for handling LM response streams [dspy/__init__.py:42]() |

**Sources:** [dspy/__init__.py:38-70]()

---

## Module Categorization

The package organizes functionality into distinct layers that facilitate the flow from task definition to LM execution.

### Data and Logic Flow Diagram

```mermaid
graph TD
    User["User Code"] --> Sig["dspy.Signature (dspy/signatures/)"]
    Sig --> Mod["dspy.Module (dspy/primitives/)"]
    Mod --> Pred["dspy.Predict (dspy/predict/)"]
    
    subgraph Execution_Layer["Execution & Adaptation"]
        Pred --> Adap["dspy.Adapter (dspy/adapters/)"]
        Adap --> LM["dspy.LM (dspy/clients/)"]
    end
    
    LM --> Resp["LM Response"]
    Resp --> Adap
    Adap --> Pred
    Pred --> User
```

**Sources:** [dspy/__init__.py:1-13](), [dspy/adapters/__init__.py:1-20]()

### Core Subsystems

- **`dspy.predict`**: Contains functional modules like `Predict`, `ChainOfThought`, `ReAct`, and the `Flex` module [dspy/__init__.py:4,9]().
- **`dspy.primitives`**: Defines foundational classes like `Module`, `Example`, `Prediction`, and `SandboxSerializable` [dspy/__init__.py:5,14]().
- **`dspy.adapters`**: Manages the translation between DSPy's structured signatures and the raw strings/JSON expected by LMs [dspy/__init__.py:13]().
    - `dspy.Type`: The base class for custom types like `Image`, `Audio`, and `Tool` [dspy/adapters/types/__init__.py:2,10]().
    - `dspy.Tool`: Wraps Python functions for tool calling, allowing `ToolCalls` and `ToolCallResults` handling [dspy/adapters/types/__init__.py:9]().
    - `dspy.Reasoning`: A specialized type for handling chain-of-thought or model-internal reasoning [dspy/adapters/types/__init__.py:8]().
    - `dspy.History`: Manages conversational context across turns [dspy/adapters/types/__init__.py:6]().
- **`dspy.utils`**: Provides cross-cutting concerns like the `@experimental` decorator for marking APIs that may change in future releases [dspy/utils/annotation.py:15-36](), and debugging tools like `pretty_print_history` [dspy/utils/__init__.py:10]().

**Sources:** [dspy/__init__.py:1-14](), [dspy/adapters/__init__.py:1-38](), [dspy/adapters/types/__init__.py:1-11](), [dspy/utils/annotation.py:15-36](), [dspy/utils/__init__.py:1-38]()

---

## Package Metadata and Initialization

The package performs automatic initialization upon import [dspy/__init__.py:47-50]():
1. Configures default loggers using `configure_dspy_loggers(__name__)` [dspy/__init__.py:49]().
2. Exposes metadata like `__version__`, `__author__`, and `__url__` from `dspy.__metadata__` [dspy/__init__.py:47]().
3. Maps singleton settings from `settings` to the top-level `dspy` namespace for easy access (e.g., `dspy.configure`, `dspy.context`, `dspy.load_settings`) [dspy/__init__.py:52-54]().
4. Defers cache initialization via `__getattr__` to allow runtime configuration overrides [dspy/__init__.py:61-70]().

**Sources:** [dspy/__init__.py:47-70]()

---

# Page: Language Model Integration

# Language Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/models/BaseLM.md](docs/docs/api/models/BaseLM.md)
- [docs/docs/api/models/LM.md](docs/docs/api/models/LM.md)
- [docs/docs/api/primitives/Tool.md](docs/docs/api/primitives/Tool.md)
- [docs/docs/tutorials/gepa_ai_program/index.md](docs/docs/tutorials/gepa_ai_program/index.md)
- [docs/docs/tutorials/gepa_trusted_monitor/index.ipynb](docs/docs/tutorials/gepa_trusted_monitor/index.ipynb)
- [dspy/clients/base_lm.py](dspy/clients/base_lm.py)
- [dspy/clients/call_context.py](dspy/clients/call_context.py)
- [dspy/clients/engines/__init__.py](dspy/clients/engines/__init__.py)
- [dspy/clients/engines/base.py](dspy/clients/engines/base.py)
- [dspy/clients/lm.py](dspy/clients/lm.py)
- [dspy/utils/dummies.py](dspy/utils/dummies.py)
- [tests/clients/test_lm.py](tests/clients/test_lm.py)

</details>



This page documents DSPy's language model integration layer, which defines the unified interface (`BaseLM`), the standard client implementation (`LM`), engine selection mechanics (`auto`, `lm15`, `litellm`), and the `complete(Request) -> Response` execution contract.

**Scope**: This page provides a high-level overview of the core LM classes and architecture. For deep technical details on execution backends and provider stacks, see [Engine Layer & Vendored lm15](#2.2.1). For model metadata, cost tracking, and capabilities, see [Model Metadata, Costs & Capabilities](#2.2.2).

---

## 1. LM Client Architecture & Core Interfaces

DSPy language models coordinate around two core classes: `BaseLM` and `LM`. 

- **`BaseLM` Interface**: Defined in `dspy/clients/base_lm.py`, `BaseLM` establishes the contract for execution parameters, retries, caching toggles, callback lists, and request history tracking [dspy/clients/base_lm.py:62-120](). It delegates execution to an underlying *engine* implementing `complete(Request) -> Response` [dspy/clients/base_lm.py:65-71]().
- **`LM` Client**: Defined in `dspy/clients/lm.py`, `LM` extends `BaseLM` to support chat/text completions, automatic provider routing, and reasoning model constraints (such as `max_completion_tokens` for OpenAI o-series/gpt-5 models) [dspy/clients/lm.py:20-28](), [dspy/clients/lm.py:144-160]().

### LM Client Entity Bridge

The following diagram bridges natural language inputs and execution requests to the underlying code entities in the `dspy/clients/` package.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Text String"]
        StructuredReq["dspy.lm15.Request"]
        ConvHistory["Conversation History"]
    end

    subgraph "Code Entity Space (dspy/clients/)"
        BaseLM["BaseLM (base_lm.py)"]
        LM["LM (lm.py)"]
        
        subgraph "Execution & State"
            Call["__call__ / acall (base_lm.py)"]
            EngineExec["engine.complete(Request) (engines/base.py)"]
            RecordHistory["record_history() (base_lm.py)"]
        end
        
        subgraph "Storage & Tracking"
            HistList["self.history (base_lm.py)"]
            CacheLayer["Request Cache (cache.py)"]
        end
    end

    UserPrompt --> Call
    StructuredReq --> EngineExec
    ConvHistory --> HistList
    Call --> EngineExec
    EngineExec --> RecordHistory
    RecordHistory --> HistList
    EngineExec --> CacheLayer
    LM -- "inherits" --> BaseLM
```

**Diagram: LM Client Entity Bridge**  
**Sources**: [dspy/clients/base_lm.py:19-32](), [dspy/clients/base_lm.py:62-137](), [dspy/clients/lm.py:144-160]()

---

## 2. Engine Selection and Execution Contract

Every LM in DSPy delegates network requests to an execution engine. Engines consume a canonical `dspy.lm15.Request` object and return a `dspy.lm15.Response` [dspy/clients/engines/base.py:1-13]().

### Engine Selections and Validation
When instantiating `dspy.LM`, the `engine` parameter accepts selection strings or custom engine instances:
- **`"auto"`**: Prefers native `lm15` and selectively invokes optional `litellm` compatibility engines for routes or settings not natively supported [docs/docs/api/models/LM.md:30-41]().
- **`"lm15"`**: Strictly requires native execution backends [docs/docs/api/models/LM.md:30-41]().
- **`"litellm"`**: Explicitly invokes the LiteLLM compatibility backend (requires `pip install "dspy[litellm]"`) [docs/docs/api/models/LM.md:30-41]().
- **Custom Engines**: User-supplied engine instances implementing `complete(Request) -> Response` [dspy/clients/base_lm.py:112-117]().

Validation of engines is handled via `_check_engines` and `validate_engines` to ensure proper synchronous and asynchronous method signatures [dspy/clients/lm.py:36-47](), [dspy/clients/engines/base.py:59-79]().

### Engine Execution Flow

```mermaid
graph LR
    subgraph "DSPy Program / Predictor"
        Adapter["Adapter (chat_adapter.py)"]
    end

    subgraph "DSPy LM Layer"
        LMCall["LM.__call__() (lm.py)"]
        CacheCheck["Request Cache Check (cache.py)"]
    end

    subgraph "Engine Layer (dspy/clients/engines/)"
        EngineSelection{"Engine Selection"}
        LM15Engine["LM15Engine (lm15_engine.py)"]
        LiteLLMEngine["LiteLLMEngine (litellm_engine.py)"]
        CustomEngine["Custom Engine Object"]
    end

    subgraph "Provider APIs"
        NativeAPI["Native Provider HTTP"]
        LiteLLMSDK["LiteLLM SDK Routing"]
        ExternalAPI["Custom Engine Endpoint"]
    end

    Adapter --> LMCall
    LMCall --> CacheCheck
    CacheCheck --> EngineSelection
    EngineSelection -->|"auto / lm15"| LM15Engine
    EngineSelection -->|"litellm"| LiteLLMEngine
    EngineSelection -->|"custom"| CustomEngine
    LM15Engine --> NativeAPI
    LiteLLMEngine --> LiteLLMSDK
    CustomEngine --> ExternalAPI
```

**Diagram: Engine Selection and Execution Flow**  
**Sources**: [dspy/clients/lm.py:30-47](), [dspy/clients/engines/__init__.py:1-21](), [docs/docs/api/models/LM.md:30-41]()

---

## 3. Subsystems & Child Pages

For more granular details on the language model infrastructure, refer to the respective child pages:

- **[Engine Layer & Vendored lm15](#2.2.1)**: Documents `dspy/clients/engines/` (`lm15_engine`, `litellm_engine`, `dummy_engine`, lifecycle management) and the vendored `dspy/_vendor/lm15` provider stack (OpenAI, Anthropic, Gemini, router, registry, serde, and types).
- **[Model Metadata, Costs & Capabilities](#2.2.2)**: Explains bundled model metadata snapshots and provenance, cost accounting algorithms, capability detection flags, and backend selection logic.

**Sources**: [dspy/clients/base_lm.py:62-164](), [dspy/clients/lm.py:144-160](), [dspy/clients/engines/base.py:1-34]()

---

# Page: Engine Layer & Vendored lm15

# Engine Layer & Vendored lm15

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dspy/_vendor/lm15-provenance.txt](dspy/_vendor/lm15-provenance.txt)
- [dspy/_vendor/lm15/__init__.py](dspy/_vendor/lm15/__init__.py)
- [dspy/_vendor/lm15/_version.py](dspy/_vendor/lm15/_version.py)
- [dspy/_vendor/lm15/_vet_managed.py](dspy/_vendor/lm15/_vet_managed.py)
- [dspy/_vendor/lm15/compat.py](dspy/_vendor/lm15/compat.py)
- [dspy/_vendor/lm15/doctor.py](dspy/_vendor/lm15/doctor.py)
- [dspy/_vendor/lm15/judgments.py](dspy/_vendor/lm15/judgments.py)
- [dspy/_vendor/lm15/providers/anthropic.py](dspy/_vendor/lm15/providers/anthropic.py)
- [dspy/_vendor/lm15/providers/async_base.py](dspy/_vendor/lm15/providers/async_base.py)
- [dspy/_vendor/lm15/providers/base.py](dspy/_vendor/lm15/providers/base.py)
- [dspy/_vendor/lm15/providers/common.py](dspy/_vendor/lm15/providers/common.py)
- [dspy/_vendor/lm15/providers/gemini.py](dspy/_vendor/lm15/providers/gemini.py)
- [dspy/_vendor/lm15/providers/openai.py](dspy/_vendor/lm15/providers/openai.py)
- [dspy/_vendor/lm15/providers/openai_chat.py](dspy/_vendor/lm15/providers/openai_chat.py)
- [dspy/_vendor/lm15/providers/typesafe.py](dspy/_vendor/lm15/providers/typesafe.py)
- [dspy/_vendor/lm15/registry.py](dspy/_vendor/lm15/registry.py)
- [dspy/_vendor/lm15/router.py](dspy/_vendor/lm15/router.py)
- [dspy/_vendor/lm15/serde.py](dspy/_vendor/lm15/serde.py)
- [dspy/_vendor/lm15/types.py](dspy/_vendor/lm15/types.py)
- [dspy/_vendor/lm15/vet.py](dspy/_vendor/lm15/vet.py)
- [dspy/clients/backend_selection.py](dspy/clients/backend_selection.py)
- [dspy/clients/lm15_boundary.py](dspy/clients/lm15_boundary.py)
- [dspy/clients/requests.py](dspy/clients/requests.py)
- [tests/clients/test_lm15_boundary.py](tests/clients/test_lm15_boundary.py)
- [tests/clients/test_lm15_rc3_integration.py](tests/clients/test_lm15_rc3_integration.py)
- [tests/clients/test_lm_schema_conversion.py](tests/clients/test_lm_schema_conversion.py)
- [tests/clients/test_registered_providers.py](tests/clients/test_registered_providers.py)

</details>



The Engine Layer sits directly beneath DSPy's high-level client abstractions (`dspy.LM`), handling the translation of canonical requests into provider-specific wire payloads, transport execution, streaming normalization, and error handling. The core of this subsystem is powered by `dspy/clients/engines` and the vendored high-performance provider stack `dspy/_vendor/lm15` (version 2.2.0) [dspy/_vendor/lm15-provenance.txt:1-8]().

---

## 1. Engine Layer Architecture (`dspy/clients/engines`)

The engine layer provides a unified execution interface through which all model calls flow. Engines decouple the execution logic from the provider-specific SDKs by adopting a standardized request-response contract: `complete(request) -> Response`.

### Key Engine Implementations
- **`lm15_engine`**: The primary engine adapter interfacing with the vendored `lm15` library. It maps DSPy requests into canonical `lm15.Request` objects, handling native structured outputs, tool calls, and robust error mapping.
- **`litellm_engine`**: A compatibility engine routing requests through LiteLLM for broad multi-provider coverage where native `lm15` adapters are bypassed or unavailable.
- **`dummy_engine`**: A deterministic mock engine used for unit testing, offline execution, and dry-run tracing.
- **`lifecycle`**: Manages engine initialization, resource cleanup, and execution context boundaries across synchronous and asynchronous calls.

```mermaid
graph TD
    subcode ["Natural Language Space & Client Code"]
        A["dspy.LM('openai/gpt-4o')"] --> B["dspy.clients.execution.prepare()"]
    end
    
    subcode2 ["Engine Layer Code Entity Space"]
        B --> C["dspy.clients.engines.lifecycle"]
        C --> D{"Engine Selection"}
        D -->|"engine='lm15'"| E["dspy.clients.engines.lm15_engine"]
        D -->|"engine='litellm'"| F["dspy.clients.engines.litellm_engine"]
        D -->|"engine='dummy'"| G["dspy.clients.engines.dummy_engine"]
        E --> H["dspy._vendor.lm15.router.LMRouter"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 1: Engine Layer Routing and Dispatch Flow.*

Sources: `tests/clients/test_registered_providers.py:19-33](), [dspy/_vendor/lm15/router.py:100-110]()`

---

## 2. Vendored `lm15` Core Subsystems (`dspy/_vendor/lm15`)

The vendored `lm15` library is structured as a minimalist, zero-dependency-overhead provider stack. It avoids heavyweight client SDKs in favor of direct HTTP/WebSocket transports and clean structural mapping.

### Core Modules
- **`types.py`**: Declares immutable data structures representing the canonical wire model: `Request`, `Response`, `Message`, `Config`, `Usage`, `StreamEvent`, and content parts (`TextPart`, `ImagePart`, `ToolCallPart`).
- **`router.py`**: Implements `LMRouter` and `AsyncLMRouter`, resolving model strings via a strict four-rung lookup hierarchy [dspy/_vendor/lm15/router.py:2-22]().
- **`registry.py`**: Registers native providers, provider definitions, and compatibility configurations (`PROVIDERS`, `register_provider`) [tests/clients/test_registered_providers.py:21-33]().
- **`serde.py`**: Provides serialization and deserialization utilities for request/response auditing and state persistence.

| Module / Component | Responsibility | Key Classes / Functions |
| :--- | :--- | :--- |
| `dspy/_vendor/lm15/types.py` | Canonical request/response data contracts | `Request`, `Response`, `Message`, `Config`, `Usage` |
| `dspy/_vendor/lm15/router.py` | Four-rung model string resolution and routing | `LMRouter`, `AsyncLMRouter`, `RouteRule`, `DEFAULT_RULES` |
| `dspy/_vendor/lm15/registry.py` | Provider definition and capability mapping | `ProviderDefinition`, `RegisteredProvider`, `register_provider` |
| `dspy/_vendor/lm15/serde.py` | Call result and payload serialization | `dump`, `load`, serialization helpers |

Sources: `dspy/_vendor/lm15/router.py:73-110](), [tests/clients/test_registered_providers.py:1-33]()`

---

## 3. Provider Implementation Stack

The provider implementations translate canonical requests into specific vendor API schemas (OpenAI, Anthropic, Gemini, etc.) and parse their responses back into `lm15` structures.

### Provider Adapters & Async Mirroring
- **`openai.py` & `openai_chat.py`**: Handle OpenAI Responses API and legacy Chat Completions dialects, managing structured json schemas, strict mode requirements, and cache breakpoints [tests/clients/test_lm_schema_conversion.py:1-77](), [dspy/_vendor/lm15/providers/openai.py:1-40](), [dspy/_vendor/lm15/providers/openai_chat.py:1-35]().
- **`anthropic.py`**: Implements the Anthropic Messages API dialect, supporting prompt caching, thinking blocks, and strict schema output configurations [dspy/_vendor/lm15/providers/anthropic.py:1-68]().
- **`gemini.py`**: Manages Google Gemini content generation, OpenAPI schema translation, and logprobs handling [dspy/_vendor/lm15/providers/gemini.py:1-36]().
- **`async_base.py`**: Provides `AsyncBaseProviderLM` and asynchronous mirrors for all provider classes via composition, separating transport execution from pure request building and response parsing [dspy/_vendor/lm15/providers/async_base.py:1-15]().

```mermaid
graph TD
    subcode ["Natural Language Execution Call"]
        req ["dspy.LM.complete(request)"] --> prep ["dspy.clients.execution.prepare()"]
    end

    subcode2 ["Vendored lm15 Code Entity Space"]
        prep --> router ["dspy._vendor.lm15.router.LMRouter.resolve()"]
        router -->|"OpenAI"| openailm ["dspy._vendor.lm15.providers.openai.OpenAILM"]
        router -->|"Anthropic"| anthropiclm ["dspy._vendor.lm15.providers.anthropic.AnthropicLM"]
        router -->|"Gemini"| geminilm ["dspy._vendor.lm15.providers.gemini.GeminiLM"]
        
        openailm --> trans ["dspy._vendor.lm15.transports.StdlibTransport"]
        anthropiclm --> trans
        geminilm --> trans
        
        trans --> net [HTTP Wire Transmission]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 2: Canonical Request Routing and Provider Dispatch.*

Sources: `dspy/_vendor/lm15/router.py:2-55](), [dspy/_vendor/lm15/providers/async_base.py:100-112]()`

---

## 4. Error Handling & Boundary Translation

Errors raised during remote model execution (such as `UnsupportedFeatureError`, `CollectionLimitError`, or rate-limit failures) are caught by the engine layer and wrapped into DSPy-specific exceptions via `dspy.clients.errors` [tests/clients/test_lm15_rc3_integration.py:10-78]().

```python
# Example error translation flow in lm15 boundary
try:
    response = engine.complete(request)
except lm15.UnsupportedFeatureError as e:
    raise wrap_error(e, model=lm.model)
```

Sources: `tests/clients/test_lm15_rc3_integration.py:10-116](), [dspy/clients/errors.py]()`

---

# Page: Model Metadata, Costs & Capabilities

# Model Metadata, Costs & Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/community/normalized-lm-api-migration.md](docs/docs/community/normalized-lm-api-migration.md)
- [docs/docs/learn/programming/tools.md](docs/docs/learn/programming/tools.md)
- [docs/docs/tutorials/custom_lm_engines/index.md](docs/docs/tutorials/custom_lm_engines/index.md)
- [dspy/clients/call_result.py](dspy/clients/call_result.py)
- [dspy/clients/capabilities.py](dspy/clients/capabilities.py)
- [dspy/clients/costs.py](dspy/clients/costs.py)
- [dspy/clients/engines/litellm_engine.py](dspy/clients/engines/litellm_engine.py)
- [dspy/clients/engines/lm15_engine.py](dspy/clients/engines/lm15_engine.py)
- [dspy/clients/execution.py](dspy/clients/execution.py)
- [dspy/clients/model_metadata/__init__.py](dspy/clients/model_metadata/__init__.py)
- [dspy/clients/model_metadata/provenance.json](dspy/clients/model_metadata/provenance.json)
- [dspy/clients/model_metadata/snapshot.json.gz](dspy/clients/model_metadata/snapshot.json.gz)
- [dspy/lm15.py](dspy/lm15.py)
- [dspy/utils/pickle_by_value.py](dspy/utils/pickle_by_value.py)
- [tests/adapters/conftest.py](tests/adapters/conftest.py)
- [tests/clients/test_backend_capabilities.py](tests/clients/test_backend_capabilities.py)
- [tests/clients/test_custom_engine_contract.py](tests/clients/test_custom_engine_contract.py)
- [tests/clients/test_engine_errors.py](tests/clients/test_engine_errors.py)
- [tests/clients/test_engine_failure_lifecycle.py](tests/clients/test_engine_failure_lifecycle.py)
- [tests/clients/test_gauntlet_followups.py](tests/clients/test_gauntlet_followups.py)
- [tests/clients/test_lm15_adaptations_and_timeouts.py](tests/clients/test_lm15_adaptations_and_timeouts.py)
- [tests/clients/test_lm_async_execution.py](tests/clients/test_lm_async_execution.py)
- [tests/clients/test_lm_call_contract.py](tests/clients/test_lm_call_contract.py)
- [tests/clients/test_lm_engine_execution.py](tests/clients/test_lm_engine_execution.py)
- [tests/clients/test_native_metadata.py](tests/clients/test_native_metadata.py)
- [tests/clients/test_prompt_cache.py](tests/clients/test_prompt_cache.py)
- [tests/test_vendored_lm15.py](tests/test_vendored_lm15.py)

</details>



This page documents DSPy’s subsystem for model metadata management, token-cost estimation, capability detection, and backend selection. DSPy bundles static provenance and metadata snapshots derived from upstream package releases without requiring external package dependencies at runtime, handles fine-grained cost accounting across usage tiers, evaluates model feature capabilities (`ModelSupport`), and drives engine selection via `select_backend`.

---

## 1. Bundled Model Metadata Snapshot & Provenance

DSPy includes a static metadata snapshot to provide capability flags and pricing rates without forcing network requests or heavy runtime dependencies like LiteLLM. The provenance of this snapshot is tracked via `dspy/clients/model_metadata/provenance.json` [dspy/clients/model_metadata/provenance.json:1-6]().

The provenance record details the source wheel, version, wheel SHA-256 hash, and snapshot SHA-256 hash:
```json
{
  "source": "https://files.pythonhosted.org/packages/2a/8e/45520278f600465f8e3d155e604ba17b4a10688e7be45260f8c0f673591b/litellm-1.108.3-cp310-abi3-macosx_10_12_x86_64.whl",
  "version": "1.108.3",
  "wheel_sha256": "8267641fce3803bb7a56bd6ff046d4919bbd079c96c9d9c1c4c43fdf96d5244c",
  "snapshot_sha256": "88c7b1aca7842e08f2e38b29b90b735c753c82b159ef946b1788066fd596eb49"
}
```
[dspy/clients/model_metadata/provenance.json:1-6]()

The compressed snapshot payload is stored in `dspy/clients/model_metadata/snapshot.json.gz` [dspy/clients/model_metadata/snapshot.json.gz:1-6](). At runtime, `metadata.model_info()` queries the catalog, attempting a remote fetch if enabled or falling back to the bundled snapshot when `LITELLM_LOCAL_MODEL_COST_MAP=True` is set [tests/clients/test_native_metadata.py:64-70, tests/clients/test_native_metadata.py:130-147]().

### Diagram: Metadata Snapshot and Provenance Architecture

```mermaid
graph TD
    UserQuery["User metadata query"] --> ModelInfo["metadata.model_info() in dspy/clients/model_metadata/__init__.py"]
    ModelInfo --> CheckEnv{{"Env LITELLM_LOCAL_MODEL_COST_MAP"}}
    CheckEnv -->|True| LoadSnapshot["_snapshot() loads dspy/clients/model_metadata/snapshot.json.gz"]
    CheckEnv -->|False| TryRemote["urllib.request.urlopen() upstream catalog"]
    TryRemote -->|Success| ReturnRemote["Adopt remote catalog data"]
    TryRemote -->|OSError / Fallback| LoadSnapshot
    LoadSnapshot --> Provenance["dspy/clients/model_metadata/provenance.json"]
```
Sources: `dspy/clients/model_metadata/provenance.json:1-7`, `dspy/clients/model_metadata/snapshot.json.gz:1-6`, `tests/clients/test_native_metadata.py:64-70`, `tests/clients/test_native_metadata.py:130-147`

---

## 2. Cost Accounting & Cost Estimation

Cost estimation is handled by `dspy.clients.costs.estimate_cost()` [dspy/clients/costs.py:12-26](). It accepts an lm15 `Response` object along with provider, model, and optional request context, returning either a calculated USD cost and provenance dictionary or `None` with an error reason [dspy/clients/costs.py:12-26]().

### Key Accounting Rules
- **Reported Costs:** If the response provider data contains hidden response costs (`_hidden_params.response_cost`), those are returned directly when namespaces are unconstrained [dspy/clients/costs.py:38-42]().
- **Exclusions:** Generated media (images, audio, video, documents), subscription-based billing (e.g., `claude-code`, `openai-codex`), and hosted tool fees return unknown pricing rather than claiming an incomplete bill from token counts alone [dspy/clients/costs.py:43-50]().
- **Tiered Pricing & Long Context:** Token rates factor in service tiers (`flex`, `priority`) and long-context thresholds (e.g., `_above_...k_tokens`) [dspy/clients/costs.py:76-97]().
- **Dimension Separation:** Input tokens are separated into base text, cached read tokens (`cache_read_tokens`), cache write tokens (`cache_write_tokens`), and audio tokens. Output tokens account for reasoning and audio tokens [dspy/clients/costs.py:61-72]().

```python
# Example cost estimation pattern in tests
cost, provenance = estimate_cost(response, provider="openai", requested_model="gpt-4o")
```
[dspy/clients/costs.py:12-26]()

Sources: `dspy/clients/costs.py:1-118`, `tests/clients/test_native_metadata.py:21-31`

---

## 3. Capability Detection & Model Support

Capability resolution determines whether a given model supports function calling, response schemas, reasoning efforts, and specific tool result media types [tests/clients/test_native_metadata.py:34-85](). 

### `ModelSupport` and `RegisteredProvider`
Declared custom providers or built-in routes configure capability overrides via `ModelSupport` [dspy/lm15.py:50-79]() and bind them using `RegisteredProvider` [dspy/lm15.py:81-105]() via `dspy.lm15.register_provider()` [dspy/lm15.py:111-143]().

```python
@_dataclass(frozen=True)
class ModelSupport:
    function_calling: bool | None = None
    reasoning: bool | None = None
    response_schema: bool | None = None
```
[dspy/lm15.py:50-62]()

If a field is `None`, DSPy falls back to querying the metadata snapshot via the provider's `metadata_namespaces` [dspy/lm15.py:54-58]().

### Diagram: Capability and Provider Support Resolution

```mermaid
graph TD
    LMInit["dspy.LM() Construction"] --> RegCheck["dspy.lm15.registered_providers()"]
    RegCheck --> RegProvider["RegisteredProvider in dspy/lm15.py"]
    RegProvider --> ModelSupp["ModelSupport.over() in dspy/lm15.py"]
    ModelSupp --> Capabilities["Capability Flags: supports_function_calling, supports_reasoning, supports_response_schema"]
    Capabilities --> ToolMedia["supported_tool_result_media validation"]
```
Sources: `dspy/lm15.py:50-105`, `tests/clients/test_native_metadata.py:34-114`

---

## 4. Backend Selection & Route Policy

Backend selection manages how requests are routed between native lm15 execution, optional LiteLLM compatibility layers, or custom engines [dspy/clients/execution.py:17]().

The engine choice is governed by the `engine=` parameter on `dspy.LM`:
- `engine="auto"`: Prefers native lm15 for supported routes and representable inputs. If unsupported routes or provider-specific client settings require compatibility, it selects LiteLLM compatibility **before provider I/O** (requires `dspy[litellm]`) [docs/docs/community/normalized-lm-api-migration.md:34-38]().
- `engine="lm15"`: Strict native execution. Unsupported client settings or unrepresentable features raise validation errors rather than falling back [docs/docs/community/normalized-lm-api-migration.md:36]().
- `engine="litellm"`: Explicitly selects the LiteLLM compatibility engine [docs/docs/community/normalized-lm-api-migration.md:36]().
- **Custom Engines:** Borrowed engines (e.g., custom HTTP or in-process implementations) own their connection and refuse client-settings dictionaries (`api_key`, `api_base`, `timeout`, etc.) if passed at call time [tests/clients/test_custom_engine_contract.py:90-125]().

Sources: `dspy/clients/execution.py:1-32`, `docs/docs/community/normalized-lm-api-migration.md:34-45`, `tests/clients/test_custom_engine_contract.py:90-125`

---

# Page: Signatures & Task Definition

# Signatures & Task Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/primitives/Prediction.md](docs/docs/api/primitives/Prediction.md)
- [docs/docs/api/signatures/Signature.md](docs/docs/api/signatures/Signature.md)
- [docs/docs/diving-deeper/bootstrap-fewshot-family.md](docs/docs/diving-deeper/bootstrap-fewshot-family.md)
- [docs/docs/diving-deeper/choosing-an-optimizer.md](docs/docs/diving-deeper/choosing-an-optimizer.md)
- [docs/docs/diving-deeper/metrics-and-evaluation.md](docs/docs/diving-deeper/metrics-and-evaluation.md)
- [docs/docs/diving-deeper/modules.md](docs/docs/diving-deeper/modules.md)
- [docs/docs/diving-deeper/saving-and-loading.md](docs/docs/diving-deeper/saving-and-loading.md)
- [docs/docs/diving-deeper/signatures-in-depth.md](docs/docs/diving-deeper/signatures-in-depth.md)
- [docs/docs/learn/programming/signatures.md](docs/docs/learn/programming/signatures.md)
- [dspy/signatures/__init__.py](dspy/signatures/__init__.py)
- [dspy/signatures/field.py](dspy/signatures/field.py)
- [dspy/signatures/signature.py](dspy/signatures/signature.py)
- [tests/predict/test_multi_chain_comparison.py](tests/predict/test_multi_chain_comparison.py)
- [tests/predict/test_retry.py](tests/predict/test_retry.py)
- [tests/signatures/test_custom_types.py](tests/signatures/test_custom_types.py)
- [tests/signatures/test_signature.py](tests/signatures/test_signature.py)
- [tests/teleprompt/test_bootstrap.py](tests/teleprompt/test_bootstrap.py)
- [tests/teleprompt/test_copro_optimizer.py](tests/teleprompt/test_copro_optimizer.py)

</details>



## Purpose and Scope

This document explains DSPy's **Signature** system, which provides a declarative way to define the input/output schema for language model tasks. Signatures specify what fields a task expects as inputs and what fields it should produce as outputs, along with natural language instructions and metadata. They serve as the core contract between user code and DSPy modules [docs/docs/diving-deeper/signatures-in-depth.md:3-5]().

For information about how Signatures are executed through modules, see [Module System & Base Classes](2.5). For information about how Signatures are formatted into prompts and parsed, see [Adapter System](2.4).

---

## Overview

A **Signature** defines a task's input/output behavior using typed fields and natural language instructions. DSPy uses Signatures to automatically generate prompts, parse outputs, and validate types without manual prompt engineering [dspy/signatures/signature.py:1-16]().

### Natural Language to Code Entity Mapping

The following diagram bridges the gap between high-level task descriptions and the specific code entities in `dspy/signatures/`.

**Signature Architecture Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TaskDesc["Task Instructions (Docstrings)"]
        SemanticRole["Semantic Roles (Field Names)"]
        Hints["Field Hints (desc)"]
    end

    subgraph "Code Entity Space (dspy/signatures/)"
        SigClass["dspy.Signature (Base Class)"]
        Meta["SignatureMeta (Metaclass)"]
        InField["InputField (Function)"]
        OutField["OutputField (Function)"]
        MakeSig["make_signature (Factory)"]
    end

    TaskDesc -.->|Extracted by| SigClass
    SemanticRole -.->|Defines| InField
    SemanticRole -.->|Defines| OutField
    Hints -.->|Stored in| InField
    Hints -.->|Stored in| OutField
    
    SigClass --- Meta
    MakeSig -->|Constructs| SigClass
```
Sources: [dspy/signatures/signature.py:1-16](), [dspy/signatures/field.py:79-86]()

---

## Creating Signatures

DSPy supports multiple ways to create Signatures: string-based shorthand, class-based definitions, and dictionary-based factories.

### String-Based Signatures

The simplest way to create a Signature is with a string in the format `"input1, input2 -> output1, output2"` [dspy/signatures/signature.py:8-9](). String-based signatures are parsed to extract field names and types [dspy/signatures/signature.py:519-603]().

```python
# Basic signature
sig = dspy.Signature("question -> answer")

# With type annotations
sig = dspy.Signature("question: str, context: list[str] -> answer: str")

# With instructions
sig = dspy.Signature("question -> answer", "Answer the question concisely")
```

The `SignatureMeta.__call__` method [dspy/signatures/signature.py:42-51]() intercepts Signature instantiation and routes it to `make_signature`.

Sources: [dspy/signatures/signature.py:41-51](), [dspy/signatures/signature.py:519-603](), [tests/signatures/test_signature.py:53-58]()

### Class-Based Signatures

For more control, subclass `Signature` and define fields as class attributes. The class docstring becomes the task instructions [docs/docs/diving-deeper/signatures-in-depth.md:23-25]().

```python
class QASignature(dspy.Signature):
    """Answer questions with short factoid answers."""
    
    question: str = dspy.InputField()
    context: list[str] = dspy.InputField(desc="background information")
    answer: str = dspy.OutputField(desc="often between 1 and 5 words")
```

Sources: [docs/docs/diving-deeper/signatures-in-depth.md:23-25](), [tests/signatures/test_signature.py:14-28]()

### Dictionary-Based Signatures

Signatures can also be created from dictionaries mapping field names to `InputField` or `OutputField` objects [tests/signatures/test_signature.py:135-142](). This is handled dynamically by the `make_signature` function [dspy/signatures/signature.py:565-602]().

Sources: [dspy/signatures/signature.py:565-602](), [tests/signatures/test_signature.py:135-142]()

---

## Field Definitions & Metadata

Every field in a Signature must be declared with either `InputField()` or `OutputField()`. These are wrappers around `pydantic.Field` [dspy/signatures/field.py:79-86]().

### Metadata and Constraints

Each field has metadata stored in `json_schema_extra` via the `move_kwargs` utility [dspy/signatures/field.py:39-60]().

| Attribute | Description | Code Pointer |
|-----------|-------------|--------------|
| `prefix` | Label displayed before the field in prompts (Deprecated). | [dspy/signatures/field.py:12-16]() |
| `desc` | Description of the field's purpose. | [dspy/signatures/field.py:52-54]() |
| `format` | Optional function to transform field values (Deprecated). | [dspy/signatures/field.py:17-20]() |
| `constraints` | Pydantic constraints (`gt`, `le`, `min_length`) translated to text. | [dspy/signatures/field.py:62-70]() |

Sources: [dspy/signatures/field.py:10-70](), [tests/signatures/test_signature.py:44-51]()

---

## Custom Type Resolution & Type Handling

Signatures support rich type annotations. If no type is specified, fields default to `str` [dspy/signatures/signature.py:168](), and the field is marked with `IS_TYPE_UNDEFINED` [dspy/signatures/signature.py:32]().

For custom types in string signatures, `SignatureMeta._detect_custom_types_from_caller` [dspy/signatures/signature.py:54-136]() attempts to resolve types from the caller's stack frames by walking up to 100 frames [dspy/signatures/signature.py:97-100](). Alternatively, custom types can be passed explicitly via the `custom_types` dictionary [tests/signatures/test_custom_types.py:111-120]().

### Type Resolution Flow

```mermaid
graph TD
    subgraph "Resolution Flow"
        Start["Parse Signature String"] --> Detect["_detect_custom_types_from_caller"]
        Detect --> FrameWalk["Walk sys._getframe(1) stack (max 100)"]
        FrameWalk --> CheckLocals["Check f_locals & f_globals"]
        CheckLocals --> Found["Resolve type reference"]
    end

    subgraph "Code Entities"
        Parser["_parse_type_node"]
        MetaCls["SignatureMeta"]
        PydanticBase["pydantic.BaseModel"]
    end

    Found --> Parser
    Parser -->|Validates| PydanticBase
    MetaCls --> Start
```
Sources: [dspy/signatures/signature.py:54-136](), [tests/signatures/test_custom_types.py:111-120]()

---

## Signature Modification & Immutability

Signatures are immutable. All mutation methods return a new Signature class via deep-copying, leaving the original unchanged [docs/docs/diving-deeper/signatures-in-depth.md:35-37]().

| Method | Role | Implementation |
|--------|------|----------------|
| `with_instructions()` | Updates the task description. | [dspy/signatures/signature.py:268-294]() |
| `with_updated_fields()` | Modifies existing field metadata. | [dspy/signatures/signature.py:297-320]() |
| `prepend()` | Adds an InputField at the beginning. | [dspy/signatures/signature.py:323-347]() |
| `append()` | Adds a field at the end. | [dspy/signatures/signature.py:350-374]() |
| `insert()` | Adds a field at a specific index. | [dspy/signatures/signature.py:412-468]() |
| `delete()` | Removes a specific field. | [dspy/signatures/signature.py:377-409]() |
| `append_instructions()` | Chains new instructions to existing ones. | [dspy/signatures/signature.py:241-266]() |

Sources: [dspy/signatures/signature.py:241-468](), [docs/docs/diving-deeper/signatures-in-depth.md:35-37]()

---

## Implementation Details

### SignatureMeta Metaclass
The `SignatureMeta` metaclass [dspy/signatures/signature.py:41-259]() is responsible for:
1. **Field Ordering**: Ensuring `input_fields` and `output_fields` maintain the order defined in the class namespace [dspy/signatures/signature.py:139-172]().
2. **Prefix Inference**: Automatically converting field names into human-readable prefixes via `infer_prefix` [dspy/signatures/signature.py:770-814]().
3. **Instruction Generation**: Providing default instructions if a docstring is absent, e.g., `"Given the fields X, produce the fields Y."` [dspy/signatures/signature.py:35-38]().

### State Management
Signatures support `dump_state()` and `load_state()` for serialization [dspy/signatures/signature.py:485-506](). This allows saving and restoring optimized instructions and field descriptions generated during program optimization.

Sources: [dspy/signatures/signature.py:35-506](), [dspy/signatures/signature.py:770-814]()

---

# Page: Adapter System

# Adapter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/adapters/Adapter.md](docs/docs/api/adapters/Adapter.md)
- [docs/docs/api/adapters/ChatAdapter.md](docs/docs/api/adapters/ChatAdapter.md)
- [docs/docs/api/adapters/JSONAdapter.md](docs/docs/api/adapters/JSONAdapter.md)
- [docs/docs/api/adapters/TwoStepAdapter.md](docs/docs/api/adapters/TwoStepAdapter.md)
- [docs/docs/api/optimizers/KNN.md](docs/docs/api/optimizers/KNN.md)
- [docs/docs/api/tools/Embeddings.md](docs/docs/api/tools/Embeddings.md)
- [docs/docs/api/utils/StreamListener.md](docs/docs/api/utils/StreamListener.md)
- [dspy/adapters/baml_adapter.py](dspy/adapters/baml_adapter.py)
- [dspy/adapters/base.py](dspy/adapters/base.py)
- [dspy/adapters/chat_adapter.py](dspy/adapters/chat_adapter.py)
- [dspy/adapters/json_adapter.py](dspy/adapters/json_adapter.py)
- [dspy/adapters/two_step_adapter.py](dspy/adapters/two_step_adapter.py)
- [dspy/adapters/utils.py](dspy/adapters/utils.py)
- [dspy/adapters/xml_adapter.py](dspy/adapters/xml_adapter.py)
- [dspy/retrievers/databricks_rm.py](dspy/retrievers/databricks_rm.py)
- [dspy/retrievers/retrieve.py](dspy/retrievers/retrieve.py)
- [dspy/retrievers/weaviate_rm.py](dspy/retrievers/weaviate_rm.py)
- [tests/adapters/test_adapter_utils.py](tests/adapters/test_adapter_utils.py)
- [tests/adapters/test_baml_adapter.py](tests/adapters/test_baml_adapter.py)
- [tests/adapters/test_chat_adapter.py](tests/adapters/test_chat_adapter.py)
- [tests/adapters/test_json_adapter.py](tests/adapters/test_json_adapter.py)
- [tests/adapters/test_two_step_adapter.py](tests/adapters/test_two_step_adapter.py)
- [tests/adapters/test_xml_adapter.py](tests/adapters/test_xml_adapter.py)

</details>



The Adapter System serves as the interface layer between DSPy's programming abstractions (signatures, modules) and Language Models. Adapters transform DSPy signatures and inputs into LM-specific prompt formats, then parse LM responses back into structured dictionaries matching the signature's output fields. This layer enables DSPy to work consistently across different LM providers and prompt formats while maintaining a uniform programming model.

## Architecture Overview

The adapter system follows a hierarchy with `Adapter` as the base class and specialized implementations for different prompt formats (`ChatAdapter`, `JSONAdapter`, `XMLAdapter`, `TwoStepAdapter`, and `BAMLAdapter`).

Title: "Adapter Class Hierarchy and Data Flow"
```mermaid
graph TB
    subgraph "Core Classes"
    Adapter["Adapter<br/>(dspy/adapters/base.py)"]
    ChatAdapter["ChatAdapter<br/>(dspy/adapters/chat_adapter.py)"]
    JSONAdapter["JSONAdapter<br/>(dspy/adapters/json_adapter.py)"]
    XMLAdapter["XMLAdapter<br/>(dspy/adapters/xml_adapter.py)"]
    TwoStepAdapter["TwoStepAdapter<br/>(dspy/adapters/two_step_adapter.py)"]
    BAMLAdapter["BAMLAdapter<br/>(dspy/adapters/baml_adapter.py)"]
    end

    subgraph "Utilities & Types"
    Utils["dspy/adapters/utils.py<br/>format_field_value()<br/>parse_value()<br/>translate_field_type()"]
    BaseType["dspy/adapters/types/base_type.py<br/>Type base class"]
    end

    Adapter -->|"extends"| ChatAdapter
    ChatAdapter -->|"extends"| JSONAdapter
    ChatAdapter -->|"extends"| XMLAdapter
    Adapter -->|"extends"| TwoStepAdapter
    JSONAdapter -->|"extends"| BAMLAdapter
    
    Adapter -.->|"uses"| Utils
    Adapter -.->|"manages"| BaseType
```
Sources: `[dspy/adapters/base.py:34-49]`, `[dspy/adapters/chat_adapter.py:31-41]`, `[dspy/adapters/json_adapter.py:42-42]`, `[dspy/adapters/xml_adapter.py:31-36]`, `[dspy/adapters/two_step_adapter.py:22-46]`, `[dspy/adapters/baml_adapter.py:174-177]()`

## Adapter Execution Flow and Space Bridge

When a DSPy module makes an LM call, the adapter orchestrates the transformation pipeline, bridging structured code entities in Python to natural language prompts sent to the LM, and back.

Title: "Natural Language Space to Code Entity Space Transformation Pipeline"
```mermaid
sequenceDiagram
    participant CodeModule as "dspy.Module / Predict"
    participant AdapterCall as "Adapter.acall()"
    participant Preprocess as "_call_preprocess()"
    participant FormatMethod as "format()"
    participant LMClient as "BaseLM.acall()"
    participant Postprocess as "_call_postprocess()"
    
    CodeModule->>AdapterCall: "Invoke with signature & inputs"
    AdapterCall->>Preprocess: "Handle native features (Tools, Reasoning)"
    Preprocess-->>AdapterCall: "Return modified Signature"
    AdapterCall->>FormatMethod: "Generate Message / Prompt list"
    FormatMethod->>LMClient: "Send Request to Natural Language Space"
    LMClient-->>AdapterCall: "Return raw completion Response"
    AdapterCall->>Postprocess: "Parse & validate output fields via parse()"
    Postprocess-->>CodeModule: "Return structured dictionary"
```
Sources: `[dspy/adapters/base.py:83-135]`, `[dspy/adapters/base.py:137-176]`, `[dspy/adapters/base.py:520-533]()`

## Base Adapter Class & Native Feature Handling

The `Adapter` class (`[dspy/adapters/base.py:63-104]()`) defines the core interface for all implementations. It manages the lifecycle of an LM request, including preprocessing for native features and postprocessing for output validation.

### Constructor Configuration
The `Adapter.__init__` method accepts:
* `callbacks`: Hooks for logging or monitoring execution (`[dspy/adapters/base.py:80-103]()`).
* `use_native_function_calling`: Enables `dspy.Tool` integration with provider APIs (`[dspy/adapters/base.py:83-93]()`).
* `native_response_types`: Types like `Citations` or `Reasoning` that use built-in LM capabilities. Defaults to `[Citations, Reasoning]` (`[dspy/adapters/base.py:27-103]()`).
* `parallel_tool_calls`: Request provider-side parallel tool-call generation (`[dspy/adapters/base.py:85-98]()`).

### Native Feature Integration and Code-Space Mapping
Adapters map code-level type definitions (such as `dspy.Tool` or `dspy.Reasoning`) into provider-native constructs in the Natural Language Space, processing responses back into Code Entity objects.

Title: "Bridging Code Entity Space and Natural Language Space for Native Features"
```mermaid
graph LR
    subgraph "Natural Language Space"
    PromptText["System Instructions & Messages"]
    ToolCallMeta["Provider Tool Call Metadata"]
    ReasoningBlock["LM Reasoning Content Block"]
    end

    subgraph "Code Entity Space"
    SigClass["dspy.Signature"]
    ToolList["dspy.Tool / list[dspy.Tool]"]
    ReasoningType["dspy.Reasoning"]
    ImageInput["dspy.Image"]
    end

    SigClass -- "format()" --> PromptText
    ToolList -- "_call_preprocess()" --> ToolCallMeta
    ReasoningType -- "_call_preprocess()" --> ReasoningBlock
    ImageInput -- "format_field_value()" --> PromptText
    
    PromptText -- "parse()" --> SigClass
    ToolCallMeta -- "_call_postprocess()" --> ToolList
    ReasoningBlock -- "_call_postprocess()" --> ReasoningType
```
Sources: `[dspy/adapters/base.py:7-10]`, `[dspy/adapters/base.py:112-146]`, `[dspy/adapters/utils.py:98-128]()`

Sources: `[dspy/adapters/base.py:63-146]()`

## Core Adapter Implementations

### ChatAdapter
The default adapter for text-oriented models. It uses text-based delimiters to delineate fields within chat messages (`[dspy/adapters/chat_adapter.py:31-41]()`).
* **Format**: Uses `[[ ## field_name ## ]]` headers (`[dspy/adapters/chat_adapter.py:23-23]()`).
* **Fallback**: Automatically retries with `JSONAdapter` if an `AdapterParseError` occurs, unless fallback is disabled or output has already streamed (`[dspy/adapters/chat_adapter.py:48-94]()`).
* **Structure**: Appends a `[[ ## completed ## ]]` marker to indicate the end of expected output (`[dspy/adapters/chat_adapter.py:139-140]()`).

Sources: `[dspy/adapters/chat_adapter.py:31-140]()`

### JSONAdapter
Extends `ChatAdapter` to enforce JSON structures, ideal for programmatic data extraction (`[dspy/adapters/json_adapter.py:42-54]()`).
* **Structured Outputs**: Automatically checks `lm.supported_params` and builds a strict Pydantic model response schema via `_prepare_response_format` when supported (`[dspy/adapters/json_adapter.py:56-70]()`).
* **Parsing**: Uses `json_repair.loads` combined with regex pattern matching to handle trailing commas or syntax errors in LM completions (`[dspy/adapters/json_adapter.py:128-144]()`).

Sources: `[dspy/adapters/json_adapter.py:42-164]()`

### XMLAdapter
Formats inputs and outputs within XML tags (e.g., `<answer>...</answer>`) (`[dspy/adapters/xml_adapter.py:31-36]()`).
* **Tag Delineation**: Allows returning complex text, code blocks, or HTML without aggressive escaping by treating inner leaf nodes as literal text (`[dspy/adapters/xml_adapter.py:31-49]()`).
* **Parsing**: Utilizes a custom streaming parser (`_XMLParser` / `_XMLPrefixParser`) to extract tag contents and cast them to annotated field types (`[dspy/adapters/xml_adapter.py:130-157]()`).

Sources: `[dspy/adapters/xml_adapter.py:31-157]()`

### TwoStepAdapter
A specialized adapter designed for reasoning models (like OpenAI o1/o3) that struggle with strict formatting (`[dspy/adapters/two_step_adapter.py:22-46]()`). *Note: Deprecated in DSPy 3.5, scheduled for removal in 3.6 in favor of `JSONAdapter` or `XMLAdapter` (`[dspy/adapters/two_step_adapter.py:24-27]()`).*
1. **Step 1**: Sends a natural language prompt to the main reasoning LM (`[dspy/adapters/two_step_adapter.py:60-76]()`).
2. **Step 2**: Uses a secondary `extraction_model` with `ChatAdapter` to parse the raw completion text into structured signature fields (`[dspy/adapters/two_step_adapter.py:78-102]()`).

Sources: `[dspy/adapters/two_step_adapter.py:22-111]()`

### BAMLAdapter
Extends `JSONAdapter` to generate simplified schemas for complex Pydantic models, improving LLM adherence (`[dspy/adapters/baml_adapter.py:174-180]()`).
* **Schema Generation**: Converts Pydantic models into a concise string representation via `_build_simplified_schema` (`[dspy/adapters/baml_adapter.py:100-171]()`) with comments and "or null" syntax for optional fields.
* **Literal Handling**: Renders string literals, booleans, and nulls explicitly to match expected model output tokens (`[dspy/adapters/baml_adapter.py:21-29]()`).

Sources: `[dspy/adapters/baml_adapter.py:21-180]()`

## Data Formatting and Parsing Utilities

The system relies on utility functions in `dspy/adapters/utils.py` to bridge Python objects and LM strings.

| Function | Role |
| :--- | :--- |
| `format_field_value` | Serializes Python types. Lists are converted to numbered strings; dicts/lists to JSON (`[dspy/adapters/utils.py:98-128]`). |
| `translate_field_type` | Generates instructions for the LM based on types (e.g., "must be True or False" for `bool`) (`[dspy/adapters/utils.py:146-168]`). |
| `parse_value` | The inverse of formatting. It attempts `json_repair`, then Pydantic validation (`[dspy/adapters/utils.py:1-250]`). |
| `serialize_for_json` | Uses Pydantic's `TypeAdapter` to dump objects into JSON-compatible primitives (`[dspy/adapters/utils.py:74-96]`). |

Sources: `[dspy/adapters/utils.py:74-168]()`

---

# Page: Module System & Base Classes

# Module System & Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/evaluation/CompleteAndGrounded.md](docs/docs/api/evaluation/CompleteAndGrounded.md)
- [docs/docs/api/evaluation/SemanticF1.md](docs/docs/api/evaluation/SemanticF1.md)
- [docs/docs/api/modules/BestOfN.md](docs/docs/api/modules/BestOfN.md)
- [docs/docs/api/modules/ChainOfThought.md](docs/docs/api/modules/ChainOfThought.md)
- [docs/docs/api/modules/Module.md](docs/docs/api/modules/Module.md)
- [docs/docs/api/modules/MultiChainComparison.md](docs/docs/api/modules/MultiChainComparison.md)
- [docs/docs/api/modules/Predict.md](docs/docs/api/modules/Predict.md)
- [docs/docs/api/modules/Refine.md](docs/docs/api/modules/Refine.md)
- [dspy/primitives/base_module.py](dspy/primitives/base_module.py)
- [dspy/primitives/module.py](dspy/primitives/module.py)
- [dspy/utils/saving.py](dspy/utils/saving.py)
- [tests/primitives/test_base_module.py](tests/primitives/test_base_module.py)
- [tests/primitives/test_module.py](tests/primitives/test_module.py)
- [tests/typing/saving.py](tests/typing/saving.py)
- [tests/utils/test_saving.py](tests/utils/test_saving.py)

</details>



## Purpose and Scope

This document describes DSPy's module system, which provides the foundational abstractions for building composable, optimizable programs. The module system implements a **define-by-run** paradigm where programs are constructed by composing reusable modules that can be systematically optimized.

This page covers the `dspy.Module` base class, the initialization lifecycle managed by `ProgramMeta`, the execution flow (`forward`/`aforward`), parameter traversal, and patterns for module composition and state serialization.

Sources: [dspy/primitives/module.py:40-48](), [dspy/primitives/base_module.py:20-69]()

---

## Core Abstractions

### Module Base Class

The `dspy.Module` class is the fundamental building block of DSPy programs. All components that perform computation—whether simple predictors or complex multi-stage pipelines—inherit from `Module`. It inherits from `BaseModule` to provide parameter traversal and state management utilities.

**Key Responsibilities:**
- **Define-by-run**: Define the computation graph through standard Python code in `__init__` and `forward`.
- **Execution**: Provide `forward()` and `aforward()` methods for synchronous and asynchronous logic.
- **Introspection**: Enable discovery of sub-components via `named_predictors()` and `named_sub_modules()`.
- **Composition**: Support nesting of modules (e.g., a custom module containing a `Predict` module).

**Core Methods:**

| Method | Purpose | Source |
|--------|---------|--------|
| `forward(*args, **kwargs)` | Defines the synchronous program logic. | [dspy/primitives/module.py:47-48]() |
| `aforward(*args, **kwargs)` | Defines the asynchronous program logic. | [dspy/primitives/module.py:113-130]() |
| `__call__(*args, **kwargs)` | Entry point; handles usage tracking and context. | [dspy/primitives/module.py:94-110]() |
| `acall(*args, **kwargs)` | Async entry point; handles usage tracking and context. | [dspy/primitives/module.py:113-129]() |
| `named_predictors()` | Returns all `dspy.Predict` instances in the module tree. | [dspy/primitives/module.py:131-158]() |
| `save(path, ...)` | Saves state or the whole program (via cloudpickle). | [dspy/primitives/base_module.py:172-181]() |

Sources: [dspy/primitives/module.py:40-158](), [dspy/primitives/base_module.py:20-106](), [tests/primitives/test_module.py:13-22]()

### Lifecycle & ProgramMeta

DSPy uses a metaclass, `ProgramMeta`, to ensure that every `dspy.Module` instance is properly initialized, even if a user forgets to call `super().__init__()`.

```mermaid
sequenceDiagram
    participant U as "UserCode"
    participant PM as "ProgramMeta.__call__"
    participant M as "ModuleInstance"
    
    U->>PM: "MyModule(args)"
    PM->>M: "__new__(MyModule)"
    PM->>M: "_base_init()"
    Note over M: "Sets _compiled=False, history=[], callbacks=[]"
    PM->>M: "__init__(args)"
    Note over M: "User-defined initialization"
    PM->>PM: "Guarantee callbacks/history exist"
    PM-->>U: "Return obj"
```
**Diagram: Module Initialization Lifecycle**

`ProgramMeta` intercepts the class call to invoke `_base_init` before the user's `__init__`. This ensures critical attributes like `history` (for LM call tracking) and `callbacks` (for instrumentation) are always present.

Sources: [dspy/primitives/module.py:18-39]()

---

## Execution Flow & Lifecycle (`forward` / `aforward`)

The `__call__` method wraps the user's `forward` implementation, while `acall` wraps `aforward`. These methods manage the execution context, tracking active caller modules in the thread-local settings stack (`caller_modules`) and recording token usage.

```mermaid
graph TD
    User["User: module(question='...')"]
    Call["Module.__call__"]
    Context["settings.context(caller_modules)"]
    Track["track_usage() Context"]
    Forward["module.forward(...)"]
    Usage["_set_lm_usage(tokens, output)"]
    Result["Return Prediction"]

    User --> Call
    Call --> Context
    Context --> Track
    Track --> Forward
    Forward --> Usage
    Usage --> Result

    subgraph "Natural Language to Code Entity Mapping"
        ProgramLogic["'Program Logic'"] --- ForwardEntity["forward() / aforward()"]
        UsageMonitor["'Usage Monitor'"] --- TrackEntity["track_usage()"]
        LMHistory["'LM History'"] --- HistoryAttr["self.history"]
    end
```
**Diagram: Module Execution and Context Management**

If `settings.track_usage` is enabled, the module wraps the `forward` call in a `track_usage` context manager to aggregate token counts from all underlying LM calls. Token data is extracted via `usage_tracker.get_total_tokens()` and recorded in the module state.

Sources: [dspy/primitives/module.py:93-130](), [dspy/primitives/base_module.py:20-68]()

---

## Parameter Traversal and Composition

Modules are designed to be nested. A top-level program typically contains several sub-modules, which may in turn contain `dspy.Predict` instances (the parameters of the program).

### Parameter Traversal

The `named_parameters()` method (and its wrapper `named_predictors()`) performs a recursive search through the module's `__dict__`.

- It traverses lists, tuples, and dictionaries to find nested modules and parameters.
- It avoids infinite recursion by maintaining a `visited` set of object IDs.
- **Frozen Modules**: If a sub-module has `_compiled=True`, the traversal stops at that module, freezing its internal parameters from further optimization.

### Example Composition (Sequential)

```python
class HopModule(dspy.Module):
    def __init__(self):
        super().__init__()
        self.predict1 = dspy.Predict("question -> query")
        self.predict2 = dspy.Predict("query -> answer")

    def forward(self, question):
        query = self.predict1(question=question).query
        return self.predict2(query=query)
```
[tests/primitives/test_module.py:13-21]()

In this example, `named_predictors()` returns both `predict1` and `predict2`. If `HopModule` is nested inside another module, sub-components are identified by dotted attribute paths like `hop.predict1`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Task1["Question-to-Query Task"]
        Task2["Query-to-Answer Task"]
    end

    subgraph "Code Entity Space"
        ModuleNode["HopModule"]
        P1["self.predict1 (Predict)"]
        P2["self.predict2 (Predict)"]
    end

    Task1 --- P1
    Task2 --- P2
    ModuleNode --> P1
    ModuleNode --> P2
```
**Diagram: Module Composition and Parameter Mapping**

Sources: [dspy/primitives/base_module.py:24-68](), [tests/primitives/test_module.py:13-70]()

---

## State Management and Serialization

DSPy modules support two primary modes of serialization: **State-only** (JSON/Pickle) and **Whole Program** (Cloudpickle).

### Serialization Modes

| Mode | Implementation | Content | Security |
|------|----------------|---------|----------|
| **State-only (JSON)** | `dump_state()` | Parameters (demos, signatures, instructions) | Safe |
| **State-only (Pickle)** | `save(..., allow_pickle=True)` | Parameters (handles non-serializable types) | **Unsafe** [tests/utils/test_saving.py:150-164]() |
| **Whole Program** | `cloudpickle` | Architecture (code) + State (parameters) | **Unsafe** [dspy/utils/saving.py:29-65]() |

Sources: [dspy/primitives/base_module.py:157-181](), [tests/utils/test_saving.py:136-175]()

### Deep Copying

The `deepcopy()` implementation in `BaseModule` attempts a standard `copy.deepcopy(self)`. If it encounters non-copyable objects (such as thread locks), it falls back to creating a new instance via `__new__` and copying attributes individually. This ensures robust cloning of modules holding system resources.

Sources: [dspy/primitives/base_module.py:111-146](), [tests/primitives/test_base_module.py:26-40]()

### Whole Program Saving

Using `save(path, save_program=True)` stores the entire module structure using `cloudpickle`.
- It saves a `metadata.json` containing dependency versions (Python, DSPy, cloudpickle).
- Upon loading via `dspy.load(path)`, it validates these versions and issues warnings if a mismatch is detected.
- Users can register additional modules to be serialized by value using `modules_to_serialize`.

Sources: [dspy/primitives/base_module.py:172-181](), [dspy/utils/saving.py:17-65]()

---

## Data Primitives: Example and Prediction

Modules interact with two primary data containers: `dspy.Example` and `dspy.Prediction`.

- **Example**: A flexible dictionary-like container used for training data, supporting input field tagging via `with_inputs()`.
- **Prediction**: The return type of module execution, inheriting from `Example` and populated from language model completions.

```mermaid
graph LR
    subgraph "Data Space"
        Ex["dspy.Example"]
        Pred["dspy.Prediction"]
    end
    
    subgraph "Code Entity Space"
        Store["_store (dict)"]
        InKeys["_input_keys (set)"]
        PredClass["Prediction (Class)"]
    end

    Ex --- Store
    Ex --- InKeys
    Pred --- PredClass
```
**Diagram: Data Primitives and Code Entities**

Sources: [dspy/primitives/example.py:1-10](), [dspy/primitives/prediction.py:1-15]()

---

# Page: Example & Data Primitives

# Example & Data Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/deep-dive/data-handling/built-in-datasets.md](docs/docs/deep-dive/data-handling/built-in-datasets.md)
- [docs/docs/deep-dive/data-handling/examples.md](docs/docs/deep-dive/data-handling/examples.md)
- [docs/docs/deep-dive/data-handling/loading-custom-data.md](docs/docs/deep-dive/data-handling/loading-custom-data.md)
- [dspy/datasets/__init__.py](dspy/datasets/__init__.py)
- [dspy/datasets/alfworld/__init__.py](dspy/datasets/alfworld/__init__.py)
- [dspy/datasets/alfworld/alfworld.py](dspy/datasets/alfworld/alfworld.py)
- [dspy/datasets/alfworld/base_config.yml](dspy/datasets/alfworld/base_config.yml)
- [dspy/datasets/colors.py](dspy/datasets/colors.py)
- [dspy/datasets/dataloader.py](dspy/datasets/dataloader.py)
- [dspy/datasets/dataset.py](dspy/datasets/dataset.py)
- [dspy/datasets/gsm8k.py](dspy/datasets/gsm8k.py)
- [dspy/datasets/hotpotqa.py](dspy/datasets/hotpotqa.py)
- [dspy/datasets/math.py](dspy/datasets/math.py)
- [dspy/predict/aggregation.py](dspy/predict/aggregation.py)
- [dspy/predict/parameter.py](dspy/predict/parameter.py)
- [dspy/primitives/example.py](dspy/primitives/example.py)
- [dspy/primitives/prediction.py](dspy/primitives/prediction.py)
- [tests/datasets/test_dataloader.py](tests/datasets/test_dataloader.py)
- [tests/datasets/test_dataset.py](tests/datasets/test_dataset.py)
- [tests/evaluate/test_metrics.py](tests/evaluate/test_metrics.py)
- [tests/predict/test_aggregation.py](tests/predict/test_aggregation.py)
- [tests/primitives/test_example.py](tests/primitives/test_example.py)

</details>



This page documents DSPy's core data primitives: `dspy.Example` for handling training/evaluation data, `dspy.Prediction` for representing module outputs, and the `DataLoader` system for ingesting external data. These classes form the foundation of DSPy's data handling model, providing flexible containers with dictionary-like access patterns, input/output separation, and serialization support.

## Overview

DSPy's data primitives serve distinct roles in the framework:

- **`Example`**: A flexible container for training and evaluation data with support for input/output field separation. [dspy/primitives/example.py:4-21]()
- **`Prediction`**: The output type returned by DSPy modules, inheriting from `Example` but optimized for model outputs and scores. [dspy/primitives/prediction.py:4-16]()
- **`Completions`**: A container for multiple candidate outputs from a language model, often found inside a `Prediction`. [dspy/primitives/prediction.py:119-122]()
- **`DataLoader`**: A utility for loading data from various formats (HuggingFace, CSV, JSON, Pandas) into `dspy.Example` objects. [dspy/datasets/dataloader.py:12-23]()

### Data Flow and Entity Mapping

The following diagram maps the flow from external data sources to DSPy internal entities.

**Data Source to DSPy Primitive Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        HF_DS["HuggingFace Dataset Hub"]
        FILES["Local CSV/JSON/Parquet Files"]
        PANDAS["Pandas DataFrames"]
    end
    
    subgraph "Code Entity Space (dspy.datasets)"
        DL["DataLoader"]
        DS["Dataset"]
        HP["HotPotQA"]
        GSM["GSM8K"]
    end
    
    subgraph "Primitive Space (dspy.primitives)"
        EX["Example"]
        PRED["Prediction"]
        COMP["Completions"]
    end

    HF_DS --> DL
    FILES --> DL
    PANDAS --> DL
    DL -- "returns list of" --> EX
    HP -- "contains" --> EX
    GSM -- "contains" --> EX
    
    EX -- "inputs()" --> Module["dspy.Module"]
    Module -- "forward()" --> PRED
    PRED -- "contains" --> COMP
```

**Sources:**
- [dspy/datasets/dataloader.py:12-23]()
- [dspy/primitives/example.py:4-21]()
- [dspy/primitives/prediction.py:4-16]()
- [dspy/datasets/hotpotqa.py:6-67]()
- [dspy/datasets/gsm8k.py:6-60]()

---

## The Example Class

### Class Structure and Design

The `Example` class provides a dictionary-like container with attribute access patterns. It stores data in an internal `_store` dictionary while providing multiple access interfaces. [dspy/primitives/example.py:107-110]()

**Example and Prediction Class Relationship**
```mermaid
classDiagram
    class Example {
        -dict _store
        -list _demos
        -set _input_keys
        +__init__(base, **kwargs)
        +__getattr__(key)
        +__getitem__(key)
        +with_inputs(*keys) Example
        +inputs() Example
        +labels() Example
        +copy(**kwargs) Example
        +without(*keys) Example
        +toDict() dict
    }
    
    class Prediction {
        -list _completions
        -dict _lm_usage
        +from_completions(data)
        +get_lm_usage()
        +set_lm_usage(value)
    }
    
    Example <|-- Prediction
```

**Sources:**
- [dspy/primitives/example.py:4-121]()
- [dspy/primitives/prediction.py:4-33]()

### Initialization Patterns

`Example` supports three initialization patterns for flexibility: [dspy/primitives/example.py:91-105]()

| Pattern | Usage | Implementation Detail |
|---------|-------|---------|
| **Keyword arguments** | Direct field specification | `self._store.update(kwargs)` [dspy/primitives/example.py:120-120]() |
| **Dictionary base** | Initialize from dict | `self._store = base.copy()` [dspy/primitives/example.py:116-117]() |
| **Example base** | Copy another Example | `self._store = base._store.copy()` [dspy/primitives/example.py:112-113]() |

**Sources:**
- [dspy/primitives/example.py:91-120]()
- [tests/primitives/test_example.py:7-27]()

### Dictionary-Like Interface

`Example` implements the full dictionary protocol, supporting both item access (`example["key"]`) and attribute access (`example.key`). [dspy/primitives/example.py:122-143]()

- **Attribute access**: Uses `__getattr__` to look up in `_store`. [dspy/primitives/example.py:122-127]()
- **Item access**: Uses `__getitem__` for standard dict syntax. [dspy/primitives/example.py:135-136]()
- **Length**: `__len__` filters out internal `dspy_` prefixed fields. [dspy/primitives/example.py:147-148]()
- **Equality**: Based on the equality of the underlying `_store`. [dspy/primitives/example.py:158-159]()

**Sources:**
- [dspy/primitives/example.py:122-162]()
- [tests/primitives/test_example.py:29-97]()

---

## Input/Output Separation

A core concept in DSPy is marking which fields are "inputs" to a module versus "labels" (outputs) for evaluation or optimization.

### The with_inputs() Method

The `with_inputs()` method marks specific fields as inputs, returning a new `Example` instance with `_input_keys` set. [dspy/primitives/example.py:205-209]()

```python
# Usage example
example = dspy.Example(question="What is 2+2?", answer="4").with_inputs("question")
```

### Input and Label Extraction

Once inputs are defined, `inputs()` and `labels()` allow subsetting the data: [dspy/primitives/example.py:211-226]()

- **`inputs()`**: Returns a new `Example` containing only fields present in `_input_keys`. [dspy/primitives/example.py:211-218]()
- **`labels()`**: Returns a new `Example` containing all fields *not* in `_input_keys`. [dspy/primitives/example.py:220-226]()

**Sources:**
- [dspy/primitives/example.py:205-226]()
- [tests/primitives/test_example.py:100-111]()

---

## Prediction & Completions

The `Prediction` class extends `Example` to represent module outputs. It adds support for multi-candidate outputs and usage tracking. [dspy/primitives/prediction.py:4-16]()

### Multi-Completion Handling

Modules often generate multiple candidate responses. These are managed via the `Completions` class. [dspy/primitives/prediction.py:119-122]()

- **`from_completions`**: Factory method to create a `Prediction` from a list of dicts. The first completion is used to populate the main `_store`. [dspy/primitives/prediction.py:34-39]()
- **Score Arithmetic**: If a `Prediction` has a `score` field, it supports comparison (`<`, `>`, `==`) and arithmetic (`+`, `/`) directly on the score value. [dspy/primitives/prediction.py:53-112]()
- **Majority Voting**: The `majority` utility can aggregate multiple completions from a `Prediction` or `Completions` object, returning the most common response based on a specific field. [dspy/predict/aggregation.py:9-54]()

### Majority Voting Logic

The `majority` function performs aggregation across multiple candidate outputs: [dspy/predict/aggregation.py:9-54]()

1. **Extraction**: It identifies the target field to aggregate, defaulting to the last field in the signature if not specified. [dspy/predict/aggregation.py:30-35]()
2. **Normalization**: Applies a normalization function (defaulting to `normalize_text`) to field values. [dspy/predict/aggregation.py:37-39]()
3. **Counting**: Counts occurrences of normalized values. [dspy/predict/aggregation.py:42-44]()
4. **Selection**: Returns a new `Prediction` containing the first original completion that matches the majority normalized value. [dspy/predict/aggregation.py:46-54]()

**Sources:**
- [dspy/primitives/prediction.py:4-173]()
- [dspy/predict/aggregation.py:9-54]()
- [tests/predict/test_aggregation.py:6-43]()

---

## Data Loading (DataLoader)

The `DataLoader` class simplifies the conversion of external datasets into `dspy.Example` lists. [dspy/datasets/dataloader.py:12-14]()

### Supported Formats

| Method | Source | Implementation |
|--------|--------|----------------|
| `from_huggingface` | HuggingFace Hub | Uses `datasets.load_dataset` [dspy/datasets/dataloader.py:16-32]() |
| `from_csv` | Local CSV file | Loads as HF dataset "csv" [dspy/datasets/dataloader.py:63-71]() |
| `from_json` | Local JSON file | Loads as HF dataset "json" [dspy/datasets/dataloader.py:91-99]() |
| `from_parquet` | Local Parquet file | Loads as HF dataset "parquet" [dspy/datasets/dataloader.py:106-114]() |
| `from_pandas` | DataFrame object | Iterates via `df.iterrows()` [dspy/datasets/dataloader.py:78-89]() |
| `from_rm` | Retrieval Module | Calls `rm.get_objects` [dspy/datasets/dataloader.py:121-128]() |

### Splitting and Sampling

`DataLoader` and the base `Dataset` class provide utilities for preparing data: [dspy/datasets/dataloader.py:138-190]()

- **`sample`**: Randomly samples `n` examples from a list. [dspy/datasets/dataloader.py:138-150]()
- **`train_test_split`**: Splits a dataset into training and testing sets based on size or proportion. [dspy/datasets/dataloader.py:152-190]()
- **`_shuffle_and_sample`**: Internal method in `Dataset` that assigns unique `dspy_uuid` and `dspy_split` metadata to examples. [dspy/datasets/dataset.py:79-103]()

**Sources:**
- [dspy/datasets/dataloader.py:12-190]()
- [dspy/datasets/dataset.py:12-103]()

---

## Serialization

The `toDict()` method provides deep serialization of `Example` objects, ensuring they are JSON-compatible for logging or persistence. [dspy/primitives/example.py:240-258]()

**Serialization Logic Flow**
```mermaid
graph LR
    EX["Example"] --> ToDict["toDict()"]
    ToDict --> Logic{Type Check}
    Logic -- "BaseModel" --> Pydantic["model_dump()"]
    Logic -- "Nested Example" --> Recurse["value.toDict()"]
    Logic -- "List/Dict" --> Deep["Recursive Map"]
    Logic -- "Primitive" --> Final["Plain Value"]
```

This serialization is critical for handling complex types like `dspy.History` (which is a `pydantic.BaseModel`) or nested `Example` objects within a single data record. [tests/primitives/test_example.py:128-157]()

**Sources:**
- [dspy/primitives/example.py:240-258]()
- [tests/primitives/test_example.py:123-157]()

---

# Page: Building DSPy Programs

# Building DSPy Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/optimizers/SIMBA.md](docs/docs/api/optimizers/SIMBA.md)
- [docs/docs/cheatsheet.md](docs/docs/cheatsheet.md)
- [dspy/predict/__init__.py](dspy/predict/__init__.py)
- [dspy/predict/best_of_n.py](dspy/predict/best_of_n.py)
- [dspy/predict/chain_of_thought.py](dspy/predict/chain_of_thought.py)
- [dspy/predict/predict.py](dspy/predict/predict.py)
- [dspy/predict/refine.py](dspy/predict/refine.py)
- [dspy/predict/retry.py](dspy/predict/retry.py)
- [dspy/teleprompt/infer_rules.py](dspy/teleprompt/infer_rules.py)
- [dspy/teleprompt/simba.py](dspy/teleprompt/simba.py)
- [dspy/teleprompt/simba_utils.py](dspy/teleprompt/simba_utils.py)
- [tests/adapters/test_reasoning.py](tests/adapters/test_reasoning.py)
- [tests/predict/test_chain_of_thought.py](tests/predict/test_chain_of_thought.py)
- [tests/predict/test_predict.py](tests/predict/test_predict.py)

</details>



DSPy programs are constructed by composing modular components that map declarative task definitions to underlying language model executions. This parent page provides a high-level overview of program architecture, execution flow, and module organization, serving as a gateway to the detailed child pages.

**Key concepts covered:**
- Declarative task specification via Signatures [dspy/signatures/signature.py:1-50]()
- Foundational execution using `dspy.Predict` [dspy/predict/predict.py:45-58]()
- Multi-step reasoning and compositional pipelines [dspy/predict/module.py:1-40]()

For comprehensive documentation, see the child pages: [Predict Module](#3.1), [Reasoning Strategies](#3.2), [Tool Integration & Function Calling](#3.3), [Custom Types & Multimodal Support](#3.4), [Module Composition & Refinement](#3.5), [History & Conversation Management](#3.6), and [Flex Modules & Experimental Decision Types](#3.7).

## Program Architecture and Bridge to Code Entities

DSPy bridges natural language problem descriptions ("Natural Language Space") directly to executable Python objects ("Code Entity Space"). The flow below illustrates how string or class-based signatures instantiate `Module` classes (such as `Predict` or `ChainOfThought`) which invoke the underlying `BaseLM` client via adapters.

### Program Construction and Execution Flow

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_Task[""Task Description: "question -> answer" ""]
        NL_Prompt[""Prompt Instructions & Examples""]
    end

    subgraph "Code_Entity_Space"
        Sig[""dspy.Signature (dspy/signatures/signature.py)""]
        Mod[""dspy.Predict / dspy.ChainOfThought (dspy/predict/predict.py)""]
        Adapter[""dspy.ChatAdapter / dspy.XMLAdapter (dspy/adapters/)""]
        Engine[""dspy.BaseLM / LM15Engine (dspy/clients/base_lm.py)""]
    end

    NL_Task --> Sig
    NL_Prompt --> Sig
    Sig --> Mod
    Mod --> Adapter
    Adapter --> Engine
```

**Sources:** [dspy/signatures/signature.py:1-50](), [dspy/predict/predict.py:45-58](), [dspy/clients/base_lm.py:1-30]()

## Sub-Topics and Module Types

### Predict Module
`dspy.Predict` is the foundational module that binds a `Signature` to an execution context, managing input validation, language model dispatch, state serialization (`dump_state`/`load_state`), and demonstration tracking. For complete initialization parameters, forward pass orchestration, and configuration precedence, see [Predict Module](#3.1).

**Sources:** [dspy/predict/predict.py:45-125](), [tests/predict/test_predict.py:47-93]()

### Reasoning Strategies
To handle complex multi-step problems, DSPy provides specialized reasoning wrappers like `dspy.ChainOfThought`, `dspy.ReAct`, `dspy.ReActV2`, `dspy.ProgramOfThought`, and `dspy.MultiChainComparison`. These modules automatically inject rationale or plan fields into signatures, integrate native model reasoning flags, or orchestrate iterative tool loops. For details, see [Reasoning Strategies](#3.2).

**Sources:** [dspy/predict/chain_of_thought.py:12-60](), [dspy/predict/__init__.py:1-25]()

### Tool Integration & Function Calling
DSPy supports dynamic execution via tool registration, handling `Tool` and `ToolCalls` primitives, converting LangChain tools, and powering agent loops in `ReAct` and `CodeAct`. For tool definitions, execution sandboxes, and adapter integrations, see [Tool Integration & Function Calling](#3.3).

**Sources:** [dspy/predict/react.py:1-30](), [docs/docs/cheatsheet.md:56-66]()

### Custom Types & Multimodal Support
Adapters and signatures support complex input/output types beyond standard strings and numbers, including `Image`, `Audio`, `File`, `Code`, `Document`, `Citations`, and `BoundingBox`. For type declarations and schema serialization rules, see [Custom Types & Multimodal Support](#3.4).

**Sources:** [dspy/adapters/decision.py:1-20]()

### Module Composition & Refinement
Complex applications compose multiple modules inside custom `dspy.Module` subclasses. DSPy also provides combinatorial and reflective wrapper modules such as `dspy.Retry`, `dspy.Parallel`, `dspy.BestOfN`, `dspy.Refine`, `dspy.Ensemble`, and `dspy.Avatar` to manage execution retries, parallel branches, and reward-driven improvements. For details, see [Module Composition & Refinement](#3.5).

**Sources:** [dspy/predict/best_of_n.py:7-49](), [dspy/predict/refine.py:41-97](), [docs/docs/cheatsheet.md:86-100]()

### History & Conversation Management
Multi-turn dialogues and conversational contexts are managed using `dspy.History`. This structure tracks message sequences and integrates seamlessly with adapters to preserve context across interactions. For implementation details, see [History & Conversation Management](#3.6).

**Sources:** [tests/test_chain_of_thought.py:125-149]()

### Flex Modules & Experimental Decision Types
The experimental `dspy/predict/flex` subsystem provides advanced context and bridge primitives, alongside decision types (`Noul`, `Score`, `Choice`) calibrated via ReAnchor mechanisms. For architectural design and experimental usage, see [Flex Modules & Experimental Decision Types](#3.7).

**Sources:** [dspy/predict/predict.py:10-12]()

---

# Page: Predict Module

# Predict Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dspy/predict/__init__.py](dspy/predict/__init__.py)
- [dspy/predict/chain_of_thought.py](dspy/predict/chain_of_thought.py)
- [dspy/predict/predict.py](dspy/predict/predict.py)
- [dspy/predict/retry.py](dspy/predict/retry.py)
- [tests/adapters/test_reasoning.py](tests/adapters/test_reasoning.py)
- [tests/predict/test_chain_of_thought.py](tests/predict/test_chain_of_thought.py)
- [tests/predict/test_predict.py](tests/predict/test_predict.py)

</details>



## Purpose and Scope

This document covers the `dspy.Predict` module, the foundational building block for making language model calls in DSPy. It explains how to initialize `Predict` instances, configure their behavior, execute forward passes, and manage state (demonstrations, traces, and serialization).

For related subsystems:
- The base `Module` class that `Predict` inherits from, see [Module System & Base Classes](2.5)()
- Signature definitions utilized by `Predict`, see [Signatures & Task Definition](2.3)()
- Advanced reasoning modules built on top of `Predict` (such as `ChainOfThought`), see [Reasoning Strategies](3.2)()
- The adapter system handling prompt formatting and parsing, see [Adapter System](2.4)()

Sources: [dspy/predict/predict.py:45-67]()

---

## Overview

`dspy.Predict` is the core module mapping inputs to outputs via a language model. It accepts a `Signature` specifying input and output fields, formatting them into prompts and parsing completions into structured `Prediction` objects.

**Key characteristics:**
- Inherits from both `dspy.Module` and `dspy.Parameter` to integrate into module graphs and participate in optimization state management [dspy/predict/predict.py:45]().
- Manages demonstrations (few-shot examples) for in-context learning [dspy/predict/predict.py:72]().
- Supports both synchronous (`__call__`, `forward`) and asynchronous (`acall`, `aforward`) execution [dspy/predict/predict.py:140-150]().
- Manages configuration hierarchically across instantiation, call-time arguments, and global settings [dspy/predict/predict.py:58-65]().
- Captures execution traces when tracing is enabled in settings [dspy/predict/predict.py:70]().

### System Flow: Natural Language Space to Code Entities

The following diagram bridges the conceptual task (Natural Language Space) to the specific code entities in the `dspy` package during execution.

**Data Flow from Signature to Prediction**
```mermaid
graph TB
    User["UserCode"]
    Predict["dspy.Predict<br/>(dspy/predict/predict.py)"]
    Signature["dspy.Signature<br/>(dspy/signatures/signature.py)"]
    Adapter["dspy.adapters<br/>(dspy/adapters/decision.py)"]
    LM["dspy.BaseLM<br/>(dspy/clients/base_lm.py)"]
    Prediction["dspy.Prediction<br/>(dspy/primitives/prediction.py)"]
    
    User -->|"__init__(signature, **config)"| Predict
    Predict -->|"ensure_signature()"| Signature
    User -->|"__call__(**kwargs)<br/>acall(**kwargs)"| Predict
    Predict -->|"_forward_preprocess()"| Signature
    Predict -->|"resolve_adapter().call()"| Adapter
    Adapter -->|"complete()"| LM
    LM -->|"response"| Adapter
    Adapter -->|"parse()"| Prediction
    Predict -->|"return Prediction"| User
```

Sources: [dspy/predict/predict.py:45-150](), [dspy/signatures/signature.py:1-20](), [dspy/primitives/prediction.py:1-17]()

---

## Class Structure and Inheritance

The `Predict` class inherits from two primary mixins to provide execution capabilities and parameter tracking.

**Predict Inheritance and Core Methods**
```mermaid
classDiagram
    class Module {
        +forward(**kwargs)
        +__call__(**kwargs)
        +acall(**kwargs)
        +callbacks: list
    }
    
    class Parameter {
        +dump_state()
        +load_state()
    }
    
    class Predict {
        +signature: Signature
        +config: dict
        +demos: list
        +lm: BaseLM
        +traces: list
        +train: list
        +stage: str
        +__init__(signature, callbacks, **config)
        +reset()
        +dump_state(json_mode)
        +load_state(state, allow_unsafe_lm_state)
        +__call__(*args, **kwargs)
        +acall(*args, **kwargs)
    }
    
    Module <|-- Predict
    Parameter <|-- Predict
```

| Base Class / Mixin | Role in Architecture |
|--------------------|----------------------|
| `dspy.Module` | Provides the execution interface (`__call__`, `acall`, parameter traversal, and callbacks) [dspy/primitives/module.py:1-21](). |
| `dspy.Parameter` | Marks the module as optimizable, enabling state serialization for checkpointing and teleprompter workflows [dspy/predict/parameter.py:1-2](). |

Sources: [dspy/predict/predict.py:45](), [dspy/primitives/module.py:1-21](), [dspy/predict/parameter.py:1-2]()

---

## Initialization

### Constructor Signature

```python
def __init__(self, signature: str | type[Signature], callbacks: list[BaseCallback] | None = None, **config)
```
[dspy/predict/predict.py:60-65]()

### Initialization Steps

1. **Superclass Setup:** Initializes `Module` with optional instrumentation callbacks [dspy/predict/predict.py:61]().
2. **Stage Assignment:** Generates a unique 16-character hexadecimal string identifier (`self.stage`) for instance tracking [dspy/predict/predict.py:62]().
3. **Signature Normalization:** Converts string signatures or `Signature` classes into a canonical `Signature` instance via `ensure_signature()` [dspy/predict/predict.py:63]().
4. **Configuration Binding:** Stores default keyword arguments (`**config`) intended for downstream language model calls [dspy/predict/predict.py:65]().
5. **State Reset:** Calls `self.reset()` to initialize empty traces, training examples, demonstrations, and unset language models [dspy/predict/predict.py:66-73]().

Sources: [dspy/predict/predict.py:60-73]()

---

## Execution Flow

### Invocation Interfaces

`Predict` prohibits positional arguments to ensure strict alignment with signature field names, requiring keyword arguments matching input fields [dspy/predict/predict.py:132-150]().

| Method | Type | Description |
|--------|------|-------------|
| `__call__(**kwargs)` | Synchronous | Validates keyword-only arguments and invokes `super().__call__(**kwargs)` [dspy/predict/predict.py:140-144]() |
| `acall(**kwargs)` | Asynchronous | Validates keyword-only arguments and invokes `await super().acall(**kwargs)` [dspy/predict/predict.py:146-150]() |

### Preprocessing Stage

During forward execution preprocessing (`_forward_preprocess`), the module:
1. Rejects legacy or invalid arguments such as `new_signature` [dspy/predict/predict.py:154]().
2. Resolves active signatures, demonstration lists (`demos`), and merges instance-level configuration with call-time overrides [dspy/predict/predict.py:155-157]().
3. Resolves the active language model (`lm`), checking instance state first, then falling back to `settings.lm` [dspy/predict/predict.py:160](). Raises a `ValueError` if no language model is configured [dspy/predict/predict.py:162-166]().
4. Validates that the language model is an instance of `BaseLM`, providing helpful error messages if a raw string was incorrectly passed [dspy/predict/predict.py:168-171]().

Sources: [dspy/predict/predict.py:132-171]()

---

## Configuration Management

Configuration values flow through a hierarchical precedence chain:

```mermaid
graph LR
    Call["Call-time config<br/>(predict(..., config={...}))"] --> Instance["Instance config<br/>(dspy.Predict(..., temperature=0.7))"]
    Instance --> Global["Global settings<br/>(dspy.configure(lm=...))"]
```

Sources: [dspy/predict/predict.py:58-65](), [dspy/predict/predict.py:155-161]()

---

## State Management

### Serialization (`dump_state` and `load_state`)

`Predict` supports saving and restoring execution state for teleprompters and program checkpointing.

- **`dump_state(json_mode=True)`**: Serializes operational state including `traces`, `train`, `demos` (serializing nested Pydantic models or objects via `serialize_object`), the `signature` definition, fields, and language model configuration [dspy/predict/predict.py:74-96]().
- **`load_state(state, *, allow_unsafe_lm_state=False)`**: Restores signatures, decision fields, demos, and language model instances [dspy/predict/predict.py:98-130](). 

### Security & Sanitization

When loading serialized states containing language model configurations, `_sanitize_lm_state()` filters out potentially unsafe configuration keys (`api_base`, `base_url`, `model_list`) unless `allow_unsafe_lm_state=True` is explicitly passed [dspy/predict/predict.py:24-42]().

Sources: [dspy/predict/predict.py:24-130]()

---

## Summary of Key Functions

| Function / Method | File Path & Line Range | Role |
|-------------------|------------------------|------|
| `__init__` | [dspy/predict/predict.py:60-65]() | Initializes signature, unique hex stage, default config, and resets state. |
| `reset` | [dspy/predict/predict.py:68-73]() | Resets `lm`, `traces`, `train`, and `demos` to empty or `None`. |
| `dump_state` | [dspy/predict/predict.py:74-96]() | Exports module state, signatures, demos, and LM configuration dictionary. |
| `load_state` | [dspy/predict/predict.py:98-130]() | Restores module state and configures language model with security sanitization. |
| `_get_positional_args_error_message` | [dspy/predict/predict.py:132-138]() | Formats error instructions when positional arguments are supplied to Predict calls. |
| `__call__` / `acall` | [dspy/predict/predict.py:140-150]() | Entry points enforcing keyword-only argument signatures for sync and async execution. |
| `_forward_preprocess` | [dspy/predict/predict.py:152-171]() | Resolves configuration hierarchy, validates active `BaseLM` availability, and prepares inputs. |

Sources: [dspy/predict/predict.py:1-171]()

---

# Page: Reasoning Strategies

# Reasoning Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/modules/ReActV2.md](docs/docs/api/modules/ReActV2.md)
- [docs/docs/diving-deeper/react.md](docs/docs/diving-deeper/react.md)
- [docs/docs/diving-deeper/tools.md](docs/docs/diving-deeper/tools.md)
- [docs/docs/getting-started/composing-modules.md](docs/docs/getting-started/composing-modules.md)
- [docs/docs/getting-started/react-and-tools.md](docs/docs/getting-started/react-and-tools.md)
- [dspy/predict/multi_chain_comparison.py](dspy/predict/multi_chain_comparison.py)
- [dspy/predict/react.py](dspy/predict/react.py)
- [dspy/predict/react_v2.py](dspy/predict/react_v2.py)
- [dspy/teleprompt/gepa/instruction_proposal.py](dspy/teleprompt/gepa/instruction_proposal.py)
- [dspy/utils/callback.py](dspy/utils/callback.py)
- [tests/callback/test_callback.py](tests/callback/test_callback.py)
- [tests/callback/test_interpreter_callback.py](tests/callback/test_interpreter_callback.py)
- [tests/predict/snapshots/rlm_python_interpreter_lm_request.json](tests/predict/snapshots/rlm_python_interpreter_lm_request.json)
- [tests/predict/test_react.py](tests/predict/test_react.py)
- [tests/predict/test_react_v2.py](tests/predict/test_react_v2.py)
- [tests/teleprompt/test_gepa_builtin_instruction_proposer.py](tests/teleprompt/test_gepa_builtin_instruction_proposer.py)

</details>



## Purpose and Scope

This document details the architecture, implementation, and data flow of reasoning strategies in DSPy. These modules extend basic prediction by injecting intermediate reasoning steps, structured tool-using agent loops, multi-chain deliberation, and native model reasoning into language model programs.

For basic execution, see [Predict Module](3.1). For tool definitions and MCP integration, see [Tool Integration & Function Calling](3.3). For code execution sandboxes, see [Code Execution & Sandboxing](5.6).

## Overview

DSPy provides several reasoning modules that augment basic prediction with structured intermediate steps, tool interaction, or deliberation. All reasoning strategies inherit from `dspy.Module` and dynamically modify underlying `dspy.Signature` definitions to incorporate reasoning traces, tool lists, turn budgets, or historical context.

The primary reasoning strategies covered in this section are:
- `dspy.ChainOfThought`: Step-by-step reasoning prior to generating final output fields.
- `dspy.ReAct`: Structured-history agent loop interleaving reasoning and tool calls.
- `dspy.ReActV2`: Deprecated compatibility alias for `dspy.ReAct` [dspy/predict/react_v2.py:6-21]().
- `dspy.MultiChainComparison`: Deliberation across multiple student attempts to synthesize an accurate rationale and answer [dspy/predict/multi_chain_comparison.py:7-54]().
- Program-of-Thought and Code-based Reasoning (`dspy.RLM`): Iterative execution environments.

Sources: [dspy/predict/react.py:37-50](), [dspy/predict/react_v2.py:6-21](), [dspy/predict/multi_chain_comparison.py:7-54]()

## Module Architecture & Data Flow

Reasoning modules transform signatures at initialization and manage iterative turns during execution. The following diagram bridges Natural Language Space (the abstract agent goals and instructions) to Code Entity Space (the classes, methods, and data structures implementing the loop).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserIntent[""User Task & Goal Spec""]
        NLPrompt[""Structured Prompt & Turn Instructions""]
        ToolDesc[""Tool Description & Schemas""]
    end

    subgraph "CodeEntitySpace"
        ModuleBase["dspy.Module<br/>dspy/primitives/module.py"]
        ReActClass["dspy.ReAct<br/>dspy/predict/react.py"]
        PredictInner["dspy.Predict<br/>dspy/predict/predict.py"]
        ToolClass["dspy.Tool<br/>dspy/adapters/types/tool.py"]
        HistoryObj["dspy.History<br/>dspy/adapters/types/history.py"]
        
        ModuleBase --> ReActClass
        ReActClass --> PredictInner
        ReActClass --> ToolClass
        ReActClass --> HistoryObj
    end

    UserIntent --> ReActClass
    NLPrompt --> PredictInner
    ToolDesc --> ToolClass
```

Title: Reasoning Module Architecture and Natural-to-Code Mapping

Sources: [dspy/predict/react.py:37-80](), [docs/docs/diving-deeper/react.md:36-70]()

## ChainOfThought & Native Reasoning Support

`dspy.ChainOfThought` wraps a signature by prepending or inserting a reasoning field, guiding the model to generate an explicit rationale before emitting the requested output fields.

### Native Reasoning Support

Modern language models feature native reasoning tokens or provider-managed reasoning blocks (e.g., OpenAI o1/o3, DeepSeek R1). DSPy's adapter layer and `dspy.Predict` / `dspy.ChainOfThought` capture these features through model responses. When `supports_reasoning` is enabled on dummy or provider LMs, reasoning effort configurations are passed via request metadata [tests/predict/test_react.py:11-15](), [tests/predict/test_react.py:165-183]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        StepByStep[""Chain-of-Thought Reasoning""]
        ModelThinking[""Native Model Reasoning Block""]
    end

    subgraph "CodeEntitySpace"
        CoT["dspy.ChainOfThought"]
        Pred["dspy.Predict"]
        Adapter["dspy.Adapter"]
        LM["dspy.LM"]
        
        CoT --> Pred
        Pred --> Adapter
        Adapter --> LM
    end

    StepByStep --> CoT
    ModelThinking --> LM
```

Title: Native and Prompt-Based Reasoning Data Flow

Sources: [tests/predict/test_react.py:11-15](), [tests/predict/test_react.py:165-183]()

## ReAct and ReActV2

`dspy.ReAct` implements a general-purpose tool-using agent loop. In DSPy 3.5, `dspy.ReAct` uses structured `dspy.History`, typed output submission via a built-in `submit` tool, and supports both synchronous and asynchronous execution [docs/docs/diving-deeper/react.md:3-8]().

### Initialization & Reserved Keys

When initialized, `ReAct` validates that the user's signature does not collide with reserved prediction keys (`history`, `termination_reason`) or reserved input keys (`history`, `tools`, `turn_budget`) [dspy/predict/react.py:17-31](). It automatically registers a `submit` tool whose argument schema is constructed dynamically from the signature's output fields [dspy/predict/react.py:81-105]().

```python
# Example initialization pattern
agent = dspy.ReAct("question -> answer", tools=[lookup], max_iters=10)
```

`dspy.ReActV2` is maintained as a deprecated compatibility subclass that issues a `DeprecationWarning` upon construction and delegates directly to `dspy.ReAct` [dspy/predict/react_v2.py:6-21]().

Sources: [dspy/predict/react.py:17-105](), [dspy/predict/react_v2.py:6-21](), [docs/docs/diving-deeper/react.md:3-8]()

### Execution Loop and History Management

`ReAct` maintains an internal turn budget and history. Every turn appends events to a `dspy.History` instance, ensuring that every request builds upon a consistent message prefix for provider prompt caching [dspy/predict/react.py:27-44]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Init["ReAct.__init__<br/>dspy/predict/react.py"]
        MakeSig["_make_react_signature<br/>dspy/predict/react.py"]
        TurnLoop["forward() / aforward()<br/>dspy/predict/react.py"]
        ToolExec["Tool.__call__<br/>dspy/adapters/types/tool.py"]
        SubmitCheck["submit tool validation<br/>dspy/predict/react.py"]
    end

    Init --> MakeSig
    MakeSig --> TurnLoop
    TurnLoop --> ToolExec
    ToolExec --> TurnLoop
    TurnLoop --> SubmitCheck
```

Title: ReAct Execution Lifecycle

Sources: [dspy/predict/react.py:37-150](), [docs/docs/diving-deeper/tools.md:39-58]()

## MultiChainComparison

`dspy.MultiChainComparison` implements a multi-chain deliberation strategy where multiple independent reasoning attempts (student attempts) are gathered and evaluated together by a final synthesis predictor [dspy/predict/multi_chain_comparison.py:7-54]().

### Implementation Details

- **Initialization**: Takes a signature and parameter `M` (number of parallel chains, default 3), appending input fields `reasoning_attempt_1` through `reasoning_attempt_M` and prepending a `rationale` output field [dspy/predict/multi_chain_comparison.py:8-34]().
- **Forward Pass**: Extracts rationales and answers from a sequence of completion dictionaries (`completions`), formats them into student attempt prefixes, and invokes the internal `Predict` module [dspy/predict/multi_chain_comparison.py:35-54]().

```python
# MultiChainComparison structure
mcc = dspy.MultiChainComparison("question -> answer", M=3)
```

Sources: [dspy/predict/multi_chain_comparison.py:7-54]()

## ProgramOfThought and Code-Based Reasoning

Code-based reasoning strategies (such as `ProgramOfThought` and `dspy.RLM`) generate executable Python code blocks that run within isolated interpreters (e.g., Pyodide/Deno WASM sandboxes) [docs/tests/predict/snapshots/rlm_python_interpreter_lm_request.json:1-48]().

- **RLM (Recursive Language Model)**: Exposes a REPL environment where the model can execute code, query sub-LLMs via `llm_query()` or `llm_query_batched()`, instantiate sub-agents (`dspy.Predict`, `dspy.ReAct`, `dspy.RLM`), and explicitly call `SUBMIT(answer)` when complete [docs/tests/predict/snapshots/rlm_python_interpreter_lm_request.json:10]().

Sources: [docs/tests/predict/snapshots/rlm_python_interpreter_lm_request.json:1-48]()

---

# Page: Tool Integration & Function Calling

# Tool Integration & Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/tools/InterpreterPool.md](docs/docs/api/tools/InterpreterPool.md)
- [docs/docs/api/tools/index.md](docs/docs/api/tools/index.md)
- [docs/docs/learn/programming/mcp.md](docs/docs/learn/programming/mcp.md)
- [docs/docs/tutorials/mcp/index.md](docs/docs/tutorials/mcp/index.md)
- [dspy/adapters/types/tool.py](dspy/adapters/types/tool.py)
- [dspy/primitives/interpreter_pool.py](dspy/primitives/interpreter_pool.py)
- [dspy/utils/langchain_tool.py](dspy/utils/langchain_tool.py)
- [dspy/utils/mcp.py](dspy/utils/mcp.py)
- [tests/adapters/test_tool.py](tests/adapters/test_tool.py)
- [tests/primitives/test_interpreter_pool.py](tests/primitives/test_interpreter_pool.py)
- [tests/utils/resources/mcp_server.py](tests/utils/resources/mcp_server.py)
- [tests/utils/test_langchain_tool.py](tests/utils/test_langchain_tool.py)
- [tests/utils/test_mcp.py](tests/utils/test_mcp.py)

</details>



## Purpose and Scope

This document explains how to integrate external tools and enable function calling in DSPy programs. It covers the `dspy.Tool` and `dspy.ToolCalls` types, external tool converters for LangChain and the Model Context Protocol (MCP), the orchestration of tools via `dspy.ReAct` and `dspy.CodeAct`, and the underlying adapter system that maps Python functions to language model (LM) function-calling schemas.

Sources: [dspy/adapters/types/tool.py:28-82](), [dspy/utils/langchain_tool.py:10-47](), [dspy/utils/mcp.py:54-86]()

---

## Overview of Tool Integration

DSPy treats tools as first-class citizens through a type-based system. Any Python callable, LangChain tool, or MCP tool can be transformed into a unified `dspy.Tool` that a language model can reason about and invoke.

**Core Components:**
- **`dspy.Tool`**: A wrapper class that inspects Python functions or external schemas to extract metadata (name, docstring, arguments, and type hints) for the LM [dspy/adapters/types/tool.py:28-42]().
- **`dspy.ToolCalls`**: A container for one or more tool invocations generated by an LM [tests/adapters/test_tool.py:8]().
- **`convert_langchain_tool`**: Converts LangChain `BaseTool` instances into DSPy tools [dspy/utils/langchain_tool.py:10-47]().
- **`convert_mcp_tool`**: Bridges Model Context Protocol (MCP) servers and client sessions into DSPy tools [dspy/utils/mcp.py:54-86]().
- **`dspy.ReAct`**: A module implementing the "Reasoning and Acting" paradigm, interleaving thought, tool selection, and observation [docs/docs/learn/programming/mcp.md:68-77]().
- **`dspy.CodeAct`**: An agentic module that generates and executes Python code snippets. (Note: `CodeAct` is deprecated in favor of `dspy.RLM`) [docs/docs/api/modules/CodeAct.md:3-5]().

### Tool Registration Workflow

When a function or external tool schema is registered, DSPy bridges **Natural Language Space** and **Code Entity Space**:

1. **Introspection & Parsing**: `dspy.Tool` uses `inspect.signature` and `get_type_hints` to inspect callables and build JSON schemas [dspy/adapters/types/tool.py:89-115]().
2. **Schema Adaptation**: External frameworks like LangChain and MCP translate their native tool definitions into DSPy's schema format [dspy/utils/langchain_tool.py:31-38](), [dspy/utils/mcp.py:78-79]().
3. **Execution & Validation**: When the LM selects a tool, arguments are validated against the JSON schema, converted (including nested Pydantic models), and executed [dspy/adapters/types/tool.py:127-151]().

Sources: [dspy/adapters/types/tool.py:28-151](), [dspy/utils/langchain_tool.py:10-47](), [dspy/utils/mcp.py:54-86]()

---

## The `dspy.Tool` Type System & Registration

The `dspy.Tool` class is the primary bridge between standard Python code and LM-accessible functions. It inherits from `dspy.Type` [dspy/adapters/types/tool.py:28]().

### Initialization & Metadata Extraction
Users can explicitly specify `name`, `desc`, `args`, `arg_types`, and `arg_desc`, or let `dspy.Tool` automatically infer them from the provided callable [dspy/adapters/types/tool.py:43-81]():
- **Name**: Extracted from `__name__` or the class name of a callable object [dspy/adapters/types/tool.py:90]().
- **Description**: Extracted from the function or class docstring (`__doc__`) [dspy/adapters/types/tool.py:91]().
- **Arguments**: JSON schemas generated for each parameter using `TypeAdapter` or Pydantic model introspection [dspy/adapters/types/tool.py:109-115]().

### Complex Type & Default Serialization Support
DSPy handles complex nested types and non-JSON-serializable defaults (such as `Enum`, `datetime.date`, or `Decimal`) by converting them during schema generation [tests/adapters/test_tool.py:149-175](). During invocation, `_validate_and_parse_args` validates runtime arguments against JSON schemas and wraps nested Pydantic models correctly [dspy/adapters/types/tool.py:127-151]().

**Diagram: Tool Introspection and Validation Flow**

```mermaid
graph TD
    subgraph "Code Entity Space"
        Func["Callable / Method<br/>(func: Callable)"]
        PydanticModel["Pydantic BaseModel<br/>(Argument Type)"]
    end

    subgraph "dspy.adapters.types.tool.py"
        Introspect["Tool.__init__()<br/>_parse_function()"]
        SchemaGen["TypeAdapter / JSON Schema Generator"]
        Validate["_validate_and_parse_args()"]
    end

    subgraph "Natural Language Space"
        LM_Desc["Tool Description<br/>(self.desc)"]
        LM_Args["Argument Schema<br/>(self.args)"]
    end

    Func --> Introspect
    PydanticModel --> Introspect
    Introspect --> SchemaGen
    SchemaGen --> LM_Desc
    SchemaGen --> LM_Args
    
    LM_Args -.->|"LM Tool Call"| Validate
    Validate -->|"Validated & Parsed Args"| Func
```
Sources: [dspy/adapters/types/tool.py:28-151](), [tests/adapters/test_tool.py:149-175]()

---

## External Tool Converters

DSPy provides built-in utilities to ingest tools from popular ecosystem libraries without rewriting them.

### LangChain Tool Conversion
The `convert_langchain_tool` function converts any LangChain `BaseTool` (created via `@tool` or by subclassing `BaseTool`) into a DSPy `Tool` [dspy/utils/langchain_tool.py:10-21](). It extracts the `args_schema`, maps model fields to argument types and descriptions, and wraps `ainvoke` for execution [dspy/utils/langchain_tool.py:22-47]().

```python
from dspy.utils.langchain_tool import convert_langchain_tool
# dspy_tool = convert_langchain_tool(langchain_base_tool)
```
Sources: [dspy/utils/langchain_tool.py:10-47]()

### Model Context Protocol (MCP) Integration
DSPy supports tools exposed via the Model Context Protocol (MCP) across both SDK v1 and v2 [docs/docs/learn/programming/mcp.md:25](). The `convert_mcp_tool` function takes an MCP client/session and an MCP tool definition, converting its `input_schema` into DSPy argument definitions and building an async execution wrapper [dspy/utils/mcp.py:54-86]().

- **Result Modes**: By default (`result_mode="text"`), MCP tool results are converted to text or string contents [dspy/utils/mcp.py:27-51](). Setting `result_mode="structured"` returns structured content directly when available [dspy/utils/mcp.py:48-49]().

```python
import dspy
from mcp import ClientSession

# dspy_tool = convert_mcp_tool(session, mcp_tool_obj, result_mode="text")
```
Sources: [dspy/utils/mcp.py:1-86](), [docs/docs/learn/programming/mcp.md:25-192]()

---

## Tools in Agents: ReAct and CodeAct

### ReAct (`dspy.ReAct`)
The `dspy.ReAct` module implements the Reasoning and Acting pattern, interleaving thought, tool selection, and observation [docs/docs/learn/programming/mcp.md:68-77]().
1. **Thought**: The LM generates a reasoning step.
2. **Action**: The LM invokes one or more tools via `dspy.ToolCalls`.
3. **Observation**: The tools execute, and results populate the agent trajectory.
4. **Termination**: Execution terminates when the model produces a final answer or reaches `max_iters` [docs/docs/learn/programming/mcp.md:76]().

### CodeAct and Deprecation
`dspy.CodeAct` combines code generation with sandboxed execution [docs/docs/api/modules/CodeAct.md:37-38](). However, `CodeAct` is deprecated in favor of `dspy.RLM` (Recursive Language Model), which offers superior REPL-driven recursive reasoning and interpreter pooling [docs/docs/api/tools/InterpreterPool.md:3-6]().

Sources: [docs/docs/learn/programming/mcp.md:68-77](), [docs/docs/api/modules/CodeAct.md:3-5](), [docs/docs/api/tools/InterpreterPool.md:3-6]()

---

## Practical Examples

### Basic ReAct with Python Functions
```python
import dspy

def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return f"The weather in {city} is sunny"

react_agent = dspy.ReAct(
    signature="question -> answer",
    tools=[get_weather],
    max_iters=5
)

# result = react_agent(question="What's the weather in Tokyo?")
```
Sources: [docs/docs/learn/programming/mcp.md:68-79]()

### Converting and Using MCP Tools
```python
import asyncio
import dspy
from mcp import ClientSession
from mcp.client.stdio import stdio_client
import sys
from pathlib import Path

async def main():
    # Example establishing an MCP stdio session and converting tools
    pass
```
Sources: [docs/docs/learn/programming/mcp.md:110-166]()

---

# Page: Custom Types & Multimodal Support

# Custom Types & Multimodal Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/primitives/Audio.md](docs/docs/api/primitives/Audio.md)
- [docs/docs/api/primitives/BoundingBox.md](docs/docs/api/primitives/BoundingBox.md)
- [docs/docs/api/primitives/Image.md](docs/docs/api/primitives/Image.md)
- [docs/docs/api/primitives/index.md](docs/docs/api/primitives/index.md)
- [docs/docs/diving-deeper/adapters.md](docs/docs/diving-deeper/adapters.md)
- [dspy/adapters/types/audio.py](dspy/adapters/types/audio.py)
- [dspy/adapters/types/base_type.py](dspy/adapters/types/base_type.py)
- [dspy/adapters/types/bounding_box.py](dspy/adapters/types/bounding_box.py)
- [dspy/adapters/types/citation.py](dspy/adapters/types/citation.py)
- [dspy/adapters/types/code.py](dspy/adapters/types/code.py)
- [dspy/adapters/types/document.py](dspy/adapters/types/document.py)
- [dspy/adapters/types/file.py](dspy/adapters/types/file.py)
- [dspy/adapters/types/image.py](dspy/adapters/types/image.py)
- [dspy/adapters/types/reasoning.py](dspy/adapters/types/reasoning.py)
- [tests/adapters/test_audio.py](tests/adapters/test_audio.py)
- [tests/adapters/test_base_type.py](tests/adapters/test_base_type.py)
- [tests/adapters/test_bounding_box.py](tests/adapters/test_bounding_box.py)
- [tests/adapters/test_citation.py](tests/adapters/test_citation.py)
- [tests/adapters/test_code.py](tests/adapters/test_code.py)
- [tests/adapters/test_document.py](tests/adapters/test_document.py)
- [tests/adapters/test_resource_loading.py](tests/adapters/test_resource_loading.py)
- [tests/signatures/test_adapter_file.py](tests/signatures/test_adapter_file.py)
- [tests/signatures/test_adapter_image.py](tests/signatures/test_adapter_image.py)

</details>



This page documents DSPy's custom type system, which enables signatures to carry structured, non-text modalities (images, audio, files, code, documents, bounding boxes) and semantic annotations (reasoning, tool calls, citations) through the adapter pipeline (`dspy/adapters/types/base_type.py`) [dspy/adapters/types/base_type.py:1-25](). The type system controls how field values are serialized into model requests and how model responses are parsed back into typed Python objects.

---

## The `Type` Extension System & Marker Architecture

All custom DSPy types inherit from `dspy.Type`, which is a subclass of `pydantic.BaseModel` [dspy/adapters/types/base_type.py:24-25](). Subclasses implement custom formatting, response extraction, and feature adaptation hooks.

| Class Method / Attribute | Purpose & Code Pointer |
|---|---|
| `Type.format()` | Renders the type instance into a string or a list of `dspy.lm15` content parts (`ImagePart`, `AudioPart`, `DocumentPart`, etc.) [dspy/adapters/types/base_type.py:46-47]() |
| `Type.adapt_to_native_lm_feature(...)` | Modifies the `Signature` and `lm_kwargs` before dispatch to activate native provider features (e.g., reasoning effort) [dspy/adapters/types/base_type.py:94-116]() |
| `Type.parse_lm_response(response)` | Extracts typed values directly from `dspy.lm15.Response` parts when native features are utilized [dspy/adapters/types/base_type.py:137-146]() |
| `Type.is_streamable()` | Returns a boolean indicating if the custom type supports incremental streaming [dspy/adapters/types/base_type.py:119-121]() |
| `Type.parse_stream_chunk(chunk)` | Parses partial streaming deltas into type instances [dspy/adapters/types/base_type.py:123-134]() |
| `parts_from_text(text)` | Reconstructs content parts from text containing `CUSTOM_TYPE_START_IDENTIFIER` markers [dspy/adapters/types/base_type.py:149-175]() |

Sources: `dspy/adapters/types/base_type.py` [dspy/adapters/types/base_type.py:1-181]()

---

## Built-In Custom Types Catalog

The custom type ecosystem encompasses multimodal inputs, spatial data, document chunks, references, and reasoning handles.

```mermaid
classDiagram
    class Type["Type\ndspy/adapters/types/base_type.py"] {
        +format() list[Part] | str
        +description() str
        +adapt_to_native_lm_feature(signature, field_name, lm, lm_kwargs) Signature
        +parse_lm_response(response) Type
        +is_streamable() bool
        +parse_stream_chunk(chunk) Type
    }

    class Image["Image\ndspy/adapters/types/image.py"] {
        +url: str
        +from_url(url, verify, timeout) Image
        +from_path(file_path) Image
        +format() list[ImagePart] | str
    }

    class Audio["Audio\ndspy/adapters/types/audio.py"] {
        +data: str
        +audio_format: str
        +from_url(url, verify, timeout) Audio
        +from_path(file_path) Audio
        +from_array(array, sampling_rate, format) Audio
    }

    class File["File\ndspy/adapters/types/file.py"] {
        +file_data: str
        +file_id: str
        +filename: str
        +from_path(file_path) File
        +from_bytes(raw_bytes) File
    }

    class Document["Document\ndspy/adapters/types/document.py"] {
        +data: str
        +title: str
        +media_type: str
        +context: str
        +format() list
    }

    class Citations["Citations\ndspy/adapters/types/citation.py"] {
        +citations: list[Citation]
        +from_dict_list(dicts) Citations
    }

    class Reasoning["Reasoning\ndspy/adapters/types/reasoning.py"] {
        +content: str
        +adapt_to_native_lm_feature(...)
        +parse_lm_response(response) Reasoning
    }

    class BoundingBox["BoundingBox\ndspy/adapters/types/bounding_box.py"] {
        +top: float
        +bottom: float
        +left: float
        +right: float
    }

    Type <|-- Image
    Type <|-- Audio
    Type <|-- File
    Type <|-- Document
    Type <|-- Citations
    Type <|-- Reasoning
    Type <|-- BoundingBox
```

Sources: `dspy/adapters/types/base_type.py` [dspy/adapters/types/base_type.py:24-147](), `dspy/adapters/types/image.py` [dspy/adapters/types/image.py:25-115](), `dspy/adapters/types/audio.py` [dspy/adapters/types/audio.py:28-156](), `dspy/adapters/types/document.py` [dspy/adapters/types/document.py:11-82](), `dspy/adapters/types/citation.py` [dspy/adapters/types/citation.py:13-115](), `dspy/adapters/types/reasoning.py` [dspy/adapters/types/reasoning.py:13-101]()

---

## Multimodal & Spatial Types (`Image`, `Audio`, `File`, `BoundingBox`)

### Image (`dspy.Image`)
`dspy.Image` handles normalization of strings, bytes, PIL images, or dicts into base64 data URIs or plain URLs [dspy/adapters/types/image.py:35-80](). Construction and validation do not trigger automatic network or filesystem access; local files must be read via `Image.from_path(file_path)` and remote targets via `Image.from_url(url)` [dspy/adapters/types/image.py:51-114](). Its `.format()` method returns `ImagePart` descriptors [dspy/adapters/types/image.py:83-94]().

### Audio (`dspy.Audio`)
`dspy.Audio` maintains base64-encoded audio payloads and format tags (`wav`, `mp3`, etc.) [dspy/adapters/types/audio.py:28-64](). It provides explicit loaders: `Audio.from_path()`, `Audio.from_url()`, and `Audio.from_array()` (which requires `soundfile` to serialize numpy-like arrays) [dspy/adapters/types/audio.py:84-156]().

### File (`dspy.File`)
`dspy.File` manages generic binary and text files using `file_data` (Data URIs), `file_id` (provider identifiers), or `filename` [tests/adapters/test_resource_loading.py:102-170]().

### BoundingBox (`dspy.BoundingBox`)
`dspy.BoundingBox` validates normalized spatial boundaries (`top`, `bottom`, `left`, `right` float coordinates between 0 and 1) [tests/adapters/test_bounding_box.py:25-43](). It integrates with structured output validation across `dspy.JSONAdapter` and `dspy.XMLAdapter` [tests/adapters/test_bounding_box.py:45-107]().

Sources: `dspy/adapters/types/image.py` [dspy/adapters/types/image.py:25-125](), `dspy/adapters/types/audio.py` [dspy/adapters/types/audio.py:28-164](), `tests/adapters/test_resource_loading.py` [tests/adapters/test_resource_loading.py:92-170](), `tests/adapters/test_bounding_box.py` [tests/adapters/test_bounding_box.py:25-107]()

---

## Document & Citation Management (`Document`, `Citations`)

### Document (`dspy.Document`)
`dspy.Document` defines context items for citation-enabled tasks [dspy/adapters/types/document.py:11-56](). It accepts text data, an optional `title`, `media_type` (`text/plain` or `application/pdf`), and `context` metadata [dspy/adapters/types/document.py:58-62](). The `.format()` method serializes titles and content into text or document parts [dspy/adapters/types/document.py:63-81]().

### Citations (`dspy.Citations`)
`dspy.Citations` parses structured source attribution references returned by language models (such as Anthropic's Citations API) [dspy/adapters/types/citation.py:13-85](). It houses nested `Citations.Citation` sub-models tracking `cited_text`, `document_index`, `document_title`, `url`, and character offset ranges [dspy/adapters/types/citation.py:59-85]().

Sources: `dspy/adapters/types/document.py` [dspy/adapters/types/document.py:11-82](), `dspy/adapters/types/citation.py` [dspy/adapters/types/citation.py:13-116]()

---

## Semantic & Native Feature Types (`Reasoning`, `Code`)

### Reasoning (`dspy.Reasoning`)
`dspy.Reasoning` captures internal model chain-of-thought tokens or explicit thinking blocks [dspy/adapters/types/reasoning.py:13-23](). 
- **Native Adaptation:** `Reasoning.adapt_to_native_lm_feature()` detects model capability (`lm.supports_reasoning`), sets `reasoning_effort` in `lm_kwargs`, and pops the reasoning field from the active signature to delegate generation to the provider's native reasoning engine [dspy/adapters/types/reasoning.py:60-95]().
- **Response Parsing:** `Reasoning.parse_lm_response()` collects text from `dspy.lm15.ThinkingPart` objects in the returned `Response` [dspy/adapters/types/reasoning.py:96-101]().
- **String Duck-Typing:** `Reasoning` delegates string operations (e.g., `.strip()`, `.lower()`) to its internal `.content` field via `__getattr__` [dspy/adapters/types/reasoning.py:165-182]().

### Code (`dspy.Code`)
`dspy.Code` represents executable source snippets, supporting syntax tagging via `dspy.Code["python"]` and automatic markdown block extraction [docs/docs/diving-deeper/adapters.md:29-30]().

Sources: `dspy/adapters/types/reasoning.py` [dspy/adapters/types/reasoning.py:13-182](), `docs/docs/diving-deeper/adapters.md` [docs/docs/diving-deeper/adapters.md:25-34]()

---

## Multimodal Data Flow & Adapter Integration

The following diagram bridges Natural Language Space to Code Entity Space, detailing how custom types flow from predictor calls through adapter processing to `dspy.lm15` execution layers.

Diagram: Multimodal Data Flow across Code Entities
```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Predictor as "dspy.Predict"
    participant Adapter as "dspy.ChatAdapter / XMLAdapter"
    participant BaseType as "dspy.adapters.types.base_type"
    participant ImageType as "dspy.adapters.types.image.Image"
    participant LM15 as "dspy.lm15.Request"

    User->>Predictor: "predictor(image=Image.from_path('test.png'))"
    Predictor->>Adapter: "format(signature, inputs)"
    Note over Adapter: "Serializes field markers and inline content"
    Adapter->>BaseType: "parts_from_text(rendered_prompt)"
    BaseType->>ImageType: "Image.format()"
    ImageType-->>BaseType: "returns List[ImagePart]"
    BaseType-->>Adapter: "returns tuple(Part, ...)"
    Adapter->>LM15: "Constructs Request with content parts"
```

Sources: `dspy/adapters/types/base_type.py` [dspy/adapters/types/base_type.py:149-175](), `dspy/adapters/types/image.py` [dspy/adapters/types/image.py:83-94](), `docs/docs/diving-deeper/adapters.md` [docs/docs/diving-deeper/adapters.md:19-24]()

---

## Architectural Mapping: Signatures, Adapters, and Engine Execution

Diagram: Architectural Component Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Sig["dspy.Signature"]
        Field["dspy.InputField / OutputField"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TypeClass["dspy.adapters.types.base_type.Type"]
        SubTypes["Image, Audio, File, Reasoning, Citations"]
        AdapterImpl["dspy.adapters.XMLAdapter / JSONAdapter"]
        EngineLayer["dspy.clients.engines.lm15_engine"]
    end

    Sig --> Field
    Field -.-> TypeClass
    TypeClass --> SubTypes
    SubTypes --> AdapterImpl
    AdapterImpl --> EngineLayer
```

Sources: `dspy/adapters/types/base_type.py` [dspy/adapters/types/base_type.py:24-147](), `docs/docs/diving-deeper/adapters.md` [docs/docs/diving-deeper/adapters.md:5-25]()

---

# Page: Module Composition & Refinement

# Module Composition & Refinement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/evaluation/CompleteAndGrounded.md](docs/docs/api/evaluation/CompleteAndGrounded.md)
- [docs/docs/api/evaluation/SemanticF1.md](docs/docs/api/evaluation/SemanticF1.md)
- [docs/docs/api/modules/BestOfN.md](docs/docs/api/modules/BestOfN.md)
- [docs/docs/api/modules/ChainOfThought.md](docs/docs/api/modules/ChainOfThought.md)
- [docs/docs/api/modules/Module.md](docs/docs/api/modules/Module.md)
- [docs/docs/api/modules/MultiChainComparison.md](docs/docs/api/modules/MultiChainComparison.md)
- [docs/docs/api/modules/Predict.md](docs/docs/api/modules/Predict.md)
- [docs/docs/api/modules/Refine.md](docs/docs/api/modules/Refine.md)
- [dspy/dsp/utils/settings.py](dspy/dsp/utils/settings.py)
- [dspy/predict/avatar/__init__.py](dspy/predict/avatar/__init__.py)
- [dspy/predict/avatar/avatar.py](dspy/predict/avatar/avatar.py)
- [dspy/predict/avatar/models.py](dspy/predict/avatar/models.py)
- [dspy/predict/avatar/signatures.py](dspy/predict/avatar/signatures.py)
- [dspy/predict/parallel.py](dspy/predict/parallel.py)
- [dspy/teleprompt/avatar_optimizer.py](dspy/teleprompt/avatar_optimizer.py)
- [dspy/utils/parallelizer.py](dspy/utils/parallelizer.py)
- [tests/examples/test_baleen.py](tests/examples/test_baleen.py)
- [tests/predict/test_best_of_n.py](tests/predict/test_best_of_n.py)
- [tests/predict/test_parallel.py](tests/predict/test_parallel.py)
- [tests/predict/test_refine.py](tests/predict/test_refine.py)
- [tests/utils/test_parallelizer.py](tests/utils/test_parallelizer.py)
- [tests/utils/test_settings.py](tests/utils/test_settings.py)

</details>



## Purpose and Scope

This page documents DSPy's module composition patterns for building complex programs from simpler components. It covers the `Parallel`, `BestOfN`, `Refine`, and `Ensemble` modules that enable concurrent execution, output selection, iterative refinement, and aggregation. It also details agentic modules (`ReAct` and `Avatar`) which compose reasoning and tool-use cycles, and the `Retry` mechanism for error handling and validation recovery.

For basic prediction modules like `Predict`, see [3.1 Predict Module](). For reasoning strategies like `ChainOfThought`, see [3.2 Reasoning Strategies](). For tool integration, see [3.3 Tool Integration & Function Calling]().

---

## Composition Architecture

DSPy modules follow a composable architecture where modules can wrap, coordinate, or chain other modules. This design enables both simple and complex composition patterns.

### Module Wrapping and Coordination

DSPy provides distinct approaches to combining modules:

| Pattern | Description | Examples | Use Case |
|---------|-------------|----------|----------|
| **Wrapping** | One module internally uses another to extend its behavior. | `ChainOfThought` wraps `Predict` [dspy/predict/chain_of_thought.py:12-35]() | Adding reasoning or structure to a single step. |
| **Coordination** | A module manages the execution flow of multiple sub-modules. | `ReAct`, `Parallel`, `BestOfN`, `Avatar`, `Ensemble` | Multi-step reasoning, tool use, concurrent exploration, or result aggregation. |

Sources: [dspy/predict/chain_of_thought.py:12-35](), [dspy/predict/avatar/avatar.py:22-54]()

---

## Parallel Execution & Aggregation

The `Parallel` module provides a utility for multi-threaded execution of `(module, example)` pairs [dspy/predict/parallel.py:9-22](). It abstracts the complexity of thread management, parallel execution, and isolation of global settings across tasks.

### Implementation Details
- **ParallelExecutor**: `Parallel` utilizes `ParallelExecutor` [dspy/utils/parallelizer.py:35-76]() to manage the underlying `ThreadPoolExecutor` and execution flow.
- **Context Isolation**: Each worker thread receives a copy of the parent's `thread_local_overrides`, ensuring that settings like language models (`lm`) or usage trackers do not leak between concurrent tasks [dspy/utils/parallelizer.py:149-161]().
- **Batch Method**: Most `dspy.Module` instances support a `.batch()` method which internally uses `Parallel` to execute multiple inputs concurrently [tests/predict/test_parallel.py:100-115]().
- **Error Handling**: The executor tracks `failed_indices` and an `exceptions_map` to provide robust error reporting and cancellation control when `max_errors` is exceeded [dspy/utils/parallelizer.py:58-63]().

Sources: [dspy/predict/parallel.py:9-127](), [dspy/utils/parallelizer.py:35-171](), [tests/predict/test_parallel.py:100-115]()

---

## Agentic Composition: ReAct and Avatar

Agentic modules compose reasoning steps with external tool execution in an iterative control loop.

### ReAct (Reasoning and Acting)
`ReAct` implements an iterative loop where the model selects a tool, receives an observation, and updates its trajectory [dspy/predict/react.py:16-23]().
- **Polymorphism**: Generalized to work over any `Signature` [dspy/predict/react.py:22-23]().
- **Internal Modules**: Uses a `Predict` module for the `react_signature` (deciding thoughts and tool calls) and a `ChainOfThought` module for final fallback extractions [dspy/predict/react.py:87-88]().

### Avatar
`Avatar` is a dynamic agentic module that uses `TypedPredictor` and signature modification to handle multi-turn tool use [dspy/predict/avatar/avatar.py:22-52]().
- **Dynamic Signatures**: Unlike fixed reasoning chains, `Avatar` updates its signature dynamically at each iteration using `_update_signature` [dspy/predict/avatar/avatar.py:68-100]().
- **State Progression**: It appends `action_{idx}` and `result_{idx}` fields to the `Actor` signature to maintain a structured history of tool interactions [dspy/predict/avatar/avatar.py:73-80]().
- **Tool Handling**: It uses a `finish_tool` to signal task completion and extract the final `Prediction` [dspy/predict/avatar/avatar.py:34-40]().

### Code Entity Space: Agentic Flow

```mermaid
graph TB
    subgraph "dspy/predict/avatar/avatar.py"
        Avatar["Avatar"]
        UpdateSig["_update_signature"]
        ActorPred["actor (TypedPredictor)"]
        CallTool["_call_tool"]
    end

    subgraph "dspy/predict/avatar/signatures.py"
        ActorSig["Actor (Signature)"]
    end

    subgraph "dspy/predict/avatar/models.py"
        Action["Action"]
        ActionOutput["ActionOutput"]
    end

    Avatar -->|"initializes with"| ActorSig
    Avatar -->|"loops via"| ActorPred
    ActorPred -->|"returns"| Action
    Avatar -->|"executes"| CallTool
    CallTool -->|"records"| ActionOutput
    Avatar -->|"calls"| UpdateSig
    UpdateSig -->|"appends fields to"| ActorSig
```
**Diagram: Avatar Implementation Entities**

Sources: [dspy/predict/avatar/avatar.py:22-163](), [dspy/predict/avatar/signatures.py:5-20](), [dspy/predict/avatar/models.py:1-27](), [dspy/predict/react.py:16-118]()

---

## Error Handling: The Retry Mechanism

The `Retry` module provides a way to handle validation failures and assertion errors by passing error feedback back to the language model for correction. It wraps an existing module and modifies its signature to accept feedback fields.

1. **Signature Expansion**: Creates a new signature by adding `past_[field]` input fields for every output field in the original signature, plus a `feedback` field [dspy/predict/retry.py:16-32]().
2. **Backtracking Integration**: During execution, it checks `dspy.settings` to determine if validation or assertion failures occurred, triggering retry cycles with updated past outputs and feedback instructions [dspy/predict/retry.py:52-74]().

Sources: [dspy/predict/retry.py:8-74]()

---

## Selection, Refinement, and Ensemble Patterns

### BestOfN
The `BestOfN` module executes a sub-module up to `N` times with distinct `rollout_id` values and randomized sampling configurations [dspy/predict/best_of_n.py:7-19](). It selects the first prediction meeting a score `threshold` defined by a `reward_fn`, or returns the highest-scoring prediction across all attempts [dspy/predict/best_of_n.py:53-74]().

### Refine
`Refine` extends the candidate generation concept by providing explicit feedback between subsequent execution attempts. If a prediction fails to meet the specified `threshold`, it analyzes the execution trajectory and reward to generate corrective advice [dspy/predict/refine.py:15-40](). This advice is supplied as a hint parameter to the module's signature in subsequent rollouts [dspy/predict/refine.py:121-130]().

### Ensemble & Aggregation Patterns
Ensembling combines outputs from multiple independent programs or module instances (e.g., via voting, consensus scoring, or programmatic aggregation) to reduce variance and improve robustness on complex tasks.

Sources: [dspy/predict/best_of_n.py:7-83](), [dspy/predict/refine.py:41-160](), [tests/predict/test_refine.py:1-80]()

---

## Optimization of Composed Modules

Composed programs and agentic loops can be optimized using specialized teleprompters such as `AvatarOptimizer` or `SIMBA`.

### Avatar Optimization Logic
1. **Evaluation**: Runs the agent across a dataset and calculates scores via a provided `metric` [dspy/teleprompt/avatar_optimizer.py:93-112]().
2. **Comparison**: Uses a `Comparator` signature to analyze performance patterns between successful (`pos_input_with_metrics`) and failed (`neg_input_with_metrics`) runs [dspy/teleprompt/avatar_optimizer.py:22-44]().
3. **Refinement**: Feeds insights into a `FeedbackBasedInstruction` signature to synthesize an upgraded instruction set for the agent [dspy/teleprompt/avatar_optimizer.py:47-64]().

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        ReasoningCycle["Reasoning Cycle"]
        ToolDefinitions["Tool Definition"]
        OptimizationFeedback["Optimization Feedback"]
    end

    subgraph "Code Entity Space"
        CoT["dspy.ChainOfThought"]
        AvatarModule["dspy.Avatar"]
        AvatarOpt["dspy.teleprompt.avatar_optimizer.AvatarOptimizer"]
        ComparatorSig["dspy.teleprompt.avatar_optimizer.Comparator"]
        FeedbackSig["dspy.teleprompt.avatar_optimizer.FeedbackBasedInstruction"]
    end

    ReasoningCycle -->|"implemented by"| CoT
    ReasoningCycle -->|"orchestrated by"| AvatarModule
    OptimizationFeedback -->|"generated by"| ComparatorSig
    OptimizationFeedback -->|"refined into prompt by"| FeedbackSig
    OptimizationFeedback -->|"applied by"| AvatarOpt
```
**Diagram: Mapping Agentic Concepts to DSPy Classes**

Sources: [dspy/teleprompt/avatar_optimizer.py:22-91](), [dspy/predict/avatar/avatar.py:22-54](), [dspy/predict/chain_of_thought.py:12-35]()

---

## Summary of Composition Modules

| Module | Implementation Class | Core Logic | File Reference |
|--------|----------------------|------------|----------------|
| **Parallel** | `dspy.Parallel` | Concurrent execution of multiple module calls via `ParallelExecutor` | [dspy/predict/parallel.py:9]() |
| **Avatar** | `dspy.Avatar` | Dynamic signature modification for multi-turn tool-using agents | [dspy/predict/avatar/avatar.py:22]() |
| **BestOfN** | `dspy.BestOfN` | Generates multiple candidates and selects the best based on a metric | [dspy/predict/best_of_n.py:7]() |
| **Refine** | `dspy.Refine` | Iteratively improves an initial output by providing previous attempts as context | [dspy/predict/refine.py:41]() |
| **ReAct** | `dspy.ReAct` | Iterative reasoning and tool-calling loop over any signature | [dspy/predict/react.py:16]() |
| **ChainOfThought** | `dspy.ChainOfThought` | Prepends a reasoning field to a signature and wraps it in `Predict` | [dspy/predict/chain_of_thought.py:12]() |

Sources: [dspy/predict/parallel.py:9-20](), [dspy/predict/avatar/avatar.py:22-30](), [dspy/predict/chain_of_thought.py:12-35](), [dspy/predict/react.py:16-41](), [dspy/predict/best_of_n.py:7-15](), [dspy/predict/refine.py:41-49]()

---

# Page: History & Conversation Management

# History & Conversation Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/modules/RLM.md](docs/docs/api/modules/RLM.md)
- [docs/docs/diving-deeper/built-in-module-variants.md](docs/docs/diving-deeper/built-in-module-variants.md)
- [docs/docs/diving-deeper/rlm.md](docs/docs/diving-deeper/rlm.md)
- [docs/docs/tutorials/build_ai_program/index.md](docs/docs/tutorials/build_ai_program/index.md)
- [docs/docs/tutorials/conversation_history/index.md](docs/docs/tutorials/conversation_history/index.md)
- [docs/docs/tutorials/core_development/index.md](docs/docs/tutorials/core_development/index.md)
- [docs/docs/tutorials/index.md](docs/docs/tutorials/index.md)
- [docs/docs/tutorials/jev_decisions/index.md](docs/docs/tutorials/jev_decisions/index.md)
- [docs/docs/tutorials/optimize_ai_program/index.md](docs/docs/tutorials/optimize_ai_program/index.md)
- [docs/docs/tutorials/rl_ai_program/index.md](docs/docs/tutorials/rl_ai_program/index.md)
- [docs/mkdocs.yml](docs/mkdocs.yml)
- [dspy/adapters/types/history.py](dspy/adapters/types/history.py)
- [dspy/predict/rlm.py](dspy/predict/rlm.py)
- [dspy/primitives/code_interpreter.py](dspy/primitives/code_interpreter.py)
- [dspy/primitives/repl_types.py](dspy/primitives/repl_types.py)
- [tests/predict/test_rlm.py](tests/predict/test_rlm.py)

</details>



This page documents DSPy's conversation history management capabilities through the `dspy.History` primitive. It covers how `dspy.History` is structured as a Pydantic model, how it maintains conversational context across multiple turns, how history is formatted into multi-turn messages via adapters (`dspy.adapters.base.Adapter`), and how it integrates with signatures, modules, and retrieval mechanisms.

## Overview & Scope

DSPy does not enforce automatic conversation history management inside `dspy.Module`. Instead, it provides the `dspy.History` primitive as an explicit container for multi-turn dialogues [docs/docs/tutorials/conversation_history/index.md:1-4](). This design gives developers complete control over conversation state, enabling flexible patterns for chatbots, iterative agents, and dialogue tracking.

The `dspy.History` class is defined in `dspy/adapters/types/history.py` and integrates directly with DSPy signatures and the adapter subsystem to translate structured turn dictionaries into provider-native message objects (`dspy.lm15.Message`) [dspy/adapters/types/history.py:15-110]().

Sources: [docs/docs/tutorials/conversation_history/index.md:1-4](), [dspy/adapters/types/history.py:15-110]()

## The History Class

### Structure and Implementation

`dspy.History` is implemented as a Pydantic model [dspy/adapters/types/history.py:15-18] with strict configuration parameters to ensure data consistency during execution.

| Attribute / Config | Type / Value | Description |
|--------------------|--------------|-------------|
| `messages` | `list[dict[str, Any]]` | List of conversation turns where each dictionary contains keys matching the associated signature fields [dspy/adapters/types/history.py:70]() |
| `frozen` | `True` | Ensures immutability of history instances [dspy/adapters/types/history.py:73]() |
| `str_strip_whitespace` | `True` | Strips whitespace from string values [dspy/adapters/types/history.py:74]() |
| `validate_assignment` | `True` | Validates assignments to model attributes [dspy/adapters/types/history.py:75]() |
| `extra` | `"forbid"` | Disallows unpredicted extra fields in history turns [dspy/adapters/types/history.py:76]() |

Key methods on `dspy.History`:
- `_serialize_messages`: Handles JSON serialization with fallback to `dspy.adapters.utils.serialize_for_json` [dspy/adapters/types/history.py:79-88]().
- `_remap_fields(names)`: Copies recorded field names to match an adapter's adapted signature without mutating the original caller instance [dspy/adapters/types/history.py:89-93]().
- `format(adapter, signature)`: Transforms recorded message dictionaries into a list of `dspy.lm15.Message` entities, accounting for native tool calls and REPL events [dspy/adapters/types/history.py:95-110]().

Sources: [dspy/adapters/types/history.py:15-110]()

### History as a Signature Field

To use history within a DSPy program, declare it as an `InputField` inside a `dspy.Signature` using the `dspy.History` type annotation [dspy/adapters/types/history.py:22-26]():

```python
class MySignature(dspy.Signature):
    question: str = dspy.InputField()
    history: dspy.History = dspy.InputField()
    answer: str = dspy.OutputField()
```

Sources: [dspy/adapters/types/history.py:22-26](), [docs/docs/tutorials/conversation_history/index.md:17-20]()

### Code Entity Space to Natural Language Space: History Transformation Flow

The following diagram illustrates how the code-level `dspy.History` entity in Code Entity Space is processed by `Adapter.format()` and transformed into structured prompt messages in Natural Language Space.

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space (Python)"]
        History["dspy.History"] -->|contains| Messages["messages: list[dict]"]
        Signature["dspy.Signature"] -->|defines| HistoryField["history: dspy.History"]
        Predict["dspy.Predict"] -->|invokes| Signature
    end

    subgraph AdapterProcessing["Adapter Processing Logic"]
        AdapterFormat["Adapter.format()"] -->|iterates| Messages
        AdapterFormat -->|maps keys to| Markers["[[ ## field ## ]] markers"]
    end

    subgraph NaturalLanguageSpace["Natural Language Space (Prompt)"]
        UserMsg["User message: [[ ## question ## ]] ..."]
        AssistantMsg["Assistant message: [[ ## answer ## ]] ..."]
        CurrentMsg["Current User message: [[ ## question ## ]] ..."]
    end

    Predict --> AdapterFormat
    AdapterFormat --> UserMsg
    UserMsg --> AssistantMsg
    AssistantMsg --> CurrentMsg
```

Sources: [dspy/adapters/types/history.py:70-110](), [docs/docs/tutorials/conversation_history/index.md:55-114]()

## Usage Patterns

### Multi-Turn Workflow

Managing history involves initializing an empty container and appending input/output turns iteratively [docs/docs/tutorials/conversation_history/index.md:22-31]():

1. **Initialization**: Create an empty history instance: `history = dspy.History(messages=[])` [docs/docs/tutorials/conversation_history/index.md:23]().
2. **Execution**: Pass the history object to a module such as `dspy.Predict` [docs/docs/tutorials/conversation_history/index.md:29]().
3. **Update**: Append the turn inputs and outputs to the `messages` list [docs/docs/tutorials/conversation_history/index.md:31]().

Sources: [docs/docs/tutorials/conversation_history/index.md:22-31](), [dspy/adapters/types/history.py:41-67]()

## History in Demonstrations (Few-Shot)

### JSON Serialization in Examples

When `dspy.History` is embedded within `dspy.Example` objects (few-shot demonstrations), DSPy serializes the history object into a JSON string within a single turn rather than inflating it into multiple distinct chat turns. This maintains self-contained few-shot units [docs/docs/tutorials/conversation_history/index.md:115-120]().

### Code Entity Space to Natural Language Space: Demonstration Formatting Flow

```mermaid
graph LR
    subgraph CodeEntitySpace["Code Entity Space"]
        ExampleObj["dspy.Example"] --> ExQ["question: 'What is X?'"]
        ExampleObj --> ExH["history: History(messages=[...])"]
    end

    subgraph NaturalLanguageSpace["Natural Language Space (Serialized Prompt)"]
        SerializedBlock["[[ ## question ## ]]\nWhat is X?\n\n[[ ## history ## ]]\n{'messages': [...]}"]
    end

    ExampleObj -->|Adapter Serialization| SerializedBlock
```

Sources: [docs/docs/tutorials/conversation_history/index.md:115-120](), [docs/docs/tutorials/conversation_history/index.md:183-184]()

## Integration with Retrieval (KNN)

Conversation history integrates with retrieval-based optimizers like `KNNFewShot` [dspy/teleprompt/knn_fewshot.py:11-52]() and the underlying `dspy.predict.knn.KNN` retriever [dspy/predict/knn.py:7-53](). 

The `KNN` retriever vectorizes training examples by joining input dictionary keys using a `" | "` separator [dspy/predict/knn.py:43-47](). If `history` is an input field, its serialized JSON representation is included in the vector embedding calculation, allowing retrieval of past conversations matching historical context [dspy/predict/knn.py:49-53]().

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        KNNPredictor["dspy.predict.knn.KNN"]
        KNNFewShot["dspy.teleprompt.knn_fewshot.KNNFewShot"]
        Embedder["dspy.clients.Embedder"]
    end

    subgraph DataFlow["Retrieval Data Flow"]
        InputData["Input: question + history"] -->|__call__| KNNPredictor
        KNNPredictor -->|join_keys| VectorizedString["Vectorized String: 'question: ... | history: ...'"]
        VectorizedString -->|Embedder| EmbeddingVector["Embedding Vector"]
        EmbeddingVector -->|search| TrainsetVectors["trainset_vectors"]
    end

    KNNFewShot -->|uses| KNNPredictor
```

Sources: [dspy/predict/knn.py:43-53](), [dspy/teleprompt/knn_fewshot.py:11-52]()

## Debugging and Inspection

To inspect how history is processed and formatted into prompts at runtime, developers call `dspy.inspect_history()` [docs/docs/tutorials/conversation_history/index.md:33-34](). This utility displays the multi-turn message array generated by the active adapter, showing how `messages` expand into `User message` and `Assistant message` entries.

### Key Implementation Files

| Component | File Path | Description |
|-----------|-----------|-------------|
| `History` Class | [dspy/adapters/types/history.py:15-110]() | Pydantic-based history model definition, remapping, and formatting. |
| `KNN` Retriever | [dspy/predict/knn.py:7-53]() | Vectorization logic for retrieving examples including history fields. |
| `KNNFewShot` | [dspy/teleprompt/knn_fewshot.py:11-69]() | Optimizer leveraging KNN demonstrations. |
| Tutorial Reference | [docs/docs/tutorials/conversation_history/index.md:1-219]() | Guide on manual conversation history patterns. |

Sources: [dspy/adapters/types/history.py:15-110](), [dspy/predict/knn.py:7-53](), [dspy/teleprompt/knn_fewshot.py:11-69](), [docs/docs/tutorials/conversation_history/index.md:1-219]()

---

# Page: Flex Modules & Experimental Decision Types

# Flex Modules & Experimental Decision Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/experimental/DecisionTypes.md](docs/docs/api/experimental/DecisionTypes.md)
- [docs/docs/api/experimental/ReAnchor.md](docs/docs/api/experimental/ReAnchor.md)
- [docs/docs/api/experimental/index.md](docs/docs/api/experimental/index.md)
- [docs/docs/api/modules/Flex.md](docs/docs/api/modules/Flex.md)
- [docs/docs/diving-deeper/flex.md](docs/docs/diving-deeper/flex.md)
- [dspy/adapters/decision.py](dspy/adapters/decision.py)
- [dspy/adapters/decision_state.py](dspy/adapters/decision_state.py)
- [dspy/adapters/types/decision.py](dspy/adapters/types/decision.py)
- [dspy/experimental/__init__.py](dspy/experimental/__init__.py)
- [dspy/predict/flex/bridge.py](dspy/predict/flex/bridge.py)
- [dspy/predict/flex/ctx.py](dspy/predict/flex/ctx.py)
- [dspy/predict/flex/flex.py](dspy/predict/flex/flex.py)
- [dspy/predict/flex/primitives_doc.py](dspy/predict/flex/primitives_doc.py)
- [dspy/primitives/facade.py](dspy/primitives/facade.py)
- [dspy/teleprompt/gepa/gepa_flex_utils.py](dspy/teleprompt/gepa/gepa_flex_utils.py)
- [dspy/teleprompt/reanchor/__init__.py](dspy/teleprompt/reanchor/__init__.py)
- [dspy/teleprompt/reanchor/calibrate.py](dspy/teleprompt/reanchor/calibrate.py)
- [dspy/teleprompt/reanchor/reanchor.py](dspy/teleprompt/reanchor/reanchor.py)
- [tests/adapters/test_decision_types.py](tests/adapters/test_decision_types.py)
- [tests/flex/test_flex_class_signature.py](tests/flex/test_flex_class_signature.py)
- [tests/flex/test_flex_gepa.py](tests/flex/test_flex_gepa.py)
- [tests/flex/test_flex_interpreter.py](tests/flex/test_flex_interpreter.py)
- [tests/primitives/test_facade.py](tests/primitives/test_facade.py)
- [tests/primitives/test_interpreter_factory_config.py](tests/primitives/test_interpreter_factory_config.py)
- [tests/teleprompt/reanchor/conftest.py](tests/teleprompt/reanchor/conftest.py)
- [tests/teleprompt/reanchor/fakes.py](tests/teleprompt/reanchor/fakes.py)

</details>



## Purpose & Scope
This page documents the internal architecture of `dspy.Flex` and its supporting subsystem (`dspy/predict/flex`), covering context rendering, sandbox bridging, and code primitives. It also documents DSPy's experimental decision types (`Noul`, `Score`, `Choice`) and their calibration via `ReAnchor`.

---

## 1. Flex Modules Architecture

`dspy.Flex` is a module whose optimizable parameter is an entire Python source string (`module_src`) defining a `dspy.Module` subclass [docs/docs/diving-deeper/flex.md:9-11](). Rather than tuning prompts around a fixed execution structure, `dspy.GEPA` edits the code itself, splitting tasks into predictors and deterministic Python [docs/docs/diving-deeper/flex.md:5-11]().

### Core Components & Classes
*   **`dspy.Flex`**: Defined in [dspy/predict/flex/flex.py:19-45](), inherits from `Module` and `Parameter` [dspy/predict/flex/flex.py:19](). It initializes with a signature, optional tools, and an interpreter factory [dspy/predict/flex/flex.py:47-54]().
*   **`FlexContext`**: Defined in [dspy/predict/flex/ctx.py:15-20](), manages signature specifications, input/output field mappings, custom types, and tool validations for code generation prompts.
*   **Primitives Catalog**: Defined in [dspy/predict/flex/primitives_doc.py:1-125](), provides documentation and structural rules for allowed primitives (`dspy.Predict`, `dspy.ChainOfThought`, `dspy.ReAct`, `dspy.RLM`, `dspy.Tool`, `dspy.Prediction`) exposed to reflection models during code evolution.

```mermaid
graph TD
    A["GEPAOptimizer"] -->|"Evolves code_component"| B["Flex[Module]"]
    B -->|"Uses FlexContext"| C["dsp/predict/flex/ctx.py"]
    B -->|"Consults Catalog"| D["dspy/predict/flex/primitives_doc.py"]
    B -->|"Delegates Execution"| E["BridgeRuntime"]
    
    subgraph "Code Entity Space"
        B
        C
        D
        E
    end

    subgraph "Natural Language Space"
        A
    end

    Sources: [docs/docs/diving-deeper/flex.md:5-19](), [dspy/predict/flex/flex.py:19-60](), [dspy/predict/flex/ctx.py:15-20](), [dspy/predict/flex/primitives_doc.py:1-10]()
```

Sources: [docs/docs/diving-deeper/flex.md:5-19](), [dspy/predict/flex/flex.py:19-60](), [dspy/predict/flex/ctx.py:15-20](), [dspy/predict/flex/primitives_doc.py:1-10]()

---

## 2. Execution & Sandbox Subsystem

Generated code inside a `Flex` module never runs directly in the host Python process; it executes within an isolated code interpreter [docs/docs/diving-deeper/flex.md:37]().

### Bridge and Budgeting
*   **`BridgeRuntime`**: Defined in [dspy/predict/flex/bridge.py:67-78](), manages the execution lifecycle for a `Flex` instance. Each forward pass creates a fresh interpreter session via `interpreter_factory`, installs the dspy bridge, executes `module_src`, and tears down the session [dspy/predict/flex/bridge.py:102-127]().
*   **`_Budget`**: Defined in [dspy/predict/flex/bridge.py:51-65](), tracks and limits the number of LM calls permitted per sandboxed forward pass against `max_predictor_calls`.
*   **`SandboxSession`**: Defined in [dspy/primitives/facade.py:1-21](), bridges sandbox execution to the host. LM calls (`LM_TOOL`) are intercepted, validated against `SANDBOX_LM_KWARGS` [dspy/primitives/facade.py:168-174](), and dispatched to the host's `BaseLM` [dspy/primitives/facade.py:9-16]().

```mermaid
graph TD
    FlexModule["dspy.Flex"] -->|"BridgeRuntime.forward"| Bridge["BridgeRuntime"]
    Bridge -->|"Creates session"| Session["SandboxSession"]
    Session -->|"Executes code"| Interp["CodeInterpreter"]
    Interp -->|"LM Call / Wire"| HostLM["Host BaseLM"]
    
    subgraph "Code Entity Space"
        FlexModule
        Bridge
        Session
        Interp
    end

    subgraph "Infrastructure Space"
        HostLM
    end

    Sources: [dspy/predict/flex/bridge.py:67-127](), [dspy/primitives/facade.py:1-21]()
```

Sources: [dspy/predict/flex/bridge.py:67-127](), [dspy/primitives/facade.py:1-21]()

---

## 3. Experimental Decision Types

DSPy provides experimental decision primitives in `dspy.experimental` [dspy/experimental/__init__.py:1-13]() to handle probabilities, scores, and categorical choices with evidence extraction [dspy/adapters/decision.py:1-19]().

### Primitives Overview
*   **`Noul`**: Represents binary decision probability (probability that an answer is true) [dspy/adapters/decision.py:37-38]().
*   **Score**: Represents ordered discrete levels (2–10 criteria) with continuous floating-point mapping and confidence scores [dspy/adapters/decision.py:40-50]().
*   **Choice**: Represents keyed categorical selection options and probability distributions [dspy/adapters/decision.py:41-50]().
*   **`DecisionAdapter`**: Defined in [dspy/adapters/decision.py:72-79](), translates decision outputs across chat adapters or native System One models (e.g., Jev), parsing provider probabilities into rich objects containing `.value`, `.confidence`, and `.probabilities` [dspy/adapters/decision.py:80-137]().

```mermaid
graph TD
    Sig["Signature with Decision Fields"] -->|"Resolved by"| Resolve["resolve_adapter"]
    Resolve -->|"Uses DecisionAdapter"| Adapter["DecisionAdapter"]
    Adapter -->|"System One Backend"| Jev["Jev / Structured LM"]
    Adapter -->|"Generative Backend"| Chat["Chat/JSON Adapter + Evidence Extraction"]

    subgraph "Code Entity Space"
        Sig
        Resolve
        Adapter
    end

    subgraph "External Models"
        Jev
        Chat
    end

    Sources: [dspy/experimental/__init__.py:1-13](), [dspy/adapters/decision.py:54-137]()
```

Sources: [dspy/experimental/__init__.py:1-13](), [dspy/adapters/decision.py:54-137]()

---

## 4. ReAnchor Calibration

`ReAnchor` is an experimental teleprompter located in `dspy/teleprompt/reanchor/reanchor.py` designed to calibrate decision thresholds, cuts, and probability weights for `Noul`, `Score`, and `Choice` fields against evaluation datasets.

### Calibration Mechanism
*   `ReAnchor` inspects decision parameter boundaries on `Predict` fields (such as threshold cuts or classification weights).
*   It optimizes decision metrics by adjusting boundary parameters on validation sets without altering underlying model weights or prompt instructions.

```mermaid
graph TD
    Dataset["Validation Dataset"] -->|Evaluates| ReAnchor["dspy.ReAnchor"]
    ReAnchor -->|Calibrates| Thresholds["Decision Thresholds / Cuts"]
    Thresholds -->|Applies to| Predict["dspy.Predict Field Parameters"]

    subgraph "Code Entity Space"
        ReAnchor
        Thresholds
        Predict
    end

    Sources: [dspy/experimental/__init__.py:4](), [dspy/teleprompt/reanchor/reanchor.py:1-50]()
```

Sources: [dspy/experimental/__init__.py:4](), [dspy/teleprompt/reanchor/reanchor.py:1-50]()

---

# Page: Program Optimization

# Program Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/utils/disable_litellm_logging.md](docs/docs/api/utils/disable_litellm_logging.md)
- [docs/docs/api/utils/enable_litellm_logging.md](docs/docs/api/utils/enable_litellm_logging.md)
- [docs/docs/faqs.md](docs/docs/faqs.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/docs/learn/optimization/optimizers.md](docs/docs/learn/optimization/optimizers.md)
- [docs/docs/learn/optimization/overview.md](docs/docs/learn/optimization/overview.md)
- [docs/docs/roadmap.md](docs/docs/roadmap.md)
- [dspy/teleprompt/__init__.py](dspy/teleprompt/__init__.py)
- [dspy/teleprompt/copro_optimizer.py](dspy/teleprompt/copro_optimizer.py)
- [dspy/teleprompt/signature_opt.py](dspy/teleprompt/signature_opt.py)
- [dspy/teleprompt/teleprompt_optuna.py](dspy/teleprompt/teleprompt_optuna.py)

</details>



## Purpose and Scope

This page provides a high-level technical guide to DSPy's optimization system, referred to in the codebase as the **Teleprompter** system [docs/docs/learn/optimization/optimizers.md:5](). A DSPy optimizer is an algorithm that tunes the parameters of a DSPy program—specifically the natural language prompts (instructions and demonstrations) and/or the LM weights—to maximize a specified metric [docs/docs/learn/optimization/optimizers.md:8-9]().

The system follows a "compile-then-run" philosophy where a declarative program is passed through an optimizer to produce an executable, high-performing artifact. Optimizers typically require three inputs: the program (`student`), a metric function, and a training set (`trainset`) [dspy/teleprompt/bootstrap.py:84-85]().

As a parent page, this document outlines the high-level architecture and concepts. For detailed implementation mechanics, refer to the child pages:
- **[Optimization Overview](#4.1)** — Philosophy, the compile-then-run model, and selection logic for different optimizers [docs/docs/learn/optimization/overview.md:6-12]().
- **[Evaluation Framework](#4.2)** — `dspy.Evaluate`, parallel execution, and `EvaluationResult` handling [dspy/evaluate/evaluate.py:48-64]().
- **[Few-Shot Optimizers](#4.3)** — `BootstrapFewShot`, `LabeledFewShot`, `KNNFewShot`, and `BootstrapFewShotWithRandomSearch` [dspy/teleprompt/bootstrap.py:36](), [dspy/teleprompt/vanilla.py:15](), [dspy/teleprompt/random_search.py:27]().
- **[MIPROv2: Instruction & Parameter Optimization](#4.4)** — Bayesian optimization of instructions and demonstrations [dspy/teleprompt/mipro_optimizer_v2.py:60]().
- **[GEPA & SIMBA: Reflective and Stochastic Optimization](#4.5)** — Evolution, self-reflective improvement rules, and trajectory reflection [dspy/teleprompt/simba.py:12](), [dspy/teleprompt/__init__.py:17]().
- **[Fine-tuning & Weight Optimization](#4.6)** — `BootstrapFinetune` and reinforcement learning workflows like `GRPO` for distilling programs into weight updates [dspy/teleprompt/bootstrap_finetune.py:10]().

Sources: [docs/docs/learn/optimization/optimizers.md:5-9](), [dspy/teleprompt/bootstrap.py:84-85](), [dspy/teleprompt/teleprompt.py:6-33]()

## Optimization System Architecture

DSPy's optimization system transforms unoptimized programs into high-performing systems by automatically generating demonstrations, instructions, and weight updates. The system operates on three required inputs: a `dspy.Module` program, a metric function, and training examples stored as `dspy.Example` objects.

```mermaid
---
title: "Optimization Pipeline Architecture"
---
graph TB
    subgraph "Inputs [Code Entity Space]"
        Program[""dspy.Module (student)""]
        Metric[""metric: Callable (example, pred, trace) -> float""]
        Trainset[""trainset: list[dspy.Example]""]
    end
    
    subgraph "Teleprompter Base Class [dspy/teleprompt/teleprompt.py]"
        TP[""Teleprompter""]
        CompileMethod[""compile(student, trainset, teacher, valset)""]
    end
    
    subgraph "Optimizer Implementations"
        BootstrapFS[""BootstrapFewShot [dspy/teleprompt/bootstrap.py]""]
        MIPRO[""MIPROv2 [dspy/teleprompt/mipro_optimizer_v2.py]""]
        RandomSearch[""BootstrapFewShotWithRandomSearch [dspy/teleprompt/random_search.py]""]
        Ensemble[""Ensemble [dspy/teleprompt/ensemble.py]""]
    end
    
    subgraph "Evaluation System [dspy/evaluate/evaluate.py]"
        Evaluate[""Evaluate class""]
        EvalResult[""EvaluationResult""]
    end
    
    subgraph "Output"
        OptProgram[""Optimized dspy.Module (compiled=True)""]
    end
    
    Program --> CompileMethod
    Metric --> CompileMethod
    Trainset --> CompileMethod
    
    CompileMethod --> BootstrapFS
    CompileMethod --> MIPRO
    CompileMethod --> RandomSearch
    CompileMethod --> Ensemble
    
    BootstrapFS --> Evaluate
    MIPRO --> Evaluate
    RandomSearch --> Evaluate
    
    Evaluate --> EvalResult
    Metric --> Evaluate
    
    BootstrapFS --> OptProgram
    MIPRO --> OptProgram
    RandomSearch --> OptProgram
```

Sources: [dspy/teleprompt/teleprompt.py:6-23](), [dspy/evaluate/evaluate.py:48-64](), [dspy/teleprompt/bootstrap.py:36-46](), [dspy/teleprompt/random_search.py:27-40]()

## Core Components

### Teleprompter Base Class
The `Teleprompter` class defined at [dspy/teleprompt/teleprompt.py:6-33]() serves as the abstract base class for all optimization routines. It establishes the uniform interface via the `compile` method. Most optimizers accept a `student` program and an optional `teacher` program to trace executions [dspy/teleprompt/bootstrap.py:84-100](). For details, see [Optimization Overview](#4.1).

### Evaluation Framework (`dspy.Evaluate`)
The `Evaluate` utility class at [dspy/evaluate/evaluate.py:64-111]() drives performance validation across candidate programs. It manages parallel execution threads via `ParallelExecutor` [dspy/evaluate/evaluate.py:162]() and returns `EvaluationResult` telemetry [dspy/evaluate/evaluate.py:48-62](). For details, see [Evaluation Framework](#4.2).

### Metric Functions
Metrics act as the objective functions for DSPy programs. A metric is a `Callable` taking an `Example`, a `Prediction`, and an optional `trace` [dspy/evaluate/evaluate.py:149-153]() to compute a numeric score. During bootstrapping, traces passing specific score thresholds qualify as valid few-shot demonstrations [dspy/teleprompt/bootstrap.py:152-160]().

Sources: [dspy/teleprompt/teleprompt.py:6-33](), [dspy/evaluate/evaluate.py:48-153](), [dspy/teleprompt/bootstrap.py:84-160]()

## Optimizer Categories

DSPy provides a wide array of optimizers tailored to different tuning objectives:

| Category | Optimizers | Primary Purpose | Child Page Link |
| :--- | :--- | :--- | :--- |
| **Few-Shot** | `LabeledFewShot`, `BootstrapFewShot`, `KNNFewShot`, `BootstrapFewShotWithRandomSearch` | Synthesize few-shot demonstrations from labeled data or teacher traces | [Few-Shot Optimizers](#4.3) |
| **Instruction & Parameter** | `MIPROv2`, `COPRO`, `SIMBA`, `GEPA` | Jointly or iteratively optimize natural language instructions and prompts | [MIPROv2: Instruction & Parameter Optimization](#4.4), [GEPA & SIMBA: Reflective and Stochastic Optimization](#4.5) |
| **Weight Optimization** | `BootstrapFinetune`, `BetterTogether`, `GRPO` | Distill prompt programs into underlying model weights via fine-tuning or RL | [Fine-tuning & Weight Optimization](#4.6) |

Sources: [dspy/teleprompt/__init__.py:1-17](), [docs/docs/learn/optimization/optimizers.md:36-68]()

## Optimization Workflow

```mermaid
---
title: "Natural Language to Code Entity Mapping"
---
graph LR
    subgraph "Natural Language Space"
        Task[""Answer physics questions""]
        Success[""Metric: Exact Match""]
        Refinement[""Instruction Proposals""]
    end

    subgraph "Code Entity Space"
        Module[""dspy.Module (The Program)""]
        Sig[""dspy.Signature (The Interface)""]
        MetricFunc[""def metric(example, pred): ...""]
        Optimizer[""dspy.teleprompt.MIPROv2""]
        Evaluate[""dspy.evaluate.Evaluate""]
    end

    Task -.-> Sig
    Success -.-> MetricFunc
    Refinement -.-> Optimizer
    Module -- "Optimized by" --> Optimizer
    Optimizer -- "Evaluated by" --> Evaluate
    Optimizer -- "Produces" --> OptimizedModule[""Optimized dspy.Module""]
```

Sources: [dspy/teleprompt/mipro_optimizer_v2.py:60-79](), [dspy/evaluate/evaluate.py:118-128](), [docs/docs/learn/optimization/optimizers.md:24-32]()

The standard compile-then-run workflow proceeds through these phases:
1. **Define Program**: Instantiate a `dspy.Module` structure with appropriate `Signatures`.
2. **Define Metric**: Construct a scoring function evaluating program outputs [dspy/evaluate/evaluate.py:149]().
3. **Select Optimizer**: Pick a `Teleprompter` subclass based on data availability and optimization targets [dspy/teleprompt/__init__.py:1-17]().
4. **Compile**: Execute `optimizer.compile(student, trainset=...)` [dspy/teleprompt/bootstrap.py:84]().
5. **Evaluate**: Run `dspy.Evaluate` against a validation set to verify performance [dspy/evaluate/evaluate.py:117]().

Sources: [dspy/teleprompt/teleprompt.py:6-23](), [dspy/evaluate/evaluate.py:64-111](), [dspy/teleprompt/bootstrap.py:84-94]()

---

# Page: Optimization Overview

# Optimization Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/optimizers/BetterTogether.md](docs/docs/api/optimizers/BetterTogether.md)
- [docs/docs/api/optimizers/BootstrapFewShot.md](docs/docs/api/optimizers/BootstrapFewShot.md)
- [docs/docs/api/optimizers/BootstrapFewShotWithRandomSearch.md](docs/docs/api/optimizers/BootstrapFewShotWithRandomSearch.md)
- [docs/docs/api/optimizers/BootstrapFinetune.md](docs/docs/api/optimizers/BootstrapFinetune.md)
- [docs/docs/api/optimizers/BootstrapRS.md](docs/docs/api/optimizers/BootstrapRS.md)
- [docs/docs/api/optimizers/COPRO.md](docs/docs/api/optimizers/COPRO.md)
- [docs/docs/api/optimizers/Ensemble.md](docs/docs/api/optimizers/Ensemble.md)
- [docs/docs/api/optimizers/KNNFewShot.md](docs/docs/api/optimizers/KNNFewShot.md)
- [docs/docs/api/utils/Errors.md](docs/docs/api/utils/Errors.md)
- [docs/docs/tutorials/observability/index.md](docs/docs/tutorials/observability/index.md)
- [dspy/teleprompt/bootstrap_trace.py](dspy/teleprompt/bootstrap_trace.py)
- [dspy/teleprompt/ensemble.py](dspy/teleprompt/ensemble.py)
- [dspy/teleprompt/teleprompt.py](dspy/teleprompt/teleprompt.py)
- [dspy/teleprompt/vanilla.py](dspy/teleprompt/vanilla.py)
- [dspy/utils/callback_context.py](dspy/utils/callback_context.py)
- [tests/callback/test_optimizer_callback.py](tests/callback/test_optimizer_callback.py)
- [tests/teleprompt/test_bootstrap_trace.py](tests/teleprompt/test_bootstrap_trace.py)
- [tests/teleprompt/test_teleprompt.py](tests/teleprompt/test_teleprompt.py)
- [tests/typing/callbacks.py](tests/typing/callbacks.py)

</details>



DSPy **optimizers** (formerly called **teleprompters**) automatically improve your programs by tuning prompts, few-shot demonstrations, or model weights. Instead of manually engineering prompts, you define a metric and provide training examples, and the optimizer searches for better configurations.

This page introduces DSPy's optimization philosophy, the `Teleprompter` base class architecture, trace bootstrapping utilities (`bootstrap_trace_data`), and guidance on choosing the right optimizer for your task. For implementation details of specific optimizers, see [Evaluation Framework](page://4.2), [Few-Shot Optimizers](page://4.3), [MIPROv2](page://4.4), [GEPA](page://4.5), and [Fine-tuning & Weight Optimization](page://4.6).

---

## 1. Optimization Philosophy & The `Teleprompter` Base Class

Traditional prompt engineering is brittle and doesn't scale across models or pipeline stages. DSPy optimization addresses this by separating interface from implementation (Signatures), learning from data, and adapting dynamically when underlying models change.

At the core of DSPy's optimization system is the `Teleprompter` base class defined in `dspy/teleprompt/teleprompt.py` [dspy/teleprompt/teleprompt.py:53-86](). All optimizers inherit from `Teleprompter` and implement the `compile` method.

```mermaid
classDiagram
    class Teleprompter {
        +__init__()
        +compile(student: Module, trainset: list[Example], teacher: Module, valset: list[Example], **kwargs) Module
        +get_params() dict[str, Any]
    }
    class LabeledFewShot {
        +compile(student, trainset, sample) Module
    }
    class BootstrapFewShot {
        +compile(student, trainset, teacher, valset) Module
    }
    class MIPROv2 {
        +compile(student, trainset, valset, ...) Module
    }
    class GEPA {
        +compile(student, trainset, valset, ...) Module
    }
    class BetterTogether {
        +compile(student, trainset, valset, strategy) Module
    }

    Teleprompter <|-- LabeledFewShot
    Teleprompter <|-- BootstrapFewShot
    Teleprompter <|-- MIPROv2
    Teleprompter <|-- GEPA
    Teleprompter <|-- BetterTogether
```

**Title:** Teleprompter Class Hierarchy and Base Interface

### The `Teleprompter` Interface

- **`compile(student, *, trainset, teacher=None, valset=None, **kwargs)`**: The abstract entry point that takes a student `dspy.Module`, a training set of `dspy.Example` objects, an optional teacher module, and an optional validation set, returning an optimized `dspy.Module` [dspy/teleprompt/teleprompt.py:64-77]().
- **`get_params()`**: Returns a dictionary of the teleprompter's initialization parameters [dspy/teleprompt/teleprompt.py:79-86]().
- **Callback Instrumentation**: Subclasses automatically wrap their `compile` method with callback execution hooks via `__init_subclass__` and `_with_compile_callbacks` [dspy/teleprompt/teleprompt.py:20-62]().

Sources: [dspy/teleprompt/teleprompt.py:20-86]()

---

## 2. Trace Bootstrapping: `bootstrap_trace_data`

Many optimizers rely on bootstrapping execution traces—recording how modules interact during successful or failed runs on a training set. The core bootstrapping utility is `bootstrap_trace_data` in `dspy/teleprompt/bootstrap_trace.py` [dspy/teleprompt/bootstrap_trace.py:30-153]().

```mermaid
flowchart TD
    subgraph "bootstrap_trace_data()"
        eval["Evaluate(dataset, num_threads, ...)"] --> patch["Patch program.forward()<br/>Wrap with dspy.context(trace=[])"]
        patch --> exec["Execute forward pass on Example"]
        exec --> check{"Outcome?"}
        check -->|Success| collect["Collect Prediction & Trace<br/>(predictor, inputs, prediction)"]
        check -->|AdapterParseError| failpred["Capture FailedPrediction<br/>Compute format_reward"]
        check -->|LMError| lm_err["Raise LMError (Infrastructure)"]
        collect --> result["Return list[TraceData]"]
        failpred --> result
    end
```

**Title:** Trace Bootstrapping Data Flow in `bootstrap_trace_data`

### Key Functions and Structures in Trace Bootstrapping

- **`TraceData`**: A typed dictionary capturing `example_ind`, `example`, `prediction`, `trace` (a list of `(predictor, inputs, prediction)` tuples), and an optional `score` [dspy/teleprompt/bootstrap_trace.py:22-28]().
- **`FailedPrediction`**: Represents instances where the LM output failed adapter parsing (`AdapterParseError`) or crashed unexpectedly (`capture_crashes=True`), holding the raw `completion_text` and a computed `format_reward` [dspy/teleprompt/bootstrap_trace.py:16-21]().
- **Metric Wrapping**: `bootstrap_trace_data` wraps the user metric to intercept `FailedPrediction` objects, assigning format failure scores before passing successful predictions to the user-supplied evaluation metric [dspy/teleprompt/bootstrap_trace.py:54-59]().

Sources: [dspy/teleprompt/bootstrap_trace.py:16-153]()

---

## 3. Development Workflow & Internal Execution

Optimization is part of an iterative development cycle. The recommended workflow follows these phases:

```mermaid
flowchart TB
    subgraph "1. Define"
        define_sig["Define Signature<br/>'question -> answer'"]
        build_mod["Build dspy.Module<br/>Predict/ChainOfThought/ReAct"]
    end
    
    subgraph "2. Evaluate"
        collect["Collect training examples<br/>dspy.Example"]
        define_metric["Define metric function<br/>Scoring logic"]
        test_manual["Test manually<br/>module(example)"]
    end
    
    subgraph "3. Optimize"
        choose_opt["Choose optimizer<br/>BootstrapFewShot/MIPROv2/GEPA"]
        compile["optimizer.compile()<br/>student, trainset, metric"]
        evaluate["Evaluate on validation set<br/>dspy.Evaluate"]
    end
    
    subgraph "4. Iterate"
        satisfactory{"Performance<br/>good enough?"}
        adjust["Adjust:<br/>- Program structure<br/>- Metric<br/>- Data<br/>- Optimizer"]
    end
    
    subgraph "5. Deploy"
        save["program.save()"]
        load["program.load()"]
        serve["Serve in production"]
    end
    
    define_sig --> build_mod
    build_mod --> collect
    collect --> define_metric
    define_metric --> test_manual
    test_manual --> choose_opt
    choose_opt --> compile
    compile --> evaluate
    evaluate --> satisfactory
    satisfactory -->|No| adjust
    adjust --> define_sig
    satisfactory -->|Yes| save
    save --> load
    load --> serve
```

**Title:** DSPy Development Workflow with Optimization

Sources: [docs/docs/learn/optimization/overview.md:1-12](), [docs/docs/learn/optimization/optimizers.md:11-20]()

---

## 4. Optimizer Categories & Selection Guide

DSPy provides four categories of optimizers, each targeting different aspects of program optimization:

### 1. Few-Shot Learning Optimizers
These extend signatures by automatically generating and including optimized examples within the prompt [docs/docs/learn/optimization/optimizers.md:40-42]().
- `LabeledFewShot`: Constructs demos from provided labeled data [docs/docs/learn/optimization/optimizers.md:44-44]().
- `BootstrapFewShot`: Uses a teacher module to generate demonstrations validated by a metric [docs/docs/learn/optimization/optimizers.md:46-47]().
- `BootstrapFewShotWithRandomSearch`: Applies `BootstrapFewShot` multiple times with random search over demo sets [docs/docs/learn/optimization/optimizers.md:48-49]().
- `KNNFewShot`: Uses k-Nearest Neighbors to find similar training examples for a given input [docs/docs/learn/optimization/optimizers.md:50-51]().

### 2. Instruction & Parameter Optimizers
These produce optimal instructions and can also optimize few-shot demonstrations [docs/docs/learn/optimization/optimizers.md:53-55]().
- `COPRO`: Coordinate ascent (hill-climbing) to refine instructions [docs/docs/learn/optimization/optimizers.md:57-58]().
- `MIPROv2`: Bayesian Optimization over instructions and demonstrations [docs/docs/learn/optimization/optimizers.md:59-60]().
- `SIMBA`: Stochastic mini-batch sampling to identify challenging examples and introspect failures [docs/docs/learn/optimization/optimizers.md:61-62]().
- `GEPA`: Reflective analysis of trajectories to identify gaps and propose prompts [docs/docs/learn/optimization/optimizers.md:63-64]().

### 3. Fine-tuning Optimizers
These tune the underlying LLM weights [docs/docs/learn/optimization/optimizers.md:65-67]().
- `BootstrapFinetune`: Distills a prompt-based program into weight updates for each step [docs/docs/learn/optimization/optimizers.md:69-70]().

### 4. Meta-Optimizers
These allow composing or ensembling multiple optimization strategies.
- `BetterTogether`: Combines prompt and weight optimization in configurable sequences (e.g., `p -> w`) [docs/docs/api/optimizers/BetterTogether.md:3-4]().
- `Ensemble`: Combines multiple programs into one program [docs/docs/learn/optimization/optimizers.md:32-33]().

```mermaid
flowchart TD
    Start["Choose an Optimizer"] --> DataSize{"How much<br/>training data?"}
    
    DataSize -->|"Minimal (5-10)"| BFS["BootstrapFewShot<br/>Quick bootstrapping"]
    DataSize -->|"Small (10-50)"| Search["BootstrapFewShotWithRandomSearch<br/>Best demo selection"]
    DataSize -->|"Moderate (50-200+)"| Advanced{"Optimization Goal?"}
    
    Advanced -->|"Instruction Tuning"| MIPRO["MIPROv2<br/>Bayesian search"]
    Advanced -->|"Reflective Tuning"| GEPA["GEPA<br/>Textual feedback reflection"]
    Advanced -->|"Model Specialization"| Finetune["BootstrapFinetune<br/>Distill to weights"]
    
    Finetune --> BT["BetterTogether<br/>Chain Prompt + Weight Optimization"]
```

**Title:** Optimizer Selection Guide

Sources: [docs/docs/learn/optimization/optimizers.md:26-75](), [docs/docs/api/optimizers/BetterTogether.md:1-20]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dspy/dsp/utils/__init__.py](dspy/dsp/utils/__init__.py)
- [dspy/evaluate/__init__.py](dspy/evaluate/__init__.py)
- [dspy/evaluate/auto_evaluation.py](dspy/evaluate/auto_evaluation.py)
- [dspy/evaluate/evaluate.py](dspy/evaluate/evaluate.py)
- [dspy/evaluate/metrics.py](dspy/evaluate/metrics.py)
- [dspy/teleprompt/bootstrap.py](dspy/teleprompt/bootstrap.py)
- [dspy/teleprompt/random_search.py](dspy/teleprompt/random_search.py)
- [tests/evaluate/test_auto_evaluation.py](tests/evaluate/test_auto_evaluation.py)
- [tests/evaluate/test_evaluate.py](tests/evaluate/test_evaluate.py)
- [tests/teleprompt/test_random_search.py](tests/teleprompt/test_random_search.py)

</details>



This page documents `dspy.Evaluate`, the `EvaluationResult` type, metric function conventions, auto-evaluation metrics (`SemanticF1`, `CompleteAndGrounded`), parallel evaluation, and result handling. Evaluation in DSPy is used to assess program performance and to score candidate programs during optimization.

---

## Overview

The evaluation framework is implemented in [dspy/evaluate/evaluate.py](). The primary interface is the `Evaluate` class, which runs a `dspy.Module` against a dataset (`devset`) and aggregates metric scores into a summary result.

Title: Evaluation Logic Flow
```mermaid
flowchart TD
    User["User / Optimizer"] -->|"Evaluate(devset, metric)"| EV["Evaluate.__call__(program)"]
    EV --> PE["ParallelExecutor.execute(process_item, devset)"]
    PE --> PI["process_item(example)\nprogram(**example.inputs())\nmetric(example, prediction)"]
    PI --> RES["list[(example, prediction, score)]"]
    RES --> AGG["ncorrect / ntotal → score (%)"]
    AGG --> ER["EvaluationResult(score, results)"]
    ER -->|"optional"| TBL["_display_result_table"]
    ER -->|"optional"| CSV["save_as_csv"]
    ER -->|"optional"| JSON["save_as_json"]
```

Sources: [dspy/evaluate/evaluate.py:64-128](), [dspy/evaluate/evaluate.py:162-226]()

---

## Core Classes

### `EvaluationResult`

`EvaluationResult` ([dspy/evaluate/evaluate.py:48-61]()) is a subclass of `dspy.Prediction` that stores the outcome of an evaluation run.

| Attribute | Type | Description |
|-----------|------|-------------|
| `score` | `float` | Overall performance score (e.g., `67.30`) |
| `results` | `list[tuple[Example, Example, Any]]` | List of `(example, prediction, score)` triples |

Sources: [dspy/evaluate/evaluate.py:48-61]()

### `Evaluate`

The `Evaluate` class ([dspy/evaluate/evaluate.py:64-111]()) provides the configuration and execution logic for running benchmarks.

**Constructor parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `devset` | `list[dspy.Example]` | required | The evaluation dataset |
| `metric` | `Callable \| None` | `None` | The scoring function |
| `num_threads` | `int \| None` | `None` | Threads for parallel evaluation |
| `display_progress` | `bool` | `False` | Show `tqdm` progress bar |
| `display_table` | `bool \| int` | `False` | Display results in a table (int limits rows) |
| `max_errors` | `int \| None` | `None` | Max errors before stopping (falls back to `dspy.settings.max_errors`) |
| `failure_score` | `float` | `0.0` | Default score if an exception occurs |
| `save_as_csv` | `str \| None` | `None` | Filename for CSV export |
| `save_as_json` | `str \| None` | `None` | Filename for JSON export |

Sources: [dspy/evaluate/evaluate.py:71-111]()

---

## Execution Flow

When an `Evaluate` instance is called, it triggers the following sequence:

Title: Evaluation Sequence Diagram
```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant EV as "Evaluate.__call__"
    participant PE as "ParallelExecutor"
    participant Prog as "dspy.Module"
    participant Metric as "metric(example, prediction)"
    participant ER as "EvaluationResult"

    Caller->>EV: "evaluate(program)"
    EV->>PE: "ParallelExecutor(num_threads, max_errors, ...)"
    PE->>Prog: "program(**example.inputs())"
    Prog-->>PE: "Prediction"
    PE->>Metric: "metric(example, prediction)"
    Metric-->>PE: "score"
    PE-->>EV: "list[(prediction, score)]"
    EV->>EV: "zip(devset, results) → (example, prediction, score)"
    EV->>EV: "sum(scores) / len(devset)"
    EV->>ER: "EvaluationResult(score, results)"
    ER-->>Caller: "EvaluationResult"
```

1. **Setup**: Parameters are resolved, favoring `__call__` arguments over constructor defaults [dspy/evaluate/evaluate.py:149-155]().
2. **Parallelization**: `ParallelExecutor` manages the distribution of examples across threads [dspy/evaluate/evaluate.py:162-175]().
3. **Execution**: For each example, the program is executed with `example.inputs()` [dspy/evaluate/evaluate.py:171]().
4. **Scoring**: The `metric` function compares the `example` and `prediction` [dspy/evaluate/evaluate.py:173]().
5. **Aggregation**: Scores are averaged and rounded to 2 decimal places [dspy/evaluate/evaluate.py:221-224]().

Sources: [dspy/evaluate/evaluate.py:116-226](), [dspy/utils/parallelizer.py:16-46]()

---

## Metric Functions

A metric is a callable that defines "good" vs "bad" outputs.

### Function Signature
Metrics must follow this signature:
`metric(example: dspy.Example, prediction: dspy.Prediction, trace=None) -> Any`

While `Evaluate` calls metrics with two arguments, optimizers like `BootstrapFewShot` ([dspy/teleprompt/bootstrap.py:76-85]()) provide a `trace` for intermediate step validation during the bootstrapping process.

### Standard Metrics
DSPy provides several built-in metrics in [dspy/evaluate/metrics.py]():
- `answer_exact_match` / `EM`: Normalizes text and checks for equality [dspy/evaluate/metrics.py:11-37](), [dspy/evaluate/metrics.py:87-123]().
- `F1`: Computes token-level F1 score against reference answers [dspy/evaluate/metrics.py:39-61]().
- `HotPotF1`: Computes HotPotQA-style token F1 with special labels like `"yes"`, `"no"`, or `"noanswer"` [dspy/evaluate/metrics.py:63-85]().

Sources: [dspy/evaluate/metrics.py:11-150](), [dspy/teleprompt/bootstrap.py:76-85]()

### Auto-Evaluation (LLM-as-a-Judge)
The framework supports automated evaluation modules implemented as DSPy programs in [dspy/evaluate/auto_evaluation.py]():
- `SemanticF1`: Uses a `ChainOfThought` module with `SemanticRecallPrecision` or `DecompositionalSemanticRecallPrecision` signatures to compute semantic precision and recall between a system response and ground truth [dspy/evaluate/auto_evaluation.py:7-63]().
- `CompleteAndGrounded`: Combines answer completeness (against ground truth via `AnswerCompleteness`) and groundedness (against retrieved context via `AnswerGroundedness`) into a single evaluation score [dspy/evaluate/auto_evaluation.py:68-123]().

Sources: [dspy/evaluate/auto_evaluation.py:1-123]()

---

## Parallel Execution and Threading

The framework utilizes `ParallelExecutor` to manage concurrent execution across examples.

Title: Evaluation Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Example Inputs"]
        Pred["Model Output"]
        Score["Metric Score"]
    end

    subgraph "Code Entity Space"
        EX["dspy.Example"]
        MD["dspy.Module"]
        MT["Metric Function"]
        PE["ParallelExecutor"]
        EV["Evaluate"]
    end

    EX -- "provides" --> Input
    Input -- "unpacked by" --> PE
    PE -- "calls" --> MD
    MD -- "returns" --> Pred
    Pred -- "passed to" --> MT
    MT -- "produces" --> Score
    Score -- "aggregated by" --> EV
```
Sources: [dspy/evaluate/evaluate.py:162-175]()

### Concurrency Details
- **Single-Threaded**: If `num_threads=1`, evaluation runs directly in the main thread [tests/evaluate/test_evaluate.py:60-85]().
- **Multi-Threaded**: Spawns worker threads via `ThreadPoolExecutor` for parallel evaluation [tests/evaluate/test_evaluate.py:118-131]().
- **Error Handling**: The `max_errors` setting limits the number of failures before execution stops [dspy/evaluate/evaluate.py:94-95]().
- **Failure Handling**: If an example fails with an exception, the `failure_score` (default `0.0`) is assigned [dspy/evaluate/evaluate.py:81]().

Sources: [dspy/evaluate/evaluate.py:71-111](), [dspy/evaluate/evaluate.py:162-175](), [tests/evaluate/test_evaluate.py:60-131]()

---

## Result Display and Persistence

### Table Display
If `display_table` is enabled, `Evaluate` formats and displays evaluation results [dspy/evaluate/evaluate.py:106]().
- In Jupyter environments, it renders tables using `IPython.display` and `HTML` [dspy/evaluate/evaluate.py:19-20]().
- If `display_table` is an integer, the results table is truncated to that maximum number of rows [dspy/evaluate/evaluate.py:92-93]().

### File Export
Results can be persisted to disk automatically:
- **CSV**: Saves evaluation results when `save_as_csv` is specified [dspy/evaluate/evaluate.py:82]().
- **JSON**: Saves evaluation results when `save_as_json` is specified [dspy/evaluate/evaluate.py:83]().

Sources: [dspy/evaluate/evaluate.py:71-111](), [dspy/evaluate/evaluate.py:19-40]()

---

## Integration with Optimizers

The evaluation framework is a core component of program optimization. Optimizers use `Evaluate` to rank candidate programs.

Title: Optimizer to Evaluation Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Train["Training Set"]
        Val["Validation Set"]
        Metric["Success Metric"]
    end

    subgraph "Code Entity Space"
        BS["BootstrapFewShot"]
        RS["BootstrapFewShotWithRandomSearch"]
        EV_CODE["dspy.Evaluate"]
        PROG["dspy.Module"]
    end

    Train -- "bootstraps" --> BS
    BS -- "compiles" --> PROG
    Val -- "passed to" --> EV_CODE
    Metric -- "used by" --> EV_CODE
    PROG -- "scored by" --> EV_CODE
    EV_CODE -- "returns score to" --> RS
```
Sources: [dspy/teleprompt/random_search.py:121-131](), [dspy/teleprompt/bootstrap.py:76-85]()

### Optimization Workflow
1. **Looping**: Optimizers like `BootstrapFewShotWithRandomSearch` iterate through candidate candidate generation seeds [dspy/teleprompt/random_search.py:75-77]().
2. **Validation**: Each candidate program is validated using an `Evaluate` instance running against the validation set (`valset`) [dspy/teleprompt/random_search.py:121-130]().
3. **Ranking**: Candidate programs are tracked and sorted by their `EvaluationResult.score` to select the best performing program [dspy/teleprompt/random_search.py:136-154]().

Sources: [dspy/teleprompt/bootstrap.py:76-97](), [dspy/teleprompt/random_search.py:27-158]()

---

# Page: Few-Shot Optimizers

# Few-Shot Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dspy/evaluate/evaluate.py](dspy/evaluate/evaluate.py)
- [dspy/predict/knn.py](dspy/predict/knn.py)
- [dspy/teleprompt/__init__.py](dspy/teleprompt/__init__.py)
- [dspy/teleprompt/bootstrap.py](dspy/teleprompt/bootstrap.py)
- [dspy/teleprompt/copro_optimizer.py](dspy/teleprompt/copro_optimizer.py)
- [dspy/teleprompt/knn_fewshot.py](dspy/teleprompt/knn_fewshot.py)
- [dspy/teleprompt/random_search.py](dspy/teleprompt/random_search.py)
- [dspy/teleprompt/signature_opt.py](dspy/teleprompt/signature_opt.py)
- [dspy/teleprompt/teleprompt_optuna.py](dspy/teleprompt/teleprompt_optuna.py)
- [tests/evaluate/test_evaluate.py](tests/evaluate/test_evaluate.py)
- [tests/predict/test_knn.py](tests/predict/test_knn.py)
- [tests/teleprompt/test_knn_fewshot.py](tests/teleprompt/test_knn_fewshot.py)
- [tests/teleprompt/test_random_search.py](tests/teleprompt/test_random_search.py)

</details>



## Purpose and Scope

This page documents DSPy optimizers that improve program performance by automatically generating or selecting **few-shot demonstrations** (examples) to include in prompts. These optimizers focus on enhancing the in-context learning capabilities of language models by providing high-quality examples that illustrate the desired input-output behavior.

For instruction optimization (tuning the natural-language instructions in prompts), see page 4.4 (MIPROv2: Instruction & Parameter Optimization). For weight-based optimization through fine-tuning, see page 4.6 (Fine-tuning & Weight Optimization). For the general optimization framework and evaluation, see page 4.1 (Optimization Overview) and page 4.2 (Evaluation Framework).

Sources: `[dspy/teleprompt/bootstrap.py:36-72]`, `[dspy/teleprompt/random_search.py:27-56]`

---

## Overview of Few-Shot Optimization

Few-shot optimizers in DSPy extend module signatures by automatically generating and including optimized demonstrations within prompts sent to the language model. Rather than manually crafting examples or using random samples from training data, these optimizers intelligently select or generate demonstrations that maximize the program's performance on a given metric.

The key distinction among few-shot optimizers is their **demo generation and selection strategy**:

| Optimizer | Code Class & File | Selection Strategy | Use Case |
|-----------|-------------------|-------------------|----------|
| `LabeledFewShot` | `dspy.teleprompt.LabeledFewShot` (`dspy/teleprompt/vanilla.py`) | Random sampling | Simple baseline with labeled data |
| `BootstrapFewShot` | `dspy.teleprompt.BootstrapFewShot` (`dspy/teleprompt/bootstrap.py`) | Metric-based trace filtering | Self-improving with teacher execution |
| `BootstrapFewShotWithRandomSearch` | `dspy.teleprompt.BootstrapFewShotWithRandomSearch` (`dspy/teleprompt/random_search.py`) | Random search over candidate sets | Finding optimal demo combinations & sizes |
| `KNNFewShot` | `dspy.teleprompt.KNNFewShot` (`dspy/teleprompt/knn_fewshot.py`) | K-nearest neighbors vector similarity | Task-adaptive dynamic demo retrieval |
| `BootstrapFewShotWithOptuna` | `dspy.teleprompt.BootstrapFewShotWithOptuna` (`dspy/teleprompt/teleprompt_optuna.py`) | Bayesian search via Optuna study | Optimizing demo indexing across trials |
| `COPRO` | `dspy.teleprompt.COPRO` (`dspy/teleprompt/copro_optimizer.py`) | Iterative prompt generation | Signature and instruction refinement |

All few-shot optimizers produce a compiled program where each `dspy.Predict` module (or subclass) has its `demos` attribute populated with demonstration examples `[dspy/teleprompt/bootstrap.py:94]`, `[dspy/teleprompt/random_search.py:151]`.

---

### Class Hierarchy: Few-Shot Optimizer Implementations

```mermaid
graph TB
    subgraph "CodeEntitySpace [dspy/teleprompt/]"
        TP["Teleprompter<br/>teleprompt.py<br/>.compile() [abstract]"]
        LFS["LabeledFewShot<br/>vanilla.py<br/>param: k"]
        BFS["BootstrapFewShot<br/>bootstrap.py<br/>params: metric, max_bootstrapped_demos,<br/>max_labeled_demos, max_rounds"]
        BFSRS["BootstrapFewShotWithRandomSearch<br/>random_search.py<br/>params: metric, num_candidate_programs"]
        KNN["KNNFewShot<br/>knn_fewshot.py<br/>param: k"]
        OPTO["BootstrapFewShotWithOptuna<br/>teleprompt_optuna.py<br/>params: num_candidate_programs"]
        COPR["COPRO<br/>copro_optimizer.py<br/>params: breadth, depth"]
    end

    TP --> LFS
    TP --> BFS
    TP --> BFSRS
    TP --> KNN
    TP --> OPTO
    TP --> COPR
    BFS -.uses.-> LFS
    BFSRS -.uses.-> BFS
    BFSRS -.uses.-> LFS
    OPTO -.uses.-> BFS
```

Sources: `[dspy/teleprompt/__init__.py:1-16]`, `[dspy/teleprompt/bootstrap.py:36-46]`, `[dspy/teleprompt/random_search.py:27-40]`, `[dspy/teleprompt/knn_fewshot.py:11-12]`, `[dspy/teleprompt/teleprompt_optuna.py:20-30]`, `[dspy/teleprompt/copro_optimizer.py:60-70]`

---

## The Bootstrapping Process

### Conceptual Overview and Code Entity Mapping

**Bootstrapping** is the core mechanism used by `BootstrapFewShot` and related optimizers. It involves using a "teacher" program (which may be the same program being optimized) to generate complete input-output traces that serve as demonstrations for the "student" program.

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language & Task Space"]
        Trainset["trainset<br/>(list of dspy.Example)"]
        Metric["metric<br/>(validation function)"]
        Student["student<br/>(uncompiled program)"]
        Teacher["teacher<br/>(optional program)"]
    end
    
    subgraph CodeEntitySpace ["Code Execution & Compilation Layer"]
        CompileMethod["BootstrapFewShot.compile()<br/>bootstrap.py:87-97"]
        PrepStudents["BootstrapFewShot._prepare_student_and_teacher()<br/>bootstrap.py:99-110"]
        BootstrapLoop["BootstrapFewShot._bootstrap()<br/>bootstrap.py:92"]
        SingleExample["BootstrapFewShot._bootstrap_one_example()<br/>bootstrap.py:182-257"]
        EvalCall["Evaluate.__call__()<br/>evaluate.py:117-158"]
        TrainBuild["BootstrapFewShot._train()<br/>bootstrap.py:94"]
    end
    
    Trainset --> CompileMethod
    Student --> PrepStudents
    Teacher --> PrepStudents
    PrepStudents --> BootstrapLoop
    BootstrapLoop --> SingleExample
    SingleExample --> Metric
    Metric --> EvalCall
    EvalCall --> TrainBuild
    TrainBuild --> Compiled["Compiled Student<br/>with optimized demos"]
```

**Diagram: Bootstrapping Pipeline (Natural Language to Code Entity)**

The process consists of three main phases implemented across `BootstrapFewShot`:
1. **Preparation**: `_prepare_student_and_teacher()` clones student programs and sets up base labeled demos if needed `[dspy/teleprompt/bootstrap.py:99-110]`.
2. **Execution & Tracing**: `_bootstrap()` runs the teacher program on training examples to capture successful execution traces `[dspy/teleprompt/bootstrap.py:179-257]`.
3. **Assignment**: `_train()` distributes validated demonstrations to corresponding predictor modules in the student program `[dspy/teleprompt/bootstrap.py:94]`.

Sources: `[dspy/teleprompt/bootstrap.py:87-97]`, `[dspy/teleprompt/bootstrap.py:99-110]`, `[dspy/evaluate/evaluate.py:117-158]`

### Detailed Bootstrapping Mechanism

```mermaid
sequenceDiagram
    participant BFS as BootstrapFewShot<br/>bootstrap.py:36
    participant Teacher as teacher program<br/>bootstrap.py:103
    participant LM as Language Model<br/>dspy.settings.lm
    participant Metric as metric function<br/>bootstrap.py:54
    
    Note over BFS: For each training example in trainset
    
    BFS->>Teacher: Remove example from demos
    BFS->>Teacher: Execute with context tracing
    Teacher->>LM: Multiple predictor calls (rollout_id, temp=1.0)
    LM-->>Teacher: Responses
    Teacher-->>BFS: Full execution trace
    
    BFS->>Metric: metric(example, prediction, trace)
    Metric-->>BFS: success (bool/float)
    
    alt success (metric_value >= threshold)
        BFS->>BFS: Extract demos from trace
        BFS->>BFS: Map demos to predictor names
        Note over BFS: Store in name2traces[predictor_name]
    else failure
        Note over BFS: Discard trace
    end
```

**Diagram: Single Example Bootstrapping Sequence**

Key implementation details:
1. **Temperature Bypass**: For multiple rounds (`round_idx > 0`), the LM is copied with `temperature=1.0` and a fresh `rollout_id` to bypass caches and gather diverse traces `[dspy/teleprompt/bootstrap.py:68-72]`.
2. **Demo Exclusion**: The current example is temporarily removed from the teacher's demos to prevent label leakage during self-bootstrapping `[dspy/teleprompt/bootstrap.py:194-195]`.
3. **Trace Collection**: DSPy's context tracing captures each predictor's inputs and outputs during the teacher's forward pass `[dspy/teleprompt/bootstrap.py:185-186]`.
4. **Metric Validation**: Traces are only kept if they satisfy the metric. If `metric_threshold` is provided, numeric scores are compared; otherwise, the metric's truthiness/boolean result is used `[dspy/teleprompt/bootstrap.py:56-61]`.

Sources: `[dspy/teleprompt/bootstrap.py:54-72]`, `[dspy/teleprompt/bootstrap.py:179-257]`

---

## Individual Optimizers

### LabeledFewShot

**Class**: `dspy.teleprompt.LabeledFewShot` (`dspy/teleprompt/vanilla.py`)

The simplest few-shot optimizer that constructs demonstrations directly from labeled training data without any bootstrapping. It randomly samples `k` complete examples from the `trainset` and assigns them as demos to each predictor.

Sources: `[dspy/teleprompt/vanilla.py:1-16]`, `[dspy/teleprompt/bootstrap.py:10]`

---

### BootstrapFewShot

**Class**: `dspy.teleprompt.BootstrapFewShot` (`dspy/teleprompt/bootstrap.py`)

The core bootstrapping optimizer that generates demonstrations by executing a teacher program on training examples and validating the results with a metric function.

**Key Parameters**:
- `metric` (Callable): Function that evaluates `(example, prediction, trace)` `[dspy/teleprompt/bootstrap.py:54-55]`.
- `metric_threshold` (float, optional): Minimum metric score for accepting a trace `[dspy/teleprompt/bootstrap.py:56-61]`.
- `max_bootstrapped_demos` (int): Maximum bootstrapped demonstrations per predictor (default: 4) `[dspy/teleprompt/bootstrap.py:64-65]`.
- `max_labeled_demos` (int): Maximum labeled demonstrations per predictor (default: 16) `[dspy/teleprompt/bootstrap.py:66-67]`.
- `max_rounds` (int): Number of bootstrap attempts per example (default: 1) `[dspy/teleprompt/bootstrap.py:68-72]`.

**Teacher Preparation**:
- If `teacher` is `None`, a deepcopy of the student is used as the teacher `[dspy/teleprompt/bootstrap.py:103]`.
- If the teacher is uncompiled, it is first compiled with `LabeledFewShot` using `max_labeled_demos` `[dspy/teleprompt/bootstrap.py:107-109]`.

Sources: `[dspy/teleprompt/bootstrap.py:36-110]`

---

### BootstrapFewShotWithRandomSearch

**Class**: `dspy.teleprompt.BootstrapFewShotWithRandomSearch` (`dspy/teleprompt/random_search.py`)

Extends `BootstrapFewShot` by performing random search over multiple candidate programs with different demo configurations, then selecting the best performer on a validation set.

**Candidate Generation Strategy**:
The optimizer generates candidate programs with special seeds (`seed` in `range(-3, num_candidate_programs)`) `[dspy/teleprompt/random_search.py:75]`:
1. **Seed -3**: Zero-shot baseline `[dspy/teleprompt/random_search.py:81-83]`.
2. **Seed -2**: `LabeledFewShot` only `[dspy/teleprompt/random_search.py:85-88]`.
3. **Seed -1**: Standard `BootstrapFewShot` with unshuffled trainset `[dspy/teleprompt/random_search.py:90-101]`.
4. **Seeds 0+**: Multiple `BootstrapFewShot` runs with shuffled trainsets and randomized demo counts `[dspy/teleprompt/random_search.py:103-119]`.

**Evaluation and Selection**:
Each candidate is evaluated on `valset` (or `trainset` if `valset` is omitted) using `dspy.Evaluate` `[dspy/teleprompt/random_search.py:59]`, `[dspy/teleprompt/random_search.py:121-130]`. The best program is returned, and all evaluated candidates are attached to the `candidate_programs` attribute sorted by score `[dspy/teleprompt/random_search.py:150-154]`.

Sources: `[dspy/teleprompt/random_search.py:27-158]`

---

### KNNFewShot

**Class**: `dspy.teleprompt.KNNFewShot` (`dspy/teleprompt/knn_fewshot.py`) and `dspy.predict.knn.KNN` (`dspy/predict/knn.py`)

Uses k-Nearest Neighbors (KNN) algorithm to dynamically select demonstrations at inference time based on similarity to the current input.

```mermaid
graph TB
    subgraph CodeEntitySpace ["KNNFewShot Execution Flow"]
        Call["compiled_program(**kwargs)<br/>knn_fewshot.py:66"]
        Retriever["KNN.__call__(**kwargs)<br/>knn.py:49-53"]
        VectorEmbed["vectorizer([...])<br/>knn.py:50"]
        Similarity["np.dot(trainset_vectors, query_vector)<br/>knn.py:51"]
        BootstrapDynamic["BootstrapFewShot(knn_trainset)<br/>knn_fewshot.py:60-64"]
        ForwardExec["compiled_program(**kwargs)<br/>knn_fewshot.py:66"]
    end

    Call --> Retriever
    Retriever --> VectorEmbed
    VectorEmbed --> Similarity
    Similarity --> BootstrapDynamic
    BootstrapDynamic --> ForwardExec
```

**Diagram: KNNFewShot Inference Flow**

**Mechanism**:
1. At initialization, `KNNFewShot` instantiates `KNN(k, trainset, vectorizer)` which vectorizes input fields across all training examples `[dspy/teleprompt/knn_fewshot.py:52]`, `[dspy/predict/knn.py:40-47]`.
2. During the forward pass override (`forward_pass`), `KNN.__call__()` calculates vector dot products against incoming query parameters to retrieve the `k` closest examples `[dspy/teleprompt/knn_fewshot.py:58-59]`, `[dspy/predict/knn.py:49-53]`.
3. A temporary `BootstrapFewShot` optimizer runs on the fly with those retrieved neighbors as the `knn_trainset` `[dspy/teleprompt/knn_fewshot.py:60-65]`.

Sources: `[dspy/teleprompt/knn_fewshot.py:11-70]`, `[dspy/predict/knn.py:8-53]`

---

### BootstrapFewShotWithOptuna

**Class**: `dspy.teleprompt.BootstrapFewShotWithOptuna` (`dspy/teleprompt/teleprompt_optuna.py`)

An advanced optimizer that uses Bayesian optimization via the `optuna` library to select the optimal subset or indexing of demonstrations.

**Workflow**:
1. Runs `BootstrapFewShot` to bootstrap a pool of candidate demonstrations for each predictor `[dspy/teleprompt/teleprompt_optuna.py:74-83]`.
2. Defines an `objective(trial)` method that uses `trial.suggest_int()` to select demonstration indices for each predictor `[dspy/teleprompt/teleprompt_optuna.py:48-55]`.
3. Evaluates the resulting program on `valset` across `n_trials = num_candidate_programs` trials to maximize validation scores `[dspy/teleprompt/teleprompt_optuna.py:57-85]`.

Sources: `[dspy/teleprompt/teleprompt_optuna.py:20-90]`

---

### COPRO and SignatureOptimizer

**Class**: `dspy.teleprompt.COPRO` (`dspy/teleprompt/copro_optimizer.py`) and deprecated `SignatureOptimizer` (`dspy/teleprompt/signature_opt.py`)

While primarily prompt/signature optimizers rather than few-shot demo selectors, `COPRO` works alongside or on top of compiled few-shot programs to iteratively refine natural language instructions using a `prompt_model` across a defined `breadth` and `depth` `[dspy/teleprompt/copro_optimizer.py:60-78]`. `SignatureOptimizer` is preserved as a deprecated subclass alias pointing to `COPRO` `[dspy/teleprompt/signature_opt.py:35-52]`.

Sources: `[dspy/teleprompt/copro_optimizer.py:60-150]`, `[dspy/teleprompt/signature_opt.py:1-52]`

---

## Interaction with Evaluation Framework

Few-shot optimizers rely heavily on `dspy.Evaluate` (`dspy/evaluate/evaluate.py`) for validation and candidate selection.

```mermaid
graph LR
    subgraph "CodeEntitySpace [dspy/evaluate/evaluate.py]"
        EV["Evaluate.__call__()"]
        PE["ParallelExecutor"]
        ER["EvaluationResult<br/>score & results"]
    end

    subgraph "Optimizer Call Site"
        RS["BootstrapFewShotWithRandomSearch.compile()"]
    end

    RS -- "calls" --> EV
    EV -- "spawns threads" --> PE
    PE -- "returns execution scores" --> EV
    EV -- "returns" --> ER
    ER -- "score & subscores" --> RS
```

**Implementation Details**:
- `Evaluate` accepts `devset`, `metric`, `num_threads`, and `max_errors` `[dspy/evaluate/evaluate.py:71-85]`.
- Returns an `EvaluationResult` containing an overall `score` percentage and a list of `results` tuples `(example, prediction, score)` `[dspy/evaluate/evaluate.py:48-62]`, `[dspy/evaluate/evaluate.py:143-147]`.
- Candidate selection loops in `BootstrapFewShotWithRandomSearch` inspect `result.score` to track best-performing configurations `[dspy/teleprompt/random_search.py:130-144]`.

Sources: `[dspy/evaluate/evaluate.py:48-161]`, `[dspy/teleprompt/random_search.py:121-144]`

---

## Error Handling during Optimization

The bootstrapping and evaluation subsystems track errors safely across threads:
- **Error Lock**: A `threading.Lock` coordinates thread-safe error counting (`error_count`, `error_lock`) in `BootstrapFewShot` `[dspy/teleprompt/bootstrap.py:84-85]`.
- **Max Errors Threshold**: If errors exceed `max_errors` (or fall back to `dspy.settings.max_errors`), execution halts to prevent runaway failures during large dataset optimization `[dspy/teleprompt/bootstrap.py:73-74]`, `[dspy/teleprompt/random_search.py:69]`.

Sources: `[dspy/teleprompt/bootstrap.py:81-85]`, `[dspy/teleprompt/random_search.py:69]`

---

# Page: MIPROv2: Instruction & Parameter Optimization

# MIPROv2: Instruction & Parameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/modules/ReAct.md](docs/docs/api/modules/ReAct.md)
- [docs/docs/api/optimizers/InferRules.md](docs/docs/api/optimizers/InferRules.md)
- [docs/docs/api/optimizers/MIPROv2.md](docs/docs/api/optimizers/MIPROv2.md)
- [dspy/propose/__init__.py](dspy/propose/__init__.py)
- [dspy/propose/dataset_summary_generator.py](dspy/propose/dataset_summary_generator.py)
- [dspy/propose/grounded_proposer.py](dspy/propose/grounded_proposer.py)
- [dspy/propose/propose_base.py](dspy/propose/propose_base.py)
- [dspy/propose/utils.py](dspy/propose/utils.py)
- [dspy/teleprompt/mipro_optimizer_v2.py](dspy/teleprompt/mipro_optimizer_v2.py)
- [dspy/teleprompt/utils.py](dspy/teleprompt/utils.py)
- [tests/propose/test_grounded_proposer.py](tests/propose/test_grounded_proposer.py)
- [tests/teleprompt/test_utils.py](tests/teleprompt/test_utils.py)

</details>



MIPROv2 (Multi-prompt Instruction PRoposal Optimizer, version 2) is DSPy's primary optimizer for jointly tuning both the instruction text and few-shot demonstration sets of every predictor in a program [docs/docs/api/optimizers/MIPROv2.md:1-3](). It treats prompt optimization as a search problem over discrete categorical parameters, using Bayesian Optimization to find the highest-performing combination [docs/docs/api/optimizers/MIPROv2.md:55-67]().

---

## How MIPROv2 Works

MIPROv2 optimizes a DSPy program by running three sequential phases:

1. **Bootstrap** — Generate multiple candidate few-shot demonstration sets from the training data [dspy/teleprompt/mipro_optimizer_v2.py:403-454]().
2. **Propose** — Use a `GroundedProposer` (itself an LM-powered module) to generate candidate instruction strings for each predictor [dspy/teleprompt/mipro_optimizer_v2.py:456-507]().
3. **Search** — Use Bayesian optimization (via Optuna's TPE sampler) to find the best combination of instructions and demo sets across all predictors [dspy/teleprompt/mipro_optimizer_v2.py:509-694]().

**Optimization Phases Diagram**

```mermaid
flowchart TD
    A["compile(student, trainset, ...)"] --> B["Phase 1: _bootstrap_fewshot_examples()"]
    B --> C["create_n_fewshot_demo_sets()"]
    C --> D["demo_candidates\n{predictor_i: [list_of_demo_sets]}"]
    D --> E["Phase 2: _propose_instructions()"]
    E --> F["GroundedProposer.propose_instructions_for_program()"]
    F --> G["instruction_candidates\n{predictor_i: [list_of_str]}"]
    G --> H["Phase 3: _optimize_prompt_parameters()"]
    H --> I["optuna.create_study(TPESampler)"]
    I --> J["objective(trial):\n_select_and_insert_instructions_and_demos()"]
    J --> K["eval_candidate_program()"]
    K --> L["score → optuna feedback"]
    L --> J
    J --> M["best_program"]
```

Sources: [dspy/teleprompt/mipro_optimizer_v2.py:110-276](), [dspy/teleprompt/mipro_optimizer_v2.py:403-454](), [dspy/teleprompt/mipro_optimizer_v2.py:456-507](), [dspy/teleprompt/mipro_optimizer_v2.py:509-694]()

---

## Class Overview

**MIPROv2 Class Hierarchy and Key Components**

```mermaid
classDiagram
    class Teleprompter {
        <<abstract>>
    }
    class MIPROv2 {
        +metric: Callable
        +prompt_model
        +task_model
        +auto: str
        +num_candidates: int
        +max_bootstrapped_demos: int
        +max_labeled_demos: int
        +seed: int
        +init_temperature: float
        +compile(student, trainset, ...) Any
        -_bootstrap_fewshot_examples(...)
        -_propose_instructions(...)
        -_optimize_prompt_parameters(...)
        -_set_hyperparams_from_run_mode(...)
        -_select_and_insert_instructions_and_demos(...)
        -_perform_full_evaluation(...)
    }
    class GroundedProposer {
        +prompt_model
        +program_code_string: str
        +data_summary: str
        +propose_instructions_for_program(...) dict
        +propose_instruction_for_predictor(...) str
    }
    class GenerateModuleInstruction {
        +describe_program: Predict
        +describe_module: Predict
        +generate_module_instruction: Predict
        +forward(...)
    }
    class Proposer {
        <<abstract>>
        +propose_instructions_for_program()
    }
    Teleprompter <|-- MIPROv2
    Proposer <|-- GroundedProposer
    GroundedProposer --> GenerateModuleInstruction
    MIPROv2 --> GroundedProposer
```

Sources: [dspy/teleprompt/mipro_optimizer_v2.py:61-109](), [dspy/propose/grounded_proposer.py:114-246](), [dspy/propose/propose_base.py:1-13]()

---

## Constructor Parameters

`MIPROv2.__init__` accepts the following parameters:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `metric` | `Callable` | required | Scoring function `(example, prediction, trace) -> float` [dspy/teleprompt/mipro_optimizer_v2.py:88]() |
| `prompt_model` | LM or `None` | `dspy.settings.lm` | LM used to generate instructions [dspy/teleprompt/mipro_optimizer_v2.py:91]() |
| `task_model` | LM or `None` | `dspy.settings.lm` | LM used to evaluate programs [dspy/teleprompt/mipro_optimizer_v2.py:90]() |
| `auto` | `"light"`, `"medium"`, `"heavy"`, or `None` | `"light"` | Auto-configure hyperparameters [dspy/teleprompt/mipro_optimizer_v2.py:84]() |
| `num_candidates` | `int` or `None` | `None` | Candidate count when `auto=None` [dspy/teleprompt/mipro_optimizer_v2.py:87]() |
| `max_bootstrapped_demos` | `int` | `4` | Max bootstrapped demos per predictor [dspy/teleprompt/mipro_optimizer_v2.py:92]() |
| `max_labeled_demos` | `int` | `4` | Max labeled demos per predictor [dspy/teleprompt/mipro_optimizer_v2.py:93]() |
| `seed` | `int` | `9` | Random seed for reproducibility [dspy/teleprompt/mipro_optimizer_v2.py:103]() |
| `init_temperature` | `float` | `1.0` | Temperature used when generating instructions [dspy/teleprompt/mipro_optimizer_v2.py:89]() |
| `metric_threshold` | `float` or `None` | `None` | Minimum metric score for bootstrap acceptance [dspy/teleprompt/mipro_optimizer_v2.py:102]() |

When `auto` is set, `num_candidates` and `num_trials` (in `compile`) must not be set—they are derived automatically [dspy/teleprompt/mipro_optimizer_v2.py:164-167]().

Sources: [dspy/teleprompt/mipro_optimizer_v2.py:62-109](), [dspy/teleprompt/mipro_optimizer_v2.py:154-169]()

---

## Auto-Run Modes

MIPROv2 provides three preset modes defined in `AUTO_RUN_SETTINGS` [dspy/teleprompt/mipro_optimizer_v2.py:46-50]():

| Mode | `n` (candidates) | `val_size` | Use case |
|---|---|---|---|
| `"light"` | 6 | 100 | Fast iteration [dspy/teleprompt/mipro_optimizer_v2.py:47]() |
| `"medium"` | 12 | 300 | Balanced cost/quality [dspy/teleprompt/mipro_optimizer_v2.py:48]() |
| `"heavy"` | 18 | 1000 | Maximum quality [dspy/teleprompt/mipro_optimizer_v2.py:49]() |

Sources: [dspy/teleprompt/mipro_optimizer_v2.py:47-51](), [dspy/teleprompt/mipro_optimizer_v2.py:291-319]()

---

## Phase 1: Bootstrapping Few-Shot Examples

`_bootstrap_fewshot_examples` delegates to `create_n_fewshot_demo_sets` in `dspy/teleprompt/utils.py` [dspy/teleprompt/mipro_optimizer_v2.py:441-452](). This function generates `num_fewshot_candidates` distinct demo sets per predictor.

Each set is produced by a different strategy based on `seed` [dspy/teleprompt/utils.py:328-418]():
- **Seed -3**: Zero-shot (empty)
- **Seed -2**: Labeled-only via `LabeledFewShot`
- **Seed -1**: Unshuffled via `BootstrapFewShot`
- **Seed ≥ 0**: Shuffled random bootstrapped sets

Sources: [dspy/teleprompt/mipro_optimizer_v2.py:403-454](), [dspy/teleprompt/utils.py:328-418]()

---

## Phase 2: Instruction Proposal via GroundedProposer

The `GroundedProposer` generates instruction candidates grounded in program code, dataset summaries, and existing demonstrations [dspy/propose/grounded_proposer.py:249-260]().

### GroundedProposer Context Signals

| Flag | Component | Source Code Reference |
|---|---|---|
| `program_aware_proposer` | `DescribeProgram` & `DescribeModule` | [dspy/propose/grounded_proposer.py:270-278]() |
| `data_aware_proposer` | `create_dataset_summary()` | [dspy/propose/grounded_proposer.py:262-268]() |
| `tip_aware_proposer` | `TIPS` dictionary selection | [dspy/propose/grounded_proposer.py:394-395]() |
| `fewshot_aware_proposer` | Bootstrapped demo context | [dspy/propose/grounded_proposer.py:171-180]() |

**GroundedProposer Data Flow**

```mermaid
flowchart LR
    subgraph "GroundedProposer.init"
        PA["get_dspy_source_code(program)\nprogram_code_string"]
        DA["create_dataset_summary(trainset)\ndata_summary"]
    end
    subgraph "propose_instruction_for_predictor()"
        TIP["TIPS[random_key]\nselected_tip"]
        HIST["create_predictor_level_history_string()\ninstruction_history"]
        GMI["GenerateModuleInstruction.forward()"]
        DP["DescribeProgram(program_code, example)\nprogram_description"]
        DM["DescribeModule(program_code, module)\nmodule_description"]
        GSI["generate_module_instruction\nGenerateSingleModuleInstruction"]
    end
    PA --> GMI
    DA --> GMI
    TIP --> GMI
    HIST --> GMI
    GMI --> DP
    DP --> DM
    DM --> GSI
    GSI --> OUT["proposed_instruction: str"]
```

Sources: [dspy/propose/grounded_proposer.py:249-417](), [dspy/propose/dataset_summary_generator.py:48-99](), [dspy/propose/utils.py:146-183]()

---

## Phase 3: Bayesian Optimization via Optuna

MIPROv2 uses `optuna` to search the joint space of instructions and demo sets [dspy/teleprompt/mipro_optimizer_v2.py:509-694]().

### Search Execution Flow

1. **Parameter Space**: Each predictor's instruction and demo set indices are defined as categorical parameters [dspy/teleprompt/mipro_optimizer_v2.py:754-785]().
2. **Objective Function**: The `objective(trial)` function suggests a combination, inserts it into the program, and evaluates it [dspy/teleprompt/mipro_optimizer_v2.py:754-785]().
3. **Minibatching**: Programs are evaluated on small batches (`minibatch_size`) to save costs, with full evaluations every `minibatch_full_eval_steps` [dspy/teleprompt/mipro_optimizer_v2.py:802-866]().
4. **Pruning**: Optuna can prune underperforming trials early based on intermediate scores [dspy/teleprompt/utils.py:99-105]().

**Search sequence diagram**

```mermaid
sequenceDiagram
    participant "study.optimize()" as Study
    participant "objective(trial)" as Obj
    participant "_select_and_insert_instructions_and_demos()" as Select
    participant "eval_candidate_program()" as Eval
    participant "Evaluate" as Evaluator

    Study->>Obj: "trial (TPE suggestion)"
    Obj->>Select: "trial.suggest_categorical(...)"
    Select-->>Obj: "chosen_params"
    Obj->>Eval: "candidate_program, batch_size"
    Eval->>Evaluator: "devset subset"
    Evaluator-->>Eval: "score"
    Eval-->>Obj: "score"
    Obj-->>Study: "return score"
```

Sources: [dspy/teleprompt/mipro_optimizer_v2.py:509-694](), [dspy/teleprompt/utils.py:47-64](), [dspy/teleprompt/utils.py:74-113]()

---

## Implementation Details

### Instruction Set History
MIPROv2 tracks the performance of instructions over time using `create_predictor_level_history_string`, which aggregates scores for specific instruction strings across different trials to provide feedback to the proposer [dspy/propose/utils.py:78-127]().

### Dataset Summary Generation
The `create_dataset_summary` function uses `DatasetDescriptor` and `ObservationSummarizer` signatures to generate a 2-3 sentence overview of the training data [dspy/propose/dataset_summary_generator.py:7-19](), [dspy/propose/dataset_summary_generator.py:48-99]().

### Optuna Integration
The `_import_optuna` helper ensures the dependency is present before starting optimization [dspy/teleprompt/mipro_optimizer_v2.py:28-39](). The optimizer uses `optuna.samplers.TPESampler` for its search strategy [dspy/teleprompt/mipro_optimizer_v2.py:660-674]().

Sources: [dspy/propose/utils.py:78-127](), [dspy/propose/dataset_summary_generator.py:7-19](), [dspy/teleprompt/mipro_optimizer_v2.py:28-39]()

---

# Page: GEPA & SIMBA: Reflective and Stochastic Optimization

# GEPA & SIMBA: Reflective and Stochastic Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/optimizers/GEPA/GEPA_Advanced.md](docs/docs/api/optimizers/GEPA/GEPA_Advanced.md)
- [docs/docs/api/optimizers/GEPA/overview.md](docs/docs/api/optimizers/GEPA/overview.md)
- [docs/docs/api/optimizers/SIMBA.md](docs/docs/api/optimizers/SIMBA.md)
- [docs/docs/cheatsheet.md](docs/docs/cheatsheet.md)
- [docs/docs/diving-deeper/gepa-in-depth.md](docs/docs/diving-deeper/gepa-in-depth.md)
- [dspy/predict/best_of_n.py](dspy/predict/best_of_n.py)
- [dspy/predict/react_v2.py](dspy/predict/react_v2.py)
- [dspy/predict/refine.py](dspy/predict/refine.py)
- [dspy/teleprompt/gepa/__init__.py](dspy/teleprompt/gepa/__init__.py)
- [dspy/teleprompt/gepa/gepa.py](dspy/teleprompt/gepa/gepa.py)
- [dspy/teleprompt/gepa/gepa_utils.py](dspy/teleprompt/gepa/gepa_utils.py)
- [dspy/teleprompt/gepa/instruction_proposal.py](dspy/teleprompt/gepa/instruction_proposal.py)
- [dspy/teleprompt/infer_rules.py](dspy/teleprompt/infer_rules.py)
- [dspy/teleprompt/simba.py](dspy/teleprompt/simba.py)
- [dspy/teleprompt/simba_utils.py](dspy/teleprompt/simba_utils.py)
- [tests/predict/snapshots/rlm_python_interpreter_lm_request.json](tests/predict/snapshots/rlm_python_interpreter_lm_request.json)
- [tests/predict/test_react_v2.py](tests/predict/test_react_v2.py)
- [tests/teleprompt/gepa_dummy_lm.json](tests/teleprompt/gepa_dummy_lm.json)
- [tests/teleprompt/test_gepa.py](tests/teleprompt/test_gepa.py)
- [tests/teleprompt/test_gepa_builtin_instruction_proposer.py](tests/teleprompt/test_gepa_builtin_instruction_proposer.py)
- [tests/teleprompt/test_gepa_instruction_proposer.py](tests/teleprompt/test_gepa_instruction_proposer.py)

</details>



## Purpose and Scope

This page documents two advanced optimization strategies in DSPy: **GEPA** (Genetic Evolution of Prompts through Adaptation) and **SIMBA** (Stochastic Introspective Mini-Batch Ascent), alongside the rule-induction helper **InferRules**. While both GEPA and SIMBA aim to improve program performance through automated prompt refinement, they employ fundamentally different optimization philosophies: GEPA uses a **reflective, Pareto-based evolutionary search** driven by textual feedback and adapter integration, while SIMBA uses a **stochastic, mini-batch ascent** approach that alternates between appending successful demonstrations and introspective rule generation.

Sources: [dspy/teleprompt/gepa/gepa.py:155-165](), [dspy/teleprompt/simba.py:18-26](), [dspy/teleprompt/infer_rules.py:12-25]()

## GEPA: Reflective Prompt Evolution

GEPA is an evolutionary optimizer implemented in `dspy.teleprompt.gepa` that uses reflection to evolve text components and code submodules of complex DSPy systems. It captures full execution traces of a DSPy module, identifies predictor-specific segments, and reflects on their behavior via `InstructionProposer` [dspy/teleprompt/gepa/instruction_proposal.py]() to propose new instructions. A unique capability of GEPA is its support for `dspy.Flex` modules, where it optimizes raw Python code components alongside natural language instructions [dspy/teleprompt/gepa/gepa.py:135-144]().

### System Architecture & Data Flow

GEPA's optimization loop coordinates with `DspyAdapter` to bridge execution traces with the underlying evolutionary engine, returning a structured `DspyGEPAResult` [dspy/teleprompt/gepa/gepa.py:70-94]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        GEPA_Class["GEPA"]
        Adapter["DspyAdapter"]
        Result["DspyGEPAResult"]
        Proposer["InstructionProposer"]
        FlexUtils["gepa_flex_utils"]
    end

    subgraph "NaturalLanguageSpace"
        Trace["DSPyTrace"]
        Feedback["ScoreWithFeedback"]
        Reflect["ReflectionLMAnalysis"]
        NewInst["ProposedInstruction"]
        NewCode["ProposedFlexCode"]
    end

    GEPA_Class -->|evaluates| Adapter
    Adapter -->|captures| Trace
    Trace -->|analyzed by| Reflect
    Reflect -->|invokes| Proposer
    Reflect -->|uses| FlexUtils
    Proposer -->|outputs| NewInst
    FlexUtils -->|outputs| NewCode
    NewInst -->|updates| Adapter
    NewCode -->|updates| Adapter
    Adapter -->|builds| OptimizedModule["dspy.Module"]
    GEPA_Class -->|returns| Result
```
Sources: [dspy/teleprompt/gepa/gepa.py:70-144](), [dspy/teleprompt/gepa/gepa_utils.py:86-134](), [dspy/teleprompt/gepa/instruction_proposal.py:1-25]()

### Key Classes and Functions

*   **`GEPA` Class**: The main teleprompter entry point. It accepts a `metric` conforming to `GEPAFeedbackMetric` and coordinates Pareto-frontier candidate maintenance [dspy/teleprompt/gepa/gepa.py:34-43]().
*   **`DspyGEPAResult`**: A dataclass encapsulating candidates, lineage parents, validation subscores, aggregate scores, and best-candidate properties [dspy/teleprompt/gepa/gepa.py:70-126]().
*   **`DspyAdapter`**: Manages candidate compilation via `build_program` and coordinates proposal generation through `propose_new_texts` [dspy/teleprompt/gepa/gepa_utils.py:108-152]().
*   **`ScoreWithFeedback`**: A `Prediction subclass that bundles numeric `score`, string `feedback`, and optional `objective_scores` [dspy/teleprompt/gepa/gepa_utils.py:70-74]().
*   **`InstructionProposer`**: GEPA's built-in instruction proposer, supporting reference skills (`_SkillLoader`), additional instructions, and length limits [dspy/teleprompt/gepa/instruction_proposal.py:43-121]().

Sources: [dspy/teleprompt/gepa/gepa.py:34-126](), [dspy/teleprompt/gepa/gepa_utils.py:70-152](), [dspy/teleprompt/gepa/instruction_proposal.py:43-121]()

## SIMBA: Stochastic Introspective Mini-Batch Ascent

SIMBA optimizes DSPy programs by evaluating performance across stochastic mini-batches (`bsize`) over multiple training steps (`max_steps`) [dspy/teleprompt/simba.py:29-43](). It identifies challenging examples with high output variability and applies modular strategies: either appending successful demonstrations or generating introspective rules [dspy/teleprompt/simba.py:17-26]().

### Optimization Strategy & Data Flow

SIMBA maintains a pool of candidate programs, evaluates them using softmax sampling over average scores (`softmax_sample`), and updates predictor configurations via helper strategies [dspy/teleprompt/simba.py:116-146]().

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        SIMBA_Class["SIMBA"]
        Compile["SIMBA.compile"]
        Softmax["softmax_sample"]
    end

    subgraph "NaturalLanguageSpace"
        DemoStrat["append_a_demo"]
        RuleStrat["append_a_rule"]
        FeedbackSig["OfferFeedback"]
    end

    Compile -->|samplesBatch| Softmax
    Softmax -->|selectsProgram| DemoStrat
    Softmax -->|selectsProgram| RuleStrat
    RuleStrat -->|uses| FeedbackSig
    FeedbackSig -->|updates| Signature["dspy.Signature"]
```
Sources: [dspy/teleprompt/simba.py:86-146](), [dspy/teleprompt/simba_utils.py:73-172]()

### Key Components

*   **`SIMBA`**: Initialized with a `metric`, `bsize`, `num_candidates`, `max_steps`, and `max_demos`, compiling student modules into updated variations [dspy/teleprompt/simba.py:29-84]().
*   **`append_a_demo`**: Appends successful execution trajectories as `dspy.Example` demonstrations to predictor demo lists [dspy/teleprompt/simba_utils.py:73-101]().
*   **`append_a_rule`**: Leverages feedback signatures to contrast better and worse trajectories, appending rule advice to predictor instructions [dspy/teleprompt/simba_utils.py:108-172]().

Sources: [dspy/teleprompt/simba.py:29-84](), [dspy/teleprompt/simba_utils.py:73-172]()

## InferRules: Iterative Rule Induction

The `InferRules` optimizer extends few-shot optimization by adding a structured rule induction phase [dspy/teleprompt/infer_rules.py:12-25](). It uses induction programs to extract concise, natural language rules from training dataset traces.

### Data Flow in InferRules

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        InferRules_Class["InferRules"]
        RulesProg["RulesInductionProgram"]
    end

    subgraph "NaturalLanguageSpace"
        Bootstrap["BootstrapFewShot.compile"]
        Induce["induce_natural_language_rules"]
        Update["update_program_instructions"]
    end

    InferRules_Class -->|inherits| Bootstrap
    InferRules_Class -->|invokes| Induce
    Induce --> RulesProg
    RulesProg -->|generates| Update
```
Sources: [dspy/teleprompt/infer_rules.py:12-59](), [dspy/teleprompt/infer_rules.py:126-152]()

### Key Classes
*   **`InferRules`**: Inherits from `BootstrapFewShot` and runs iterative candidate exploration augmented by rule induction [dspy/teleprompt/infer_rules.py:12-59]().
*   **`RulesInductionProgram`**: A module utilizing `ChainOfThought` to synthesize structured rules [dspy/teleprompt/infer_rules.py:126-152]().

Sources: [dspy/teleprompt/infer_rules.py:12-152]()

## Comparative Metrics and Iterative Refinement

| Feature | GEPA | SIMBA | InferRules |
| :--- | :--- | :--- | :--- |
| **Primary Mechanism** | Pareto-based Genetic Evolution | Mini-batch Stochastic Ascent | Few-shot Bootstrapping + Rules |
| **Refinement Type** | Instruction & Flex code mutation | Demos + Rule-based instructions | Bootstrapped demos + Induced rules |
| **Metric Input** | `GEPAFeedbackMetric` returning `ScoreWithFeedback` | Scalar `metric` function | Standard DSPy evaluation metric |
| **Trace Usage** | Full execution trace reflection | Trajectory contrast (Good vs Bad) | Trace-based rule induction |
| **Parallelism** | Thread-backed evaluation batching | Thread-backed execution | Standard few-shot threading |

Sources: [dspy/teleprompt/gepa/gepa.py:34-43](), [dspy/teleprompt/simba.py:32-40](), [dspy/teleprompt/infer_rules.py:12-35]()

---

# Page: Fine-tuning & Weight Optimization

# Fine-tuning & Weight Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/rl_multihop/index.ipynb](docs/docs/tutorials/rl_multihop/index.ipynb)
- [docs/docs/tutorials/rl_papillon/index.ipynb](docs/docs/tutorials/rl_papillon/index.ipynb)
- [dspy/clients/lm_local.py](dspy/clients/lm_local.py)
- [dspy/clients/openai.py](dspy/clients/openai.py)
- [dspy/clients/provider.py](dspy/clients/provider.py)
- [dspy/clients/utils_finetune.py](dspy/clients/utils_finetune.py)
- [dspy/teleprompt/bettertogether.py](dspy/teleprompt/bettertogether.py)
- [dspy/teleprompt/bootstrap_finetune.py](dspy/teleprompt/bootstrap_finetune.py)
- [dspy/teleprompt/grpo.py](dspy/teleprompt/grpo.py)
- [tests/clients/test_lm_local.py](tests/clients/test_lm_local.py)
- [tests/teleprompt/test_bettertogether.py](tests/teleprompt/test_bettertogether.py)
- [tests/teleprompt/test_bootstrap_finetune.py](tests/teleprompt/test_bootstrap_finetune.py)

</details>



This page documents DSPy's weight optimization capabilities, which distill program knowledge into model weights through supervised fine-tuning and reinforcement learning. Weight optimization complements prompt optimization (see [Few-Shot Optimizers](#4.3) and [MIPROv2: Instruction & Parameter Optimization](#4.4)) by creating specialized model checkpoints rather than updating in-context demonstrations or instructions.

For general optimization concepts and the `Teleprompter` base class, see [Optimization Overview](#4.1). For evaluation infrastructure used during optimization, see [Evaluation Framework](#4.2).

---

## Weight Optimization vs Prompt Optimization

DSPy provides two optimization strategies:

**Prompt Optimization** (covered in sections [Few-Shot Optimizers](#4.3), [MIPROv2: Instruction & Parameter Optimization](#4.4), [GEPA & SIMBA: Reflective and Stochastic Optimization](#4.5)):
- Modifies `Predict.demos` and `Predict.signature.instructions`.
- No model retraining required.
- Fast iteration cycles.
- Works with any LM provider.
- Results in larger prompts (token cost).

**Weight Optimization** (this page):
- Updates model parameters through fine-tuning or RL.
- Requires training infrastructure.
- Slower iteration cycles.
- Provider-dependent (must support fine-tuning interfaces).
- Results in specialized model checkpoints.
- Can distill larger models into smaller ones [docs/docs/learn/optimization/optimizers.md:65-69]().

```mermaid
graph TB
    subgraph "Prompt Optimization Path"
        P1["Student Program<br/>(unoptimized)"]
        P2["Generate Examples<br/>via Teacher"]
        P3["Select demos & instructions<br/>BootstrapFewShot/MIPROv2"]
        P4["Optimized Program<br/>(new demos/instructions)"]
        P1 --> P2
        P2 --> P3
        P3 --> P4
    end
    
    subgraph "Weight Optimization Path"
        W1["Student Program<br/>(unoptimized)"]
        W2["Bootstrap Training Data<br/>via Teacher"]
        W3["Fine-tune Model<br/>BootstrapFinetune/GRPO"]
        W4["Optimized Program<br/>(new LM checkpoint)"]
        W1 --> W2
        W2 --> W3
        W3 --> W4
    end
    
    P4 -.larger prompts.-> Cost1["Higher inference cost"]
    W4 -.smaller model.-> Cost2["Lower inference cost"]
```

**Diagram: Prompt vs Weight Optimization Paths**

**Sources:** [dspy/teleprompt/bootstrap_finetune.py:36-134](), [docs/docs/learn/optimization/optimizers.md:24-33]()

---

## BootstrapFinetune: Supervised Fine-Tuning

`BootstrapFinetune` is the primary teleprompter for supervised weight optimization. It generates training data by executing a teacher program, then fine-tunes the student's LM on successful traces [dspy/teleprompt/bootstrap_finetune.py:36-45]().

### Basic Usage

```python
import dspy

# Configure student with a finetunable LM
student = MyModule()
student.set_lm(dspy.LM("openai/local:Qwen/Qwen2.5-1.5B-Instruct"))

# Define metric for filtering training data
def metric(example, pred, trace=None):
    return example.answer == pred.answer

# Create optimizer
optimizer = dspy.BootstrapFinetune(
    metric=metric,
    multitask=True,  # Train all predictors with same data
    train_kwargs={
        "num_train_epochs": 3,
        "per_device_train_batch_size": 4,
    },
)

# Compile (starts fine-tuning)
compiled_student = optimizer.compile(
    student=student,
    trainset=trainset,
    teacher=teacher,  # Optional; uses student if None
)
```

**Sources:** [dspy/teleprompt/bootstrap_finetune.py:36-134]()

### Compilation Pipeline

The `compile` method orchestrates the full transition from a prompted program to a weight-optimized one [dspy/teleprompt/bootstrap_finetune.py:60-134]().

```mermaid
graph TB
    Input["compile(student, trainset, teacher)"]
    
    subgraph "Phase 1: Data Collection"
        Val1["Validate Inputs<br/>all_predictors_have_lms()"]
        Boot["Bootstrap Training Data<br/>bootstrap_trace_data()"]
        Val1 --> Boot
    end
    
    subgraph "Phase 2: Data Preparation"
        Prep["Prepare Fine-tune Data<br/>_prepare_finetune_data()"]
        Filter["Filter by Metric<br/>if metric is not None"]
        Format["Format via Adapter<br/>infer_data_format()"]
        Prep --> Filter
        Filter --> Format
    end
    
    subgraph "Phase 3: Fine-tuning"
        Jobs["Create Training Jobs<br/>per (LM, data_key)"]
        FT["Start Fine-tuning<br/>finetune_lms()"]
        Wait["Wait for Completion<br/>job.result()"]
        Jobs --> FT
        FT --> Wait
    end
    
    subgraph "Phase 4: Update Program"
        Update["Update Predictor LMs<br/>pred.lm = finetuned_lm"]
        Demos["Clear/Keep Demos<br/>based on exclude_demos"]
        Update --> Demos
    end
    
    Input --> Val1
    Boot --> Prep
    Format --> Jobs
    Wait --> Update
    Demos --> Output["Compiled Student<br/>(with fine-tuned LM)"]
```

**Diagram: BootstrapFinetune Compilation Pipeline**

**Sources:** [dspy/teleprompt/bootstrap_finetune.py:60-134](), [dspy/teleprompt/bootstrap_trace.py:14-15]()

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `metric` | `Callable` | `None` | Filters training data; only examples where `metric(example, pred, trace)` is truthy are used [dspy/teleprompt/bootstrap_finetune.py:39-39](). |
| `multitask` | `bool` | `True` | If `True`, all predictors train on the same data; if `False`, each predictor gets separate data [dspy/teleprompt/bootstrap_finetune.py:40-40](). |
| `train_kwargs` | `dict` | `None` | Passed to the fine-tuning backend [dspy/teleprompt/bootstrap_finetune.py:41-41](). |
| `adapter` | `Adapter` | `None` | Formats training data for the LM [dspy/teleprompt/bootstrap_finetune.py:42-42](). |
| `exclude_demos` | `bool` | `False` | If `True`, clears `Predict.demos` after fine-tuning to rely solely on weights [dspy/teleprompt/bootstrap_finetune.py:43-43](). |

**Sources:** [dspy/teleprompt/bootstrap_finetune.py:36-59]()

---

## BetterTogether: Meta-Optimization

`BetterTogether` is a meta-optimizer that combines prompt optimization and weight optimization in configurable sequences [dspy/teleprompt/bettertogether.py:32-39](). It is based on the insight that prompt optimization can discover reasoning strategies while weight optimization specializes the model to execute them [dspy/teleprompt/bettertogether.py:41-43]().

### Common Strategies
- **`"p -> w"`**: Optimize prompts first, then fine-tune [dspy/teleprompt/bettertogether.py:138-140]().
- **`"p -> w -> p"`**: Optimize prompts, fine-tune, then refine prompts on the new model weights [dspy/teleprompt/bettertogether.py:127-128]().
- **`"mipro -> gepa -> mipro"`**: Chaining different prompt optimizers before weight updates [dspy/teleprompt/bettertogether.py:109-122]().

**Sources:** [dspy/teleprompt/bettertogether.py:32-140](), [docs/docs/api/optimizers/BetterTogether.md:1-80]()

---

## GRPO: Online Reinforcement Learning

`GRPO` (Group Relative Policy Optimization) enables online reinforcement learning over DSPy programs [dspy/teleprompt/grpo.py:26-46](). It is specifically designed for multi-module programs where individual steps need to be optimized against a global reward [docs/docs/tutorials/rl_papillon/index.ipynb:11-13]().

### Arbor Integration

GRPO in DSPy utilizes the **Arbor** framework for serving and RL execution [docs/docs/tutorials/rl_papillon/index.ipynb:15-18](). This allows optimizing a student program's weights using relative rewards calculated across a group of rollouts [dspy/teleprompt/grpo.py:38-38]().

```python
import arbor
from arbor import ArborGRPO, ArborProvider

# Initialize Arbor server
arbor_server_info = arbor.init()

# Configure DSPy to use Arbor provider
local_lm = dspy.LM(
    model=f"openai/arbor:{local_lm_name}",
    provider=ArborProvider(),
    api_base=arbor_server_info["base_url"],
)
dspy.configure(lm=local_lm)
```

**Sources:** [docs/docs/tutorials/rl_papillon/index.ipynb:31-51](), [dspy/teleprompt/grpo.py:26-46]()

### RL Workflow Architecture

The `GRPO` optimizer bridges the gap between DSPy's high-level module structure and low-level RL backends like Arbor.

```mermaid
graph TB
    subgraph "DSPy Program Space"
        Module["dspy.Module"]
        Predictor1["dspy.predict.Predict (P1)"]
        Predictor2["dspy.predict.Predict (P2)"]
        Module --> Predictor1
        Module --> Predictor2
    end

    subgraph "GRPO Optimization Engine"
        ArborGRPO["dspy.teleprompt.grpo.GRPO"]
        Rollout["dspy.teleprompt.bootstrap_trace.bootstrap_trace_data"]
        Group["dspy.clients.utils_finetune.GRPOGroup"]
        Backend["Arbor RL Backend"]
        
        ArborGRPO --> Rollout
        Rollout --> Group
        Group --> Backend
    end

    Predictor1 -. "samples rollouts" .-> Rollout
    Predictor2 -. "samples rollouts" .-> Rollout
    Backend -. "weight updates" .-> Predictor1
    Backend -. "weight updates" .-> Predictor2
```

**Diagram: GRPO Multi-Module RL Architecture**

**Sources:** [dspy/teleprompt/grpo.py:26-111](), [docs/docs/tutorials/rl_papillon/index.ipynb:11-13](), [dspy/teleprompt/bootstrap_trace.py:14-21]()

### Key GRPO Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_rollouts_per_grpo_step` | `int` | Number of samples per input to compute relative advantage [dspy/teleprompt/grpo.py:38-38](). |
| `num_train_steps` | `int` | Total RL iterations [dspy/teleprompt/grpo.py:35-35](). |
| `failure_score` | `float` | Reward assigned when a trace fails to complete [dspy/teleprompt/grpo.py:42-42](). |
| `format_failure_score` | `float` | Reward for traces that violate formatting constraints [dspy/teleprompt/grpo.py:43-43](). |

**Sources:** [dspy/teleprompt/grpo.py:26-64]()

---

## Infrastructure and Providers

Weight optimization requires integration with specific model providers that support fine-tuning or reinforcement learning interfaces.

### Provider Capabilities

Providers implement specific methods to handle the weight update process, often involving background jobs or local training loops.

- **OpenAI**: Supports supervised fine-tuning through the `TrainingJobOpenAI` abstraction [dspy/teleprompt/bootstrap_finetune.py:150-155]().
- **Local**: Uses the `LocalProvider` to trigger local fine-tuning sessions via backends like `SGLang` or `TRL` [dspy/teleprompt/bettertogether.py:133-137]().
- **Arbor**: Specialized for online RL (GRPO) workflows, providing the `ArborProvider` for communicating with the Arbor RL server [docs/docs/tutorials/rl_papillon/index.ipynb:34-41]().

### Data Flow for Fine-Tuning

The following diagram bridges the DSPy program logic with the underlying provider infrastructure, specifically focusing on how `BootstrapFinetune` interacts with model backends.

```mermaid
graph LR
    subgraph "DSPy Code Space"
        BF["dspy.teleprompt.bootstrap_finetune.BootstrapFinetune"]
        LM["dspy.clients.lm.LM"]
        AD["dspy.adapters.chat_adapter.ChatAdapter"]
    end

    subgraph "Provider Space"
        OP["dspy.clients.openai.OpenAIProvider"]
        LP["dspy.clients.lm_local.LocalProvider"]
        AP["arbor.ArborProvider"]
    end

    subgraph "Infrastructure"
        OAI_API["OpenAI Fine-tuning API"]
        SGL["SGLang Server"]
        TRL["TRL SFTTrainer"]
    end

    BF -->|calls finetune_lms| LM
    LM -->|delegates to| OP
    LM -->|delegates to| LP
    LM -->|delegates to| AP
    
    OP -->|uploads data| OAI_API
    LP -->|launches| SGL
    LP -->|executes| TRL
    
    AD -->|defines| FMT["dspy.clients.utils_finetune.TrainDataFormat.CHAT"]
    FMT -.-> OP
    FMT -.-> LP
```

**Diagram: Fine-tuning Data Flow and Provider Mapping**

**Sources:** [dspy/teleprompt/bootstrap_finetune.py:137-150](), [dspy/clients/utils_finetune.py:58-61](), [docs/docs/tutorials/rl_papillon/index.ipynb:31-51]()

---

## Comparison of Weight-Based Optimizers

| Optimizer | Method | Primary Use Case |
|-----------|--------|------------------|
| `BootstrapFinetune` | Supervised Learning | Distilling teacher behavior into smaller model weights [dspy/teleprompt/bootstrap_finetune.py:36-45](). |
| `BetterTogether` | Hybrid | Iteratively improving both prompts and weights for maximum performance [dspy/teleprompt/bettertogether.py:32-43](). |
| `GRPO` | Reinforcement Learning | Optimizing complex multi-step reasoning against sparse rewards [dspy/teleprompt/grpo.py:26-46](). |

**Sources:** [dspy/teleprompt/bootstrap_finetune.py](), [dspy/teleprompt/bettertogether.py](), [dspy/teleprompt/grpo.py]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/cache/index.md](docs/docs/tutorials/cache/index.md)
- [docs/docs/tutorials/deployment/index.md](docs/docs/tutorials/deployment/index.md)
- [dspy/clients/__init__.py](dspy/clients/__init__.py)
- [dspy/clients/cache.py](dspy/clients/cache.py)
- [dspy/clients/disk_serialization.py](dspy/clients/disk_serialization.py)
- [dspy/clients/engines/lifecycle.py](dspy/clients/engines/lifecycle.py)
- [dspy/streaming/messages.py](dspy/streaming/messages.py)
- [dspy/streaming/streamify.py](dspy/streaming/streamify.py)
- [dspy/streaming/streaming_listener.py](dspy/streaming/streaming_listener.py)
- [tests/clients/test_cache.py](tests/clients/test_cache.py)
- [tests/clients/test_disk_serialization.py](tests/clients/test_disk_serialization.py)
- [tests/streaming/test_streaming.py](tests/streaming/test_streaming.py)

</details>



This page provides a high-level overview of DSPy's advanced runtime capabilities: caching, asynchronous and parallel execution, streaming responses, program state serialization, output validation, and sandboxed code execution. These features are layered on top of the core `LM`, `Predict`, and `Module` abstractions and apply across most program patterns.

For foundational module construction, see [Building DSPy Programs](#3). For configuration of LM providers, see [Language Model Integration](#2.2). 

For detailed information, refer to the following child pages:
- [Caching & Performance Optimization](#5.1)
- [Parallel & Async Execution](#5.2)
- [Streaming Output](#5.3)
- [State Management & Serialization](#5.4)
- [Assertions & Output Validation](#5.5)
- [Code Execution & Sandboxing](#5.6)

---

## Feature Areas at a Glance

| Feature | Primary Code Entities | Child Page Reference |
|---|---|---|
| Caching | `request_cache`, `DSPY_CACHE`, `configure_cache`, `Cache` | [Caching & Performance Optimization](#5.1) |
| Async Execution | `LM.aforward`, `BaseLM.acall`, `asyncify`, `syncify`, `ParallelExecutor` | [Parallel & Async Execution](#5.2) |
| Streaming Output | `streamify`, `StreamListener`, `StatusMessageProvider`, `StreamResponse` | [Streaming Output](#5.3) |
| State Management | `Predict.dump_state`, `Predict.load_state`, `Module.save`, `dspy.load` | [State Management & Serialization](#5.4) |
| Assertions & Validation | `dspy.Assert`, `dspy.Suggest`, `Retry` | [Assertions & Output Validation](#5.5) |
| Code Execution | `PythonInterpreter`, `ProgramOfSolution`, `InterpreterPool`, `dspy.RLM` | [Code Execution & Sandboxing](#5.6) |

Sources: [dspy/clients/__init__.py:19-51](), [dspy/clients/cache.py:33-98](), [dspy/streaming/streamify.py:52-85](), [dspy/streaming/streaming_listener.py:28-47]()

---

## Caching & Performance Optimization

By default, every `LM` instance caches its responses. The cache is a two-tier system—memory first (`cachetools.LRUCache`), then disk (`diskcache.FanoutCache`)—implemented in `dspy/clients/cache.py` and exposed as `dspy.cache` (`DSPY_CACHE`).

### How Caching Fits Into the LM Call

Diagram: LM Call with Cache Layers (Natural Language Space to Code Entity Space)
```mermaid
flowchart TD
    NL_Req[""Natural Language Request""] --> Code_LM[""LM.forward / LM.aforward""]
    Code_LM --> Code_Cache[""Cache.get(request)""]
    Code_Cache --> CheckHit{""Cache Hit?""}
    CheckHit -- ""Yes"" --> ReturnCached[""Return Cached Response (cache_hit=True)""]
    CheckHit -- ""No"" --> CodeExec[""litellm.completion / acompletion""]
    CodeExec --> CodePut[""Cache.put(request, response)""]
    CodePut --> ReturnNew[""Return Fresh Response""]
```
Sources: [dspy/clients/cache.py:40-46](), [dspy/clients/cache.py:115-147](), [dspy/clients/lm.py:133-169]()

For details on disk serialization, safe type allowlists, and rollout control, see [Caching & Performance Optimization](#5.1).

---

## Parallel & Async Execution

Every entry point in DSPy has a sync and an async variant. Async variants use Python `asyncio` and delegate to `litellm.acompletion` or `litellm.aembedding`.

### Code Entity Map for Execution Layers

Diagram: Sync vs Async Execution Paths
```mermaid
graph LR
    subgraph "User-Facing Layer"
        A1["Module.__call__"]
        A2["Module.acall"]
    end
    subgraph "Predict Layer"
        B1["Predict.forward"]
        B2["Predict.aforward"]
    end
    subgraph "Engine Layer"
        C1["LM.forward"]
        C2["LM.aforward"]
    end
    subgraph "Provider SDK"
        D1["litellm.completion"]
        D2["litellm.acompletion"]
    end

    A1 --> B1 --> C1 --> D1
    A2 --> B2 --> C2 --> D2
```
Sources: [dspy/clients/lm.py:133-207](), [dspy/predict/predict.py:211-236]()

For details on `asyncify`, `syncify`, and `ParallelExecutor`, see [Parallel & Async Execution](#5.2).

---

## Streaming Output

Streaming allows partial tokens and status updates to be emitted while the program is running using the `streamify` wrapper.

### Streaming and Status Flow

Diagram: Streaming and Status Flow (Natural Language to Code Entities)
```mermaid
sequenceDiagram
    participant User as ""User Code""
    participant Streamify as ""streamify(Module)""
    participant Listener as ""StreamListener""
    participant Callback as ""StatusStreamingCallback""
    participant LM as ""LM (litellm)""

    User->>Streamify: ""async for value in program(...)""
    Streamify->>Callback: ""on_module_start / on_tool_start""
    Callback-->>User: ""StatusMessage(...)""
    Streamify->>LM: ""stream=True""
    LM-->>Listener: ""Receive(chunk)""
    Listener-->>User: ""StreamResponse(chunk, field_name)""
    LM-->>Streamify: ""Final Prediction""
    Streamify-->>User: ""Prediction Object""
```
Sources: [dspy/streaming/streamify.py:31-63](), [dspy/streaming/streaming_listener.py:26-50](), [dspy/streaming/messages.py:98-129]()

For details on `StreamListener`, adapters support, and `status_message_provider`, see [Streaming Output](#5.3).

---

## State Management & Serialization

DSPy programs can be saved and loaded to persist configurations, few-shot demonstrations, and parameters via module serialization routines.

- **Unsafe LM State Keys**: `UNSAFE_LM_STATE_KEYS` are automatically stripped during state loading to prevent security vulnerabilities.

For details on `dump_state`, `load_state`, and pickling behaviors, see [State Management & Serialization](#5.4).

---

## Assertions & Output Validation

DSPy supports programmatic assertions and soft suggestions (`dspy.Assert`, `dspy.Suggest`) to enforce constraints on model outputs, leveraging automated retry loops when validation fails.

For details on assertion mechanics, exceptions, and the `Retry` module, see [Assertions & Output Validation](#5.5).

---

## Code Execution & Sandboxing

DSPy executes LLM-generated code safely within isolated interpreters (e.g., Pyodide via Deno, local interpreters, and recursive language models).

Diagram: Sandboxed Execution Flow
```mermaid
graph LR
    subgraph "Host Python"
        A["ProgramOfThought"]
        B["PythonInterpreter"]
    end
    subgraph "Deno Sandbox (WASM)"
        C["runner.js"]
        D["Pyodide Instance"]
    end
    
    A -- "execute(code)" --> B
    B -- "JSON-RPC Request" --> C
    C -- "pyodide.runPython()" --> D
    D -- "SUBMIT(result)" --> C
    C -- "JSON-RPC Result" --> B
    B -- "FinalOutput" --> A
```
Sources: [dspy/primitives/python_interpreter.py:97-120](), [dspy/primitives/runner.js:141-151](), [dspy/predict/program_of_thought.py:140-156]()

For details on sandboxing, JSON-RPC communication, interpreter pools, and `dspy.RLM`, see [Code Execution & Sandboxing](#5.6).

---

# Page: Caching & Performance Optimization

# Caching & Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/cache/index.md](docs/docs/tutorials/cache/index.md)
- [docs/docs/tutorials/deployment/index.md](docs/docs/tutorials/deployment/index.md)
- [dspy/clients/__init__.py](dspy/clients/__init__.py)
- [dspy/clients/cache.py](dspy/clients/cache.py)
- [dspy/clients/disk_serialization.py](dspy/clients/disk_serialization.py)
- [dspy/utils/caching.py](dspy/utils/caching.py)
- [dspy/utils/unbatchify.py](dspy/utils/unbatchify.py)
- [tests/clients/test_cache.py](tests/clients/test_cache.py)
- [tests/clients/test_disk_serialization.py](tests/clients/test_disk_serialization.py)
- [tests/utils/test_caching.py](tests/utils/test_caching.py)
- [tests/utils/test_unbatchify.py](tests/utils/test_unbatchify.py)

</details>



This page documents DSPy's sophisticated caching architecture, including the request caching system, memory and disk-based persistence, disk serialization safeguards, cache key computation, and the `rollout_id` mechanism for experimental control. Caching is a core performance feature in DSPy that minimizes API costs and reduces latency by reusing previous language model and embedding responses.

---

## Caching Architecture Overview

DSPy implements a tiered caching strategy that sits between the high-level `dspy.Module` and the low-level LM providers. The system is designed to be transparent to the user while providing deep hooks for customization and performance tuning.

### The Two-Tier Cache System
The `Cache` class provides two levels of storage:
1. **In-Memory Cache**: Implemented using `cachetools.LRUCache`. It offers $O(1)$ access for frequently used data within a single process lifetime [dspy/clients/cache.py:43-46](), [dspy/clients/cache.py:67-74]().
2. **On-Disk Cache**: Powered by `diskcache.FanoutCache`. This provides persistent storage across process restarts and can be shared across multiple runs [dspy/clients/cache.py:45-46](), [dspy/clients/cache.py:77-94]().

**Data Flow: Request to Cache Lookup**

```mermaid
graph TD
    subgraph "ExecutionLayer"
        Module["dspy.Module"]
        LMCall["LM.__call__"]
        EmbedCall["Embedder.__call__"]
    end

    subgraph "CachingLayer"
        CacheObj["Cache"]
        KeyGen["Cache.cache_key"]
        MemCache["LRUCache"]
        DiskCache["FanoutCache"]
    end

    subgraph "Infrastructure"
        LiteLLM["litellm.completion"]
        Provider["ModelProviderAPI"]
    end

    Module --> LMCall
    Module --> EmbedCall
    LMCall --> CacheObj
    EmbedCall --> CacheObj
    CacheObj --> KeyGen
    KeyGen --> MemCache
    MemCache -- "Miss" --> DiskCache
    DiskCache -- "Miss" --> LiteLLM
    LiteLLM --> Provider
    Provider --> LiteLLM
    LiteLLM -- "Store" --> CacheObj
    MemCache -- "Hit" --> LMCall
    DiskCache -- "Hit" --> MemCache
```
Sources: [dspy/clients/cache.py:40-96](), [dspy/clients/lm.py:155-165](), [dspy/clients/embedding.py:136-144](), [docs/docs/tutorials/cache/index.md:7-13]()

---

## Cache Key Computation

The uniqueness of a cache entry is determined by its cache key. DSPy computes this key by hashing the request parameters, ensuring that identical semantic requests retrieve the same result.

### Computation Logic
The `Cache.cache_key` method performs the following steps:
1. **Filtering**: Removes sensitive or transient arguments to ensure the key only depends on model logic and parameters [dspy/clients/cache.py:111-112]().
2. **Transformation**: The `_transform_value` function converts complex types (Pydantic models, callables, source code) into JSON-serializable structures [dspy/clients/cache.py:17-30]().
3. **Hashing**: Uses `orjson` to dump parameters with `OPT_SORT_KEYS` enabled and computes a `sha256` hex digest [dspy/clients/cache.py:113]().

**Entity Mapping: Natural Language to Code Space**

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Key Generator** | `Cache.cache_key()` | [dspy/clients/cache.py:104-113]() |
| **Ignored Args** | `ignored_args_for_cache_key` | [dspy/clients/cache.py:111-112]() |
| **Hashing Engine** | `sha256` / `orjson` | [dspy/clients/cache.py:7-11]() |
| **Type Transformer** | `_transform_value()` | [dspy/clients/cache.py:17-30]() |

Sources: [dspy/clients/cache.py:17-113](), [dspy/clients/lm.py:155-165]()

---

## Cache Control with Rollout ID

The `rollout_id` is an optional integer parameter used to differentiate cache entries for otherwise identical requests. It is primarily used for experiments where the same prompt might need to generate different samples (e.g., during optimization or bootstrapping).

### Rollout ID Mechanics
- **Cache Isolation**: When a `rollout_id` is provided in `kwargs`, it is included in the dictionary passed to `cache_key`, effectively creating a unique namespace for that specific rollout [dspy/clients/cache.py:104-113]().
- **Stripping**: Before the request is sent to the provider via `litellm`, the `rollout_id` is stripped from parameters passed to the underlying completion function.
- **Temperature Constraint**: `rollout_id` typically affects caching when `temperature > 0`. If `temperature=0`, model output is deterministic, rendering rollout isolation redundant.

**Sequence: Rollout ID Cache Isolation**

```mermaid
sequenceDiagram
    participant User as "LM(model='gpt-4', rollout_id=1)"
    participant Cache as "Cache"
    participant Provider as "LiteLLM"

    User->>Cache: get(request + rollout_id=1)
    Cache-->>User: Cache Miss
    User->>Provider: forward(request) [rollout_id stripped]
    Provider-->>User: ResponseA
    User->>Cache: put(request + rollout_id=1, ResponseA)

    Note over User,Provider: Subsequent call with rollout_id=2
    User->>Cache: get(request + rollout_id=2)
    Cache-->>User: Cache Miss (Key differs)
    User->>Provider: forward(request)
    Provider-->>User: ResponseB
```
Sources: [dspy/clients/cache.py:104-168](), [tests/clients/test_cache.py:118-166]()

---

## Security & Restricted Deserialization

By default, DSPy's on-disk cache uses Python's `pickle`. To mitigate security risks associated with arbitrary code execution during deserialization, DSPy provides a restricted mode.

### Restricted Pickle Mode
The `restrict_pickle` option in `configure_cache` swaps the standard disk implementation for `_RestrictedDisk` [dspy/clients/cache.py:48](), [dspy/clients/disk_serialization.py:67-78]().
- **Trusted Prefixes**: Automatically allows `openai.types.*` and other verified module namespaces [dspy/clients/disk_serialization.py:23-25]().
- **NumPy Support**: Includes a hardcoded allowlist for `numpy.ndarray` reconstruction helpers like `_frombuffer` and `_reconstruct` [dspy/clients/disk_serialization.py:27-35]().
- **User Allowlist**: Users can register custom types via the `safe_types` argument [dspy/clients/cache.py:49](), [dspy/clients/disk_serialization.py:81-87]().

Sources: [dspy/clients/disk_serialization.py:1-87](), [dspy/clients/cache.py:48-94]()

---

## Global Configuration & Management

DSPy provides global utilities to configure the behavior of the caching system.

### Configuration Function
The `configure_cache` function allows developers to toggle tiers and set limits [dspy/clients/__init__.py:19-50]():
- `enable_disk_cache`: (bool) Whether to enable on-disk storage [dspy/clients/__init__.py:20]().
- `enable_memory_cache`: (bool) Whether to enable in-memory storage [dspy/clients/__init__.py:21]().
- `disk_cache_dir`: The directory to store the on-disk cache [dspy/clients/__init__.py:22]().
- `disk_size_limit_bytes`: The size limit of the on-disk cache [dspy/clients/__init__.py:23]().
- `memory_max_entries`: The maximum number of entries in the in-memory cache [dspy/clients/__init__.py:24]().
- `restrict_pickle`: Whether to restrict pickle deserialization [dspy/clients/__init__.py:25]().
- `safe_types`: Additional allowed types for restricted deserialization [dspy/clients/__init__.py:26]().

Sources: [dspy/clients/__init__.py:19-51]()

---

## Performance Metrics & Tracking

When a cache hit occurs, DSPy modifies the response metadata to assist in performance monitoring and cost accounting.

### Cache Hit Indicators
- **Execution Time**: Cached calls return significantly faster than remote API calls [docs/docs/tutorials/cache/index.md:44-49]().
- **Usage Data**: On a cache hit, the `usage` field in the response is cleared (set to `{}`), and `cache_hit` is stamped onto the response instance [dspy/clients/cache.py:151-160]().
- **Cost Tracking**: Usage trackers do not increment costs for responses where `cache_hit` is `True`.

Sources: [dspy/clients/cache.py:151-160](), [docs/docs/tutorials/cache/index.md:15-50]()

---

# Page: Parallel & Async Execution

# Parallel & Async Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/docs/tutorials/async/index.md](docs/docs/tutorials/async/index.md)
- [docs/docs/tutorials/yahoo_finance_react/index.md](docs/docs/tutorials/yahoo_finance_react/index.md)
- [dspy/dsp/utils/settings.py](dspy/dsp/utils/settings.py)
- [dspy/predict/parallel.py](dspy/predict/parallel.py)
- [dspy/utils/asyncify.py](dspy/utils/asyncify.py)
- [dspy/utils/parallelizer.py](dspy/utils/parallelizer.py)
- [dspy/utils/usage_tracker.py](dspy/utils/usage_tracker.py)
- [tests/predict/test_parallel.py](tests/predict/test_parallel.py)
- [tests/typing/asyncify.py](tests/typing/asyncify.py)
- [tests/utils/test_parallelizer.py](tests/utils/test_parallelizer.py)
- [tests/utils/test_settings.py](tests/utils/test_settings.py)
- [tests/utils/test_usage_tracker.py](tests/utils/test_usage_tracker.py)

</details>



## Purpose & Scope
This page documents DSPy's parallel and asynchronous execution subsystems. It covers how DSPy modules manage concurrency across threads and asynchronous event loops, thread-safe configuration and context propagation via `Settings` [dspy/dsp/utils/settings.py:55](), multi-threaded execution using `Parallel` [dspy/predict/parallel.py:9]() and `ParallelExecutor` [dspy/utils/parallelizer.py:35](), and asynchronous bridging via `asyncify` [dspy/utils/asyncify.py:38]().

---

## 1. Context Isolation & Configuration Management

DSPy relies on a singleton configuration mechanism combined with thread-local and task-local variables to ensure that concurrent executions (whether in threads or async loops) do not overwrite each other's settings (such as the active language model `lm`, adapters, or tracers).

### The `Settings` Class and Context Propagation
The `Settings` class delegates attribute lookups to thread-local overrides stored in `thread_local_overrides` (backed by `contextvars.ContextVar`) or falls back to `main_thread_config` [dspy/dsp/utils/settings.py:50-89]().

- **Thread-Local Overrides**: When spawning worker threads or async tasks, DSPy injects a copy of parent overrides so that modifications made inside a parallel task remain isolated [dspy/dsp/utils/settings.py:61-68]().
- **Usage Tracker Deep Copying**: `ParallelExecutor` explicitly performs a `copy.deepcopy()` on the `usage_tracker` when setting up worker thread overrides, ensuring distinct token accumulation per thread [dspy/utils/parallelizer.py:152-154]().

**Diagram: Natural-to-Code Mapping: Context and Settings Entities**
```mermaid
graph TD
    UserCode["User Code Execution"] -->|dspy.configure| MainCfg[dspy.dsp.utils.settings.main_thread_config]
    MainCfg --> Singleton[dspy.dsp.utils.settings.Settings]
    Singleton --> ContextVar[dspy.dsp.utils.settings.thread_local_overrides]
    ContextVar -->|ParallelExecutor copy| WorkerThread["dspy.utils.parallelizer.ParallelExecutor Worker"]
    ContextVar -->|asyncify copy| AsyncWorker["dspy.utils.asyncify.async_program Coroutine"]
```
Sources: [dspy/dsp/utils/settings.py:43-89](), [dspy/utils/parallelizer.py:150-155](), [dspy/utils/asyncify.py:53-67]()

---

## 2. Parallel Execution: `Parallel` & `ParallelExecutor`

For CPU-bound or I/O-bound synchronous workloads over collections of examples, DSPy provides `dspy.Parallel` [dspy/predict/parallel.py:9]() and the underlying low-level `ParallelExecutor` [dspy/utils/parallelizer.py:35]().

### `ParallelExecutor` Implementation
`ParallelExecutor` manages thread pools (`ThreadPoolExecutor`), error counting, cancellation events, and straggler timeouts [dspy/utils/parallelizer.py:35-57]().

- **Sequential Fallback**: If `num_threads == 1`, execution runs sequentially on the main thread via `_execute_sequential` [dspy/utils/parallelizer.py:73-74](), [dspy/utils/parallelizer.py:96-127]().
- **Error Limits**: Tracks exceptions across workers using `max_errors`. If errors exceed the threshold, `cancel_jobs` is triggered, halting further submissions [dspy/utils/parallelizer.py:84-87]().
- **Straggler Limits & Timeouts**: Configurable `timeout` and `straggler_limit` safeguard against hanging API calls [dspy/utils/parallelizer.py:43-56]().

```python
import dspy
from dspy import Parallel

lm = dspy.LM("openai/gpt-4o-mini")
dspy.configure(lm=lm)

examples = [
    {"question": "What is the capital of Spain?"},
    {"question": "What is 3 * 4?"},
]

module = dspy.Predict("question->answer")
exec_pairs = [(module, example) for example in examples]
parallel = Parallel(num_threads=2)
results = parallel(exec_pairs)
```

**Diagram: Parallel Execution Lifecycle**
```mermaid
sequenceDiagram
    participant Caller as "dspy.Parallel"
    participant Engine as "dspy.utils.parallelizer.ParallelExecutor"
    participant Worker as "ThreadPool Worker"
    participant Mod as "dspy.Module"

    Caller->>Engine: execute(process_pair, exec_pairs)
    Engine->>Worker: submit(worker, parent_overrides, index, item)
    Note over Worker: Restores thread_local_overrides
    Worker->>Mod: module(**example.inputs())
    Mod-->>Worker: Prediction output
    Worker-->>Engine: (index, result or exception)
    Engine-->>Caller: list[R | None]
```
Sources: [dspy/predict/parallel.py:77-124](), [dspy/utils/parallelizer.py:35-161]()

---

## 3. Asynchronous Execution: `aforward` / `acall` & `asyncify`

DSPy modules natively support asynchronous execution via the `aforward` method and its public wrapper `acall`. 

### `asyncify` Utility
The `asyncify` decorator/wrapper wraps synchronous DSPy programs to make them awaitable within async event loops [dspy/utils/asyncify.py:38-72]().

- **AnyIO Integration**: Uses `anyio.to_thread.run_sync` to execute synchronous callables inside worker threads without blocking the event loop [dspy/utils/asyncify.py:70]().
- **Capacity Limiter**: Restricts concurrency using an `anyio.CapacityLimiter` governed by `dspy.settings.async_max_workers` [dspy/utils/asyncify.py:19-35]().
- **Context Inheritance**: Captures `thread_local_overrides` at call time and binds them inside the worker thread [dspy/utils/asyncify.py:53-68]().

**Diagram: Natural-to-Code Mapping: Asyncify and Concurrency Control**
```mermaid
graph TD
    AsyncFn["User Async Function"] -->|awaits| AsyncProg["dspy.utils.asyncify.async_program"]
    AsyncProg -->|fetches limiter| GetLimiter["dspy.utils.asyncify.get_limiter"]
    GetLimiter --> CapLimiter["anyio.CapacityLimiter (async_max_workers)"]
    AsyncProg -->|runs sync fn via thread| RunSync["anyio.to_thread.run_sync"]
    RunSync --> Program["Callable Program P"]
```
Sources: [dspy/utils/asyncify.py:19-72]()

---

## 4. Parallel Evaluation & Batch Workflows

Batch evaluation in DSPy leverages `Parallel` and `ParallelExecutor` to evaluate programs over validation datasets concurrently. 

- **Data Unpacking**: `Parallel.forward` handles `Example` instances, dictionaries, tuples, and nested parallel lists, unpacking inputs via `.inputs()` when appropriate [dspy/predict/parallel.py:93-107]().
- **Result Aggregation**: Failed examples and exceptions are collected in `self.failed_examples` and `self.exceptions` when `return_failed_examples=True` [dspy/predict/parallel.py:114-124]().

Sources: [dspy/predict/parallel.py:77-125](), [dspy/utils/parallelizer.py:64-75]()

---

# Page: Streaming Output

# Streaming Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/streaming/index.md](docs/docs/tutorials/streaming/index.md)
- [dspy/clients/engines/lifecycle.py](dspy/clients/engines/lifecycle.py)
- [dspy/streaming/messages.py](dspy/streaming/messages.py)
- [dspy/streaming/streamify.py](dspy/streaming/streamify.py)
- [dspy/streaming/streaming_listener.py](dspy/streaming/streaming_listener.py)
- [tests/streaming/test_streaming.py](tests/streaming/test_streaming.py)

</details>



This page documents how DSPy enables streaming of LM responses token-by-token as they are generated, covering the internal machinery in the LM client, the `streamify` utility, and the `StreamListener` system for structured output streaming. Streaming in DSPy supports both **Output Token Streaming** (yielding partial field values) and **Intermediate Status Streaming** (providing updates on program execution state).

---

## Overview

By default, DSPy collects the complete LM response before handing it to the adapter for parsing. Streaming mode changes this: the LM response is forwarded chunk-by-chunk through an in-process channel as it arrives. DSPy supports two levels of streaming:

1.  **Low-level LM Streaming**: Forwarding raw chunks from the model provider.
2.  **High-level Module Streaming**: Using `streamify` and `StreamListener` to yield structured `StreamResponse` objects for specific signature fields and `StatusMessage` objects for execution progress.

Streaming is activated by wrapping a program with `dspy.streamify`, which configures `dspy.settings.send_stream` and attaches necessary callbacks [dspy/streaming/streamify.py:52-179]().

Sources: [dspy/streaming/streamify.py:52-179](), [docs/docs/tutorials/streaming/index.md:3-8]()

---

## Internal Architecture & Data Flow

**Diagram: Streaming Data Flow Through Code Entities**

```mermaid
sequenceDiagram
    participant C as "Caller (streamify)"
    participant S as "dspy.settings.send_stream"
    participant SL as "StreamListener"
    participant LM as "LM.forward / LM.aforward"
    participant F as "_get_stream_completion_fn"
    participant L as "litellm.acompletion(stream=True)"
    participant R as "MemoryObjectReceiveStream"

    C->>S: "set send_stream = MemoryObjectSendStream"
    C->>LM: "call module (forward/aforward)"
    LM->>F: "_get_stream_completion_fn(request, cache_kwargs)"
    F->>S: "read dspy.settings.send_stream"
    F-->>LM: "return stream_completion fn"
    LM->>L: "acompletion(stream=True, **request)"
    loop "for each chunk"
        L-->>LM: "chunk"
        LM->>LM: "chunk.predict_id = id(caller_predict)"
        LM->>S: "await stream.send(chunk)"
        S->>SL: "receive(chunk)"
        alt "Field Match Found"
            SL->>S: "send(StreamResponse)"
        end
        S-->>R: "chunk available"
        R-->>C: "yield StreamResponse / StatusMessage"
    end
```

Sources: [dspy/streaming/streamify.py:52-179](), [dspy/streaming/streaming_listener.py:118-154](), [dspy/streaming/messages.py:39-63]()

---

## Key Components

### `streamify`
Defined at [dspy/streaming/streamify.py:52]().

`streamify` wraps a DSPy module to enable incremental outputs. It sets up an `anyio` memory channel and configures `dspy.settings` with the `send_stream` and `StatusStreamingCallback` [dspy/streaming/streamify.py:52-179](). It can wrap both sync and async programs, utilizing `asyncify` for sync modules [dspy/streaming/streamify.py:77-80]().

**Arguments:**
* `program`: The `dspy.Module` to wrap [dspy/streaming/streamify.py:53]().
* `status_message_provider`: Optional custom provider for execution updates [dspy/streaming/streamify.py:54]().
* `stream_listeners`: List of `StreamListener` instances to target specific fields [dspy/streaming/streamify.py:55]().
* `include_final_prediction_in_output_stream`: If `True`, yields the final `Prediction` object at the end of the stream [dspy/streaming/streamify.py:56]().
* `is_async_program`: Whether the program is async [dspy/streaming/streamify.py:57]().
* `async_streaming`: Whether to return an async generator or sync generator [dspy/streaming/streamify.py:58]().

Sources: [dspy/streaming/streamify.py:52-80]()

### `StreamListener`
Defined at [dspy/streaming/streaming_listener.py:28]().

A listener captures streaming output for a field in a signature. It uses regex-based identifiers tailored to the active adapter (`ChatAdapter`, `JSONAdapter`, or `XMLAdapter`) to detect when a field starts and ends in the raw token stream [dspy/streaming/streaming_listener.py:57-80]().

| Adapter | Start Identifier | End Identifier Pattern |
|---|---|---|
| `ChatAdapter` | `[[ ## field_name ## ]]` | `\[\[ ## (\w+) ## \]\]` |
| `JSONAdapter` | `"field_name":` | `\w*\"(,\|\s*})` |
| `XMLAdapter` | `<field_name>` | `</field_name>` |

Sources: [dspy/streaming/streaming_listener.py:28-80]()

### `StatusStreamingCallback` and `StatusMessageProvider`
Defined at [dspy/streaming/messages.py:65]() and [dspy/streaming/messages.py:110]().

`StatusStreamingCallback` hooks into the DSPy callback system (`on_module_start`, `on_tool_start`, `on_lm_start`, etc.) to send `StatusMessage` objects to the active stream [dspy/streaming/messages.py:110-196](). It relies on `StatusMessageProvider` to construct human-readable descriptions of the execution steps [dspy/streaming/messages.py:65-108]().

Sources: [dspy/streaming/messages.py:65-196]()

---

## Structured Output Streaming and Parsing

**Diagram: Structured Field Extraction via StreamListener**

```mermaid
graph TD
    Chunk["EngineChunk"] --> Match["StreamListener.receive(chunk)"]
    Match -->|"Match Start Identifier"| Buffer["StreamListener.field_start_queue"]
    Buffer --> EndMatch{"StreamListener._could_form_end_identifier"}
    EndMatch -->|"Could Form End"| BufferMore["Accumulate Chunks"]
    EndMatch -->|"Confirmed End"| Yield["Yield StreamResponse"]
    Yield --> Final["Final Prediction Yielded"]

    subgraph "Code Entity Space"
        Match
        Buffer
        EndMatch
        Yield
    end
```

Sources: [dspy/streaming/streaming_listener.py:118-154](), [dspy/streaming/streaming_listener.py:101-128]()

---

## Settings and Configuration

Streaming relies on global settings to propagate the stream channel across nested module calls.

| Setting | Type | Purpose |
|---|---|---|
| `dspy.settings.send_stream` | `MemoryObjectSendStream` | The channel where chunks and status messages are published [dspy/streaming/messages.py:120](). |
| `dspy.settings.callbacks` | `list` | Includes `StatusStreamingCallback` to track execution [dspy/streaming/messages.py:110-112](). |

### Caching Behavior
If a result is found in the cache, the individual token stream is bypassed. The system immediately yields the final `dspy.Prediction` to the stream [tests/streaming/test_streaming.py:43-50]().

Sources: [dspy/streaming/messages.py:110-120](), [tests/streaming/test_streaming.py:43-50]()

---

## Usage Example

```python
import asyncio
import dspy
from dspy.streaming import StreamListener

dspy.configure(lm=dspy.LM("openai/gpt-4o-mini"))

predict = dspy.Predict("question -> answer")
listeners = [StreamListener(signature_field_name="answer")]
stream_predict = dspy.streamify(predict, stream_listeners=listeners)

async def run():
    async for chunk in stream_predict(question="What is DSPy?"):
        if isinstance(chunk, dspy.streaming.StreamResponse):
            print(f"Token: {chunk.chunk}")
        elif isinstance(chunk, dspy.Prediction):
            print(f"Final: {chunk.answer}")

asyncio.run(run())
```

Sources: [dspy/streaming/streamify.py:52-109](), [docs/docs/tutorials/streaming/index.md:27-48]()

---

# Page: State Management & Serialization

# State Management & Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/saving/index.md](docs/docs/tutorials/saving/index.md)
- [dspy/primitives/base_module.py](dspy/primitives/base_module.py)
- [dspy/primitives/module.py](dspy/primitives/module.py)
- [dspy/utils/saving.py](dspy/utils/saving.py)
- [tests/primitives/test_base_module.py](tests/primitives/test_base_module.py)
- [tests/primitives/test_module.py](tests/primitives/test_module.py)
- [tests/typing/saving.py](tests/typing/saving.py)
- [tests/utils/test_saving.py](tests/utils/test_saving.py)

</details>



This document covers DSPy's state management and serialization system, which enables saving and loading optimized programs, preserving demonstration examples, and deploying trained models. This system is essential for persisting the results of optimization workflows and sharing DSPy programs across environments.

## Overview & Scope

DSPy provides state management capabilities at three levels of granularity:
1. **Module State** (`Predict`, `ChainOfThought`, etc.) — Includes demonstrations, traces, signature configuration, and LM settings `[dspy/primitives/base_module.py:157-171]()`.
2. **Signature State** — Instructions and field metadata (prefixes, descriptions) `[dspy/predict/predict.py:88]()`.
3. **Program Infrastructure** — Whole-program serialization via `cloudpickle` and dependency tracking `[dspy/utils/saving.py:17-65]()`.

Each component implements `dump_state()` and `load_state()` methods for state-only persistence, alongside whole-program serialization methods `save()` and `dspy.load()` `[dspy/primitives/base_module.py:157-178]`, `[dspy/utils/saving.py:29-65]()`.

Sources: `[dspy/primitives/base_module.py:157-178]`, `[dspy/utils/saving.py:29-65]()`

## State Management Architecture

The following diagram illustrates the flow of data during serialization and the bridge between natural language entities (instructions, descriptions) and code execution structures (`BaseModule`, `Predict`, `Signature`).

### State Persistence Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        Instructions["Instructions String<br/>(signature.instructions)"]
        FieldDesc["Field Descriptions<br/>(InputField/OutputField)"]
    end

    subgraph "Code Entity Space"
        Predict["Predict Module<br/>(dspy.predict.predict.Predict)"]
        Signature["Signature Object<br/>(dspy.signatures.signature.Signature)"]
        BaseMod["BaseModule<br/>(dspy.primitives.base_module.BaseModule)"]
    end
    
    subgraph "Core Serialization Logic"
        DumpState["dump_state()<br/>(BaseModule.dump_state)"]
        LoadState["load_state()<br/>(BaseModule.load_state)"]
        CloudSerialize["cloudpickle.dump()<br/>(BaseModule.save)"]
    end
    
    subgraph "Persistence Artifacts"
        Save["Module.save()"]
        Load["dspy.load() / Module.load()"]
        JSON[".json State File"]
        PKL[".pkl State File"]
        Dir["Program Directory<br/>(metadata.json + program.pkl)"]
    end
    
    Predict --> DumpState
    Signature --> DumpState
    BaseMod --> DumpState
    
    DumpState --> Save
    Save --> JSON
    Save --> PKL
    Save --> Dir
    
    Dir --> Load
    JSON --> Load
    PKL --> Load
    Load --> LoadState
    LoadState --> BaseMod
    
    Instructions -.-> Signature
    FieldDesc -.-> Signature
```
Sources: `[dspy/primitives/base_module.py:157-178]`, `[dspy/utils/saving.py:29-65]()`

## Module State Management (`dump_state` & `load_state`)

The base `BaseModule` class implements recursive state extraction and restoration via `dump_state` and `load_state` `[dspy/primitives/base_module.py:157-171]()`.

### Implementation Details

- **`dump_state(json_mode=True)`**: Iterates through all named parameters (`named_parameters()`) of a module and calls `dump_state` on each parameter, producing a nested dictionary mapping parameter names to their serialized values `[dspy/primitives/base_module.py:157-158]()`.
- **`load_state(state, *, allow_unsafe_lm_state=False)`**: Performs a trial run on a deep copy (`self.deepcopy()`) to validate the state structure before modifying the live module instance. It recursively traverses sub-modules and parameters, invoking `load_state` on each `[dspy/primitives/base_module.py:160-171]()`.

```python
# From dspy/primitives/base_module.py:157-171
    def dump_state(self, json_mode=True):
        return {name: param.dump_state(json_mode=json_mode) for name, param in self.named_parameters()}

    def load_state(self, state, *, allow_unsafe_lm_state=False):
        from dspy import Module

        def _apply(module):
            for name, param in module.named_parameters():
                if isinstance(param, Module):
                    param.load_state(state[name], allow_unsafe_lm_state=allow_unsafe_lm_state)
                else:
                    param.load_state(state[name])

        _apply(self.deepcopy())  # trial run raises before self is touched
        _apply(self)
```

Sources: `[dspy/primitives/base_module.py:157-171]()`

## Whole Program Saving & Pickling by Value

When state-only saving is insufficient (e.g., custom module logic or compiled python state needs preservation), DSPy supports whole-program saving via `cloudpickle` by setting `save_program=True` `[docs/docs/tutorials/saving/index.md:77-88]`, `[dspy/utils/saving.py:29-65]()`.

### Program Serialization Mechanics
- **Directory Bundle**: Saving with `save_program=True` requires a directory path. DSPy writes two files into this directory:
  1. `program.pkl`: The serialized Python object produced by `cloudpickle.dump` `[dspy/utils/saving.py:64-65]()`.
  2. `metadata.json`: Environment provenance containing dependency versions (`python`, `dspy`, `cloudpickle`) generated by `get_dependency_versions()` `[dspy/utils/saving.py:17-26]`, `[dspy/utils/saving.py:50-51]()`.

### Pickling by Value (`modules_to_serialize`)
When serializing custom modules that might not be imported in the target loading environment, users can pass `modules_to_serialize` to `save()` `[docs/docs/tutorials/saving/index.md:108-119]()`. This leverages `cloudpickle.register_pickle_by_value` under the hood to bundle module bytecode directly into the serialization payload `[docs/docs/tutorials/saving/index.md:117-119]()`.

### Component to Code Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        TaskPrompt["Task Definitions & Demos"]
    end

    subgraph "Code Entity Space"
        UserModule["dspy.Module subclass<br/>(e.g., ChainOfThought)"]
        CloudpickleEngine["cloudpickle<br/>(dspy.utils.saving.load)"]
        MetadataTracker["Environment Snapshot<br/>(dspy.utils.saving.get_dependency_versions)"]
    end

    subgraph "Execution & Persistence"
        SaveCall["Module.save(path, save_program=True)"]
        LoadCall["dspy.load(path, allow_pickle=True)"]
    end

    TaskPrompt -.-> UserModule
    UserModule --> SaveCall
    SaveCall --> CloudpickleEngine
    SaveCall --> MetadataTracker
    
    LoadCall --> CloudpickleEngine
    CloudpickleEngine --> UserModule
    MetadataTracker --> LoadCall
```
Sources: `[docs/docs/tutorials/saving/index.md:77-139]`, `[dspy/utils/saving.py:17-65]()`

## Security Considerations

Serialization and deserialization introduce critical security boundaries, especially when handling binary pickle formats and remote language model configurations.

### Pickle and CloudPickle Execution Risks
Loading `.pkl` files or whole-program directories executes arbitrary Python bytecode embedded within the payload. DSPy strictly enforces explicit permission checks:
- `dspy.load()` requires `allow_pickle=True` `[dspy/utils/saving.py:41-44]()`.
- Loading `.pkl` state files directly via `Module.load()` also mandates `allow_pickle=True` `[tests/utils/test_saving.py:150-163]()`.
- JSON-based state loading does not require pickle permission and is recommended for standard weights-only persistence `[docs/docs/tutorials/saving/index.md:8-15]`, `[tests/utils/test_saving.py:166-175]()`.

### Unsafe LM State Keys
When restoring language model configurations from serialized dictionaries, DSPy filters potentially sensitive or redirecting keys (such as `api_base`, `base_url`, and `model_list`) unless `allow_unsafe_lm_state=True` is explicitly passed `[dspy/primitives/base_module.py:160-166]()`.

Sources: `[dspy/utils/saving.py:41-44]`, `[dspy/primitives/base_module.py:160-166]`, `[tests/utils/test_saving.py:150-175]()`

## Comparison of Persistence Methods

| Feature | State-Only (`.json`) | State-Only (`.pkl`) | Whole Program (`save_program=True`) |
| :--- | :--- | :--- | :--- |
| **Storage Target** | Single JSON File | Single Pickle File | Directory (`program.pkl` + `metadata.json`) |
| **Architecture Restoration** | Manual (must recreate instance) | Manual (must recreate instance) | Automatic via `cloudpickle` |
| **Human Readability** | High (Plain text) | Low (Binary) | Low (Binary) |
| **Security Risk** | Safe | High (`allow_pickle=True` required) | High (`allow_pickle=True` required) |
| **Use Case** | Production deployments & weights sharing | Serializing non-JSON types (e.g., `datetime.date`) | Research sharing, custom modules, complete pipeline export |

Sources: `[docs/docs/tutorials/saving/index.md:8-106]`, `[dspy/primitives/base_module.py:157-178]`, `[dspy/utils/saving.py:29-65]()`

---

# Page: Assertions & Output Validation

# Assertions & Output Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dspy/predict/__init__.py](dspy/predict/__init__.py)
- [dspy/predict/chain_of_thought.py](dspy/predict/chain_of_thought.py)
- [dspy/predict/predict.py](dspy/predict/predict.py)
- [dspy/predict/retry.py](dspy/predict/retry.py)
- [dspy/utils/exceptions.py](dspy/utils/exceptions.py)
- [tests/adapters/test_reasoning.py](tests/adapters/test_reasoning.py)
- [tests/predict/test_chain_of_thought.py](tests/predict/test_chain_of_thought.py)
- [tests/predict/test_predict.py](tests/predict/test_predict.py)
- [tests/utils/test_exceptions.py](tests/utils/test_exceptions.py)

</details>



This page documents DSPy's mechanisms for validating language model (LM) outputs, enforcing structural and semantic constraints, and recovering from runtime errors through retry logic and exception hierarchies.

---

## Purpose and Scope

Output validation in DSPy spans multiple abstraction layers, ensuring that data moving between the text generation space of language models and the strongly typed execution space of Python applications remains valid. This page covers structural type enforcement via `Signature` and `Adapter` objects [dspy/signatures/signature.py:18-18](), procedural error recovery via `dspy.Retry` [dspy/predict/retry.py:8-50](), and granular error categorization via the `dspy.utils.exceptions` module [dspy/utils/exceptions.py:9-196]().

Sources: [dspy/signatures/signature.py:18-18](), [dspy/predict/retry.py:8-50](), [dspy/utils/exceptions.py:9-196]()

---

## Architecture Overview

Validation in DSPy is organized into three distinct operational layers:

| Layer | Component | Role | Code Reference |
|---|---|---|---|
| **Structural Validation** | `Adapter` & `Pydantic` | Enforces JSON schemas, type hints, and field parsers during parsing. | [dspy/predict/predict.py:10-12]() |
| **Procedural Validation** | `dspy.Retry` | Dynamically augments signatures with past outputs and feedback loops. | [dspy/predict/retry.py:8-50]() |
| **Error Recovery** | `dspy.utils.exceptions` | Categorizes exceptions into retryable transport errors vs. fatal client errors. | [dspy/utils/exceptions.py:9-196]() |

Sources: [dspy/predict/predict.py:10-12](), [dspy/predict/retry.py:8-50](), [dspy/utils/exceptions.py:9-196]()

---

## Structural Validation: Signatures & Types

DSPy relies on `Signature` definitions [dspy/predict/predict.py:18-18]() coupled with adapters (such as `ChatAdapter`, `JSONAdapter`, or `XMLAdapter`) [tests/predict/test_predict.py:57-57]() to parse raw LM responses into structured `Prediction` objects [dspy/predict/predict.py:17-17](). If parsing fails, adapters raise structured errors like `AdapterParseError` [tests/utils/test_exceptions.py:3-3]().

### Diagram: Signature-Level Validation Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "Natural Language Space"
        Raw["RawTextResponse"]
    end

    subgraph "Code Entity Space"
        Adapter["dspy.adapters.base.Adapter"]
        Sig["dspy.signatures.signature.Signature"]
        Pydantic["pydantic.BaseModel"]
        Pred["dspy.primitives.prediction.Prediction"]
        Err["dspy.utils.exceptions.AdapterParseError"]

        Raw --> Adapter
        Adapter -->|"validates against"| Sig
        Sig -->|"enforces types"| Pydantic
        Adapter -->|"success"| Pred
        Adapter -->|"failure"| Err
    end
```
Sources: [dspy/signatures/signature.py:18-18](), [dspy/predict/predict.py:17-17](), [tests/utils/test_exceptions.py:3-3]()

---

## Procedural Validation: The Retry Mechanism

The `dspy.Retry` module manages self-correction by capturing validation failures and injecting historical failure contexts back into the prompt flow [dspy/predict/retry.py:8-50]().

### Signature Augmentation
When active, `dspy.Retry` dynamically constructs a `new_signature` that introduces:
1. **Original Fields**: The baseline input/output fields of the task [dspy/predict/retry.py:10-13]().
2. **Past Output Fields**: `past_{key}` input fields representing previously failed outputs [dspy/predict/retry.py:17-24]().
3. **Feedback Field**: A `feedback` field supplying instructions or error descriptions for corrective guidance [dspy/predict/retry.py:26-30]().

### Diagram: Retry Backtracking Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["AugmentedPromptWithPastOutputs"]
    end

    subgraph "Code Entity Space"
        RetryMod["dspy.predict.retry.Retry"]
        Wrapped["dspy.Module"]
        Check{"ConstraintCheck"}
        Feedback["FeedbackGenerator"]

        RetryMod -->|"executes"| Wrapped
        Wrapped --> Check
        Check -->|"Fail"| Feedback
        Feedback -->|"past_outputs + feedback"| Prompt
        Prompt --> RetryMod
    end
```
Sources: [dspy/predict/retry.py:8-50]()

---

## Error Recovery and Exception Handling

DSPy provides a structured exception hierarchy rooted in `DSPyError` [dspy/utils/exceptions.py:9-48]() to differentiate between recoverable infrastructure issues and unrecoverable client errors.

### Exception Hierarchy & Classification
* **`DSPyError`**: Base class containing structured metadata (`model`, `provider`, `status`, `request_id`, `retry_after`) [dspy/utils/exceptions.py:9-48]().
* **`LMError`**: Base class for all language model boundary errors [dspy/utils/exceptions.py:50-60]().
* **Retryable Errors**: Transport and server-side issues such as `LMTransportError` [dspy/utils/exceptions.py:63-70](), `LMRateLimitError`, `LMTimeoutError`, and `LMServerError`.
* **Fatal Errors**: Client-side misconfigurations or authentication failures such as `LMAuthError` [dspy/utils/exceptions.py:190-194]() and `LMInvalidRequestError`.
* **Specialized Errors**: `ContextWindowExceededError` [tests/utils/test_exceptions.py:4-4]() and `AdapterParseError` [tests/utils/test_exceptions.py:3-3]().

Sources: [dspy/utils/exceptions.py:9-196](), [tests/utils/test_exceptions.py:1-174]()

---

## Summary of Validation Patterns

| Validation Pattern | Primary Class / Utility | Operational Scope |
|---|---|---|
| **Structural Parsing** | `dspy.adapters.base.Adapter` | Validates raw strings against Pydantic models and field annotations. |
| **Error Categorization** | `dspy.utils.exceptions.LMError` | Distinguishes retryable network faults from fatal auth/request errors. |
| **Backtracking & Self-Correction** | `dspy.Retry` | Re-prompts the model using `past_outputs` and `feedback`. |
| **Trace Trapping** | `dspy.utils.exceptions.AdapterParseError` | Captures adapter parsing failures with expected vs. actual fields. |

Sources: [dspy/predict/retry.py:8-50](), [dspy/utils/exceptions.py:9-196](), [tests/utils/test_exceptions.py:77-136]()

---

# Page: Code Execution & Sandboxing

# Code Execution & Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/tools/InterpreterPool.md](docs/docs/api/tools/InterpreterPool.md)
- [docs/docs/api/tools/LocalInterpreter.md](docs/docs/api/tools/LocalInterpreter.md)
- [docs/docs/api/tools/PythonInterpreter.md](docs/docs/api/tools/PythonInterpreter.md)
- [docs/docs/api/tools/index.md](docs/docs/api/tools/index.md)
- [dspy/primitives/__init__.py](dspy/primitives/__init__.py)
- [dspy/primitives/interpreter_pool.py](dspy/primitives/interpreter_pool.py)
- [dspy/primitives/local_interpreter.py](dspy/primitives/local_interpreter.py)
- [dspy/primitives/python_interpreter.py](dspy/primitives/python_interpreter.py)
- [dspy/primitives/runner.js](dspy/primitives/runner.js)
- [dspy/primitives/sandbox_bundle.py](dspy/primitives/sandbox_bundle.py)
- [tests/primitives/test_interpreter_pool.py](tests/primitives/test_interpreter_pool.py)
- [tests/primitives/test_local_interpreter.py](tests/primitives/test_local_interpreter.py)
- [tests/primitives/test_python_interpreter.py](tests/primitives/test_python_interpreter.py)
- [tests/primitives/test_release_interpreter_robustness.py](tests/primitives/test_release_interpreter_robustness.py)

</details>



This page provides a high-level overview of DSPy's sandboxed and local Python code execution system. DSPy supports multiple execution backends to safely run LLM-generated code, including WebAssembly (WASM) sandboxes via Deno and Pyodide, persistent local subprocesses, and pre-warmed interpreter pools. 

For deep technical details on the REPL-driven recursive reasoning module, see [RLM: Recursive Language Model](#5.6.1). For tool registration at the DSPy adapter level, see [Tool Integration & Function Calling](3.3).

---

## 1. Core Abstractions & Protocols

DSPy defines a unified execution contract through the `CodeInterpreter` protocol [dspy/primitives/code_interpreter.py:52-148](). Any execution environment implementing this protocol can be used interchangeably by modules like `dspy.Flex`, `dspy.RLM`, and `ProgramOfThought`.

The protocol defines methods for starting the environment (`start()`), executing code within a persistent session (`execute(code, variables)`), shutting down resources (`shutdown()`), and managing host-exposed tools (`tools`). Execution results return either raw string output or a `FinalOutput` wrapper [dspy/primitives/code_interpreter.py:32-49]() when code calls `SUBMIT()`. Errors are categorized into recoverable execution failures (`CodeExecutionError`) and fatal environment or protocol issues (`CodeInterpreterError`) [dspy/primitives/code_interpreter.py:18-30]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    CI["CodeInterpreter\ndspy/primitives/code_interpreter.py"]
    FO["FinalOutput\ndspy/primitives/code_interpreter.py"]
    CEE["CodeExecutionError\ndspy/primitives/code_interpreter.py"]
    CIE["CodeInterpreterError\ndspy/primitives/code_interpreter.py"]
  end

  subgraph "Natural Language Space"
    Protocol["Execution Protocol & Contracts"]
  end

  Protocol --> CI
  Protocol --> FO
  Protocol --> CEE
  Protocol --> CIE
```
Sources: [dspy/primitives/code_interpreter.py:1-180]()

---

## 2. PythonInterpreter & Deno/Pyodide Architecture

`PythonInterpreter` [dspy/primitives/python_interpreter.py:97-596]() is the secure sandboxed execution backend. It launches a Deno subprocess running `runner.js` [dspy/primitives/runner.js:1-550](), hosting a Pyodide WebAssembly environment to isolate user code from the host system.

### Sandbox Bundles & Snapshots
To eliminate the overhead of compiling Pyodide's standard library and packages on every boot, `sandbox_bundle.py` manages pre-built archives [dspy/primitives/sandbox_bundle.py:1-447](). Standard library archives (`stdlib.zip`), dependency bundles (`dspy-<digest>.zip`), and memory snapshots (`.snap`) are cached under `$DSPY_CACHEDIR/sandbox` [dspy/primitives/sandbox_bundle.py:89-126](). Interpreters restore from these snapshots to achieve sub-second startup times.

### JSON-RPC Communication
Host and sandbox communicate over stdin/stdout using JSON-RPC 2.0 messages [dspy/primitives/python_interpreter.py:47-165](). The host dispatches execution requests, file mounts, and tool registrations [dspy/primitives/python_interpreter.py:217-276](), while the sandbox invokes tools or returns results via structured notifications.

```mermaid
graph TB
  subgraph "Code Entity Space"
    PI["PythonInterpreter\ndspy/primitives/python_interpreter.py"]
    SB["sandbox_bundle.py\ndspy/primitives/sandbox_bundle.py"]
    Runner["runner.js\ndspy/primitives/runner.js"]
  end

  subgraph "Natural Language Space"
    Sandbox["Secure WASM Sandbox Execution"]
  end

  Sandbox --> PI
  Sandbox --> SB
  Sandbox --> Runner
```
Sources: [dspy/primitives/python_interpreter.py:1-596](), [dspy/primitives/sandbox_bundle.py:1-447](), [dspy/primitives/runner.js:1-550]()

---

## 3. LocalInterpreter & InterpreterPool

For environments where strict WASM isolation is not required, DSPy provides alternative execution helpers:

- **`LocalInterpreter`**: Runs executed Python code in a persistent local subprocess [dspy/primitives/local_interpreter.py:47-70](). While it isolates memory and stdout from DSPy's main process, it retains the host user's file system, environment variables, credentials, and network authority.
- **`InterpreterPool`**: Maintains a pool of pre-warmed interpreters (`PythonInterpreter` or `LocalInterpreter`) ahead of need [dspy/primitives/interpreter_pool.py:17-38](). It eliminates boot latency by keeping background processes ready and automatically refilling when interpreters are handed out.

```mermaid
graph TD
  subgraph "Code Entity Space"
    LI["LocalInterpreter\ndspy/primitives/local_interpreter.py"]
    IP["InterpreterPool\ndspy/primitives/interpreter_pool.py"]
  end

  subgraph "Natural Language Space"
    Pooling["Process Pooling & Local Execution"]
  end

  Pooling --> LI
  Pooling --> IP
```
Sources: [dspy/primitives/local_interpreter.py:47-70](), [dspy/primitives/interpreter_pool.py:17-38]()

---

## 4. Security Model

The security model of `PythonInterpreter` relies entirely on Deno's explicit permission flags. By default, all system capabilities (filesystem access, environment variables, network, and child subprocesses) are **denied**. 

Permissions can be selectively granted via constructor arguments which map directly to Deno runtime flags [dspy/primitives/python_interpreter.py:122-173]():
- `enable_read_paths`: Maps to `--allow-read`
- `enable_write_paths`: Maps to `--allow-write`
- `enable_env_vars`: Maps to `--allow-env`
- `enable_network_access`: Maps to `--allow-net`

Sources: [dspy/primitives/python_interpreter.py:122-173](), [docs/docs/api/tools/PythonInterpreter.md:1-70]()

---

## 5. Usage in Advanced Modules

Code execution backends power several advanced DSPy modules that rely on programmatic reasoning:
- **`ProgramOfThought`**: Generates and executes Python code to solve computational or multi-step tasks.
- **`CodeAct`**: Combines LLM agent actions with live REPL code execution.
- **`RLM` (Recursive Language Model)**: Manages massive contexts by treating them as external environments operated on via REPL code execution. For a comprehensive breakdown of `dspy.RLM`, `code_interpreter`, and execution types, see [RLM: Recursive Language Model](#5.6.1).

```mermaid
graph TD
  subgraph "Code Entity Space"
    RLM["RLM\ndspy/predict/rlm.py"]
    POT["ProgramOfThought\ndspy/predict/program_of_thought.py"]
    CA["CodeAct\ndspy/predict/code_act.py"]
  end

  subgraph "Natural Language Space"
    Modules["Code-Driven Reasoning Modules"]
  end

  Modules --> RLM
  Modules --> POT
  Modules --> CA
```
Sources: [dspy/predict/rlm.py:1-550](), [dspy/predict/program_of_thought.py:1-100](), [dspy/predict/code_act.py:1-100]()

---

# Page: RLM: Recursive Language Model

# Rle: Recursive Language Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/modules/RLM.md](docs/docs/api/modules/RLM.md)
- [docs/docs/diving-deeper/built-in-module-variants.md](docs/docs/diving-deeper/built-in-module-variants.md)
- [docs/docs/diving-deeper/rlm.md](docs/docs/diving-deeper/rlm.md)
- [dspy/adapters/types/history.py](dspy/adapters/types/history.py)
- [dspy/predict/rlm.py](dspy/predict/rlm.py)
- [dspy/primitives/code_interpreter.py](dspy/primitives/code_interpreter.py)
- [dspy/primitives/repl_types.py](dspy/primitives/repl_types.py)
- [tests/predict/test_rlm.py](tests/predict/test_rlm.py)

</details>



This page documents the technical architecture, implementation details, and data flow of `dspy.RLM` (Recursive Language Model), the code-executing and REPL-driven recursive reasoning subsystem in DSPy. It covers the `RLM` module class, the `CodeInterpreter` protocol and its implementations, REPL state and history types (`repl_types`), and execution budget management.

---

## 1. Overview and Core Philosophy of `dspy.RLM`

`dspy.RLM` addresses context degradation ("context rot") by separating the *variable space* (large contexts, corpora, or data structures stored inside a Python REPL session) from the *token space* (the tokens processed directly by the primary language model) [docs/docs/diving-deeper/rlm.md:9-11](). Instead of feeding large documents directly into prompt windows, RLM initializes a sandboxed environment where the LLM writes and executes Python code to inspect metadata, slice snippets, perform searches, and recursively invoke sub-LLMs via `llm_query` or `llm_query_batched` [docs/docs/api/modules/RLM.md:78-87](), [docs/docs/diving-deeper/rlm.md:9-26]().

The module is defined as `RLM` in `dspy/predict/rlm.py` and inherits from `Module` [dspy/primitives/module.py]().

Title: RLM Conceptual to Code Mapping
```mermaid
graph TD
    A["NaturalLanguageContext"] -->|"ExposedAsMetadata"| B["REPLVariable"]
    C["RecursiveReasoningModule"] -->|"ImplementedBy"| D["RLM"]
    E["ActionPromptTemplate"] -->|"DefinedBy"| F["ACTION_INSTRUCTIONS_TEMPLATE"]
    G["SubLLMQueryTool"] -->|"InvokedAs"| H["llm_query"]
    I["SandboxEnvironment"] -->|"ManagedBy"| J["PythonInterpreter"]
```
Sources: [dspy/predict/rlm.py:69-90](), [dspy/primitives/repl_types.py:38-48](), [docs/docs/diving-deeper/rlm.md:9-26]()

---

## 2. Constructor Parameters and Initialization

The `RLM` constructor configures execution limits, sub-models, and interpreter factories [docs/docs/api/modules/RLM.md:133-145]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `signature` | `str \| Signature` | Required | Defines input and output fields (e.g., `"context, query -> answer"`) [docs/docs/api/modules/RLM.md:137]() |
| `max_iters` | `int` | `20` | Maximum REPL interaction loops before invoking fallback extraction [docs/docs/api/modules/RLM.md:138]() |
| `max_llm_calls` | `int` | `50` | Maximum cumulative `llm_query` / `llm_query_batched` calls per execution [docs/docs/api/modules/RLM.md:139]() |
| `max_output_chars` | `int` | `10_000` | Maximum characters to include from REPL stdout per entry [docs/docs/api/modules/RLM.md:140]() |
| `verbose` | `bool` | `False` | Enables detailed execution logging [docs/docs/api/modules/RLM.md:141]() |
| `tools` | `list[Union[Callable, dspy.Tool]]` | `None` | Additional tool functions callable from interpreter code [docs/docs/api/modules/RLM.md:142]() |
| `sub_lm` | `dspy.LM` | `None` | LM used for recursive sub-queries (`llm_query`). Defaults to `dspy.settings.lm` [docs/docs/api/modules/RLM.md:143]() |
| `interpreter_factory` | `Callable[[], CodeInterpreter]` | `PythonInterpreter` | Factory creating one `CodeInterpreter` instance per invocation [docs/docs/api/modules/RLM.md:144]() |

Sources: [docs/docs/api/modules/RLM.md:133-145]()

---

## 3. Code Interpreter Subsystem (`code_interpreter`)

Code execution is decoupled from the RLM module via the `CodeInterpreter` protocol defined in `dspy/primitives/code_interpreter.py` [dspy/primitives/code_interpreter.py:57-162]().

### Protocol Definition and Lifecycle
Implementations must satisfy the `CodeInterpreter` protocol:
1. `start()`: Initialize interpreter resources (can be lazy) [dspy/primitives/code_interpreter.py:107-122]().
2. `execute(code, variables)`: Run Python code within the session state, returning `FinalOutput`, `str`, or collection results [dspy/primitives/code_interpreter.py:124-154]().
3. `shutdown()`: Release execution environment resources [dspy/primitives/code_interpreter.py:156-162]().

### Built-in Interpreter Implementations
* `PythonInterpreter`: Manages a Deno/Pyodide WebAssembly sandbox, ensuring isolated execution with no direct host filesystem or network access [dspy/primitives/python_interpreter.py](), [docs/docs/diving-deeper/rlm.md:37]().
* `LocalInterpreter`: Executes code in a local CPython process (intended for trusted environments) [dspy/primitives/local_interpreter.py](), [docs/docs/diving-deeper/rlm.md:37]().
* `MockInterpreter`: Provides scriptable responses for testing unit suites without runtime dependencies [tests/mock_interpreter.py:45]().

### Error and Output Types
* `CodeInterpreterError`: Base class for fatal or setup-level failures [dspy/primitives/code_interpreter.py:24-31]().
* `CodeExecutionError`: Raised on runtime errors in submitted user code or tools [dspy/primitives/code_interpreter.py:34-36]().
* `FinalOutput`: Returned by `execute()` when `SUBMIT()` is invoked in the REPL, signalling termination [dspy/primitives/code_interpreter.py:38-43]().
* `resolve_interpreter_factory()`: Resolves the active factory hierarchy (constructor arg $\rightarrow$ `dspy.settings.interpreter_factory` $\rightarrow$ `PythonInterpreter`) [dspy/primitives/code_interpreter.py:10-12]().

Title: Interpreter Protocol and Resolution Architecture
```mermaid
graph TD
    A["CodeInterpreterProtocol"] -->|"ImplementedBy"| B["PythonInterpreter"]
    A -->|"ImplementedBy"| C["LocalInterpreter"]
    A -->|"ImplementedBy"| D["MockInterpreter"]
    E["InterpreterResolution"] -->|"ResolvedBy"| F["resolve_interpreter_factory"]
    G["ExecutionResult"] -->|"SignalsCompletion"| H["FinalOutput"]
```
Sources: [dspy/primitives/code_interpreter.py:24-162]()

---

## 4. REPL Types and Execution History (`repl_types`)

The `dspy.primitives.repl_types` module structures variables, history, and interaction steps.

### Key Data Structures
* `REPLVariable`: Represents metadata regarding variables available inside the REPL namespace [dspy/primitives/repl_types.py:38-48](). It tracks `name`, `type_name`, `desc`, `constraints`, `total_length`, and a truncated `preview` string [dspy/primitives/repl_types.py:38-46](). Constructed via `REPLVariable.from_value()` [dspy/primitives/repl_types.py:51-57]().
* `REPLEntry`: Records a single turn consisting of `reasoning`, executed `code`, and captured `output` [dspy/primitives/repl_types.py:120-126](). It formats output with head-and-tail truncation via `REPLEntry.format_output()` [dspy/primitives/repl_types.py:156-164]().
* `REPLHistory`: Container managing the list of interaction entries across the execution loop [dspy/primitives/repl_types.py]().
* Serialization Tags: Uses `REPL_TYPE_KEY` (`__dspy_repl__`) to distinguish REPL history items during JSON round-tripping [dspy/primitives/repl_types.py:117-140]().

Sources: [dspy/primitives/repl_types.py:38-140]()

---

## 5. Execution Data Flow and Recursive Sub-LLM Budgeting

During `forward()`, `RLM` coordinates execution across iterative turns.

```mermaid
sequenceDiagram
    participant User
    participant RLM as RLM.forward()
    participant Pred as generate_action Predictor
    participant Interp as CodeInterpreter
    participant SubLM as llm_query Sub-LLM

    User->>RLM: Call with inputs (e.g. context, query)
    RLM->>Interp: Start session & inject input variables
    loop Up to max_iters turns
        RLM->>Pred: Generate action (metadata + REPLHistory)
        Pred-->>RLM: Return code block & reasoning
        RLM->>Interp: execute(code)
        alt Code calls llm_query
            Interp->>SubLM: Execute recursive prompt
            SubLM-->>Interp: Return snippet result
        end
        Interp-->>RLM: Return stdout or FinalOutput
        alt SUBMIT() called
            RLM->>Interp: Shutdown interpreter
            RLM-->>User: Return Prediction (answer, trajectory)
        end
    end
    Note over RLM: If max_iters exhausted without SUBMIT
    RLM->>Pred: Invoke extract fallback pass
    Pred-->>RLM: Generate final output fields
    RLM-->>User: Return fallback Prediction
```
Sources: [dspy/predict/rlm.py:113-129](), [docs/docs/diving-deeper/rlm.md:17-46]()

### Sub-LLM Call Budgeting
Recursive query calls are governed by `_LLMCallBudget`, ensuring that generated code cannot create runaway loops [dspy/predict/rlm.py:113-129](). Each call to `llm_query()` or individual prompts inside `llm_query_batched()` decrements or checks against the shared limit `max_llm_calls` [dspy/predict/rlm.py:121-128](). Exceeding the threshold raises an execution error fed back into the REPL loop [docs/docs/diving-deeper/rlm.md:29]().

### Extract Fallback
If the LLM reaches `max_iters` iterations without invoking `SUBMIT()`, `RLM` executes a fallback `extract` predictor [docs/docs/diving-deeper/rlm.md:44-46]() that reads the variable metadata and full `REPLHistory` to synthesize the required signature output fields.

Sources: [dspy/predict/rlm.py:113-129](), [docs/docs/diving-deeper/rlm.md:17-46]()

---

# Page: Configuration & Integration

# Configuration & Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/utils/configure.md](docs/docs/api/utils/configure.md)
- [dspy/dsp/utils/settings.py](dspy/dsp/utils/settings.py)
- [dspy/predict/parallel.py](dspy/predict/parallel.py)
- [dspy/utils/parallelizer.py](dspy/utils/parallelizer.py)
- [tests/predict/test_parallel.py](tests/predict/test_parallel.py)
- [tests/utils/test_parallelizer.py](tests/utils/test_parallelizer.py)
- [tests/utils/test_settings.py](tests/utils/test_settings.py)

</details>



This page covers system configuration, external integrations, model providers, retrieval backends, observability tools, and deployment considerations for DSPy. It serves as an overview linking to detailed child pages for each subsystem.

For detailed treatment of each topic, see the sub-pages: [Settings & Configuration Management](#6.1), [Model Providers & Custom Engines](#6.2), [Vector Databases & Retrieval](#6.3), [Observability & Monitoring](#6.4), [External Framework Integration](#6.5), and [Model Context Protocol (MCP)](#6.6).

---

## 6.1 Settings & Configuration Management

DSPy manages global runtime configuration through a thread-safe singleton pattern implemented by the `Settings` class in `dspy/dsp/utils/settings.py` [dspy/dsp/utils/settings.py:55-58](). Global settings include default language models (`lm`), adapters (`adapter`), retrieval models (`rm`), thread counts, and tracking flags [dspy/dsp/utils/settings.py:15-40]().

Configuration is updated via `dspy.configure(**kwargs)` [dspy/dsp/utils/settings.py:169-170](), which restricts direct modifications to the initial owner thread or task to avoid race conditions [dspy/dsp/utils/settings.py:121-168](). For temporary overrides across threads, async tasks, or parallel blocks, users employ `dspy.context(...)`, which leverages `contextvars.ContextVar` (`thread_local_overrides`) to isolate state [dspy/dsp/utils/settings.py:50-62](), [tests/utils/test_settings.py:31-39]().

**Diagram: Configuration Architecture and Context Flow**
```mermaid
graph TD
    UserCode["UserCode"] -->|calls| Configure["dspy.configure()"]
    Configure -->|updates| SettingsSingleton["dspy.dsp.utils.settings.Settings"]
    SettingsSingleton -->|stores in| MainConfig["main_thread_config (dotdict)"]
    
    UserCode -->|uses block| Context["dspy.context()"]
    Context -->|sets| ThreadOverrides["thread_local_overrides (ContextVar)"]
    
    ThreadOverrides -->|propagates to| ParallelExec["dspy.utils.parallelizer.ParallelExecutor"]
    ThreadOverrides -->|propagates to| AsyncTasks["Async Tasks / asyncio.gather"]
```
Sources: [dspy/dsp/utils/settings.py:15-48](), [dspy/dsp/utils/settings.py:51-65](), [dspy/dsp/utils/settings.py:117-145]()

For a deep dive into configuration options, singletons, and thread isolation, see [Settings & Configuration Management](#6.1).

---

## 6.2 Model Providers & Custom Engines

Language model interactions in DSPy are mediated through the `dspy.LM` class and the underlying engine layer. The architecture abstracts provider-specific APIs (such as OpenAI, Anthropic, Gemini, Databricks, and local SGLang endpoints) into a normalized request-response contract (`complete(Request) -> Response`) [dspy/dsp/utils/settings.py:16](). 

Custom engines and the LiteLLM compatibility path allow seamless integration of new backends while preserving telemetry, cost tracking, and caching behaviors.

**Diagram: Model Provider & Engine Architecture**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Completion Request"]
    end

    subgraph "Code Entity Space"
        LMClass["dspy.LM"] --> EngineLayer["dspy/clients/engines (LM15Engine / AsyncLM15Engine)"]
        EngineLayer --> Provider["dspy/clients/provider.Provider"]
        Provider --> OAI["OpenAIProvider"]
        Provider --> Local["LocalProvider"]
        Provider --> DB["DatabricksProvider"]
    end

    subgraph "External Backends"
        OAI --> OpenAIAPI["OpenAI API"]
        Local --> SGLang["sglang.launch_server"]
        DB --> DBServing["Databricks Serving"]
    end

    UserPrompt --> LMClass
```
Sources: [dspy/clients/provider.py:12-80](), [tests/utils/test_settings.py:14-16]()

For details on provider integrations, custom engines, and the normalized LM API, see [Model Providers & Custom Engines](#6.2).

---

## 6.3 Vector Databases & Retrieval

Retrieval-augmented generation (RAG) workflows in DSPy rely on retrieval models configured via the `rm` setting [dspy/dsp/utils/settings.py:18]() or passed explicitly to retrieval modules. The framework supports integrations with backends like ColBERTv2, Weaviate, and Databricks vector search indices.

The `Embedder` class and specialized retrievers handle document encoding, vector similarity searches, and integration into retrieval-augmented predictors.

Sources: [dspy/dsp/utils/settings.py:15-18]()

For implementation details on retrievers and vector database adapters, see [Vector Databases & Retrieval](#6.3).

---

## 6.4 Observability & Monitoring

DSPy provides robust mechanisms for monitoring execution, tracking token usage, inspecting history, and registering custom callbacks [dspy/dsp/utils/settings.py:20-29](). 

Key capabilities include:
*   **Callbacks**: Hooking into module lifecycle events (`on_module_start`, `on_module_end`) via `dspy.settings.callbacks` [dspy/dsp/utils/settings.py:21](), [tests/predict/test_parallel.py:58-70]().
*   **Tracing & History**: Recording inputs, outputs, and intermediate states across execution graphs for debugging [dspy/dsp/utils/settings.py:20]().
*   **Usage Tracking**: Aggregating token consumption globally via `track_usage` and `usage_tracker` [dspy/dsp/utils/settings.py:25-26]().

Sources: [dspy/dsp/utils/settings.py:20-29](), [tests/predict/test_parallel.py:58-70]()

For complete details on setting up tracing, logging, and callbacks, see [Observability & Monitoring](#6.4).

---

## 6.5 External Framework Integration

DSPy integrates with external Python ecosystems through optional dependencies. These integrations allow users to leverage third-party libraries for prompt optimization (e.g., Optuna), experiment tracking (e.g., MLflow), workflow orchestration (e.g., LangChain), and production serving via FastAPI.

Sources: [dspy/dsp/utils/settings.py:15-40]()

For usage examples and configuration guides, see [External Framework Integration](#6.5).

---

## 6.6 Model Context Protocol (MCP)

DSPy supports the Model Context Protocol (MCP) to standardize tool discovery and execution. Utilities like `convert_mcp_tool` bridge MCP tool schemas with DSPy’s native `Tool` representations, allowing seamless execution against active `mcp.ClientSession` instances.

Sources: [docs/docs/api/utils/configure.md:1-35]()

For asynchronous session handling and MCP v2 compatibility details, see [Model Context Protocol (MCP)](#6.6).

---

# Page: Settings & Configuration Management

# Settings & Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/utils/configure.md](docs/docs/api/utils/configure.md)
- [dspy/dsp/utils/settings.py](dspy/dsp/utils/settings.py)
- [dspy/predict/parallel.py](dspy/predict/parallel.py)
- [dspy/utils/parallelizer.py](dspy/utils/parallelizer.py)
- [tests/predict/test_parallel.py](tests/predict/test_parallel.py)
- [tests/utils/test_parallelizer.py](tests/utils/test_parallelizer.py)
- [tests/utils/test_settings.py](tests/utils/test_settings.py)

</details>



This page documents `dspy.settings`, the global configuration singleton, and the methods used to read and write configuration (`dspy.configure`, `dspy.context`). It covers the available configuration keys, their effects on program behavior, thread-safe context management, owner thread/task restrictions, and thread-local overrides propagation through asynchronous tasks and parallel workers.

For documentation on configuring specific language model providers, see [Model Providers & LiteLLM Integration](6.2). For tracing and observability settings, see [Observability & Monitoring](6.4).

---

## Settings Architecture

The DSPy settings system centers on a single module-level singleton, `settings`, instantiated from the `Settings` class in `dspy/dsp/utils/settings.py` [dspy/dsp/utils/settings.py:55-76](). This singleton is imported into the public namespace and exposed via aliases at module load time.

**Diagram: Settings Singleton and Public API Aliases (System to Code Entity Mapping)**

```mermaid
graph TD
    subgraph "CodeEntitySpace [dspy/dsp/utils/settings.py]"
        SC["Settings"]
        SI["settings"]
        MTC["main_thread_config"]
        TLO["thread_local_overrides"]
        SC -->|"instantiated_as"| SI
        SI -->|"reads_from"| MTC
        SI -->|"reads_from"| TLO
    end

    subgraph "PublicNamespace [dspy/__init__.py]"
        IMP["from dspy.dsp.utils.settings import settings"]
        A1["configure = settings.configure"]
        A2["context = settings.context"]
        IMP --> A1
        IMP --> A2
    end

    SI --> IMP

    subgraph "NaturalLanguageSpace [Public API]"
        P1["dspy.settings"]
        P2["dspy.configure"]
        P3["dspy.context"]
    end

    A1 --> P2
    A2 --> P3
    SI --> P1
```

Sources: [dspy/dsp/utils/settings.py:55-76](), [dspy/dsp/utils/settings.py:15-40]()

---

## The `settings` Singleton & Resolution Logic

`dspy.settings` is the live configuration object. Accessing `dspy.settings.<key>` returns the current effective value by evaluating thread-local overrides first and falling back to global main thread configurations [dspy/dsp/utils/settings.py:82-90]().

The `Settings` class utilizes `contextvars.ContextVar` via `thread_local_overrides` to ensure context-scoped overrides are strictly isolated per-thread and per-async task [dspy/dsp/utils/settings.py:50-52]().

When a configuration value is retrieved via `__getattr__` or `__getitem__`, the following resolution sequence is followed [dspy/dsp/utils/settings.py:82-90]():

1. **Thread-Local / Async-Local Overrides (`thread_local_overrides`)**: Checked first using context variables [dspy/dsp/utils/settings.py:83-85]().
2. **Main Thread Config (`main_thread_config`)**: Evaluated next if no thread-local override exists [dspy/dsp/utils/settings.py:86-87]().
3. **AttributeError**: Raised if the key is not defined in either dictionary [dspy/dsp/utils/settings.py:88-89]().

Sources: [dspy/dsp/utils/settings.py:50-116]()

---

## Configuration Methods & Restrictions

### `dspy.configure(**kwargs)`
Sets global configuration keys inside `main_thread_config`. `configure` enforces strict owner tracking via `_ensure_configure_allowed()` to prevent race conditions across threads and async tasks [dspy/dsp/utils/settings.py:121-168]().

- **Owner Thread Rule**: Only the thread that initially invokes `dspy.configure(...)` can call it subsequently [dspy/dsp/utils/settings.py:129-131](). Any other thread attempting to call `configure` receives a `RuntimeError` [tests/utils/test_settings.py:20-29]().
- **Async Task Rule**: In an event loop, `configure` can only be called from the exact async task that first configured it (unless executing within an IPython notebook environment) [dspy/dsp/utils/settings.py:134-167]().

```python
import dspy
# Initial configuration sets the owner thread/task
dspy.configure(lm=dspy.LM("openai/gpt-4o"), num_threads=10)
```

### `dspy.context(**kwargs)`
A context manager for temporary overrides. It captures active overrides, injects the new `kwargs` into `thread_local_overrides`, and restores the previous context state upon exit [dspy/dsp/utils/settings.py:6-7](). Unlike `configure`, `context` may be invoked safely from any thread or asynchronous task [dspy/dsp/utils/settings.py:68]().

```python
with dspy.context(lm=dspy.LM("openai/gpt-4o-mini")):
    # Temporary context active here
    result = module(input="...")
```

Sources: [dspy/dsp/utils/settings.py:121-180](), [tests/utils/test_settings.py:20-39]()

---

## Context Propagation in Parallel & Async Execution

DSPy propagates configuration context from parent execution frames to worker threads and async tasks using `ParallelExecutor` and `contextvars`.

**Diagram: Context Propagation Flow (Code Entity Space)**

```mermaid
sequenceDiagram
    participant Parent as "MainThread / CallerTask"
    participant TLO as "thread_local_overrides [ContextVar]"
    participant PE as "ParallelExecutor._execute_parallel [dspy/utils/parallelizer.py]"
    participant Worker as "worker() [dspy/utils/parallelizer.py]"

    Note over Parent: with dspy.context(lm=GPT4):
    Parent->>TLO: set({lm: GPT4})
    
    Note over Parent, PE: Spawning Parallel Workers...
    Parent->>PE: execute(function, data)
    PE->>Worker: Submit thread job with parent_overrides
    
    Note over Worker: Capture & Bind Overrides
    Worker->>TLO: original = thread_local_overrides.get()
    Worker->>TLO: new_overrides = {**original, **parent_overrides}
    Worker->>TLO: token = thread_local_overrides.set(new_overrides)
    
    Note over Worker: Execute User Code
    Worker->>TLO: reset(token)
    
    Note over Parent: Exit context block
    Parent->>TLO: reset()
```

### Parallel Propagation
When executing tasks via `dspy.Parallel` or `ParallelExecutor`, parent context overrides are explicitly captured and bound to each worker thread's `thread_local_overrides` context variable [dspy/utils/parallelizer.py:149-160](). `usage_tracker` instances are deeply copied to ensure thread safety [dspy/utils/parallelizer.py:152-154]().

### Async Propagation
In asynchronous tasks, `dspy.context` relies on native `asyncio` and `ContextVar` mechanics, ensuring that `await` boundaries maintain task-local isolation without leaking settings across concurrent coroutines [tests/utils/test_settings.py:100-162]().

Sources: [dspy/dsp/utils/settings.py:50-52](), [dspy/utils/parallelizer.py:140-161](), [tests/utils/test_settings.py:57-162]()

---

## Default Configuration Keys

The foundational keys defined in `DEFAULT_CONFIG` are documented below [dspy/dsp/utils/settings.py:15-40]():

| Configuration Key | Default Value | Description |
|-------------------|---------------|-------------|
| `lm` | `None` | Default language model instance (`dspy.LM`) [dspy/dsp/utils/settings.py:16]() |
| `adapter` | `None` | Default prompt/response adapter [dspy/dsp/utils/settings.py:17]() |
| `rm` | `None` | Default retrieval model instance [dspy/dsp/utils/settings.py:18]() |
| `branch_idx` | `0` | Active branch index for search/tree modules [dspy/dsp/utils/settings.py:19]() |
| `trace` | `[]` | Execution trace recording list [dspy/dsp/utils/settings.py:20]() |
| `callbacks` | `[]` | Registered observability callback hooks [dspy/dsp/utils/settings.py:21]() |
| `async_max_workers` | `8` | Maximum concurrent worker threads for async tasks [dspy/dsp/utils/settings.py:22]() |
| `disable_history` | `False` | Disables global LM call history logging [dspy/dsp/utils/settings.py:24]() |
| `track_usage` | `False` | Enables automatic token usage accounting [dspy/dsp/utils/settings.py:25]() |
| `usage_tracker` | `None` | Active usage tracking instance [dspy/dsp/utils/settings.py:26]() |
| `num_threads` | `8` | Thread count for `Parallel` execution [dspy/dsp/utils/settings.py:31]() |
| `max_errors` | `10` | Error threshold before halting parallel/batch jobs [dspy/dsp/utils/settings.py:32]() |
| `allow_tool_async_sync_conversion` | `False` | Converts async tools to sync execution when required [dspy/dsp/utils/settings.py:34]() |
| `provide_traceback` | `False` | Includes full Python tracebacks in error logging [dspy/dsp/utils/settings.py:30]() |
| `warn_on_type_mismatch` | `True` | Emits warnings on input/signature type mismatches [dspy/dsp/utils/settings.py:37]() |
| `interpreter_factory` | `None` | Factory for code-executing interpreters in `RLM`/`Flex` [dspy/dsp/utils/settings.py:38-39]() |

Sources: [dspy/dsp/utils/settings.py:15-40](), [docs/docs/api/utils/configure.md:18-35]()

---

## Configuration Resolution Hierarchy

**Diagram: Code Entity Space Resolution Hierarchy**

```mermaid
flowchart TB
    subgraph "Resolution Layers"
        M["Predict.forward / acall Local Parameters"]
        C["dspy.context block via thread_local_overrides"]
        G["dspy.configure via main_thread_config"]
        D["DEFAULT_CONFIG dictionary in dspy/dsp/utils/settings.py"]
    end

    subgraph "Code Entities"
        S_GET["Settings.__getattr__ [dspy/dsp/utils/settings.py]"]
        PE["ParallelExecutor [dspy/utils/parallelizer.py]"]
    end

    S_GET -->|"Priority 1"| C
    S_GET -->|"Priority 2"| G
    PE -->|"Propagates overrides via ContextVar"| C
    D -.->|"Provides baseline values"| G
```

Sources: [dspy/dsp/utils/settings.py:15-40](), [dspy/dsp/utils/settings.py:82-90](), [dspy/utils/parallelizer.py:149-160]()

---

## Typical Usage Patterns

### Global Initialization
Configure application-wide defaults once at startup:
```python
import dspy

lm = dspy.LM("openai/gpt-4o")
dspy.configure(lm=lm, track_usage=True, adapter=dspy.JSONAdapter())
```
Sources: [docs/docs/api/utils/configure.md:38-59](), [tests/utils/test_settings.py:13-18]()

### Nested Context Overrides
Temporarily override settings inside specific blocks:
```python
with dspy.context(lm=dspy.LM("anthropic/claude-3-5-sonnet")):
    # Executes using Claude
    with dspy.context(track_usage=True):
        # Executes using Claude with usage tracking enabled
        pass
# Restored to global configuration defaults
```
Sources: [tests/utils/test_settings.py:31-39](), [docs/docs/api/utils/configure.md:73-80]()

### Async Task Isolation
Isolate settings safely across concurrent coroutines using `asyncio.gather`:
```python
async def run_task(question, model_name):
    with dspy.context(lm=dspy.LM(model_name)):
        return await predictor.acall(question=question)

results = await asyncio.gather(
    run_task("Q1", "openai/gpt-4o"),
    run_task("Q2", "anthropic/claude-3-opus")
)
```
Sources: [tests/utils/test_settings.py:100-162]()

---

# Page: Model Providers & Custom Engines

# Model Providers & Custom Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/models/Embedder.md](docs/docs/api/models/Embedder.md)
- [docs/docs/community/normalized-lm-api-migration.md](docs/docs/community/normalized-lm-api-migration.md)
- [docs/docs/learn/programming/tools.md](docs/docs/learn/programming/tools.md)
- [docs/docs/tutorials/custom_lm_engines/index.md](docs/docs/tutorials/custom_lm_engines/index.md)
- [dspy/clients/capabilities.py](dspy/clients/capabilities.py)
- [dspy/clients/databricks.py](dspy/clients/databricks.py)
- [dspy/clients/embedding.py](dspy/clients/embedding.py)
- [dspy/clients/engines/litellm_engine.py](dspy/clients/engines/litellm_engine.py)
- [dspy/clients/engines/lm15_engine.py](dspy/clients/engines/lm15_engine.py)
- [dspy/clients/execution.py](dspy/clients/execution.py)
- [dspy/clients/lm_local.py](dspy/clients/lm_local.py)
- [dspy/clients/openai.py](dspy/clients/openai.py)
- [dspy/clients/provider.py](dspy/clients/provider.py)
- [dspy/clients/utils_finetune.py](dspy/clients/utils_finetune.py)
- [dspy/utils/lazy_import.py](dspy/utils/lazy_import.py)
- [dspy/utils/pickle_by_value.py](dspy/utils/pickle_by_value.py)
- [tests/adapters/conftest.py](tests/adapters/conftest.py)
- [tests/clients/test_custom_engine_contract.py](tests/clients/test_custom_engine_contract.py)
- [tests/clients/test_databricks_deploy.py](tests/clients/test_databricks_deploy.py)
- [tests/clients/test_embedding.py](tests/clients/test_embedding.py)
- [tests/clients/test_lm_async_execution.py](tests/clients/test_lm_async_execution.py)
- [tests/clients/test_lm_local.py](tests/clients/test_lm_local.py)
- [tests/utils/test_lazy_import.py](tests/utils/test_lazy_import.py)

</details>



This page documents DSPy's language model integration layer, covering provider support (OpenAI, Anthropic, Gemini, Databricks, and local engines), the `lm15` request/response contract for custom engines, the optional LiteLLM compatibility path, and the normalized LM API migration introduced in DSPy 3.5.

---

## Normalized LM API Migration & Architecture

DSPy's LM layer uses the `lm15` objects bundled inside DSPy (`dspy.lm15`), eliminating separate external library requirements for native providers. DSPy 3.5 removed legacy integration interfaces, legacy wrappers, and OpenAI-style message dictionaries passed directly to `lm(...)` [docs/docs/community/normalized-lm-api-migration.md:1-30]().

### The Execution Pipeline

Every call to `dspy.LM` passes through the execution pipeline in `dspy/clients/execution.py`, where requests are validated, checked against cache keys, dispatched across candidate generations, and processed through engines [dspy/clients/execution.py:1-6]().

### System-to-Code Mapping: LM Execution & Migration Flow

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        PromptInput[""User Prompt / Generation Request""]
        ModelConfig[""Model Parameters & Options""]
    end

    subgraph "Code_Entity_Space_(dspy.clients)"
        PrepCall["PreparedCall (dspy/clients/execution.py:41)"]
        PrepareFn["prepare() (dspy/clients/execution.py:89)"]
        ReqSnapshot["snapshot_request() (dspy/clients/lm15_boundary.py)"]
        EngineSelector["select_backend() (dspy/clients/backend_selection.py)"]
    end

    subgraph "Engine_Implementation_Space"
        LM15Engine["LM15Engine (dspy/clients/engines/lm15_engine.py)"]
        LiteLLMEngine["LiteLLMEngine (dspy/clients/engines/litellm_engine.py)"]
    end

    PromptInput --> PrepareFn
    ModelConfig --> PrepareFn
    PrepareFn --> ReqSnapshot
    ReqSnapshot --> PrepCall
    PrepCall --> EngineSelector
    EngineSelector --> LM15Engine
    EngineSelector --> LiteLLMEngine
```

**Sources:** [docs/docs/community/normalized-lm-api-migration.md:1-30](), [dspy/clients/execution.py:1-127]()

---

## Engine Layer & Vendored lm15

DSPy's engine layer separates wire-format execution from orchestration [dspy/clients/execution.py:1-6](). Engines implement either synchronous or asynchronous completion protocols conforming to the `lm15` `Request`/`Response` contract.

### Engine Architecture & Contract

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NLRequest[""Model Inference Request""]
    end

    subgraph "Code_Entity_Space_(dspy.clients.engines)"
        BaseEngine["Engine / AsyncEngine (dspy/clients/engines/base.py)"]
        LM15Impl["LM15Engine (dspy/clients/engines/lm15_engine.py)"]
        LiteLLMImpl["LiteLLMEngine (dspy/clients/engines/litellm_engine.py)"]
        DummyImpl["DummyEngine (dspy/clients/engines/dummy_engine.py)"]
    end

    subgraph "Vendored_lm15_Space"
        LM15Registry["Registry & Routers (dspy/_vendor/lm15)"]
        LM15Types["Request & Response (dspy/_vendor/lm15/types.py)"]
    end

    NLRequest --> BaseEngine
    BaseEngine <|-- LM15Impl
    BaseEngine <|-- LiteLLMImpl
    BaseEngine <|-- DummyImpl
    LM15Impl --> LM15Registry
    LM15Registry --> LM15Types
```

- **`Engine` / `AsyncEngine`**: Abstract interfaces validating incoming `Request` objects and returning `Response` objects [dspy/clients/engines/base.py:20]()
- **`LM15Engine` / `AsyncLM15Engine`**: Native runners utilizing the bundled `lm15` provider registry [dspy/clients/engines/lm15_engine.py:23]()
- **`LiteLLMEngine` / `AsyncLiteLLMEngine`**: Compatibility bridge for models or routing policies requiring LiteLLM [dspy/clients/engines/litellm_engine.py:22]()

**Sources:** [dspy/clients/execution.py:20-25](), [dspy/clients/engines/lm15_engine.py:23](), [dspy/clients/engines/litellm_engine.py:22]()

---

## Provider Support & Specialization

DSPy supports multiple execution backends and fine-tuning providers through `dspy.clients.provider.Provider` subclasses [dspy/clients/provider.py:180-190]().

### Supported Providers and Management Classes

| Provider | Module / File | Fine-tuning Support | Key Capabilities |
|----------|---------------|---------------------|------------------|
| **OpenAI** | `dspy/clients/openai.py` | `OpenAIProvider` [dspy/clients/openai.py:43]() | Fine-tuning jobs (`TrainingJobOpenAI`), reasoning models (o1, o3) |
| **Databricks** | `dspy/clients/databricks.py` | `DatabricksProvider` [dspy/clients/databricks.py:42]() | Serving endpoint deployment (`deploy_finetuned_model`) [dspy/clients/databricks.py:52]() |
| **Local / SGLang** | `dspy/clients/lm_local.py` | `LocalProvider` [dspy/clients/lm_local.py:22]() | Local process launching (`subprocess.Popen`), SGLang server management [dspy/clients/lm_local.py:29-76]() |

**Sources:** [dspy/clients/openai.py:12-48](), [dspy/clients/databricks.py:20-45](), [dspy/clients/lm_local.py:22-30]()

---

## The LiteLLM Compatibility Path

LiteLLM is no longer a required core dependency for DSPy. Native calls use bundled `lm15` implementations [docs/docs/community/normalized-lm-api-migration.md:26-30]().

### Engine Selection Rules (`engine=...`)

- `engine="auto"` (default): Prefers native `lm15` for supported routes and representable inputs. Unsupported routes select the optional LiteLLM compatibility engine before provider I/O [docs/docs/community/normalized-lm-api-migration.md:34-38]().
- `engine="lm15"`: Strict native execution; raises errors if unsupported natively [docs/docs/community/normalized-lm-api-migration.md:36]().
- `engine="litellm"`: Explicitly selects the LiteLLM compatibility path. Requires `pip install "dspy[litellm]"` [docs/docs/community/normalized-lm-api-migration.md:27-37]().

**Sources:** [docs/docs/community/normalized-lm-api-migration.md:26-57]()

---

## Model Metadata, Costs & Capabilities

DSPy uses LiteLLM-derived model metadata for capability and pricing heuristics without requiring the LiteLLM library at runtime [docs/docs/community/normalized-lm-api-migration.md:78-85](). 

- On first use, DSPy attempts to fetch the upstream catalog, falling back to bundled snapshots [docs/docs/community/normalized-lm-api-migration.md:78-80]().
- Set `LITELLM_LOCAL_MODEL_COST_MAP=True` to restrict catalog loading to the local snapshot [docs/docs/community/normalized-lm-api-migration.md:80-82]().

**Sources:** [docs/docs/community/normalized-lm-api-migration.md:78-85]()

---

# Page: Vector Databases & Retrieval

# Vector Databases & Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dspy/adapters/baml_adapter.py](dspy/adapters/baml_adapter.py)
- [dspy/dsp/colbertv2.py](dspy/dsp/colbertv2.py)
- [dspy/dsp/utils/dpr.py](dspy/dsp/utils/dpr.py)
- [dspy/dsp/utils/utils.py](dspy/dsp/utils/utils.py)
- [dspy/retrievers/__init__.py](dspy/retrievers/__init__.py)
- [dspy/retrievers/databricks_rm.py](dspy/retrievers/databricks_rm.py)
- [dspy/retrievers/embeddings.py](dspy/retrievers/embeddings.py)
- [dspy/retrievers/retrieve.py](dspy/retrievers/retrieve.py)
- [dspy/retrievers/weaviate_rm.py](dspy/retrievers/weaviate_rm.py)
- [tests/adapters/test_baml_adapter.py](tests/adapters/test_baml_adapter.py)
- [tests/retrievers/test_colbertv2.py](tests/retrievers/test_colbertv2.py)
- [tests/retrievers/test_embeddings.py](tests/retrievers/test_embeddings.py)
- [tests/teleprompt/test_ensemble.py](tests/teleprompt/test_ensemble.py)
- [tests/teleprompt/test_finetune.py](tests/teleprompt/test_finetune.py)
- [tests/teleprompt/test_grpo.py](tests/teleprompt/test_grpo.py)

</details>



This page documents DSPy's retrieval architecture, focusing on the `Embedder` class, the `ColBERTv2` client and local searcher, enterprise vector database integrations (`WeaviateRM` and `DatabricksRM`), and the `dspy.retrievers.Embeddings` system.

---

## 1. Role of Retrieval in DSPy

Retrieval components in DSPy serve as data sources that programs query to fetch relevant context (e.g., in RAG pipelines). The core abstraction involves taking a string query, converting it to a vector or sparse representation, and searching a corpus or collection.

DSPy does not treat retrieval as a special built-in language construct; instead, retrievers are ordinary Python callables or `dspy.Module` subclasses that can be executed within any module's `forward` method. The `Retrieve` module serves as the foundational base class for these operations [dspy/retrievers/retrieve.py:1-10]().

Sources: [dspy/retrievers/retrieve.py:1-10]()

---

## 2. The Embedder Class & Vector Retrieval

The `Embedder` class provides a unified interface for computing text embeddings across hosted and local providers. Built on top of it, the `Embeddings` retriever handles dense vector similarity search over a local corpus [dspy/retrievers/embeddings.py:13-19]().

### Search Strategy & FAISS Integration
The `Embeddings` class automatically selects its candidate retrieval strategy based on corpus size:
- **Brute-Force Search**: Used when `len(corpus) < brute_force_threshold` (default `20,000`) [dspy/retrievers/embeddings.py:28-41]().
- **FAISS Indexing**: For larger corpora, it trains an `IndexIVFPQ` (Inverted File with Product Quantization) via `faiss` to enable fast approximate nearest neighbor search before exact re-ranking [dspy/retrievers/embeddings.py:69-91]().

To handle high-throughput scenarios, `Embeddings` utilizes the `Unbatchify` utility [dspy/retrievers/embeddings.py:42](), allowing single-query calls to be transparently batched together.

```mermaid
graph TD
    QueryInput["Query Input (str)"] --> EmbeddingsCall["Embeddings.forward"]
    EmbeddingsCall --> UnbatchifyLayer["Unbatchify._batch_forward"]
    UnbatchifyLayer --> EmbedderCompute["Embedder(queries)"]
    EmbedderCompute --> CheckIndex{"Index Exists?"}
    CheckIndex -->|Yes| FaissSearch["Embeddings._faiss_search"]
    CheckIndex -->|No| BruteForce["Exact Dot Product (numpy)"]
    FaissSearch --> Rerank["Embeddings._rerank_and_predict"]
    BruteForce --> Rerank
    Rerank --> PredictionOut["dspy.Prediction(passages, indices)"]
```
Sources: [dspy/retrievers/embeddings.py:44-68](), [dspy/retrievers/embeddings.py:69-91](), [dspy/retrievers/embeddings.py:95-115]()

### Persistence & Serialization
The `Embeddings` class supports saving and loading indices to avoid recomputing embeddings for static corpora:
- `save(path)`: Serializes `config.json`, `corpus_embeddings.npy`, and `faiss_index.bin` (if present) [dspy/retrievers/embeddings.py:121-155]().
- `load(path, embedder)` / `from_saved(path, embedder)`: Restores configuration, corpus embeddings, and indexes from disk [dspy/retrievers/embeddings.py:157-194]().
- `EmbeddingsWithScores`: A subclass that extends retrieval to return similarity scores alongside passages and indices [tests/retrievers/test_embeddings.py:8-9]().

Sources: [dspy/retrievers/embeddings.py:13-119](), [dspy/retrievers/embeddings.py:121-206](), [tests/retrievers/test_embeddings.py:8-9]()

---

## 3. ColBERTv2 Integrations

DSPy provides specialized support for **ColBERTv2**, a multi-vector late-interaction ranking model, supporting both remote HTTP servers and local execution.

- **Remote Client (`ColBERTv2`)**: Acts as a client for a hosted server supporting `GET` and `POST` requests, wrapped with `@request_cache` [dspy/dsp/colbertv2.py:11-37](), [dspy/dsp/colbertv2.py:40-90]().
- **Local Retriever (`ColBERTv2RetrieverLocal`)**: Manages local index building using `colbert.Indexer` and retrieval using `colbert.Searcher`, supporting GPU acceleration and passage ID filtering (`filtered_pids`) [dspy/dsp/colbertv2.py:93-186]().

Sources: [dspy/dsp/colbertv2.py:11-37](), [dspy/dsp/colbertv2.py:40-90](), [dspy/dsp/colbertv2.py:93-186]()

---

## 4. Enterprise Vector DB Retrievers: Weaviate & Databricks

DSPy integrates directly with enterprise vector databases via dedicated retriever subclasses inheriting from `dspy.Retrieve`.

### WeaviateRM (`Weaviate_RM`)
`WeaviateRM` interfaces with Weaviate vector database collections, supporting both the modern `weaviate-client` (v4) and legacy client (v3) APIs [dspy/retrievers/weaviate_rm.py:17-74]().
- **Hybrid Search**: Executes hybrid keyword/vector search queries via `_weaviate_collection.query.hybrid` [dspy/retrievers/weaviate_rm.py:94-96]().
- **Tenancy Support**: Handles multi-tenant collections through `tenant_id` scoping [dspy/retrievers/weaviate_rm.py:90-95]().
- **Management**: Provides helper methods like `get_objects` and `insert` for data ingestion and inspection [dspy/retrievers/weaviate_rm.py:115-140]().

### DatabricksRM (`Databricks_RM`)
`DatabricksRM` connects to Databricks Mosaic AI Vector Search indexes [dspy/retrievers/databricks_rm.py:29-83]().
- **Endpoint Querying**: Queries Databricks vector search endpoints using the Databricks SDK or direct REST APIs with token/service principal authentication [dspy/retrievers/databricks_rm.py:132-160]().
- **Filtering**: Supports JSON-based query filters (`filters_json`) and custom column selection (`columns`) [dspy/retrievers/databricks_rm.py:91-94]().

```mermaid
graph TD
    UserQuery["Query String"] --> BaseRetrieve["dspy.Retrieve"]
    BaseRetrieve --> WeaviateCall["WeaviateRM.forward"]
    BaseRetrieve --> DatabricksCall["DatabricksRM.forward"]
    WeaviateCall --> WeaviateClient["weaviate.WeaviateClient.query.hybrid"]
    DatabricksCall --> DatabricksClient["databricks.vector_search.client"]
    WeaviateClient --> PredictionResult["Prediction(passages)"]
    DatabricksClient --> PredictionResult
```
Sources: [dspy/retrievers/weaviate_rm.py:17-114](), [dspy/retrievers/databricks_rm.py:29-83]()

---

## 5. Summary of Retrieval Components

| Code Entity | File Path | Role | Key Dependencies |
|:---|:---|:---|:---|
| `Embeddings` | `dspy/retrievers/embeddings.py` | Dense vector retriever with FAISS support | `numpy`, `faiss-cpu` |
| `EmbeddingsWithScores` | `dspy/retrievers/embeddings.py` | Embeddings retriever returning similarity scores | `numpy`, `faiss-cpu` |
| `ColBERTv2` | `dspy/dsp/colbertv2.py` | Remote ColBERTv2 HTTP client | `requests` |
| `ColBERTv2RetrieverLocal` | `dspy/dsp/colbertv2.py` | Local ColBERT indexer and searcher | `colbert`, `torch` |
| `WeaviateRM` | `dspy/retrievers/weaviate_rm.py` | Weaviate hybrid retriever | `weaviate-client` |
| `DatabricksRM` | `dspy/retrievers/databricks_rm.py` | Databricks Vector Search retriever | `databricks-sdk`, `requests` |
| `Retrieve` | `dspy/retrievers/retrieve.py` | Base RAG retrieval module | `dspy.Module` |

Sources: [dspy/retrievers/embeddings.py:13](), [dspy/dsp/colbertv2.py:11](), [dspy/dsp/colbertv2.py:93](), [dspy/retrievers/weaviate_rm.py:17](), [dspy/retrievers/databricks_rm.py:29](), [dspy/retrievers/retrieve.py:1]()

---

# Page: Observability & Monitoring

# Observability & Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/observability/index.md](docs/docs/tutorials/observability/index.md)
- [dspy/clients/engines/dummy_engine.py](dspy/clients/engines/dummy_engine.py)
- [dspy/predict/react.py](dspy/predict/react.py)
- [dspy/teleprompt/ensemble.py](dspy/teleprompt/ensemble.py)
- [dspy/teleprompt/teleprompt.py](dspy/teleprompt/teleprompt.py)
- [dspy/teleprompt/vanilla.py](dspy/teleprompt/vanilla.py)
- [dspy/utils/callback.py](dspy/utils/callback.py)
- [dspy/utils/callback_context.py](dspy/utils/callback_context.py)
- [dspy/utils/inspect_history.py](dspy/utils/inspect_history.py)
- [tests/callback/test_callback.py](tests/callback/test_callback.py)
- [tests/callback/test_interpreter_callback.py](tests/callback/test_interpreter_callback.py)
- [tests/callback/test_optimizer_callback.py](tests/callback/test_optimizer_callback.py)
- [tests/clients/test_databricks.py](tests/clients/test_databricks.py)
- [tests/clients/test_inspect_global_history.py](tests/clients/test_inspect_global_history.py)
- [tests/predict/test_react.py](tests/predict/test_react.py)
- [tests/teleprompt/test_teleprompt.py](tests/teleprompt/test_teleprompt.py)
- [tests/typing/callbacks.py](tests/typing/callbacks.py)

</details>



## Purpose and Scope

This document covers DSPy's integration with observability and monitoring platforms for tracking optimization runs, monitoring production predictions, and debugging failures. DSPy supports multiple third-party observability providers that enable real-time visibility into program execution, trace analysis, and performance metrics. Additionally, this page details DSPy's built-in mechanisms for history tracking, usage tracking, and callback-based logging.

For information about caching and performance optimization, see [Caching & Performance Optimization](5.1). For deployment infrastructure, see [External Framework Integration](6.5). For the evaluation framework itself, see [Evaluation Framework](4.2).

Sources: [docs/docs/tutorials/observability/index.md:1-7](), [dspy/utils/callback.py:22-70]()

---

## Supported Observability Platforms

DSPy integrates with several observability platforms, each providing complementary capabilities for tracking LM program execution and optimization:

| **Platform** | **Primary Focus** | **Key Capabilities** |
|---|---|---|
| **MLflow** | End-to-end LLMOps | Automatic tracing via `autolog`, trace visualization, experiment tracking |
| **Weights & Biases Weave** | Experiment tracking | Trace visualization, prompt comparisons, optimization tracking |
| **Arize Phoenix** | Production monitoring | Real-time trace analysis, performance monitoring, failure detection |
| **LangWatch** | DSPy-specific visualization | Visualizer for optimization runs, prompt evolution tracking |
| **Langtrace** | Distributed tracing | End-to-end trace collection, latency analysis, cost tracking |
| **Langfuse** | Production analytics | Usage analytics, prompt versioning, cost monitoring |
| **OpenLIT** | OpenTelemetry standards | Standards-based observability, custom instrumentation |

These platforms provide visibility into critical phases:
1. **Development**: Debugging intermediate steps in `dspy.Predict` or `dspy.ReAct` modules.
2. **Optimization**: Tracking optimizer trials (e.g., MIPROv2) and evaluation scores.
3. **Production**: Monitoring deployed programs for latency and token usage.

Sources: [docs/docs/tutorials/observability/index.md:89-95]()

---

## Architecture Overview

The following diagram associates DSPy code entities with the observability data flow, bridging natural language spaces and code execution entities:

### Data Flow: Execution to Trace
```mermaid
graph TB
    subgraph "Natural Language Space"
        Prompt["Prompt String"]
        Output["LM Response"]
    end

    subgraph "Code Entity Space (DSPy Core)"
        LM["dspy.LM"]
        Predict["dspy.Predict"]
        Adapter["dspy.Adapter"]
        Settings["dspy.settings"]
        Module["dspy.Module"]
    end
    
    subgraph "Observability Layer"
        History["dspy.utils.inspect_history.pretty_print_history"]
        Callback["dspy.utils.callback.BaseCallback"]
        MLflow["mlflow.dspy.autolog"]
    end

    Predict -- "calls" --> LM
    LM -- "logs to" --> History
    Module -- "triggers" --> Callback
    Predict -- "instrumented by" --> MLflow
```
Sources: [dspy/utils/inspect_history.py:27-36](), [dspy/utils/callback.py:22-30](), [docs/docs/tutorials/observability/index.md:105-110](), [dspy/primitives/module.py:102-108]()

---

## Built-in Observability Features

DSPy provides several built-in features for basic observability and debugging without external integrations.

### History Tracking (`dspy.inspect_history`)

The `dspy.inspect_history()` utility allows you to view the history of LLM invocations. It is a wrapper around `pretty_print_history` defined in `dspy/utils/inspect_history.py`. [dspy/utils/inspect_history.py:27-36]()

The utility prints:
- **Timestamps**: When the call occurred, extracted from the history entry. [dspy/utils/inspect_history.py:53-56]()
- **Message Roles**: System, User, Assistant, and Tool messages. [dspy/utils/inspect_history.py:58-61]()
- **Multimodal Content**: Handles `image`, `audio`, `video`, and `document` types by displaying metadata (e.g., base64 length, filename) to keep logs readable. [dspy/utils/inspect_history.py:51-66]()
- **Tool Calls**: Displays the function name and arguments for tool-enabled models, including automatic JSON decoding of arguments. [dspy/utils/inspect_history.py:40-50]()

Sources: [dspy/utils/inspect_history.py:1-101](), [docs/docs/tutorials/observability/index.md:48-55]()

### Usage Tracking

DSPy includes a native usage tracking system to monitor token consumption across models. This is managed via tracking integration points within module execution loops. [dspy/primitives/module.py:102-127]()

- **Token Aggregation**: Merges usage data across multiple calls, handling nested structures like prompt token details and completion tokens.
- **Integration**: `dspy.Module` automatically triggers usage tracking during its `__call__` or `acall` when enabled in settings. [dspy/primitives/module.py:102-108]()

Sources: [dspy/primitives/module.py:102-127]()

### Callback System (`BaseCallback`)

DSPy includes a callback system for fine-grained monitoring of internal operations. Users can subclass `BaseCallback` to intercept events at various stages of the program lifecycle. [dspy/utils/callback.py:22-73]()

| **Handler Method** | **Trigger Point** |
|---|---|
| `on_module_start` / `on_module_end` | Execution of `dspy.Module.forward()`. [dspy/utils/callback.py:75-105]() |
| `on_lm_start` / `on_lm_end` | Invocations of the `dspy.LM` instance. [dspy/utils/callback.py:107-137]() |
| `on_adapter_format_start` / `on_adapter_format_end` | When an adapter formats inputs into a prompt. [dspy/utils/callback.py:139-169]() |
| `on_adapter_parse_start` / `on_adapter_parse_end` | When an adapter parses LM output into fields. [dspy/utils/callback.py:171-201]() |
| `on_tool_start` / `on_tool_end` | Execution of tools (e.g., in `ReAct`). [dspy/utils/callback.py:203-233]() |

Callbacks can be set globally via `dspy.configure(callbacks=[...])` or locally in a module constructor. [dspy/utils/callback.py:31-72](), [tests/callback/test_callback.py:109-132]()

Sources: [dspy/utils/callback.py:22-230](), [tests/callback/test_callback.py:23-58]()

---

## MLflow Integration

MLflow serves as the primary recommended external observability tool. It provides automatic instrumentation for DSPy modules and language model calls.

### Configuration Flow
```mermaid
graph LR
    subgraph "Setup"
        A["mlflow.set_tracking_uri"] --> B["mlflow.set_experiment"]
        B --> C["mlflow.dspy.autolog"]
    end
    
    subgraph "Execution"
        D["dspy.Module"] --> E["dspy.LM"]
        E --> F["Trace Span Generated"]
    end
    
    subgraph "Storage"
        F --> G["SQLite/MLflow Server"]
    end

    C -. "instruments" .-> D
```
Sources: [docs/docs/tutorials/observability/index.md:119-126]()

### Trace Inspection
MLflow generates a **trace** for each prediction. Each trace contains multiple **spans**:
- **Module Spans**: The input/output of a `dspy.Predict` or `dspy.ChainOfThought` call.
- **Tool Spans**: Inputs and outputs for functions passed to `dspy.ReAct`. [docs/docs/tutorials/observability/index.md:149-150]()
- **LM Spans**: The raw prompt sent to the provider and the completion received.

Sources: [docs/docs/tutorials/observability/index.md:89-150]()

---

## Logging & Trace Configuration

Tracing and logging behavior is controlled via `dspy.settings` and context variables.

- **`ACTIVE_CALL_ID`**: A `ContextVar` used to uniquely identify and link start/end events in callbacks across asynchronous or concurrent calls [dspy/utils/callback.py:13], managed via `_bind_active_call_id` [dspy/utils/callback_context.py:12-24].
- **Context Management**: Use `dspy.context(callbacks=...)` or `dspy.configure(callbacks=...)` to manage how telemetry is collected [tests/callback/test_callback.py:14-21].
- **Compile-Time Callbacks**: Teleprompters wrap compile steps with `_with_compile_callbacks` to track optimization optimization runs [dspy/teleprompt/teleprompt.py:20-50].

### Multimodal and File Handling in Logs
For modules handling complex types, `pretty_print_history` formats these objects to avoid flooding the console:
- **Images/Audio/Video/Documents**: Displays data lengths, MIME types, or URLs [dspy/utils/inspect_history.py:51-60].

Sources: [dspy/utils/inspect_history.py:51-66](), [dspy/utils/callback.py:13](), [dspy/utils/callback_context.py:12-24](), [dspy/teleprompt/teleprompt.py:20-50]()

---

# Page: External Framework Integration

# External Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.internal_dspyai/internals/build-and-release.md](.github/.internal_dspyai/internals/build-and-release.md)
- [.github/.internal_dspyai/internals/release-checklist.md](.github/.internal_dspyai/internals/release-checklist.md)
- [.github/.internal_dspyai/pyproject.toml](.github/.internal_dspyai/pyproject.toml)
- [.github/.tmp/.generated-actions/run-pypi-publish-in-docker-container/action.yml](.github/.tmp/.generated-actions/run-pypi-publish-in-docker-container/action.yml)
- [docs/docs/learn/programming/mcp.md](docs/docs/learn/programming/mcp.md)
- [docs/docs/tutorials/cache/index.md](docs/docs/tutorials/cache/index.md)
- [docs/docs/tutorials/deployment/index.md](docs/docs/tutorials/deployment/index.md)
- [docs/docs/tutorials/mcp/index.md](docs/docs/tutorials/mcp/index.md)
- [dspy/__metadata__.py](dspy/__metadata__.py)
- [dspy/adapters/types/tool.py](dspy/adapters/types/tool.py)
- [dspy/clients/__init__.py](dspy/clients/__init__.py)
- [dspy/clients/cache.py](dspy/clients/cache.py)
- [dspy/clients/disk_serialization.py](dspy/clients/disk_serialization.py)
- [dspy/utils/langchain_tool.py](dspy/utils/langchain_tool.py)
- [dspy/utils/mcp.py](dspy/utils/mcp.py)
- [pyproject.toml](pyproject.toml)
- [tests/adapters/test_tool.py](tests/adapters/test_tool.py)
- [tests/clients/test_cache.py](tests/clients/test_cache.py)
- [tests/clients/test_disk_serialization.py](tests/clients/test_disk_serialization.py)
- [tests/utils/resources/mcp_server.py](tests/utils/resources/mcp_server.py)
- [tests/utils/test_langchain_tool.py](tests/utils/test_langchain_tool.py)
- [tests/utils/test_mcp.py](tests/utils/test_mcp.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document explains how DSPy integrates with external LLM frameworks and production systems, including LangChain, Optuna, Model Context Protocol (MCP), FastAPI, and MLflow. DSPy is designed to **complement** these ecosystems rather than replace them, providing adapter layers, tool converters, and async execution utilities (`dspy.asyncify`, `dspy.streamify`) that map external schemas and serving patterns into internal DSPy primitives like `dspy.Signature` and `dspy.adapters.types.tool.Tool` [dspy/adapters/types/tool.py:28-41](), [docs/docs/tutorials/deployment/index.md:3-65]().

For vector database integrations (such as Weaviate or ColBERT), see [Vector Databases & Retrieval (6.3)](). For observability and logging integrations, see [Observability & Monitoring (6.4)]().

Sources: [docs/docs/tutorials/deployment/index.md:1-65](), [dspy/adapters/types/tool.py:28-41]()

## Integration Philosophy & Bridging Natural Language to Code Entity Space

DSPy treats external frameworks as providers of infrastructure (tools, clients, tracking servers) or optimization engines (Bayesian search). The integration architecture bridges high-level natural language intent or external data representations into strict Python code entities (`Tool`, `AsyncClient`, `Module`) via explicit conversion functions.

### Natural Language Space to Code Entity Space
The following diagram maps external framework concepts and user-facing terminology to their concrete code entities within the DSPy codebase.

```mermaid
graph TD
    subgraph "Natural_Language_Intent"
        NL_Tools["External Tool Ecosystems"]
        NL_Protocol["Standardized LLM Context Protocols"]
        NL_Search["Hyperparameter & Prompt Optimization"]
        NL_Serve["REST API & Model Registry Serving"]
    end

    subgraph "Code_Entity_Space"
        LC_Tool["dspy.utils.langchain_tool:convert_langchain_tool"]
        MCP_Tool["dspy.utils.mcp:convert_mcp_tool"]
        Optuna_Opt["dspy.teleprompt.MIPROv2"]
        FastAPI_App["docs/docs/tutorials/deployment/index.md: FastAPI /predict"]
        MLflow_Log["docs/docs/tutorials/deployment/index.md: mlflow.dspy.log_model"]
    end

    NL_Tools --> LC_Tool
    NL_Protocol --> MCP_Tool
    NL_Search --> Optuna_Opt
    NL_Serve --> FastAPI_App
    NL_Serve --> MLflow_Log
```

Sources: [dspy/utils/mcp.py:30-47](), [dspy/utils/langchain_tool.py:10-47](), [docs/docs/tutorials/deployment/index.md:14-173]()

## Package Dependencies

DSPy keeps its core package lightweight by gating external framework integrations behind optional dependencies defined in `pyproject.toml` [pyproject.toml:41-53]().

| Framework / Integration | Optional Dependency String | Target Code Entity / Module | Role |
| :--- | :--- | :--- | :--- |
| **LangChain** | `langchain = ["langchain_core>=0.3.0"]` | `dspy.utils.langchain_tool` | Tool conversion from LangChain `BaseTool` [pyproject.toml:47]() |
| **Optuna** | `optuna = ["optuna>=3.4.0"]` | `dspy.teleprompt.MIPROv2` | Bayesian search for instructions and few-shot examples [pyproject.toml:48]() |
| **MCP** | `mcp = ["mcp; python_version >= '3.10'"]` | `dspy.utils.mcp` | Standardized tool access via Model Context Protocol [pyproject.toml:45]() |
| **FastAPI / Uvicorn** | External (`fastapi`, `uvicorn`) | `dspy.asyncify`, `dspy.streamify` | Lightweight REST and Server-Sent Events (SSE) serving [docs/docs/tutorials/deployment/index.md:18-85]() |
| **MLflow** | External (`mlflow>=2.18.0`) | `mlflow.dspy` | Program versioning, packaging, and model registry logs [docs/docs/tutorials/deployment/index.md:125-173]() |

Sources: [pyproject.toml:41-53](), [docs/docs/tutorials/deployment/index.md:18-173]()

## LangChain Integration

DSPy integrates with LangChain via tool conversion, enabling any `langchain_core.tools.BaseTool` to operate natively within DSPy modules like `dspy.ReAct` or `dspy.Predict` [dspy/utils/langchain_tool.py:10-21]().

### Tool Conversion Implementation
The `convert_langchain_tool` function performs the following translation steps:
1. **Schema Extraction**: It retrieves `tool.args_schema` and invokes `.model_json_schema()` to extract parameter definitions [dspy/utils/langchain_tool.py:31-32]().
2. **Type Mapping**: It maps LangChain's Pydantic-backed field schemas to Python type hints via `field.annotation` [dspy/utils/langchain_tool.py:35-38]().
3. **Async Invocation**: It wraps the LangChain tool's `.ainvoke()` method inside an asynchronous execution closure compatible with DSPy's `Tool` interface [dspy/utils/langchain_tool.py:22-27]().

Sources: [dspy/utils/langchain_tool.py:10-47](), [tests/utils/test_langchain_tool.py:15-52]()

## Model Context Protocol (MCP) Integration

DSPy supports the Model Context Protocol to interface with external MCP servers using `convert_mcp_tool` [dspy/utils/mcp.py:30]() and `dspy.adapters.types.tool.Tool` [dspy/adapters/types/tool.py:28-41]().

### Technical Workflow & Data Flow
- **Session Management**: Requires an active `mcp.ClientSession` or v2 `Client` context manager to communicate with MCP servers [tests/utils/test_mcp.py:118-148]().
- **Schema Translation**: Translates MCP `inputSchema` into DSPy argument definitions and descriptions via `convert_input_schema_to_tool_args` [dspy/utils/mcp.py:40]().
- **Result Handling**: The internal `_convert_mcp_tool_result` function normalizes `TextContent` and structured content, raising a `RuntimeError` if `is_error` is flagged by the MCP server [tests/utils/test_mcp.py:33-101]().

### MCP Data Flow Sequence

```mermaid
sequenceDiagram
    participant Predict as "dspy.Predict"
    participant Tool as "dspy.adapters.types.tool.Tool"
    participant Session as "mcp.ClientSession"
    participant Server as "mcp.server.MCPServer"

    Predict->>Tool: acall(arguments)
    Tool->>Session: call_tool(name, arguments)
    Session->>Server: JSON-RPC request
    Server-->>Session: CallToolResult
    Session-->>Tool: _convert_mcp_tool_result(result)
    Tool-->>Predict: str | list[Any] | dict[str, Any]
```

Sources: [dspy/utils/mcp.py:9-47](), [tests/utils/test_mcp.py:14-176]()

## Optuna Integration

Optuna serves as the backend engine for hyperparameter and prompt optimization within advanced DSPy teleprompters [pyproject.toml:48]().

- **MIPROv2 Integration**: `dspy.teleprompt.MIPROv2` relies on `optuna` (`optuna>=3.4.0`) to coordinate Bayesian search over discrete prompt instructions and few-shot demonstration splits [pyproject.toml:48]().
- **Trial Tracking**: During optimization rounds, DSPy programs are executed against evaluation metrics, and trial scores are recorded into Optuna `Study` instances to guide subsequent candidate generation.

Sources: [pyproject.toml:48](), [pyproject.toml:74]()

## FastAPI & MLflow Deployment Integration

Production deployment patterns for DSPy programs leverage `dspy.asyncify` and `dspy.streamify` for web servers, alongside MLflow for model registry packaging [docs/docs/tutorials/deployment/index.md:14-173]().

### FastAPI Deployment
For high-throughput HTTP services, DSPy programs can be wrapped in FastAPI endpoints using `dspy.asyncify` to manage worker thread pools (`async_max_workers`) and `dspy.streamify` for Server-Sent Events (SSE) streaming [docs/docs/tutorials/deployment/index.md:37-87]().

```python
# Conceptual FastAPI integration pattern
from fastapi import FastAPI, HTTPException
import dspy

app = FastAPI(title="DSPy Program API")
lm = dspy.LM("openai/gpt-4o-mini")
dspy.configure(lm=lm, async_max_workers=4)
dspy_program = dspy.asyncify(dspy.ChainOfThought("question -> answer"))
```

### MLflow Packaging
For version-controlled model artifacts and enterprise tracking, DSPy modules can be logged via `mlflow.dspy.log_model()` [docs/docs/tutorials/deployment/index.md:121-173](). 

> **Note**: Modules deployed with MLflow require a custom subclass inheriting from `dspy.Module` implementing a `forward()` method with keyword arguments to satisfy MLflow's signature expectations [docs/docs/tutorials/deployment/index.md:139-163]().

Sources: [docs/docs/tutorials/deployment/index.md:14-173]()

---

# Page: Model Context Protocol (MCP)

# Model Context Protocol (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflow_scripts/install_testpypi_pkg.sh](.github/workflow_scripts/install_testpypi_pkg.sh)
- [.github/workflows/build_and_release.yml](.github/workflows/build_and_release.yml)
- [.github/workflows/dependency-range.yml](.github/workflows/dependency-range.yml)
- [.github/workflows/docs-push.yml](.github/workflows/docs-push.yml)
- [.github/workflows/precommits_check.yml](.github/workflows/precommits_check.yml)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [docs/Pipfile](docs/Pipfile)
- [docs/Pipfile.lock](docs/Pipfile.lock)
- [docs/docs/learn/programming/mcp.md](docs/docs/learn/programming/mcp.md)
- [docs/docs/tutorials/mcp/index.md](docs/docs/tutorials/mcp/index.md)
- [docs/vercel.json](docs/vercel.json)
- [dspy/adapters/types/tool.py](dspy/adapters/types/tool.py)
- [dspy/utils/langchain_tool.py](dspy/utils/langchain_tool.py)
- [dspy/utils/mcp.py](dspy/utils/mcp.py)
- [scripts/bootstrap_python.sh](scripts/bootstrap_python.sh)
- [tests/adapters/test_tool.py](tests/adapters/test_tool.py)
- [tests/utils/resources/mcp_server.py](tests/utils/resources/mcp_server.py)
- [tests/utils/test_langchain_tool.py](tests/utils/test_langchain_tool.py)
- [tests/utils/test_mcp.py](tests/utils/test_mcp.py)

</details>



This page documents DSPy's integration with the Model Context Protocol (MCP), covering how MCP servers are connected, how their tools are converted to DSPy-compatible `Tool` objects via `convert_mcp_tool`, async session handling, and MCP v2 compatibility [docs/docs/tutorials/mcp/index.md:3-11](), [tests/utils/test_mcp.py:114-175]().

## Overview

The **Model Context Protocol** (MCP) is an open protocol that standardizes how applications expose tools, resources, and prompts to language models. DSPy supports MCP by bridging this protocol with its own `Tool` primitive, allowing tools defined on any MCP server to be used inside DSPy modules as if they were locally defined Python functions [docs/docs/tutorials/mcp/index.md:3-11]().

### Key Capabilities
- **Standardized Tooling**: Connect to any MCP-compatible server (local or remote) to share tools across different technical stacks [docs/docs/tutorials/mcp/index.md:3-11]().
- **One-line Conversion**: Transform MCP tool definitions into `dspy.Tool` objects using `convert_mcp_tool` [dspy/utils/mcp.py:30-47]().
- **Async Session Handling**: Supports full asynchronous execution for tool calling via `acall`. The underlying wrapper uses `mcp.ClientSession` or the MCP v2 high-level client to communicate with the server [tests/utils/test_mcp.py:114-175]().
- **MCP v2 Compatibility & Result Modes**: Native support for MCP v2 SDK features, supporting both camelCase and snake_case field styles (`is_error` / `isError`, `structured_content` / `structuredContent`), with configurable `result_mode` (`"text"` vs `"structured"`) [tests/utils/test_mcp.py:33-134]().

Sources: [docs/docs/tutorials/mcp/index.md:3-11](), [tests/utils/test_mcp.py:33-175]()

---

## Technical Architecture

The MCP integration sits within the utility layer of DSPy, acting as a factory for the `dspy.Tool` primitive. It relies on the official `mcp` Python SDK for session management and transport.

### Data Flow: MCP to DSPy
The conversion process involves mapping JSON Schema definitions from the MCP server to DSPy's internal argument tracking system, handling both low-level `ClientSession` objects and high-level MCP v2 clients.

**Diagram: MCP Tool Transformation & Execution**

```mermaid
graph TD
    subgraph "External_MCP_Environment"
        MCPSrv["MCPServer_Process\n(FastMCP)"]
        JSONSchema["JSON_Schema\n(inputSchema)"]
    end

    subgraph "dspy_utils_mcp [dspy/utils/mcp.py]"
        ConvFn["convert_mcp_tool()"]
        ResultFn["_convert_mcp_tool_result()"]
        AsyncWrap["Internal_async_func\n(session.call_tool)"]
    end

    subgraph "dspy_adapters_types_tool [dspy/adapters/types/tool.py]"
        ToolObj["Tool_Class"]
        SchemaUtil["convert_input_schema_to_tool_args()"]
    end

    subgraph "dspy_predict [dspy/predict/react.py]"
        ReAct["dspy.ReAct"]
    end

    MCPSrv --> JSONSchema
    JSONSchema --> ConvFn
    ConvFn --> SchemaUtil
    SchemaUtil --> ToolObj
    ConvFn --> AsyncWrap
    AsyncWrap --> ToolObj
    ToolObj --> ReAct
    ReAct -- "acall()" --> AsyncWrap
    AsyncWrap -- "session.call_tool()" --> MCPSrv
    MCPSrv -- "CallToolResult" --> ResultFn
    ResultFn -- "str_or_list" --> ReAct
```
Sources: [dspy/utils/mcp.py:30-47](), [dspy/adapters/types/tool.py:28-125](), [tests/utils/test_mcp.py:138-175]()

---

## Implementation Details

### Tool Conversion (`convert_mcp_tool`) and MCP v2 Compatibility
The primary entry point for integration is `convert_mcp_tool`. It takes an active `mcp.ClientSession` (or MCP v2 client) and an `mcp.types.Tool` definition to produce a `dspy.Tool` [tests/utils/test_mcp.py:114-175]().

1. **Schema Mapping**: It parses the MCP `inputSchema` into DSPy-compatible `args`, `arg_types`, and `arg_desc` [tests/utils/test_mcp.py:156-164]().
2. **Async Wrapper**: It creates a closure `func(*args, **kwargs)` that encapsulates the tool invocation logic, mapping `kwargs` directly to arguments and executing asynchronously via `acall` [tests/utils/test_mcp.py:132-133]().
3. **Result Parsing (`_convert_mcp_tool_result`)**: Handles `CallToolResult` objects across MCP SDK versions. It supports both camelCase (`isError`, `structuredContent`) and snake_case (`is_error`, `structured_content`) field representations, and provides a `result_mode` parameter supporting either `"text"` extraction or full `"structured"` JSON value preservation [tests/utils/test_mcp.py:33-93]().

Sources: [tests/utils/test_mcp.py:33-175](), [dspy/adapters/types/tool.py:24-26]()

---

## Integration with Code Entities

The following diagram maps the relationship between MCP-specific utilities and the core DSPy module system, bridging natural language intent to concrete code symbols.

**Diagram: MCP Code Entity Relationship**

```mermaid
classDiagram
    class ClientSession {
        <<mcp library>>
        +call_tool()
        +list_tools()
        +initialize()
    }

    class convert_mcp_tool {
        <<dspy.utils.mcp>>
        +convert_mcp_tool(session, tool)
    }

    class Tool {
        <<dspy.adapters.types.tool>>
        +name: str
        +func: callable
        +acall(**kwargs)
    }

    class ReAct {
        <<dspy.predict.react>>
        +tools: list[Tool]
        +forward()
    }

    class CallToolResult {
        <<mcp.types>>
        +content: list
        +isError: bool
        +structuredContent: dict
    }

    ClientSession ..> convert_mcp_tool : "Passed_to"
    convert_mcp_tool --> Tool : "Creates"
    Tool --o ReAct : "Injected_into"
    ClientSession --> CallToolResult : "Returns"
    CallToolResult ..> convert_mcp_tool : "Processed_by"
```
Sources: [dspy/utils/mcp.py:30-47](), [tests/utils/test_mcp.py:114-175](), [dspy/adapters/types/tool.py:28-125]()

---

## Usage Patterns

### 1. Initialization and Conversion (MCP v1 & v2)
To use MCP tools, you must initialize an MCP session (or high-level client in v2) and then convert the tools using `convert_mcp_tool` [tests/utils/test_mcp.py:114-175]().

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dspy.utils.mcp import convert_mcp_tool

async def setup_mcp_tools():
    server_params = StdioServerParameters(
        command="python",
        args=["tests/utils/resources/mcp_server.py"]
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            response = await session.list_tools()
            
            # Convert first MCP tool to a DSPy tool
            dspy_tool = convert_mcp_tool(session, response.tools[0])
            return dspy_tool
```
Sources: [tests/utils/test_mcp.py:138-175](), [docs/docs/tutorials/mcp/index.md:20-25]()

### 2. Error Handling
The integration includes built-in error checking. If an MCP tool returns an error (`isError=True`), DSPy raises a `RuntimeError` containing the tool's output content [tests/utils/test_mcp.py:98-101]().

### 3. Comparison with Other Tool Integrations
DSPy provides similar conversion utilities for other ecosystems, ensuring a consistent interface across different tool sources.

| Feature | MCP (`convert_mcp_tool`) | LangChain (`convert_langchain_tool`) |
|---------|-------------------------|--------------------------------------|
| **Source Entity** | `mcp.ClientSession` [tests/utils/test_mcp.py:148]() | `langchain.tools.BaseTool` [dspy/utils/langchain_tool.py:10]() |
| **Schema Source** | `tool.inputSchema` [tests/utils/test_mcp.py:156]() | `tool.args_schema` [dspy/utils/langchain_tool.py:31]() |
| **Execution Logic** | `session.call_tool` [tests/utils/test_mcp.py:153]() | `tool.ainvoke` [dspy/utils/langchain_tool.py:24]() |
| **Module Path** | `dspy/utils/mcp.py` | `dspy/utils/langchain_tool.py` |

Sources: [tests/utils/test_mcp.py:138-175](), [dspy/utils/langchain_tool.py:10-47]()

---

# Page: Development & Contributing

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflow_scripts/install_testpypi_pkg.sh](.github/workflow_scripts/install_testpypi_pkg.sh)
- [.github/workflows/build_and_release.yml](.github/workflows/build_and_release.yml)
- [.github/workflows/dependency-range.yml](.github/workflows/dependency-range.yml)
- [.github/workflows/docs-push.yml](.github/workflows/docs-push.yml)
- [.github/workflows/precommits_check.yml](.github/workflows/precommits_check.yml)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/Pipfile](docs/Pipfile)
- [docs/Pipfile.lock](docs/Pipfile.lock)
- [docs/vercel.json](docs/vercel.json)
- [dspy/utils/asyncify.py](dspy/utils/asyncify.py)
- [dspy/utils/usage_tracker.py](dspy/utils/usage_tracker.py)
- [scripts/bootstrap_python.sh](scripts/bootstrap_python.sh)
- [tests/typing/asyncify.py](tests/typing/asyncify.py)
- [tests/utils/test_usage_tracker.py](tests/utils/test_usage_tracker.py)

</details>



This document provides a high-level overview of the development workflow, testing infrastructure, documentation system, and release pipeline for contributors to the DSPy project. For detailed information on specific subsystems, refer to the child pages linked throughout this guide.

## Build System & CI/CD

DSPy uses `uv` for dependency management and package building, alongside `ruff` for linting and formatting [CONTRIBUTING.md:105-135](). The project configuration is managed in `pyproject.toml` [pyproject.toml:1-193](). Continuous integration is driven by GitHub Actions workflows that handle linting, type-checking (`ty`), and multi-platform test suites across Python versions [ .github/workflows/run_tests.yml:1-184]().

**pyproject.toml and CI Pipeline Structure**
```mermaid
graph LR
    subgraph "Code Entity Space"
        PT["pyproject.toml"]
        RFF["ruff (lint/format)"]
        TY["ty check"]
        GH["GitHub Actions <br/> .github/workflows/run_tests.yml"]
    end
    PT -->|Defines metadata & deps| RFF
    RFF -->|Enforced via| GH
    TY -->|Internal types| GH
```
Sources: [pyproject.toml:1-193](), [.github/workflows/run_tests.yml:1-184](), [.pre-commit-config.yaml:1-25]()

For complete details on dependency profiles, lock files, pre-commit integration, and CI jobs, see [Build System & CI/CD](#7.1).

## Testing Framework

The testing suite utilizes `pytest` with custom markers to segment unit tests, optional dependency tests (`extra`), sandboxed runtime tests (`deno`), and live LLM integration tests (`llm_call`) [.github/workflows/run_tests.yml:111-153](). Conftest fixtures and helper utilities ensure deterministic execution using mock engines or local backends.

**Testing Subsystem Architecture**
```mermaid
graph TB
    subgraph "Test Suite"
        PT["pytest tests/"]
        MK["Markers"]
    end
    subgraph "Execution Targets"
        Core["Core Tests <br/> -m 'not extra and not deno'"]
        Extra["Extra/Deno Tests <br/> -m 'extra or deno'"]
        LLM["Real LM Tests <br/> -m llm_call"]
    end
    PT --> MK
    MK --> Core
    MK --> Extra
    MK --> LLM
```
Sources: [.github/workflows/run_tests.yml:111-192](), [pyproject.toml:1-193]()

For detailed documentation on fixtures, reliability harnesses, typing tests, and pytest configuration, see [Testing Framework](#7.2).

## Documentation System

Documentation for DSPy is built using MkDocs and hosted via automated publishing pipelines. Source files in the `docs/` directory are compiled, validated for broken links, and deployed on updates to the `main` branch [.github/workflows/docs-push.yml:1-52]().

**Documentation Deployment Pipeline**
```mermaid
graph LR
    subgraph "Documentation Stack"
        Src["docs/ directory"]
        MKD["MkDocs / Zensical"]
        CI["GitHub Actions <br/> .github/workflows/docs-push.yml"]
        Pub["dspy.ai deployment"]
    end
    Src --> MKD
    MKD --> CI
    CI --> Pub
```
Sources: [.github/workflows/docs-push.yml:1-52](), [docs/Pipfile:1-19]()

For instructions on local documentation building, API reference generation, and version publishing, see [Documentation System](#7.3).

## Package Metadata & Release Process

Releases are managed through coordinated version bumps in `pyproject.toml` and metadata modules, triggered automatically via Git tags [.github/workflows/build_and_release.yml:1-158](). The publishing pipeline validates packages on TestPyPI before deploying official distributions to PyPI with trusted publishing attestations.

**Release Workflow**
```mermaid
graph TB
    subgraph "Release Pipeline"
        Tag["Git Tag Push"]
        TestPyPI["TestPyPI Validation <br/> build-and-publish-test-pypi"]
        PyPI["PyPI Publication <br/> build-and-publish-pypi"]
    end
    Tag --> TestPyPI
    TestPyPI --> PyPI
```
Sources: [.github/workflows/build_and_release.yml:1-158](), [dspy/__metadata__.py:1-8]()

For detailed release checklists, TestPyPI validation steps, and provenance tracking, see [Package Metadata & Release Process](#7.4).

## Contributing Guidelines

We welcome community contributions, bug reports, and feature requests. To get started:

1. **Find an Issue**: Look for issues labeled `good first issue` or `help wanted` [CONTRIBUTING.md:9-12]().
2. **Set Up Your Environment**: Fork the repository and install dependencies using `uv`:
   ```shell
   uv venv --python 3.10
   uv sync --extra dev
   ```
   [CONTRIBUTING.md:105-133]()
3. **Format & Lint**: Ensure `pre-commit` hooks and `ruff` checks pass before committing changes [CONTRIBUTING.md:40-57]().
4. **Submit a Pull Request**: Open a pull request against the `main` branch with a clear description of your changes [CONTRIBUTING.md:88-92]().

Note that DSPy welcomes AI-assisted coding under the condition that contributors thoroughly understand every line of submitted code; fully autonomous bot contributions are not accepted [CONTRIBUTING.md:167-176]().

Sources: [CONTRIBUTING.md:1-179](), [.pre-commit-config.yaml:1-25]()

---

# Page: Build System & CI/CD

# Build System & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.internal_dspyai/internals/build-and-release.md](.github/.internal_dspyai/internals/build-and-release.md)
- [.github/.internal_dspyai/internals/release-checklist.md](.github/.internal_dspyai/internals/release-checklist.md)
- [.github/.internal_dspyai/pyproject.toml](.github/.internal_dspyai/pyproject.toml)
- [.github/.tmp/.generated-actions/run-pypi-publish-in-docker-container/action.yml](.github/.tmp/.generated-actions/run-pypi-publish-in-docker-container/action.yml)
- [.github/workflow_scripts/install_testpypi_pkg.sh](.github/workflow_scripts/install_testpypi_pkg.sh)
- [.github/workflows/build_and_release.yml](.github/workflows/build_and_release.yml)
- [.github/workflows/dependency-range.yml](.github/workflows/dependency-range.yml)
- [.github/workflows/docs-push.yml](.github/workflows/docs-push.yml)
- [.github/workflows/precommits_check.yml](.github/workflows/precommits_check.yml)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/Pipfile](docs/Pipfile)
- [docs/Pipfile.lock](docs/Pipfile.lock)
- [docs/vercel.json](docs/vercel.json)
- [dspy/__metadata__.py](dspy/__metadata__.py)
- [dspy/utils/asyncify.py](dspy/utils/asyncify.py)
- [dspy/utils/usage_tracker.py](dspy/utils/usage_tracker.py)
- [pyproject.toml](pyproject.toml)
- [scripts/bootstrap_python.sh](scripts/bootstrap_python.sh)
- [tests/typing/asyncify.py](tests/typing/asyncify.py)
- [tests/utils/test_usage_tracker.py](tests/utils/test_usage_tracker.py)
- [uv.lock](uv.lock)

</details>



This page documents the DSPy build system configuration, dependency management via `uv`, pre-commit hooks, code quality tooling, and the GitHub Actions CI/CD pipelines.

---

## Build System Configuration

DSPy uses `setuptools` as its build backend, specified within `pyproject.toml`.

[pyproject.toml:1-3]()

```toml
[build-system]
requires = ["setuptools>=77.0.1"]
build-backend = "setuptools.build_meta"
```

### Package Discovery & Bundled Assets
Package discovery targets the `dspy` package and sub-packages while omitting test suites. Additionally, package data assets such as JavaScript interpreter primitives and model metadata snapshots are explicitly bundled into wheels.

[pyproject.toml:88-97]()

| Configuration Section | Code / Target | Purpose |
| :--- | :--- | :--- |
| `[tool.setuptools.packages.find]` | `include = ["dspy", "dspy.*"]`, `exclude = ["tests", "tests.*"]` | Defines core library packages |
| `[tool.setuptools.package-data]` | `dspy = ["primitives/*.js"]`, `dspy.clients.model_metadata = ["snapshot.json.gz", "provenance.json"]` | Bundles interpreter JS code and model metadata snapshots |

Sources: [pyproject.toml:88-97]()

---

## Dependency Management & `uv`

DSPy manages dependencies through standard Python project tables and reproducible locking via `uv`.

### Core Dependencies & Optional Extras
The core runtime requires packages like `pydantic`, `diskcache`, `regex`, `orjson`, and `gepa`. Optional extras enable backend providers or runtime extensions without bloating core installs.

[pyproject.toml:23-53]()

*   **Core Dependencies**: Packages like `pydantic>=2.11.0`, `diskcache>=5.6.0`, `gepa==0.1.4`, and `json-repair>=0.54.2` are declared under `[project].dependencies`. [pyproject.toml:23-39]()
*   **Optional Extras**: Integrations and capabilities are separated into optional groups such as `openai`, `anthropic`, `weaviate`, `mcp`, `deno`, `langchain`, `optuna`, and `litellm`. [pyproject.toml:41-53]()
*   **Development & Testing Groups**: Development environments utilize `dev`, `test_extras`, and `dependency-groups` (including `dspy-interpreters`). [pyproject.toml:54-82]()

Sources: [pyproject.toml:23-82](), [uv.lock:1-16]()

---

## Development Workflow & Code Quality

DSPy enforces code style and static checks using `ruff`, internal type checks via `ty`, and `pre-commit` hooks.

### Pre-Commit Hooks & Linting
The `.pre-commit-config.yaml` file defines local and remote hooks executed prior to commits.

[.pre-commit-config.yaml:1-33]()

**Diagram: Build Toolchain to Code Entity Space**
```mermaid
graph TD
    Developer["DeveloperWorkingTree"] -->|git commit| PreCommit["PreCommitHook [.pre-commit-config.yaml:1-34]"]
    
    subgraph "Code Entity Space"
        PreCommit -->|ruff --fix-only| RuffLint["RuffLintEngine [pyproject.toml:151-190]"]
        PreCommit -->|uv run --locked --extra dev ty check| TyCheck["TyTypeChecker [pyproject.toml:133-144]"]
        PreCommit -->|check-yaml / check-toml| PreCommitHooks["PreCommitHooks [.pre-commit-config.yaml:24-34]"]
    end

    RuffLint -->|Enforce Rules| RuffRules["RuffRules:E,W,F,I,C,B,UP,N,RUF,Q [pyproject.toml:165-176]"]
    TyCheck -->|Type Verification| TyScope["TypeScope:asyncify.py,callback.py,parallelizer.py [pyproject.toml:133-144]"]
```
Sources: [pyproject.toml:133-190](), [.pre-commit-config.yaml:1-33](), [CONTRIBUTING.md:38-87]()

---

## GitHub Actions CI/CD Pipelines

Continuous integration and delivery are managed via modular GitHub Actions workflows located in `.github/workflows/`.

### Test Suites & Workflow Architecture
The main test pipeline is defined in `.github/workflows/run_tests.yml`. It runs across multiple Python versions (`3.10` through `3.15`) with jobs for workflow linting, fix checks, core tests, extra tests, and MCP v2 compatibility.

[.github/workflows/run_tests.yml:1-184]()

**Diagram: CI Workflow Job Execution Graph**
```mermaid
graph TD
    Trigger["PushOrPullRequest [.github/workflows/run_tests.yml:3-8]"] --> WorkflowLint["workflow-lint [run_tests.yml:17-31]"]
    Trigger --> FixJob["fixJob [run_tests.yml:32-71]"]
    Trigger --> TestJob["testJob [run_tests.yml:72-113]"]
    Trigger --> ExtraTest["extraTestJob [run_tests.yml:114-153]"]
    Trigger --> McpTest["mcpV2TestJob [run_tests.yml:154-181]"]

    subgraph "Code Entity Space"
        WorkflowLint -->|Run zizmor & actionlint| LintActions["ZizmorAndActionlint"]
        FixJob -->|Ruff Check & ty check| RuffAndTy["RuffCheckAndTyCheck"]
        TestJob -->|Pytest Core Suites| PytestCore["PytestCoreTests"]
        ExtraTest -->|Pytest Deno & Extras| PytestExtras["PytestDenoAndExtras"]
        McpTest -->|Pytest MCP v2| PytestMcp["PytestMcpV2"]
    end
```
Sources: [.github/workflows/run_tests.yml:1-184]()

### Release and Publishing Pipeline
Releases are handled by `.github/workflows/build_and_release.yml`, triggered upon pushing a git tag. It builds binary wheels, runs validation via `twine check`, and publishes to TestPyPI and PyPI using trusted publishing (OIDC).

[.github/workflows/build_and_release.yml:1-157]()

Sources: [.github/workflows/build_and_release.yml:1-157](), [dspy/__metadata__.py:1-8]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/clients/test_backend_capabilities.py](tests/clients/test_backend_capabilities.py)
- [tests/clients/test_engine_errors.py](tests/clients/test_engine_errors.py)
- [tests/clients/test_engine_failure_lifecycle.py](tests/clients/test_engine_failure_lifecycle.py)
- [tests/clients/test_gauntlet_followups.py](tests/clients/test_gauntlet_followups.py)
- [tests/clients/test_lm15_adaptations_and_timeouts.py](tests/clients/test_lm15_adaptations_and_timeouts.py)
- [tests/clients/test_lm_call_contract.py](tests/clients/test_lm_call_contract.py)
- [tests/clients/test_lm_engine_execution.py](tests/clients/test_lm_engine_execution.py)
- [tests/clients/test_prompt_cache.py](tests/clients/test_prompt_cache.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/mock_interpreter.py](tests/mock_interpreter.py)
- [tests/reliability/README.md](tests/reliability/README.md)
- [tests/reliability/complex_types/generated/test_many_types_1/inputs/input1.json](tests/reliability/complex_types/generated/test_many_types_1/inputs/input1.json)
- [tests/reliability/complex_types/generated/test_many_types_1/inputs/input2.json](tests/reliability/complex_types/generated/test_many_types_1/inputs/input2.json)
- [tests/reliability/complex_types/generated/test_many_types_1/program.py](tests/reliability/complex_types/generated/test_many_types_1/program.py)
- [tests/reliability/complex_types/generated/test_many_types_1/schema.json](tests/reliability/complex_types/generated/test_many_types_1/schema.json)
- [tests/reliability/complex_types/generated/test_nesting_1/inputs/input1.json](tests/reliability/complex_types/generated/test_nesting_1/inputs/input1.json)
- [tests/reliability/complex_types/generated/test_nesting_1/inputs/input2.json](tests/reliability/complex_types/generated/test_nesting_1/inputs/input2.json)
- [tests/reliability/complex_types/generated/test_nesting_1/program.py](tests/reliability/complex_types/generated/test_nesting_1/program.py)
- [tests/reliability/complex_types/generated/test_nesting_1/schema.json](tests/reliability/complex_types/generated/test_nesting_1/schema.json)
- [tests/reliability/complex_types/generated/test_nesting_2/inputs/input1.json](tests/reliability/complex_types/generated/test_nesting_2/inputs/input1.json)
- [tests/reliability/complex_types/generated/test_nesting_2/program.py](tests/reliability/complex_types/generated/test_nesting_2/program.py)
- [tests/reliability/complex_types/generated/test_nesting_2/schema.json](tests/reliability/complex_types/generated/test_nesting_2/schema.json)
- [tests/reliability/conftest.py](tests/reliability/conftest.py)
- [tests/reliability/reliability_conf.yaml](tests/reliability/reliability_conf.yaml)
- [tests/reliability/test_pydantic_models.py](tests/reliability/test_pydantic_models.py)
- [tests/reliability/utils.py](tests/reliability/utils.py)
- [tests/test_utils/server/__init__.py](tests/test_utils/server/__init__.py)

</details>



## Purpose and Scope

This document details DSPy's testing infrastructure, including test suite organization, `conftest` fixtures, model mocks, pytest markers (`llm_call`, `extra`, `deno`, `reliability`), the multi-model reliability test harness, and sandboxed interpreter testing (`MockInterpreter` and pooled Deno/Python interpreters). For information about build systems, dependency management via `uv`, and release processes, see [Build System & CI/CD](7.1). For documentation practices, see [Documentation System](7.3).

**Sources:** `[tests/conftest.py:1-181](), [tests/reliability/README.md:1-20]()`

---

## Test Organization

DSPy tests reside in the `tests/` directory and use `pytest` as the test runner. The test suite is categorized using pytest markers and directory hierarchies to isolate unit tests, network-dependent integration tests, multi-model reliability checks, and code execution environments.

### Test Directory Structure

```mermaid
graph TB
    TestsRoot["tests/"]
    TestsInit["tests/__init__.py"]
    ClientsDir["tests/clients/"]
    ReliabilityDir["tests/reliability/"]
    ServerDir["tests/test_utils/server/"]
    MockInterp["tests/mock_interpreter.py"]
    
    TestsRoot --> TestsInit
    TestsRoot --> ClientsDir
    TestsRoot --> ReliabilityDir
    TestsRoot --> ServerDir
    TestsRoot --> MockInterp
    
    ReliabilityDir --> ReliabilityConf["tests/reliability/reliability_conf.yaml"]
    ReliabilityDir --> ReliabilityUtils["tests/reliability/utils.py"]
    ReliabilityDir --> ReliabilityConftest["tests/reliability/conftest.py"]
    
    ServerDir --> ServerInit["tests/test_utils/server/__init__.py"]
```

**Sources:** `[tests/conftest.py:8-12](), [tests/reliability/README.md:1-20](), [tests/mock_interpreter.py:1-16]()`

---

## Pytest Configuration and Fixtures

DSPy's global test setup and environment hygiene are managed in `tests/conftest.py`.

### Key Fixtures and Hooks

| Fixture / Hook | File | Role |
|----------------|------|------|
| `propagate_dspy_logs` | `[tests/conftest.py:28-46]()` | Autouse fixture that sets `dspy` logger `propagate = True` during test execution so `caplog` can capture log records reliably across worker nodes. |
| `clear_settings` | `[tests/conftest.py:48-67]()` | Autouse fixture resetting `dspy.settings` and isolating disk/memory caches between test cases using `_close_cache`. |
| `pooled_interpreter` | `[tests/conftest.py:136-167]()` | Session/process-pooled `PythonInterpreter` fixture that restores global namespaces via `_pool_reset()` between tests, avoiding multi-second boot overheads. |
| `configure_pooled_interpreter` | `[tests/conftest.py:170-181]()` | Helper fixture providing custom tools and output fields to the pooled interpreter. |
| `pytest_addoption` | `[tests/conftest.py:75-83]()` | Registers command-line flags for skipping behaviors (`--reliability`, `--extra`, `--llm_call`, `--deno`). |
| `pytest_collection_modifyitems` | `[tests/conftest.py:90-100]()` | Automatically skips tests carrying specific marker keywords unless the corresponding CLI flag is passed. |

**Sources:** `[tests/conftest.py:28-181]()`

---

## Test Categories and Markers

DSPy uses pytest markers to partition the suite into focused execution domains.

```mermaid
graph LR
    AllTests["pytest suite"]
    Standard["Standard unit tests<br/>(no flags required)"]
    Reliability["reliability marker<br/>(-m reliability)"]
    LLMCall["llm_call marker<br/>(-m llm_call)"]
    Deno["deno marker<br/>(-m deno)"]
    Extra["extra marker<br/>(-m extra)"]

    AllTests --> Standard
    AllTests --> Reliability
    AllTests --> LLMCall
    AllTests --> Deno
    AllTests --> Extra

    Standard --> Unit["Offline logic, prompts,<br/>adapters, and pure functions"]
    Reliability --> MultiModel["Multi-model validation<br/>with LLM judge grading"]
    LLMCall --> LiveAPI["Live network calls to remote<br/>or containerized LMs"]
    Deno --> Sandbox["Code execution engines<br/>(PythonInterpreter / Deno)"]
    Extra --> OptionalDeps["Optional dependency integrations"]
```

### Marker Definitions
- **`reliability`**: Multi-model evaluation tests checking adapter and structured generation robustness against an LLM judge (`[tests/reliability/test_pydantic_models.py:10]()`).
- **`llm_call`**: Integration tests performing real network interactions with language models.
- **`deno`**: Tests exercising the `PythonInterpreter` or Deno subprocess runtimes (`[tests/conftest.py:109-115]()`).
- **`extra`**: Tests requiring optional third-party packages.

**Sources:** `[tests/conftest.py:19-20](), [tests/reliability/test_pydantic_models.py:10]()`

---

## Reliability and Judge Infrastructure

The reliability test harness (`tests/reliability/`) runs DSPy programs across a comprehensive suite of models (`MODEL_LIST` in `[tests/reliability/conftest.py:10-25]()`) and grades outputs using an LLM judge configuration defined in `[tests/reliability/reliability_conf.yaml]().`

### Natural Language to Code Entity Mapping: Reliability Test Harness

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLGuideline["'The answer should be Paris'"]
        NlOutput["'Paris, France'"]
        JudgeDecision["'correct: True, justification: ...'"]
    end

    subgraph "Code Entity Space (tests/reliability/utils.py)"
        AssertFn["assert_program_output_correct()"]
        JudgeProg["_get_judge_program()"]
        JudgeSig["JudgeSignature class"]
        ConfigMgr["judge_dspy_configuration()"]
    end

    NLGuideline --> JudgeSig
    NlOutput --> JudgeSig
    JudgeSig --> JudgeProg
    JudgeProg --> JudgeDecision
    ConfigMgr --> AssertFn
    AssertFn --> JudgeProg
```

### Key Reliability Functions and Classes
- **`assert_program_output_correct`**: Compares `program_output` against natural language `grading_guidelines` using a configured judge model (`[tests/reliability/utils.py:15-41]()`).
- **`JudgeSignature`**: A `dspy.Signature` defining `program_input`, `program_output`, and `guidelines` inputs, returning a `JudgeResponse` Pydantic model (`[tests/reliability/utils.py:87-113]()`).
- **`known_failing_models`**: Decorator allowing known model capability limitations to be recorded as expected failures (`[tests/reliability/utils.py:43-62]()`).
- **`configure_model` & `pytest_runtest_makereport`**: Dynamic test parameterization and hook in `[tests/reliability/conftest.py:28-81]()` that parameterizes tests over `MODEL_LIST` and conditionally intercepts failures for known failing models (`[tests/reliability/conftest.py:70-81]()`).

**Sources:** `[tests/reliability/utils.py:15-152](), [tests/reliability/conftest.py:28-81]()`

---

## Mock Interpreters for Code Execution

To unit test code-executing modules like RLM (`dspy.RLM`) and Flex decision primitives without incurring Deno or Pyodide runtime dependencies, DSPy provides `MockInterpreter` and `MockInterpreterFactory` (`[tests/mock_interpreter.py:24-162]()`).

### Natural Language to Code Entity Mapping: Mock Interpreter Execution

```mermaid
graph TD
    subgraph "Natural Language Space"
        PromptSpec["'Execute python code and return 42'"]
        ScriptedResp["'FinalOutput(42)'"]
    end

    subgraph "Code Entity Space (tests/mock_interpreter.py)"
        MockInt["MockInterpreter class"]
        ExecMethod["execute(code, variables)"]
        RespList["self.responses queue"]
        CallHistory["self.call_history tracking"]
    end

    PromptSpec --> MockInt
    ScriptedResp --> RespList
    MockInt --> ExecMethod
    ExecMethod --> RespList
    ExecMethod --> CallHistory
```

- **`MockInterpreter`**: Implements the interpreter protocol, popping scripted responses or invoking custom `execute_fn` callbacks while recording call history (`[tests/mock_interpreter.py:24-145]()`).
- **`MockInterpreterFactory`**: Instantiates and tracks mock interpreters for tests requiring multiple isolated session objects (`[tests/mock_interpreter.py:147-162]()`).

**Sources:** `[tests/mock_interpreter.py:24-162]()`

---

## Integration Testing with OpenAI-Compatible Test Server

For testing HTTP-based language client integrations, DSPy includes a deterministic OpenAI-compatible test server fixture (`[tests/test_utils/server/__init__.py:74-96]()`).

- **`_openai_test_server`**: A session-scoped fixture spinning up a `ThreadingHTTPServer` on a background thread with an auxiliary request log path (`[tests/test_utils.py/server/__init__.py:74-87]()`).
- **`openai_test_server`**: Per-test fixture clearing request logs and yielding `(url, log_path)` (`[tests/test_utils/server/__init__.py:90-95]()`).
- **`read_test_server_request_logs`**: Parses JSONL request histories captured during HTTP calls (`[tests/test_utils/server/__init__.py:98-100]()`).

**Sources:** `[tests/test_utils/server/__init__.py:1-100]()`

---

## Testing Best Practices

1. **State Isolation**: Always rely on the autouse `clear_settings` fixture to clear memory/disk caches and restore default configurations (`[tests/conftest.py:48-67]()`).
2. **Interpreter Pooling**: Utilize `pooled_interpreter` for tests interacting with `PythonInterpreter` to prevent high process creation overhead (`[tests/conftest.py:136-167]()`).
3. **Structured Validation**: In reliability and schema tests, employ `assert_program_output_correct` alongside Pydantic models to verify robust field extractions (`[tests/reliability/utils.py:15-41]()`).
4. **Offline Mocking**: Use `MockInterpreter` for unit testing modules requiring sandboxed execution without external runtimes (`[tests/mock_interpreter.py:24-145]()`).

**Sources:** `[tests/conftest.py:48-181](), [tests/reliability/utils.py:15-41](), [tests/mock_interpreter.py:24-145]()`

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/build.yml](docs/build.yml)
- [docs/docs/api/index.md](docs/docs/api/index.md)
- [docs/docs/api/modules/index.md](docs/docs/api/modules/index.md)
- [docs/docs/getting-started/program-dont-prompt.md](docs/docs/getting-started/program-dont-prompt.md)
- [docs/docs/stylesheets/home.css](docs/docs/stylesheets/home.css)
- [docs/docs/tutorials/build_ai_program/index.md](docs/docs/tutorials/build_ai_program/index.md)
- [docs/docs/tutorials/conversation_history/index.md](docs/docs/tutorials/conversation_history/index.md)
- [docs/docs/tutorials/core_development/index.md](docs/docs/tutorials/core_development/index.md)
- [docs/docs/tutorials/index.md](docs/docs/tutorials/index.md)
- [docs/docs/tutorials/jev_decisions/index.md](docs/docs/tutorials/jev_decisions/index.md)
- [docs/docs/tutorials/optimize_ai_program/index.md](docs/docs/tutorials/optimize_ai_program/index.md)
- [docs/docs/tutorials/rl_ai_program/index.md](docs/docs/tutorials/rl_ai_program/index.md)
- [docs/hooks/fetch_stats.py](docs/hooks/fetch_stats.py)
- [docs/mkdocs.yml](docs/mkdocs.yml)
- [docs/overrides/home.html](docs/overrides/home.html)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/scripts/build_docs.py](docs/scripts/build_docs.py)
- [docs/scripts/generate_api_docs.py](docs/scripts/generate_api_docs.py)
- [docs/scripts/generate_api_summary.py](docs/scripts/generate_api_summary.py)
- [docs/scripts/publish_versioned_docs.py](docs/scripts/publish_versioned_docs.py)
- [docs/scripts/zensical_build.py](docs/scripts/zensical_build.py)
- [docs/versioning/README.md](docs/versioning/README.md)
- [docs/versioning/header.css](docs/versioning/header.css)
- [docs/versioning/header.js](docs/versioning/header.js)
- [tests/docs/test_mkdocs_links.py](tests/docs/test_mkdocs_links.py)
- [tests/docs/test_versioned_docs.py](tests/docs/test_versioned_docs.py)
- [tests/docs/test_zensical_build.py](tests/docs/test_zensical_build.py)

</details>



This page documents DSPy's MkDocs and Zensical-based documentation infrastructure, including the site structure, tutorial organization, API reference generation scripts, versioned docs publishing via Mike, and validation / link checking workflows.

## Overview

DSPy uses **MkDocs** and **Zensical** to generate documentation hosted at [dspy.ai](https://dspy.ai/). The documentation system consists of:

- **Hand-written guides** in `docs/docs/` covering concepts, tutorials, and production patterns [docs/mkdocs.yml:9]().
- **Auto-generated API reference** from source code docstrings using `mkdocstrings` and generation scripts [docs/requirements.txt:6-7](), [docs/scripts/generate_api_docs.py:1-91]().
- **Versioned documentation publishing** via `mike` and release scripts [docs/requirements.txt:10-11](), [docs/scripts/build_docs.py:1-43](), [docs/scripts/publish_versioned_docs.py:1-68]().
- **Build and validation scripts** for automating API documentation, removing source maps, scoping root-relative URLs, and validating release sites [docs/scripts/build_docs.py:81-167]().

**Sources:** [docs/mkdocs.yml:1-11](), [docs/requirements.txt:1-13](), [docs/scripts/build_docs.py:1-50]()

## Documentation Architecture & Pipeline

The documentation pipeline manages source files, API extraction, Zensical rendering, versioned snapshots via Mike, and release validation.

### Data Flow Diagram
Title: "Documentation Generation Pipeline"
```mermaid
graph TB
    subgraph "Documentation_Source_Space"
        MD["Markdown Files<br/>docs/docs/*.md"]
        NB["Jupyter Notebooks<br/>docs/docs/*.ipynb"]
        SRC["Python Source Code<br/>dspy/*.py"]
    end
    
    subgraph "Processing_Logic"
        GenAPI["generate_api_docs.py"]
        MkDocstrings["mkdocstrings-python"]
        ZensicalBuild["zensical_build.py"]
    end
    
    subgraph "Build_and_Publish_System"
        BuildDocs["build_docs.py"]
        PublishDocs["publish_versioned_docs.py"]
        Mike["Mike Version Store"]
    end
    
    subgraph "Output_Space"
        Site["Static Site<br/>dspy.ai"]
        LLMs["llms.txt"]
    end
    
    MD --> ZensicalBuild
    NB --> ZensicalBuild
    SRC --> GenAPI
    GenAPI --> MD
    MD --> MkDocstrings
    MkDocstrings --> ZensicalBuild
    ZensicalBuild --> BuildDocs
    BuildDocs --> PublishDocs
    PublishDocs --> Mike
    Mike --> Site
    ZensicalBuild --> LLMs
```

**Sources:** [docs/mkdocs.yml:1-10](), [docs/scripts/generate_api_docs.py:1-91](), [docs/scripts/build_docs.py:1-171](), [docs/scripts/publish_versioned_docs.py:1-68](), [docs/scripts/zensical_build.py:1-120]()

## API Reference Generation

The API reference combines manual structure with automated docstring extraction.

### Automated Documentation Scripts
The build process uses scripts located in `docs/scripts/`:

1. **`generate_api_docs.py`**: Iterates through the `API_MAPPING` dictionary to generate Markdown files for core classes and functions [docs/scripts/generate_api_docs.py:10-92]().
    * It uses `get_module_contents` to discover public members from the `dspy` package via `inspect.getmembers` [docs/scripts/generate_api_docs.py:110-127]().
    * It filters out private and dunder methods (except `__call__`) using `should_document_method` [docs/scripts/generate_api_docs.py:98-107]().
    * It outputs `mkdocstrings` blocks (`::: dspy.Predict`) with options like `show_source: true`, `docstring_style: google`, and explicit public methods inclusion [docs/scripts/generate_api_docs.py:130-165]().

### Code Entity to Documentation Mapping

| Category | Source Entities (`dspy.*`) | Target Documentation Path |
| :--- | :--- | :--- |
| **Models** | `dspy.LM`, `dspy.Embedder` | `docs/api/models/` |
| **Modules** | `dspy.Predict`, `dspy.ChainOfThought`, `dspy.ReAct`, `dspy.ReActV2` | `docs/api/modules/` |
| **Optimizers** | `dspy.MIPROv2`, `dspy.BootstrapFewShot`, `dspy.GEPA`, `dspy.COPRO` | `docs/api/optimizers/` |
| **Primitives** | `dspy.Example`, `dspy.History`, `dspy.Prediction`, `dspy.Tool` | `docs/api/primitives/` |
| **Signatures** | `dspy.Signature`, `dspy.InputField`, `dspy.OutputField` | `docs/api/signatures/` |

**Sources:** [docs/scripts/generate_api_docs.py:10-92](), [docs/scripts/generate_api_docs.py:130-165]()

## Versioned Docs Publishing & Release Scripts

Documentation versioning is managed via `mike` and helper automation scripts in `docs/scripts/`.

### Key Scripts and Functions
- **`build_docs.py`**: Handles building Current or immutable documentation release snapshots.
  - `release_version(value)`: Validates that release versions follow `X.Y.Z` semantics and are at or after version `3.0.0` [docs/scripts/build_docs.py:38-42]().
  - `patched_config(config, identifier, ...)`: Dynamically patches `site_url`, `edit_uri`, and sets the version provider to `mike` [docs/scripts/build_docs.py:57-78]().
  - `remove_source_maps(site)`: Cleans up browser source maps after Zensical minification [docs/scripts/build_docs.py:81-94]().
  - `scope_root_relative_urls(site, identifier)`: Ensures hand-authored root-relative links stay within the selected version [docs/scripts/build_docs.py:118-133]().
- **`publish_versioned_docs.py`**: Publishes prebuilt documentation sites through Zensical's Mike version store.
  - `version_tuple(version)`: Parses release versions into comparison tuples, handling prerelease phases (`a`, `b`, `rc`) [docs/scripts/publish_versioned_docs.py:61-68]().
  - `monotonic_aliases(...)`: Prevents a delayed older patch release from moving a minor alias backward [docs/scripts/publish_versioned_docs.py:129-143]().

### Version Publishing Flow
Title: "Versioned Documentation Publishing Workflow"
```mermaid
graph LR
    subgraph "Release_Trigger"
        Tag["Git Tag / Release Event"]
    end

    subgraph "Build_Scripts"
        Build["build_docs.py<br/>release_version() / patched_config()"]
        Zensical["zensical_build.py"]
    end

    subgraph "Publishing_Scripts"
        Publish["publish_versioned_docs.py<br/>version_tuple() / monotonic_aliases()"]
        Mike["Mike Version Store<br/>version-docs Branch"]
    end

    subgraph "Verification"
        Validate["validate_release_site()"]
    end

    Tag --> Build
    Build --> Zensical
    Zensical --> Validate
    Validate --> Publish
    Publish --> Mike
```

**Sources:** [docs/scripts/build_docs.py:38-167](), [docs/scripts/publish_versioned_docs.py:61-143](), [tests/docs/test_versioned_docs.py:70-119]()

## Link Checking and Testing Framework

The documentation system includes automated tests to guarantee internal and external link validity, correct URL scoping, and proper version configuration.

### Test Suite Components
- **`tests/docs/test_versioned_docs.py`**: Validates release version formatting, MkDocs config patching, source map removal, shared header asset installation, and root-relative link scoping [tests/docs/test_versioned_docs.py:70-170]().
- **`tests/docs/test_mkdocs_links.py`**: Validates that all documentation internal links resolve to valid targets, preventing broken navigation across guides and API references.
- **`tests/docs/test_zensical_build.py`**: Verifies Zensical build integration, sitemap date generation, and notebook link rewriting.

### Link Checking and Validation Flow
Title: "Documentation Testing and Validation Workflow"
```mermaid
graph TB
    subgraph "Test_Suites"
        TestVersion["test_versioned_docs.py"]
        TestLinks["test_mkdocs_links.py"]
        TestZensical["test_zensical_build.py"]
    end

    subgraph "Validation_Checks"
        Scope["scope_root_relative_urls()"]
        Validate["validate_release_site()"]
        Links["Internal Link Target Resolution"]
    end

    TestVersion --> Scope
    TestVersion --> Validate
    TestLinks --> Links
    TestZensical --> Validate
```

**Sources:** [tests/docs/test_versioned_docs.py:1-170](), [tests/docs/test_zensical_build.py:1-50]()

## Contribution Workflow

To modify or add documentation locally, contributors follow these steps:

1. **Dependency Installation**: Install dependencies using `pip` from `docs/requirements.txt` [docs/README.md:27-30]().
2. **API Generation**: Run the API generation scripts to synchronize Python source code changes with the site [docs/README.md:32-36]():
   ```bash
   python scripts/generate_api_docs.py
   python scripts/generate_api_summary.py
   ```
3. **Local Preview**: Build and serve the site locally using `mkdocs` or `zensical`:
   ```bash
   mkdocs build
   mkdocs serve
   ```

**Sources:** [docs/README.md:18-54](), [docs/requirements.txt:1-13]()

---

# Page: Package Metadata & Release Process

# Package Metadata & Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.internal_dspyai/internals/build-and-release.md](.github/.internal_dspyai/internals/build-and-release.md)
- [.github/.internal_dspyai/internals/release-checklist.md](.github/.internal_dspyai/internals/release-checklist.md)
- [.github/.internal_dspyai/pyproject.toml](.github/.internal_dspyai/pyproject.toml)
- [.github/.tmp/.generated-actions/run-pypi-publish-in-docker-container/action.yml](.github/.tmp/.generated-actions/run-pypi-publish-in-docker-container/action.yml)
- [.github/actions/pypi-publish/Dockerfile](.github/actions/pypi-publish/Dockerfile)
- [.github/actions/pypi-publish/action.yml](.github/actions/pypi-publish/action.yml)
- [dspy/__metadata__.py](dspy/__metadata__.py)
- [dspy/_vendor/lm15-provenance.txt](dspy/_vendor/lm15-provenance.txt)
- [dspy/_vendor/lm15/_version.py](dspy/_vendor/lm15/_version.py)
- [dspy/_vendor/lm15/providers/anthropic.py](dspy/_vendor/lm15/providers/anthropic.py)
- [dspy/_vendor/lm15/providers/async_base.py](dspy/_vendor/lm15/providers/async_base.py)
- [dspy/_vendor/lm15/providers/base.py](dspy/_vendor/lm15/providers/base.py)
- [dspy/_vendor/lm15/providers/gemini.py](dspy/_vendor/lm15/providers/gemini.py)
- [dspy/_vendor/lm15/providers/openai.py](dspy/_vendor/lm15/providers/openai.py)
- [dspy/_vendor/lm15/vet.py](dspy/_vendor/lm15/vet.py)
- [pyproject.toml](pyproject.toml)
- [tests/clients/test_lm15_rc3_integration.py](tests/clients/test_lm15_rc3_integration.py)
- [uv.lock](uv.lock)

</details>



This page explains DSPy's package metadata structure, version management, build-and-release workflows, TestPyPI validation, trusted publishing via OIDC, and vendoring provenance for bundled subsystems like `lm15`.

Sources: [pyproject.toml:1-11](), [dspy/__metadata__.py:1-8]()

---

## 1. Package Metadata Architecture & Version Sync

DSPy maintains canonical package metadata across runtime modules and build configuration files. Version synchronization relies on explicit marker comments that allow automated release pipelines to update package identities without heavy AST parsing.

The authoritative runtime version and name are defined in `dspy/__metadata__.py` [dspy/__metadata__.py:1-8](). These variables are imported directly into the package root `dspy/__init__.py`, enabling programmatic inspection via `dspy.__version__`. Parallel metadata fields reside in `pyproject.toml` [pyproject.toml:5-22]() for the build backend (`setuptools.build_meta`) [pyproject.toml:1-3]().

### Metadata Substitution Mechanism

Both `pyproject.toml` [pyproject.toml:8-11]() and `dspy/__metadata__.py` [dspy/__metadata__.py:1-4]() utilize marker comments (`#replace_package_name_marker` and `#replace_package_version_marker`) to flag substitution points for release automation scripts.

**Diagram: Metadata Substitution and Code Entity Mapping**
```mermaid
flowchart TD
  subgraph NaturalLanguageSpace ["Metadata and Version Concepts"]
    A["Package Release Tag"] --> B["Version String (3.4.1)"]
  end

  subgraph CodeEntitySpace ["Code Files & Markers"]
    C["pyproject.toml\n#replace_package_name_marker\nname=\"dspy\"\n#replace_package_version_marker\nversion=\"3.4.1\""]
    D["dspy/__metadata__.py\n#replace_package_name_marker\n__name__=\"dspy\"\n#replace_package_version_marker\n__version__=\"3.4.1\""]
  end

  B --> C
  B --> D
  C --> E["setuptools.build_meta"]
  D --> F["dspy.__version__ (Runtime)"]

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [dspy/__metadata__.py:1-8](), [pyproject.toml:1-22]()

---

## 2. Published Packages & Compatibility Shims

DSPy distributes artifacts across primary and auxiliary registry namespaces to maintain backward compatibility for legacy installations.

| Package Identifier | Target Registry | Build Configuration Source | Role & Purpose |
|---|---|---|---|
| `dspy` | PyPI | `pyproject.toml` [pyproject.toml:9]() | Primary framework distribution containing core modules, optimizers, and engine integrations. |
| `dspy-ai` | PyPI | `.github/.internal_dspyai/pyproject.toml` [.github/.internal_dspyai/pyproject.toml:3]() | Thin compatibility alias depending on `dspy>=3.4.1` [.github/.internal_dspyai/pyproject.toml:14](). |
| `dspy-ai-test-isaac` | TestPyPI | `pyproject.toml` (modified) | Pre-release validation artifact used during CI/CD staging checks. |

The compatibility shim `dspy-ai` is managed via a dedicated project file at `.github/.internal_dspyai/pyproject.toml` [.github/.internal_dspyai/pyproject.toml:1-22](), ensuring users fetching legacy package names are seamlessly routed to modern DSPy versions.

Sources: [pyproject.toml:9](), [.github/.internal_dspyai/pyproject.toml:1-22]()

---

## 3. Dependency Management & Build Configuration

The build system is anchored by `pyproject.toml` [pyproject.toml:1-3](), which declares `setuptools>=77.0.1` as the build requirement and `setuptools.build_meta` as the build backend. 

### Core and Optional Dependencies

Core dependencies required for runtime execution are specified under `[project.dependencies]` [pyproject.toml:23-39]():
- Pydantic validation (`pydantic>=2.11.0`) [pyproject.toml:29]()
- Serialization and caching (`orjson>=3.9.0`, `diskcache>=5.6.0`, `cloudpickle>=3.1.2`) [pyproject.toml:25,32,36]()
- HTTP and transport handling (`requests>=2.31.0`, `certifi>=2026.10.19`, `anyio`) [pyproject.toml:27,28,34]()
- Optimization primitives (`gepa==0.1.4`) [pyproject.toml:38]()

Optional feature groups (`[project.optional-dependencies]` [pyproject.toml:41-77]()) provide integrations for model providers (`openai`, `anthropic`, `litellm`), vector databases (`weaviate`), execution runtimes (`deno`), and evaluation frameworks (`optuna`, `numpy`).

Sources: [pyproject.toml:1-97]()

---

## 4. Vendoring Provenance (`lm15`)

DSPy vendors the `lm15` model client provider stack under `dspy/_vendor/lm15` to guarantee deterministic execution contracts across model backends. Provenance metadata is tracked explicitly in `dspy/_vendor/lm15-provenance.txt` [dspy/_vendor/lm15-provenance.txt:1-8]().

### Provenance Tracking Data

The vendored upstream source parameters captured in `dspy/_vendor/lm15-provenance.txt` include:
- **Upstream Repository:** `https://github.com/cmpnd-ai/lm15-python.git` [dspy/_vendor/lm15-provenance.txt:1]()
- **Version & Commit:** `version=2.2.0`, `commit=60c20d15dd29e1ff94e3d75ced147a0ae73feaa3` [dspy/_vendor/lm15-provenance.txt:2-3]()
- **Contract & Split Hashes:** `contract=9d8e1cecd30387e04b129f168ab156c04adf9745` [dspy/_vendor/lm15-provenance.txt:4]()

### Package Data Inclusions

To ensure wheels include all required non-Python assets and typing markers, `pyproject.toml` explicitly configures `[tool.setuptools.package-data]` [pyproject.toml:93-97]() for model metadata snapshots, vendor licenses, and type stubs.

**Diagram: Vendoring Provenance and Package Inclusion Flow**
```mermaid
flowchart TD
  subgraph NaturalLanguageSpace ["Upstream Subsystem Management"]
    A["Upstream lm15-python Repository"] --> B["Upstream Commit Tag (v2.2.0)"]
  end

  subgraph CodeEntitySpace ["Vendored Files & Build Data"]
    C["dspy/_vendor/lm15-provenance.txt\nsource=... \nversion=2.2.0\ncommit=60c20d15..."]
    D["dspy/_vendor/lm15/\n(_version.py = 2.2.0)"]
    E["pyproject.toml\n[tool.setuptools.package-data]\n\"dspy._vendor\" = [...]"]
  end

  B --> C
  C --> D
  D --> E
  E --> F["Generated Distribution Wheel"]

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [dspy/_vendor/lm15-provenance.txt:1-8](), [dspy/_vendor/lm15/_version.py:1-3](), [pyproject.toml:93-97]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/evaluation/EvaluationResult.md](docs/docs/api/evaluation/EvaluationResult.md)
- [docs/docs/api/experimental/Citations.md](docs/docs/api/experimental/Citations.md)
- [docs/docs/api/experimental/Document.md](docs/docs/api/experimental/Document.md)
- [docs/docs/api/primitives/Code.md](docs/docs/api/primitives/Code.md)
- [docs/docs/api/primitives/ToolCalls.md](docs/docs/api/primitives/ToolCalls.md)
- [docs/docs/api/utils/disable_litellm_logging.md](docs/docs/api/utils/disable_litellm_logging.md)
- [docs/docs/api/utils/enable_litellm_logging.md](docs/docs/api/utils/enable_litellm_logging.md)
- [docs/docs/faqs.md](docs/docs/faqs.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/docs/learn/optimization/optimizers.md](docs/docs/learn/optimization/optimizers.md)
- [docs/docs/learn/optimization/overview.md](docs/docs/learn/optimization/overview.md)
- [docs/docs/roadmap.md](docs/docs/roadmap.md)
- [dspy/__init__.py](dspy/__init__.py)
- [dspy/adapters/__init__.py](dspy/adapters/__init__.py)
- [dspy/adapters/types/__init__.py](dspy/adapters/types/__init__.py)
- [dspy/core/__init__.py](dspy/core/__init__.py)
- [dspy/core/types.py](dspy/core/types.py)
- [tests/clients/test_lm_direct_live.py](tests/clients/test_lm_direct_live.py)
- [tests/core/test_types.py](tests/core/test_types.py)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts essential for onboarding engineers navigating the DSPy codebase. It covers vocabulary spanning declarative Signatures, bundled `lm15` execution layers, Teleprompters, Flex modules, ReAnchor calibration, and sandboxing infrastructure.

---

## Core Concepts & Data Primitives

### Signature
A declarative specification of input/output behavior for an LM call. Rather than hardcoding prompts, a Signature defines *what* a task does.
*   **Implementation**: Inherits from `dspy.Signature` [dspy/signatures/signature.py:1-7](). Utilizes `InputField` and `OutputField` to define types and descriptions [dspy/signatures/field.py:1-10]().
*   **Metaclass**: The `SignatureMeta` metaclass parses shorthand string signatures (e.g., `"question -> answer"`) into structured class definitions [dspy/signatures/signature.py:41-51]().
*   **Code Pointers**: `dspy/signatures/signature.py`, `dspy/signatures/field.py`.

### Module
A functional unit transforming inputs into outputs based on a `Signature`. Modules encapsulate state, execution flow, and parameters.
*   **Implementation**: Inherits from `dspy.Module`.
*   **Lifecycle**: Implements `forward` or `aforward` for synchronous/asynchronous execution [dspy/predict/predict.py:1-40]().
*   **Code Pointers**: `dspy/predict/predict.py`, `dspy/propose/grounded_proposer.py`.

### Example
The primary data unit used for training, evaluation, and few-shot prompting.
*   **Implementation**: `dspy.Example`, which separates inputs from labels.
*   **Code Pointers**: `dspy/primitives/example.py`.

### lm15 (Bundled Provider Stack)
The bundled engine and model interface stack replacing legacy third-party HTTP wiring for providers like OpenAI, Anthropic, and Gemini.
*   **Contract**: Enforces a canonical `Request` -> `Response` contract supporting chat, tool calls, and structured outputs [tests/clients/test_lm_direct_live.py:32-45]().
*   **Code Pointers**: `dspy/lm15/`, `dspy/_vendor/lm15/`.

**Bridge: Natural Language Space to Code Entity Space (Core Primitives)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_TASK["User Task: 'Classify sentiment'"]
        NL_PROMPT["Ad-hoc String Prompt"]
    end

    subgraph "Code Entity Space"
        SIG["dspy.Signature('text -> sentiment')"]
        MOD["dspy.Predict(SIG)"]
        EX["dspy.Example(text=..., sentiment=...)"]
        LM15["dspy.lm15.Request / Response"]
    end

    NL_TASK -- "Defined via" --> SIG
    SIG -- "Passed to" --> MOD
    EX -- "Feeds into" --> MOD
    MOD -- "Invokes" --> LM15
```

**Sources**: [dspy/signatures/signature.py:1-51](), [dspy/signatures/field.py:1-10](), [dspy/predict/predict.py:1-40](), [tests/clients/test_lm_direct_live.py:32-45]().

---

## Adapter System

The **Adapter** translates between high-level DSPy `Module` invocations and raw `BaseLM` execution requests [dspy/adapters/base.py:34-49]().

### ChatAdapter
The default adapter for chat-based LMs, formatting interactions using section headers like `[[ ## field_name ## ]]` [dspy/adapters/chat_adapter.py:29-39]().
*   **Fallback**: Automatically falls back to `JSONAdapter` if parsing fails [dspy/adapters/chat_adapter.py:84-94]().
*   **Code Pointers**: `dspy/adapters/chat_adapter.py`.

### JSONAdapter & XMLAdapter
Adapters enforcing structured outputs using provider-native features or custom schema validation.
*   **Code Pointers**: `dspy/adapters/json_adapter.py`, `dspy/adapters/xml_adapter.py`.

### Native Types
Specialized primitive wrappers such as `Tool`, `ToolCalls`, `Code`, `Image`, `Audio`, and `BoundingBox` handled by adapters during formatting and parsing [dspy/adapters/types/__init__.py:1-11]().
*   **Code Pointers**: `dspy/adapters/types/`, `docs/docs/api/primitives/Code.md`.

**Sources**: [dspy/adapters/base.py:34-49](), [dspy/adapters/chat_adapter.py:29-39](), [dspy/adapters/types/__init__.py:1-11]().

---

## Optimization & Teleprompters

**Teleprompters** (Optimizers) tune DSPy programs (prompts, hyperparameters, or LM weights) to maximize user-defined evaluation metrics [docs/docs/learn/optimization/optimizers.md:5-10]().

### Bootstrapping
The process of executing a program with a Teacher model to generate synthetic traces. Successful execution paths validated by a metric are retained as few-shot demonstrations [docs/docs/learn/optimization/optimizers.md:46-47]().
*   **Code Pointers**: `dspy/teleprompt/bootstrap.py`.

### MIPROv2
Multi-stage Instruction Proposal and Response Optimization. Combines data-aware instruction generation via `GroundedProposer` with Bayesian optimization (Optuna) to search the prompt/demonstration space [docs/docs/learn/optimization/optimizers.md:59-60]().
*   **Code Pointers**: `dspy/teleprompt/mipro_optimizer_v2.py`, `dspy/propose/grounded_proposer.py`.

### GEPA & SIMBA
Reflective and stochastic optimizers that use language models to analyze execution trajectories, generate self-reflective rules, or optimize mini-batch parameters [docs/docs/learn/optimization/optimizers.md:61-63]().
*   **Code Pointers**: `dspy/teleprompt/gepa/gepa.py`.

### GRPO
Group Relative Policy Optimization. Used in advanced fine-tuning workflows to distill prompt-based programs into updated LM weights via reinforcement learning [docs/docs/roadmap.md:45-46]().
*   **Code Pointers**: `dspy/teleprompt/grpo_optimizer.py`.

**Sources**: [docs/docs/learn/optimization/optimizers.md:5-64](), [docs/docs/roadmap.md:45-46]().

---

## Flex Modules & Experimental Decision Types

The **Flex** subsystem provides flexible execution contexts and decision-making primitives for experimental control flows.

### Flex Subsystem
Located under `dspy/predict/flex`, it manages execution contexts (`ctx`), bridges (`bridge`), and facade patterns for advanced control flow and decision routing.
*   **Code Pointers**: `dspy/predict/flex/`.

### Experimental Decision Primitives
*   **Noul, Score, Choice**: Primitives enabling probabilistic choice selection and scoring within experimental execution blocks.
*   **ReAnchor**: Calibration mechanism ensuring decision primitives remain aligned with probability distributions across model generations.

**Bridge: Natural Language Space to Code Entity Space (Flex & Decision Routing)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_DECISION["User Query: 'Should we search or answer directly?'"]
    end

    subgraph "Code Entity Space"
        FLEX["dspy.predict.flex.Flex"]
        CHOICE["dspy.predict.flex.Choice"]
        REANCHOR["ReAnchor Calibration Layer"]
        LM_ENGINE["dspy.lm15.Request"]
    end

    NL_DECISION -- "Evaluated via" --> FLEX
    FLEX -- "Instantiates" --> CHOICE
    CHOICE -- "Calibrated by" --> REANCHOR
    REANCHOR -- "Dispatches" --> LM_ENGINE
```

**Sources**: `dspy/predict/flex/`, `dspy/__init__.py`.

---

## Execution, Sandboxing & RLM

### PythonInterpreter
A secure execution environment for running code generated by LMs (e.g., `ProgramOfThought`).
*   **Technology**: Uses **Deno** and **Pyodide** (WASM) sandbox bundles to isolate execution from the host filesystem and network [dspy/primitives/python_interpreter.py:97-103]().
*   **Communication**: Communicates via **JSON-RPC 2.0** over standard input/output streams [dspy/primitives/python_interpreter.py:60-85]().
*   **Code Pointers**: `dspy/primitives/python_interpreter.py`.

### RLM (Recursive Language Model)
A REPL-driven recursive reasoning module allowing models to execute code iteratively, inspect intermediate outputs, and refine reasoning paths.
*   **Code Pointers**: `dspy/primitives/rlm.py`.

**Sources**: [dspy/primitives/python_interpreter.py:60-103](), `dspy/primitives/rlm.py`.

---

## Evaluation & Technical Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Evaluate** | Utility class for running a DSPy program over a dataset and computing scores with multi-threading support. | `dspy/evaluate/evaluate.py` |
| **Metric** | A user-defined function scoring `(gold_example, prediction)` pairs to guide optimizers. | `dspy/teleprompt/mipro_optimizer_v2.py` |
| **Trace** | A recorded log of input/output interactions for every module during program execution. | `dspy/teleprompt/bootstrap.py` |
| **rollout_id** | An integer differentiator for request caching, forcing cache bypass when temperature > 0. | `dspy/clients/lm.py` |
| **request_cache** | Internal subsystem caching LM responses to minimize latency and API cost. | `dspy/clients/lm.py` |

**Sources**: `dspy/evaluate/evaluate.py`, `dspy/teleprompt/mipro_optimizer_v2.py`, `dspy/clients/lm.py`.