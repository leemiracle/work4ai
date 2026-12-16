<!-- source: DeepWiki mcp.deepwiki.com · repo RunaCapital/awesome-oss-alternatives · page 3 Automation & Synchronization System · fetched 2026-11-17 -->

# Automation & Synchronization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/direct_merge_to_readme.yaml](.github/workflows/direct_merge_to_readme.yaml)
- [.github/workflows/merge_created_new_yaml.yaml](.github/workflows/merge_created_new_yaml.yaml)
- [.github/workflows/push_to_readme.yaml](.github/workflows/push_to_readme.yaml)
- [.github/workflows/push_to_yaml.yaml](.github/workflows/push_to_yaml.yaml)

</details>



## Purpose & Scope

This document explains the automated bidirectional synchronization mechanism that maintains consistency between `README.md` and the YAML files in `submissions/*.yaml`. The system uses GitHub Actions workflows to detect changes in either format and automatically regenerate the other.

For information about the data structures being synchronized, see [Data Model & Structure](#2). For details about the Python scripts that perform the transformations, see [Python Build Scripts](#3.3). For deployment automation, see [Website & Deployment](#5).

## Architecture Overview

The synchronization system operates on four distinct trigger paths, each handling a specific combination of data format (README vs YAML) and change type (pull request merge vs direct push).

### Synchronization Flow Architecture

```mermaid
graph TB
    subgraph "Change Sources"
        PR_YAML["Pull Request<br/>modifying submissions/*.yaml"]
        PR_README["Pull Request<br/>modifying README.md"]
        PUSH_YAML["Direct Push<br/>to submissions/*.yaml"]
        PUSH_README["Direct Push<br/>to README.md"]
    end
    
    subgraph "GitHub Actions Workflows"
        WF1["merge_created_new_yaml.yaml<br/>[PR merged with YAML changes]"]
        WF2["direct_merge_to_readme.yaml<br/>[PR merged with README changes]"]
        WF3["push_to_yaml.yaml<br/>[Direct YAML push]"]
        WF4["push_to_readme.yaml<br/>[Direct README push]"]
    end
    
    subgraph "Processing Scripts"
        BUILD["build_readme.py<br/>[Generate README from YAML]"]
        SORT["sort.py<br/>[Sort README entries]"]
        CREATE["create_yamls.py<br/>[Extract YAML from README]"]
    end
    
    subgraph "Target Files"
        README_OUT["README.md<br/>[Updated]"]
        YAML_OUT["submissions/*.yaml<br/>[Updated]"]
    end
    
    PR_YAML -->|"triggers on merge"| WF1
    PUSH_YAML -->|"triggers on push"| WF3
    PR_README -->|"triggers on merge"| WF2
    PUSH_README -->|"triggers on push"| WF4
    
    WF1 --> BUILD
    WF3 --> BUILD
    BUILD --> README_OUT
    
    WF2 --> SORT
    WF4 --> SORT
    SORT --> CREATE
    CREATE --> YAML_OUT
    
    README_OUT -.->|"may trigger"| WF4
    YAML_OUT -.->|"may trigger"| WF3
```

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:1-36](), [.github/workflows/push_to_yaml.yaml:1-33](), [.github/workflows/direct_merge_to_readme.yaml:1-39](), [.github/workflows/push_to_readme.yaml:1-36]()

## Trigger Mechanisms

The system responds to four distinct event patterns, implemented as separate GitHub Actions workflow files:

| Workflow File | Trigger Event | Target Path | Condition | Purpose |
|--------------|---------------|-------------|-----------|---------|
| `merge_created_new_yaml.yaml` | `pull_request` (closed) | `submissions/**.yaml` | `merged == true` | Rebuild README when YAML PR merges |
| `push_to_yaml.yaml` | `push` | `submissions/**.yaml` | Always | Rebuild README on direct YAML push |
| `direct_merge_to_readme.yaml` | `pull_request` (closed) | `README.md` | `merged == true` | Generate YAMLs when README PR merges |
| `push_to_readme.yaml` | `push` | `README.md` | Always | Generate YAMLs on direct README push |

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:3-8](), [.github/workflows/push_to_yaml.yaml:3-6](), [.github/workflows/direct_merge_to_readme.yaml:3-8](), [.github/workflows/push_to_readme.yaml:3-6]()

### Why Two Workflows Per Direction?

The repository supports two contribution workflows: pull requests (the standard collaborative method) and direct pushes (for maintainers with write access). Each requires a separate GitHub Actions trigger:

- **Pull Request Workflows** use `on.pull_request.types: [closed]` with a conditional check `if: github.event.pull_request.merged == true` to execute only on successful merges, not on closed-without-merge events
- **Direct Push Workflows** use `on.push` to immediately respond to committed changes

This design prevents duplicate workflow executions while ensuring all change paths are covered.

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:10-12](), [.github/workflows/direct_merge_to_readme.yaml:10-12]()

## YAML-to-README Synchronization

When YAML files in `submissions/` are modified, the system regenerates `README.md` to reflect the changes. This direction is simpler because it involves a single transformation step.

### Workflow: merge_created_new_yaml.yaml

```mermaid
sequenceDiagram
    participant PR as "Pull Request<br/>(YAML modified)"
    participant GHA as "GitHub Actions<br/>merge_created_new_yaml.yaml"
    participant Runner as "ubuntu-latest runner"
    participant Build as "build_readme.py"
    participant Repo as "Git Repository"
    
    PR->>GHA: "PR closed event<br/>(merged=true)"
    GHA->>Runner: "Checkout repository"
    Runner->>Runner: "Setup Python 3.9"
    Runner->>Runner: "pip install pyyaml"
    GHA->>Build: "python build_readme.py"
    Build->>Build: "Read submissions/*.yaml"
    Build->>Build: "Generate markdown table"
    Build->>Runner: "Write README.md"
    Runner->>Runner: "git add --all"
    Runner->>Runner: "git commit -m 'Rebuild README...'"
    Runner->>Repo: "Push changes"
```

**Key Implementation Details:**

- **Checkout**: Uses `actions/checkout@v3` to clone the repository [.github/workflows/merge_created_new_yaml.yaml:16]()
- **Python Setup**: Uses `actions/setup-python@v4` with Python 3.9 [.github/workflows/merge_created_new_yaml.yaml:17-20]()
- **Dependencies**: Installs `pyyaml` library for YAML parsing [.github/workflows/merge_created_new_yaml.yaml:22]()
- **Script Execution**: Runs `build_readme.py` to generate the new README [.github/workflows/merge_created_new_yaml.yaml:24-25]()
- **Commit Author**: Uses `github.actor` (the user who triggered the workflow) as the commit author [.github/workflows/merge_created_new_yaml.yaml:28]()
- **Push Mechanism**: Uses `ad-m/github-push-action@master` with force push enabled [.github/workflows/merge_created_new_yaml.yaml:32-35]()

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:1-36]()

### Workflow: push_to_yaml.yaml

This workflow is nearly identical to `merge_created_new_yaml.yaml` but triggers on direct pushes instead of PR merges:

```yaml
on:
  push:
    paths:
      - "submissions/**.yaml"
```

The job steps are identical except for the commit message: `"Rebuild README after adding new YAML"` [.github/workflows/push_to_yaml.yaml:27]()

**Sources:** [.github/workflows/push_to_yaml.yaml:1-33]()

## README-to-YAML Synchronization

When `README.md` is modified, the system must extract entries and generate individual YAML files. This direction requires two sequential processing steps.

### Two-Step Processing Pipeline

```mermaid
graph LR
    README["README.md<br/>(modified)"] --> SORT["sort.py<br/>[Step 1]"]
    SORT --> README_SORTED["README.md<br/>(sorted)"]
    README_SORTED --> CREATE["create_yamls.py<br/>[Step 2]"]
    CREATE --> YAML["submissions/*.yaml<br/>(generated)"]
    
    SORT_DESC["Alphabetically sort entries<br/>within each category"]
    CREATE_DESC["Parse markdown table<br/>Extract fields<br/>Generate .yaml files"]
    
    SORT -.-> SORT_DESC
    CREATE -.-> CREATE_DESC
```

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:23-28](), [.github/workflows/push_to_readme.yaml:20-25]()

### Workflow: direct_merge_to_readme.yaml

```mermaid
sequenceDiagram
    participant PR as "Pull Request<br/>(README.md modified)"
    participant GHA as "GitHub Actions<br/>direct_merge_to_readme.yaml"
    participant Runner as "ubuntu-latest runner"
    participant Sort as "sort.py"
    participant Create as "create_yamls.py"
    participant Repo as "Git Repository"
    
    PR->>GHA: "PR closed event<br/>(merged=true)"
    GHA->>Runner: "Checkout repository"
    Runner->>Runner: "Setup Python 3.9"
    Runner->>Runner: "pip install pyyaml"
    GHA->>Sort: "python sort.py"
    Sort->>Sort: "Read README.md"
    Sort->>Sort: "Sort entries alphabetically"
    Sort->>Runner: "Write sorted README.md"
    GHA->>Create: "python create_yamls.py"
    Create->>Create: "Parse README.md table"
    Create->>Create: "Extract company entries"
    Create->>Runner: "Generate submissions/*.yaml"
    Runner->>Runner: "git add --all"
    Runner->>Runner: "git commit -m 'Generating new YAMLs...'"
    Runner->>Repo: "Push changes"
```

**Workflow Steps:**

1. **Checkout**: Clone repository with `actions/checkout@v3` [.github/workflows/direct_merge_to_readme.yaml:15-16]()
2. **Python Setup**: Install Python 3.9 [.github/workflows/direct_merge_to_readme.yaml:17-20]()
3. **Dependencies**: Install `pyyaml` [.github/workflows/direct_merge_to_readme.yaml:21-22]()
4. **Sort README**: Execute `sort.py` to alphabetize entries [.github/workflows/direct_merge_to_readme.yaml:23-25]()
5. **Generate YAMLs**: Execute `create_yamls.py` to extract and generate YAML files [.github/workflows/direct_merge_to_readme.yaml:26-28]()
6. **Commit**: Add all changes with message `"Generating new YAMLs from the PR merge"` [.github/workflows/direct_merge_to_readme.yaml:29-33]()
7. **Push**: Force push to repository [.github/workflows/direct_merge_to_readme.yaml:34-38]()

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:1-39]()

### Workflow: push_to_readme.yaml

This workflow mirrors `direct_merge_to_readme.yaml` but triggers on direct pushes:

```yaml
on:
  push:
    paths:
      - "README.md"
```

The processing pipeline is identical (`sort.py` → `create_yamls.py`), but the commit message differs: `"Generating new YAMLs from the direct push to README"` [.github/workflows/push_to_readme.yaml:30]()

**Sources:** [.github/workflows/push_to_readme.yaml:1-36]()

## Workflow Execution Environment

All four workflows share a common execution environment configuration:

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| **Runner** | `ubuntu-latest` | GitHub-hosted Linux environment |
| **Python Version** | `3.9` | Consistent Python runtime for all scripts |
| **Python Dependencies** | `pyyaml` | YAML parsing and generation library |
| **Git Configuration** | `user.name = github.actor` | Attribute commits to workflow trigger user |
| **Push Strategy** | `force: true` | Overwrite any conflicting remote changes |

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:13-35](), [.github/workflows/push_to_yaml.yaml:10-32]()

### Force Push Justification

The workflows use `force: true` in the push action [.github/workflows/merge_created_new_yaml.yaml:38]() because:

1. The regenerated files are deterministic transformations of the source data
2. Manual edits to generated files should be discarded in favor of the canonical source
3. The workflow commits are always additive (they don't delete user contributions)
4. Race conditions between workflows are prevented by the path-based trigger filters

## Circular Dependency Prevention

A potential issue with bidirectional synchronization is infinite loop triggers: modifying README.md triggers YAML generation, which could then trigger README regeneration, and so on.

### Loop Prevention Mechanism

```mermaid
graph TB
    YAML_CHANGE["YAML file modified"] --> YAML_WF["YAML→README workflow"]
    YAML_WF --> README_UPDATED["README.md updated"]
    
    README_CHANGE["README.md modified"] --> README_WF["README→YAML workflow"]
    README_WF --> YAML_UPDATED["YAML files updated"]
    
    README_UPDATED -.->|"Could trigger"| README_WF
    YAML_UPDATED -.->|"Could trigger"| YAML_WF
    
    LOOP_BREAK["Loop Prevention:<br/>Workflows commit changes<br/>but do not trigger themselves<br/>because GitHub Actions<br/>ignores events from GITHUB_TOKEN"]
    
    README_UPDATED -.-> LOOP_BREAK
    YAML_UPDATED -.-> LOOP_BREAK
```

**Prevention Strategy:**

The system avoids infinite loops because GitHub Actions has a built-in safeguard: events triggered by actions using the default `GITHUB_TOKEN` do not trigger new workflow runs. This is documented in GitHub's workflow documentation.

When a workflow commits and pushes changes using `secrets.GITHUB_TOKEN` [.github/workflows/merge_created_new_yaml.yaml:37](), those commits do **not** trigger subsequent `on: push` events. This breaks the potential loop automatically.

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:37](), [.github/workflows/push_to_yaml.yaml:34]()

## Synchronization Guarantees

The automation system provides the following consistency guarantees:

| Guarantee | Implementation | Limitations |
|-----------|---------------|-------------|
| **Eventually Consistent** | All merges/pushes trigger regeneration | Temporary inconsistency during workflow execution (~30-60 seconds) |
| **Deterministic Output** | Scripts use consistent sorting and formatting | N/A |
| **Idempotent Operations** | Re-running scripts on same input produces identical output | N/A |
| **No Data Loss** | Source format is never deleted, only regenerated | Manual edits to generated files are discarded |
| **Single Source of Truth** | Either README or YAML can be modified; both become consistent | Contributors must choose one format to edit |

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:1-36](), [.github/workflows/direct_merge_to_readme.yaml:1-39]()

## Complete Workflow Comparison

### Structural Comparison

```mermaid
graph TB
    subgraph "YAML→README Path"
        YAML_PR["merge_created_new_yaml.yaml"]
        YAML_PUSH["push_to_yaml.yaml"]
        
        YAML_PR --> BUILD1["build_readme.py"]
        YAML_PUSH --> BUILD2["build_readme.py"]
    end
    
    subgraph "README→YAML Path"
        README_PR["direct_merge_to_readme.yaml"]
        README_PUSH["push_to_readme.yaml"]
        
        README_PR --> SORT1["sort.py"]
        README_PUSH --> SORT2["sort.py"]
        SORT1 --> CREATE1["create_yamls.py"]
        SORT2 --> CREATE2["create_yamls.py"]
    end
    
    BUILD1 -.->|"Identical script"| BUILD2
    SORT1 -.->|"Identical script"| SORT2
    CREATE1 -.->|"Identical script"| CREATE2
```

### Key Differences Between Workflows

| Aspect | PR Merge Workflows | Direct Push Workflows |
|--------|-------------------|----------------------|
| **Trigger Type** | `pull_request: types: [closed]` | `push` |
| **Conditional Execution** | `if: github.event.pull_request.merged == true` | None (always runs) |
| **Commit Message** | "...from the PR merge" | "...from the direct push" |
| **Use Case** | External contributors | Maintainers with write access |
| **Frequency** | More common | Less common |

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:3-12](), [.github/workflows/push_to_yaml.yaml:3-8](), [.github/workflows/direct_merge_to_readme.yaml:3-12](), [.github/workflows/push_to_readme.yaml:3-8]()

## Error Handling and Edge Cases

The workflows have minimal explicit error handling but rely on GitHub Actions' default behaviors:

1. **Script Failures**: If `build_readme.py`, `sort.py`, or `create_yamls.py` exit with non-zero status, the workflow fails and no commit is made
2. **Merge Conflicts**: The `force: true` push overwrites conflicts, prioritizing the automated output
3. **Missing Dependencies**: If `pip install pyyaml` fails, the workflow terminates before executing scripts
4. **Empty Changes**: Git commit fails if there are no changes to stage, which terminates the workflow (this is expected behavior when scripts produce no modifications)

No explicit error recovery or notification mechanisms are implemented beyond GitHub's standard workflow failure notifications.

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:21-35]()

---

