<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/openpilot · extra page Linting and Static Analysis · fetched 2026-11-19 -->

# Linting and Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/lint/check_dependencies.py](scripts/lint/check_dependencies.py)
- [scripts/lint/check_nomerge_comments.sh](scripts/lint/check_nomerge_comments.sh)
- [scripts/lint/check_shebang_format.sh](scripts/lint/check_shebang_format.sh)
- [scripts/lint/lint.sh](scripts/lint/lint.sh)
- [scripts/post-commit](scripts/post-commit)
- [tools/op.sh](tools/op.sh)
- [tools/release/check-dirty.sh](tools/release/check-dirty.sh)
- [tools/release/check-submodules.sh](tools/release/check-submodules.sh)
- [tools/scripts/adb_ssh.sh](tools/scripts/adb_ssh.sh)
- [tools/setup.sh](tools/setup.sh)

</details>



## Purpose and Scope
The linting and static analysis infrastructure in openpilot ensures code cleanliness, consistency, type safety, and prevents performance or dependency regressions. Centered around `scripts/lint/lint.sh`, the framework runs a suite of automated checks encompassing Python linters, shell script checkers, dependency footprint limits, shebang standards, and merge conflict protections `[scripts/lint/lint.sh:1-60]()`. This page details the implementation of these checks, the local post-commit hook integration, and how verification is executed.

---

## The Linter Runner Architecture (`lint.sh`)
The core entry point for static checks is `scripts/lint/lint.sh` `[scripts/lint/lint.sh:1-127]()`. It utilizes a custom helper function `run()` that captures command output, suppresses or displays logs depending on pass/fail status, and aggregates errors into a unified exit status `[scripts/lint/lint.sh:16-42]()`.

The script parses command-line arguments to support selective testing, skipping, or fast-mode execution via `--fast` (which bypasses slower checks like `ty` and `codespell`) `[scripts/lint/lint.sh:54-57, 96-103]()`. Target files are dynamically harvested using `git ls-files` to ensure only tracked openpilot source files and relevant shell scripts are evaluated `[scripts/lint/lint.sh:108-125]()`.

```mermaid
graph TD
    A["lint.sh"] --> B["parse_arguments"]
    B --> C["gather_git_files"]
    C --> D["run_tests"]
    D --> E["ruff"]
    D --> F["check_shell.py"]
    D --> G["check_dependencies.py"]
    D --> H["check_indentation.py"]
    D --> I["check_shebang_format.sh"]
    D --> J["check_nomerge_comments.sh"]
    D --> K["ty & codespell (if not --fast)"]
    
    subgraph "Code Entity Space"
      E
      F
      G
      H
      I
      J
      K
    end
```
*Figure 1: Control flow and component mapping of `scripts/lint/lint.sh`.*

Sources: `[scripts/lint/lint.sh:1-127]()`

---

## Detailed Breakdown of Static Checks

### 1. Ruff and Type Checking (`ty`)
Python code formatting and style compliance are verified using `ruff check openpilot --quiet` `[scripts/lint/lint.sh:45]()`. For deep type verification, `ty check openpilot` is executed during full test runs (`[scripts/lint/lint.sh:55]()`).

### 2. Shebang Format Validation (`check_shebang_format.sh`)
To maintain consistency across executable Python and shell scripts, `scripts/lint/check_shebang_format.sh` enforces strict shebang standards `[scripts/lint/check_shebang_format.sh:1-15]()`. It searches target files for python or bash shebangs and ensures they precisely match `#!/usr/bin/env python3` or `#!/usr/bin/env bash` `[scripts/lint/check_shebang_format.sh:5-13]()`.

```mermaid
graph TD
    A["check_shebang_format.sh"] --> B["grep python shebangs"]
    A --> C["grep bash shebangs"]
    B --> D{"Matches #!/usr/bin/env python3?"}
    C --> E{"Matches #!/usr/bin/env bash?"}
    D -- No --> F["FAIL = 1"]
    E -- No --> F
    D -- Yes --> G["PASS"]
    E -- Yes --> G

    subgraph "Code Entity Space"
      A
      F
      G
    end
```
*Figure 2: Validation logic inside `scripts/lint/check_shebang_format.sh`.*

Sources: `[scripts/lint/lint.sh:51]()`, `[scripts/lint/check_shebang_format.sh:1-15]()`

### 3. Dependency Footprint and Environment Limits (`check_dependencies.py`)
To prevent unchecked dependency bloat, `scripts/lint/check_dependencies.py` verifies the size of the virtual environment and package counts against hardcoded limits `[scripts/lint/check_dependencies.py:1-37]()`. It inspects `pyproject.toml` and queries installed distributions via `importlib.metadata` `[scripts/lint/check_dependencies.py:13-16]`.

| Metric Checked | Description | Upper Limit | Source |
| --- | --- | --- | --- |
| Direct dependencies (all extras) | Count of direct project dependencies plus optional extras | 37 | `[scripts/lint/check_dependencies.py:27]()` |
| Total dependencies | Count of all installed packages (including transitive) | 65 | `[scripts/lint/check_dependencies.py:28]()` |
| Venv size (MiB) | Logical file size summation of `sys.prefix` | 550 | `[scripts/lint/check_dependencies.py:29]()` |

Sources: `[scripts/lint/lint.sh:47]()`, `[scripts/lint/check_dependencies.py:1-37]()`

### 4. Merge Artifact Protection (`check_nomerge_comments.sh`)
To prevent accidental merging of work-in-progress code or conflict markers, `scripts/lint/check_nomerge_comments.sh` scans files for `NOMERGE` tags in comments (`#` or `//`) `[scripts/lint/check_nomerge_comments.sh:1-10]()`. If any match is found, the check fails with a non-zero exit status `[scripts/lint/check_nomerge_comments.sh:5-8]()`.

Sources: `[scripts/lint/lint.sh:52]()`, `[scripts/lint/check_nomerge_comments.sh:1-10]()`

### 5. Additional Python and Shell Helpers
Other checks integrated into the runner include:
- `check_shell.py`: Validates shell script syntax and formatting `[scripts/lint/lint.sh:46]()`.
- `check_indentation.py`: Ensures consistent Python indentation across `PYTHON_FILES` `[scripts/lint/lint.sh:48]()`.
- `check_added_large_files.py`: Ensures no newly added files exceed 120 KiB `[scripts/lint/lint.sh:49]()`.
- `check_shebang_scripts_are_executable.py`: Verifies that scripts with shebang headers possess execute permissions `[scripts/lint/lint.sh:50]()`.
- `codespell`: Scans `ALL_FILES` for common spelling mistakes (run during full passes) `[scripts/lint/lint.sh:56]()`.

Sources: `[scripts/lint/lint.sh:44-60]()`

---

## Post-Commit Hook Integration
Openpilot encourages immediate feedback by installing a Git post-commit hook that triggers a fast lint run (`tools/op.sh lint --fast`) immediately following a local commit `[scripts/post-commit:1-7]()`.

```mermaid
graph TD
    A["git commit"] --> B["scripts/post-commit"]
    B --> C["tools/op.sh"]
    C --> D["lint.sh --fast"]
    D --> E{"Tests pass?"}
    E -- Yes --> F["Success"]
    E -- No --> G["Print Lint Errors"]

    subgraph "Code Entity Space"
      B
      C
      D
    end
```
*Figure 3: Post-commit automation workflow.*

### Hook Installation
The post-commit hook is automatically configured during local environment setup (`tools/setup.sh` calling `tools/op.sh post-commit`) `[tools/setup.sh:129-131]()`. The installation logic in `tools/op.sh` sets up a `post-commit.d` directory structure and establishes a symbolic link to `scripts/post-commit` inside `.git/hooks` `[tools/op.sh:74-82]()`.

Sources: `[tools/op.sh:74-82]()`, `[tools/setup.sh:129-131]()`, `[scripts/post-commit:1-7]()`

---

## Continuous Integration (CI) Usage
In addition to local development usage via `tools/op.sh lint` or direct execution of `scripts/lint/lint.sh`, the linter runs as part of the continuous integration pipeline on GitHub Actions and Jenkins. This guarantees that contributions adhere strictly to formatting rules, dependency boundaries, and type safety constraints before merging.

Sources: `[scripts/lint/lint.sh:1-60]()`

---

