<!-- source: DeepWiki mcp.deepwiki.com · repo UFund-Me/Qbot · page 6 Developer Guide · fetched 2026-11-12 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/workflows/ci-release.yml](.github/workflows/ci-release.yml)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [.github/workflows/pylint.yml](.github/workflows/pylint.yml)
- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.github/workflows/qbot-release.yml](.github/workflows/qbot-release.yml)
- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [env_setup.sh](env_setup.sh)
- [monitoring.py](monitoring.py)
- [pyfunds/fund-strategies/README.md](pyfunds/fund-strategies/README.md)
- [scripts/qbot_release.sh](scripts/qbot_release.sh)
- [utils/common/BaseService.py](utils/common/BaseService.py)

</details>



This page is the entry point for contributors and developers working on the Qbot codebase. It covers the development environment setup, repository structure, and the overall development workflow. For detailed information on specific topics, see the sub-pages:

- **Building & Releasing** — CI/CD pipelines, PyInstaller packaging, and version tagging: see [Building & Releasing](#6.1)
- **Code Quality & Testing** — linting, type checking, formatting, and test execution: see [Code Quality & Testing](#6.2)
- **Project Documentation** — Docsify documentation site structure: see [Project Documentation](#6.3)

---

## Architecture Overview

Qbot is designed around a layered, event-driven architecture. The design is documented in [DEVELOPMENT.md]() and maps directly to the directory structure of the repository.

**Layered Design — Directory to Layer Mapping**

```mermaid
graph TD
    subgraph "Qbot Layers"
        DL["Data Layer\nqbot/data/"]
        SL["Strategy Layer\nqbot/strategy/"]
        EL["Engine Layer\nqbot/engine/"]
        IL["Interface Layer\nqbot/engine/trading/"]
        NL["Notification Layer\nqbot/notify/"]
        AL["Analysis Layer\nqbot/analyser/"]
        XL["Extension Layer\nqbot/extension/"]
    end

    DL --> SL
    SL --> EL
    EL --> IL
    EL --> NL
    EL --> AL
    XL -.->|"investool (Go)\nfund-strategies (JS)"| EL
```

Sources: [DEVELOPMENT.md]()

**Frontend / Backend Separation**

| Concern | Technology | Location |
|---|---|---|
| Desktop client UI | wxPython | `qbot/gui/` |
| Trading engine | Python (easyquant) | `pytrader/easyquant/` |
| Fund analysis web app | React / JavaScript | `pyfunds/fund-strategies/` |
| Stock analysis tool | Go | `investool/` |
| Browser extension | JavaScript | `frontend/web-extension/` |

Sources: [DEVELOPMENT.md]()

---

## Development Languages

| Component | Language |
|---|---|
| Core application, strategies, engine | Python |
| GUI framework | wxPython |
| Fund strategies web app | JavaScript (React) |
| investool analysis tool | Go |

Sources: [DEVELOPMENT.md:32-34]()

---

## Environment Setup

The `env_setup.sh` script automates the full local environment bootstrap for Linux and macOS.

**What `env_setup.sh` does, step by step:**

```mermaid
flowchart TD
    A["Download Anaconda3-5.3.1"] --> B["Install Anaconda"]
    B --> C["Add anaconda3/bin to PATH\nsource ~/.bashrc"]
    C --> D["conda create -n qbot python=3.9"]
    D --> E["conda activate qbot"]
    E --> F["pip install -r requirements.txt"]
    F --> G["pip install -U wxpy"]
    G --> H["Export credential env vars\nUSER_ID, PASSWORD, MAIL_LICENSE"]
    H --> I{"uname check"}
    I -->|"Darwin"| J["pythonw main.py"]
    I -->|"Linux"| K["python main.py"]
    I -->|"MINGW32_NT"| L["Warning: not supported on Windows"]
```

Sources: [env_setup.sh:1-84]()

The script also runs a quick sanity-check backtest at the end:

```
cd pytrader
python test_backtrade.py
```

[env_setup.sh:65-66]()

### Manual Setup Steps

If you prefer to set up manually without the script:

1. Create the conda environment:
   ```
   conda create -n qbot python=3.9
   conda activate qbot
   ```
2. Install Python dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Set required environment variables (`USER_ID`, `PASSWORD`, `MAIL_LICENSE`).
4. Launch the application:
   - macOS: `pythonw main.py`
   - Linux: `python main.py`

Sources: [env_setup.sh:10-82]()

---

## Repository Structure

**Top-level directories and their roles:**

```mermaid
graph TD
    ROOT["Qbot/ (root)"]

    ROOT --> MAIN["main.py\nApplication entry point"]
    ROOT --> QBOT["qbot/\nGUI + plugins"]
    ROOT --> PYTRADER["pytrader/\nBacktest + easyquant engine"]
    ROOT --> PYFUNDS["pyfunds/fund-strategies/\nReact fund analysis app"]
    ROOT --> INVESTOOL["investool/\nGo-based analysis tool"]
    ROOT --> DATA["data/\nLocal HDF5 / CSV datasets"]
    ROOT --> SCRIPTS["scripts/\nShell utilities (format, release)"]
    ROOT --> UTILS["utils/\nShared Python utilities"]
    ROOT --> DOCS["docs/\nDocsify documentation site"]
    ROOT --> GITHUB[".github/\nCI/CD workflows + issue templates"]

    QBOT --> GUI["gui/\nwxPython panels"]
    QBOT --> STRATEGIES["strategies/\nBacktrader strategy files"]
    QBOT --> PLUGINS["plugins/\nauto_monitor.py etc."]

    PYTRADER --> EASYQUANT["easyquant/\nMainEngine, EventEngine"]
    PYTRADER --> PT_STRATS["strategies/\nEasyquant strategy files"]
```

Sources: [DEVELOPMENT.md](), [env_setup.sh](), [.gitignore]()

**Key files at the root level:**

| File | Purpose |
|---|---|
| `main.py` | wxPython `wx.App` and `MainFrame` entry point |
| `requirements.txt` | Python package dependencies |
| `env_setup.sh` | Full environment bootstrap script |
| `scripts/qbot_release.sh` | Local PyInstaller packaging |
| `scripts/format.sh` | Code formatting orchestrator |
| `DEVELOPMENT.md` | Architecture design document |
| `CONTRIBUTING.md` | Contributor guidelines |

---

## Development Workflow

The recommended workflow for contributors, as described in [CONTRIBUTING.md]():

```mermaid
flowchart LR
    A["Read DEVELOPMENT.md\nUnderstand architecture"] --> B["Identify issue / feature\nfrom GitHub Issues or TODO"]
    B --> C["Implement changes\nwith good code style"]
    C --> D["Run formatter\n./scripts/format.sh --git"]
    D --> E["Write unit tests\n(pytest)"]
    E --> F["Submit Pull Request"]
    F --> G["CI gates run\npylint.yml + python-app.yml"]
    G --> H["Review + merge"]
```

Sources: [CONTRIBUTING.md:1-14]()

### Code Formatting

The project uses `./scripts/format.sh --git` as the formatting entry point. This is enforced at the CI level by `.github/workflows/pylint.yml`, which runs `.github/scripts/format_check.sh` on all pushes to `main` and all pull requests.

See [Code Quality & Testing](#6.2) for the full list of formatters and linters used per language.

---

## CI/CD Workflow Overview

All automation runs through GitHub Actions. The workflows are located in `.github/workflows/`.

**CI/CD Workflow Map**

```mermaid
graph TD
    subgraph "Triggers"
        PUSH["push to main"]
        TAG["push v* tag"]
        PR["pull_request to main"]
    end

    subgraph "Quality Gates"
        PYLINT[".github/workflows/pylint.yml\nformat_check.sh"]
        PYAPP[".github/workflows/python-app.yml\nflake8 + mypy + nbqa + pytest"]
    end

    subgraph "Release Pipeline"
        REL[".github/workflows/qbot-release.yml\nor ci-release.yml"]
        FSR["fund_strategy_release\nnpm build pyfunds/fund-strategies"]
        IAR["investool_app_release\ngo build investool/"]
        QB["qbot_build\npyinstaller main.py"]
        QP["qbot_package\nbundle all artifacts"]
    end

    PUSH --> PYLINT
    PUSH --> PYAPP
    PR --> PYLINT
    PR --> PYAPP

    TAG --> REL
    PUSH --> REL

    REL --> FSR
    REL --> IAR
    REL --> QB
    FSR --> QP
    IAR --> QP
    QB --> QP
```

Sources: [.github/workflows/qbot-release.yml](), [.github/workflows/ci-release.yml](), [.github/workflows/pylint.yml](), [.github/workflows/python-app.yml]()

The `qbot_build` job uses PyInstaller to package `main.py` into a standalone executable:

[.github/workflows/qbot-release.yml:223-225]()

```
pyinstaller -F -w --clean \
  --add-data gui/bkt_result/bkt_result.html:gui/bkt_result/bkt_result.html \
  --add-data gui/imgs/wechat.png:gui/imgs/wechat.png \
  main.py -n qbot --icon=./gui/imgs/logo.ico
```

See [Building & Releasing](#6.1) for the full breakdown of every CI job and release artifact.

---

## Utility Infrastructure

The `utils/` directory contains shared helpers used across the codebase. The `BaseService` class in `utils/common/BaseService.py` provides a reusable base for any service that makes HTTP requests.

**`BaseService` responsibilities:**

| Method | Purpose |
|---|---|
| `get()` | HTTP GET with retry logic |
| `post()` | HTTP POST with retry logic |
| `parse()` | HTML parsing via `parsel.Selector` |
| `trading_time()` | Returns trading session status (open/closed/noon break) |
| `is_weekday()` | Weekday check for scheduling guards |
| `jsonp2json()` | Strips JSONP wrapper from EastMoney API responses |
| `notify()` | Placeholder for WeChat message notifications |

Sources: [utils/common/BaseService.py:29-241]()

---

## VS Code Configuration

A `.vscode/settings.json` is committed to the repository with recommended editor settings:

| Setting | Value |
|---|---|
| Python formatter | `black` |
| Import sorter | `isort` with `--profile black` |
| TypeScript/JavaScript formatter | `prettier` (print width 120, single quotes) |
| Python linter | `flake8` (max line length 88) |
| Format on save | Enabled for Python, TypeScript, JavaScript, JSON, YAML |

Sources: [.vscode/settings.json:1-69]()

---

## Sub-pages

| Section | Content |
|---|---|
| [Building & Releasing](#6.1) | `qbot-release.yml`, `ci-release.yml`, PyInstaller, Go cross-compilation, npm build |
| [Code Quality & Testing](#6.2) | `pylint.yml`, `python-app.yml`, flake8, mypy, nbqa, pytest, SonarCloud, coverage |
| [Project Documentation](#6.3) | Docsify site, `_sidebar.md`, `_coverpage.md`, plugin stack |

---

