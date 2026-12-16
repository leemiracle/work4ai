<!-- source: DeepWiki mcp.deepwiki.com · repo ysharma3501/LuxTTS · page 8 Reference · fetched 2026-11-12 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- pyproject.toml

</details>



This section provides reference documentation for project configuration, licensing, and development environment setup. It covers the project metadata defined in `pyproject.toml`, licensing terms under Apache 2.0, and development best practices including version control exclusions.

For information about installation and runtime dependencies, see [Installation](#2.1). For training configuration and parameters, see [Training Configuration](#5.1).

---

## Project Configuration

The project configuration is defined in [pyproject.toml:1-22](), which specifies package metadata, dependencies, build system, and code quality tooling.

### Package Metadata

The project is distributed as `Zipvoice` (note: despite the repository name being LuxTTS, the PyPI package name is `Zipvoice`):

| Field | Value | Description |
|-------|-------|-------------|
| **name** | `"Zipvoice"` | Package name on PyPI |
| **version** | `"0.0.11"` | Current release version |
| **description** | Linacodec audio tokenizer description | Package description (note: appears to be outdated) |
| **requires-python** | `">=3.10"` | Minimum Python version required |
| **readme** | `"README.md"` | Long description source |

**Note**: The description field mentions "Linacodec" which appears to be legacy text. The actual package implements the ZipVoice TTS system.

### Dependency Structure

```mermaid
graph TB
    PKG["Zipvoice Package<br/>(pyproject.toml)"]
    
    subgraph "Core Dependencies"
        HF["huggingface_hub<br/>(required)"]
    end
    
    subgraph "Optional Dependencies [train]"
        EINOPS["einops<br/>(tensor operations)"]
    end
    
    subgraph "Runtime Dependencies (implicit)"
        TORCH["PyTorch<br/>(deep learning)"]
        LHOTSE["lhotse<br/>(data management)"]
        ICEFALL["icefall<br/>(training utilities)"]
        VOCOS["vocos<br/>(vocoder)"]
    end
    
    PKG --> HF
    PKG -.optional.-> EINOPS
    PKG -.implicit.-> TORCH
    PKG -.implicit.-> LHOTSE
    PKG -.implicit.-> ICEFALL
    PKG -.implicit.-> VOCOS
```

**Sources**: [pyproject.toml:1-14]()

#### Core Dependencies

Defined in [pyproject.toml:7-9]():

- **`huggingface_hub`**: Required for model downloading and HuggingFace Hub integration. Used by `LuxTTS` class in [zipvoice/luxvoice.py]() to fetch pretrained models.

#### Optional Dependencies

Defined in [pyproject.toml:11-14]():

- **`[train]` extra**: Installs `einops` for tensor manipulation operations. Required when running training scripts like [zipvoice/bin/train_zipvoice.py]().

Install with: `pip install Zipvoice[train]`

#### Implicit Dependencies

The package has additional dependencies that are not declared in `pyproject.toml` but are required at runtime. These should be installed separately:

- **PyTorch**: Core deep learning framework
- **lhotse**: Speech data management library
- **icefall**: Training utilities (optimizer, learning rate scheduling)
- **vocos**: Neural vocoder implementation
- Additional dependencies listed in repository's `requirements.txt`

**Note**: For a complete dependency installation, users should refer to the repository's installation instructions rather than relying solely on PyPI metadata.

### Build System

Defined in [pyproject.toml:16-18]():

| Component | Value | Purpose |
|-----------|-------|---------|
| **requires** | `uv_build>=0.9.6,<0.10.0` | Build backend requirement |
| **build-backend** | `uv_build` | Uses `uv` build system |

The project uses the modern `uv` build backend, which provides faster package building and installation compared to traditional setuptools.

### Code Quality Configuration

Defined in [pyproject.toml:20-21]():

```toml
[tool.ruff]
line-length = 120
```

The project uses **Ruff** for code linting and formatting with a maximum line length of 120 characters. Ruff is a fast Python linter written in Rust.

**Sources**: [pyproject.toml:1-22]()

---

## License

The project is licensed under the **Apache License 2.0**, a permissive open-source license that allows for both commercial and non-commercial use with certain conditions.

### License Overview

```mermaid
graph TB
    WORK["Licensed Work<br/>(LuxTTS/ZipVoice)"]
    
    subgraph "Granted Rights"
        COPY["Reproduce"]
        MODIFY["Prepare Derivative Works"]
        DISPLAY["Publicly Display"]
        PERFORM["Publicly Perform"]
        SUBLICENSE["Sublicense"]
        DIST["Distribute"]
    end
    
    subgraph "Conditions"
        LICENSE_COPY["Include License Copy"]
        NOTICES["Retain Copyright Notices"]
        STATE_CHANGES["State Modifications"]
        PATENT_GRANT["Patent License Grant"]
    end
    
    subgraph "Limitations"
        NO_WARRANTY["No Warranty"]
        NO_LIABILITY["Limited Liability"]
        NO_TRADEMARK["No Trademark Rights"]
    end
    
    WORK --> COPY
    WORK --> MODIFY
    WORK --> DISPLAY
    WORK --> PERFORM
    WORK --> SUBLICENSE
    WORK --> DIST
    
    COPY --> LICENSE_COPY
    MODIFY --> LICENSE_COPY
    DIST --> LICENSE_COPY
    
    COPY --> NOTICES
    MODIFY --> NOTICES
    DIST --> NOTICES
    
    MODIFY --> STATE_CHANGES
    
    WORK -.includes.-> PATENT_GRANT
    
    WORK --> NO_WARRANTY
    WORK --> NO_LIABILITY
    WORK --> NO_TRADEMARK
```

### Key License Terms

The Apache License 2.0 provides the following permissions and conditions:

#### Granted Permissions

Defined in [LICENSE:66-71]():

| Permission | Description |
|------------|-------------|
| **Reproduce** | Make copies of the work |
| **Derivative Works** | Create modified versions |
| **Public Display/Performance** | Show or run publicly |
| **Sublicense** | Grant licenses to others |
| **Distribute** | Share in source or object form |

#### Requirements for Distribution

Defined in [LICENSE:89-128]():

1. **Include License Copy**: Must provide a copy of the Apache License 2.0 to recipients
2. **Retain Notices**: Preserve copyright, patent, trademark, and attribution notices from the source
3. **State Modifications**: Mark any modified files with prominent change notices
4. **Include NOTICE File**: If present, distribute the NOTICE file with attribution information

#### Patent License Grant

Defined in [LICENSE:73-87]():

Contributors grant a perpetual, royalty-free patent license for patent claims covered by their contributions. This license terminates if you file patent litigation against the work.

#### Warranty Disclaimer

Defined in [LICENSE:143-151]():

The software is provided **"AS IS"** without warranties of any kind, including:
- No warranty of title
- No warranty of non-infringement
- No warranty of merchantability
- No warranty of fitness for particular purpose

#### Liability Limitation

Defined in [LICENSE:153-163]():

Contributors are not liable for damages arising from use of the work, including:
- Direct, indirect, special, or incidental damages
- Loss of goodwill, work stoppage, or computer failure
- Any commercial damages or losses

#### Trademarks

Defined in [LICENSE:138-141]():

The license does **not** grant permission to use trade names, trademarks, service marks, or product names of the licensor, except for reasonable attribution.

### Applying the License

To apply the Apache License 2.0 to derivative works, include this notice in your source files:

```
Copyright [year] [copyright holder]

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

**Sources**: [LICENSE:1-202]()

---

## Development Setup

The development environment configuration is primarily defined by `.gitignore`, which specifies files and directories to exclude from version control.

### Git Ignore Categories

```mermaid
graph TB
    GITIGNORE[".gitignore<br/>Version Control Exclusions"]
    
    subgraph "Build Artifacts"
        PYCACHE["__pycache__/<br/>*.pyc, *.pyo"]
        DIST["dist/, build/<br/>*.egg-info/"]
        COMPILED["*.so<br/>(C extensions)"]
    end
    
    subgraph "Development Environments"
        VENV["venv/, .venv/<br/>env/, ENV/"]
        IDE_VSC[".vscode/"]
        IDE_PYCHARM[".idea/"]
        IDE_CURSOR[".cursorignore"]
    end
    
    subgraph "Testing & Quality"
        PYTEST[".pytest_cache/<br/>.coverage"]
        RUFF[".ruff_cache/"]
        MYPY[".mypy_cache/"]
    end
    
    subgraph "Data & Results"
        RESULTS["results/<br/>(training outputs)"]
        LOGS["*.log"]
        JUPYTER[".ipynb_checkpoints"]
    end
    
    subgraph "Package Managers"
        UV_LOCK["uv.lock<br/>.pdm.toml"]
        POETRY["poetry.lock"]
        PIPENV["Pipfile.lock"]
    end
    
    GITIGNORE --> PYCACHE
    GITIGNORE --> DIST
    GITIGNORE --> COMPILED
    
    GITIGNORE --> VENV
    GITIGNORE --> IDE_VSC
    GITIGNORE --> IDE_PYCHARM
    GITIGNORE --> IDE_CURSOR
    
    GITIGNORE --> PYTEST
    GITIGNORE --> RUFF
    GITIGNORE --> MYPY
    
    GITIGNORE --> RESULTS
    GITIGNORE --> LOGS
    GITIGNORE --> JUPYTER
    
    GITIGNORE --> UV_LOCK
    GITIGNORE --> POETRY
    GITIGNORE --> PIPENV
```

### Excluded File Categories

The `.gitignore` file organizes exclusions into logical categories:

#### Python Build Artifacts

Defined in [.gitignore:1-28]():

| Pattern | Purpose |
|---------|---------|
| `__pycache__/` | Compiled Python bytecode cache |
| `*.py[cod]` | Compiled Python files (.pyc, .pyo, .pyd) |
| `*.so` | Compiled C extension modules |
| `*.egg-info/`, `*.egg` | Package distribution metadata |
| `dist/`, `build/` | Package build outputs |
| `results/` | Training output directory |

**Note**: The `results/` directory (line 28) is specifically excluded to prevent large training checkpoints and logs from being committed.

#### Virtual Environments

Defined in [.gitignore:131-138]():

```
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/
```

All common Python virtual environment directory names are excluded. This prevents environment-specific packages from being committed.

#### IDE Configurations

Defined in [.gitignore:164-195]():

| IDE | Excluded Patterns |
|-----|-------------------|
| **PyCharm** | `.idea/` (commented by default) |
| **VS Code** | `.vscode/` (commented by default) |
| **Cursor** | `.cursorignore`, `.cursorindexingignore` |

**Note**: PyCharm and VS Code patterns are commented out by default, allowing developers to choose whether to commit IDE configurations for team consistency.

#### Testing and Code Quality

Defined in [.gitignore:40-53]() and [.gitignore:150-162]():

| Tool | Excluded Patterns | Purpose |
|------|-------------------|---------|
| **pytest** | `.pytest_cache/`, `.coverage` | Test execution cache and coverage reports |
| **Ruff** | `.ruff_cache/` | Linter cache files |
| **mypy** | `.mypy_cache/` | Type checking cache |
| **pytype** | `.pytype/` | Static type analysis cache |

#### Package Manager Lock Files

Defined in [.gitignore:91-119]():

The `.gitignore` includes comments about lock file policies:

| Manager | Lock File | Policy |
|---------|-----------|--------|
| **pipenv** | `Pipfile.lock` | Commented (not excluded by default) |
| **poetry** | `poetry.lock` | Commented (not excluded by default) |
| **pdm** | `pdm.lock` | Commented (not excluded by default) |
| **uv** | `uv.lock` | Commented (not excluded by default) |

**Recommendation**: Lock files should generally be committed for reproducibility, especially for applications. They are commented in `.gitignore` to allow this practice.

#### Jupyter Notebook Checkpoints

Defined in [.gitignore:79-80]():

```
.ipynb_checkpoints
```

Excludes Jupyter notebook automatic checkpoint files, which contain temporary state.

### Development Best Practices

Based on the `.gitignore` configuration:

1. **Use Virtual Environments**: Always develop within a virtual environment (`venv/`, `.venv/`, etc.) to isolate dependencies.

2. **Exclude Large Files**: The `results/` directory is ignored because training outputs (checkpoints, logs) can be several GB. Use external storage or model hubs for these artifacts.

3. **Cache Directories**: Development tools generate cache directories (`.ruff_cache/`, `.mypy_cache/`, `.pytest_cache/`). These are excluded as they can be regenerated.

4. **Lock Files**: Despite being commented in `.gitignore`, consider committing lock files (`uv.lock`, `poetry.lock`) for reproducible builds.

5. **IDE Configurations**: Decide as a team whether to commit IDE settings. The default excludes them, favoring individual developer preferences.

### Environment Variable Files

Defined in [.gitignore:131-132]():

```
.env
.venv
```

The `.env` pattern excludes environment variable files that may contain:
- API keys (e.g., HuggingFace tokens)
- Local file paths
- Sensitive configuration

**Security Note**: Never commit files containing API keys or credentials to version control.

**Sources**: [.gitignore:1-195]()

---

## File Organization Summary

The following table summarizes the reference documentation files and their purposes:

| File | Lines | Purpose | Key Information |
|------|-------|---------|-----------------|
| [pyproject.toml]() | 22 | Project metadata and configuration | Package name (`Zipvoice`), version (`0.0.11`), Python >=3.10, `uv` build system, Ruff line length (120) |
| [LICENSE]() | 202 | Legal terms and conditions | Apache License 2.0, grants broad permissions with attribution requirements |
| [.gitignore]() | 195 | Version control exclusions | Excludes build artifacts, virtual environments, IDE configs, caches, and `results/` directory |

### Configuration File Relationships

```mermaid
graph LR
    DEV["Developer"]
    
    subgraph "Project Configuration"
        PYPROJ["pyproject.toml<br/>Package Metadata"]
        LICENSE_FILE["LICENSE<br/>Apache 2.0"]
        GITIGNORE[".gitignore<br/>VC Exclusions"]
    end
    
    subgraph "Generated Artifacts"
        DIST_PKG["dist/Zipvoice-*.whl<br/>(ignored)"]
        VENV["venv/<br/>(ignored)"]
        CACHE[".ruff_cache/<br/>(ignored)"]
        RESULTS["results/<br/>(ignored)"]
    end
    
    subgraph "Source Control"
        GIT["Git Repository"]
    end
    
    DEV -->|"pip install"| PYPROJ
    PYPROJ -->|"builds to"| DIST_PKG
    PYPROJ -->|"specifies"| LICENSE_FILE
    
    GITIGNORE -->|"excludes"| DIST_PKG
    GITIGNORE -->|"excludes"| VENV
    GITIGNORE -->|"excludes"| CACHE
    GITIGNORE -->|"excludes"| RESULTS
    
    PYPROJ --> GIT
    LICENSE_FILE --> GIT
    GITIGNORE --> GIT
```

**Sources**: [pyproject.toml:1-22](), [LICENSE:1-202](), [.gitignore:1-195]()

---

