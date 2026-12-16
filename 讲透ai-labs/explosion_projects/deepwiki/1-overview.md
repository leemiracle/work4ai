<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/projects · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/update_docs.py](.github/update_docs.py)
- [README.md](README.md)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/ner_conll03/README.md](benchmarks/ner_conll03/README.md)
- [benchmarks/parsing_penn_treebank/README.md](benchmarks/parsing_penn_treebank/README.md)
- [benchmarks/speed/README.md](benchmarks/speed/README.md)
- [benchmarks/textcat_architectures/README.md](benchmarks/textcat_architectures/README.md)
- [experimental/coref/README.md](experimental/coref/README.md)
- [experimental/coref/project.yml](experimental/coref/project.yml)
- [experimental/ner_spancat_compare/README.md](experimental/ner_spancat_compare/README.md)
- [experimental/ner_spancat_compare/project.yml](experimental/ner_spancat_compare/project.yml)
- [integrations/fastapi/README.md](integrations/fastapi/README.md)
- [integrations/ray/README.md](integrations/ray/README.md)
- [integrations/streamlit/README.md](integrations/streamlit/README.md)
- [integrations/wandb/README.md](integrations/wandb/README.md)
- [pipelines/floret_wiki_oscar_vectors/README.md](pipelines/floret_wiki_oscar_vectors/README.md)
- [pipelines/floret_wiki_oscar_vectors/project.yml](pipelines/floret_wiki_oscar_vectors/project.yml)
- [projects.jsonl](projects.jsonl)
- [tutorials/nel_emerson/README.md](tutorials/nel_emerson/README.md)
- [tutorials/ner_drugs/README.md](tutorials/ner_drugs/README.md)
- [tutorials/ner_tweets/README.md](tutorials/ner_tweets/README.md)
- [tutorials/ner_tweets/project.yml](tutorials/ner_tweets/project.yml)

</details>



This document provides a comprehensive overview of the spaCy Projects repository, which is a collection of **Weasel Project Templates** for end-to-end NLP workflows. The repository serves as a template library containing production-ready pipelines, educational tutorials, third-party integrations, performance benchmarks, and experimental projects for the spaCy ecosystem.

For detailed information about the Weasel framework that orchestrates these templates, see [Weasel Framework](#2). For specific project categories and their implementations, see [Project Categories](#3). For comprehensive performance evaluation systems, see [Speed Benchmarking System](#4).

## Repository Architecture

The repository is structured around a template management infrastructure that supports automated testing, documentation generation, and project cataloging across four main categories of NLP project templates.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Template Management Infrastructure"
        WF["weasel CLI<br/>Project Orchestration"]
        RT["run-tests.sh<br/>CI/CD Testing"]
        UD[".github/update_*.py<br/>Documentation Scripts"]
        PC["projects.jsonl<br/>Template Catalog"]
    end
    
    subgraph "Template Categories"
        BE["benchmarks/<br/>Performance Evaluation"]
        TU["tutorials/<br/>Educational Examples"]
        IN["integrations/<br/>Third-party Tools"]
        PI["pipelines/<br/>Production Templates"]
        EX["experimental/<br/>Research Projects"]
    end
    
    subgraph "Core Infrastructure Files"
        PY["project.yml<br/>Template Configuration"]
        CF["config.cfg<br/>spaCy Configuration"]
        SC["scripts/<br/>Processing Logic"]
        AS["assets/<br/>Data & Models"]
    end
    
    WF --> BE
    WF --> TU
    WF --> IN
    WF --> PI
    WF --> EX
    
    RT --> WF
    UD --> PC
    PC --> BE
    PC --> TU
    PC --> IN
    PC --> PI
    PC --> EX
    
    PY --> WF
    CF --> WF
    SC --> WF
    AS --> WF
```

Sources: [README.md:1-79](), [projects.jsonl:1-58]()

### Template Lifecycle Management System

```mermaid
graph TD
    subgraph "Template Creation"
        TC["Template Creator"] --> PYC["project.yml<br/>Commands & Workflows"]
        PYC --> ASC["assets:<br/>Data Sources"]
        PYC --> CMC["commands:<br/>Executable Steps"]
        PYC --> WFC["workflows:<br/>Step Sequences"]
    end
    
    subgraph "Automated Management"
        UPJ["update_projects_jsonl.py"] --> CAT["projects.jsonl<br/>Master Catalog"]
        UPC["update_category_docs.py"] --> CRM["Category README.md<br/>Auto-generated Lists"]
        UPD["update_docs.py"] --> ARM["project_document()<br/>Auto-generated Docs"]
    end
    
    subgraph "Testing & Validation"
        RTS["run-tests.sh<br/>Test Orchestrator"] --> TLO{Test Logic}
        TLO -->|Changed dirs| PT["Partial Testing"]
        TLO -->|mode=all| FT["Full Testing"]
        RTS --> WCL["weasel CLI<br/>Command Execution"]
    end
    
    subgraph "Execution Engine"
        WCL --> DEP["Dependency Checking<br/>Smart Re-execution"]
        DEP --> EXE["Command Execution<br/>Shell/Python Scripts"]
        EXE --> OUT["Outputs<br/>Models/Data/Metrics"]
        
        WAS["weasel assets"] --> AFE["Asset Fetching<br/>URLs/Git/Local"]
    end
    
    PYC --> WCL
    CAT --> CRM
    ARM --> WCL
    WCL --> AFE
```

Sources: [.github/update_docs.py:1-25](), [README.md:68-79](), [projects.jsonl:1-58]()

## Template Categories Overview

The repository organizes templates into five distinct categories, each serving specific use cases and target audiences:

| Category | Count | Purpose | Target Audience |
|----------|-------|---------|-----------------|
| `benchmarks/` | 10 | Performance evaluation and comparison | Researchers, Performance Engineers |
| `tutorials/` | 14 | Educational step-by-step examples | NLP Practitioners, Students |
| `integrations/` | 6 | Third-party tool connections | MLOps Engineers, Developers |
| `pipelines/` | 17 | Production-ready templates | Production Engineers |
| `experimental/` | 4 | Cutting-edge research features | Research Scientists |

Sources: [benchmarks/README.md:1-16](), [README.md:25-34]()

### Core Template Structure

Each template follows a standardized structure built around the `project.yml` configuration file:

```mermaid
graph LR
    subgraph "Template Components"
        PY["project.yml<br/>Configuration Hub"]
        AS["assets/<br/>Data & Models"]
        SC["scripts/<br/>Processing Logic"]
        CF["configs/<br/>spaCy Configuration"]
        CR["corpus/<br/>Processed Data"]
        TR["training/<br/>Model Outputs"]
        ME["metrics/<br/>Evaluation Results"]
    end
    
    subgraph "project.yml Structure"
        VA["vars:<br/>Template Variables"]
        CM["commands:<br/>Executable Steps"]
        WF["workflows:<br/>Command Sequences"]
        AS2["assets:<br/>External Resources"]
        DI["directories:<br/>Required Paths"]
    end
    
    PY --> AS
    PY --> SC
    PY --> CF
    PY --> CR
    PY --> TR
    PY --> ME
    
    VA --> PY
    CM --> PY
    WF --> PY
    AS2 --> PY
    DI --> PY
```

Sources: [tutorials/nel_emerson/README.md:9-53](), [pipelines/floret_wiki_oscar_vectors/project.yml:1-158]()

## Key Systems

### Speed Benchmarking System

The repository's most significant system is the multi-library NLP performance benchmarking infrastructure located in `benchmarks/speed/`:

```mermaid
graph TB
    subgraph "Speed Benchmark Core"
        SBM["run_nlp.py<br/>Benchmark Runner"] --> LIBS{NLP Libraries}
        
        LIBS --> SP["spaCy Models<br/>en_core_web_sm/lg/trf"]
        LIBS --> ST["Stanza<br/>en_ewt"]
        LIBS --> HF["HuggingFace<br/>Transformers"]
        LIBS --> FL["Flair<br/>pos-fast/ner-fast"]
        LIBS --> UD["UDPipe<br/>Universal Dependencies"]
    end
    
    subgraph "Hardware Configurations"
        ENV{Hardware} --> CPU["timing_cpu<br/>CPU Benchmarks"]
        ENV --> GPU["timing_gpu<br/>GPU Benchmarks"]
    end
    
    subgraph "Output & Analysis"
        CPU --> RES["results.csv<br/>Words Per Second"]
        GPU --> RES
        RES --> AN["Performance Analysis<br/>Speed Comparison"]
    end
    
    subgraph "CI Integration"
        BK[".buildkite/speed.yml<br/>CI Pipeline"] --> SBM
    end
```

Sources: [benchmarks/speed/README.md:1-49](), [projects.jsonl:8-8]()

### Documentation Management Infrastructure

The repository maintains automated documentation through a suite of Python scripts:

```mermaid
graph LR
    subgraph "Documentation Scripts"
        UPD["update_docs.py<br/>project_document()"]
        UPC["update_category_docs.py<br/>Category Listings"]
        UPJ["update_projects_jsonl.py<br/>Catalog Generation"]
        UPF["update_configs.py<br/>Config Validation"]
    end
    
    subgraph "Documentation Targets"
        ARM["README.md Files<br/>Auto-generated Sections"]
        CAT["projects.jsonl<br/>Template Metadata"]
        CRM["Category README.md<br/>Template Lists"]
        CFG["config.cfg Files<br/>Validated Configs"]
    end
    
    UPD --> ARM
    UPC --> CRM
    UPJ --> CAT
    UPF --> CFG
    
    subgraph "Source Integration"
        PYF["project.yml Files"] --> UPD
        PYF --> UPC
        PYF --> UPJ
        CFGS["Config Files"] --> UPF
    end
```

Sources: [.github/update_docs.py:1-25](), [README.md:68-79]()

### Notable Project Templates

The repository contains several flagship templates that demonstrate advanced NLP techniques:

#### Entity Linking Pipeline
- **Template**: `tutorials/nel_emerson/`
- **Components**: Knowledge Base creation, Entity Disambiguation, Prodigy integration
- **Key Files**: `scripts/el_recipe.py`, `assets/entities.csv`

#### Multi-Library Speed Benchmarking
- **Template**: `benchmarks/speed/`
- **Libraries**: spaCy, Stanza, HuggingFace, Flair, UDPipe
- **Metrics**: Words Per Second (WPS) across CPU/GPU configurations

#### Advanced Vector Training
- **Template**: `pipelines/floret_wiki_oscar_vectors/`
- **Data Sources**: Wikipedia dumps, OSCAR corpus
- **Output**: Floret vectors with customizable parameters

Sources: [tutorials/nel_emerson/README.md:1-80](), [benchmarks/speed/README.md:1-49](), [pipelines/floret_wiki_oscar_vectors/README.md:1-167]()

The repository serves as both a practical template library and a comprehensive demonstration of modern NLP engineering practices, providing end-to-end workflows that span from data preprocessing to model deployment and performance evaluation.

---

