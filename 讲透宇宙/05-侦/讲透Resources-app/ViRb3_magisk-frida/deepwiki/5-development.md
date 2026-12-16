<!-- source: DeepWiki mcp.deepwiki.com · repo ViRb3/magisk-frida · page 5 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [pyproject.toml](pyproject.toml)
- [util.py](util.py)

</details>



This document provides guidance for developers who want to contribute to or modify MagiskFrida. It covers the development environment setup, core development workflow, and the automated version management system that powers the project.

For information about the broader build system architecture, see [Build System](#3). For details about the CI/CD automation, see [CI/CD Pipeline](#3.3). For comprehensive setup instructions, see [Development Setup](#5.1).

## Development Environment

MagiskFrida uses Python 3.12+ with minimal dependencies to maintain a lightweight development experience. The project is configured using modern Python tooling with `pyproject.toml`.

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `requests` | >=2.32.3 | GitHub API interactions for Frida releases |
| `ruff` | >=0.8.2 | Code linting and formatting (dev only) |

The project requires Python 3.12 or higher and uses `requests` for HTTP calls to the GitHub API when checking Frida releases.

**Sources:** [pyproject.toml:1-9]()

## Development Workflow

The development workflow centers around the automated version management system implemented in `main.py` and supporting utilities in `util.py`. The system automatically detects when Frida releases new versions and triggers builds accordingly.

### Core Development Flow

```mermaid
flowchart TD
    DEV["Developer"] --> COMMIT["git commit"]
    COMMIT --> TRIGGER["main.py execution"]
    
    subgraph "Version Detection"
        TRIGGER --> get_last_frida_tag["get_last_frida_tag()"]
        TRIGGER --> get_last_project_tag["get_last_project_tag()"]
        TRIGGER --> get_last_commit_tag["get_last_commit_tag()"]
    end
    
    subgraph "Decision Logic"
        get_last_frida_tag --> COMPARE["Compare versions"]
        get_last_project_tag --> COMPARE
        get_last_commit_tag --> COMPARE
        COMPARE --> CHECK_RELEASE["Check commit message"]
    end
    
    subgraph "Build Trigger"
        CHECK_RELEASE --> DECISION{"Need new tag?"}
        DECISION -->|Yes| get_next_revision["get_next_revision()"]
        DECISION -->|No| BUILD_PLACEHOLDER["Build with placeholder"]
        get_next_revision --> WRITE_TAG["Write NEW_TAG.txt"]
        WRITE_TAG --> do_build["build.do_build()"]
        BUILD_PLACEHOLDER --> do_build
    end
    
    do_build --> ARTIFACTS["Build artifacts"]
```

**Sources:** [main.py:22-45]()

### Function Relationships

The codebase maintains clean separation between version management logic and utility functions:

```mermaid
graph TB
    subgraph "main.py"
        main_func["main()"]
    end
    
    subgraph "util.py - GitHub API"
        get_last_github_tag["get_last_github_tag(project_name)"]
        get_last_frida_tag["get_last_frida_tag()"]
    end
    
    subgraph "util.py - Git Operations"
        exec_git_command["exec_git_command(command_with_args)"]
        get_last_tag["get_last_tag(filter_args)"]
        get_last_project_tag["get_last_project_tag()"]
        get_last_commit_tag["get_last_commit_tag()"]
        get_commit_message["get_commit_message()"]
    end
    
    subgraph "util.py - Version Processing"
        strip_revision["strip_revision(tag)"]
        sort_tags["sort_tags(tags)"]
        get_next_revision["get_next_revision(current_tag)"]
    end
    
    subgraph "build.py"
        do_build["do_build(frida_tag, project_tag)"]
    end
    
    %% Main function calls
    main_func --> get_last_frida_tag
    main_func --> get_last_project_tag
    main_func --> get_last_commit_tag
    main_func --> strip_revision
    main_func --> get_next_revision
    main_func --> get_commit_message
    main_func --> do_build
    
    %% Utility function relationships
    get_last_frida_tag --> get_last_github_tag
    get_last_project_tag --> get_last_tag
    get_last_commit_tag --> get_last_tag
    get_last_tag --> exec_git_command
    get_last_tag --> sort_tags
    get_commit_message --> exec_git_command
    get_next_revision --> get_last_tag
```

**Sources:** [main.py:18-44](), [util.py:1-78]()

## Version Management System

The automated version management system is the core innovation of MagiskFrida, enabling zero-maintenance tracking of Frida releases.

### Version Decision Logic

The system implements sophisticated logic to determine when new releases are needed:

| Condition | Action | Trigger File |
|-----------|--------|--------------|
| Frida tag ≠ Project tag | Create new release | `NEW_TAG.txt` |
| Commit message = "release" AND no matching tag | Create new release | `NEW_TAG.txt` |
| All versions match | Build without release | None |

### Tag Format and Revision System

MagiskFrida uses a revision-based tagging system to handle multiple releases for the same Frida version:

```
Frida Version: 16.1.4
MagiskFrida Tags: 16.1.4-1, 16.1.4-2, 16.1.4-3, ...
```

The `get_next_revision()` function implements an incremental search to find the next available revision number.

**Sources:** [main.py:28-37](), [util.py:69-78]()

### GitHub API Integration

The system queries the GitHub API to retrieve the latest Frida release information:

```python
# util.py implementation pattern
releases_url = f"https://api.github.com/repos/{project_name}/releases/latest"
releases = requests.get(releases_url).json()
last_release = releases["tag_name"]
```

**Sources:** [util.py:12-17]()

## Local Development and Testing

### Running the Version Check

Execute the main script to test version detection logic:

```bash
python main.py
```

This will:
1. Check current Frida version via GitHub API
2. Compare with local project tags
3. Determine if a new release is needed
4. Create `NEW_TAG.txt` if tagging is required
5. Trigger the build process

### Development Dependencies

Install development dependencies for code quality:

```bash
pip install -e .[dev]
```

This installs `ruff` for linting and code formatting.

### Git Requirements

The version management system requires `git` to be available in the system PATH. The following git operations are used:

| Operation | Purpose |
|-----------|---------|
| `git tag -l` | List all project tags |
| `git tag -l --points-at HEAD` | Get tags for current commit |
| `git log --format=%B -n 1 HEAD` | Get current commit message |

**Sources:** [main.py:15](), [util.py:51-66]()

## Key Development Concepts

### NEW_TAG.txt Mechanism

The `NEW_TAG.txt` file serves as a communication mechanism between the version management system and the CI/CD pipeline. When this file exists, it signals that a new GitHub release should be created.

### Revision Stripping

The `strip_revision()` function removes the revision suffix (`-1`, `-2`, etc.) to compare base Frida versions, enabling proper version matching logic.

### Tag Sorting

The `sort_tags()` function implements version-aware sorting using regex splitting and integer comparison, ensuring that `1.11` correctly sorts after `1.9`.

**Sources:** [util.py:6-8](), [util.py:41-46](), [main.py:35-37]()

---

