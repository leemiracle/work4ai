<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-bench/SWE-bench · page 5 Data Collection System · fetched 2026-11-13 -->

# Data Collection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/collect/README.md](swebench/collect/README.md)
- [swebench/collect/build_dataset.py](swebench/collect/build_dataset.py)
- [swebench/collect/get_tasks_pipeline.py](swebench/collect/get_tasks_pipeline.py)
- [swebench/collect/make_lite/criteria.py](swebench/collect/make_lite/criteria.py)
- [swebench/collect/print_pulls.py](swebench/collect/print_pulls.py)
- [swebench/collect/utils.py](swebench/collect/utils.py)
- [tests/test_collect_cli.py](tests/test_collect_cli.py)
- [tests/test_data/pvlib.jsonl](tests/test_data/pvlib.jsonl)

</details>



## Purpose and Scope

The Data Collection system extracts task instances from GitHub repositories by mining closed pull requests (PRs) and their associated issues. This system forms the foundation of SWE-bench by converting real-world software engineering work into structured evaluation tasks.

This page provides an overview of the collection pipeline architecture and data flow. For detailed information about specific components, see:
- [GitHub Data Pipeline](#5.1) — PR extraction, API interaction, and rate limiting.
- [Task Instance Construction](#5.2) — Converting PRs to task instances, patch extraction, and validation.

For information about what happens after collection (dataset preparation for training/evaluation), see [Dataset Preparation](#6).

**Sources:** [swebench/collect/README.md:1-65]()

## Overview

The collection pipeline automatically extracts task instances from GitHub repositories by:

1.  **Mining Pull Requests**: Retrieving all closed PRs from target repositories using the GitHub API via the `Repo` class [swebench/collect/utils.py:34-49]().
2.  **Extracting Metadata**: Identifying resolved issues, problem statements, and code patches [swebench/collect/build_dataset.py:21-48]().
3.  **Validating Instances**: Filtering for PRs with valid test modifications and merged status [swebench/collect/build_dataset.py:51-80]().
4.  **Generating Outputs**: Creating structured JSONL files containing task instances [swebench/collect/build_dataset.py:142-181]().

The pipeline is primarily designed for PyPI packages [swebench/collect/README.md:16-16]() and can process multiple repositories in parallel using multiple GitHub API tokens to maximize throughput [swebench/collect/get_tasks_pipeline.py:118-139]().

**Key Components:**
- `print_pulls.py`: Extracts PR metadata from GitHub [swebench/collect/print_pulls.py:23-50]().
- `build_dataset.py`: Converts raw PR metadata into structured task instances [swebench/collect/build_dataset.py:97-188]().
- `get_tasks_pipeline.py`: Orchestrates multi-repository collection across parallel processes [swebench/collect/get_tasks_pipeline.py:97-140]().
- `utils.py`: Contains the `Repo` class and shared extraction logic [swebench/collect/utils.py:34-34]().

**Sources:** [swebench/collect/print_pulls.py:1-139](), [swebench/collect/build_dataset.py:1-197](), [swebench/collect/get_tasks_pipeline.py:1-168]()

## Collection Pipeline Architecture

The following diagram shows the complete collection pipeline from GitHub repositories to task instance files, bridging the Natural Language Space (Issues/PR descriptions) to the Code Entity Space (Patches/Commits).

### Collection Data Flow
```mermaid
graph TB
    subgraph "Input_Sources"
        REPOS["Repository List<br/>(owner/name)"]
        TOKENS["GITHUB_TOKENS<br/>(Environment Var)"]
    end
    
    subgraph "Pipeline_Orchestration [get_tasks_pipeline.py]"
        GTP["main()"]
        SPLIT["split_instances()<br/>Distribute by Token"]
        POOL["multiprocessing.Pool<br/>Parallel Workers"]
    end
    
    subgraph "PR_Extraction [print_pulls.py]"
        PP["log_all_pulls()"]
        REPO_CLASS["Repo Class<br/>(utils.py)"]
        GET_PULLS["get_all_loop()<br/>Paginated API"]
        EXTRACT_ISS["extract_resolved_issues()<br/>Regex Keyword Match"]
        PR_FILE["repo-prs.jsonl<br/>(Raw Metadata)"]
    end
    
    subgraph "Task_Construction [build_dataset.py]"
        BD["main()"]
        VALIDATE["is_valid_pull()<br/>(Merged + Issues)"]
        CREATE["create_instance()"]
        PATCHES["extract_patches()<br/>(unidiff)"]
        PROB["extract_problem_statement_and_hints()"]
    end
    
    subgraph "Output_Files"
        ALL_FILE["jsonl.all<br/>(Training Set)"]
        EVAL_FILE["jsonl<br/>(Eval Set w/ Tests)"]
    end
    
    REPOS --> GTP
    TOKENS --> GTP
    GTP --> SPLIT
    SPLIT --> POOL
    POOL --> PP
    POOL --> BD
    
    PP --> REPO_CLASS
    REPO_CLASS --> GET_PULLS
    GET_PULLS --> EXTRACT_ISS
    EXTRACT_ISS --> PR_FILE
    
    PR_FILE --> BD
    BD --> VALIDATE
    VALIDATE --> CREATE
    CREATE --> PATCHES
    CREATE --> PROB
    PATCHES --> ALL_FILE
    PROB --> ALL_FILE
    ALL_FILE --> EVAL_FILE
```

**Sources:** [swebench/collect/get_tasks_pipeline.py:41-95](), [swebench/collect/print_pulls.py:23-50](), [swebench/collect/build_dataset.py:97-188](), [swebench/collect/utils.py:34-233]()

## Data Flow and Task Instance Structure

The pipeline transforms GitHub PRs through several validation stages to produce structured task instances.

### Natural Language to Code Mapping
The pipeline maps natural language descriptions (Problem Statements) to specific code entities (Patches and Base Commits).

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ISSUE["GitHub Issue<br/>(Title + Body)"]
        HINTS["Issue Comments<br/>(Pre-PR)"]
    end

    subgraph "Mapping_Logic"
        KW["PR_KEYWORDS<br/>(close, fix, resolve)"]
        REG["extract_resolved_issues()"]
    end

    subgraph "Code_Entity_Space"
        BASE["base_commit<br/>(Git SHA)"]
        PATCH["patch<br/>(Gold Solution)"]
        TEST["test_patch<br/>(Test Suite Δ)"]
    end

    ISSUE --> REG
    KW --> REG
    REG --> BASE
    REG --> PATCH
    HINTS --> PROB["problem_statement"]
    ISSUE --> PROB
    PROB --> INSTANCE["SWEbenchInstance"]
    BASE --> INSTANCE
    PATCH --> INSTANCE
    TEST --> INSTANCE
```

**Task Instance Structure:**
A task instance is a JSON object defined by the `create_instance` function [swebench/collect/build_dataset.py:21-48]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `repo` | `str` | The `owner/repo` full name [swebench/collect/build_dataset.py:36-36]() |
| `instance_id` | `str` | Unique ID: `owner__repo-pull_number` [swebench/collect/build_dataset.py:38-40]() |
| `base_commit` | `str` | Git SHA of the commit the PR branched from [swebench/collect/build_dataset.py:42-42]() |
| `patch` | `str` | The solution diff (excluding tests) [swebench/collect/build_dataset.py:43-43]() |
| `test_patch` | `str` | The test modifications diff [swebench/collect/build_dataset.py:44-44]() |
| `problem_statement`| `str` | Combined text of linked issues [swebench/collect/build_dataset.py:45-45]() |

**Sources:** [swebench/collect/build_dataset.py:21-48](), [swebench/collect/utils.py:312-333]()

## Multi-Repository Parallel Processing

The pipeline supports efficient collection from multiple repositories using parallel processing with multiple GitHub API tokens.

**Token Distribution Strategy:**
1.  Load all tokens from `GITHUB_TOKENS` environment variable [swebench/collect/get_tasks_pipeline.py:118-122]().
2.  Split repository list into sublists using `split_instances` [swebench/collect/get_tasks_pipeline.py:18-38]().
3.  Spawn a `multiprocessing.Pool` where each worker uses a unique token [swebench/collect/get_tasks_pipeline.py:138-139]().

**Rate Limit Handling:**
-   Each API call is wrapped in `call_api` [swebench/collect/utils.py:50-76]().
-   On `HTTP403ForbiddenError`, the system checks the rate limit and sleeps for 5 minutes if exhausted [swebench/collect/utils.py:64-73]().

**Sources:** [swebench/collect/get_tasks_pipeline.py:18-39](), [swebench/collect/get_tasks_pipeline.py:97-140](), [swebench/collect/utils.py:50-76]()

## Output Files and Their Uses

The collection pipeline generates two primary types of output files [swebench/collect/README.md:21-28]():

| File Type | Purpose | Validation Criteria |
| :--- | :--- | :--- |
| `<repo>-prs.jsonl` | Raw PR metadata | All PRs fetched from GitHub API [swebench/collect/print_pulls.py:43-45]() |
| `<repo>-task-instances.jsonl.all` | Training Data | Must have `patch` and `problem_statement` [swebench/collect/build_dataset.py:67-80]() |
| `<repo>-task-instances.jsonl` | Evaluation Data | Must have a non-empty `test_patch` [swebench/collect/build_dataset.py:83-94]() |

**Sources:** [swebench/collect/build_dataset.py:142-181](), [swebench/collect/README.md:21-28]()

## Filtering and Criteria

The system includes a `make_lite` module for attribute-based filtering of task instances.

**Lite Criteria Functions:**
-   `leq_n_code_lines`: Filters by maximum lines of code changed [swebench/collect/make_lite/criteria.py:145-156]().
-   `leq_n_files`: Filters by maximum number of files modified [swebench/collect/make_lite/criteria.py:158-163]().
-   `contains_image`: Excludes instances containing image or video links [swebench/collect/make_lite/criteria.py:39-74]().
-   `contains_git_commit_hash`: Detects if the problem statement contains specific commit references [swebench/collect/make_lite/criteria.py:8-19]().

**Sources:** [swebench/collect/make_lite/criteria.py:1-180]()

---

