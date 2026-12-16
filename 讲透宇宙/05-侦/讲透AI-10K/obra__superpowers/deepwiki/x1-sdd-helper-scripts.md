<!-- source: DeepWiki mcp.deepwiki.com · repo obra/superpowers · extra page SDD Helper Scripts · fetched 2026-11-19 -->

# SDD Helper Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-07-06-sdd-plan-scoped-workspace.md](docs/superpowers/specs/2026-07-06-sdd-plan-scoped-workspace.md)
- [skills/subagent-driven-development/scripts/review-package](skills/subagent-driven-development/scripts/review-package)
- [skills/subagent-driven-development/scripts/sdd-workspace](skills/subagent-driven-development/scripts/sdd-workspace)
- [skills/subagent-driven-development/scripts/task-brief](skills/subagent-driven-development/scripts/task-brief)
- [tests/claude-code/test-sdd-workspace.sh](tests/claude-code/test-sdd-workspace.sh)
- [tests/sdd-helper-paths/test-sdd-helper-paths.sh](tests/sdd-helper-paths/test-sdd-helper-paths.sh)

</details>



This page provides a detailed technical reference for the helper scripts used in the Subagent-Driven Development (SDD) workflow: `sdd-workspace`, `task-brief`, and `review-package`. It also details the `.superpowers/sdd` workspace layout, error handling protocols, and the test suites validating these components [docs/superpowers/specs/2026-07-06-sdd-plan-scoped-workspace.md:1-139]().

Sources:
- [docs/superpowers/specs/2026-07-06-sdd-plan-scoped-workspace.md:1-139]()

## SDD Workspace Layout and Resolution

The SDD workflow establishes plan-scoped workspaces under `<repo-root>/.superpowers/sdd/` to isolate short-lived artifacts (`progress.md`, task briefs, implementer reports, and review packages) per implementation plan [skills/subagent-driven-development/scripts/sdd-workspace:1-29](). This structural separation prevents cross-plan collisions where a follow-up plan misreads a stale ledger or overwrites sibling artifacts.

The directory layout conforms to the following structure:
```
<repo-root>/
├── .superpowers/
│   └── sdd/
│       ├── .gitignore  (self-ignoring, contains only '*')
│       ├── <plan-slug>/
│       │   ├── plan-path  (marker file recording canonical plan path)
│       │   ├── progress.md
│       │   ├── task-1-brief.md
│       │   ├── task-1-report.md
│       │   └── review-<base7>..<head7>.diff
│       └── <plan-slug-disambiguated>/
│           ├── plan-path
│           └── ...
└── <plan-file>.md
```

The parent directory contains a self-ignoring `.gitignore` initialized with `*` [skills/subagent-driven-development/scripts/sdd-workspace:102](), rendering the entire workspace invisible to `git status` and `git add -A` [tests/claude-code/test-sdd-workspace.sh:128-146](). Each plan directory contains a `plan-path` marker file that stores either a repo-relative or absolute path to the owning plan [skills/subagent-driven-development/scripts/sdd-workspace:68-75](). When base filenames collide across different parent directories, `sdd-workspace` disambiguates them using parent directory names and incremental counters (`$slug-$parent-$n`) [skills/subagent-driven-development/scripts/sdd-workspace:90-97]().

Diagram: Workspace Resolution Mapping (Natural Language to Code Entities)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PlanFileSelection"] --> B["WorkspaceDirectoryAllocation"]
        B --> C["GitIgnoredIsolation"]
    end
    subgraph "CodeEntitySpace"
        D["sdd-workspace"] --> E["slug=$(basename \"$plan\" .md)"]
        E --> F["toplevel=$(\"$here/sdd-repo\")]"]
        F --> G["owns()"]
        G --> H["printf '*\\n' > \"$base/.gitignore\""]
    end
    A -.-> D
    B -.-> E
    B -.-> F
    B -.-> G
    C -.-> H
```
Sources:
- [skills/subagent-driven-development/scripts/sdd-workspace:1-110]()
- [tests/claude-code/test-sdd-workspace.sh:128-146]()
- [docs/superpowers/specs/2026-07-06-sdd-plan-scoped-workspace.md:48-71]()

## `sdd-workspace` Script

The `sdd-workspace` script [skills/subagent-driven-development/scripts/sdd-workspace]() resolves and provisions the absolute path of the workspace directory for a given plan.

### Usage and Arguments
- **Usage**: `sdd-workspace [-C DIR] PLAN_FILE` [skills/subagent-driven-development/scripts/sdd-workspace:35]()
- `-C DIR`: Optional flag to execute as if started in `DIR` [skills/subagent-driven-development/scripts/sdd-workspace:39-43]().
- `PLAN_FILE`: Path to the target implementation plan [skills/subagent-driven-development/scripts/sdd-workspace:50]().

### Implementation Mechanics
1. **Directory Context Switch**: Handles `-C DIR` validation and shifts execution context [skills/subagent-driven-development/scripts/sdd-workspace:39-43]().
2. **Slug Derivation**: Extracts the filename without `.md` via `basename "$plan" .md` [skills/subagent-driven-development/scripts/sdd-workspace:53]().
3. **Repository Root Discovery**: Invokes `sdd-repo` to locate the git root (`toplevel`) and resolves physical paths using `pwd -P` [skills/subagent-driven-development/scripts/sdd-workspace:63-64]().
4. **Ownership Checking (`owns`)**: The `owns()` helper function verifies whether an existing directory contains a matching `plan-path` marker or claims an unassigned/legacy directory [skills/subagent-driven-development/scripts/sdd-workspace:80-87]().
5. **Path Output**: Prints the normalized absolute path, using `cygpath -m` on Windows environments for cross-platform compatibility with PowerShell and native tools [skills/subagent-driven-development/scripts/sdd-workspace:104-110]().

Sources:
- [skills/subagent-driven-development/scripts/sdd-workspace:1-110]()

## `task-brief` Script

The `task-brief` script [skills/subagent-driven-development/scripts/task-brief]() extracts an individual task's text from an implementation plan into a dedicated brief file (`task-<N>-brief.md`) inside the plan workspace.

### Usage and Arguments
- **Usage**: `task-brief [-C DIR] PLAN_FILE TASK_NUMBER [OUTFILE]` [skills/subagent-driven-development/scripts/task-brief:6]()
- `PLAN_FILE`: Target implementation plan [skills/subagent-driven-development/scripts/sdd-workspace:50]()
- `TASK_NUMBER`: Alphanumeric task identifier (e.g., `3`, `6b`, `A1`, `2.1`) [skills/subagent-driven-development/scripts/task-brief:25]()
- `OUTFILE`: Optional override destination [skills/subagent-driven-development/scripts/task-brief:28-35]()

### Implementation Mechanics
1. **Output Destination Resolution**: If `OUTFILE` is omitted, `task-brief` executes `sdd-workspace` to determine the target path: `$dir/task-${n}-brief.md` [skills/subagent-driven-development/scripts/task-brief:28-35]().
2. **Robust `awk` Parsing**: Parses markdown headings matching `Task` followed by alphanumeric/dotted IDs while respecting code fences (`infence` state tracking). Prevents unclosed code fences from consuming downstream content by exiting with code `4` upon corruption detection [skills/subagent-driven-development/scripts/task-brief:62-97]().
3. **Validation & Exit Codes**: Exits with status `2` on argument errors, `3` if the task cannot be found, and `4` if an unclosed code fence blocks parsing [skills/subagent-driven-development/scripts/task-brief:20-22], [skills/subagent-driven-development/scripts/task-brief:84-86], [skills/subagent-driven-development/scripts/task-brief:103-105]().

Sources:
- [skills/subagent-driven-development/scripts/task-brief:1-108]()

## `review-package` Script

The `review-package` script [skills/subagent-driven-development/scripts/review-package]() generates a consolidated review bundle containing commit logs, diff statistics, and unified diffs with extended context (`-U10`) for a specified commit range.

### Usage and Arguments
- **Usage**: `review-package [-C DIR] PLAN_FILE BASE HEAD [OUTFILE]` [skills/subagent-driven-development/scripts/review-package:7]()
- `PLAN_FILE`: Associated implementation plan [skills/subagent-driven-development/scripts/review-package:26]()
- `BASE`, `HEAD`: Git commit references bounding the review range [skills/subagent-driven-development/scripts/review-package:27-28]()
- `OUTFILE`: Optional explicit output path (defaults to `<workspace>/review-<base7>..<head7>.diff`) [skills/subagent-driven-development/scripts/review-package:43-48]()

### Implementation Mechanics
1. **Git Reference Verification**: Validates that both `BASE` and `HEAD` resolve to valid revisions using `git rev-parse --verify` [skills/subagent-driven-development/scripts/review-package:35-36]().
2. **Range Guards**: Asserts ancestry via `git merge-base --is-ancestor` and checks that the commit range is non-empty (`rev-list --count`), exiting with status `3` on violation [skills/subagent-driven-development/scripts/review-package:38-41]().
3. **Bundle Composition**: Aggregates `git log --oneline`, `git diff --stat`, and `git diff -U10` into the destination file [skills/subagent-driven-development/scripts/review-package:50-61]().

Diagram: Review Package & Task Brief Execution (Natural Language to Code Entities)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ExtractTaskRequirement"] --> B["PackageCommitDiff"]
    end
    subgraph "CodeEntitySpace"
        C["task-brief"] --> D["awk"]
        D --> E["$dir/task-${n}-brief.md"]
        F["review-package"] --> G["git merge-base --is-ancestor"]
        G --> H["git diff -U10"]
        H --> I["$dir/review-${base7}..${head7}.diff"]
    end
    A -.-> C
    A -.-> D
    A -.-> E
    B -.-> F
    B -.-> G
    B -.-> H
    B -.-> I
```
Sources:
- [skills/subagent-driven-development/scripts/review-package:1-64]()
- [skills/subagent-driven-development/scripts/task-brief:1-108]()

## Test Suites and Validation

The helper scripts and their integration characteristics are rigorously tested by test suites located under `tests/claude-code/test-sdd-workspace.sh` [tests/claude-code/test-sdd-workspace.sh:1-207]() and `tests/sdd-helper-paths/test-sdd-helper-paths.sh` [tests/sdd-helper-paths/test-sdd-helper-paths.sh:1-49]().

### Test Suite Coverage
- **`sdd-workspace` Unit Tests**: Verifies argument error handling (exit code 2), unique path resolution for separate plans, and self-ignoring `.gitignore` presence [tests/claude-code/test-sdd-workspace.sh:74-124]().
- **Git Visibility Checks**: Asserts that untracked workspace files remain invisible to `git status` and `git add -A` [tests/claude-code/test-sdd-workspace.sh:126-146]().
- **Alphanumeric Task ID Matching**: Tests distinct matching for task identifiers like `A1`, `A10`, `6`, `6b`, `2.1`, and `201` to prevent prefix collision bugs [tests/claude-code/test-sdd-workspace.sh:165-207]().
- **Helper Path Linting**: `test-sdd-helper-paths.sh` ensures that markdown skill documentation invokes helper scripts by their absolute paths from the working tree rather than relative paths [tests/sdd-helper-paths/test-sdd-helper-paths.sh:1-49]().

Sources:
- [tests/claude-code/test-sdd-workspace.sh:1-207]()
- [tests/sdd-helper-paths/test-sdd-helper-paths.sh:1-49]()

---

