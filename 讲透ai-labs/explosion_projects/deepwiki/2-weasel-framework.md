<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/projects · page 2 Weasel Framework · fetched 2026-11-19 -->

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

