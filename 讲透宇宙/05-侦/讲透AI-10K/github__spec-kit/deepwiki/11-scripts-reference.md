<!-- source: DeepWiki mcp.deepwiki.com · repo github/spec-kit · page 11 Scripts Reference · fetched 2026-11-19 -->

# Scripts Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bash/common.sh](scripts/bash/common.sh)
- [scripts/bash/create-new-feature.sh](scripts/bash/create-new-feature.sh)
- [scripts/powershell/common.ps1](scripts/powershell/common.ps1)
- [scripts/powershell/create-new-feature.ps1](scripts/powershell/create-new-feature.ps1)
- [scripts/python/check_prerequisites.py](scripts/python/check_prerequisites.py)
- [scripts/python/common.py](scripts/python/common.py)
- [scripts/python/create_new_feature.py](scripts/python/create_new_feature.py)
- [scripts/python/setup_plan.py](scripts/python/setup_plan.py)
- [scripts/python/setup_tasks.py](scripts/python/setup_tasks.py)
- [tests/parity_helpers.py](tests/parity_helpers.py)
- [tests/test_check_prerequisites_python_parity.py](tests/test_check_prerequisites_python_parity.py)
- [tests/test_create_new_feature_python_parity.py](tests/test_create_new_feature_python_parity.py)
- [tests/test_init_dir.py](tests/test_init_dir.py)
- [tests/test_setup_tasks_python_parity.py](tests/test_setup_tasks_python_parity.py)
- [tests/test_timestamp_branches.py](tests/test_timestamp_branches.py)

</details>



The `.specify/scripts/` directory contains shell and Python scripts that automate core workflow operations in Spec-Driven Development (SDD). These scripts handle feature creation, agent context management, prerequisite validation, and other operations invoked by slash commands and the `specify` CLI.

For detailed documentation of individual CLI commands, see [specify CLI Reference](#4). For information about slash commands that invoke these scripts, see [Slash Commands Reference](#5).

---

## Overview

Scripts provide the automation layer between AI agents and the project file system. They are organized into three parallel implementations to ensure compatibility across diverse environments:

| Directory | Runtime | Purpose |
|-----------|---------|---------|
| `scripts/bash/` | Bash | Unix/Linux/macOS execution [scripts/bash/common.sh:1-2]() |
| `scripts/powershell/` | PowerShell | Windows execution [scripts/powershell/common.ps1:1-2]() |
| `scripts/python/` | Python 3 | Cross-platform execution with high parity [scripts/python/common.py:1-10]() |

Each implementation mirrors the functionality of the others, ensuring consistent behavior across platforms. Scripts are invoked by:

1. **Slash commands**: e.g., `/speckit.specify` calls `create-new-feature.sh` [scripts/bash/create-new-feature.sh:1-71]().
2. **CLI commands**: e.g., `specify init` copies scripts to the project.
3. **Direct execution**: developers or agents can run scripts manually for automation or debugging [scripts/bash/check-prerequisites.sh:44-68]().

**Sources:** [scripts/bash/create-new-feature.sh:1-84](), [scripts/powershell/create-new-feature.ps1:1-42](), [scripts/python/create_new_feature.py:1-10](), [scripts/bash/check-prerequisites.sh:1-20]()

---

## Script Architecture

### Directory Structure

```mermaid
graph TB
    subgraph "Project_Root"
        SpecifyDir[".specify/"]
    end
    
    subgraph "Scripts_Directory"
        ScriptsDir[".specify/scripts/"]
        BashDir["bash/"]
        PSDir["powershell/"]
        PyDir["python/"]
    end
    
    subgraph "Bash_Scripts"
        CreateBash["create-new-feature.sh"]
        CheckBash["check-prerequisites.sh"]
        CommonBash["common.sh"]
    end
    
    subgraph "PowerShell_Scripts"
        CreatePS["create-new-feature.ps1"]
        CheckPS["check-prerequisites.ps1"]
        CommonPS["common.ps1"]
    end

    subgraph "Python_Scripts"
        CreatePy["create_new_feature.py"]
        CheckPy["check_prerequisites.py"]
        CommonPy["common.py"]
    end
    
    SpecifyDir --> ScriptsDir
    ScriptsDir --> BashDir
    ScriptsDir --> PSDir
    ScriptsDir --> PyDir
    
    BashDir --> CreateBash
    BashDir --> CheckBash
    BashDir --> CommonBash
    
    PSDir --> CreatePS
    PSDir --> CheckPS
    PSDir --> CommonPS

    PyDir --> CreatePy
    PyDir --> CheckPy
    PyDir --> CommonPy
    
    CreateBash -.mirrors.-> CreatePS
    CreatePS -.mirrors.-> CreatePy
```

**Cross-Platform Mirroring**: The codebase maintains strict parity between the three runtimes. The Python implementation serves as a robust cross-platform fallback, particularly for complex logic like JSON parsing on Windows where `jq` might be missing [scripts/bash/common.sh:107-118]().

**Sources:** [scripts/bash/common.sh:1-154](), [scripts/powershell/common.ps1:1-165](), [scripts/python/common.py:1-135](), [tests/test_check_prerequisites_python_parity.py:1-23]()

---

## Script Execution Flow

### Command Integration

The following diagram bridges the **Natural Language Space** (Slash Commands) to the **Code Entity Space** (Shell/Python entities).

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant SlashCmd as "Slash Command (/speckit.specify)"
    participant Script as "create_new_feature.py"
    participant Common as "common.py"
    participant FS as "File System"
    
    Agent->>SlashCmd: Execute command with arguments
    SlashCmd->>Script: Invoke main() with argv
    
    Note over Script,Common: Initialization
    Script->>Common: get_feature_paths()
    Common->>Common: get_repo_root()
    Common-->>Script: FeaturePaths object
    
    Note over Script,FS: Core Logic
    Script->>Common: resolve_template_content("spec-template")
    Common-->>Script: Template string
    
    Script->>FS: Create branch (via git)
    Script->>FS: Create specs/NNN-short-name/
    Script->>FS: Write spec.md
    
    Script-->>SlashCmd: JSON result {BRANCH_NAME, FEATURE_DIR}
    SlashCmd-->>Agent: Output for next step
```

**Sources:** [scripts/python/create_new_feature.py:1-50](), [scripts/python/common.py:136-183](), [scripts/bash/create-new-feature.sh:123-133](), [scripts/bash/common.sh:56-73]()

---

## Available Scripts

### Feature Creation: `create-new-feature`

Generates a new feature branch and specification directory.

**Key Responsibilities:**
- **Branch Numbering**: Auto-increments based on existing `specs/` directories using `get_highest_from_specs` [scripts/bash/create-new-feature.sh:112-134]().
- **Naming**: Generates clean branch names with stop-word filtering via `generate_branch_name` [scripts/bash/create-new-feature.sh:197-230]().
- **Context Support**: Supports sequential numbering (e.g., `001-`), custom short names, and timestamp-based prefixes (`YYYYMMDD-HHMMSS-`) [scripts/bash/create-new-feature.sh:56-68]().

**Invocation:**
```bash
./create-new-feature.sh [--json] [--short-name NAME] [--number N] [--timestamp] "Feature description"
```

For details, see [create-new-feature](#11.1).

**Sources:** [scripts/bash/create-new-feature.sh:60-75](), [scripts/powershell/create-new-feature.ps1:20-36](), [scripts/python/create_new_feature.py:30-40]()

---

### Prerequisite Validation: `check-prerequisites`

Validates environment and extracts feature context for workflow commands.

**Key Responsibilities:**
- **Feature Detection**: Resolves the current feature directory by branch prefix or `feature.json` via `get_feature_paths` [scripts/python/common.py:136-167]().
- **Dependency Checking**: Verifies existence of `plan.md` or `spec.md` for specific SDD phases [scripts/python/check_prerequisites.py:202-225]().
- **Document Discovery**: Lists available documentation files like `research.md`, `data-model.md`, or `contracts/` [scripts/python/check_prerequisites.py:122-134]().

**Invocation:**
```bash
python3 check_prerequisites.py [--json] [--require-tasks] [--paths-only]
```

For details, see [check-prerequisites](#11.2).

**Sources:** [scripts/python/check_prerequisites.py:34-56](), [scripts/bash/check-prerequisites.sh:44-68]()

---

### Agent Context Management: `update-agent-context`

Synchronizes AI agent context files (e.g., `CLAUDE.md`, `GEMINI.md`) with project metadata. This script parses `plan.md` to extract the active technology stack and updates agent instructions accordingly.

For details, see [update-agent-context](#11.3).

---

## Common Utilities Pattern

### Shared Logic and Parity

The scripts rely on `common.sh`, `common.ps1`, or `common.py` for standardized project resolution.

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        ProjectRoot["Project Root"]
        FeatureCtx["Active Feature"]
        Templates["Templates"]
    end

    subgraph "Code Entities (common.py / common.sh)"
        FindRoot["find_specify_root()"]
        GetPaths["get_feature_paths()"]
        ResTemp["resolve_template_content()"]
        Persist["persist_feature_json()"]
    end
    
    ProjectRoot --> FindRoot
    FeatureCtx --> GetPaths
    Templates --> ResTemp
    GetPaths --> Persist
```

**Key Utilities:**

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_repo_root()` | Find project root, prioritizing `.specify` over `.git` | Absolute path [scripts/python/common.py:60-75]() |
| `get_feature_paths()` | Resolve `REPO_ROOT`, `FEATURE_DIR`, and document paths | `FeaturePaths` object / Env vars [scripts/python/common.py:136-183]() |
| `resolve_template()` | Find template in override stack (overrides → presets → core) | Template file path [scripts/python/common.py:230-250]() |
| `persist_feature_json()`| Store the active feature path in `.specify/feature.json` | None (Side effect) [scripts/python/common.py:98-119]() |

For details, see [Common Utilities](#11.4).

**Sources:** [scripts/python/common.py:1-183](), [scripts/bash/common.sh:1-154](), [scripts/powershell/common.ps1:1-155]()

---

## Next Steps

For detailed documentation of each script runtime and utility:

- **[create-new-feature](#11.1)** — Document the feature creation script: branch numbering, short name generation, spec.md initialization, and cross-platform implementation.
- **[check-prerequisites](#11.2)** — Document the prerequisites script that parses `FEATURE_DIR` and `AVAILABLE_DOCS` for commands like tasks.
- **[update-agent-context](#11.3)** — Document the agent context update scripts: `plan.md` parsing and agent file updates.
- **[Common Utilities](#11.4)** — Document helper functions like `get_feature_paths`, `resolve_template`, and shared utilities across Bash, PowerShell, and Python.

---

