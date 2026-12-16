# Page: Overview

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

# Page: Weasel Framework

# Weasel Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/update_docs.py](.github/update_docs.py)
- [README.md](README.md)
- [experimental/coref/README.md](experimental/coref/README.md)
- [experimental/coref/project.yml](experimental/coref/project.yml)
- [experimental/ner_spancat/README.md](experimental/ner_spancat/README.md)
- [experimental/ner_spancat/project.yml](experimental/ner_spancat/project.yml)
- [experimental/ner_spancat_compare/README.md](experimental/ner_spancat_compare/README.md)
- [experimental/ner_spancat_compare/project.yml](experimental/ner_spancat_compare/project.yml)
- [pipelines/floret_wiki_oscar_vectors/README.md](pipelines/floret_wiki_oscar_vectors/README.md)
- [pipelines/floret_wiki_oscar_vectors/project.yml](pipelines/floret_wiki_oscar_vectors/project.yml)
- [projects.jsonl](projects.jsonl)
- [run-tests.sh](run-tests.sh)
- [tutorials/ner_tweets/README.md](tutorials/ner_tweets/README.md)
- [tutorials/ner_tweets/project.yml](tutorials/ner_tweets/project.yml)

</details>



The Weasel Framework is the core project management system that orchestrates all NLP workflow templates in this repository. It provides a declarative configuration system through `project.yml` files that define data assets, executable commands, and multi-step workflows for end-to-end machine learning pipelines. The framework handles dependency tracking, command execution, asset fetching, and ensures reproducible workflows across different environments.

For information about specific project categories and templates, see [Project Categories](#3). For details about the automated testing infrastructure that validates these projects, see [Testing Infrastructure](#2.2).

## Core Architecture

The Weasel Framework operates through several interconnected components that manage the complete lifecycle of NLP projects:

```mermaid
graph TB
    subgraph "Project Configuration Layer"
        PY["project.yml<br/>Declarative Config"]
        VAR["vars section<br/>Template Variables"]
        DIR["directories section<br/>Required Folders"]
    end
    
    subgraph "Asset Management System"
        AST["assets section<br/>Data Dependencies"]
        AF["weasel assets<br/>Asset Fetcher"]
        URL["URL Downloads"]
        GIT["Git Repositories"]
        LOCAL["Local Files"]
    end
    
    subgraph "Command Execution Engine"
        CMD["commands section<br/>Executable Steps"]
        WFL["workflows section<br/>Command Sequences"]
        DEP["Dependency Checker<br/>Smart Re-execution"]
        EXE["Command Executor<br/>Shell/Python Scripts"]
    end
    
    subgraph "CLI Interface"
        WCLI["weasel CLI<br/>Main Entry Point"]
        WRUN["weasel run<br/>Command Runner"]
        WASS["weasel assets<br/>Asset Manager"]
        WCLN["weasel clone<br/>Template Cloner"]
    end
    
    PY --> VAR
    PY --> DIR
    PY --> AST
    PY --> CMD
    PY --> WFL
    
    AST --> AF
    AF --> URL
    AF --> GIT
    AF --> LOCAL
    
    CMD --> DEP
    WFL --> DEP
    DEP --> EXE
    
    WCLI --> WRUN
    WCLI --> WASS
    WCLI --> WCLN
    
    WRUN --> DEP
    WASS --> AF
    
    style PY fill:#e1f5fe
    style CMD fill:#f3e5f5
    style WCLI fill:#e8f5e8
```

Sources: [README.md:1-79](), [pipelines/floret_wiki_oscar_vectors/project.yml:1-158](), [experimental/ner_spancat_compare/project.yml:1-264]()

## Project Configuration System

Every Weasel project is defined by a `project.yml` file that serves as the single source of truth for the entire workflow. The configuration follows a structured format with several key sections:

### Core Configuration Structure

```mermaid
graph LR
    subgraph "project.yml Structure"
        TITLE["title<br/>Project Name"]
        DESC["description<br/>Project Documentation"]
        VARS["vars<br/>Template Variables"]
        DIRS["directories<br/>Required Folders"]
        ASSETS["assets<br/>Data Dependencies"]
        CMDS["commands<br/>Executable Steps"]
        WFLOWS["workflows<br/>Command Sequences"]
    end
    
    subgraph "Variable Resolution"
        VARS --> VREF["${vars.var_name}<br/>Variable References"]
        VREF --> CMDS
        VREF --> ASSETS
        VREF --> WFLOWS
    end
    
    subgraph "Dependency Management"
        CMDS --> DEPS["deps<br/>Input Dependencies"]
        CMDS --> OUTS["outputs<br/>Generated Files"]
        DEPS --> DEP_CHECK["Dependency Checker"]
        OUTS --> DEP_CHECK
    end
```

The `vars` section enables template parameterization across the entire configuration. For example, in the floret vectors project:

```yaml
vars:
  lang: "mk"
  vector_dim: 300
  vector_bucket: 50000
```

These variables are referenced throughout the configuration using `${vars.variable_name}` syntax, enabling easy customization for different languages or hyperparameters.

Sources: [pipelines/floret_wiki_oscar_vectors/project.yml:8-37](), [experimental/ner_spancat_compare/project.yml:7-18](), [tutorials/ner_tweets/project.yml:7-11]()

## Command Execution Engine

The command execution system provides intelligent dependency tracking and selective re-execution based on file modifications:

```mermaid
graph TD
    subgraph "Command Definition"
        CMDDEF["`name: 'command-name'
        help: 'Description'
        script: ['cmd1', 'cmd2']
        deps: ['input1', 'input2']  
        outputs: ['output1', 'output2']`"]
    end
    
    subgraph "Execution Flow"
        START["weasel run command-name"]
        CHECK["Check Dependencies<br/>File Timestamps"]
        DECISION{"Dependencies<br/>Changed?"}
        SKIP["Skip Execution<br/>Use Cached Results"]
        EXEC["Execute Script<br/>Commands in Order"]
        VALIDATE["Validate Outputs<br/>Created Successfully"]
    end
    
    subgraph "Script Types"
        SHELL["Shell Commands<br/>bash/sh scripts"]
        PYTHON["Python Modules<br/>python -m module"]
        SPACY["spaCy Commands<br/>spacy train/evaluate"]
    end
    
    CMDDEF --> START
    START --> CHECK
    CHECK --> DECISION
    DECISION -->|No| SKIP
    DECISION -->|Yes| EXEC
    EXEC --> VALIDATE
    
    EXEC --> SHELL
    EXEC --> PYTHON
    EXEC --> SPACY
    
    style DECISION fill:#fff2cc
    style SKIP fill:#d5e8d4
    style EXEC fill:#ffe6cc
```

Commands can execute various types of scripts, from simple shell commands to complex Python modules. The framework tracks input dependencies and output files to determine when re-execution is necessary.

Sources: [pipelines/floret_wiki_oscar_vectors/project.yml:52-158](), [experimental/ner_spancat_compare/project.yml:62-264](), [experimental/coref/project.yml:61-159]()

## Asset Management System

The asset management system handles diverse data sources and dependencies required by projects:

```mermaid
graph TB
    subgraph "Asset Sources"
        URL_SRC["URL Downloads<br/>HTTP/HTTPS"]
        GIT_SRC["Git Repositories<br/>Specific Branches/Paths"]
        LOCAL_SRC["Local Files<br/>Bundled Assets"]
    end
    
    subgraph "Asset Configuration"
        ASSET_DEF["`dest: 'target/path'
        url: 'https://example.com/data'
        description: 'Dataset info'`"]
        
        GIT_DEF["`dest: 'assets/repo'
        git:
          repo: 'https://github.com/user/repo'
          branch: 'main'
          path: 'subdir'`"]
    end
    
    subgraph "Asset Fetcher"
        FETCH_CMD["weasel assets"]
        DOWNLOAD["Download Manager"]
        VERIFY["Checksum Verification"]
        EXTRACT["Archive Extraction"]
    end
    
    URL_SRC --> ASSET_DEF
    GIT_SRC --> GIT_DEF
    LOCAL_SRC --> ASSET_DEF
    
    ASSET_DEF --> FETCH_CMD
    GIT_DEF --> FETCH_CMD
    FETCH_CMD --> DOWNLOAD
    DOWNLOAD --> VERIFY
    VERIFY --> EXTRACT
```

Assets support multiple source types including direct URL downloads, Git repository cloning with specific branch/path selection, and local file references. The system can handle compressed archives and verify file integrity.

Sources: [pipelines/floret_wiki_oscar_vectors/project.yml:40-43](), [experimental/coref/project.yml:26-40](), [tutorials/ner_tweets/project.yml:20-40]()

## Workflow Orchestration

Workflows define sequences of commands that execute in dependency order:

```mermaid
graph LR
    subgraph "Workflow Definition"
        WF_ALL["`all:
          - download
          - preprocess  
          - train
          - evaluate`"]
        
        WF_SETUP["`setup:
          - download
          - preprocess`"]
    end
    
    subgraph "Command Dependencies"
        DL["download<br/>Get Models/Data"]
        PREP["preprocess<br/>Convert Formats"]
        TRAIN["train<br/>Model Training"]
        EVAL["evaluate<br/>Performance Testing"]
        
        DL --> PREP
        PREP --> TRAIN
        TRAIN --> EVAL
    end
    
    subgraph "Execution Control"
        WF_RUN["weasel run all"]
        DEP_GRAPH["Build Dependency Graph"]
        EXEC_ORDER["Execute in Topological Order"]
        SKIP_UNCHANGED["Skip Unchanged Commands"]
    end
    
    WF_ALL --> WF_RUN
    WF_RUN --> DEP_GRAPH
    DEP_GRAPH --> EXEC_ORDER
    EXEC_ORDER --> SKIP_UNCHANGED
```

The workflow system automatically determines execution order based on file dependencies and can skip commands whose inputs haven't changed since the last run.

Sources: [tutorials/ner_tweets/project.yml:45-63](), [experimental/ner_spancat_compare/project.yml:28-50](), [experimental/coref/project.yml:41-60]()

## CLI Interface and Usage

The Weasel CLI provides the primary interface for interacting with projects:

| Command | Purpose | Example Usage |
|---------|---------|---------------|
| `weasel clone` | Clone project template | `weasel clone tutorials/ner_fashion_brands` |
| `weasel assets` | Fetch project assets | `weasel assets` |
| `weasel run` | Execute command/workflow | `weasel run preprocess` |
| `weasel run` | Execute full workflow | `weasel run all` |

The CLI supports both the standalone `weasel` command and the `spacy project` alias for backward compatibility. All commands support a `--help` flag for detailed usage information.

### Typical Project Workflow

1. **Clone Template**: `weasel clone [template_path]`
2. **Install Dependencies**: `pip install -r requirements.txt`
3. **Fetch Assets**: `weasel assets`
4. **Run Commands**: `weasel run [command_name]`
5. **Execute Workflows**: `weasel run all`

Sources: [README.md:44-66](), [README.md:37-42]()

## Integration with Testing Infrastructure

The framework integrates with automated testing through the repository's CI/CD system:

```mermaid
graph TB
    subgraph "Test Orchestration"
        RTS["run-tests.sh<br/>Test Controller"]
        GIT_DIFF["git diff --dirstat<br/>Changed Directory Detection"]
        TEST_MODE["Test Mode Selection<br/>changed|all"]
    end
    
    subgraph "Project Testing"
        PROJ_DIR["Project Directory<br/>benchmarks/*/pipelines/*"]
        REQ_INSTALL["pip install -r requirements.txt<br/>Install Dependencies"]
        SPACY_VER["spacy_version Check<br/>project.yml parsing"]
        PYTEST["pytest -q -s<br/>Run Tests"]
    end
    
    subgraph "Environment Management"
        VENV_SETUP["Virtual Environment<br/>Isolation"]
        PKG_CLEANUP["pip uninstall -y<br/>Cleanup Between Tests"]
        GPU_CONFIG["GPU Configuration<br/>CPU fallback"]
    end
    
    RTS --> GIT_DIFF
    GIT_DIFF --> TEST_MODE
    TEST_MODE --> PROJ_DIR
    PROJ_DIR --> REQ_INSTALL
    REQ_INSTALL --> SPACY_VER
    SPACY_VER --> PYTEST
    
    PYTEST --> VENV_SETUP
    PYTEST --> PKG_CLEANUP
    PYTEST --> GPU_CONFIG
```

The testing system automatically detects changed project directories and runs validation tests, ensuring that project templates remain functional across different environments and spaCy versions.

Sources: [run-tests.sh:1-91](), [run-tests.sh:66-71](), [run-tests.sh:16-18]()

---

# Page: Project Structure and Configuration

# Project Structure and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/parsing_penn_treebank/configs/cnn_glove_small.cfg](benchmarks/parsing_penn_treebank/configs/cnn_glove_small.cfg)
- [benchmarks/parsing_penn_treebank/configs/transformer.cfg](benchmarks/parsing_penn_treebank/configs/transformer.cfg)
- [integrations/ray/configs/default.cfg](integrations/ray/configs/default.cfg)
- [integrations/wandb/configs/default_config.cfg](integrations/wandb/configs/default_config.cfg)
- [pipelines/ner_wikiner/configs/default.cfg](pipelines/ner_wikiner/configs/default.cfg)
- [pipelines/tagger_parser_ud/configs/default.cfg](pipelines/tagger_parser_ud/configs/default.cfg)
- [tutorials/nel_emerson/.gitignore](tutorials/nel_emerson/.gitignore)
- [tutorials/nel_emerson/project.yml](tutorials/nel_emerson/project.yml)
- [tutorials/nel_emerson/scripts/__init__.py](tutorials/nel_emerson/scripts/__init__.py)
- [tutorials/nel_emerson/scripts/create_corpus.py](tutorials/nel_emerson/scripts/create_corpus.py)
- [tutorials/nel_emerson/scripts/create_kb.py](tutorials/nel_emerson/scripts/create_kb.py)
- [tutorials/nel_emerson/scripts/custom_functions.py](tutorials/nel_emerson/scripts/custom_functions.py)
- [tutorials/nel_emerson/scripts/el_recipe.py](tutorials/nel_emerson/scripts/el_recipe.py)
- [tutorials/nel_emerson/scripts/evaluate.py](tutorials/nel_emerson/scripts/evaluate.py)
- [tutorials/ner_drugs/configs/config.cfg](tutorials/ner_drugs/configs/config.cfg)
- [tutorials/ner_fashion_brands/configs/config.cfg](tutorials/ner_fashion_brands/configs/config.cfg)
- [tutorials/rel_component/scripts/rel_model.py](tutorials/rel_component/scripts/rel_model.py)
- [tutorials/textcat_docs_issues/configs/config.cfg](tutorials/textcat_docs_issues/configs/config.cfg)
- [tutorials/textcat_goemotions/configs/cnn.cfg](tutorials/textcat_goemotions/configs/cnn.cfg)

</details>



This document covers the standardized structure and configuration system used across all Weasel project templates in the repository. It details how individual projects are organized, configured, and integrated with the Weasel framework for reproducible NLP workflows.

For information about the broader Weasel framework architecture and command execution, see [Weasel Framework](#2). For details about automated testing and validation of these structures, see [Testing Infrastructure](#2.2).

## Overview of Project Organization

Every Weasel project follows a standardized directory structure and uses declarative configuration files to define its behavior. The core configuration is managed through a `project.yml` file that orchestrates assets, commands, workflows, and dependencies.

```mermaid
graph TB
    subgraph "Project Root Directory"
        PY["project.yml<br/>Main Configuration"]
        README["README.md<br/>Documentation"]
        GI[".gitignore<br/>Version Control"]
    end
    
    subgraph "Standard Directories"
        AS["assets/<br/>Input Data & Resources"]
        CF["configs/<br/>spaCy .cfg Files"]
        SC["scripts/<br/>Python & Shell Scripts"]  
        CO["corpus/<br/>Training Data"]
        TR["training/<br/>Model Outputs"]
        NO["notebooks/<br/>Jupyter Analysis"]
        TE["temp/<br/>Intermediate Files"]
    end
    
    subgraph "Configuration Dependencies"
        PY --> AS
        PY --> CF
        PY --> SC
        PY --> CO
        PY --> TR
    end
    
    subgraph "spaCy Integration"
        CF --> SPACYCONFIG["spaCy Config System<br/>[nlp], [training], [components]"]
        SPACYCONFIG --> MODELS["Trained Models<br/>model-best/"]
    end
    
    PY --> CF
    TR --> MODELS
```

**Project Structure Template**
Sources: [tutorials/nel_emerson/project.yml:16-18](), [pipelines/tagger_parser_ud/configs/default.cfg:1-202]()

## project.yml Configuration Schema

The `project.yml` file serves as the central orchestration point for each project. It defines variables, assets, commands, workflows, and directory structures using a declarative YAML format.

### Core Configuration Sections

| Section | Purpose | Example Usage |
|---------|---------|---------------|
| `vars` | Project-wide variables for templating | `name: "nel_emerson"`, `config: "default.cfg"` |
| `directories` | Required directory structure | `["assets", "training", "configs", "scripts"]` |
| `assets` | External resources and their checksums | URLs, Git repos, local files with validation |
| `commands` | Executable workflow steps | Training, evaluation, data processing scripts |
| `workflows` | Command sequences for common tasks | `all`, `training`, `evaluation` pipelines |

```mermaid
graph LR
    subgraph "project.yml Structure"
        VARS["vars:<br/>Variable Definitions"]
        DIRS["directories:<br/>Required Folders"]
        ASSETS["assets:<br/>External Resources"]
        COMMANDS["commands:<br/>Executable Steps"]
        WORKFLOWS["workflows:<br/>Command Sequences"]
    end
    
    subgraph "Variable Substitution"
        VARS --> VARSUB["${vars.name}<br/>${vars.config}<br/>${vars.version}"]
        VARSUB --> ASSETS
        VARSUB --> COMMANDS
        VARSUB --> WORKFLOWS
    end
    
    subgraph "Command Execution"
        COMMANDS --> SCRIPTS["script:<br/>Shell/Python Commands"]
        COMMANDS --> DEPS["deps:<br/>Input Dependencies"]
        COMMANDS --> OUTPUTS["outputs:<br/>Generated Files"]
    end
    
    WORKFLOWS --> COMMANDS
```

**Variable Templating and Command Structure**
Sources: [tutorials/nel_emerson/project.yml:3-14](), [tutorials/nel_emerson/project.yml:54-105]()

### Variable System and Templating

Projects use a variable substitution system with `${vars.variable_name}` syntax to maintain consistency and reusability across configuration files.

```yaml
vars:
  name: "nel_emerson"
  config: "nel_entityruler.cfg"
  vectors_model: "en_core_web_md"
  train: "train"
  dev: "dev"
  version: "0.0.4"
```

These variables are referenced throughout the project configuration:
- Asset destinations: `"assets/${vars.annotations}"`
- Script parameters: `"--output training --paths.train corpus/${vars.train}.spacy"`
- File paths: `"configs/${vars.config}"`

Sources: [tutorials/nel_emerson/project.yml:4-14](), [tutorials/nel_emerson/project.yml:24-32]()

## Directory Structure Conventions

All projects follow standardized directory naming and organization patterns to ensure consistency across the repository.

### Standard Directory Layout

```mermaid
graph TB
    subgraph "Required Directories"
        ASSETS["assets/<br/>Raw data, models, resources<br/>- annotations.jsonl<br/>- entities.csv<br/>- pretrained models"]
        
        CONFIGS["configs/<br/>spaCy configuration files<br/>- default.cfg<br/>- transformer.cfg<br/>- cnn.cfg"]
        
        SCRIPTS["scripts/<br/>Processing & utility code<br/>- create_kb.py<br/>- evaluate.py<br/>- custom_functions.py"]
        
        CORPUS["corpus/<br/>Processed training data<br/>- train.spacy<br/>- dev.spacy<br/>- test.spacy"]
        
        TRAINING["training/<br/>Model outputs & artifacts<br/>- model-best/<br/>- model-last/<br/>- metrics.json"]
    end
    
    subgraph "Optional Directories"
        NOTEBOOKS["notebooks/<br/>Analysis & experimentation<br/>- exploration.ipynb<br/>- results_analysis.ipynb"]
        
        TEMP["temp/<br/>Intermediate files<br/>- knowledge_base<br/>- processed_nlp<br/>- cache files"]
        
        PACKAGES["packages/<br/>Distribution artifacts<br/>- model packages<br/>- wheel files"]
    end
```

**Directory Organization Pattern**
Sources: [tutorials/nel_emerson/project.yml:18](), [tutorials/nel_emerson/.gitignore:1-7]()

## spaCy Configuration System Integration

Projects integrate deeply with spaCy's configuration system through `.cfg` files that define model architectures, training parameters, and pipeline components.

### Configuration File Structure

spaCy configuration files use a hierarchical section-based format with cross-references and variable substitution:

```mermaid
graph TB
    subgraph "spaCy Config Sections"
        PATHS["[paths]<br/>Data locations"]
        SYSTEM["[system]<br/>Hardware & reproducibility"]
        NLP["[nlp]<br/>Pipeline definition"]
        COMPONENTS["[components]<br/>Component configurations"]
        TRAINING["[training]<br/>Training parameters"]
        INITIALIZE["[initialize]<br/>Model initialization"]
    end
    
    subgraph "Cross-References"
        PATHS --> PATHVARS["${paths.train}<br/>${paths.dev}<br/>${paths.vectors}"]
        SYSTEM --> SYSVARS["${system.seed}<br/>${system.gpu_allocator}"]
        COMPONENTS --> COMPVARS["${components.tok2vec.model.encode.width}"]
    end
    
    subgraph "Component Architecture"
        COMPONENTS --> TOK2VEC["tok2vec:<br/>spacy.Tok2Vec.v2"]
        COMPONENTS --> NER["ner:<br/>spacy.TransitionBasedParser.v2"]
        COMPONENTS --> TEXTCAT["textcat:<br/>spacy.TextCatCNN.v1"]
        COMPONENTS --> PARSER["parser:<br/>spacy.TransitionBasedParser.v2"]
    end
    
    PATHVARS --> TRAINING
    SYSVARS --> TRAINING
    COMPVARS --> TRAINING
```

**spaCy Configuration Architecture**
Sources: [pipelines/tagger_parser_ud/configs/default.cfg:1-202](), [tutorials/ner_fashion_brands/configs/config.cfg:1-147]()

### Architecture Patterns

The repository demonstrates several common spaCy architecture patterns:

| Architecture Type | Components | Use Cases | Example Config |
|------------------|------------|-----------|----------------|
| Basic NER | `tok2vec`, `ner` | Named entity recognition | [tutorials/ner_fashion_brands/configs/config.cfg:14]() |
| Text Classification | `tok2vec`, `textcat` | Document classification | [tutorials/textcat_goemotions/configs/cnn.cfg:14]() |
| Full Pipeline | `tok2vec`, `tagger`, `parser`, `morphologizer` | Complete linguistic analysis | [pipelines/tagger_parser_ud/configs/default.cfg:13]() |
| Transformer-based | `transformer`, `tagger`, `parser` | High-accuracy processing | [benchmarks/parsing_penn_treebank/configs/transformer.cfg:14]() |

Sources: [tutorials/ner_fashion_brands/configs/config.cfg:12-21](), [tutorials/textcat_goemotions/configs/cnn.cfg:12-21](), [benchmarks/parsing_penn_treebank/configs/transformer.cfg:12-21]()

## Asset Management and Dependency Tracking

Projects define external dependencies through the `assets` section, enabling reproducible data acquisition and validation.

### Asset Definition Schema

```yaml
assets:
  - dest: "assets/${vars.annotations}"
    description: "The annotated data"
    checksum: "2863586d7b648536f84280648ab32490"
  - dest: "assets/${vars.entities}"
    description: "The entities in the knowledge base"
    checksum: "f24d983db0cd3d180a135bbbbb0d0b8a"
```

### Asset Types and Sources

```mermaid
graph LR
    subgraph "Asset Sources"
        URL["URL Downloads<br/>HTTP/HTTPS resources"]
        GIT["Git Repositories<br/>GitHub, GitLab repos"]
        LOCAL["Local Files<br/>Bundled resources"]
    end
    
    subgraph "Asset Validation"
        CHECKSUM["Checksum Verification<br/>MD5/SHA256 hashes"]
        SIZE["Size Validation<br/>File size checks"]
        FORMAT["Format Validation<br/>File type verification"]
    end
    
    subgraph "Asset Management"
        FETCH["weasel assets<br/>Download & validate"]
        CACHE["Local Caching<br/>Avoid re-downloads"]
        VERIFY["Integrity Checks<br/>Detect corruption"]
    end
    
    URL --> CHECKSUM
    GIT --> SIZE
    LOCAL --> FORMAT
    
    CHECKSUM --> FETCH
    SIZE --> CACHE
    FORMAT --> VERIFY
```

**Asset Lifecycle Management**
Sources: [tutorials/nel_emerson/project.yml:23-32]()

## Command Definition and Workflow Orchestration

Commands define the executable steps of a project workflow, with dependency tracking and output validation.

### Command Structure

Each command in `project.yml` specifies:
- **name**: Unique identifier for the command
- **help**: Human-readable description
- **script**: Shell or Python commands to execute
- **deps**: Input file dependencies
- **outputs**: Generated file outputs

```mermaid
graph TB
    subgraph "Command Definition"
        NAME["name: 'train'"]
        HELP["help: 'Train model'"]
        SCRIPT["script:<br/>- python -m spacy train"]
        DEPS["deps:<br/>- corpus/train.spacy<br/>- configs/config.cfg"]
        OUTPUTS["outputs:<br/>- training/model-best"]
    end
    
    subgraph "Dependency Tracking"
        DEPS --> DEPCHECK["Dependency Checking<br/>File modification times"]
        OUTPUTS --> OUTCHECK["Output Validation<br/>Expected files exist"]
        DEPCHECK --> EXEC["Command Execution<br/>Conditional re-run"]
        OUTCHECK --> EXEC
    end
    
    subgraph "Workflow Integration"
        WORKFLOWS["workflows:<br/>all: [download, train, evaluate]"]
        WORKFLOWS --> SEQUENCE["Sequential Execution<br/>Dependency-aware ordering"]
        SEQUENCE --> EXEC
    end
```

**Command Execution Flow**
Sources: [tutorials/nel_emerson/project.yml:54-98](), [tutorials/nel_emerson/project.yml:37-48]()

### Common Command Patterns

The repository demonstrates several recurring command patterns:

| Command Type | Purpose | Typical Script | Dependencies |
|--------------|---------|----------------|--------------|
| `download` | Acquire pretrained models | `python -m spacy download en_core_web_sm` | None |
| `preprocess` | Data preparation | `python scripts/preprocess.py` | Raw data assets |
| `train` | Model training | `python -m spacy train configs/config.cfg` | Training data, config |
| `evaluate` | Model validation | `python scripts/evaluate.py` | Trained model, test data |
| `package` | Model distribution | `python -m spacy package` | Trained model |

Sources: [tutorials/nel_emerson/project.yml:55-58](), [tutorials/nel_emerson/project.yml:81-89](), [tutorials/nel_emerson/project.yml:91-97]()

## Configuration Validation and Error Handling

The Weasel framework provides built-in validation for project configurations, ensuring consistency and catching common errors.

### Validation Checks

```mermaid
graph TB
    subgraph "Configuration Validation"
        SCHEMA["Schema Validation<br/>YAML structure checks"]
        VARS["Variable Resolution<br/>${vars.*} substitution"]
        PATHS["Path Validation<br/>File/directory existence"]
        DEPS["Dependency Analysis<br/>Circular dependency detection"]
    end
    
    subgraph "Runtime Validation"
        ASSETS["Asset Integrity<br/>Checksum verification"]
        COMMANDS["Command Validation<br/>Script syntax checking"]
        OUTPUTS["Output Verification<br/>Expected file generation"]
    end
    
    subgraph "Error Reporting"
        SCHEMA --> ERRORS["Detailed Error Messages<br/>Line numbers & context"]
        VARS --> WARNINGS["Configuration Warnings<br/>Best practice suggestions"]
        PATHS --> SUGGESTIONS["Fix Suggestions<br/>Common resolution steps"]
    end
    
    SCHEMA --> ASSETS
    VARS --> COMMANDS
    PATHS --> OUTPUTS
```

**Validation and Error Handling**
Sources: [tutorials/nel_emerson/project.yml:1-106]()

This standardized project structure and configuration system enables consistent, reproducible NLP workflows across all templates in the repository while maintaining flexibility for specific use cases and experimental approaches.

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/speed/test_project_speed_benchmark.py](benchmarks/speed/test_project_speed_benchmark.py)
- [experimental/ner_spancat/README.md](experimental/ner_spancat/README.md)
- [experimental/ner_spancat/project.yml](experimental/ner_spancat/project.yml)
- [integrations/fastapi/test_project_fastapi.py](integrations/fastapi/test_project_fastapi.py)
- [pipelines/ner_wikiner/test_project_ner_wikiner.py](pipelines/ner_wikiner/test_project_ner_wikiner.py)
- [pipelines/tagger_parser_ud/test_project_tagger_parser_ud.py](pipelines/tagger_parser_ud/test_project_tagger_parser_ud.py)
- [run-tests.sh](run-tests.sh)
- [tutorials/nel_emerson/test_project_nel_emerson.py](tutorials/nel_emerson/test_project_nel_emerson.py)
- [tutorials/ner_drugs/test_project_ner_drugs.py](tutorials/ner_drugs/test_project_ner_drugs.py)
- [tutorials/ner_fashion_brands/test_project_ner_fashion_brands.py](tutorials/ner_fashion_brands/test_project_ner_fashion_brands.py)
- [tutorials/textcat_docs_issues/test_project_textcat_docs.py](tutorials/textcat_docs_issues/test_project_textcat_docs.py)
- [tutorials/textcat_goemotions/test_project_textcat_goemotions.py](tutorials/textcat_goemotions/test_project_textcat_goemotions.py)

</details>



This document covers the automated testing system that validates all Weasel project templates in the repository. The testing infrastructure ensures that projects can be executed successfully, dependencies are correctly specified, and workflows complete without errors. For information about individual project structures and configurations, see [Project Structure and Configuration](#2.1).

## Test Orchestration System

The core testing infrastructure is built around `run-tests.sh`, a bash script that intelligently manages test execution across the entire repository. The system supports both selective testing of changed projects and comprehensive testing of all templates.

### Test Discovery and Execution Logic

```mermaid
graph TD
    Start["run-tests.sh python_interpreter [mode]"] --> CheckMode{Check Mode}
    CheckMode -->|"mode = 'all'"| AllMode["Execute All Tests"]
    CheckMode -->|"mode != 'all'"| GitMode["Git Diff Mode"]
    
    AllMode --> CollectAll["Collect all project directories<br/>benchmarks, experimental,<br/>integrations, pipelines, tutorials"]
    GitMode --> GitDiff["git diff --dirstat=files,0 HEAD~1"]
    
    CollectAll --> TestLoop["Test Execution Loop"]
    GitDiff --> FilterDirs["Filter second-level directories<br/>from changed files"]
    FilterDirs --> TestLoop
    
    TestLoop --> InstallReqs["Install project requirements.txt<br/>if exists"]
    InstallReqs --> CheckSpacy["Check spacy_version in project.yml<br/>Install specific version if specified"]
    CheckSpacy --> RunPytest["python -m pytest -q -s project_dir"]
    RunPytest --> CheckResult{Exit Code}
    
    CheckResult -->|"0 or 5"| Cleanup["Uninstall project dependencies<br/>Restore base environment"]
    CheckResult -->|"other"| SetError["Mark test as failed<br/>status = 1"]
    
    SetError --> Cleanup
    Cleanup --> NextProject{More Projects?}
    NextProject -->|"Yes"| TestLoop
    NextProject -->|"No"| Exit["Exit with status code"]
```

Sources: [run-tests.sh:1-91]()

### Environment Management and Isolation

The test orchestrator implements sophisticated environment management to prevent dependency conflicts between projects:

| Component | Function | Implementation |
|-----------|----------|----------------|
| **Requirement Installation** | Install project-specific dependencies | [run-tests.sh:61-63]() |
| **spaCy Version Management** | Install project-specific spaCy versions | [run-tests.sh:66-71]() |
| **Environment Cleanup** | Uninstall all project dependencies | [run-tests.sh:80-85]() |
| **Base Environment Restoration** | Reinstall core testing dependencies | [run-tests.sh:83]() |

The system reads `spacy_version` from each project's `project.yml` configuration and ensures the correct version is installed:

```bash
spacy_version=$(
  $python_interpreter -c "import srsly; data = srsly.read_yaml('${full_second_level_dir}/project.yml'); print(data.get('spacy_version', ''))"
)
if [ ! -z "$spacy_version" ]; then
  $python_interpreter -m pip -q install "spacy${spacy_version}" --force-reinstall --no-warn-script-location
fi
```

Sources: [run-tests.sh:66-71]()

## Individual Project Testing

Each Weasel project template includes a dedicated test file that validates the project's workflow execution. These tests follow a consistent pattern using spaCy's project management API.

### Project Test Architecture

```mermaid
graph LR
    TestFile["test_project_*.py"] --> ProjectAPI["spacy.cli.project.*"]
    
    subgraph "spaCy Project API"
        ProjectAPI --> Assets["project_assets()<br/>Download/fetch assets"]
        ProjectAPI --> Run["project_run()<br/>Execute commands"]
    end
    
    subgraph "Test Execution Pattern"
        Assets --> Download["project_run('download')"]
        Download --> Workflow["project_run('all')<br/>or specific commands"]
        Workflow --> Validation["Implicit validation<br/>via exit codes"]
    end
    
    subgraph "Project Types"
        Validation --> SimpleTest["Basic workflow tests<br/>tutorials, pipelines"]
        Validation --> SkippedTest["Skipped tests<br/>integration issues"]
        Validation --> ComplexTest["Multi-step tests<br/>benchmarks"]
    end
```

Sources: [tutorials/nel_emerson/test_project_nel_emerson.py:1-11](), [integrations/fastapi/test_project_fastapi.py:1-31](), [benchmarks/speed/test_project_speed_benchmark.py:1-10]()

### Test Implementation Patterns

The project tests implement several common patterns:

**Standard Tutorial/Pipeline Pattern:**
```python
def test_project_name():
    root = Path(__file__).parent
    project_assets(root)
    project_run(root, "all", capture=True)
```

**Multi-step Benchmark Pattern:**
```python
def test_benchmark_speed_project():
    root = Path(__file__).parent
    project_run(root, "download")
    project_run(root, "timing_cpu")
```

**Integration Test Pattern (with conditional execution):**
```python
@pytest.mark.skip(reason="Import currently fails")
def test_fastapi_project():
    root = Path(__file__).parent
    project_assets(root)
    # Additional validation logic for API endpoints
```

Sources: [pipelines/ner_wikiner/test_project_ner_wikiner.py:7-10](), [benchmarks/speed/test_project_speed_benchmark.py:5-10](), [integrations/fastapi/test_project_fastapi.py:7-31]()

## Test Execution Flow

The testing system coordinates between the orchestrator script and individual project tests to ensure comprehensive validation:

### End-to-End Test Flow

```mermaid
sequenceDiagram
    participant CI as "CI/CD System"
    participant Orchestrator as "run-tests.sh"
    participant Git as "Git Repository"
    participant Project as "Individual Project"
    participant Pytest as "pytest"
    participant SpacyAPI as "spaCy Project API"
    
    CI->>Orchestrator: Execute with python interpreter
    Orchestrator->>Git: git diff --dirstat to find changes
    Git-->>Orchestrator: List of changed directories
    
    loop For each changed project
        Orchestrator->>Project: Install requirements.txt
        Orchestrator->>Project: Install specific spaCy version
        Orchestrator->>Pytest: python -m pytest project_dir
        
        Pytest->>Project: Import test_project_*.py
        Project->>SpacyAPI: project_assets() - fetch data
        Project->>SpacyAPI: project_run() - execute workflows
        SpacyAPI-->>Project: Command execution results
        Project-->>Pytest: Test completion status
        
        Pytest-->>Orchestrator: Exit code (0=success, 5=no tests, other=failure)
        Orchestrator->>Project: Uninstall project dependencies
        Orchestrator->>Orchestrator: Restore base environment
    end
    
    Orchestrator-->>CI: Final exit status
```

Sources: [run-tests.sh:36-38](), [run-tests.sh:73-78](), [tutorials/nel_emerson/test_project_nel_emerson.py:6-11]()

## CI/CD Integration

The testing infrastructure integrates with continuous integration systems to provide automated validation of project templates. The system is designed to be efficient by only testing projects that have been modified.

### Build Pipeline Integration

The test orchestrator supports integration with various CI/CD systems through its flexible command-line interface:

- **Selective Testing**: `bash run-tests.sh python3 ` (tests only changed projects)
- **Comprehensive Testing**: `bash run-tests.sh python3 all` (tests all projects)
- **Python Version Flexibility**: Supports any Python interpreter path

The system handles common CI/CD requirements:
- **Dependency Isolation**: Each project's dependencies are installed and cleaned up independently
- **Error Propagation**: Failed tests result in non-zero exit codes for CI/CD detection
- **Resource Management**: Automatic cleanup prevents resource exhaustion in CI environments

Sources: [run-tests.sh:16-18](), [run-tests.sh:75-78](), [run-tests.sh:80-85]()

---

# Page: Project Categories

# Project Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/ner_conll03/README.md](benchmarks/ner_conll03/README.md)
- [benchmarks/parsing_penn_treebank/README.md](benchmarks/parsing_penn_treebank/README.md)
- [benchmarks/speed/README.md](benchmarks/speed/README.md)
- [benchmarks/textcat_architectures/README.md](benchmarks/textcat_architectures/README.md)
- [experimental/README.md](experimental/README.md)
- [integrations/fastapi/README.md](integrations/fastapi/README.md)
- [integrations/huggingface_hub/.gitignore](integrations/huggingface_hub/.gitignore)
- [integrations/huggingface_hub/README.md](integrations/huggingface_hub/README.md)
- [integrations/huggingface_hub/assets/.gitattributes](integrations/huggingface_hub/assets/.gitattributes)
- [integrations/huggingface_hub/assets/fashion_brands_eval.jsonl](integrations/huggingface_hub/assets/fashion_brands_eval.jsonl)
- [integrations/huggingface_hub/assets/fashion_brands_training.jsonl](integrations/huggingface_hub/assets/fashion_brands_training.jsonl)
- [integrations/huggingface_hub/project.yml](integrations/huggingface_hub/project.yml)
- [integrations/huggingface_hub/requirements.txt](integrations/huggingface_hub/requirements.txt)
- [integrations/huggingface_hub/scripts/preprocess.py](integrations/huggingface_hub/scripts/preprocess.py)
- [integrations/ray/README.md](integrations/ray/README.md)
- [integrations/streamlit/README.md](integrations/streamlit/README.md)
- [integrations/wandb/README.md](integrations/wandb/README.md)
- [pipelines/README.md](pipelines/README.md)
- [pipelines/edit_tree_lemmatizer/.gitignore](pipelines/edit_tree_lemmatizer/.gitignore)
- [pipelines/edit_tree_lemmatizer/README.md](pipelines/edit_tree_lemmatizer/README.md)
- [pipelines/edit_tree_lemmatizer/__init__.py](pipelines/edit_tree_lemmatizer/__init__.py)
- [pipelines/edit_tree_lemmatizer/project.yml](pipelines/edit_tree_lemmatizer/project.yml)
- [pipelines/edit_tree_lemmatizer/test_project_etl.py](pipelines/edit_tree_lemmatizer/test_project_etl.py)
- [tutorials/README.md](tutorials/README.md)
- [tutorials/nel_emerson/README.md](tutorials/nel_emerson/README.md)
- [tutorials/ner_drugs/README.md](tutorials/ner_drugs/README.md)
- [tutorials/ner_multiple_trials/README.md](tutorials/ner_multiple_trials/README.md)
- [tutorials/ner_pytorch_medical/README.md](tutorials/ner_pytorch_medical/README.md)
- [tutorials/parser_low_resource/project.yml](tutorials/parser_low_resource/project.yml)

</details>



This document provides an overview of the template categorization system used to organize the spaCy project templates. It covers the five main categories of templates available in the repository: benchmarks, tutorials, integrations, pipelines, and experimental projects. Each category serves different purposes and target audiences, from educational examples to production-ready implementations and performance evaluation frameworks.

For detailed information about individual category implementations, see [Benchmarks](#3.1), [Tutorials](#3.2), [Integrations](#3.3), and [Pipelines](#3.4). For coverage of specific notable projects within these categories, see [Notable Projects](#5).

## Repository Category Structure

The template repository is organized into distinct category directories, each containing multiple project templates with standardized `project.yml` configurations:

```mermaid
graph TB
    subgraph "Repository Root"
        benchmarks["benchmarks/"]
        tutorials["tutorials/"]
        integrations["integrations/"]
        pipelines["pipelines/"]
        experimental["experimental/"]
    end
    
    subgraph "Category Contents"
        benchmarks --> bench_projects["10 Performance Evaluation Projects"]
        tutorials --> tut_projects["14 Educational Examples"]
        integrations --> int_projects["5 Third-Party Tool Integrations"]
        pipelines --> pipe_projects["17 Production-Ready Templates"]
        experimental --> exp_projects["4 Research & Experimental Features"]
    end
    
    subgraph "Standard Structure Per Project"
        project_yml["project.yml"]
        readme_md["README.md"]
        assets_dir["assets/"]
        scripts_dir["scripts/"]
        configs_dir["configs/"]
    end
    
    bench_projects --> project_yml
    tut_projects --> project_yml
    int_projects --> project_yml
    pipe_projects --> project_yml
    exp_projects --> project_yml
```

Sources: [benchmarks/README.md:1-16](), [tutorials/README.md:1-20](), [pipelines/README.md:1-23](), [experimental/README.md:1-10](), [integrations/wandb/README.md:1-49](), [integrations/huggingface_hub/README.md:1-57]()

## Category Classification Matrix

| Category | Count | Primary Purpose | Target Audience | Complexity Level |
|----------|-------|----------------|-----------------|------------------|
| **Benchmarks** | 10 | Performance evaluation and comparison | Researchers, ML engineers | Advanced |
| **Tutorials** | 14 | Educational demonstrations | Learners, practitioners | Beginner to Intermediate |
| **Integrations** | 5 | Third-party tool connectivity | Production teams | Intermediate |
| **Pipelines** | 17 | Production-ready implementations | Production teams, developers | Intermediate to Advanced |
| **Experimental** | 4 | Cutting-edge research features | Researchers, early adopters | Advanced |

Sources: [benchmarks/README.md:3-16](), [tutorials/README.md:3-20](), [pipelines/README.md:3-23](), [experimental/README.md:3-10]()

## Template Lifecycle and Categorization

The categorization system reflects the maturity and intended use case of each template:

```mermaid
flowchart LR
    research["Research Ideas"] --> experimental["experimental/"]
    experimental --> tutorials["tutorials/"]
    tutorials --> pipelines["pipelines/"]
    
    subgraph "Cross-Category"
        benchmarks["benchmarks/"]
        integrations["integrations/"]
    end
    
    research --> benchmarks
    tutorials --> integrations
    pipelines --> integrations
    
    subgraph "Template Characteristics"
        experimental --> exp_char["Unstable API<br/>Latest Features<br/>Research Focus"]
        tutorials --> tut_char["Educational Content<br/>Step-by-Step Guides<br/>Documented Examples"]
        pipelines --> pipe_char["Production Ready<br/>Stable API<br/>Performance Optimized"]
        benchmarks --> bench_char["Evaluation Focus<br/>Comparative Analysis<br/>Metrics Collection"]
        integrations --> int_char["External Dependencies<br/>Service Integration<br/>Deployment Focus"]
    end
```

Sources: [experimental/README.md:1-10](), [tutorials/README.md:1-20](), [pipelines/README.md:1-23]()

## Category-Specific File Patterns

Each category follows specific file organization patterns that reflect their intended use:

### Benchmarks Pattern
- Focus on `results.csv`, `metrics/` directories
- Emphasis on comparative analysis scripts
- Multiple dataset configurations

### Tutorials Pattern  
- Extensive `README.md` documentation
- Step-by-step `assets/` with example data
- Educational `scripts/` with comments

### Integrations Pattern
- External service `requirements.txt` files
- Authentication configuration templates
- Service-specific `scripts/` for API integration

### Pipelines Pattern
- Production-optimized `configs/` 
- Minimal documentation, maximum efficiency
- Standardized `project.yml` workflows

```mermaid
graph TD
    subgraph "benchmarks/ Projects"
        speed["speed/"]
        nel_bench["nel/"]
        textcat_arch["textcat_architectures/"]
        
        speed --> speed_results["output/results.csv"]
        nel_bench --> nel_metrics["metrics/nel_scores.json"]
        textcat_arch --> arch_comparison["comparative_analysis.py"]
    end
    
    subgraph "tutorials/ Projects"
        nel_emerson["nel_emerson/"]
        ner_drugs["ner_drugs/"]
        
        nel_emerson --> emerson_readme["README.md (extensive)"]
        ner_drugs --> drugs_assets["assets/drugs_training.jsonl"]
    end
    
    subgraph "integrations/ Projects"
        wandb_int["wandb/"]
        hf_hub["huggingface_hub/"]
        
        wandb_int --> wandb_req["requirements.txt"]
        hf_hub --> hf_scripts["scripts/preprocess.py"]
    end
    
    subgraph "pipelines/ Projects"
        ner_demo["ner_demo/"]
        parser_demo["parser_demo/"]
        
        ner_demo --> ner_config["configs/config.cfg"]
        parser_demo --> parser_yml["project.yml"]
    end
```

Sources: [benchmarks/speed/README.md:1-48](), [tutorials/nel_emerson/README.md:1-80](), [integrations/huggingface_hub/requirements.txt:1-1](), [pipelines/edit_tree_lemmatizer/project.yml:1-67]()

## Integration with Weasel Framework

All categories utilize the Weasel framework through standardized `project.yml` configurations, but with category-specific patterns:

| Category | Typical Workflows | Asset Types | Command Patterns |
|----------|------------------|-------------|------------------|
| Benchmarks | `setup` → `benchmark` → `analyze` | Large datasets, models | `timing_cpu`, `timing_gpu`, `summarize` |
| Tutorials | `all` → `download` → `train` → `evaluate` | Sample data, examples | `preprocess`, `train`, `visualize` |
| Integrations | `login` → `setup` → `deploy` | External configs | `login`, `push_to_hub`, `serve` |
| Pipelines | `preprocess` → `train` → `package` | Production data | `convert`, `train`, `package` |
| Experimental | Custom workflows | Research datasets | Varying, experimental commands |

Sources: [integrations/wandb/README.md:14-37](), [integrations/huggingface_hub/project.yml:41-47](), [tutorials/parser_low_resource/project.yml:41-44](), [pipelines/edit_tree_lemmatizer/project.yml:20-25]()

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/update_category_docs.py](.github/update_category_docs.py)
- [.github/update_projects_jsonl.py](.github/update_projects_jsonl.py)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/healthsea_spancat/README.md](benchmarks/healthsea_spancat/README.md)
- [benchmarks/nel/README.md](benchmarks/nel/README.md)
- [benchmarks/nel/requirements.txt](benchmarks/nel/requirements.txt)
- [benchmarks/ner_conll03/.gitignore](benchmarks/ner_conll03/.gitignore)
- [benchmarks/ner_conll03/README.md](benchmarks/ner_conll03/README.md)
- [benchmarks/ner_conll03/project.yml](benchmarks/ner_conll03/project.yml)
- [benchmarks/ner_conll03/requirements.txt](benchmarks/ner_conll03/requirements.txt)
- [benchmarks/ner_embeddings/README.md](benchmarks/ner_embeddings/README.md)
- [benchmarks/parsing_penn_treebank/README.md](benchmarks/parsing_penn_treebank/README.md)
- [benchmarks/parsing_penn_treebank/project.yml](benchmarks/parsing_penn_treebank/project.yml)
- [benchmarks/parsing_penn_treebank/requirements.txt](benchmarks/parsing_penn_treebank/requirements.txt)
- [benchmarks/speed/README.md](benchmarks/speed/README.md)
- [benchmarks/textcat_architectures/README.md](benchmarks/textcat_architectures/README.md)
- [integrations/fastapi/README.md](integrations/fastapi/README.md)
- [integrations/ray/README.md](integrations/ray/README.md)
- [integrations/streamlit/README.md](integrations/streamlit/README.md)
- [integrations/wandb/README.md](integrations/wandb/README.md)
- [tutorials/nel_emerson/README.md](tutorials/nel_emerson/README.md)
- [tutorials/ner_drugs/README.md](tutorials/ner_drugs/README.md)

</details>



This document covers the benchmarking projects within the spaCy Projects repository, which provide comprehensive evaluation frameworks for NLP model performance, accuracy, and architectural comparisons. These benchmarks serve as standardized testing environments for comparing different NLP libraries, model architectures, and training approaches across various tasks and datasets.

For information about individual tutorial projects that demonstrate specific NLP techniques, see [Tutorials](#3.2). For production-ready pipeline templates, see [Pipelines](#3.4).

## Overview of Benchmark Categories

The benchmarks directory contains 10 distinct benchmarking projects organized into three main categories: performance evaluation, accuracy evaluation, and architectural comparison benchmarks. Each benchmark project follows the Weasel framework structure with standardized `project.yml` configurations, command definitions, and workflow orchestration.

```mermaid
graph TB
    subgraph "Performance Benchmarking"
        SPEED["speed/<br/>Multi-library Speed Comparison<br/>🥇 Primary Focus"]
    end
    
    subgraph "Accuracy Evaluation"
        NER_CONLL["ner_conll03/<br/>CoNLL-2003 NER Benchmark"]
        PARSING["parsing_penn_treebank/<br/>Penn Treebank Parsing"]
        NEL["nel/<br/>NEL Benchmark<br/>Mewsli-9 Dataset"]
        UD["ud_benchmark/<br/>Universal Dependencies v2.5"]
        MORPHO["pretraining_morphologizer_oscar/<br/>Morphological Analysis"]
    end
    
    subgraph "Architecture Comparison"
        TEXTCAT["textcat_architectures/<br/>Text Classification Architectures"]
        EMBEDDINGS["ner_embeddings/<br/>Embedding Layer Comparison"]
        SPANCAT["healthsea_spancat/<br/>Spancat vs NER Architecture"]
        SPANS["span-labeling-datasets/<br/>Span Labeling Datasets"]
    end
    
    WEASEL["Weasel Framework<br/>project.yml + Commands"] --> SPEED
    WEASEL --> NER_CONLL
    WEASEL --> PARSING
    WEASEL --> NEL
    WEASEL --> TEXTCAT
    WEASEL --> EMBEDDINGS
    
    SPEED --> RESULTS["results.csv<br/>Performance Metrics"]
    NER_CONLL --> METRICS["metrics/*.json<br/>Accuracy Scores"]
    PARSING --> METRICS
    NEL --> METRICS
```

**Sources:** [benchmarks/README.md:3-16](), [benchmarks/speed/README.md:1-48](), [benchmarks/nel/README.md:1-59]()

## Speed Benchmarking System

The speed benchmarking system represents the most critical benchmarking infrastructure in the repository, providing comprehensive performance evaluation across multiple NLP libraries. The system measures processing speed in words per second (WPS) for various pretrained models under both CPU and GPU conditions.

```mermaid
graph TB
    subgraph "Core Speed Benchmarking Pipeline"
        DOWNLOAD["download<br/>Download Models Command"]
        TIMING_CPU["timing_cpu<br/>CPU Benchmark Command"]
        TIMING_GPU["timing_gpu<br/>GPU Benchmark Command"]
        
        DOWNLOAD --> TIMING_CPU
        DOWNLOAD --> TIMING_GPU
    end
    
    subgraph "NLP Libraries Under Test"
        SPACY["spaCy Models<br/>en_core_web_sm/lg/trf"]
        STANZA["Stanza<br/>en_ewt"]
        HUGGINGFACE["HuggingFace<br/>Transformers"]
        FLAIR["Flair<br/>pos-fast, ner-fast"]
        UDPIPE["UDPipe<br/>Universal Dependencies"]
    end
    
    subgraph "Benchmarking Infrastructure"
        RUN_NLP["run_nlp.py<br/>Core Benchmarking Script"]
        REDDIT_DATA["texts/reddit-100k.jsonl<br/>Test Dataset"]
        BUILDKITE[".buildkite/speed.yml<br/>CI Pipeline"]
    end
    
    subgraph "Output System"
        RESULTS_CSV["output/results.csv<br/>WPS Measurements"]
        CLEAN["clean<br/>Cleanup Command"]
    end
    
    TIMING_CPU --> RUN_NLP
    TIMING_GPU --> RUN_NLP
    
    RUN_NLP --> SPACY
    RUN_NLP --> STANZA  
    RUN_NLP --> HUGGINGFACE
    RUN_NLP --> FLAIR
    RUN_NLP --> UDPIPE
    
    RUN_NLP --> REDDIT_DATA
    
    SPACY --> RESULTS_CSV
    STANZA --> RESULTS_CSV
    HUGGINGFACE --> RESULTS_CSV
    FLAIR --> RESULTS_CSV
    UDPIPE --> RESULTS_CSV
    
    BUILDKITE --> TIMING_CPU
    BUILDKITE --> TIMING_GPU
    
    CLEAN --> RESULTS_CSV
```

The benchmarking workflows are defined as `setup` (model download) and `benchmark` (CPU and GPU timing execution). The system processes 100,000 Reddit comments to ensure statistical significance in performance measurements.

**Sources:** [benchmarks/speed/README.md:1-48](), [benchmarks/speed/project.yml](), [.buildkite/speed.yml]()

## Accuracy Evaluation Benchmarks

The accuracy evaluation benchmarks provide standardized frameworks for measuring model performance on established NLP tasks using recognized datasets. These benchmarks follow consistent patterns of data preparation, model training, and evaluation across different NLP tasks.

### Named Entity Recognition Benchmarks

```mermaid
graph LR
    subgraph "CoNLL-2003 NER Benchmark"
        CONLL_CORPUS["corpus<br/>Convert CoNLL to spaCy format"]
        CONLL_VECTORS["vectors<br/>GloVe 840B.300d processing"]
        CONLL_TRAIN["train<br/>NER model training"]
        CONLL_EVAL["evaluate<br/>Test set evaluation"]
    end
    
    subgraph "Data Assets"
        CONLL_TRAIN_IOB["assets/conll2003/train.iob"]
        CONLL_DEV_IOB["assets/conll2003/dev.iob"] 
        CONLL_TEST_IOB["assets/conll2003/test.iob"]
        GLOVE_VECTORS["assets/vectors.zip<br/>GloVe embeddings"]
    end
    
    subgraph "Training Outputs"
        SPACY_CORPUS["corpus/*.spacy<br/>Processed training data"]
        MODEL_BEST["training/*/model-best<br/>Trained NER models"]
        METRICS_JSON["metrics/*.json<br/>Evaluation results"]
    end
    
    CONLL_TRAIN_IOB --> CONLL_CORPUS
    CONLL_DEV_IOB --> CONLL_CORPUS
    CONLL_TEST_IOB --> CONLL_CORPUS
    GLOVE_VECTORS --> CONLL_VECTORS
    
    CONLL_CORPUS --> SPACY_CORPUS
    CONLL_VECTORS --> CONLL_TRAIN
    SPACY_CORPUS --> CONLL_TRAIN
    CONLL_TRAIN --> MODEL_BEST
    MODEL_BEST --> CONLL_EVAL
    CONLL_EVAL --> METRICS_JSON
```

### Parsing and Entity Linking Benchmarks

The parsing benchmarks utilize Penn Treebank data for dependency parsing evaluation, while the NEL benchmark employs the Mewsli-9 dataset for entity linking assessment. Both follow similar patterns of data preprocessing, model training, and comprehensive evaluation.

| Benchmark | Dataset | Key Commands | Output Metrics |
|-----------|---------|--------------|----------------|
| `parsing_penn_treebank` | Penn Treebank | `corpus`, `vectors`, `train`, `evaluate` | UAS/LAS scores in JSON |
| `nel` | Mewsli-9 | `wikid_create_kb`, `compile_corpora`, `train`, `evaluate` | Precision/Recall/F1 |
| `ud_benchmark` | Universal Dependencies v2.5 | Similar to parsing pipeline | Multiple language metrics |

**Sources:** [benchmarks/ner_conll03/project.yml:1-83](), [benchmarks/parsing_penn_treebank/project.yml:1-89](), [benchmarks/nel/README.md:1-59]()

## Architecture Comparison Benchmarks

Architecture comparison benchmarks evaluate different model architectures and components on the same tasks to determine optimal configurations for specific use cases.

```mermaid
graph TB
    subgraph "Text Classification Architecture Comparison"
        TEXTCAT_DATA["data<br/>Extract datasets"]
        TEXTCAT_TRAIN["train<br/>3 architectures x 2 datasets"]
        TEXTCAT_SUMMARIZE["summarize<br/>Performance comparison"]
        
        TEXTCAT_DATA --> TEXTCAT_TRAIN
        TEXTCAT_TRAIN --> TEXTCAT_SUMMARIZE
    end
    
    subgraph "Datasets"
        IMDB["aclImdb_v1.tar.gz<br/>Movie Review Dataset"]
        DBPEDIA["dbpedia_csv.tgz<br/>DBPedia Classification"]
    end
    
    subgraph "Architectures"
        BOW["Bag of Words<br/>baseline"]
        CNN["CNN Architecture<br/>convolutional"]
        ENSEMBLE["Ensemble Models<br/>combined approaches"]
    end
    
    subgraph "Embedding Comparison"
        EMB_SETUP["prepare-datasets<br/>Download span-labeling data"]
        EMB_MODELS["download-models<br/>spaCy models for embeddings"] 
        EMB_FASTTEXT["init-fasttext<br/>FastText vector initialization"]
        EMB_TRAIN["train<br/>Multiple embedding approaches"]
        EMB_EVAL["evaluate<br/>Seen vs unseen entity analysis"]
    end
    
    IMDB --> TEXTCAT_DATA
    DBPEDIA --> TEXTCAT_DATA
    
    TEXTCAT_TRAIN --> BOW
    TEXTCAT_TRAIN --> CNN
    TEXTCAT_TRAIN --> ENSEMBLE
    
    EMB_SETUP --> EMB_MODELS
    EMB_MODELS --> EMB_FASTTEXT
    EMB_FASTTEXT --> EMB_TRAIN
    EMB_TRAIN --> EMB_EVAL
```

The `textcat_architectures` benchmark compares Bag of Words, CNN, and Ensemble approaches across IMDB and DBPedia datasets. The `ner_embeddings` benchmark specifically evaluates multi-hash embeddings versus traditional embedding approaches, with detailed analysis of performance on seen versus unseen entities.

The `healthsea_spancat` benchmark directly compares spaCy's Spancat and NER architectures on the same healthcare domain dataset, providing insights into when to use each approach for span-based entity recognition tasks.

**Sources:** [benchmarks/textcat_architectures/README.md:1-47](), [benchmarks/ner_embeddings/README.md:1-79](), [benchmarks/healthsea_spancat/README.md:1-52]()

---

# Page: Tutorials

# Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/huggingface_hub/.gitignore](integrations/huggingface_hub/.gitignore)
- [integrations/huggingface_hub/README.md](integrations/huggingface_hub/README.md)
- [integrations/huggingface_hub/assets/.gitattributes](integrations/huggingface_hub/assets/.gitattributes)
- [integrations/huggingface_hub/assets/fashion_brands_eval.jsonl](integrations/huggingface_hub/assets/fashion_brands_eval.jsonl)
- [integrations/huggingface_hub/assets/fashion_brands_training.jsonl](integrations/huggingface_hub/assets/fashion_brands_training.jsonl)
- [integrations/huggingface_hub/project.yml](integrations/huggingface_hub/project.yml)
- [integrations/huggingface_hub/requirements.txt](integrations/huggingface_hub/requirements.txt)
- [integrations/huggingface_hub/scripts/preprocess.py](integrations/huggingface_hub/scripts/preprocess.py)
- [tutorials/README.md](tutorials/README.md)
- [tutorials/nel_emerson/.gitignore](tutorials/nel_emerson/.gitignore)
- [tutorials/nel_emerson/project.yml](tutorials/nel_emerson/project.yml)
- [tutorials/nel_emerson/scripts/__init__.py](tutorials/nel_emerson/scripts/__init__.py)
- [tutorials/nel_emerson/scripts/create_corpus.py](tutorials/nel_emerson/scripts/create_corpus.py)
- [tutorials/nel_emerson/scripts/create_kb.py](tutorials/nel_emerson/scripts/create_kb.py)
- [tutorials/nel_emerson/scripts/custom_functions.py](tutorials/nel_emerson/scripts/custom_functions.py)
- [tutorials/nel_emerson/scripts/el_recipe.py](tutorials/nel_emerson/scripts/el_recipe.py)
- [tutorials/nel_emerson/scripts/evaluate.py](tutorials/nel_emerson/scripts/evaluate.py)
- [tutorials/ner_fashion_brands/README.md](tutorials/ner_fashion_brands/README.md)
- [tutorials/ner_food_ingredients/README.md](tutorials/ner_food_ingredients/README.md)
- [tutorials/ner_pytorch_medical/README.md](tutorials/ner_pytorch_medical/README.md)
- [tutorials/rel_component/scripts/rel_model.py](tutorials/rel_component/scripts/rel_model.py)
- [tutorials/textcat_docs_issues/README.md](tutorials/textcat_docs_issues/README.md)
- [tutorials/textcat_docs_issues/project.yml](tutorials/textcat_docs_issues/project.yml)
- [tutorials/textcat_goemotions/README.md](tutorials/textcat_goemotions/README.md)
- [tutorials/textcat_goemotions/configs/cnn_with_pretrained.cfg](tutorials/textcat_goemotions/configs/cnn_with_pretrained.cfg)
- [tutorials/textcat_goemotions/project.yml](tutorials/textcat_goemotions/project.yml)

</details>



The Tutorials section provides educational project templates that demonstrate specific NLP techniques and workflows using spaCy and the Weasel framework. These 14 tutorial projects serve as step-by-step guides for implementing common NLP tasks, ranging from basic named entity recognition to advanced entity linking and custom component development.

For production-ready implementations, see [Pipelines](#3.4). For performance evaluation frameworks, see [Benchmarks](#3.1). For third-party tool integrations, see [Integrations](#3.3).

## Tutorial Project Architecture

Each tutorial follows a standardized structure built on the Weasel framework, providing consistent organization and execution patterns across different NLP tasks.

### Project Structure Pattern

```mermaid
graph TD
    subgraph "Tutorial Project Root"
        PY["project.yml<br/>Configuration Hub"]
        
        subgraph "Configuration"
            CFG["configs/<br/>.cfg files"]
            VAR["vars:<br/>project variables"]
        end
        
        subgraph "Data Pipeline"
            ASS["assets/<br/>raw data files"]
            CRP["corpus/<br/>.spacy files"]
            TRN["training/<br/>model outputs"]
        end
        
        subgraph "Execution Logic"
            SCR["scripts/<br/>Python files"]
            CMD["commands:<br/>executable steps"]
            WFL["workflows:<br/>command sequences"]
        end
        
        subgraph "Outputs"
            PKG["packages/<br/>installable models"]
            MET["metrics/<br/>evaluation results"]
        end
    end
    
    PY --> VAR
    PY --> CMD
    PY --> WFL
    
    CMD --> SCR
    CMD --> CFG
    
    ASS --> CRP
    CRP --> TRN
    TRN --> PKG
    TRN --> MET
    
    WFL --> CMD
```

**Tutorial Project File Structure Components**

Sources: [tutorials/nel_emerson/project.yml:1-106](), [tutorials/textcat_goemotions/project.yml:1-119](), [tutorials/README.md:1-20]()

### Common Workflow Execution Pattern

```mermaid
graph LR
    subgraph "Data Preparation"
        assets["weasel assets<br/>Download/Verify Data"]
        preprocess["preprocess command<br/>Convert to .spacy format"]
    end
    
    subgraph "Model Development"
        train["train command<br/>spacy train with .cfg"]
        evaluate["evaluate command<br/>spacy evaluate on test set"]
    end
    
    subgraph "Deployment"
        package["package command<br/>spacy package for distribution"]
        visualize["visualize command<br/>Interactive exploration"]
    end
    
    assets --> preprocess
    preprocess --> train
    train --> evaluate
    evaluate --> package
    package --> visualize
    
    train -.->|iteration| train
    evaluate -.->|hyperparameter tuning| train
```

**Weasel Command Execution Flow**

Sources: [tutorials/textcat_goemotions/project.yml:40-45](), [tutorials/nel_emerson/project.yml:37-48](), [tutorials/textcat_docs_issues/project.yml:30-35]()

## Tutorial Categories and Examples

The tutorials are organized by NLP task type, each demonstrating different techniques and integration patterns.

### Named Entity Recognition Tutorials

```mermaid
graph TB
    subgraph "NER Tutorial Variants"
        Fashion["ner_fashion_brands<br/>sense2vec + Prodigy<br/>Reddit Fashion Data"]
        Drugs["ner_drugs<br/>Online Comments<br/>Drug Name Detection"]
        Food["ner_food_ingredients<br/>Temporal Analysis<br/>Reddit Cooking Data"]
        Medical["ner_pytorch_medical<br/>PyTorch Integration<br/>i2b2 Medical Records"]
        Tweets["ner_tweets<br/>Social Media<br/>Person Entities"]
        Double["ner_double<br/>Component Combination<br/>Multiple NER Models"]
        Multiple["ner_multiple_trials<br/>Statistical Validation<br/>Multiple Training Runs"]
    end
    
    subgraph "Common Components"
        Prodigy["Prodigy Annotation<br/>prodigy ner.manual"]
        Sense2Vec["sense2vec<br/>Semantic Bootstrapping"]
        Scripts["scripts/preprocess.py<br/>Data Conversion"]
        Config["configs/config.cfg<br/>Model Architecture"]
    end
    
    Fashion --> Prodigy
    Fashion --> Sense2Vec
    Medical --> Scripts
    Food --> Sense2Vec
    
    Fashion --> Config
    Medical --> Config
    Drugs --> Config
```

**NER Tutorial Taxonomy and Shared Components**

Sources: [tutorials/README.md:7-14](), [tutorials/ner_fashion_brands/README.md:1-123](), [tutorials/ner_pytorch_medical/README.md:1-292]()

### Text Classification and Advanced Tutorials

```mermaid
graph TB
    subgraph "Text Classification"
        GoEmotions["textcat_goemotions<br/>GoEmotions Dataset<br/>CNN vs BERT configs"]
        DocsIssues["textcat_docs_issues<br/>GitHub Issue Classification<br/>Binary Classification"]
    end
    
    subgraph "Advanced Techniques"
        EntityLink["nel_emerson<br/>Entity Linking<br/>Wikidata QID Disambiguation"]
        Relations["rel_component<br/>Custom Component<br/>Relation Extraction"]
        SpanCat["spancat_food_ingredients<br/>Span Categorization<br/>Prodigy Integration"]
        SpanRuler["spanruler_restaurant_reviews<br/>Rule-based NER<br/>Pattern Matching"]
        Parser["parser_low_resource<br/>Low-Resource Language<br/>POS + Dependency Parsing"]
    end
    
    subgraph "Core Implementation Files"
        ConvertCorpus["scripts/convert_corpus.py<br/>Data Format Conversion"]
        CustomFunctions["scripts/custom_functions.py<br/>spacy.registry integration"]
        RelModel["scripts/rel_model.py<br/>Custom Architecture"]
        CreateKB["scripts/create_kb.py<br/>Knowledge Base Creation"]
    end
    
    GoEmotions --> ConvertCorpus
    DocsIssues --> ConvertCorpus
    EntityLink --> CreateKB
    EntityLink --> CustomFunctions
    Relations --> RelModel
```

**Advanced Tutorial Components and Implementation Files**

Sources: [tutorials/nel_emerson/scripts/create_kb.py:1-66](), [tutorials/rel_component/scripts/rel_model.py:1-111](), [tutorials/nel_emerson/scripts/custom_functions.py:1-22]()

## Entity Linking Tutorial Deep Dive

The `nel_emerson` tutorial demonstrates advanced entity linking workflows, representing one of the most comprehensive examples in the tutorials collection.

### Entity Linking Workflow Components

```mermaid
graph TB
    subgraph "Data Assets"
        Entities["assets/entities.csv<br/>QID, Name, Description"]
        Annotations["assets/emerson_annotated_text.jsonl<br/>Prodigy Annotations"]
        InputText["assets/emerson_input_text.txt<br/>Raw Text Data"]
    end
    
    subgraph "Knowledge Base Creation"
        CreateKB["scripts/create_kb.py<br/>InMemoryLookupKB creation"]
        VectorModel["en_core_web_md<br/>Pretrained Vectors"]
        KB["temp/my_kb<br/>Knowledge Base File"]
        NLP["temp/my_nlp<br/>NLP Pipeline"]
    end
    
    subgraph "Training Pipeline"
        CreateCorpus["scripts/create_corpus.py<br/>DocBin Creation"]
        CustomReader["custom_functions.py<br/>@spacy.registry.readers"]
        TrainCorpus["corpus/train.spacy<br/>Training Data"]
        DevCorpus["corpus/dev.spacy<br/>Development Data"]
    end
    
    subgraph "Evaluation"
        EvaluateScript["scripts/evaluate.py<br/>Performance Assessment"]
        ModelBest["training/model-best<br/>Trained EL Model"]
    end
    
    Entities --> CreateKB
    VectorModel --> CreateKB
    CreateKB --> KB
    CreateKB --> NLP
    
    Annotations --> CreateCorpus
    NLP --> CreateCorpus
    CreateCorpus --> TrainCorpus
    CreateCorpus --> DevCorpus
    
    CustomReader --> TrainCorpus
    KB --> ModelBest
    ModelBest --> EvaluateScript
```

**Entity Linking Pipeline Architecture**

Sources: [tutorials/nel_emerson/project.yml:23-98](), [tutorials/nel_emerson/scripts/create_kb.py:10-47](), [tutorials/nel_emerson/scripts/create_corpus.py:9-51]()

### Prodigy Integration Pattern

```mermaid
graph LR
    subgraph "Annotation Workflow"
        ProdigyRecipe["scripts/el_recipe.py<br/>entity_linker.manual"]
        KnowledgeBase["temp/my_kb<br/>Candidate Generation"]
        EntityInfo["assets/entities.csv<br/>QID Descriptions"]
    end
    
    subgraph "Choice Interface"
        Options["Wikidata QIDs<br/>Q312545, Q48226, Q215952"]
        NILOptions["NIL_otherLink<br/>NIL_ambiguous"]
        HTMLLinks["Wikidata URLs<br/>with descriptions"]
    end
    
    subgraph "Training Integration"
        Annotations["Prodigy Annotations<br/>accept/reject decisions"]
        SpacyFormat["corpus/*.spacy<br/>DocBin format"]
    end
    
    ProdigyRecipe --> KnowledgeBase
    ProdigyRecipe --> EntityInfo
    KnowledgeBase --> Options
    Options --> HTMLLinks
    HTMLLinks --> Annotations
    Annotations --> SpacyFormat
```

**Prodigy Entity Linking Annotation Integration**

Sources: [tutorials/nel_emerson/scripts/el_recipe.py:21-104](), [tutorials/nel_emerson/project.yml:1-14]()

## Text Classification Tutorial Patterns

The text classification tutorials demonstrate different architectural approaches and dataset integration strategies.

### GoEmotions Multi-Architecture Support

```mermaid
graph TB
    subgraph "Configuration Options"
        CNNConfig["configs/cnn.cfg<br/>Traditional Architecture"]
        BERTConfig["configs/bert.cfg<br/>Transformer Architecture"]
        ComboConfig["configs/cnn_with_pretrained.cfg<br/>Component Assembly"]
    end
    
    subgraph "Data Processing"
        ConvertScript["scripts/convert_corpus.py<br/>TSV to spaCy Format"]
        Categories["assets/categories.txt<br/>28 Emotion Labels"]
        TrainTSV["assets/train.tsv<br/>GoEmotions Training Data"]
        DevTSV["assets/dev.tsv<br/>Development Data"]
        TestTSV["assets/test.tsv<br/>Test Data"]
    end
    
    subgraph "Training Variants"
        CNNTraining["python -m spacy train configs/cnn.cfg"]
        BERTTraining["python -m spacy train configs/bert.cfg"]
        Assemble["python -m spacy assemble configs/cnn_with_pretrained.cfg"]
    end
    
    subgraph "Visualization"
        VisualizeScript["scripts/visualize_model.py<br/>Streamlit Interface"]
        StreamlitRun["streamlit run scripts/visualize_model.py"]
    end
    
    ConvertScript --> TrainTSV
    ConvertScript --> DevTSV
    ConvertScript --> TestTSV
    Categories --> ConvertScript
    
    CNNConfig --> CNNTraining
    BERTConfig --> BERTTraining
    ComboConfig --> Assemble
    
    CNNTraining --> VisualizeScript
    BERTTraining --> VisualizeScript
```

**Text Classification Architecture Variants**

Sources: [tutorials/textcat_goemotions/project.yml:7-119](), [tutorials/textcat_goemotions/configs/cnn_with_pretrained.cfg:1-54](), [tutorials/textcat_goemotions/README.md:58-198]()

## Integration Tutorial Examples

Several tutorials demonstrate integration with external services and tools, showcasing production deployment patterns.

### HuggingFace Hub Integration

```mermaid
graph LR
    subgraph "Training Pipeline"
        Preprocess["scripts/preprocess.py<br/>JSONL to DocBin"]
        Train["spacy train configs/config.cfg<br/>NER Model Training"]
        Evaluate["spacy evaluate<br/>metrics.json output"]
    end
    
    subgraph "Packaging"
        Package["spacy package<br/>--build wheel"]
        WheelFile["packages/en_ner_fashion-0.0.0-py3-none-any.whl<br/>Installable Package"]
    end
    
    subgraph "Hub Integration"
        HFLogin["huggingface-cli login<br/>Authentication"]
        HFPush["spacy huggingface-hub push<br/>Upload .whl to Hub"]
        HubRepo["HuggingFace Repository<br/>pip installable"]
    end
    
    Preprocess --> Train
    Train --> Evaluate
    Evaluate --> Package
    Package --> WheelFile
    
    HFLogin --> HFPush
    WheelFile --> HFPush
    HFPush --> HubRepo
```

**HuggingFace Hub Deployment Pipeline**

Sources: [integrations/huggingface_hub/project.yml:49-106](), [integrations/huggingface_hub/scripts/preprocess.py:9-32](), [integrations/huggingface_hub/README.md:1-56]()

### Medical NER with Azure Integration

The PyTorch medical tutorial demonstrates advanced integration patterns including external API services for data anonymization.

```mermaid
graph TB
    subgraph "Data Sources"
        I2B2["assets/n2c2_2011/<br/>Medical Record Archives"]
        MockNotes["assets/mock_notes.jsonl<br/>Annotation Examples"]
    end
    
    subgraph "Anonymization Pipeline"
        AzureAPI["Azure Text Analytics<br/>PII Detection Endpoint"]
        AzurePipe["scripts/azure/azure_ner_pipe.py<br/>Custom spaCy Component"]
        AnonymizedText["Anonymized for Annotators<br/>Shape-based Replacement"]
    end
    
    subgraph "PyTorch Integration"
        TorchNER["torch_ner pipeline<br/>End-to-end PyTorch"]
        ConfigTRF["configs/config_trf.cfg<br/>Transformer Configuration"]
        Results["F1: 78.07<br/>Best Performance"]
    end
    
    subgraph "Prodigy Annotation"
        CustomRecipe["annotate command<br/>Custom Prodigy Recipe"]
        OriginalText["Original Text for Training<br/>Privacy Preserved"]
    end
    
    I2B2 --> AzureAPI
    MockNotes --> AzureAPI
    AzureAPI --> AzurePipe
    AzurePipe --> AnonymizedText
    AnonymizedText --> CustomRecipe
    CustomRecipe --> OriginalText
    OriginalText --> TorchNER
    ConfigTRF --> TorchNER
    TorchNER --> Results
```

**Medical NER with Privacy-Preserving Annotation**

Sources: [tutorials/ner_pytorch_medical/README.md:200-292](), [tutorials/ner_pytorch_medical/project.yml:1-54](), [tutorials/ner_pytorch_medical/README.md:69-148]()

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/fastapi/Dockerfile](integrations/fastapi/Dockerfile)
- [integrations/fastapi/project.yml](integrations/fastapi/project.yml)
- [integrations/fastapi/requirements.txt](integrations/fastapi/requirements.txt)
- [integrations/fastapi/scripts/download_models.sh](integrations/fastapi/scripts/download_models.sh)
- [integrations/fastapi/scripts/main.py](integrations/fastapi/scripts/main.py)
- [integrations/huggingface_hub/.gitignore](integrations/huggingface_hub/.gitignore)
- [integrations/huggingface_hub/README.md](integrations/huggingface_hub/README.md)
- [integrations/huggingface_hub/assets/.gitattributes](integrations/huggingface_hub/assets/.gitattributes)
- [integrations/huggingface_hub/assets/fashion_brands_eval.jsonl](integrations/huggingface_hub/assets/fashion_brands_eval.jsonl)
- [integrations/huggingface_hub/assets/fashion_brands_training.jsonl](integrations/huggingface_hub/assets/fashion_brands_training.jsonl)
- [integrations/huggingface_hub/project.yml](integrations/huggingface_hub/project.yml)
- [integrations/huggingface_hub/requirements.txt](integrations/huggingface_hub/requirements.txt)
- [integrations/huggingface_hub/scripts/preprocess.py](integrations/huggingface_hub/scripts/preprocess.py)
- [integrations/streamlit/project.yml](integrations/streamlit/project.yml)
- [integrations/streamlit/requirements.txt](integrations/streamlit/requirements.txt)
- [integrations/streamlit/scripts/visualize.py](integrations/streamlit/scripts/visualize.py)
- [integrations/wandb/.gitignore](integrations/wandb/.gitignore)
- [integrations/wandb/project.yml](integrations/wandb/project.yml)
- [integrations/wandb/scripts/sweep.yml](integrations/wandb/scripts/sweep.yml)
- [integrations/wandb/scripts/sweeps_using_code.py](integrations/wandb/scripts/sweeps_using_code.py)
- [integrations/wandb/scripts/sweeps_using_config.py](integrations/wandb/scripts/sweeps_using_config.py)
- [tutorials/README.md](tutorials/README.md)
- [tutorials/ner_pytorch_medical/README.md](tutorials/ner_pytorch_medical/README.md)

</details>



This document covers the third-party tool integrations available in the spaCy Projects repository. These integration templates demonstrate how to connect spaCy NLP pipelines with external services for model serving, experiment tracking, model sharing, and interactive visualization.

For information about core project templates and workflows, see [Project Categories](#3). For benchmarking systems, see [Benchmarks](#3.1).

## Overview

The integrations category provides four production-ready templates that extend spaCy workflows with popular external tools:

| Integration | Purpose | Key Features |
|-------------|---------|--------------|
| **FastAPI** | REST API serving | Model hosting, batch processing, CORS support |
| **Weights & Biases** | Experiment tracking | Hyperparameter sweeps, metrics logging, visualization |
| **HuggingFace Hub** | Model sharing | Pipeline publishing, community distribution |
| **Streamlit** | Interactive visualization | Real-time model exploration, web interfaces |

## FastAPI Integration Architecture

The FastAPI integration provides a production-ready REST API for serving spaCy models with automatic documentation and schema validation.

### API Service Structure

```mermaid
graph TB
    subgraph "FastAPI Application"
        APP["main.py:app<br/>FastAPI()"]
        CORS["CORSMiddleware<br/>allow_origins=['*']"]
        MODELS["MODELS dict<br/>ModelName enum"]
        
        subgraph "API Endpoints"
            GET_MODELS["/models<br/>get_models()"]
            POST_PROCESS["/process/<br/>process_articles()"]
        end
        
        subgraph "Request/Response Models"
            REQ["RequestModel<br/>articles: List[Article]<br/>model: ModelName"]
            RESP["ResponseModel<br/>result: List[Batch]"]
            ART["Article<br/>text: str"]
        end
        
        subgraph "Processing Pipeline"
            EXTRACT["get_data(doc)<br/>Extract entities"]
            NLP_PIPE["nlp.pipe(texts)<br/>Batch processing"]
        end
    end
    
    subgraph "External Dependencies"
        DOWNLOAD["download_models.sh<br/>spacy download"]
        DOCKER["Dockerfile<br/>Container setup"]
    end
    
    APP --> CORS
    APP --> GET_MODELS
    APP --> POST_PROCESS
    POST_PROCESS --> REQ
    POST_PROCESS --> RESP
    REQ --> ART
    POST_PROCESS --> NLP_PIPE
    NLP_PIPE --> EXTRACT
    EXTRACT --> RESP
    MODELS --> NLP_PIPE
    DOWNLOAD --> MODELS
    DOCKER --> APP
```

**Sources:** [integrations/fastapi/scripts/main.py:1-88](), [integrations/fastapi/project.yml:1-43](), [integrations/fastapi/scripts/download_models.sh:1-6]()

### Request Processing Flow

The FastAPI service processes text through a standardized pipeline:

1. **Model Selection**: The `ModelName` enum validates available models ([integrations/fastapi/scripts/main.py:10-17]())
2. **Batch Processing**: `nlp.pipe()` efficiently processes multiple texts ([integrations/fastapi/scripts/main.py:85]())
3. **Entity Extraction**: `get_data()` extracts structured entity information ([integrations/fastapi/scripts/main.py:51-63]())
4. **Response Formatting**: Results conform to `ResponseModel` schema ([integrations/fastapi/scripts/main.py:35-48]())

## Weights & Biases Integration

The W&B integration enables comprehensive experiment tracking and hyperparameter optimization for spaCy training workflows.

### Experiment Tracking Architecture

```mermaid
graph TB
    subgraph "Local Training Environment"
        CONFIG["default_config.cfg<br/>Base configuration"]
        SWEEP_CODE["sweeps_using_code.py<br/>Programmatic sweeps"]
        SWEEP_CONFIG["sweeps_using_config.py<br/>Config-based sweeps"]
        SWEEP_YML["sweep.yml<br/>YAML configuration"]
    end
    
    subgraph "W&B Cloud Platform"
        WANDB_INIT["wandb.init()<br/>Initialize run"]
        SWEEP_AGENT["wandb.agent()<br/>Sweep execution"]
        SWEEP_ID["wandb.sweep()<br/>Create sweep"]
        METRICS["Metrics logging<br/>cats_macro_auc"]
    end
    
    subgraph "spaCy Training Loop"
        MERGE["Config.merge()<br/>Combine configs"]
        INIT_NLP["init_nlp(config)<br/>Initialize pipeline"]
        TRAIN["train(nlp, output_path)<br/>Execute training"]
    end
    
    CONFIG --> MERGE
    SWEEP_CODE --> SWEEP_ID
    SWEEP_CONFIG --> WANDB_INIT
    SWEEP_YML --> SWEEP_AGENT
    SWEEP_ID --> SWEEP_AGENT
    WANDB_INIT --> MERGE
    MERGE --> INIT_NLP
    INIT_NLP --> TRAIN
    TRAIN --> METRICS
```

**Sources:** [integrations/wandb/scripts/sweeps_using_code.py:1-39](), [integrations/wandb/scripts/sweeps_using_config.py:1-23](), [integrations/wandb/scripts/sweep.yml:1-29]()

### Hyperparameter Search Configuration

The W&B integration supports two approaches for hyperparameter optimization:

**Programmatic Configuration** ([integrations/wandb/scripts/sweeps_using_code.py:20-34]()):
```yaml
sweep_config = {
    "method": "bayes",
    "metric": {"name": "cats_macro_auc", "goal": "maximize"},
    "parameters": {
        "training.dropout": {"min": 0.05, "max": 0.5},
        "training.optimizer.learn_rate": {"min": 0.001, "max": 0.01}
    }
}
```

**YAML Configuration** ([integrations/wandb/scripts/sweep.yml:1-29]()):
- Bayesian optimization method
- Text classification metrics tracking
- Architecture and training parameter ranges

## HuggingFace Hub Integration

The HuggingFace Hub integration enables seamless model sharing and distribution through the HF ecosystem.

### Model Publishing Workflow

```mermaid
graph LR
    subgraph "Local Development"
        TRAIN_DATA["assets/<br/>fashion_brands_*.jsonl"]
        PREPROCESS["preprocess.py<br/>Convert to .spacy"]
        CORPUS["corpus/<br/>train.spacy, dev.spacy"]
    end
    
    subgraph "Training Pipeline"
        CONFIG["configs/config.cfg<br/>Training configuration"]
        TRAIN_CMD["spacy train<br/>Model training"]
        MODEL_BEST["training/model-best<br/>Trained pipeline"]
    end
    
    subgraph "Packaging & Distribution"
        PACKAGE["spacy package<br/>--build wheel"]
        WHL_FILE["packages/<br/>*.whl file"]
        HF_LOGIN["huggingface-cli login<br/>Authentication"]
        PUSH_HUB["spacy huggingface-hub push<br/>Upload to Hub"]
    end
    
    subgraph "HuggingFace Hub"
        HF_REPO["Model Repository<br/>Public distribution"]
        PIP_INSTALL["pip install from Hub<br/>Direct installation"]
    end
    
    TRAIN_DATA --> PREPROCESS
    PREPROCESS --> CORPUS
    CORPUS --> TRAIN_CMD
    CONFIG --> TRAIN_CMD
    TRAIN_CMD --> MODEL_BEST
    MODEL_BEST --> PACKAGE
    PACKAGE --> WHL_FILE
    HF_LOGIN --> PUSH_HUB
    WHL_FILE --> PUSH_HUB
    PUSH_HUB --> HF_REPO
    HF_REPO --> PIP_INSTALL
```

**Sources:** [integrations/huggingface_hub/project.yml:1-106](), [integrations/huggingface_hub/scripts/preprocess.py:1-32]()

### Data Processing Pipeline

The HuggingFace integration includes a complete NER training pipeline using fashion brand data:

1. **Data Preprocessing** ([integrations/huggingface_hub/scripts/preprocess.py:15-26]()): Converts Prodigy JSONL to spaCy binary format
2. **Training**: Standard spaCy training with configuration validation
3. **Packaging**: Creates distributable wheel files with `--build wheel` option
4. **Publishing**: Uses `spacy-huggingface-hub` for seamless uploads

## Streamlit Integration

The Streamlit integration provides interactive model visualization capabilities through the `spacy-streamlit` package.

### Visualization Architecture

```mermaid
graph TB
    subgraph "Streamlit Application"
        MAIN["visualize.py<br/>main(models, default_text)"]
        PARSE["Parse model names<br/>models.split(',')"]
        VISUALIZE["spacy_streamlit.visualize()<br/>Interactive interface"]
    end
    
    subgraph "Project Configuration"
        PROJECT_YML["project.yml<br/>Model paths & defaults"]
        DOWNLOAD["download command<br/>spacy download models"]
        VARS["vars:<br/>models, default_text"]
    end
    
    subgraph "spaCy Models"
        EN_SM["en_core_web_sm"]
        EN_LG["en_core_web_lg"] 
        EN_TRF["en_core_web_trf"]
    end
    
    subgraph "Web Interface"
        UI["Browser Interface<br/>Interactive visualization"]
        COMPONENTS["NER, POS, DEP<br/>Visualization components"]
    end
    
    PROJECT_YML --> VARS
    VARS --> MAIN
    DOWNLOAD --> EN_SM
    DOWNLOAD --> EN_LG
    DOWNLOAD --> EN_TRF
    MAIN --> PARSE
    PARSE --> VISUALIZE
    EN_SM --> VISUALIZE
    EN_LG --> VISUALIZE
    EN_TRF --> VISUALIZE
    VISUALIZE --> UI
    UI --> COMPONENTS
```

**Sources:** [integrations/streamlit/scripts/visualize.py:1-15](), [integrations/streamlit/project.yml:1-29]()

### Configuration and Execution

The Streamlit integration is designed for rapid prototyping and exploration:

- **Model Loading** ([integrations/streamlit/project.yml:9]()): Comma-separated model paths
- **Default Text** ([integrations/streamlit/project.yml:7]()): Pre-configured sample text
- **No-Skip Execution** ([integrations/streamlit/project.yml:28]()): Always runs for interactive use

## Integration with Weasel Framework

All integration templates follow the standard Weasel project structure and can be combined with other project templates.

### Common Integration Patterns

```mermaid
graph TB
    subgraph "Standard Weasel Commands"
        DOWNLOAD["download<br/>Fetch dependencies"]
        PREPROCESS["preprocess<br/>Data preparation"]
        TRAIN["train<br/>Model training"]
        EVALUATE["evaluate<br/>Model validation"]
    end
    
    subgraph "Integration-Specific Commands"
        LOGIN["login<br/>Service authentication"]
        SERVE["serve<br/>Start web service"]
        VISUALIZE["visualize<br/>Interactive interface"]
        PACKAGE["package<br/>Model packaging"]
        PUSH["push_to_hub<br/>Model publishing"]
    end
    
    subgraph "External Services"
        FASTAPI_SVC["FastAPI Server<br/>REST endpoints"]
        WANDB_SVC["W&B Platform<br/>Experiment tracking"]
        HF_SVC["HuggingFace Hub<br/>Model repository"]
        STREAMLIT_SVC["Streamlit App<br/>Web interface"]
    end
    
    DOWNLOAD --> TRAIN
    PREPROCESS --> TRAIN
    TRAIN --> EVALUATE
    LOGIN --> SERVE
    LOGIN --> PUSH
    EVALUATE --> PACKAGE
    PACKAGE --> PUSH
    SERVE --> FASTAPI_SVC
    TRAIN --> WANDB_SVC
    PUSH --> HF_SVC
    VISUALIZE --> STREAMLIT_SVC
```

**Sources:** [integrations/fastapi/project.yml:29-43](), [integrations/wandb/project.yml:32-68](), [integrations/huggingface_hub/project.yml:49-106](), [integrations/streamlit/project.yml:15-29]()

### Dependencies and Requirements

Each integration manages its external dependencies through standard Python requirements:

| Integration | Key Dependencies |
|-------------|-----------------|
| FastAPI | `fastapi`, `uvicorn`, `pydantic` ([integrations/fastapi/requirements.txt:1-5]()) |
| W&B | `wandb` (implicit in training config) |
| HuggingFace | `spacy-huggingface-hub` ([integrations/huggingface_hub/requirements.txt:1]()) |
| Streamlit | `spacy-streamlit`, `streamlit` ([integrations/streamlit/requirements.txt:1-2]()) |

These integration templates serve as production-ready starting points for connecting spaCy workflows with modern MLOps and deployment infrastructure.

---

# Page: Pipelines

# Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/README.md](experimental/README.md)
- [pipelines/README.md](pipelines/README.md)
- [pipelines/edit_tree_lemmatizer/.gitignore](pipelines/edit_tree_lemmatizer/.gitignore)
- [pipelines/edit_tree_lemmatizer/README.md](pipelines/edit_tree_lemmatizer/README.md)
- [pipelines/edit_tree_lemmatizer/__init__.py](pipelines/edit_tree_lemmatizer/__init__.py)
- [pipelines/edit_tree_lemmatizer/project.yml](pipelines/edit_tree_lemmatizer/project.yml)
- [pipelines/edit_tree_lemmatizer/test_project_etl.py](pipelines/edit_tree_lemmatizer/test_project_etl.py)
- [pipelines/ner_demo/README.md](pipelines/ner_demo/README.md)
- [pipelines/ner_demo_replace/README.md](pipelines/ner_demo_replace/README.md)
- [pipelines/ner_demo_replace/project.yml](pipelines/ner_demo_replace/project.yml)
- [pipelines/ner_demo_replace/requirements.txt](pipelines/ner_demo_replace/requirements.txt)
- [pipelines/ner_demo_replace/scripts/create_config.py](pipelines/ner_demo_replace/scripts/create_config.py)
- [pipelines/ner_demo_update/README.md](pipelines/ner_demo_update/README.md)
- [pipelines/ner_demo_update/project.yml](pipelines/ner_demo_update/project.yml)
- [pipelines/ner_demo_update/requirements.txt](pipelines/ner_demo_update/requirements.txt)
- [pipelines/ner_demo_update/scripts/create_config.py](pipelines/ner_demo_update/scripts/create_config.py)
- [pipelines/tagger_parser_ud/.gitignore](pipelines/tagger_parser_ud/.gitignore)
- [pipelines/tagger_parser_ud/README.md](pipelines/tagger_parser_ud/README.md)
- [pipelines/tagger_parser_ud/project.yml](pipelines/tagger_parser_ud/project.yml)
- [pipelines/textcat_multilabel_demo/README.md](pipelines/textcat_multilabel_demo/README.md)
- [tutorials/ner_multiple_trials/README.md](tutorials/ner_multiple_trials/README.md)
- [tutorials/parser_low_resource/project.yml](tutorials/parser_low_resource/project.yml)

</details>



This document covers the 17 stable, production-ready pipeline templates in the `pipelines/` directory. These templates demonstrate established spaCy workflows for common NLP tasks and serve as robust starting points for production deployments. Unlike experimental projects or tutorials, these pipelines emphasize reliability, comprehensive configuration, and production best practices.

For educational examples and step-by-step guides, see [Tutorials](#3.2). For cutting-edge research features, see [Advanced Features and Experimental Projects](#5.4).

## Pipeline Categories and Templates

The pipeline templates are organized into distinct functional categories, each addressing specific NLP tasks with production-grade implementations.

```mermaid
graph TB
    subgraph "NER_Pipelines" ["Named Entity Recognition"]
        NER_NEW["ner_demo<br/>New Pipeline Creation"]
        NER_UPD["ner_demo_update<br/>Component Updates"]
        NER_REP["ner_demo_replace<br/>Component Replacement"]
        NER_WIKI["ner_wikiner<br/>WikiNER Training"]
    end
    
    subgraph "PARSING_Pipelines" ["Parsing and Tagging"]
        PARSER_DEP["parser_demo<br/>Dependency Parser"]
        PARSER_INT["parser_intent_demo<br/>Intent Parser"]
        TAGGER_UD["tagger_parser_ud<br/>Universal Dependencies"]
        TAGGER_PRED["tagger_parser_predicted_annotations<br/>Predicted Annotations"]
        EDIT_LEMMA["edit_tree_lemmatizer<br/>Trainable Lemmatizer"]
    end
    
    subgraph "TEXTCAT_Pipelines" ["Text Classification"]
        TEXTCAT_SINGLE["textcat_demo<br/>Single-label Classification"]
        TEXTCAT_MULTI["textcat_multilabel_demo<br/>Multi-label Classification"]
    end
    
    subgraph "VECTOR_Pipelines" ["Vector Training"]
        FLORET_DEMO["floret_vectors_demo<br/>Basic Floret Vectors"]
        FLORET_WIKI["floret_wiki_oscar_vectors<br/>Wikipedia + OSCAR"]
        FLORET_FI["floret_fi_core_demo<br/>Finnish Vectors"]
        FLORET_KO["floret_ko_ud_demo<br/>Korean UD Vectors"]
    end
    
    subgraph "ADVANCED_Pipelines" ["Advanced Components"]
        SPANCAT["spancat_demo<br/>Span Categorization"]
        POLAR["polar_component<br/>Polar Component"]
    end
```

Sources: [pipelines/README.md:1-23]()

## Standard Pipeline Architecture

All pipeline templates follow a consistent project structure with standardized `project.yml` configurations, command definitions, and workflow patterns.

```mermaid
graph TD
    subgraph "project_yml_structure" ["project.yml Structure"]
        VARS["vars:<br/>config, lang, gpu_id<br/>train/dev paths"]
        DIRS["directories:<br/>assets, corpus, training<br/>metrics, configs, packages"]
        ASSETS["assets:<br/>Git repos, URLs<br/>Local files"]
        WORKFLOWS["workflows:<br/>all: preprocess → train → evaluate"]
        COMMANDS["commands:<br/>preprocess, train, evaluate<br/>package, clean"]
    end
    
    subgraph "command_execution" ["Command Execution Pattern"]
        PREPROCESS["preprocess<br/>spacy convert<br/>Data format conversion"]
        TRAIN["train<br/>spacy train configs/config.cfg<br/>Model training"]
        EVALUATE["evaluate<br/>spacy evaluate model test.spacy<br/>Metrics generation"]
        PACKAGE["package<br/>spacy package model packages<br/>Pip package creation"]
    end
    
    subgraph "file_outputs" ["File System Outputs"]
        CORPUS_DIR["corpus/<br/>train.spacy, dev.spacy<br/>test.spacy"]
        TRAINING_DIR["training/<br/>model-best/"]
        METRICS_DIR["metrics/<br/>scores.json"]
        PACKAGES_DIR["packages/<br/>installable_model.tar.gz"]
    end
    
    VARS --> PREPROCESS
    ASSETS --> PREPROCESS
    PREPROCESS --> CORPUS_DIR
    CORPUS_DIR --> TRAIN
    TRAIN --> TRAINING_DIR
    TRAINING_DIR --> EVALUATE
    EVALUATE --> METRICS_DIR
    TRAINING_DIR --> PACKAGE
    PACKAGE --> PACKAGES_DIR
```

Sources: [pipelines/tagger_parser_ud/project.yml:16-137](), [pipelines/ner_demo_update/project.yml:3-106]()

## Component Update vs Replace Patterns

The NER demo pipelines demonstrate two critical production patterns for modifying existing spaCy models: updating components (fine-tuning) versus replacing components (fresh training).

```mermaid
graph TB
    subgraph "update_pattern" ["Component Update Pattern"]
        UPDATE_LOAD["spacy.load(model_name)<br/>Load existing pipeline"]
        UPDATE_CONFIG["config.copy()<br/>Copy existing config"]
        UPDATE_FREEZE["frozen_components: [other_pipes]<br/>Freeze non-target components"]
        UPDATE_LISTENER["replace_listeners: ['model.tok2vec']<br/>Independent tok2vec updates"]
        UPDATE_TRAIN["spacy train<br/>Fine-tune specific component"]
    end
    
    subgraph "replace_pattern" ["Component Replace Pattern"]  
        REPLACE_LOAD["spacy.load(model_name)<br/>Load existing pipeline"]
        REPLACE_REMOVE["nlp.remove_pipe(component)<br/>Remove target component"]
        REPLACE_ADD["nlp.add_pipe(component)<br/>Add fresh component"]
        REPLACE_CONFIG["config.copy()<br/>Reset training config"]
        REPLACE_TRAIN["spacy train<br/>Train new component"]
    end
    
    subgraph "config_generation" ["Configuration Generation"]
        CREATE_CONFIG_UPD["scripts/create_config.py<br/>Update mode"]
        CREATE_CONFIG_REP["scripts/create_config.py<br/>Replace mode"]
    end
    
    UPDATE_LOAD --> UPDATE_CONFIG
    UPDATE_CONFIG --> UPDATE_FREEZE
    UPDATE_FREEZE --> UPDATE_LISTENER
    CREATE_CONFIG_UPD --> UPDATE_TRAIN
    
    REPLACE_LOAD --> REPLACE_REMOVE
    REPLACE_REMOVE --> REPLACE_ADD
    REPLACE_ADD --> REPLACE_CONFIG
    CREATE_CONFIG_REP --> REPLACE_TRAIN
```

Sources: [pipelines/ner_demo_update/scripts/create_config.py:7-49](), [pipelines/ner_demo_replace/scripts/create_config.py:7-47]()

## Universal Dependencies Integration

The `tagger_parser_ud` pipeline demonstrates comprehensive integration with Universal Dependencies treebanks, showcasing production-grade multilingual parsing capabilities.

```mermaid
graph LR
    subgraph "ud_data_flow" ["UD Data Processing Flow"]
        UD_REPO["GitHub UD Repo<br/>UD_English-EWT"]
        CONLLU_FILES["CoNLL-U Files<br/>train.conllu, dev.conllu<br/>test.conllu"]
        SPACY_CONVERT["spacy convert<br/>--converter conllu<br/>--merge-subtokens"]
        SPACY_FILES["spaCy Binary<br/>train.spacy, dev.spacy<br/>test.spacy"]
        TRAINING["spacy train<br/>Multi-component training<br/>tagger + morphologizer + parser"]
        MODEL_BEST["training/model-best<br/>Complete pipeline"]
    end
    
    subgraph "components_trained" ["Trained Components"]
        POS_TAGGER["Part-of-Speech Tagger<br/>TOKEN_ACC, POS_ACC"]
        MORPHOLOGIZER["Morphologizer<br/>MORPH_ACC, TAG_ACC"]  
        DEP_PARSER["Dependency Parser<br/>DEP_UAS, DEP_LAS"]
        LEMMATIZER["Lemmatizer<br/>Lemma prediction"]
    end
    
    UD_REPO --> CONLLU_FILES
    CONLLU_FILES --> SPACY_CONVERT
    SPACY_CONVERT --> SPACY_FILES
    SPACY_FILES --> TRAINING
    TRAINING --> MODEL_BEST
    
    TRAINING --> POS_TAGGER
    TRAINING --> MORPHOLOGIZER
    TRAINING --> DEP_PARSER
    TRAINING --> LEMMATIZER
```

Sources: [pipelines/tagger_parser_ud/project.yml:1-137](), [pipelines/tagger_parser_ud/README.md:1-50]()

## Floret Vector Training Pipelines

The floret vector pipelines provide production-ready implementations for training subword-aware word vectors, supporting multiple languages and large-scale datasets.

| Pipeline | Dataset | Language | Configuration |
|----------|---------|----------|---------------|
| `floret_vectors_demo` | Basic demo data | Multi-language | Standard floret settings |
| `floret_wiki_oscar_vectors` | Wikipedia + OSCAR | Configurable | Large-scale training |
| `floret_fi_core_demo` | Finnish corpus | Finnish (`fi`) | Language-specific optimization |
| `floret_ko_ud_demo` | Korean UD | Korean (`ko`) | UD integration |

Sources: [pipelines/README.md:8-11]()

## Production Features and Standards

All pipeline templates implement production-ready features that distinguish them from tutorial or experimental projects:

### Dependency Management and Caching
- Explicit `deps` and `outputs` declarations in `project.yml` commands
- Smart re-execution based on file modification timestamps  
- `outputs_no_cache` for generated artifacts like pip packages

### GPU Support
- Configurable GPU settings via `vars.gpu_id` or `vars.gpu`
- CPU fallback with `-1` GPU ID specification
- Consistent GPU parameter passing to `spacy train` and `spacy evaluate`

### Package Generation
- Standardized `package` commands using `spacy package`
- Version control via `vars.package_version` and `vars.package_name`
- Installable pip packages in `packages/` directory

### Evaluation and Metrics
- Comprehensive evaluation using `spacy evaluate`  
- JSON metrics output to `metrics/` directory
- Standardized scoring across all pipeline types

### Visualization Integration
- Streamlit integration for interactive model exploration
- `visualize-model` commands in relevant pipelines
- Integration with `spacy-streamlit` package

Sources: [pipelines/tagger_parser_ud/project.yml:75-137](), [pipelines/ner_demo_update/project.yml:52-106](), [pipelines/ner_demo_replace/requirements.txt:1-4]()

---

# Page: Speed Benchmarking System

# Speed Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/speed.yml](.buildkite/speed.yml)
- [benchmarks/speed/.gitignore](benchmarks/speed/.gitignore)
- [benchmarks/speed/project.yml](benchmarks/speed/project.yml)
- [benchmarks/speed/requirements.txt](benchmarks/speed/requirements.txt)
- [benchmarks/speed/scripts/__init__.py](benchmarks/speed/scripts/__init__.py)
- [benchmarks/speed/scripts/data_reader.py](benchmarks/speed/scripts/data_reader.py)
- [benchmarks/speed/scripts/download_models.py](benchmarks/speed/scripts/download_models.py)
- [benchmarks/speed/scripts/logger.py](benchmarks/speed/scripts/logger.py)
- [benchmarks/speed/scripts/run_nlp.py](benchmarks/speed/scripts/run_nlp.py)

</details>



## Purpose and Scope

The Speed Benchmarking System is a comprehensive multi-library NLP performance evaluation framework that measures processing speed across different NLP libraries and models. This system provides standardized benchmarking of spaCy, Stanza, HuggingFace Transformers, Flair, and UDPipe libraries using identical text corpora and metrics.

The system measures words per second (WPS) performance for both CPU and GPU configurations, generating comparative performance data across different pretrained models. For accuracy-focused benchmarking and detailed model comparisons, see [Benchmarks](#3.1).

## System Architecture

### Core Components Overview

```mermaid
graph TB
    subgraph "weasel_framework" ["Weasel Framework Integration"]
        project_yml["project.yml<br/>Configuration"]
        workflows["Workflows<br/>setup, benchmark"]
        commands["Commands<br/>download, timing_cpu, timing_gpu"]
    end
    
    subgraph "benchmarking_engine" ["Benchmarking Engine"]
        run_nlp["run_nlp.py<br/>Core Execution"]
        data_reader["data_reader.py<br/>Text Processing"]
        logger["logger.py<br/>Results Logging"]
        download_models["download_models.py<br/>Model Management"]
    end
    
    subgraph "nlp_libraries" ["NLP Library Integrations"]
        spacy_runner["_run_spacy_model()<br/>spaCy Integration"]
        stanza_runner["_run_stanza_model()<br/>Stanza Integration"]
        hf_runner["_run_transformer_model()<br/>HuggingFace Integration"]
        flair_runner["_run_flair_model()<br/>Flair Integration"]
        udpipe_runner["_run_ud_pipe()<br/>UDPipe Integration"]
    end
    
    subgraph "data_assets" ["Data Assets"]
        reddit_corpus["reddit-100k.jsonl<br/>Benchmark Corpus"]
        results_csv["results.csv<br/>Performance Metrics"]
    end
    
    subgraph "ci_integration" ["CI/CD Integration"]
        buildkite_speed["speed.yml<br/>Buildkite Pipeline"]
    end
    
    project_yml --> run_nlp
    run_nlp --> spacy_runner
    run_nlp --> stanza_runner
    run_nlp --> hf_runner
    run_nlp --> flair_runner
    run_nlp --> udpipe_runner
    
    data_reader --> reddit_corpus
    run_nlp --> data_reader
    run_nlp --> logger
    logger --> results_csv
    
    buildkite_speed --> project_yml
    download_models --> nlp_libraries
```

**Sources:** [benchmarks/speed/project.yml:1-78](), [benchmarks/speed/scripts/run_nlp.py:1-195](), [.buildkite/speed.yml:1-26]()

### Benchmarking Execution Flow

```mermaid
graph TD
    start["main()"] --> read_data["read_data()<br/>Load reddit-100k.jsonl"]
    read_data --> get_run["_get_run()<br/>Select Library Runner"]
    
    get_run --> spacy_check{"library == 'spacy'"}
    get_run --> stanza_check{"library == 'stanza'"}
    get_run --> hf_check{"library == 'hf_trf'"}
    get_run --> flair_check{"library == 'flair'"}
    get_run --> udpipe_check{"library == 'ud_pipe'"}
    
    spacy_check -->|True| spacy_load["spacy.load(name)<br/>Load spaCy Model"]
    stanza_check -->|True| stanza_load["stanza.Pipeline()<br/>Load Stanza Model"]
    hf_check -->|True| hf_load["AutoModel.from_pretrained()<br/>Load HF Model"]
    flair_check -->|True| flair_load["MultiTagger.load()<br/>Load Flair Model"]
    udpipe_check -->|True| udpipe_load["Model.load()<br/>Load UDPipe Model"]
    
    spacy_load --> timing["timeit.default_timer()<br/>Start Timing"]
    stanza_load --> timing
    hf_load --> timing
    flair_load --> timing
    udpipe_load --> timing
    
    timing --> execution["nlp_function(data, batch_size)<br/>Process Texts"]
    execution --> end_timing["timeit.default_timer()<br/>End Timing"]
    end_timing --> log_result["log_run()<br/>Write to results.csv"]
    
    log_result --> metrics["Calculate WPS<br/>words/seconds/1000"]
```

**Sources:** [benchmarks/speed/scripts/run_nlp.py:18-58](), [benchmarks/speed/scripts/run_nlp.py:60-81](), [benchmarks/speed/scripts/logger.py:21-41]()

## Supported Libraries and Models

### Library Configuration Matrix

| Library | Model Names | GPU Support | Batch Processing | Configuration Variables |
|---------|-------------|-------------|------------------|------------------------|
| spaCy | `en_core_web_sm`, `en_core_web_lg`, `en_core_web_trf` | Yes | `nlp.pipe()` | `spacy_trf_name` |
| Stanza | `en_ewt` | Yes | Text concatenation | `stanza_name` |
| HuggingFace | `roberta-base` | Yes | `minibatch()` | `hf_trf_name` |
| Flair | `pos-fast_ner-fast`, `pos_ner` | Yes | Text concatenation | `flair_cpu_name`, `flair_gpu_name` |
| UDPipe | `english-ewt-ud-2.5-191206.udpipe` | No | Text concatenation | `ud_pipe_name` |

**Sources:** [benchmarks/speed/project.yml:8-13](), [benchmarks/speed/scripts/run_nlp.py:83-190]()

### Model Loading and Execution

```mermaid
graph LR
    subgraph "spacy_integration" ["spaCy Integration"]
        spacy_require["spacy.require_gpu(0)"]
        spacy_load["spacy.load(name)"]
        spacy_pipe["nlp.pipe(texts, batch_size)"]
    end
    
    subgraph "stanza_integration" ["Stanza Integration"]
        stanza_pipeline["stanza.Pipeline(lang, package)"]
        stanza_rebatch["rebatch_texts(texts, batch_size)"]
        stanza_process["nlp(text)"]
    end
    
    subgraph "hf_integration" ["HuggingFace Integration"]
        hf_tokenizer["AutoTokenizer.from_pretrained()"]
        hf_model["AutoModel.from_pretrained()"]
        hf_cuda["transformer.cuda()"]
        hf_forward["transformer(**batch)"]
    end
    
    subgraph "flair_integration" ["Flair Integration"]
        flair_device["flair.device = torch.device()"]
        flair_tagger["MultiTagger.load(annot_list)"]
        flair_splitter["SegtokSentenceSplitter()"]
        flair_predict["tagger.predict(sentences)"]
    end
    
    subgraph "udpipe_integration" ["UDPipe Integration"]
        udpipe_model["Model.load(name)"]
        udpipe_tokenizer["model.newTokenizer()"]
        udpipe_parse["model.tag(), model.parse()"]
    end
```

**Sources:** [benchmarks/speed/scripts/run_nlp.py:83-95](), [benchmarks/speed/scripts/run_nlp.py:122-146](), [benchmarks/speed/scripts/run_nlp.py:97-120](), [benchmarks/speed/scripts/run_nlp.py:148-169](), [benchmarks/speed/scripts/run_nlp.py:171-190]()

## Data Processing Pipeline

### Text Data Handling

The system uses the `data_reader` module to process benchmark texts with standardized preprocessing:

```mermaid
graph TD
    input_dir["txt_dir<br/>Input Directory"] --> read_data["read_data(txt_dir, limit)"]
    read_data --> file_check{"File Type Check"}
    
    file_check -->|".jsonl"| jsonl_read["srsly.read_jsonl()<br/>Extract 'text' field"]
    file_check -->|Other| text_read["file.read_text()<br/>Read entire file"]
    
    jsonl_read --> filter_texts["Filter texts<br/>len(text.split()) >= 5"]
    text_read --> filter_texts
    
    filter_texts --> limit_check{"limit > 0?"}
    limit_check -->|True| apply_limit["texts[:limit]"]
    limit_check -->|False| all_texts["Return all texts"]
    
    apply_limit --> count_stats["Calculate Statistics<br/>articles, chars, words"]
    all_texts --> count_stats
    
    count_stats --> rebatch["rebatch_texts()<br/>For Libraries Needing Concatenation"]
    rebatch --> batch_processing["minibatch(texts, batch_size)<br/>Create Processing Batches"]
```

**Sources:** [benchmarks/speed/scripts/data_reader.py:8-18](), [benchmarks/speed/scripts/data_reader.py:21-26](), [benchmarks/speed/scripts/run_nlp.py:28-35]()

### Asset Management

The benchmark corpus is automatically downloaded and managed through the Weasel asset system:

| Asset | Source | Description |
|-------|--------|-------------|
| `reddit-100k.jsonl` | GitHub Release | Primary benchmark corpus with 100k Reddit posts |

**Sources:** [benchmarks/speed/project.yml:33-37]()

## Performance Metrics and Logging

### Results Data Structure

The `logger.py` module creates structured performance logs with the following schema:

```mermaid
graph LR
    subgraph "input_metrics" ["Input Metrics"]
        library["library: str"]
        name["name: str"] 
        gpu["gpu: bool"]
        articles["articles: int"]
        characters["characters: int"]
        words["words: int"]
        seconds["seconds: float"]
    end
    
    subgraph "calculated_metrics" ["Calculated Metrics"]
        wps["wps = words/seconds/1000"]
        timestamp["timestamp = datetime.now()"]
    end
    
    subgraph "output_formats" ["Output Formats"]
        csv_row["CSV: library;name;gpu;articles;characters;words;seconds;wps;timestamp"]
        console_row["Console: Formatted table with widths"]
    end
    
    input_metrics --> calculated_metrics
    calculated_metrics --> output_formats
```

**Sources:** [benchmarks/speed/scripts/logger.py:21-41](), [benchmarks/speed/scripts/logger.py:12-15]()

### CSV Output Schema

| Column | Type | Description |
|--------|------|-------------|
| `library` | string | NLP library name (`spacy`, `stanza`, `hf_trf`, `flair`, `ud_pipe`) |
| `name` | string | Specific model name |
| `gpu` | boolean | GPU acceleration enabled |
| `articles` | integer | Number of texts processed |
| `characters` | integer | Total character count |
| `words` | integer | Total word count |
| `seconds` | float | Processing time in seconds |
| `k wps` | float | Thousands of words per second |
| `time stamp` | ISO string | Execution timestamp |

**Sources:** [benchmarks/speed/scripts/logger.py:12-15](), [benchmarks/speed/scripts/logger.py:37-39]()

## Workflow Execution

### Command Structure

The benchmarking system defines two main workflows through `project.yml`:

```mermaid
graph TD
    subgraph "setup_workflow" ["Setup Workflow"]
        download_cmd["download<br/>Install all models"]
        download_spacy["python -m spacy download models"]
        download_others["python download_models.py"]
        download_udpipe["curl UDPipe model"]
    end
    
    subgraph "benchmark_workflow" ["Benchmark Workflow"]
        timing_cpu["timing_cpu<br/>CPU Benchmarks"]
        timing_gpu["timing_gpu<br/>GPU Benchmarks"]
    end
    
    subgraph "timing_commands" ["Timing Commands"]
        cpu_spacy["run_nlp.py spacy models False"]
        cpu_others["run_nlp.py other libraries False"]
        gpu_spacy["run_nlp.py spacy models True"]
        gpu_others["run_nlp.py other libraries True"]
    end
    
    download_cmd --> download_spacy
    download_cmd --> download_others
    download_cmd --> download_udpipe
    
    timing_cpu --> cpu_spacy
    timing_cpu --> cpu_others
    timing_gpu --> gpu_spacy
    timing_gpu --> gpu_others
```

**Sources:** [benchmarks/speed/project.yml:23-28](), [benchmarks/speed/project.yml:44-77]()

### Batch Size Configuration

Different libraries use varying batch processing strategies:

| Library | Batch Strategy | Implementation | Default Size |
|---------|---------------|----------------|--------------|
| spaCy | Native `pipe()` | `nlp.pipe(texts, batch_size=batch_size)` | 256 |
| HuggingFace | `minibatch()` | `minibatch(texts, batch_size // 20)` | 256 ÷ 20 |
| Stanza | Text concatenation | `rebatch_texts(texts, batch_size)` | 256 |
| Flair | Text concatenation | `rebatch_texts(texts, batch_size)` | 256 |
| UDPipe | Text concatenation | `rebatch_texts(texts, batch_size)` | 256 |

**Sources:** [benchmarks/speed/scripts/run_nlp.py:15](), [benchmarks/speed/scripts/run_nlp.py:91-93](), [benchmarks/speed/scripts/run_nlp.py:112-117](), [benchmarks/speed/scripts/run_nlp.py:139-143](), [benchmarks/speed/scripts/run_nlp.py:161-166](), [benchmarks/speed/scripts/run_nlp.py:177-188]()

## CI/CD Integration

### Buildkite Pipeline Configuration

The speed benchmarking system integrates with Buildkite CI through a dedicated pipeline:

```mermaid
graph TD
    subgraph "buildkite_pipeline" ["Buildkite Pipeline"]
        trigger["Pipeline Trigger"]
        workspace["Setup Workspace<br/>/mnt/scratch/tmp/speed-benchmark/"]
        copy_files["Copy benchmarks/speed/*"]
        venv_setup["Python 3.8 venv creation"]
    end
    
    subgraph "dependency_install" ["Dependency Installation"]
        pip_upgrade["pip install -U setuptools wheel pip"]
        requirements["pip install -r requirements.txt"]
        pathy_install["pip install pathy[gcs]"]
    end
    
    subgraph "weasel_execution" ["Weasel Execution"]
        assets_cmd["python -m spacy project assets"]
        setup_cmd["python -m spacy project run setup"]
        benchmark_cmd["python -m spacy project run benchmark"]
    end
    
    subgraph "infrastructure" ["Infrastructure"]
        queue_config["queue: long-gpu"]
        retry_config["retry: automatic, limit: 5"]
        env_vars["WORK, TMP_DIR variables"]
    end
    
    trigger --> workspace
    workspace --> copy_files
    copy_files --> venv_setup
    venv_setup --> dependency_install
    dependency_install --> weasel_execution
    infrastructure --> buildkite_pipeline
```

**Sources:** [.buildkite/speed.yml:1-26]()

### Environment Configuration

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `WORK` | `/mnt/scratch/tmp/speed-benchmark/` | Working directory |
| `TMP_DIR` | `/mnt/scratch/tmp/speed-benchmark/` | Temporary files |
| `queue` | `long-gpu` | GPU-enabled build agents |
| Python version | `3.8` | Consistent runtime environment |

**Sources:** [.buildkite/speed.yml:18-25]()

## Dependencies and Requirements

### Library Dependencies

The system requires specific versions of NLP libraries for consistent benchmarking:

```
spacy-transformers>=1.0.5,<1.2.0
stanza>=1.3.0,<1.5.0
conllu>=4.4,<4.4.3
flair>=0.6.0,<0.12.0
ufal.udpipe
```

**Sources:** [benchmarks/speed/requirements.txt:1-6]()

### Error Handling

The benchmarking system implements comprehensive error handling to ensure continuity:

```mermaid
graph TD
    start["main() execution"] --> try_block["try: benchmark execution"]
    try_block --> success["Successful completion"]
    try_block --> exception["Exception caught"]
    
    exception --> log_error["msg.info() error details"]
    log_error --> traceback["traceback.format_exc()"]
    traceback --> continue["Continue with next library"]
    
    success --> log_results["log_run() metrics"]
    continue --> next_benchmark["Next library benchmark"]
    log_results --> next_benchmark
```

**Sources:** [benchmarks/speed/scripts/run_nlp.py:53-57]()

---

# Page: Notable Projects

# Notable Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/nel/project.yml](benchmarks/nel/project.yml)
- [benchmarks/nel/scripts/candidate_generation/base.py](benchmarks/nel/scripts/candidate_generation/base.py)
- [benchmarks/nel/scripts/candidate_generation/embeddings.py](benchmarks/nel/scripts/candidate_generation/embeddings.py)
- [benchmarks/nel/scripts/clean_data.py](benchmarks/nel/scripts/clean_data.py)
- [benchmarks/nel/scripts/compare_evaluations.py](benchmarks/nel/scripts/compare_evaluations.py)
- [benchmarks/nel/scripts/compile_corpora.py](benchmarks/nel/scripts/compile_corpora.py)
- [benchmarks/nel/scripts/datasets/dataset.py](benchmarks/nel/scripts/datasets/dataset.py)
- [benchmarks/nel/scripts/datasets/evaluation.py](benchmarks/nel/scripts/datasets/evaluation.py)
- [benchmarks/nel/scripts/datasets/mewsli_9.py](benchmarks/nel/scripts/datasets/mewsli_9.py)
- [benchmarks/nel/scripts/datasets/utils.py](benchmarks/nel/scripts/datasets/utils.py)
- [benchmarks/nel/scripts/evaluate.py](benchmarks/nel/scripts/evaluate.py)
- [benchmarks/nel/scripts/train.sh](benchmarks/nel/scripts/train.sh)
- [tutorials/nel_emerson/.gitignore](tutorials/nel_emerson/.gitignore)
- [tutorials/nel_emerson/project.yml](tutorials/nel_emerson/project.yml)
- [tutorials/nel_emerson/scripts/__init__.py](tutorials/nel_emerson/scripts/__init__.py)
- [tutorials/nel_emerson/scripts/create_corpus.py](tutorials/nel_emerson/scripts/create_corpus.py)
- [tutorials/nel_emerson/scripts/create_kb.py](tutorials/nel_emerson/scripts/create_kb.py)
- [tutorials/nel_emerson/scripts/custom_functions.py](tutorials/nel_emerson/scripts/custom_functions.py)
- [tutorials/nel_emerson/scripts/el_recipe.py](tutorials/nel_emerson/scripts/el_recipe.py)
- [tutorials/nel_emerson/scripts/evaluate.py](tutorials/nel_emerson/scripts/evaluate.py)
- [tutorials/rel_component/scripts/rel_model.py](tutorials/rel_component/scripts/rel_model.py)

</details>



This page provides detailed coverage of significant individual projects within the spaCy Projects repository that showcase important NLP techniques and serve as comprehensive examples. These projects demonstrate advanced implementations of entity linking, benchmarking systems, and specialized NLP workflows that go beyond basic tutorials.

For information about the broader project template categories, see [Project Categories](#3). For details about the core Weasel framework that orchestrates these projects, see [Weasel Framework](#2).

## Entity Linking Tutorial: Emerson Disambiguation

The `tutorials/nel_emerson/` project serves as a comprehensive example of Named Entity Linking (NEL) implementation, specifically focusing on disambiguating mentions of "Emerson" to unique Wikidata identifiers. This project demonstrates the complete workflow from knowledge base creation to model training and evaluation.

### Project Architecture and Components

```mermaid
graph TB
    subgraph "Input Assets"
        ET["emerson_input_text.txt<br/>Raw text data"]
        EA["emerson_annotated_text.jsonl<br/>Manual annotations"]
        EC["entities.csv<br/>Entity definitions"]
    end
    
    subgraph "Knowledge Base Creation"
        CKB["create_kb.py<br/>KB construction script"]
        KB["my_kb<br/>InMemoryLookupKB instance"]
        NLP["my_nlp<br/>spaCy pipeline"]
        VEC["en_core_web_md<br/>Pretrained vectors"]
    end
    
    subgraph "Corpus Generation"
        CC["create_corpus.py<br/>Training data preparation"]
        TRAIN["train.spacy<br/>Training corpus"]
        DEV["dev.spacy<br/>Development corpus"]
    end
    
    subgraph "Model Training"
        CFG["nel_entityruler.cfg<br/>Training configuration"]
        CF["custom_functions.py<br/>Custom readers/components"]
        MODEL["model-best<br/>Trained EL component"]
    end
    
    subgraph "Evaluation"
        EVAL["evaluate.py<br/>Performance assessment"]
        RESULTS["Evaluation metrics<br/>and predictions"]
    end
    
    ET --> CKB
    EA --> CC
    EC --> CKB
    VEC --> CKB
    CKB --> KB
    CKB --> NLP
    KB --> CC
    NLP --> CC
    CC --> TRAIN
    CC --> DEV
    CFG --> MODEL
    CF --> MODEL
    TRAIN --> MODEL
    DEV --> MODEL
    MODEL --> EVAL
    DEV --> EVAL
    EVAL --> RESULTS
```

Sources: [tutorials/nel_emerson/project.yml:1-106](), [tutorials/nel_emerson/scripts/create_kb.py:1-66](), [tutorials/nel_emerson/scripts/create_corpus.py:1-55]()

### Knowledge Base Construction Process

The knowledge base creation follows a structured approach using the `InMemoryLookupKB` class:

```mermaid
graph LR
    subgraph "Entity Data Processing"
        CSV["entities.csv<br/>QID,Name,Description"]
        LOAD["_load_entities()<br/>Parse CSV data"]
        DICTS["name_dict, desc_dict<br/>Entity mappings"]
    end
    
    subgraph "Vector Encoding"
        NLP_MODEL["en_core_web_md<br/>spaCy model"]
        DESC_PROC["Description processing<br/>doc.vector extraction"]
        VECTORS["Entity vectors<br/>300-dimensional"]
    end
    
    subgraph "KB Population"
        ADD_ENT["kb.add_entity()<br/>Entity registration"]
        ADD_ALIAS["kb.add_alias()<br/>Alias mapping"]
        PROB_CALC["Prior probabilities<br/>P(entity|alias)"]
    end
    
    CSV --> LOAD
    LOAD --> DICTS
    DICTS --> DESC_PROC
    NLP_MODEL --> DESC_PROC
    DESC_PROC --> VECTORS
    VECTORS --> ADD_ENT
    DICTS --> ADD_ALIAS
    ADD_ALIAS --> PROB_CALC
```

The knowledge base construction implements specific probability assignments:
- Unique entity names receive 100% prior probability: `kb.add_alias(alias=name, entities=[qid], probabilities=[1])`
- The ambiguous term "Emerson" receives distributed probabilities: `probs = [0.3 for qid in qids]`

Sources: [tutorials/nel_emerson/scripts/create_kb.py:21-43](), [tutorials/nel_emerson/scripts/create_kb.py:49-62]()

### Training Data Pipeline

The corpus creation process transforms manual annotations into spaCy training format:

```mermaid
graph TB
    subgraph "Annotation Processing"
        JSONL["emerson_annotated_text.jsonl<br/>Prodigy annotations"]
        PARSE["JSON line parsing<br/>extract text and spans"]
        FILTER["Answer filtering<br/>accept == 'accept'"]
    end
    
    subgraph "spaCy Doc Creation"
        MAKE_DOC["nlp.make_doc()<br/>Tokenization"]
        CHAR_SPAN["doc.char_span()<br/>Entity alignment"]
        ENT_ASSIGN["doc.ents assignment<br/>Entity linking"]
    end
    
    subgraph "Corpus Split"
        COUNTER["Counter(gold_ids)<br/>Entity distribution"]
        SPLIT["8 train + 2 dev<br/>per entity type"]
        DOCBIN["DocBin serialization<br/>Binary format"]
    end
    
    JSONL --> PARSE
    PARSE --> FILTER
    FILTER --> MAKE_DOC
    MAKE_DOC --> CHAR_SPAN
    CHAR_SPAN --> ENT_ASSIGN
    ENT_ASSIGN --> COUNTER
    COUNTER --> SPLIT
    SPLIT --> DOCBIN
```

The training data maintains balanced representation across entity types, with each of the three Emerson entities (Q312545, Q48226, Q215952) receiving equal training and development examples.

Sources: [tutorials/nel_emerson/scripts/create_corpus.py:9-51]()

## NEL Benchmark System

The `benchmarks/nel/` project implements a comprehensive benchmarking framework for Named Entity Linking approaches, supporting multiple datasets and evaluation methodologies. This system provides a production-ready infrastructure for comparing NEL techniques across different candidate generation and entity disambiguation strategies.

### System Architecture Overview

```mermaid
graph TB
    subgraph "Data Management"
        MEWSLI["mewsli_9/<br/>Benchmark dataset"]
        WIKID["wikid/<br/>Wikipedia processing"]
        ASSETS["assets/<br/>Processed data"]
    end
    
    subgraph "Core Processing Pipeline"
        DATASET["Dataset<br/>Abstract base class"]
        MEWSLI_DS["Mewsli9Dataset<br/>Concrete implementation"]
        PARSE["parse_corpus()<br/>Entity extraction"]
        COMPILE["compile_corpora()<br/>Train/dev/test split"]
    end
    
    subgraph "Knowledge Infrastructure"
        WIKI_DB["wiki.sqlite3<br/>Wikipedia database"]
        KB_CREATE["wikid create_kb<br/>Knowledge base generation"]
        NLP_BASE["nlp/<br/>Base spaCy model"]
    end
    
    subgraph "Training & Evaluation"
        TRAIN_SH["train.sh<br/>Training orchestration"]
        MODEL_BEST["model-best/<br/>Trained NEL model"]
        EVALUATE["evaluate.py<br/>Performance measurement"]
        COMPARE["compare_evaluations.py<br/>Multi-run comparison"]
    end
    
    MEWSLI --> MEWSLI_DS
    WIKID --> WIKI_DB
    WIKI_DB --> KB_CREATE
    KB_CREATE --> NLP_BASE
    MEWSLI_DS --> PARSE
    PARSE --> COMPILE
    COMPILE --> TRAIN_SH
    TRAIN_SH --> MODEL_BEST
    MODEL_BEST --> EVALUATE
    EVALUATE --> COMPARE
```

Sources: [benchmarks/nel/project.yml:1-163](), [benchmarks/nel/scripts/datasets/dataset.py:34-407]()

### Dataset Processing Framework

The benchmark system uses an abstract `Dataset` class with concrete implementations for different benchmark datasets:

```mermaid
graph LR
    subgraph "Abstract Interface"
        DATASET_BASE["Dataset<br/>ABC base class"]
        METHODS["parse_corpus()<br/>compile_corpora()<br/>evaluate()<br/>compare_evaluations()"]
    end
    
    subgraph "Mewsli-9 Implementation"
        MEWSLI_IMPL["Mewsli9Dataset<br/>Concrete implementation"]
        PARSE_IMPL["_parse_corpus()<br/>TSV processing"]
        ANNOTATE_IMPL["_create_annotated_docs()<br/>spaCy Doc creation"]
    end
    
    subgraph "Entity Resolution"
        FETCH_INFO["fetch_entity_information()<br/>Wikidata lookup"]
        CREATE_SPANS["create_spans_from_doc_annotation()<br/>Span alignment"]
        HARMONIZE["harmonize_with_doc_ents<br/>NER pipeline filtering"]
    end
    
    DATASET_BASE --> METHODS
    DATASET_BASE --> MEWSLI_IMPL
    MEWSLI_IMPL --> PARSE_IMPL
    MEWSLI_IMPL --> ANNOTATE_IMPL
    PARSE_IMPL --> FETCH_INFO
    ANNOTATE_IMPL --> CREATE_SPANS
    CREATE_SPANS --> HARMONIZE
```

The dataset processing handles complex entity alignment and overlap resolution through the `create_spans_from_doc_annotation()` function, which manages conflicting annotations and maintains consistency with NER pipeline outputs.

Sources: [benchmarks/nel/scripts/datasets/dataset.py:89-176](), [benchmarks/nel/scripts/datasets/mewsli_9.py:14-99](), [benchmarks/nel/scripts/datasets/utils.py:66-153]()

### Evaluation Methodology

The benchmark implements comprehensive evaluation metrics across multiple baseline approaches:

```mermaid
graph TB
    subgraph "Evaluation Metrics Infrastructure"
        METRICS["Metrics<br/>true_pos, false_pos, false_neg"]
        CALC["calculate_precision()<br/>calculate_recall()<br/>calculate_fscore()"]
        UPDATE["update_results()<br/>Metric aggregation"]
    end
    
    subgraph "Evaluation Strategies"
        BASELINE["DisambiguationBaselineResults<br/>Random, Prior, Oracle"]
        TRAINED["EvaluationResults<br/>Trained model performance"]
        CANDIDATE["Candidate generation<br/>evaluation"]
        SPACYFISHING["spacyfishing<br/>External system comparison"]
    end
    
    subgraph "Result Reporting"
        PRETTY["prettytable<br/>Console output"]
        CSV_OUT["CSV export<br/>Persistent storage"]
        COMPARE_TABLE["Comparison tables<br/>Multi-run analysis"]
    end
    
    METRICS --> CALC
    METRICS --> UPDATE
    UPDATE --> BASELINE
    UPDATE --> TRAINED
    UPDATE --> CANDIDATE
    UPDATE --> SPACYFISHING
    BASELINE --> PRETTY
    TRAINED --> PRETTY
    CANDIDATE --> PRETTY
    SPACYFISHING --> PRETTY
    PRETTY --> CSV_OUT
    CSV_OUT --> COMPARE_TABLE
```

The evaluation system supports multiple comparison strategies:
- **Random baseline**: Random candidate selection from available options
- **Prior baseline**: Selection based on entity frequency (`prior_prob`)
- **Oracle baseline**: Perfect selection (upper bound performance)
- **Trained model**: Actual NEL model performance
- **Candidate generation**: Evaluation of candidate recall before disambiguation

Sources: [benchmarks/nel/scripts/datasets/evaluation.py:20-293](), [benchmarks/nel/scripts/datasets/dataset.py:208-375]()

### Candidate Generation Framework

The benchmark includes extensible candidate generation approaches through the `NearestNeighborCandidateSelector` architecture:

```mermaid
graph LR
    subgraph "Abstract Candidate Selection"
        SELECTOR_BASE["NearestNeighborCandidateSelector<br/>ABC interface"]
        CALL_METHOD["__call__()<br/>Main entry point"]
        INIT_STRUCT["_init_lookup_structure()<br/>Setup method"]
        FETCH_CANDS["_fetch_candidates()<br/>Retrieval method"]
    end
    
    subgraph "Embedding-based Implementation"
        EMB_SELECTOR["EmbeddingCandidateSelector<br/>Cosine similarity search"]
        SKLEARN_NN["NearestNeighbors<br/>scikit-learn backend"]
        FUZZY_MATCH["normalized_similarity<br/>String matching filter"]
    end
    
    subgraph "Knowledge Integration"
        KB_VECTORS["kb.get_vector()<br/>Entity embeddings"]
        SPAN_VECTOR["span.vector<br/>Mention representation"]
        LEXICAL_FILTER["lexical_similarity_cutoff<br/>String similarity threshold"]
    end
    
    SELECTOR_BASE --> CALL_METHOD
    SELECTOR_BASE --> INIT_STRUCT
    SELECTOR_BASE --> FETCH_CANDS
    SELECTOR_BASE --> EMB_SELECTOR
    EMB_SELECTOR --> SKLEARN_NN
    EMB_SELECTOR --> FUZZY_MATCH
    INIT_STRUCT --> KB_VECTORS
    FETCH_CANDS --> SPAN_VECTOR
    FUZZY_MATCH --> LEXICAL_FILTER
```

The embedding-based candidate generation combines semantic similarity (cosine distance in embedding space) with lexical similarity (string matching) to identify potential entity candidates for disambiguation.

Sources: [benchmarks/nel/scripts/candidate_generation/base.py:15-72](), [benchmarks/nel/scripts/candidate_generation/embeddings.py:13-53]()

## Advanced Configuration and Workflow Management

Both notable projects demonstrate sophisticated configuration management and workflow orchestration patterns that serve as templates for complex NLP projects.

### Project Configuration Patterns

The projects use consistent variable management and dependency tracking:

```mermaid
graph TB
    subgraph "Configuration Variables"
        VARS["vars:<br/>name, config, vectors_model<br/>annotations, entities, kb"]
        DIRS["directories:<br/>assets, training, configs<br/>scripts, corpus, notebooks"]
        ASSETS["assets:<br/>dest, description, checksum"]
    end
    
    subgraph "Command Dependencies"
        DEPS["deps:<br/>Input file tracking"]
        OUTPUTS["outputs_no_cache:<br/>Generated artifacts"]
        WORKFLOWS["workflows:<br/>Command sequences"]
    end
    
    subgraph "Execution Control"
        CACHING["Dependency-based caching<br/>Smart re-execution"]
        PARALLEL["Parallel execution<br/>where possible"]
        ERROR_HANDLING["Error propagation<br/>and cleanup"]
    end
    
    VARS --> DEPS
    DIRS --> OUTPUTS
    ASSETS --> DEPS
    DEPS --> WORKFLOWS
    OUTPUTS --> WORKFLOWS
    WORKFLOWS --> CACHING
    CACHING --> PARALLEL
    PARALLEL --> ERROR_HANDLING
```

Both projects implement comprehensive cleanup commands and intermediate file management, ensuring reproducible builds and efficient resource utilization.

Sources: [tutorials/nel_emerson/project.yml:3-105](), [benchmarks/nel/project.yml:3-163]()

---

# Page: Entity Linking Projects

# Entity Linking Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/nel/project.yml](benchmarks/nel/project.yml)
- [benchmarks/nel/scripts/candidate_generation/base.py](benchmarks/nel/scripts/candidate_generation/base.py)
- [benchmarks/nel/scripts/candidate_generation/embeddings.py](benchmarks/nel/scripts/candidate_generation/embeddings.py)
- [benchmarks/nel/scripts/clean_data.py](benchmarks/nel/scripts/clean_data.py)
- [benchmarks/nel/scripts/compare_evaluations.py](benchmarks/nel/scripts/compare_evaluations.py)
- [benchmarks/nel/scripts/compile_corpora.py](benchmarks/nel/scripts/compile_corpora.py)
- [benchmarks/nel/scripts/datasets/dataset.py](benchmarks/nel/scripts/datasets/dataset.py)
- [benchmarks/nel/scripts/datasets/evaluation.py](benchmarks/nel/scripts/datasets/evaluation.py)
- [benchmarks/nel/scripts/datasets/mewsli_9.py](benchmarks/nel/scripts/datasets/mewsli_9.py)
- [benchmarks/nel/scripts/datasets/utils.py](benchmarks/nel/scripts/datasets/utils.py)
- [benchmarks/nel/scripts/evaluate.py](benchmarks/nel/scripts/evaluate.py)
- [benchmarks/nel/scripts/train.sh](benchmarks/nel/scripts/train.sh)
- [tutorials/nel_emerson/.gitignore](tutorials/nel_emerson/.gitignore)
- [tutorials/nel_emerson/project.yml](tutorials/nel_emerson/project.yml)
- [tutorials/nel_emerson/scripts/__init__.py](tutorials/nel_emerson/scripts/__init__.py)
- [tutorials/nel_emerson/scripts/create_corpus.py](tutorials/nel_emerson/scripts/create_corpus.py)
- [tutorials/nel_emerson/scripts/create_kb.py](tutorials/nel_emerson/scripts/create_kb.py)
- [tutorials/nel_emerson/scripts/custom_functions.py](tutorials/nel_emerson/scripts/custom_functions.py)
- [tutorials/nel_emerson/scripts/el_recipe.py](tutorials/nel_emerson/scripts/el_recipe.py)
- [tutorials/nel_emerson/scripts/evaluate.py](tutorials/nel_emerson/scripts/evaluate.py)
- [tutorials/rel_component/scripts/rel_model.py](tutorials/rel_component/scripts/rel_model.py)

</details>



This document covers the Named Entity Linking (NEL) projects in the repository, which demonstrate how to build and benchmark entity linking systems using spaCy. Entity linking involves identifying entity mentions in text and linking them to unique identifiers in a knowledge base.

The repository contains two main entity linking implementations: a step-by-step tutorial project (`tutorials/nel_emerson/`) that teaches entity linking concepts through a concrete example, and a comprehensive benchmarking system (`benchmarks/nel/`) that evaluates NEL approaches at scale using standardized datasets.

For text classification projects, see [Text Classification Projects](#5.2). For general NER without linking, see [Named Entity Recognition Projects](#5.3).

## NEL Emerson Tutorial System

The NEL Emerson tutorial is an educational project that demonstrates entity linking by disambiguating mentions of "Emerson" to three specific people: an Australian tennis player (Q312545), an American writer (Q48226), and a Brazilian footballer (Q215952).

### Tutorial Architecture

```mermaid
graph TB
    subgraph "Knowledge Base Creation"
        entities_csv["entities.csv<br/>Entity definitions"]
        create_kb_py["create_kb.py<br/>InMemoryLookupKB creation"]
        kb_file["temp/my_kb<br/>Serialized KB"]
        nlp_model["temp/my_nlp<br/>Base NLP model"]
    end
    
    subgraph "Corpus Generation"
        annotations["emerson_annotated_text.jsonl<br/>Manual annotations"]
        create_corpus_py["create_corpus.py<br/>DocBin creation"]
        train_spacy["corpus/train.spacy"]
        dev_spacy["corpus/dev.spacy"]
    end
    
    subgraph "Training Pipeline"
        config_cfg["nel_entityruler.cfg<br/>Training config"]
        custom_functions_py["custom_functions.py<br/>MyCorpus.v1 reader"]
        spacy_train["spacy train command"]
        model_best["training/model-best"]
    end
    
    subgraph "Evaluation"
        evaluate_py["evaluate.py<br/>Example evaluation"]
        results["Performance metrics"]
    end
    
    entities_csv --> create_kb_py
    create_kb_py --> kb_file
    create_kb_py --> nlp_model
    
    annotations --> create_corpus_py
    nlp_model --> create_corpus_py
    create_corpus_py --> train_spacy
    create_corpus_py --> dev_spacy
    
    config_cfg --> spacy_train
    custom_functions_py --> spacy_train
    kb_file --> spacy_train
    nlp_model --> spacy_train
    train_spacy --> spacy_train
    dev_spacy --> spacy_train
    spacy_train --> model_best
    
    model_best --> evaluate_py
    dev_spacy --> evaluate_py
    evaluate_py --> results
```

Sources: [tutorials/nel_emerson/project.yml:1-106](), [tutorials/nel_emerson/scripts/create_kb.py:1-66](), [tutorials/nel_emerson/scripts/create_corpus.py:1-54](), [tutorials/nel_emerson/scripts/evaluate.py:1-43]()

### Knowledge Base Construction

The tutorial uses `InMemoryLookupKB` to create a knowledge base from entity definitions. The `create_kb.py` script processes entity information and creates both the knowledge base and base NLP model:

| Component | Purpose | Key Code |
|-----------|---------|----------|
| Entity loading | Parse CSV entity definitions | `_load_entities()` function |
| Vector encoding | Create entity vectors from descriptions | `desc_doc.vector` |
| KB population | Add entities and aliases | `kb.add_entity()`, `kb.add_alias()` |
| Alias probabilities | Set prior probabilities | `probabilities=[0.3, 0.3, 0.3]` |

The knowledge base creation involves several steps:
1. Load entity definitions from [tutorials/nel_emerson/scripts/create_kb.py:49-61]()
2. Create vectors for entity descriptions using `nlp(desc).vector` [tutorials/nel_emerson/scripts/create_kb.py:26-29]()
3. Add entities with their vectors and frequencies [tutorials/nel_emerson/scripts/create_kb.py:25-29]()
4. Create aliases with prior probabilities [tutorials/nel_emerson/scripts/create_kb.py:31-38]()

Sources: [tutorials/nel_emerson/scripts/create_kb.py:10-47]()

### Training Data Pipeline

The corpus creation system transforms manual annotations into spaCy training format:

```mermaid
graph LR
    subgraph "Manual Annotation"
        prodigy["Prodigy UI"]
        el_recipe_py["el_recipe.py<br/>Custom recipe"]
        jsonl["emerson_annotated_text.jsonl"]
    end
    
    subgraph "Corpus Processing"
        create_corpus_py["create_corpus.py"]
        docbin_reader["MyCorpus.v1<br/>Custom reader"]
        train_docs["DocBin train"]
        dev_docs["DocBin dev"]
    end
    
    prodigy --> el_recipe_py
    el_recipe_py --> jsonl
    jsonl --> create_corpus_py
    create_corpus_py --> train_docs
    create_corpus_py --> dev_docs
    docbin_reader --> train_docs
    docbin_reader --> dev_docs
```

The corpus creation process includes:
- JSON parsing of annotated examples [tutorials/nel_emerson/scripts/create_corpus.py:14-32]()
- Creating `Doc` objects with entity spans and KB IDs [tutorials/nel_emerson/scripts/create_corpus.py:20-32]()
- Stratified splitting ensuring equal representation per entity [tutorials/nel_emerson/scripts/create_corpus.py:40-47]()
- Custom `MyCorpus.v1` reader for training pipeline integration [tutorials/nel_emerson/scripts/custom_functions.py:9-21]()

Sources: [tutorials/nel_emerson/scripts/create_corpus.py:9-51](), [tutorials/nel_emerson/scripts/custom_functions.py:9-21](), [tutorials/nel_emerson/scripts/el_recipe.py:39-67]()

## NEL Benchmark System

The NEL benchmark provides a comprehensive evaluation framework for entity linking approaches using the Mewsli-9 dataset and Wikipedia knowledge base integration.

### Benchmark Architecture

```mermaid
graph TB
    subgraph "Dataset Management"
        dataset_py["datasets/dataset.py<br/>Base Dataset class"]
        mewsli9_py["datasets/mewsli_9.py<br/>Mewsli9Dataset"]
        wikid_integration["wikid/<br/>Wikipedia integration"]
    end
    
    subgraph "Data Processing"
        download_mewsli9["download_mewsli-9.sh"]
        clean_data_py["clean_data.py"]
        parse_corpus_py["parse_corpus.py"]
        compile_corpora_py["compile_corpora.py"]
    end
    
    subgraph "Knowledge Base"
        wikid_parse["wikid parse<br/>Wikipedia processing"]
        wikid_create_kb["wikid create_kb<br/>KB generation"]
        sqlite_db["wiki.sqlite3<br/>Wikipedia database"]
        kb_output["kb/<br/>Serialized KB"]
    end
    
    subgraph "Candidate Generation"
        base_py["candidate_generation/base.py<br/>NearestNeighborCandidateSelector"]
        embeddings_py["candidate_generation/embeddings.py<br/>EmbeddingCandidateSelector"]
        custom_functions["custom_functions.py<br/>create_candidates_via_embeddings"]
    end
    
    subgraph "Evaluation System"
        evaluation_py["datasets/evaluation.py<br/>EvaluationResults, Metrics"]
        evaluate_py["evaluate.py<br/>Dataset.evaluate()"]
        compare_evaluations_py["compare_evaluations.py"]
    end
    
    dataset_py --> mewsli9_py
    download_mewsli9 --> clean_data_py
    clean_data_py --> parse_corpus_py
    parse_corpus_py --> compile_corpora_py
    
    wikid_integration --> wikid_parse
    wikid_parse --> sqlite_db
    sqlite_db --> wikid_create_kb
    wikid_create_kb --> kb_output
    
    base_py --> embeddings_py
    embeddings_py --> custom_functions
    
    mewsli9_py --> evaluation_py
    evaluation_py --> evaluate_py
    evaluate_py --> compare_evaluations_py
```

Sources: [benchmarks/nel/project.yml:1-163](), [benchmarks/nel/scripts/datasets/dataset.py:34-406](), [benchmarks/nel/scripts/datasets/mewsli_9.py:14-99](), [benchmarks/nel/scripts/datasets/evaluation.py:68-176]()

### Dataset Abstraction System

The benchmark uses an abstract `Dataset` class that provides a common interface for different NEL datasets:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `parse_corpus()` | Extract entities and annotations | Abstract, implemented per dataset |
| `compile_corpora()` | Create train/dev/test splits | Base implementation with filtering |
| `evaluate()` | Run evaluation pipeline | Common evaluation metrics |
| `compare_evaluations()` | Cross-run comparison | Tabular result comparison |

The base `Dataset` class provides resource management through `_load_resource()` [benchmarks/nel/scripts/datasets/dataset.py:177-206]() and path assembly via `assemble_paths()` [benchmarks/nel/scripts/datasets/dataset.py:58-82]().

Sources: [benchmarks/nel/scripts/datasets/dataset.py:34-406]()

### Mewsli-9 Dataset Implementation

The `Mewsli9Dataset` class implements the abstract methods for processing the Mewsli-9 multilingual entity linking dataset:

```mermaid
graph LR
    subgraph "Raw Data"
        mentions_tsv["mentions.tsv<br/>Entity annotations"]
        docs_tsv["docs.tsv<br/>Document metadata"] 
        text_files["text/<br/>Document content"]
    end
    
    subgraph "Processing Pipeline"
        parse_corpus["_parse_corpus()<br/>Extract QIDs and annotations"]
        fetch_entity_info["fetch_entity_information()<br/>Resolve entities via wikid"]
        create_annotated_docs["_create_annotated_docs()<br/>Generate Doc objects"]
    end
    
    subgraph "Output"
        entities_pkl["entities.pkl<br/>Entity objects"]
        annotations_pkl["annotations.pkl<br/>Annotation objects"] 
        spacy_corpora["train/dev/test.spacy<br/>DocBin format"]
    end
    
    mentions_tsv --> parse_corpus
    docs_tsv --> create_annotated_docs
    text_files --> create_annotated_docs
    parse_corpus --> fetch_entity_info
    fetch_entity_info --> entities_pkl
    parse_corpus --> annotations_pkl
    entities_pkl --> create_annotated_docs
    annotations_pkl --> create_annotated_docs
    create_annotated_docs --> spacy_corpora
```

Key processing steps include:
- TSV parsing to extract QIDs and position offsets [benchmarks/nel/scripts/datasets/mewsli_9.py:27-43]()
- Entity resolution through `wikid` integration [benchmarks/nel/scripts/datasets/mewsli_9.py:45-47]()
- Document processing with newline normalization [benchmarks/nel/scripts/datasets/mewsli_9.py:74-76]()
- Span creation with entity harmonization [benchmarks/nel/scripts/datasets/mewsli_9.py:82-92]()

Sources: [benchmarks/nel/scripts/datasets/mewsli_9.py:14-99](), [benchmarks/nel/scripts/datasets/utils.py:25-63]()

### Candidate Generation System

The benchmark implements multiple candidate generation strategies through a plugin architecture:

```mermaid
graph TB
    subgraph "Base Classes"
        base_selector["NearestNeighborCandidateSelector<br/>Abstract base class"]
        candidate_interface["__call__(kb, span, dataset_id, language)<br/>Common interface"]
    end
    
    subgraph "Implementations"
        embedding_selector["EmbeddingCandidateSelector<br/>Cosine similarity in embedding space"]
        sklearn_nn["NearestNeighbors<br/>scikit-learn backend"]
        levenshtein_filter["normalized_similarity<br/>String matching filter"]
    end
    
    subgraph "Integration"
        custom_functions["create_candidates_via_embeddings<br/>spaCy registry function"]
        entity_linker["EntityLinker pipeline component"]
    end
    
    base_selector --> candidate_interface
    base_selector --> embedding_selector
    embedding_selector --> sklearn_nn
    embedding_selector --> levenshtein_filter
    embedding_selector --> custom_functions
    custom_functions --> entity_linker
```

The `EmbeddingCandidateSelector` implements nearest neighbor search in embedding space:
1. Initialize `NearestNeighbors` with cosine metric [benchmarks/nel/scripts/candidate_generation/embeddings.py:18-23]()
2. Fit with entity vectors from knowledge base [benchmarks/nel/scripts/candidate_generation/embeddings.py:20-21]()
3. Query with span vectors and filter by lexical similarity [benchmarks/nel/scripts/candidate_generation/embeddings.py:37-44]()
4. Return KB candidates for matching entities [benchmarks/nel/scripts/candidate_generation/embeddings.py:46-52]()

Sources: [benchmarks/nel/scripts/candidate_generation/base.py:15-72](), [benchmarks/nel/scripts/candidate_generation/embeddings.py:13-53]()

### Evaluation Framework

The evaluation system provides comprehensive metrics for entity linking performance:

| Component | Purpose | Key Metrics |
|-----------|---------|-------------|
| `Metrics` class | Track TP/FP/FN counts | Precision, Recall, F-score |
| `EvaluationResults` | Per-model results | Overall and per-label metrics |
| `DisambiguationBaselineResults` | Baseline comparisons | Random, Prior, Oracle |

The evaluation pipeline includes multiple baseline approaches:
- **Random**: Random selection from candidates [benchmarks/nel/scripts/datasets/evaluation.py:277-278]()
- **Prior**: Selection by highest prior probability [benchmarks/nel/scripts/datasets/evaluation.py:276-276]()
- **Oracle**: Perfect selection (upper bound) [benchmarks/nel/scripts/datasets/evaluation.py:273-274]()
- **Trained**: Model predictions [benchmarks/nel/scripts/datasets/evaluation.py:191-214]()

Results are aggregated across multiple dimensions:
- Overall performance across all entities
- Per-label performance for different entity types  
- Candidate generation evaluation (recall@k)
- External baseline comparison (e.g., spacyfishing)

Sources: [benchmarks/nel/scripts/datasets/evaluation.py:20-66](), [benchmarks/nel/scripts/datasets/evaluation.py:68-176](), [benchmarks/nel/scripts/datasets/evaluation.py:168-189]()

### Training and Evaluation Pipeline

The benchmark provides a complete training and evaluation workflow:

```mermaid
graph LR
    subgraph "Training"
        train_sh["train.sh<br/>Training orchestrator"]
        spacy_train_cmd["spacy train<br/>With custom functions"]
        model_output["training/{dataset}/{run}/model-best"]
    end
    
    subgraph "Evaluation"
        evaluate_py["evaluate.py<br/>Test set evaluation"]
        dataset_evaluate["Dataset.evaluate()<br/>Metrics calculation"]
        csv_output["evaluation/{dataset}/{run}.csv"]
    end
    
    subgraph "Comparison"
        compare_py["compare_evaluations.py<br/>Multi-run comparison"]  
        prettytable["PrettyTable<br/>Formatted output"]
        comparison_csv["comparison-{timestamp}.csv"]
    end
    
    train_sh --> spacy_train_cmd
    spacy_train_cmd --> model_output
    model_output --> evaluate_py
    evaluate_py --> dataset_evaluate
    dataset_evaluate --> csv_output
    csv_output --> compare_py
    compare_py --> prettytable
    compare_py --> comparison_csv
```

The training script `train.sh` orchestrates spaCy training with custom candidate generation:
- Sets up paths for dataset, KB, and base NLP model [benchmarks/nel/scripts/train.sh:12-22]()
- Includes custom functions for candidate generation [benchmarks/nel/scripts/train.sh:21-21]()
- Supports GPU training with configurable device ID [benchmarks/nel/scripts/train.sh:3-3]()

Evaluation provides detailed performance breakdowns:
- Entity-level precision, recall, and F-score
- Label-specific performance analysis
- Baseline comparison across multiple strategies
- Cross-run performance comparison with highlighting

Sources: [benchmarks/nel/scripts/train.sh:1-22](), [benchmarks/nel/scripts/evaluate.py:7-17](), [benchmarks/nel/scripts/compare_evaluations.py:7-17]()

---

# Page: Text Classification Projects

# Text Classification Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/textcat_architectures/configs/config_cmu_bow.cfg](benchmarks/textcat_architectures/configs/config_cmu_bow.cfg)
- [benchmarks/textcat_architectures/configs/config_cmu_cnn.cfg](benchmarks/textcat_architectures/configs/config_cmu_cnn.cfg)
- [benchmarks/textcat_architectures/configs/config_cmu_ensemble.cfg](benchmarks/textcat_architectures/configs/config_cmu_ensemble.cfg)
- [benchmarks/textcat_architectures/configs/config_dbpedia_bow.cfg](benchmarks/textcat_architectures/configs/config_dbpedia_bow.cfg)
- [benchmarks/textcat_architectures/configs/config_dbpedia_cnn.cfg](benchmarks/textcat_architectures/configs/config_dbpedia_cnn.cfg)
- [benchmarks/textcat_architectures/configs/config_dbpedia_ensemble.cfg](benchmarks/textcat_architectures/configs/config_dbpedia_ensemble.cfg)
- [benchmarks/textcat_architectures/configs/config_imdb_bow.cfg](benchmarks/textcat_architectures/configs/config_imdb_bow.cfg)
- [benchmarks/textcat_architectures/configs/config_imdb_cnn.cfg](benchmarks/textcat_architectures/configs/config_imdb_cnn.cfg)
- [benchmarks/textcat_architectures/configs/config_imdb_ensemble.cfg](benchmarks/textcat_architectures/configs/config_imdb_ensemble.cfg)
- [benchmarks/textcat_architectures/project.yml](benchmarks/textcat_architectures/project.yml)
- [tutorials/ner_fashion_brands/README.md](tutorials/ner_fashion_brands/README.md)
- [tutorials/ner_food_ingredients/README.md](tutorials/ner_food_ingredients/README.md)
- [tutorials/textcat_docs_issues/README.md](tutorials/textcat_docs_issues/README.md)
- [tutorials/textcat_docs_issues/project.yml](tutorials/textcat_docs_issues/project.yml)
- [tutorials/textcat_goemotions/README.md](tutorials/textcat_goemotions/README.md)
- [tutorials/textcat_goemotions/configs/cnn_with_pretrained.cfg](tutorials/textcat_goemotions/configs/cnn_with_pretrained.cfg)
- [tutorials/textcat_goemotions/project.yml](tutorials/textcat_goemotions/project.yml)

</details>



This document covers the text classification projects and benchmarking systems within the spaCy Projects repository. These projects demonstrate practical applications of text classification using spaCy's `textcat` and `textcat_multilabel` components, ranging from emotion detection to architecture performance comparisons.

For Named Entity Recognition projects, see [Named Entity Recognition Projects](#5.3). For Entity Linking implementations, see [Entity Linking Projects](#5.1).

## Overview

The repository contains two primary categories of text classification projects:

1. **Tutorial Projects** - Practical examples demonstrating real-world text classification applications
2. **Architecture Benchmarks** - Systematic comparison of different text classification architectures across multiple datasets

These projects showcase spaCy's text classification capabilities using various model architectures including Bag-of-Words (`spacy.TextCatBOW.v1`), CNN-based models (`spacy.TextCatCNN.v1`), and ensemble approaches (`spacy.TextCatEnsemble.v2`).

## Tutorial Projects

### GoEmotions Emotion Classification

The primary tutorial project implements emotion classification using the GoEmotions dataset from Reddit posts. This project demonstrates both traditional and transformer-based approaches to multi-class text classification.

```mermaid
graph TB
    subgraph "GoEmotions Tutorial System"
        GD["GoEmotions Dataset<br/>Reddit emotions data"] --> CP["convert_corpus.py<br/>Data preprocessing"]
        CP --> SC["corpus/*.spacy<br/>Binary format"]
        
        SC --> TC["textcat component<br/>factory=textcat"]
        
        CC["configs/cnn.cfg<br/>CNN configuration"] --> TC
        BC["configs/bert.cfg<br/>Transformer configuration"] --> TC
        
        TC --> TM["training/*/model-best<br/>Trained models"]
        TM --> VM["visualize_model.py<br/>Streamlit visualization"]
        TM --> AS["assemble command<br/>Pipeline combination"]
    end
    
    subgraph "Architecture Options"
        CNN["spacy.MaxoutWindowEncoder.v2<br/>CNN-based tok2vec"]
        BERT["spacy-transformers<br/>BERT-based model"]
    end
    
    CC --> CNN
    BC --> BERT
```

**Key Components:**
- **Data Processing**: [tutorials/textcat_goemotions/scripts/convert_corpus.py]() converts TSV format to spaCy's binary format
- **Model Architectures**: Supports both CNN ([tutorials/textcat_goemotions/configs/cnn.cfg:77-83]()) and BERT configurations ([tutorials/textcat_goemotions/configs/bert.cfg]())
- **Pipeline Assembly**: [tutorials/textcat_goemotions/configs/cnn_with_pretrained.cfg]() demonstrates combining textcat with pretrained components

**Sources:** [tutorials/textcat_goemotions/project.yml](), [tutorials/textcat_goemotions/README.md:1-199]()

### GitHub Issues Documentation Classifier

A binary classification project that predicts whether GitHub issue titles relate to documentation using the `textcat_multilabel` component.

```mermaid
graph LR
    subgraph "Binary Classification System"
        GI["GitHub Issues<br/>Raw text data"] --> PP["scripts/preprocess.py<br/>JSONL to spaCy conversion"]
        PP --> BC["corpus/*.spacy<br/>Binary corpus"]
        BC --> TC["textcat_multilabel<br/>Binary classifier"]
        TC --> TM["training/model-best<br/>Binary model"]
    end
    
    subgraph "Data Format"
        JF["JSONL Format<br/>accept/reject labels"] --> PP
    end
```

This project uses `textcat_multilabel` for binary classification with a single `DOCUMENTATION` label, demonstrating an alternative to using `textcat` with two mutually exclusive labels.

**Sources:** [tutorials/textcat_docs_issues/project.yml:1-74](), [tutorials/textcat_docs_issues/README.md:1-101]()

## Architecture Benchmarking System

The textcat architectures benchmark provides systematic performance comparison across three model types and multiple datasets.

```mermaid
graph TB
    subgraph "Textcat Architectures Benchmark"
        IMDB["assets/aclImdb<br/>Movie sentiment data"] --> ARCH{Architecture Types}
        DBP["assets/dbpedia_csv<br/>Ontology classification"] --> ARCH
        CMU["assets/MovieSummaries<br/>Genre classification"] --> ARCH
        
        ARCH --> BOW["spacy.TextCatBOW.v1<br/>Bag of Words"]
        ARCH --> CNN["spacy.TextCatCNN.v1<br/>Convolutional NN"]  
        ARCH --> ENS["spacy.TextCatEnsemble.v2<br/>BOW + CNN Ensemble"]
        
        BOW --> RES["results/*/bow/<br/>Performance metrics"]
        CNN --> RES
        ENS --> RES
        
        RES --> SUM["summarize_results.py<br/>Performance analysis"]
    end
    
    subgraph "Model Configurations"
        BOW --> BOWCFG["config_*_bow.cfg<br/>ngram_size=1"]
        CNN --> CNNCFG["config_*_cnn.cfg<br/>HashEmbedCNN"]
        ENS --> ENSCFG["config_*_ensemble.cfg<br/>Combined approach"]
    end
```

### Architecture Comparison

| Architecture | spaCy Component | Key Features |
|-------------|----------------|-------------|
| **Bag of Words** | `spacy.TextCatBOW.v1` | Simple n-gram features, fast training |
| **CNN** | `spacy.TextCatCNN.v1` | `HashEmbedCNN.v1` embeddings, window-based features |
| **Ensemble** | `spacy.TextCatEnsemble.v2` | Combines BOW linear model with CNN tok2vec |

**Training Configuration**: All architectures use consistent training parameters defined in [benchmarks/textcat_architectures/project.yml:6-8]():
- `epochs: 10`
- `dropout: 0.1`
- `train_limit: 2000`, `dev_limit: 500`

**Sources:** [benchmarks/textcat_architectures/project.yml:1-85](), [benchmarks/textcat_architectures/configs/]()

## Core Text Classification Components

### TextCat Component Factory

The `textcat` factory creates text classification components with configurable architectures:

```mermaid
graph LR
    subgraph "TextCat Component System"
        TF["factory = textcat<br/>threshold = 0.5"] --> MOD{Model Architecture}
        
        MOD --> BOW["@architectures = spacy.TextCatBOW.v1<br/>exclusive_classes, ngram_size"]
        MOD --> CNN["@architectures = spacy.TextCatCNN.v1<br/>tok2vec pipeline"]
        MOD --> ENS["@architectures = spacy.TextCatEnsemble.v2<br/>linear_model + tok2vec"]
        
        CNN --> T2V["tok2vec.embed<br/>MultiHashEmbed.v1"]
        CNN --> ENC["tok2vec.encode<br/>MaxoutWindowEncoder.v2"]
        
        ENS --> LIN["linear_model<br/>TextCatBOW.v1"]
        ENS --> T2V
    end
```

### Training Score Weights

Text classification models use multiple evaluation metrics configured in the training score weights:

```ini
[training.score_weights]
cats_score = 0.52          # Primary metric
cats_micro_f = 0.16        # Micro-averaged F1
cats_macro_f = 0.16        # Macro-averaged F1
cats_macro_auc = 0.16      # Macro-averaged AUC
```

**Sources:** [benchmarks/textcat_architectures/configs/config_imdb_bow.cfg:85-96](), [benchmarks/textcat_architectures/configs/config_dbpedia_cnn.cfg:93-104]()

## Training Workflows

### Standard Text Classification Pipeline

All text classification projects follow a consistent Weasel workflow pattern:

```mermaid
graph LR
    subgraph "Text Classification Workflow"
        A["weasel assets<br/>Download datasets"] --> P["preprocess<br/>Convert to .spacy format"]
        P --> T["train<br/>spacy train configs/*.cfg"]
        T --> E["evaluate<br/>spacy evaluate on test"]
        E --> PK["package<br/>spacy package for distribution"]
        
        T --> V["visualize<br/>Streamlit interactive demo"]
    end
    
    subgraph "Configuration Management"
        CV["vars.config<br/>Architecture selection"] --> T
        CGF["configs/*.cfg<br/>Model configuration"] --> T
    end
```

### Data Preprocessing Pipeline

Text classification projects implement consistent data conversion workflows:

```python
# Common preprocessing pattern
python scripts/convert_corpus.py  # GoEmotions
python scripts/preprocess.py      # GitHub issues
```

The preprocessing converts various input formats (TSV, JSONL) to spaCy's binary `.spacy` format for efficient training.

**Sources:** [tutorials/textcat_goemotions/project.yml:61-73](), [tutorials/textcat_docs_issues/project.yml:41-52]()

## Data Formats and Readers

### Dataset Readers

The benchmark system uses specialized corpus readers for different datasets:

| Reader | Dataset | Configuration |
|--------|---------|---------------|
| `ml_datasets.imdb_sentiment.v1` | IMDB movie reviews | Binary sentiment classification |
| `ml_datasets.dbpedia.v1` | DBPedia ontology | Multi-class topic classification |  
| `ml_datasets.cmu_movies.v1` | CMU movie summaries | Multi-label genre classification |

### Training Data Limits

Benchmark configurations use consistent data limits for fair comparison:
- `train_limit: 2000` - Training examples per dataset
- `dev_limit: 500` - Development examples per dataset

**Sources:** [benchmarks/textcat_architectures/configs/config_imdb_ensemble.cfg:58-62](), [benchmarks/textcat_architectures/configs/config_dbpedia_bow.cfg:38-41]()

---

# Page: Named Entity Recognition Projects

# Named Entity Recognition Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/huggingface_hub/.gitignore](integrations/huggingface_hub/.gitignore)
- [integrations/huggingface_hub/README.md](integrations/huggingface_hub/README.md)
- [integrations/huggingface_hub/assets/.gitattributes](integrations/huggingface_hub/assets/.gitattributes)
- [integrations/huggingface_hub/assets/fashion_brands_eval.jsonl](integrations/huggingface_hub/assets/fashion_brands_eval.jsonl)
- [integrations/huggingface_hub/assets/fashion_brands_training.jsonl](integrations/huggingface_hub/assets/fashion_brands_training.jsonl)
- [integrations/huggingface_hub/project.yml](integrations/huggingface_hub/project.yml)
- [integrations/huggingface_hub/requirements.txt](integrations/huggingface_hub/requirements.txt)
- [integrations/huggingface_hub/scripts/preprocess.py](integrations/huggingface_hub/scripts/preprocess.py)
- [pipelines/ner_demo/README.md](pipelines/ner_demo/README.md)
- [pipelines/ner_demo_replace/README.md](pipelines/ner_demo_replace/README.md)
- [pipelines/ner_demo_replace/project.yml](pipelines/ner_demo_replace/project.yml)
- [pipelines/ner_demo_replace/requirements.txt](pipelines/ner_demo_replace/requirements.txt)
- [pipelines/ner_demo_replace/scripts/create_config.py](pipelines/ner_demo_replace/scripts/create_config.py)
- [pipelines/ner_demo_update/README.md](pipelines/ner_demo_update/README.md)
- [pipelines/ner_demo_update/project.yml](pipelines/ner_demo_update/project.yml)
- [pipelines/ner_demo_update/requirements.txt](pipelines/ner_demo_update/requirements.txt)
- [pipelines/ner_demo_update/scripts/create_config.py](pipelines/ner_demo_update/scripts/create_config.py)
- [pipelines/ner_wikiner/README.md](pipelines/ner_wikiner/README.md)
- [pipelines/ner_wikiner/project.yml](pipelines/ner_wikiner/project.yml)
- [pipelines/ner_wikiner/scripts/partition.py](pipelines/ner_wikiner/scripts/partition.py)
- [pipelines/textcat_multilabel_demo/README.md](pipelines/textcat_multilabel_demo/README.md)
- [tutorials/README.md](tutorials/README.md)
- [tutorials/ner_pytorch_medical/README.md](tutorials/ner_pytorch_medical/README.md)
- [tutorials/textcat_goemotions/scripts/convert_corpus.py](tutorials/textcat_goemotions/scripts/convert_corpus.py)

</details>



This document covers the Named Entity Recognition (NER) project templates in the repository, which demonstrate various approaches to training, updating, and deploying NER models using spaCy. These projects range from production-ready pipeline templates to specialized domain applications and integration examples.

For information about text classification projects, see [Text Classification Projects](#5.2). For entity linking approaches, see [Entity Linking Projects](#5.1).

## Overview of NER Project Types

The repository contains three main categories of NER projects, each serving different use cases and demonstrating distinct technical approaches.

```mermaid
graph TB
    subgraph "Pipeline Projects"
        UPD["ner_demo_update<br/>Update existing NER component"]
        REP["ner_demo_replace<br/>Replace existing NER component"] 
        WIK["ner_wikiner<br/>Train from WikiNER corpus"]
    end
    
    subgraph "Tutorial Projects"
        DOM["Domain-Specific NER<br/>ner_fashion_brands<br/>ner_drugs<br/>ner_medical"]
        ADV["Advanced Techniques<br/>ner_double<br/>ner_multiple_trials"]
        PYT["PyTorch Integration<br/>ner_pytorch_medical"]
    end
    
    subgraph "Integration Projects"
        HUB["huggingface_hub<br/>Model sharing integration"]
    end
    
    subgraph "Core Components"
        CFG["create_config.py<br/>Configuration generation"]
        CNV["convert.py<br/>Data format conversion"]
        PRE["preprocess.py<br/>JSONL to spaCy format"]
        PAR["partition.py<br/>Data splitting"]
    end
    
    UPD --> CFG
    REP --> CFG
    WIK --> PAR
    DOM --> CNV
    HUB --> PRE
    
    subgraph "Data Formats"
        JSON["train.json / dev.json<br/>spaCy v2 format"]
        JSONL["*.jsonl<br/>Prodigy export format"]
        IOB["*.iob<br/>WikiNER format"]
        SPACY["*.spacy<br/>spaCy binary format"]
    end
    
    CFG --> SPACY
    CNV --> JSON
    PRE --> JSONL
    PAR --> IOB
```

**Sources:** [pipelines/ner_demo_update/project.yml:1-106](), [pipelines/ner_demo_replace/project.yml:1-105](), [pipelines/ner_wikiner/project.yml:1-69](), [tutorials/README.md:8-14]()

## Model Update vs Replace Strategies

The repository demonstrates two fundamental approaches for modifying existing spaCy pipelines: updating components vs replacing them entirely. These strategies are implemented in dedicated pipeline projects with distinct configuration generation scripts.

### Component Update Strategy

The update strategy preserves the existing NER component's architecture while retraining it on new data. This approach uses `replace_listeners` to decouple the NER component from shared tok2vec layers.

```mermaid
graph LR
    subgraph "ner_demo_update Pipeline"
        DL1["download<br/>en_core_web_sm"]
        CV1["convert<br/>scripts/convert.py"]
        CC1["create-config<br/>scripts/create_config.py"]
        TR1["train<br/>spacy train"]
        EV1["evaluate<br/>spacy evaluate"]
    end
    
    subgraph "create_config.py Logic"
        LC["spacy.load(model_name)"]
        CP["config.copy()"]
        RL["replace_listeners: [model.tok2vec]"]
        FR["frozen_components: [other_components]"]
    end
    
    subgraph "Configuration Output"
        INIT["initialize.before_init<br/>@callbacks: spacy.copy_from_base_model.v1"]
        COMP["components[ner]<br/>source: model_name<br/>replace_listeners: [model.tok2vec]"]
        FROZ["training.frozen_components<br/>All except NER"]
    end
    
    DL1 --> CV1
    CV1 --> CC1
    CC1 --> TR1
    TR1 --> EV1
    
    CC1 --> LC
    LC --> CP
    CP --> RL
    RL --> FR
    
    RL --> INIT
    RL --> COMP
    FR --> FROZ
```

**Sources:** [pipelines/ner_demo_update/scripts/create_config.py:7-49](), [pipelines/ner_demo_update/project.yml:60-67]()

### Component Replacement Strategy

The replacement strategy removes the existing NER component entirely and creates a new one with default configuration, allowing for complete architectural changes.

```mermaid
graph LR
    subgraph "ner_demo_replace Pipeline"
        DL2["download<br/>en_core_web_sm"]
        CV2["convert<br/>scripts/convert.py"]  
        CC2["create-config<br/>scripts/create_config.py"]
        TR2["train<br/>spacy train"]
        EV2["evaluate<br/>spacy evaluate"]
    end
    
    subgraph "create_config.py Logic"
        LD["spacy.load(model_name)"]
        RM["nlp.remove_pipe(component_to_replace)"]
        AD["nlp.add_pipe(component_to_replace)"]
        SC["source all other components"]
    end
    
    subgraph "Configuration Output"
        INIT2["initialize.before_init<br/>@callbacks: spacy.copy_from_base_model.v1"]
        COMP2["components[ner]<br/>Default configuration"]
        FROZ2["training.frozen_components<br/>All except NER"]
    end
    
    DL2 --> CV2
    CV2 --> CC2
    CC2 --> TR2
    TR2 --> EV2
    
    CC2 --> LD
    LD --> RM
    RM --> AD
    AD --> SC
    
    SC --> INIT2
    SC --> COMP2
    SC --> FROZ2
```

**Sources:** [pipelines/ner_demo_replace/scripts/create_config.py:7-46](), [pipelines/ner_demo_replace/project.yml:59-66]()

## WikiNER Training Pipeline

The WikiNER project demonstrates end-to-end NER training from a publicly available corpus, including data partitioning and format conversion workflows.

```mermaid
graph TB
    subgraph "Data Acquisition"
        URL["https://raw.githubusercontent.com/dice-group/FOX/master/<br/>input/Wikiner/aij-wikiner-en-wp2.bz2"]
        BZ2["assets/aij-wikiner-en-wp2.bz2<br/>Compressed WikiNER corpus"]
    end
    
    subgraph "Data Processing"
        PART["scripts/partition.py<br/>Train/dev/test split"]
        IOB_FILES["assets/iob/<br/>train.iob, dev.iob, test.iob"]
        CONV["spacy convert<br/>IOB to spaCy format"]
        SPACY_FILES["corpus/<br/>train.spacy, dev.spacy, test.spacy"]
    end
    
    subgraph "Training Pipeline"
        CFG_FILE["configs/default.cfg<br/>Training configuration"]
        TRAIN_CMD["spacy train<br/>--gpu-id ${vars.gpu}"]
        MODEL["training/model-best<br/>Trained NER model"]
    end
    
    subgraph "Evaluation"
        EVAL_CMD["spacy evaluate<br/>./training/model-best ./corpus/test.spacy"]
        METRICS["metrics/default.json<br/>Evaluation results"]
    end
    
    URL --> BZ2
    BZ2 --> PART
    PART --> IOB_FILES
    IOB_FILES --> CONV
    CONV --> SPACY_FILES
    
    SPACY_FILES --> TRAIN_CMD
    CFG_FILE --> TRAIN_CMD
    TRAIN_CMD --> MODEL
    
    MODEL --> EVAL_CMD
    SPACY_FILES --> EVAL_CMD
    EVAL_CMD --> METRICS
```

**Sources:** [pipelines/ner_wikiner/project.yml:16-61](), [pipelines/ner_wikiner/scripts/partition.py:8-32]()

### Data Partitioning Implementation

The `partition.py` script implements a deterministic data splitting strategy for the WikiNER corpus:

```mermaid
graph LR
    subgraph "partition.py Function Flow"
        INPUT["bz2.open(data_loc)<br/>Read compressed file"]
        LINES["lines.strip().split('\\n')<br/>Extract lines"]
        SHUFFLE["random.shuffle(lines)<br/>Randomize order"]
        SPLIT["Calculate split sizes<br/>fraction * len(lines)"]
        WRITE["Write train/dev/test.iob<br/>to out_dir"]
    end
    
    subgraph "Split Configuration"
        FRAC["fraction: float = 0.2<br/>Dev and test size"]
        SEED["seed: int = 0<br/>Reproducible splits"]
    end
    
    INPUT --> LINES
    LINES --> SHUFFLE
    SHUFFLE --> SPLIT
    SPLIT --> WRITE
    
    FRAC --> SPLIT
    SEED --> SHUFFLE
```

**Sources:** [pipelines/ner_wikiner/scripts/partition.py:8-32]()

## Domain-Specific NER Applications

The tutorial projects demonstrate NER applications across various specialized domains, each with unique data characteristics and entity types.

| Project | Entity Types | Data Source | Format |
|---------|-------------|-------------|---------|
| `ner_fashion_brands` | `FASHION_BRAND` | Reddit comments | JSONL (Prodigy) |
| `ner_drugs` | Drug names | Online comments | Custom format |
| `ner_pytorch_medical` | Medical entities | i2b2/n2c2 2011 dataset | Custom format |
| `ner_food_ingredients` | Food ingredients | Recipe data | Custom format |
| `ner_tweets` | `PERSON` | Twitter data | Custom format |

**Sources:** [tutorials/README.md:8-14](), [integrations/huggingface_hub/assets/fashion_brands_training.jsonl:1]()

### Fashion Brand NER Integration

The HuggingFace Hub integration project uses fashion brand NER as a demonstration case, showing the complete pipeline from Prodigy annotations to model deployment.

```mermaid
graph TB
    subgraph "Data Pipeline"
        JSONL_TRAIN["assets/fashion_brands_training.jsonl<br/>1235 examples with FASHION_BRAND entities"]
        JSONL_DEV["assets/fashion_brands_eval.jsonl<br/>500 examples with FASHION_BRAND entities"]
        PREPROCESS["scripts/preprocess.py<br/>JSONL to spaCy conversion"]
        SPACY_CORPUS["corpus/<br/>fashion_brands_training.spacy<br/>fashion_brands_eval.spacy"]
    end
    
    subgraph "Training and Packaging"
        TRAIN_CMD["spacy train configs/config.cfg<br/>--output training/"]
        MODEL_BEST["training/model-best<br/>Trained fashion NER model"]
        PACKAGE_CMD["spacy package<br/>--build wheel"]
        WHEEL["packages/en_ner_fashion-0.0.0/<br/>dist/en_ner_fashion-0.0.0-py3-none-any.whl"]
    end
    
    subgraph "HuggingFace Integration"
        PUSH_CMD["spacy huggingface-hub push<br/>packages/.../dist/*.whl"]
        HUB_MODEL["HuggingFace Model Hub<br/>Shareable NER model"]
    end
    
    JSONL_TRAIN --> PREPROCESS
    JSONL_DEV --> PREPROCESS
    PREPROCESS --> SPACY_CORPUS
    
    SPACY_CORPUS --> TRAIN_CMD
    TRAIN_CMD --> MODEL_BEST
    MODEL_BEST --> PACKAGE_CMD
    PACKAGE_CMD --> WHEEL
    
    WHEEL --> PUSH_CMD
    PUSH_CMD --> HUB_MODEL
```

**Sources:** [integrations/huggingface_hub/project.yml:55-106](), [integrations/huggingface_hub/scripts/preprocess.py:9-32]()

### Prodigy Data Processing

The `preprocess.py` script handles conversion from Prodigy's JSONL export format to spaCy's binary format, extracting entity spans and filtering accepted annotations:

```mermaid
graph LR
    subgraph "preprocess.py Workflow"
        READ["srsly.read_jsonl(input_path)<br/>Read Prodigy annotations"]
        FILTER["eg['answer'] != 'accept'<br/>Filter accepted examples"]
        EXTRACT["Extract tokens and spans<br/>get_words_and_spaces()"]
        BUILD["Doc(nlp.vocab, words=words)<br/>Create spaCy Doc"]
        ENTITIES["doc.ents = char_span()<br/>Set entity annotations"]
        SAVE["doc_bin.to_disk()<br/>Save binary format"]
    end
    
    subgraph "Data Structure"
        TOKENS["eg['tokens']<br/>Token information"]
        SPANS["eg['spans']<br/>Entity span annotations"]
        DOCBIN["DocBin(attrs=['ENT_IOB', 'ENT_TYPE'])<br/>spaCy binary container"]
    end
    
    READ --> FILTER
    FILTER --> EXTRACT
    EXTRACT --> BUILD
    BUILD --> ENTITIES
    ENTITIES --> SAVE
    
    TOKENS --> EXTRACT
    SPANS --> ENTITIES
    ENTITIES --> DOCBIN
```

**Sources:** [integrations/huggingface_hub/scripts/preprocess.py:9-32]()

## Visualization and Interactive Features

Multiple NER projects include interactive visualization capabilities using Streamlit for model exploration and debugging.

```mermaid
graph LR
    subgraph "Visualization Command"
        VIZ_CMD["visualize-model<br/>streamlit run scripts/visualize_model.py"]
        MODEL_PATH["training/model-best<br/>Trained model input"]
        SAMPLE_TEXT["'I saw Shaka Khan in London. I like horses.'<br/>Example text"]
    end
    
    subgraph "Streamlit Interface"
        LOAD["Load trained model"]
        PROCESS["Process sample text"]
        DISPLAY["Display entity predictions"]
        INTERACT["Interactive exploration"]
    end
    
    VIZ_CMD --> LOAD
    MODEL_PATH --> LOAD
    SAMPLE_TEXT --> PROCESS
    LOAD --> PROCESS
    PROCESS --> DISPLAY
    DISPLAY --> INTERACT
```

**Sources:** [pipelines/ner_demo_update/project.yml:99-105](), [pipelines/ner_demo_replace/project.yml:98-104]()

---

# Page: Advanced Features and Experimental Projects

# Advanced Features and Experimental Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/span-labeling-datasets/.gitignore](benchmarks/span-labeling-datasets/.gitignore)
- [benchmarks/span-labeling-datasets/README.md](benchmarks/span-labeling-datasets/README.md)
- [benchmarks/span-labeling-datasets/configs/spancat_default.cfg](benchmarks/span-labeling-datasets/configs/spancat_default.cfg)
- [benchmarks/span-labeling-datasets/project.yml](benchmarks/span-labeling-datasets/project.yml)
- [benchmarks/span-labeling-datasets/requirements.txt](benchmarks/span-labeling-datasets/requirements.txt)
- [benchmarks/span-labeling-datasets/scripts/__init__.py](benchmarks/span-labeling-datasets/scripts/__init__.py)
- [benchmarks/span-labeling-datasets/scripts/_util.py](benchmarks/span-labeling-datasets/scripts/_util.py)
- [benchmarks/span-labeling-datasets/scripts/analyze.py](benchmarks/span-labeling-datasets/scripts/analyze.py)
- [benchmarks/span-labeling-datasets/scripts/cli_util.py](benchmarks/span-labeling-datasets/scripts/cli_util.py)
- [benchmarks/span-labeling-datasets/scripts/convert_to_spans.py](benchmarks/span-labeling-datasets/scripts/convert_to_spans.py)
- [benchmarks/textcat_architectures/.gitignore](benchmarks/textcat_architectures/.gitignore)
- [benchmarks/textcat_architectures/requirements.txt](benchmarks/textcat_architectures/requirements.txt)
- [benchmarks/textcat_architectures/scripts/functions.py](benchmarks/textcat_architectures/scripts/functions.py)
- [benchmarks/textcat_architectures/test_project_textcat_arch.py](benchmarks/textcat_architectures/test_project_textcat_arch.py)
- [integrations/wandb/requirements.txt](integrations/wandb/requirements.txt)
- [pipelines/floret_fi_core_demo/.gitignore](pipelines/floret_fi_core_demo/.gitignore)
- [pipelines/floret_fi_core_demo/RESULTS.md](pipelines/floret_fi_core_demo/RESULTS.md)
- [pipelines/floret_fi_core_demo/configs/config.cfg](pipelines/floret_fi_core_demo/configs/config.cfg)
- [pipelines/floret_fi_core_demo/configs/config_ner.cfg](pipelines/floret_fi_core_demo/configs/config_ner.cfg)
- [pipelines/floret_fi_core_demo/scripts/tokenize_dataset.py](pipelines/floret_fi_core_demo/scripts/tokenize_dataset.py)
- [pipelines/floret_fi_core_demo/scripts/train_floret.py](pipelines/floret_fi_core_demo/scripts/train_floret.py)
- [pipelines/floret_ko_ud_demo/.gitignore](pipelines/floret_ko_ud_demo/.gitignore)
- [pipelines/floret_ko_ud_demo/RESULTS.md](pipelines/floret_ko_ud_demo/RESULTS.md)
- [pipelines/floret_ko_ud_demo/configs/config.cfg](pipelines/floret_ko_ud_demo/configs/config.cfg)
- [pipelines/floret_ko_ud_demo/scripts/tokenize_dataset.py](pipelines/floret_ko_ud_demo/scripts/tokenize_dataset.py)
- [pipelines/floret_ko_ud_demo/scripts/train_floret.py](pipelines/floret_ko_ud_demo/scripts/train_floret.py)
- [pipelines/floret_vectors_demo/.gitignore](pipelines/floret_vectors_demo/.gitignore)
- [pipelines/floret_vectors_demo/scripts/nn_floret.py](pipelines/floret_vectors_demo/scripts/nn_floret.py)
- [pipelines/floret_vectors_demo/scripts/tokenize_dataset.py](pipelines/floret_vectors_demo/scripts/tokenize_dataset.py)
- [pipelines/floret_vectors_demo/scripts/train_floret.py](pipelines/floret_vectors_demo/scripts/train_floret.py)

</details>



This document covers advanced NLP features and experimental research projects that demonstrate cutting-edge techniques and emerging capabilities. These projects explore novel architectures, advanced vector representations, and comprehensive dataset compilation systems that extend beyond standard production pipelines.

For production-ready pipelines, see [Pipelines](#3.4). For educational examples, see [Tutorials](#3.2). For performance evaluation systems, see [Benchmarks](#3.1).

## Floret Vector Systems

Floret vectors represent an advanced subword-aware embedding approach that significantly improves handling of out-of-vocabulary (OOV) words through character-level information. The repository includes three comprehensive demonstration projects showcasing floret vector training and evaluation.

### Architecture Overview

```mermaid
graph TB
    subgraph "Floret Training Pipeline"
        TD["tokenize_dataset.py"] --> TT["Tokenized Text Files"]
        TT --> TF["train_floret.py"]
        TF --> FM["Floret Models"]
        FM --> FV[".floret Vector Files"]
        FM --> BV[".bin Model Files"] 
        FM --> VV[".vec Standard Vectors"]
    end
    
    subgraph "Evaluation Framework"
        FV --> TC["spaCy Training Configs"]
        BV --> TC
        VV --> TC
        TC --> TR["Training Results"]
        TR --> COMP["Performance Comparison"]
    end
    
    subgraph "Language-Specific Projects"
        COMP --> FI["floret_fi_core_demo"]
        COMP --> KO["floret_ko_ud_demo"] 
        COMP --> GEN["floret_vectors_demo"]
    end
    
    subgraph "Vector Analysis"
        FM --> NN["nn_floret.py"]
        NN --> SIM["Similarity Analysis"]
    end
```

Sources: [pipelines/floret_fi_core_demo/scripts/tokenize_dataset.py:1-43](), [pipelines/floret_fi_core_demo/scripts/train_floret.py:1-41](), [pipelines/floret_vectors_demo/scripts/nn_floret.py:1-18]()

### Floret Training System

The floret training system processes large-scale text corpora through a multi-stage pipeline:

| Component | Function | Key Parameters |
|-----------|----------|----------------|
| `tokenize_dataset.py` | Tokenizes OSCAR datasets | `max_texts`, `n_process`, `batch_size` |
| `train_floret.py` | Trains floret models | `mode`, `minn`, `maxn`, `hashcount`, `bucket` |
| `nn_floret.py` | Analyzes vector similarities | `get_nearest_neighbors()` |

The `train_floret.py` script configures floret models with advanced parameters:

- **Character n-grams**: `minn` and `maxn` parameters control subword granularity
- **Hash buckets**: `bucket` parameter manages memory efficiency
- **Hash count**: `hashcount` controls collision handling
- **Model modes**: `"floret"` vs `"fasttext"` architecture selection

Sources: [pipelines/floret_fi_core_demo/scripts/train_floret.py:6-37](), [pipelines/floret_ko_ud_demo/scripts/train_floret.py:6-37]()

### Performance Results

The floret systems demonstrate significant improvements over standard vectors across multiple languages:

**Finnish (fi_core_demo)**:
- Standard vectors (50K/300K): 96.4% POS, 82.8% DEP UAS, 70.4% NER F1
- Floret vectors (50K, no OOV): 96.9% POS, 84.5% DEP UAS, 70.1% NER F1

**Korean (ko_ud_demo)**:
- Standard vectors (50K/800K): 79.0% POS, 79.4% DEP UAS
- Floret vectors (50K, no OOV): 82.8% POS, 83.5% DEP UAS

Sources: [pipelines/floret_fi_core_demo/RESULTS.md:1-12](), [pipelines/floret_ko_ud_demo/RESULTS.md:1-12]()

## Span Labeling Dataset Compilation System

The span labeling datasets project provides a comprehensive framework for converting heterogeneous NER datasets into standardized spaCy formats, supporting both traditional NER and modern span categorization approaches.

### Dataset Processing Architecture

```mermaid
graph TB
    subgraph "Input Datasets"
        WNUT["WNUT17 Dataset<br/>wnut17-train.iob"]
        CONLL["CoNLL-2002<br/>conll.tgz"]
        ARCH["Dutch Archaeology<br/>archaeo.bio"]
        ANEM["AnEM Biomedical<br/>anem-train.iob"]
        REST["MIT Restaurant<br/>restaurant-train_raw.iob"]
    end
    
    subgraph "Preprocessing Pipeline"
        WNUT --> PP["preprocess.py"]
        CONLL --> UP["unpack-conll"]
        ARCH --> CP["convert_to_spans.py"]
        ANEM --> CP
        REST --> PR["prepare_restaurant.py"]
        PP --> CP
        UP --> CP
        PR --> CP
    end
    
    subgraph "Dual Format Output"
        CP --> NER["corpus/ner/<br/>*.spacy files"]
        CP --> SPAN["corpus/spancat/<br/>*.spacy files"]
    end
    
    subgraph "Analysis Tools"
        NER --> INSPECT["inspect commands<br/>spacy debug data"]
        SPAN --> INSPECT
        INSPECT --> ANALYSIS["Dataset Statistics"]
    end
```

Sources: [benchmarks/span-labeling-datasets/project.yml:1-507](), [benchmarks/span-labeling-datasets/scripts/convert_to_spans.py:1-183]()

### Dataset Conversion System

The `convert_to_spans.py` script implements a sophisticated conversion system that extends spaCy's standard `convert` command:

**Key Features**:
- **Dual output formats**: Generates both `ner` and `spancat` compatible datasets
- **Entity transfer**: `transfer_ents_to_spans()` function moves entities to `Doc.spans`
- **Format flexibility**: Supports IOB, BIO, and auto-detection via `--converter` parameter
- **Data splitting**: Built-in train/dev splitting with `--train-size` and `--shuffle` options

The conversion process follows this pattern:
1. Load source data using spaCy's `CONVERTERS`
2. Apply `transfer_ents_to_spans()` if `--use-ents` is False
3. Split data if `train_size` is specified
4. Save to standardized `.spacy` format

Sources: [benchmarks/span-labeling-datasets/scripts/convert_to_spans.py:80-89](), [benchmarks/span-labeling-datasets/scripts/convert_to_spans.py:154-178]()

### Supported Datasets

| Dataset | Language | Domain | Format | Entities |
|---------|----------|--------|--------|----------|
| WNUT17 | English | Social Media | IOB | Emerging entities |
| CoNLL-2002 | Spanish, Dutch | News | IOB | PER, LOC, ORG, MISC |
| Dutch Archaeology | Dutch | Archaeological | BIO | Archaeological terms |
| AnEM | English | Biomedical | IOB | Anatomical entities |
| MIT Restaurant | English | Restaurant Reviews | BIO | Food entities |

Each dataset includes comprehensive workflows defined in `project.yml`:
- Preprocessing and format standardization
- Conversion to both NER and spancat formats  
- Dataset analysis and statistics generation
- Quality validation through `spacy debug data`

Sources: [benchmarks/span-labeling-datasets/project.yml:63-91](), [benchmarks/span-labeling-datasets/project.yml:21-61]()

## Text Classification Architecture Benchmarking

The text classification architectures project implements advanced benchmarking infrastructure for comparing different neural architectures on classification tasks.

### Custom Logging System

```mermaid
graph LR
    subgraph "Training Process"
        TR["spaCy Training"] --> CL["custom_logger.v1"]
        CL --> STDOUT["Console Output"]
        CL --> LOGFILE["TSV Log Files"]
    end
    
    subgraph "Metrics Tracking"
        LOGFILE --> MICRO["cats_micro_p/r/f"]
        LOGFILE --> MACRO["cats_macro_p/r/f"]
        LOGFILE --> AUC["cats_macro_auc"]
        LOGFILE --> PERTYPE["cats_f_per_type"]
    end
    
    subgraph "Analysis Pipeline"
        MICRO --> COMP["Architecture Comparison"]
        MACRO --> COMP
        AUC --> COMP
        PERTYPE --> COMP
    end
```

Sources: [benchmarks/textcat_architectures/scripts/functions.py:1-62]()

The custom logging system in `functions.py` implements comprehensive metrics tracking:

**Logger Registration**: Uses `@spacy.registry.loggers("my_custom_logger.v1")` decorator
**Metrics Captured**:
- Standard classification metrics: precision, recall, F1 (micro/macro)
- Per-category performance: `cats_f_per_type`, `cats_auc_per_type`  
- Training dynamics: epoch, step, loss per pipeline component
- Model comparison: AUC scores for architecture ranking

The logger creates structured TSV output with columns for each metric, enabling systematic architecture comparison across training runs.

Sources: [benchmarks/textcat_architectures/scripts/functions.py:10-61]()

## Experimental Integration Features

The repository includes several experimental integration components that demonstrate advanced NLP pipeline capabilities:

### Weights & Biases Integration

Advanced experiment tracking through W&B integration supports:
- **Hyperparameter logging**: Automated capture of training configurations
- **Metric visualization**: Real-time loss and performance tracking  
- **Model artifact storage**: Checkpoint and final model versioning
- **Experiment comparison**: Cross-run analysis and optimization

The integration requires `wandb>=0.12.4,<0.20.0` and `ml_datasets==0.2.0` for dataset handling.

Sources: [integrations/wandb/requirements.txt:1-3]()

### Advanced Dataset Utilities

The span labeling system includes sophisticated dataset management utilities:

**SplitInfo Class**: Provides standardized dataset file parsing with validation for format `"(lang)-source-split-(seen/unseen).spacy"`

**DatasetInfo Class**: Manages complete dataset lifecycle including train/dev/test splits with automatic language consistency validation

**Analysis Framework**: Generates comprehensive dataset statistics including vocabulary analysis, entity distribution, and format validation

Sources: [benchmarks/span-labeling-datasets/scripts/_util.py:13-128]()

These experimental features represent ongoing research into improving NLP pipeline efficiency, standardization, and evaluation methodologies. They serve as testbeds for techniques that may eventually be integrated into production pipeline templates.