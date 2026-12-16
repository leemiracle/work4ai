<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-mcp · page 9 Reference · fetched 2026-11-25 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This section provides reference information about the logfire-mcp project, including project metadata, configuration files, licensing, and repository structure. This serves as a quick lookup guide for understanding the project's technical specifications and organizational details.

For detailed information about the repository file layout, see [Project Structure](#9.1). For licensing terms and contribution guidelines, see [License and Contributing](#9.2).

## Project Metadata

The logfire-mcp package is configured through [pyproject.toml:1-81](), which defines all project metadata, dependencies, and tooling configuration following PEP 621 standards.

### Package Information

| Property | Value |
|----------|-------|
| Package Name | `logfire-mcp` |
| Python Version | `>=3.11` |
| License | MIT |
| Development Status | Beta (4) |
| Entry Point | `logfire_mcp.__main__:main` |

**Sources:** [pyproject.toml:13-36]()

### Authors and Maintainers

| Name | Email | Role |
|------|-------|------|
| Marcelo Trylesinski | marcelotryle@gmail.com | Author |
| Samuel Colvin | samuel@pydantic.dev | Author |

**Sources:** [pyproject.toml:17-20]()

### Project URLs

| Link Type | URL |
|-----------|-----|
| Homepage | https://github.com/pydantic/logfire-mcp |
| Repository | https://github.com/pydantic/logfire-mcp |
| Issues | https://github.com/pydantic/logfire-mcp/issues |

**Sources:** [pyproject.toml:38-41]()

## Configuration Files Architecture

The following diagram shows how the major configuration files relate to each other and what systems they configure:

```mermaid
graph TB
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml"]
        HATCH["hatchling<br/>(build backend)"]
        UVDYN["uv-dynamic-versioning"]
        GIT["Git VCS"]
    end
    
    subgraph "Code Quality"
        PRECOMMIT[".pre-commit-config.yaml"]
        RUFF["ruff<br/>(linter & formatter)"]
        PYRIGHT["pyright<br/>(type checker)"]
        PRECOMMIT_HOOKS["pre-commit hooks"]
    end
    
    subgraph "Runtime Configuration"
        SCRIPTS["project.scripts<br/>logfire-mcp"]
        DEPS["dependencies"]
        DEVDEPS["dev dependencies"]
    end
    
    subgraph "Tool Configuration"
        RUFF_CONFIG["tool.ruff"]
        INLINE_SNAP["tool.inline-snapshot"]
        HATCH_VERSION["tool.hatch.version"]
    end
    
    PYPROJECT -->|"requires"| HATCH
    PYPROJECT -->|"requires"| UVDYN
    UVDYN -->|"reads from"| GIT
    
    PYPROJECT -->|"defines"| SCRIPTS
    PYPROJECT -->|"declares"| DEPS
    PYPROJECT -->|"declares"| DEVDEPS
    
    PYPROJECT -->|"configures"| RUFF_CONFIG
    PYPROJECT -->|"configures"| INLINE_SNAP
    PYPROJECT -->|"configures"| HATCH_VERSION
    
    PRECOMMIT -->|"runs"| RUFF
    PRECOMMIT -->|"runs"| PYRIGHT
    PRECOMMIT -->|"executes"| PRECOMMIT_HOOKS
    
    RUFF_CONFIG -->|"configures"| RUFF
```

**Sources:** [pyproject.toml:1-81](), [.pre-commit-config.yaml:1-53]()

## Build System Configuration

The project uses a modern build system combining `hatchling` as the build backend with `uv-dynamic-versioning` for automatic version management.

```mermaid
graph LR
    subgraph "Version Source"
        GIT_TAGS["Git Tags"]
        GIT_COMMITS["Git Commits"]
    end
    
    subgraph "Version Generation"
        UVDYN_VCS["uv-dynamic-versioning<br/>vcs='git'"]
        UVDYN_STYLE["style='pep440'"]
        UVDYN_BUMP["bump=true"]
    end
    
    subgraph "Build Backend"
        HATCH_VERSION["hatch.version<br/>source='uv-dynamic-versioning'"]
        HATCH_BUILD["hatchling.build"]
    end
    
    subgraph "Outputs"
        WHEEL["wheel (.whl)"]
        SDIST["source distribution (.tar.gz)"]
    end
    
    GIT_TAGS -->|"provides"| UVDYN_VCS
    GIT_COMMITS -->|"provides"| UVDYN_VCS
    
    UVDYN_VCS -->|"generates"| UVDYN_STYLE
    UVDYN_STYLE -->|"with"| UVDYN_BUMP
    UVDYN_BUMP -->|"feeds"| HATCH_VERSION
    
    HATCH_VERSION -->|"used by"| HATCH_BUILD
    HATCH_BUILD -->|"produces"| WHEEL
    HATCH_BUILD -->|"produces"| SDIST
```

**Configuration Details:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `build-system.requires` | `["hatchling", "uv-dynamic-versioning"]` | Build dependencies |
| `build-system.build-backend` | `"hatchling.build"` | Build backend implementation |
| `tool.uv-dynamic-versioning.vcs` | `"git"` | Version control system |
| `tool.uv-dynamic-versioning.style` | `"pep440"` | Version format standard |
| `tool.uv-dynamic-versioning.bump` | `true` | Automatic version bumping |

**Sources:** [pyproject.toml:1-11]()

## Dependencies Reference

### Runtime Dependencies

The following table documents all runtime dependencies and their minimum versions:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `logfire` | `>=3.7.1` | Pydantic Logfire SDK for API interactions |
| `mcp[cli]` | `>=1.10.0` | Model Context Protocol implementation with CLI support |
| `python-dotenv` | `>=1.1.1` | Environment variable loading from `.env` files |

**Sources:** [pyproject.toml:33]()

### Development Dependencies

Development dependencies are organized under `[dependency-groups]`:

| Package | Purpose |
|---------|---------|
| `devtools>=0.12.2` | Development utilities and debugging |
| `inline-snapshot[black]>=0.24.0` | Snapshot testing with formatting |
| `jinja2>=3.1.6` | Template engine for README generation |
| `pyright>=1.1.403` | Static type checker |
| `pytest-recording>=0.13.4` | VCR cassette recording for HTTP tests |
| `ruff` | Fast Python linter and formatter |

**Sources:** [pyproject.toml:43-51]()

## Tool Configuration Reference

### Ruff Configuration

Ruff is configured for both linting and formatting:

**Linting Configuration:**

| Rule Set | Description |
|----------|-------------|
| `Q` | Quotes |
| `RUF100` | Unused noqa directives |
| `RUF018` | Assignment in assert |
| `C90` | McCabe complexity |
| `UP` | pyupgrade |
| `I` | isort imports |
| `TID251` | Banned imports |

**Ignored Rules:**
- `UP031` - Printf string formatting (preserved for compatibility)

**Formatting Configuration:**

| Setting | Value |
|---------|-------|
| `line-length` | 120 |
| `quote-style` | `'single'` |
| `docstring-code-format` | `false` |
| `flake8-quotes.inline-quotes` | `'single'` |
| `flake8-quotes.multiline-quotes` | `'double'` |
| `isort.combine-as-imports` | `true` |

**Sources:** [pyproject.toml:53-73]()

### Inline Snapshot Configuration

```mermaid
graph LR
    INLINE["tool.inline-snapshot"]
    FORMAT_CMD["format-command"]
    SHORTCUTS["shortcuts"]
    
    RUFF_FORMAT["ruff format --stdin-filename"]
    SNAP_FIX["snap-fix=['create','fix']"]
    SNAP["snap=['create']"]
    
    INLINE -->|"defines"| FORMAT_CMD
    INLINE -->|"defines"| SHORTCUTS
    
    FORMAT_CMD -->|"executes"| RUFF_FORMAT
    SHORTCUTS -->|"defines"| SNAP_FIX
    SHORTCUTS -->|"defines"| SNAP
```

**Sources:** [pyproject.toml:75-80]()

## Pre-commit Hook Configuration

The `.pre-commit-config.yaml` file configures automated checks that run before commits:

### Standard Hooks

| Hook ID | Purpose |
|---------|---------|
| `no-commit-to-branch` | Prevent direct commits to `main` |
| `check-yaml` | Validate YAML syntax |
| `check-toml` | Validate TOML syntax |
| `end-of-file-fixer` | Ensure files end with newline |
| `trailing-whitespace` | Remove trailing whitespace |

**Sources:** [.pre-commit-config.yaml:2-9]()

### Text Processing Hooks

| Hook ID | Purpose | Exclusions |
|---------|---------|------------|
| `fix-smartquotes` | Convert smart quotes to straight quotes | `cassettes/` |
| `fix-spaces` | Fix non-breaking spaces | `cassettes/` |
| `fix-ligatures` | Fix typographic ligatures | `cassettes/` |

**Sources:** [.pre-commit-config.yaml:11-19]()

### Local Hooks

Local hooks execute Makefile targets:

| Hook | Entry Point | Arguments |
|------|-------------|-----------|
| `format` | `make` | `[format]` |
| `lint` | `make` | `[lint]` |
| `typecheck` | `make` | `[typecheck]` |

All local hooks run on Python files and execute without passing individual filenames.

**Sources:** [.pre-commit-config.yaml:30-52]()

## Python Version Support

The project supports Python 3.11 and later:

```mermaid
graph LR
    REQUIRES["requires-python='>=3.11'"]
    
    PY311["Python 3.11"]
    PY312["Python 3.12"]
    PY313["Python 3.13"]
    
    CLASSIFIER311["Programming Language :: Python :: 3.11"]
    CLASSIFIER312["Programming Language :: Python :: 3.12"]
    CLASSIFIER313["Programming Language :: Python :: 3.13"]
    
    REQUIRES -->|"supports"| PY311
    REQUIRES -->|"supports"| PY312
    REQUIRES -->|"supports"| PY313
    
    PY311 -->|"declared in"| CLASSIFIER311
    PY312 -->|"declared in"| CLASSIFIER312
    PY313 -->|"declared in"| CLASSIFIER313
```

**Sources:** [pyproject.toml:22](), [pyproject.toml:25-31]()

## PyPI Classifiers

The package declares the following PyPI classifiers:

| Classifier | Value |
|------------|-------|
| Development Status | `4 - Beta` |
| Intended Audience | `Developers` |
| Programming Language | `Python :: 3` |
| Python 3.11 | `Programming Language :: Python :: 3.11` |
| Python 3.12 | `Programming Language :: Python :: 3.12` |
| Python 3.13 | `Programming Language :: Python :: 3.13` |

**Sources:** [pyproject.toml:25-32]()

## Command Line Entry Point

The package registers a console script entry point:

```mermaid
graph LR
    SCRIPTS["project.scripts"]
    ENTRYPOINT["logfire-mcp"]
    MODULE["logfire_mcp.__main__"]
    FUNCTION["main()"]
    
    SCRIPTS -->|"defines"| ENTRYPOINT
    ENTRYPOINT -->|"points to"| MODULE
    MODULE -->|"calls"| FUNCTION
```

**Invocation Methods:**

| Method | Command |
|--------|---------|
| Installed package | `logfire-mcp` |
| Via pip/uvx | `uvx logfire-mcp` |
| Direct module | `python -m logfire_mcp` |

**Sources:** [pyproject.toml:35-36]()

## License Information

The project is licensed under the MIT License with copyright held by Pydantic Services Inc. (2025-present).

**Key License Terms:**
- Free to use, modify, and distribute
- Commercial use permitted
- Requires copyright notice and license text in distributions
- Provided "AS IS" without warranty

For complete license text, see [LICENSE:1-22]().

**Sources:** [pyproject.toml:23-24](), [LICENSE:1-22]()

---

