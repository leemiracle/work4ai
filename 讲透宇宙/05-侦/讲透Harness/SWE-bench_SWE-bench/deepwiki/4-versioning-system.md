<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-bench/SWE-bench · page 4 Versioning System · fetched 2026-11-13 -->

# Versioning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [swebench/__init__.py](swebench/__init__.py)
- [swebench/collect/__init__.py](swebench/collect/__init__.py)
- [swebench/harness/__init__.py](swebench/harness/__init__.py)
- [swebench/versioning/__init__.py](swebench/versioning/__init__.py)
- [swebench/versioning/constants.py](swebench/versioning/constants.py)
- [swebench/versioning/get_versions.py](swebench/versioning/get_versions.py)

</details>



The Versioning System is a critical subsystem in SWE-bench, responsible for managing environment specifications across multiple programming languages, repositories, and versions. It provides the mapping between task instances and their exact execution environments, ensuring reproducible evaluation by specifying package dependencies, build commands, test commands, and Docker runtime configurations.

## System Architecture

The versioning system serves as a central registry that connects task instances to their precise environment configurations. It operates as a lookup table that maps `(repository, version)` tuples to detailed specifications, which are then used to generate Docker images and execution scripts.

```mermaid
graph TB
    subgraph "Input Sources"
        INSTANCE["SWEbenchInstance<br/>repo + version + base_commit"]
        WEB["Web Sources<br/>GitHub/PyPI"]
        BUILD["Build Configs<br/>setup.py/package.json"]
    end
    
    subgraph "Version Discovery"
        GET_VER["get_version()<br/>Resolve version string"]
        PATTERNS["MAP_REPO_TO_VERSION_PATTERNS<br/>Regex patterns"]
        PATHS["MAP_REPO_TO_VERSION_PATHS<br/>File locations"]
        
        PATTERNS --> GET_VER
        PATHS --> GET_VER
    end
    
    subgraph "Central Registry"
        SPECS_DB["MAP_REPO_VERSION_TO_SPECS<br/>{repo: {version: specs}}"]
        
        subgraph "Language Modules"
            PY_SPECS["Python Specs<br/>MAP_REPO_VERSION_TO_SPECS_PY"]
            JS_SPECS["JavaScript Specs<br/>MAP_REPO_VERSION_TO_SPECS_JS"]
            JAVA_SPECS["Java Specs<br/>MAP_REPO_VERSION_TO_SPECS_JAVA"]
            GO_SPECS["MAP_REPO_VERSION_TO_SPECS_GO"]
            C_SPECS["MAP_REPO_VERSION_TO_SPECS_C"]
            OTHER["Ruby/Rust/PHP Specs"]
        end
    end
    
    subgraph "Specification Components"
        INSTALL["install commands"]
        BUILD_CMD["build commands"]
        TEST_CMD["test_cmd"]
        DOCK["docker_specs"]
        PRE["pre_install"]
        ENV_VARS["env_vars"]
    end
    
    subgraph "Script Generation"
        ENV_SCRIPT["make_env_script_list()<br/>Environment setup"]
        REPO_SCRIPT["make_repo_script_list()<br/>Repository preparation"]
        EVAL_SCRIPT["make_eval_script_list()<br/>Test execution"]
    end
    
    subgraph "Output"
        TESTSPEC["TestSpec object<br/>Complete specification"]
        DOCKER_IMGS["Docker Images<br/>base/env/instance"]
    end
    
    INSTANCE --> GET_VER
    WEB --> GET_VER
    BUILD --> GET_VER
    
    GET_VER --> SPECS_DB
    
    PY_SPECS --> SPECS_DB
    JS_SPECS --> SPECS_DB
    JAVA_SPECS --> SPECS_DB
    GO_SPECS --> SPECS_DB
    C_SPECS --> SPECS_DB
    OTHER --> SPECS_DB
    
    SPECS_DB --> INSTALL
    SPECS_DB --> BUILD_CMD
    SPECS_DB --> TEST_CMD
    SPECS_DB --> DOCK
    SPECS_DB --> PRE
    SPECS_DB --> ENV_VARS
    
    INSTALL --> ENV_SCRIPT
    BUILD_CMD --> REPO_SCRIPT
    TEST_CMD --> EVAL_SCRIPT
    DOCK --> ENV_SCRIPT
    PRE --> ENV_SCRIPT
    
    ENV_SCRIPT --> TESTSPEC
    REPO_SCRIPT --> TESTSPEC
    EVAL_SCRIPT --> TESTSPEC
    
    TESTSPEC --> DOCKER_IMGS
```

Sources: [swebench/__init__.py:7-12](), [swebench/__init__.py:54-68](), [swebench/versioning/get_versions.py:58-103](), [swebench/versioning/constants.py:2-56]()

## Central Configuration Database

The core of the versioning system is `MAP_REPO_VERSION_TO_SPECS`, a nested dictionary structure that maps repository names to version-specific configurations. This constant is exported from the main package and used throughout the evaluation harness.

```mermaid
graph LR
    subgraph "MAP_REPO_VERSION_TO_SPECS Structure"
        ROOT["MAP_REPO_VERSION_TO_SPECS"]
        
        subgraph "Repository Level"
            REPO1["'astropy/astropy'"]
            REPO2["'django/django'"]
            REPO3["'redis/redis'"]
            REPON["'...'"]
        end
        
        subgraph "Version Level"
            V1["'3.0'"]
            V2["'3.1'"]
            V3["'4.0'"]
        end
        
        subgraph "Specification Fields"
            INST["install: list[str]"]
            BUILD["build: list[str]"]
            TEST["test_cmd: list[str]"]
            DOCK["docker_specs: dict"]
            PRE["pre_install: list[str]"]
            ENV["env_vars: dict"]
            PIP["pip_packages: list[str]"]
            PKGS["packages: str"]
        end
    end
    
    ROOT --> REPO1
    ROOT --> REPO2
    ROOT --> REPO3
    ROOT --> REPON
    
    REPO1 --> V1
    REPO1 --> V2
    REPO2 --> V3
    
    V1 --> INST
    V1 --> BUILD
    V1 --> TEST
    V1 --> DOCK
    V1 --> PRE
    V1 --> ENV
    V1 --> PIP
    V1 --> PKGS
```

The database is assembled from language-specific modules and exported as a single constant:

| Export Symbol | Source Module | Purpose |
|---------------|---------------|---------|
| `MAP_REPO_VERSION_TO_SPECS` | `swebench.harness.constants` | Main export point |
| `MAP_REPO_VERSION_TO_SPECS_PY` | `swebench.harness.constants.python` | Python repositories |
| `MAP_REPO_VERSION_TO_SPECS_JS` | `swebench.harness.constants.javascript` | JavaScript repositories |
| `MAP_REPO_VERSION_TO_SPECS_JAVA` | `swebench.harness.constants.java` | Java repositories |
| `MAP_REPO_VERSION_TO_SPECS_GO` | `swebench.harness.constants.go` | Go repositories |
| `MAP_REPO_VERSION_TO_SPECS_C` | `swebench.harness.constants.c` | C/C++ repositories |

Sources: [swebench/__init__.py:7-12](), [swebench/harness/constants.py:1-end]()

## Version Discovery

The versioning system provides functions to discover and resolve version strings from various sources. These functions support two primary strategies: web scraping and build configuration parsing.

### Version Discovery Logic

The `get_version` function is the primary entry point for looking up an instance's version. It can either look up the version by searching GitHub at the instance's base commit or by building the repository locally and parsing the build artifacts.

```mermaid
graph TB
    subgraph "Version Discovery Functions"
        GET_VER["get_version(instance, is_build, path_repo)<br/>Main entry point"]
        FROM_WEB["get_versions_from_web(data)<br/>Scrape online sources"]
        FROM_BUILD["get_versions_from_build(data)<br/>Parse build configs"]
        FIND_TEXT["_find_version_in_text(text, instance)<br/>Regex matching"]
    end
    
    subgraph "Repository-Specific Patterns"
        PATTERNS["MAP_REPO_TO_VERSION_PATTERNS<br/>Regex patterns by repo"]
        PATHS["MAP_REPO_TO_VERSION_PATHS<br/>File paths by repo"]
    end
    
    subgraph "Version Sources"
        GITHUB["GitHub Raw URL"]
        BUILD_FILES["Local Files (is_build=True)"]
    end
    
    subgraph "Output"
        MAP_VER["map_version_to_task_instances()<br/>Link versions to instances"]
    end
    
    PATTERNS --> FIND_TEXT
    PATHS --> GET_VER
    
    GITHUB --> GET_VER
    BUILD_FILES --> GET_VER
    
    GET_VER --> FIND_TEXT
    FIND_TEXT --> GET_VER
    
    GET_VER --> MAP_VER
```

The `MAP_REPO_TO_VERSION_PATTERNS` and `MAP_REPO_TO_VERSION_PATHS` constants provide repository-specific configuration for version discovery:

| Constant | Purpose | Structure |
|----------|---------|-----------|
| `MAP_REPO_TO_VERSION_PATTERNS` | Regex patterns to extract version strings | `{repo: [pattern1, pattern2, ...]}` |
| `MAP_REPO_TO_VERSION_PATHS` | File paths where versions are defined | `{repo: [path1, path2, ...]}` |

Sources: [swebench/versioning/get_versions.py:32-57](), [swebench/versioning/get_versions.py:58-103](), [swebench/versioning/get_versions.py:106-128](), [swebench/versioning/constants.py:2-22](), [swebench/versioning/constants.py:25-56]()

## Implementation Details

### Version Extraction from Text
The `_find_version_in_text` function applies regex patterns defined in `MAP_REPO_TO_VERSION_PATTERNS` to text extracted from version files. It includes special handling for repositories like `pyvista/pyvista` to correctly parse complex version strings.

Sources: [swebench/versioning/get_versions.py:32-57]()

### Version Resolution Strategy
1. **Local Build**: If `is_build` is `True`, `get_version` searches for version files at `path_repo` using paths from `MAP_REPO_TO_VERSION_PATHS`.
2. **Web Lookup**: Otherwise, it constructs a URL using `SWE_BENCH_URL_RAW` (set to `https://raw.githubusercontent.com/`), the repository name, and the base commit to fetch the version file directly from GitHub.

Sources: [swebench/versioning/get_versions.py:58-103](), [swebench/versioning/constants.py:58-58]()

### Batch Processing
`map_version_to_task_instances` takes a list of task instances and returns a mapping from version strings to lists of instances. If instances already have a "version" key, it uses it; otherwise, it calls `get_version` for each instance.

Sources: [swebench/versioning/get_versions.py:106-128]()

## Reproducible Environments

Versioning ensures reproducibility by pinning the environment to a specific state. When an instance is processed:
1. The `base_commit` determines the exact state of the code.
2. The `version` string (discovered via `get_version`) selects the correct specification from `MAP_REPO_VERSION_TO_SPECS`.
3. The specification defines the exact `install` commands, `pip_packages`, and `docker_specs` (e.g., `python_version`, `conda_version`) required to recreate the environment as it existed when that version was current.

Sources: [swebench/versioning/get_versions.py:156-190](), [swebench/harness/constants.py:1-end]()

---

