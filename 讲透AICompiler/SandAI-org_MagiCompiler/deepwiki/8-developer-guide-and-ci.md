<!-- source: DeepWiki mcp.deepwiki.com · repo SandAI-org/MagiCompiler · page 8 Developer Guide and CI · fetched 2026-11-17 -->

# Developer Guide and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.codestyle/copyright.hook](.github/.codestyle/copyright.hook)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)

</details>



This page provides an overview of the contribution guidelines, code quality standards, and legal requirements for developing MagiCompiler. To maintain a high-performance and maintainable codebase, MagiCompiler employs a rigorous Continuous Integration (CI) pipeline that enforces consistent styling and licensing across Python and C++ components.

### Overview of Contribution Workflow

The development lifecycle in MagiCompiler is governed by a set of automated hooks and licensing rules. Before submitting a Pull Request, developers must ensure their code adheres to the defined formatting standards and includes the mandatory Apache 2.0 copyright headers.

MagiCompiler uses the `pre-commit` framework to orchestrate these checks. The pipeline includes:
1.  **Copyright Verification**: Ensuring every source file has the legal header.
2.  **Code Formatting**: Standardizing Python via `black` and `isort`.
3.  **Sanitization**: Removing unused imports, variables, and trailing whitespaces.
4.  **Structural Checks**: Preventing large files and merge conflicts from entering the repository.

### CI Pipeline and Code Entity Mapping

The following diagram illustrates how the CI configuration files relate to the specific tools and scripts used to validate the codebase.

**CI Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Configuration Space"
        PC_CONFIG[".pre-commit-config.yaml"]
        GIT_IGNORE[".gitignore"]
    end

    subgraph "Tooling & Scripts"
        COPYRIGHT_SCRIPT["./.github/.codestyle/copyright.hook"]
        BLACK["psf/black"]
        ISORT["mirrors-isort"]
        AUTOFLAKE["PyCQA/autoflake"]
    end

    subgraph "Enforcement Targets"
        PY_FILES["*.py / *.pyi"]
        CPP_FILES["*.cpp / *.cu / *.hpp"]
        YAML_FILES["*.yaml"]
    end

    PC_CONFIG -->|"Executes local hook"| COPYRIGHT_SCRIPT
    PC_CONFIG -->|"Runs"| BLACK
    PC_CONFIG -->|"Runs"| ISORT
    PC_CONFIG -->|"Runs"| AUTOFLAKE

    COPYRIGHT_SCRIPT -->|"Validates headers"| PY_FILES
    COPYRIGHT_SCRIPT -->|"Validates headers"| CPP_FILES
    BLACK -->|"Formats"| PY_FILES
    ISORT -->|"Sorts imports"| PY_FILES
    AUTOFLAKE -->|"Cleans"| PY_FILES
    
    GIT_IGNORE -->|"Excludes"| BUILD_ART["build/ / dist/"]
    GIT_IGNORE -->|"Excludes"| PY_CACHE["__pycache__ / *.pyc"]
```
**Sources:**
- [.pre-commit-config.yaml:1-61]()
- [.github/.codestyle/copyright.hook:1-120]()
- [.gitignore:1-217]()

---

### Code Style and Pre-commit Hooks

MagiCompiler enforces strict indentation and formatting rules that differ by language. Python code follows a 4-space indentation standard and is automatically formatted to a line length of 127 characters using `black` [[.pre-commit-config.yaml:37-42]](). C++ and CUDA code (including `.cu` and `.cuh` files) utilize a 2-space indentation standard enforced by the `remove-tabs` hook [[.pre-commit-config.yaml:29-32]]().

The `copyright_checker` hook is a custom Python script located at `./.github/.codestyle/copyright.hook` [[.pre-commit-config.yaml:5-9]](). It automatically prepends the Apache 2.0 license header to supported file types if they are missing. It intelligently handles shebangs (`#!`) and encoding declarations in Python files to ensure the header is placed correctly [[.github/.codestyle/copyright.hook:71-92]]().

For details on setting up the environment and running hooks locally, see **[Code Style and Pre-commit Hooks](#8.1)**.

**Sources:**
- [.pre-commit-config.yaml:24-36]()
- [.github/.codestyle/copyright.hook:41-50]()

---

### License and Legal

MagiCompiler is licensed under the **Apache License, Version 2.0** [[LICENSE:1-2]](). All contributions to the repository are subject to the terms of this license, which includes a perpetual, worldwide, non-exclusive, and irrevocable copyright and patent grant from the contributors to the users [[LICENSE:66-87]]().

**Legal Requirements for Contributions:**
*   **Copyright Headers**: Every new source file must include the "Copyright (c) 2025 SandAI" notice [[.github/.codestyle/copyright.hook:12-24]]().
*   **Redistribution**: Any redistribution of the work or derivative works must include a copy of the license and retain all original copyright and patent notices [[LICENSE:89-104]]().
*   **Modifications**: Modified files must carry prominent notices stating that the files were changed [[LICENSE:97-98]]().

For a full breakdown of the license terms and the contribution lifecycle, see **[License and Legal](#8.2)**.

**Sources:**
- [LICENSE:1-131]()
- [.github/.codestyle/copyright.hook:12-24]()

---

### Code-to-Logic Association

The following diagram bridges the natural language requirements (Legal/Style) to the code entities that implement them.

**Legal and Style Implementation**
```mermaid
graph LR
    subgraph "Legal Requirement"
        APACHE["Apache 2.0"]
        COPYRIGHT_STMT["Copyright (c) 2025 SandAI"]
    end

    subgraph "Implementation Entity"
        LICENSE_FILE["LICENSE"]
        HOOK_SCRIPT["copyright.hook"]
        GEN_FUNC["_generate_copyright()"]
        CHECK_FUNC["_check_copyright()"]
    end

    subgraph "Language Rules"
        PY_STYLE["4-space / Black"]
        CPP_STYLE["2-space / No Tabs"]
    end

    APACHE --- LICENSE_FILE
    COPYRIGHT_STMT --- GEN_FUNC
    HOOK_SCRIPT --- GEN_FUNC
    HOOK_SCRIPT --- CHECK_FUNC
    
    PY_STYLE --- PC_YAML[".pre-commit-config.yaml"]
    CPP_STYLE --- PC_YAML
```
**Sources:**
- [LICENSE:1-5]()
- [.github/.codestyle/copyright.hook:26-39]()
- [.github/.codestyle/copyright.hook:57-69]()
- [.pre-commit-config.yaml:29-36]()

---

