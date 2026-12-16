<!-- source: DeepWiki mcp.deepwiki.com · repo hugsy/gef · page 9 Documentation System · fetched 2026-11-16 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/generate-docs.yml](.github/workflows/generate-docs.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [docs/screenshots.md](docs/screenshots.md)
- [docs/testing.md](docs/testing.md)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This document explains how GEF's documentation is structured, generated, and deployed. It covers the MkDocs-based documentation framework, automated generation workflows for API documentation, settings documentation, and coverage reports, and the GitHub Pages deployment process. 

For information about testing GEF, see [Testing Infrastructure](#7). For details on the development workflow including pre-commit hooks and CI/CD, see [Development Workflow](#8).

---

## Documentation Architecture Overview

GEF's documentation system is built on MkDocs with the Material theme and uses automated generation scripts to keep documentation synchronized with code. The system consists of three main components: static documentation written in Markdown, dynamically generated documentation (API docs, settings, coverage), and a GitHub Actions-based deployment pipeline.

**Documentation System Architecture**

```mermaid
graph TB
    subgraph "Static Documentation"
        MKDOCS["mkdocs.yml<br/>Site Configuration"]
        MANUAL["Manual Documentation<br/>docs/*.md"]
        COMMANDS["Command Documentation<br/>docs/commands/*.md"]
        FUNCTIONS["Function Documentation<br/>docs/functions/*.md"]
    end
    
    subgraph "Generated Documentation"
        API_GEN["generate-api-docs.sh<br/>Uses lazydocs"]
        SETTINGS_GEN["generate-settings-docs.sh"]
        COVERAGE_GEN["generate-coverage-docs.sh<br/>pytest coverage HTML"]
        
        API_OUT["docs/api/gef.md"]
        SETTINGS_OUT["docs/settings.md"]
        COVERAGE_OUT["docs/coverage/"]
        
        API_GEN --> API_OUT
        SETTINGS_GEN --> SETTINGS_OUT
        COVERAGE_GEN --> COVERAGE_OUT
    end
    
    subgraph "Deployment Pipeline"
        WORKFLOW["generate-docs.yml<br/>GitHub Actions"]
        MKDOCS_BUILD["mkdocs gh-deploy"]
        GHPAGES["GitHub Pages<br/>hugsy.github.io/gef"]
        
        WORKFLOW --> API_GEN
        WORKFLOW --> SETTINGS_GEN
        WORKFLOW --> COVERAGE_GEN
        WORKFLOW --> MKDOCS_BUILD
        MKDOCS_BUILD --> GHPAGES
    end
    
    MKDOCS --> MKDOCS_BUILD
    MANUAL --> MKDOCS_BUILD
    COMMANDS --> MKDOCS_BUILD
    FUNCTIONS --> MKDOCS_BUILD
    API_OUT --> MKDOCS_BUILD
    SETTINGS_OUT --> MKDOCS_BUILD
    COVERAGE_OUT --> GHPAGES
    
    SOURCE["gef.py<br/>Source Code"] -.->|analyzed by| API_GEN
    SOURCE -.->|analyzed by| SETTINGS_GEN
    TESTS["pytest tests"] -.->|generates| COVERAGE_GEN
```

Sources: [mkdocs.yml:1-84](), [.github/workflows/generate-docs.yml:1-37]()

---

## Documentation Structure

The documentation is organized into a hierarchical navigation structure defined in `mkdocs.yml`. The site uses the Material theme with instant navigation and tabbed navigation features enabled.

**Navigation Hierarchy**

| Section | Purpose | File Pattern |
|---------|---------|--------------|
| **Home** | Introduction and overview | `index.md` |
| **Showroom** | Visual demonstrations of features | `screenshots.md` |
| **Setup** | Installation, configuration, compatibility | `install.md`, `config.md`, `compat.md` |
| **FAQ** | Frequently asked questions | `faq.md` |
| **Hacking GEF** | Developer documentation | `testing.md`, `api.md`, `debugging.md` |
| **Commands** | Individual command documentation (50+ commands) | `commands/*.md` |
| **Functions** | GEF convenience functions | `functions/*.md` |
| **GEF-Extras** | External link to community extensions | External |
| **Deprecated** | Deprecated features | `deprecated.md` |

Sources: [mkdocs.yml:12-84]()

### Command Documentation Organization

The Commands section contains documentation for all 50+ GEF commands, organized alphabetically. Each command has its own Markdown file following a consistent structure.

**Command Documentation Files**

```mermaid
graph LR
    CMDS["Commands Section"]
    
    subgraph "Memory Analysis"
        HEXDUMP["hexdump.md"]
        DEREFERENCE["dereference.md"]
        VMMAP["vmmap.md"]
        SCAN["scan.md"]
        SEARCH["search-pattern.md"]
    end
    
    subgraph "Binary Analysis"
        CHECKSEC["checksec.md"]
        ELFINFO["elf-info.md"]
        GOT["got.md"]
        FUNCTIONS["functions.md"]
    end
    
    subgraph "Heap Analysis"
        HEAP["heap.md"]
        HEAPHELPER["heap-analysis-helper.md"]
    end
    
    subgraph "Security"
        CANARY["canary.md"]
        ASLR["aslr.md"]
        PIE["pie.md"]
    end
    
    subgraph "UI Customization"
        CONTEXT["context.md"]
        THEME["theme.md"]
        HIGHLIGHT["highlight.md"]
        PCUSTOM["pcustom.md"]
    end
    
    CMDS --> HEXDUMP
    CMDS --> DEREFERENCE
    CMDS --> VMMAP
    CMDS --> CHECKSEC
    CMDS --> HEAP
    CMDS --> CANARY
    CMDS --> CONTEXT
```

Sources: [mkdocs.yml:26-75]()

### Static vs. Generated Documentation

GEF documentation consists of both manually written and automatically generated content:

**Static Documentation** (manually maintained):
- User-facing guides (`install.md`, `config.md`, `faq.md`)
- Command reference pages (`commands/*.md`)
- Tutorial content (`testing.md`, `debugging.md`)
- Feature demonstrations (`screenshots.md`)

**Generated Documentation** (automatically created):
- API reference (`api/gef.md`) - extracted from Python docstrings
- Settings reference (`settings.md`) - enumerated from GEF configuration
- Coverage reports (`coverage/`) - generated from pytest runs

Sources: [.github/workflows/generate-docs.yml:26-31]()

---

## Documentation Generation System

### API Documentation Generation

The API documentation is generated using the `lazydocs` tool, which extracts docstrings from Python source code and converts them to Markdown.

**API Generation Process**

```mermaid
flowchart TD
    START["generate-api-docs.sh"]
    SOURCE["gef.py<br/>Source Code"]
    LAZYDOCS["lazydocs tool"]
    APIMD["docs/api/gef.md"]
    
    START --> SOURCE
    SOURCE --> LAZYDOCS
    LAZYDOCS --> APIMD
    
    DOCSTRINGS["Python Docstrings<br/>Classes, Functions, Methods"] -.->|extracted from| SOURCE
    SIGNATURES["Function Signatures<br/>Parameters, Return Types"] -.->|extracted from| SOURCE
```

The script is invoked during the documentation generation workflow:

```bash
bash scripts/generate-api-docs.sh
```

Sources: [.github/workflows/generate-docs.yml:29]()

### Settings Documentation Generation

Settings documentation is generated by enumerating all GEF configuration options and their metadata.

**Settings Generation Process**

```mermaid
flowchart TD
    START["generate-settings-docs.sh"]
    GDBINIT["~/.gdbinit<br/>source gef.py"]
    GEF_CONFIG["GEF Configuration System"]
    SETTINGSMD["docs/settings.md"]
    
    START --> GDBINIT
    GDBINIT --> GEF_CONFIG
    GEF_CONFIG --> SETTINGSMD
    
    CONFIG_KEYS["Configuration Keys"] -.->|enumerated| GEF_CONFIG
    DEFAULTS["Default Values"] -.->|extracted| GEF_CONFIG
    DESCRIPTIONS["Descriptions"] -.->|extracted| GEF_CONFIG
```

The script sources `gef.py` into a GDB session and queries the configuration system to generate comprehensive settings documentation.

Sources: [.github/workflows/generate-docs.yml:30]()

### Coverage Documentation Generation

Code coverage documentation is generated by running pytest with coverage enabled and producing HTML reports.

**Coverage Generation Workflow**

```mermaid
flowchart TD
    START["generate-coverage-docs.sh"]
    PYTEST["pytest<br/>--cov=. --cov-report=html"]
    TESTS["tests/*"]
    GEFPY["gef.py"]
    COVERAGE_HTML["docs/coverage/gef_py.html"]
    
    START --> PYTEST
    TESTS --> PYTEST
    PYTEST --> GEFPY
    PYTEST --> COVERAGE_HTML
    
    LINE_COV["Line Coverage<br/>pc_cov percentage"] -.->|calculated| COVERAGE_HTML
    BRANCH_COV["Branch Coverage"] -.->|calculated| COVERAGE_HTML
    UNCOVERED["Uncovered Lines"] -.->|highlighted| COVERAGE_HTML
```

The coverage generation script is also used by the CI pipeline to compare coverage between the main branch and pull requests.

Sources: [.github/workflows/generate-docs.yml:31](), [.github/workflows/coverage.yml:39]()

---

## GitHub Actions Workflow Integration

### Documentation Deployment Workflow

The `generate-docs.yml` workflow automatically rebuilds and deploys documentation when changes are pushed to the main branch.

**Deployment Workflow Steps**

| Step | Action | Command/Tool |
|------|--------|-------------|
| 1. Checkout | Clone repository | `actions/checkout@v3` |
| 2. Install Prerequisites | Install GDB, Python packages | `apt install`, `pip install` |
| 3. Configure GDB | Create `.gdbinit` to source `gef.py` | `echo "source $(pwd)/gef.py" > ~/.gdbinit` |
| 4. Generate API Docs | Extract docstrings | `bash scripts/generate-api-docs.sh` |
| 5. Generate Settings Docs | Enumerate configurations | `bash scripts/generate-settings-docs.sh` |
| 6. Generate Coverage Docs | Run pytest with coverage | `bash scripts/generate-coverage-docs.sh` |
| 7. Build & Deploy | Build site and push to `gh-pages` | `mkdocs gh-deploy --force` |

Sources: [.github/workflows/generate-docs.yml:15-36]()

**Trigger Conditions**

The workflow runs on:
- Push events to the `main` branch
- Manual workflow dispatch via GitHub UI

```yaml
on:
  workflow_dispatch:
  push:
    branches:
      - main
```

Sources: [.github/workflows/generate-docs.yml:3-9]()

### Coverage Reporting Workflow

The `coverage.yml` workflow runs on pull requests and posts coverage comparison comments.

**Coverage Workflow Process**

```mermaid
flowchart TD
    PR["Pull Request<br/>opened or synchronize"]
    CHECKOUT["Checkout PR Code"]
    SETUP["Install Dependencies<br/>gdb-multiarch, pytest"]
    
    FETCH_CURRENT["Fetch Current Coverage<br/>from hugsy.github.io/gef"]
    RUN_COVERAGE["Run pytest with Coverage<br/>generate-coverage-docs.sh"]
    CALCULATE["Calculate Coverage Diff<br/>new_score - current_score"]
    
    POST["Post PR Comment<br/>actions/github-script@v7"]
    
    PR --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> FETCH_CURRENT
    SETUP --> RUN_COVERAGE
    FETCH_CURRENT --> CALCULATE
    RUN_COVERAGE --> CALCULATE
    CALCULATE --> POST
    
    COMMENT["Coverage Update Comment<br/>Old Score | New Score | Diff"] -.->|created| POST
```

**Coverage Comment Format**

The workflow extracts coverage percentages and posts a formatted comment:

```markdown
## 🤖 Coverage update for {commit_sha} {status_emoji}

|        | Old | New |
|--------|-----|-----|
| Commit | {base_sha} | {head_sha} |
| Score  | {old_score}% | {new_score}% ({diff}) |
```

Sources: [.github/workflows/coverage.yml:38-44](), [.github/workflows/coverage.yml:53-59]()

### Documentation Validation

The `validate.yml` workflow checks documentation quality on pull requests.

**Validation Checks**

| Check Type | Tool | Purpose |
|------------|------|---------|
| **Link Validation** | `lychee-action@v2.0.2` | Verify all URLs in documentation are accessible |
| **Pre-commit Hooks** | `pre-commit/action@v3.0.1` | Ensure code formatting consistency |

The link checker specifically targets Markdown files:

```yaml
args: --exclude-mail --accept=401 --no-progress 'docs/**/*.md'
```

Sources: [.github/workflows/validate.yml:19-33]()

---

## MkDocs Configuration

### Theme and Features

GEF uses the Material theme for MkDocs with specific features enabled to improve user experience:

**Theme Configuration**

```yaml
theme:
  name: material
  font:
    text: Roboto
    code: Roboto Mono
  features:
    - navigation.instant  # Single-page application behavior
    - navigation.tabs     # Top-level sections as tabs
```

**Enabled Features:**
- **navigation.instant**: Provides instant loading without full page reloads
- **navigation.tabs**: Displays top-level navigation items as horizontal tabs

Sources: [mkdocs.yml:2-9]()

### Site Configuration

The site is configured with a clear name and comprehensive navigation:

```yaml
site_name: GEF - GDB Enhanced Features documentation
```

The navigation structure is explicitly defined rather than auto-generated, ensuring a logical organization that guides users from installation through command reference to advanced topics.

Sources: [mkdocs.yml:1](), [mkdocs.yml:12-84]()

---

## Documentation Maintenance Workflow

### For Contributors

When contributing to GEF, documentation updates follow this workflow:

**Documentation Update Process**

```mermaid
flowchart LR
    CODE["Code Changes<br/>gef.py"]
    DOCSTRINGS["Update Docstrings<br/>if API changes"]
    MANUAL["Update Manual Docs<br/>if commands change"]
    PR["Submit Pull Request"]
    
    VALIDATE["validate.yml<br/>Link checking"]
    COVERAGE["coverage.yml<br/>Coverage comparison"]
    
    MERGE["Merge to main"]
    AUTO_DEPLOY["generate-docs.yml<br/>Auto-regenerate & deploy"]
    GHPAGES["GitHub Pages<br/>Updated"]
    
    CODE --> DOCSTRINGS
    CODE --> MANUAL
    DOCSTRINGS --> PR
    MANUAL --> PR
    
    PR --> VALIDATE
    PR --> COVERAGE
    
    PR --> MERGE
    MERGE --> AUTO_DEPLOY
    AUTO_DEPLOY --> GHPAGES
```

**Key Points:**
1. API changes require docstring updates (extracted by `lazydocs`)
2. Command changes require manual documentation updates in `docs/commands/`
3. Pull requests are validated for broken links
4. Coverage reports are automatically posted to PRs
5. Documentation is automatically regenerated and deployed on merge to main

Sources: [.github/workflows/generate-docs.yml:7-9](), [.github/workflows/validate.yml:3-6]()

### Local Documentation Testing

Developers can build and preview documentation locally using MkDocs:

```bash
# Install documentation dependencies
python3 -m pip install --requirement docs/requirements.txt

# Build and serve locally
mkdocs serve
```

This starts a local server (typically at `http://127.0.0.1:8000/`) with live reloading for documentation changes.

Sources: [.github/workflows/generate-docs.yml:24]()

---

## Documentation Dependencies

### Required Packages

Documentation generation requires several Python packages defined in `docs/requirements.txt`:

**Package Categories:**

| Package | Purpose |
|---------|---------|
| `mkdocs` | Static site generator |
| `mkdocs-material` | Material theme for MkDocs |
| `lazydocs` | API documentation extraction |
| `pytest` | Test execution for coverage |
| `pytest-cov` | Coverage report generation |

Sources: [.github/workflows/generate-docs.yml:24-25]()

### System Dependencies

The documentation generation workflow requires:

**System-Level Dependencies:**

```bash
gdb-multiarch     # Multi-architecture GDB support
python3           # Python runtime
python3-dev       # Python development headers
git               # Version control
cmake             # Build tool for some dependencies
gcc g++           # Compilers
pkg-config        # Package configuration
libglib2.0-dev    # GLib development files
gdbserver         # Remote debugging server
qemu-user         # QEMU user-mode emulation
```

These dependencies ensure that documentation can be generated in a CI environment that matches the GEF runtime environment.

Sources: [.github/workflows/generate-docs.yml:20-22]()

---

## External Documentation Links

The MkDocs configuration includes links to external resources that are part of the broader GEF ecosystem:

**External Links in Navigation:**

| Link | Target | Purpose |
|------|--------|---------|
| `GEF-Extras` | `https://hugsy.github.io/gef-extras/` | Community extension repository documentation |
| `Coverage` | `https://hugsy.github.io/gef/coverage/` | Live code coverage reports |

These external links are integrated into the navigation hierarchy but point to separately maintained resources.

Sources: [mkdocs.yml:25](), [mkdocs.yml:82]()

---

