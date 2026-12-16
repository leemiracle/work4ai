# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [mitmproxy/__init__.py](mitmproxy/__init__.py)
- [mitmproxy/io/compat.py](mitmproxy/io/compat.py)
- [mitmproxy/tools/web/index.html](mitmproxy/tools/web/index.html)
- [mitmproxy/version.py](mitmproxy/version.py)

</details>



mitmproxy is a suite of interactive, SSL/TLS-capable intercepting proxies for HTTP/1, HTTP/2, HTTP/3, and WebSockets [README.md:9-10](). It provides a set of tools to inspect, modify, and replay web traffic, serving as a versatile platform for web debugging, penetration testing, and privacy analysis.

## Purpose and Scope

This page introduces the high-level architecture of mitmproxy, its core features, and the relationship between its three primary interfaces: `mitmproxy` (console), `mitmweb` (web), and `mitmdump` (command-line) [README.md:9-14](). It serves as the entry point for technical documentation, bridging natural language concepts to the underlying code entities.

The project version and release configuration are managed centrally in `mitmproxy/version.py` [mitmproxy/version.py:5-10]().

Sources: [README.md:9-14](), [mitmproxy/version.py:5-10]()

## Core Architecture

mitmproxy is built on a modular, event-driven architecture. The system's heart is the central orchestrator and event loop management, coordinating various specialized tool implementations and addons.

### System Orchestration Diagram
The following diagram illustrates how central orchestration classes coordinate interface implementations and managers.

```mermaid
graph TD
    subgraph "Core Orchestration"
        Master["Master (mitmproxy.master.Master)"]
        AddonManager["AddonManager (mitmproxy.addons.AddonManager)"]
        OptManager["OptManager (mitmproxy.optmanager.OptManager)"]
        CommandManager["CommandManager (mitmproxy.command.CommandManager)"]
    end

    subgraph "Interface Implementations"
        ConsoleMaster["ConsoleMaster (mitmproxy.tools.console.master.ConsoleMaster)"]
        WebMaster["WebMaster (mitmproxy.tools.web.master.WebMaster)"]
        DumpMaster["DumpMaster (mitmproxy.tools.dump.DumpMaster)"]
    end

    Master --> AddonManager
    Master --> OptManager
    Master --> CommandManager

    ConsoleMaster -- "extends" --> Master
    WebMaster -- "extends" --> Master
    DumpMaster -- "extends" --> Master
    
    Main["Main Entry (mitmproxy.version)"] --> ConsoleMaster
    MainWeb["Main Entry (mitmproxy.version)"] --> WebMaster
    MainDump["Main Entry (mitmproxy.version)"] --> DumpMaster
```
Sources: [mitmproxy/version.py:5-11]()

### Key Components

*   **Master**: The central controller that manages the `asyncio` event loop and coordinates subsystems.
*   **Flows**: The internal representation of network traffic supporting HTTP, TCP, UDP, and DNS.
*   **Addon System**: The primary extensibility mechanism managed by the `AddonManager`. Most core features are implemented as addons that react to event hooks.
*   **Options**: A reactive configuration system managed by `OptManager`. It supports dynamic updates and type validation.

Sources: [mitmproxy/version.py:5-11]()

## Protocol Support and Proxy Modes

mitmproxy supports a wide array of proxy modes and protocols, allowing it to be deployed in various network environments. It handles HTTP/1, HTTP/2, WebSockets [README.md:9-10](), and raw traffic.

### Proxy Handling Architecture
This diagram maps the version representation and compatibility utilities provided across package modules.

```mermaid
graph TD
    subgraph "Version and Compatibility (mitmproxy)"
        VersionModule["version (mitmproxy.version)"]
        CompatModule["compat (mitmproxy.io.compat)"]
    end

    subgraph "Interfaces"
        MitmproxyTool["mitmproxy (README.md)"]
        MitmdumpTool["mitmdump (README.md)"]
        MitmwebTool["mitmweb (README.md)"]
    end

    VersionModule --> MitmproxyTool
    VersionModule --> MitmdumpTool
    VersionModule --> MitmwebTool
    CompatModule --> VersionModule
```
Sources: [README.md:9-15](), [mitmproxy/version.py:5-10](), [mitmproxy/io/compat.py:1-15]()

### Key Features
*   **Interception**: Modify requests and responses on the fly.
*   **SSL/TLS Interception**: Dynamic certificate generation and inspection [README.md:9-10]().
*   **Scripting**: Write Python scripts to automate traffic transformation.

Sources: [README.md:9-15](), [mitmproxy/version.py:5-11]()

## Next Steps and Child Pages

As a parent page, this section links to detailed child pages covering specific aspects of the project:

*   **[Installation and Setup](#1.1)** — Guide users through installing mitmproxy from various sources (pip, binaries, package managers) and initial configuration, including certificate installation and first-run setup. For details, see [Installation and Setup](#1.1).
*   **[Documentation Site and Project Resources](#1.2)** — Describe the docs/ Hugo site, API docs generation scripts (pdoc templates, api-events/api-render), CLI recordings, and contribution guidelines. For details, see [Documentation Site and Project Resources](#1.2).

Sources: [README.md:16-41]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/autofix.yml](.github/workflows/autofix.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [mitmproxy/addons/onboardingapp/__init__.py](mitmproxy/addons/onboardingapp/__init__.py)
- [mitmproxy/addons/onboardingapp/static/mitmproxy.css](mitmproxy/addons/onboardingapp/static/mitmproxy.css)
- [mitmproxy/addons/onboardingapp/templates/index.html](mitmproxy/addons/onboardingapp/templates/index.html)
- [mitmproxy/addons/onboardingapp/templates/layout.html](mitmproxy/addons/onboardingapp/templates/layout.html)
- [pyproject.toml](pyproject.toml)
- [release/docker/DockerHub-README.md](release/docker/DockerHub-README.md)
- [release/docker/Dockerfile](release/docker/Dockerfile)
- [release/docker/README.md](release/docker/README.md)
- [release/docker/docker-entrypoint.sh](release/docker/docker-entrypoint.sh)
- [test/mitmproxy/addons/test_onboarding.py](test/mitmproxy/addons/test_onboarding.py)
- [test/mitmproxy/tools/web/test_static_viewer.py](test/mitmproxy/tools/web/test_static_viewer.py)
- [uv.lock](uv.lock)

</details>



This page guides users through the installation, initial configuration, and environment setup of mitmproxy. It covers system requirements, installation methods across different channels (`pip`, standalone binaries, Docker, and source), certificate installation via the built-in onboarding application, and container privilege management.

---

## System Requirements and Python Environment

Mitmproxy requires **Python 3.12 or later** [pyproject.toml:5-5](). The project is typed (`Typing :: Typed`) [pyproject.toml:28-28]() and specifies platform support for Linux, macOS, and Windows [pyproject.toml:15-17]() under Python 3.12, 3.13, and 3.14 [pyproject.toml:18-21]().

Core dependencies include cryptographic libraries (`cryptography`, `pyOpenSSL`), HTTP protocol parsers (`h11`, `h2`, `aioquic`), user interface frameworks (`urwid`, `tornado`), and serialization utilities [pyproject.toml:33-60]().

Sources: [pyproject.toml:5-60]()

---

## Installation Methods

Mitmproxy provides multiple distribution channels depending on the user's execution environment.

### 1. Python Package (`pip`)
Installing mitmproxy via PyPI sets up the core library and registers three main command-line entry points defined under `[project.scripts]` in `pyproject.toml` [pyproject.toml:101-105]():

```bash
pip install mitmproxy
```

| Entry Point | Target Function / Module | Description |
|-------------|--------------------------|-------------|
| `mitmproxy` | `mitmproxy.tools.main:mitmproxy` | Interactive Urwid-based terminal UI [pyproject.toml:102-102]() |
| `mitmdump` | `mitmproxy.tools.main:mitmdump` | Non-interactive command-line tool [pyproject.toml:103-103]() |
| `mitmweb` | `mitmproxy.tools.main:mitmweb` | Web-based interface backend [pyproject.toml:104-104]() |

Sources: [pyproject.toml:33-60](), [pyproject.toml:101-105]()

### 2. Docker Images
Official container images are built using `release/docker/Dockerfile` [release/docker/Dockerfile:1-27](). The container runs under a dedicated `mitmproxy` user and manages volume permissions for the configuration directory [release/docker/Dockerfile:8-20]().

To launch `mitmdump` inside Docker with persistent configuration and certificate storage:
```sh
docker run --rm -it -v ~/.mitmproxy:/home/mitmproxy/.mitmproxy -p 8080:8080 mitmproxy/mitmproxy mitmdump
```

The container startup script `release/docker/docker-entrypoint.sh` dynamically adjusts the internal user's UID and GID to match the mounted `.mitmproxy` volume host ownership before dropping privileges via `gosu` [release/docker/docker-entrypoint.sh:1-27]().

Sources: [release/docker/Dockerfile:1-27](), [release/docker/docker-entrypoint.sh:1-27](), [release/docker/README.md:1-5]()

---

## First-Run and Certificate Installation

On initial execution, mitmproxy generates a unique root Certificate Authority (CA) stored locally [mitmproxy/addons/onboardingapp/templates/index.html:136-138](). 

### The Onboarding Application
Mitmproxy runs a built-in web onboarding application (accessible at `http://mitm.it/` when proxying traffic) managed by the `Onboarding` addon and its Flask application wrapper [test/mitmproxy/addons/test_onboarding.py:8-15](). The application serves endpoints for downloading the CA certificate in various formats (`.pem`, `.p12`, `.cer`, and Magisk modules) [test/mitmproxy/addons/test_onboarding.py:23-29](), along with platform-specific installation instructions [mitmproxy/addons/onboardingapp/templates/index.html:24-118]().

Title: "Onboarding Addon and Certificate Data Flow"
```mermaid
graph TD
    subgraph "mitmproxy_Code_Space"
        "OnboardingAddon"["mitmproxy.addons.onboarding.Onboarding"]
        "OnboardingApp"["mitmproxy.addons.onboardingapp.app"]
        "Template"["mitmproxy/addons/onboardingapp/templates/index.html"]
    end

    subgraph "System_Entity_Space"
        "ConfDir"["~/.mitmproxy/ (CA Store)"]
        "WebUI"["http://mitm.it/ (Onboarding App)"]
        "OS_Trust"["System Trust Store / Keychain"]
    end

    "OnboardingAddon" -->|"initializes Flask app"| "OnboardingApp"
    "OnboardingApp" -->|"serves via HTTP"| "WebUI"
    "OnboardingApp" -->|"renders template"| "Template"
    "ConfDir" -->|"generates/stores root CA"| "OnboardingApp"
    "WebUI" -->|"downloads cert file"| "OS_Trust"
```

Sources: [mitmproxy/addons/onboardingapp/templates/index.html:1-143](), [test/mitmproxy/addons/test_onboarding.py:13-43]()

### Platform Trust Configuration Summary
| Platform | Format | Actions Required |
|----------|--------|------------------|
| **Windows** | `.p12` | Import into `Trusted Root Certification Authorities` store [mitmproxy/addons/onboardingapp/templates/index.html:24-36]() |
| **macOS** | `.pem` | Open Keychain Access, locate certificate, set SSL trust to `Always Trust` [mitmproxy/addons/onboardingapp/templates/index.html:63-70]() |
| **Linux (Ubuntu/Debian)** | `.pem` | Move to `/usr/local/share/ca-certificates/` and run `update-ca-certificates` [mitmproxy/addons/onboardingapp/templates/index.html:48-52]() |
| **iOS / Android** | `.cer` / `.pem` | Install profile/certificate via OS settings and enable full trust [mitmproxy/addons/onboardingapp/templates/index.html:76-96]() |

Sources: [mitmproxy/addons/onboardingapp/templates/index.html:24-118]()

---

## Container Privilege Management

When running mitmproxy via containerized environments, the entrypoint script inspects the certificate path permissions to align runtime execution privileges [release/docker/docker-entrypoint.sh:8-20]().

Title: "Docker Container Entrypoint Execution Flow"
```mermaid
sequenceDiagram
    participant DockerEngine as "Docker Engine"
    participant Entrypoint as "release/docker/docker-entrypoint.sh"
    participant Usermod as "usermod"
    participant Gosu as "gosu mitmproxy"
    participant Tool as "mitmproxy.tools.main (mitmproxy/mitmdump/mitmweb)"

    DockerEngine->>Entrypoint: "Execute container startup"
    Entrypoint->>Usermod: "Inspect ~/.mitmproxy ownership & update UID/GID"
    Usermod-->>Entrypoint: "mitmproxy user updated to match host volume"
    Entrypoint->>Gosu: "Drop privileges and set HOME=/home/mitmproxy"
    Gosu->>Tool: "Launch entry point script"
```

Sources: [release/docker/docker-entrypoint.sh:1-27](), [release/docker/Dockerfile:1-27]()

---

# Page: Documentation Site and Project Resources

# Documentation Site and Project Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/build.py](docs/build.py)
- [docs/scripts/api-events.py](docs/scripts/api-events.py)
- [docs/scripts/api-render.py](docs/scripts/api-render.py)
- [docs/scripts/clirecording/Dockerfile](docs/scripts/clirecording/Dockerfile)
- [docs/scripts/clirecording/clidirector.py](docs/scripts/clirecording/clidirector.py)
- [docs/scripts/clirecording/docker/tmux.conf](docs/scripts/clirecording/docker/tmux.conf)
- [docs/scripts/clirecording/generate_recordings.sh](docs/scripts/clirecording/generate_recordings.sh)
- [docs/scripts/clirecording/record.py](docs/scripts/clirecording/record.py)
- [docs/scripts/clirecording/screenplays.py](docs/scripts/clirecording/screenplays.py)
- [docs/scripts/examples.py](docs/scripts/examples.py)
- [docs/scripts/pdoc-template/custom.css](docs/scripts/pdoc-template/custom.css)
- [docs/scripts/pdoc-template/frame.html.jinja2](docs/scripts/pdoc-template/frame.html.jinja2)
- [docs/scripts/pdoc-template/module.html.jinja2](docs/scripts/pdoc-template/module.html.jinja2)
- [docs/setup.sh](docs/setup.sh)
- [docs/src/assets/css/components/github-button.scss](docs/src/assets/css/components/github-button.scss)
- [docs/src/assets/css/components/search.scss](docs/src/assets/css/components/search.scss)
- [docs/src/assets/css/style.scss](docs/src/assets/css/style.scss)
- [docs/src/assets/elasticlunr.min.js](docs/src/assets/elasticlunr.min.js)
- [docs/src/assets/search.js](docs/src/assets/search.js)
- [docs/src/config.toml](docs/src/config.toml)
- [docs/src/content/_index.md](docs/src/content/_index.md)
- [docs/src/content/addons-api.md](docs/src/content/addons-api.md)
- [docs/src/content/addons/_index.md](docs/src/content/addons/_index.md)
- [docs/src/content/api/mitmproxy.addonmanager.md](docs/src/content/api/mitmproxy.addonmanager.md)
- [docs/src/content/api/mitmproxy.certs.md](docs/src/content/api/mitmproxy.certs.md)
- [docs/src/content/api/mitmproxy.dns.md](docs/src/content/api/mitmproxy.dns.md)
- [docs/src/content/api/mitmproxy.proxy.context.md](docs/src/content/api/mitmproxy.proxy.context.md)
- [docs/src/content/api/mitmproxy.proxy.server_hooks.md](docs/src/content/api/mitmproxy.proxy.server_hooks.md)
- [docs/src/content/cli-tutorials/_index.md](docs/src/content/cli-tutorials/_index.md)
- [docs/src/content/concepts/_index.md](docs/src/content/concepts/_index.md)
- [docs/src/content/howto/transparent-vms.md](docs/src/content/howto/transparent-vms.md)
- [docs/src/layouts/_default/baseof.html](docs/src/layouts/_default/baseof.html)
- [docs/src/layouts/_default/single.html](docs/src/layouts/_default/single.html)
- [docs/src/layouts/partials/add-anchors.html](docs/src/layouts/partials/add-anchors.html)
- [docs/src/layouts/partials/outdated.html](docs/src/layouts/partials/outdated.html)
- [docs/src/layouts/partials/sidebar.html](docs/src/layouts/partials/sidebar.html)
- [docs/src/static/logo-docs.png](docs/src/static/logo-docs.png)
- [docs/upload-archive.sh](docs/upload-archive.sh)
- [docs/upload-stable.sh](docs/upload-stable.sh)
- [examples/contrib/save_streamed_data.py](examples/contrib/save_streamed_data.py)
- [examples/contrib/suppress_error_responses.py](examples/contrib/suppress_error_responses.py)
- [mitmproxy/contrib/kaitaistruct/make.sh](mitmproxy/contrib/kaitaistruct/make.sh)
- [mitmproxy/contrib/kaitaistruct/tls_client_hello.ksy](mitmproxy/contrib/kaitaistruct/tls_client_hello.ksy)
- [mitmproxy/tools/console/quickhelp.py](mitmproxy/tools/console/quickhelp.py)

</details>



## Purpose and Scope
This page documents the technical architecture of mitmproxy's documentation site, the automated pipelines used to generate API references and event documentation, the CLI recording infrastructure, and the project's contribution guidelines. 

---

## 1. Documentation Site Architecture (`docs/`)

The mitmproxy documentation is structured as a Hugo static site housed in the `docs/` directory and published to `https://docs.mitmproxy.org/` [docs/README.md:1-3](). 

### Configuration and Build Pipeline
The Hugo configuration is defined in `docs/src/config.toml` [docs/src/config.toml:1-28](), which specifies site parameters, search indexing output formats, and code syntax highlighting via Pygments (`pygmentsCodefences = true`, `pygmentsUseClasses = true`) [docs/src/config.toml:6-7]().

Before running Hugo locally, the build orchestrator script `docs/build.py` must be executed [docs/README.md:10-14](). This script executes all generation scripts located in `docs/scripts/`, writes generated artifacts into `docs/src/generated/`, clears stale public directories, and invokes the `hugo` binary [docs/build.py:1-21]().

```mermaid
graph TD
    A["docs/build.py"] -->|Executes scripts| B["docs/scripts/*.py"]
    B -->|Generates HTML/Markdown| C["docs/src/generated/"]
    C -->|Bundled by Hugo| D["docs/src/"]
    D -->|Runs hugo CLI| E["docs/public/"]

    subgraph Build_Orchestration ["Build Orchestration"]
        A
        B
        C
        D
        E
    end
```
*Sources: [docs/README.md:1-14](), [docs/build.py:1-21](), [docs/src/config.toml:1-28]()*

---

## 2. Automated API Documentation Generation

API references and addon event hooks are automatically generated from the source code via specialized Python scripts using `pdoc` and custom Jinja2 templates [docs/scripts/api-events.py:1-205](), [docs/scripts/api-render.py:1-83](), [docs/scripts/pdoc-template/module.html.jinja2:1-76]().

### Event Hook Generation (`api-events.py`)
`docs/scripts/api-events.py` inspects all registered hook classes across mitmproxy subsystems (lifecycle, connection, HTTP, DNS, TCP, UDP, QUIC, TLS, WebSocket, SOCKS5, and AdvancedLifecycle) [docs/scripts/api-events.py:80-201](). Using `inspect.signature` and `inspect.getdoc`, it extracts parameter annotations and docstrings to synthesize a pseudo-module `generated/events.py` [docs/scripts/api-events.py:25-75]().

### API Rendering and `pdoc` Configuration (`api-render.py`)
`docs/scripts/api-render.py` configures `pdoc` to ingest core Python modules (such as `mitmproxy.addonmanager`, `mitmproxy.certs`, `mitmproxy.connection`, `mitmproxy.flow`, `mitmproxy.http`, and `mitmproxy.proxy.context`) [docs/scripts/api-render.py:26-44](). It applies custom templates from `docs/scripts/pdoc-template/` and outputs Markdown wrapper files into `docs/src/content/api/` [docs/scripts/api-render.py:18-72]().

The rendering behavior is tuned using `docs/scripts/pdoc-template/module.html.jinja2`, which customizes class name formatting for events and filters public API members across modules [docs/scripts/pdoc-template/module.html.jinja2:1-76]().

```mermaid
graph TD
    A["mitmproxy codebase"] -->|Inspected by| B["docs/scripts/api-events.py"]
    B -->|Outputs| C["docs/src/generated/events.py"]
    C -->|Processed by| D["docs/scripts/api-render.py"]
    E["Core Modules (mitmproxy.flow, mitmproxy.http, etc.)"] -->|Passed to pdoc| D
    D -->|Uses template override| F["docs/scripts/pdoc-template/module.html.jinja2"]
    F -->|Renders via pdoc| G["docs/src/content/api/"]

    subgraph API_Doc_Pipeline ["API Doc Pipeline"]
        A
        B
        C
        D
        E
        F
        G
    end
```
*Sources: [docs/scripts/api-events.py:1-205](), [docs/scripts/api-render.py:1-83](), [docs/scripts/pdoc-template/module.html.jinja2:1-76]()*

---

## 3. CLI Recording Automation (`CliDirector`)

To generate reproducible terminal recordings and animated tutorials for the documentation site, mitmproxy provides a recording framework built on `libtmux` and `asciinema` [docs/scripts/clirecording/clidirector.py:1-190]().

### Implementation of `CliDirector`
The `CliDirector` class (`docs/scripts/clirecording/clidirector.py`) manages terminal sessions, pane resizing, and scripted user input [docs/scripts/clirecording/clidirector.py:17-40]().

- **`start(filename, width, height)`**: Initializes a `libtmux.Server` session (`asciinema_recorder`) and starts an `asciinema rec` background subprocess [docs/scripts/clirecording/clidirector.py:23-54]().
- **`type(keys, pause, target)`** / **`press_key(keys, count, pause, target)`**: Simulates natural human typing speeds using randomized pauses via `random.uniform()` [docs/scripts/clirecording/clidirector.py:75-107]().
- **`instruction(instruction, duration, time_from)`**: Records timed instruction metadata for overlay generation [docs/scripts/clirecording/clidirector.py:162-175]().
- **`save_instructions(output_path)`**: Exports collected tutorial steps into a structured JSON file [docs/scripts/clirecording/clidirector.py:176-182]().

```mermaid
graph TD
    A["CliDirector.start"] -->|Spawns libtmux session| B["libtmux.Server"]
    B -->|Attaches to pane| C["asciinema subprocess"]
    D["CliDirector.type / exec"] -->|Sends keystrokes with randomized delays| C
    E["CliDirector.instruction"] -->|Records timestamps| F["InstructionSpec list"]
    F -->|CliDirector.save_instructions| G["JSON Metadata Output"]

    subgraph CLI_Recording_System ["CLI Recording System"]
        A
        B
        C
        D
        E
        F
        G
    end
```
*Sources: [docs/scripts/clirecording/clidirector.py:1-190]()*

---

## 4. Contribution Guidelines and Development Workflow

Project contributions, code style enforcement, and test suites are governed by `CONTRIBUTING.md` [CONTRIBUTING.md:1-82]().

### Development Setup
mitmproxy uses `uv` for dependency management and virtual environment orchestration [CONTRIBUTING.md:17-28](). Contributors can initialize the workspace with:
```shell
git clone https://github.com/mitmproxy/mitmproxy.git
cd mitmproxy
uv run mitmproxy --version
```
`uv run` automatically establishes and isolates dependencies within `mitmproxy/.venv` [CONTRIBUTING.md:21-28]().

### Testing and Quality Assurance
The test suite can be executed using `tox` [CONTRIBUTING.md:47-54]():
```shell
uv run tox
```
For localized and faster test execution, `pytest` can be invoked directly on specific test modules with coverage flags enabled [CONTRIBUTING.md:56-61]():
```shell
cd test/mitmproxy/addons
uv run pytest --cov mitmproxy.addons.anticache --cov-report term-missing --looponfail test_anticache.py
```

### Linting
Code style compliance is strictly verified in CI checks via `tox` [CONTRIBUTING.md:68-78]():
```shell
uv run tox -e lint
```
Failing lint checks will block pull request merging [CONTRIBUTING.md:77-78]().

```mermaid
graph TD
    A["CONTRIBUTING.md Setup"] -->|uv run| B["Virtual Environment .venv"]
    B -->|uv run tox| C["Full Test Suite Execution"]
    B -->|uv run pytest| D["Targeted Addon Testing"]
    B -->|uv run tox -e lint| E["Code Style & Lint Enforcement"]

    subgraph Contribution_Pipeline ["Contribution Pipeline"]
        A
        B
        C
        D
        E
    end
```
*Sources: [CONTRIBUTING.md:1-82]()*

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addonmanager.py](mitmproxy/addonmanager.py)
- [mitmproxy/addons/script.py](mitmproxy/addons/script.py)
- [mitmproxy/ctx.py](mitmproxy/ctx.py)
- [mitmproxy/master.py](mitmproxy/master.py)
- [mitmproxy/test/taddons.py](mitmproxy/test/taddons.py)
- [test/mitmproxy/addons/test_script.py](test/mitmproxy/addons/test_script.py)
- [test/mitmproxy/proxy/test_server.py](test/mitmproxy/proxy/test_server.py)
- [test/mitmproxy/test_addonmanager.py](test/mitmproxy/test_addonmanager.py)

</details>



The Core Architecture of mitmproxy defines the fundamental components and their relationships that enable the interception, inspection, and modification of network traffic. This document explains the central design principles and components that form the foundation upon which all mitmproxy functionality is built.

For detailed deep-dives into specific subsystems, see:
- [The Master Class and Event Loop](#2.1) — Detail the Master class as the central orchestrator, its event loop, and how it coordinates all subsystems including the AddonManager.
- [Flows and Data Model](#2.2) — Explain the Flow abstraction, including HTTPFlow, TCPFlow, DNSFlow, and how network traffic is represented and stored.
- [Options and Configuration](#2.3) — Document the options system, OptManager, how configuration is loaded from files/CLI, and type validation.
- [Command System](#2.4) — Explain the command system architecture, including CommandManager, type system, and how commands are registered and executed.

## Overview

Mitmproxy employs a modular, event-driven architecture that cleanly separates core functionality, proxy behavior, and user interfaces. At its heart is a system of components designed to be flexible enough to handle various protocols while remaining extensible through addons.

### High-Level Component Relationship
The following diagram bridges the "Natural Language Space" of system components to the "Code Entity Space" by showing how specific classes interact.

```mermaid
graph TD
    subgraph "Orchestration (Code Entity Space)"
        Master["Master (mitmproxy/master.py)"]
        AddonManager["AddonManager (mitmproxy/addonmanager.py)"]
        CommandManager["CommandManager (mitmproxy/command.py)"]
        Options["Options (mitmproxy/options.py)"]
    end

    subgraph "Data Model"
        Flow["Flow (mitmproxy/flow.py)"]
        HTTPFlow["HTTPFlow (mitmproxy/http.py)"]
    end

    Master --> AddonManager
    Master --> CommandManager
    Master --> Options
    
    AddonManager --"dispatches lifecycle events for"--> Flow
```

Sources:
- [mitmproxy/master.py:19-53]()
- [mitmproxy/addonmanager.py:131-205]()
- [mitmproxy/command.py:23-45]()

## The Master Class and Event Loop

The `Master` class is the central coordinator of mitmproxy ([mitmproxy/master.py:19-22]()). It manages the `asyncio` event loop, maintains references to the `AddonManager`, `Options`, and `CommandManager`, and coordinates the overall operation of the system ([mitmproxy/master.py:27-36]()). It is responsible for triggering global lifecycle hooks such as `RunningHook` and `DoneHook` ([mitmproxy/master.py:103-107]()).

The `Master` also handles the startup of proxy servers via the `proxyserver` addon and monitors for exit signals via `should_exit` ([mitmproxy/master.py:64-90]()).

For details, see [The Master Class and Event Loop](#2.1).

Sources:
- [mitmproxy/master.py:19-53]()
- [mitmproxy/master.py:64-90]()
- [mitmproxy/master.py:103-107]()

## Flows and Data Model

The `Flow` is the fundamental unit of data in mitmproxy, representing a complete network transaction. The `Master` loads these flows and iterates through their event sequences to trigger addon hooks via `eventsequence.iterate(f)` ([mitmproxy/master.py:125-145]()). Flows are serializable objects that track client and server connection attributes.

| Class | Protocol / Type | Reference |
| :--- | :--- | :--- |
| `Flow` | Base Flow Class | [mitmproxy/flow.py:44-44]() |
| `HTTPFlow` | HTTP/1.x, H2, H3 | [mitmproxy/http.py:20-20]() |
| `Context` | Proxy Layer Context | [mitmproxy/proxy/context.py:10-32]() |

For details, see [Flows and Data Model](#2.2).

Sources:
- [mitmproxy/master.py:125-145]()
- [mitmproxy/proxy/context.py:10-32]()

## Options and Configuration

The configuration system is reactive and type-safe. The `Master` initializes with an `Options` object ([mitmproxy/master.py:33]()). Addons can declare options using the `Loader` API during load hooks ([mitmproxy/addonmanager.py:62-100]()).

- **OptManager / Options**: Handles option storage, defaults, and validation.
- **Reactivity**: When options change, the addon manager or options manager notifies subscribers via configured hooks like `ConfigureHook` ([mitmproxy/addonmanager.py:138-140]()).
- **Rollback**: Configurations can support rollbacks during failed updates ([mitmproxy/test/taddons.py:64-66]()).

For details, see [Options and Configuration](#2.3).

Sources:
- [mitmproxy/master.py:33]()
- [mitmproxy/addonmanager.py:62-100]()
- [mitmproxy/addonmanager.py:138-140]()
- [mitmproxy/test/taddons.py:64-66]()

## Command System

Mitmproxy features a robust command system managed by the `CommandManager` ([mitmproxy/master.py:34]()). Commands allow for structured interaction with the proxy state, letting users and addons invoke functions via strings.

### Command Execution Path
```mermaid
sequenceDiagram
    participant CM as "CommandManager (mitmproxy/command.py)"
    participant C as "Command (mitmproxy/command.py)"
    participant A as "Addon (mitmproxy/addonmanager.py)"
    
    CM->>C: "call(args)"
    C->>C: "prepare_args(args)"
    C->>A: "Invoke decorated function"
    A-->>C: "Return Result"
    C-->>CM: "Return Result"
```

Sources:
- [mitmproxy/master.py:34]()
- [mitmproxy/addonmanager.py:101-107]()

Addons register commands by having methods decorated with `@command.command` ([mitmproxy/addonmanager.py:101-107]()).

For details, see [Command System](#2.4).

Sources:
- [mitmproxy/master.py:34]()
- [mitmproxy/addonmanager.py:101-107]()

---

# Page: The Master Class and Event Loop

# The Master Class and Event Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/contrib/link_expander.py](examples/contrib/link_expander.py)
- [examples/contrib/test_xss_scanner.py](examples/contrib/test_xss_scanner.py)
- [mitmproxy/addonmanager.py](mitmproxy/addonmanager.py)
- [mitmproxy/addons/script.py](mitmproxy/addons/script.py)
- [mitmproxy/addons/termlog.py](mitmproxy/addons/termlog.py)
- [mitmproxy/log.py](mitmproxy/log.py)
- [mitmproxy/master.py](mitmproxy/master.py)
- [mitmproxy/test/taddons.py](mitmproxy/test/taddons.py)
- [mitmproxy/utils/__init__.py](mitmproxy/utils/__init__.py)
- [mitmproxy/utils/asyncio_utils.py](mitmproxy/utils/asyncio_utils.py)
- [mitmproxy/utils/debug.py](mitmproxy/utils/debug.py)
- [test/mitmproxy/addons/test_script.py](test/mitmproxy/addons/test_script.py)
- [test/mitmproxy/addons/test_termlog.py](test/mitmproxy/addons/test_termlog.py)
- [test/mitmproxy/proxy/test_server.py](test/mitmproxy/proxy/test_server.py)
- [test/mitmproxy/test_addonmanager.py](test/mitmproxy/test_addonmanager.py)
- [test/mitmproxy/test_log.py](test/mitmproxy/test_log.py)
- [test/mitmproxy/tools/console/test_master.py](test/mitmproxy/tools/console/test_master.py)
- [test/mitmproxy/tools/test_dump.py](test/mitmproxy/tools/test_dump.py)
- [test/mitmproxy/utils/test_asyncio_utils.py](test/mitmproxy/utils/test_asyncio_utils.py)
- [test/mitmproxy/utils/test_debug.py](test/mitmproxy/utils/test_debug.py)

</details>



This document details the `Master` class in mitmproxy, which serves as the central orchestration component for the entire proxy system. The `Master` class manages the asyncio event loop, coordinates addon lifecycle, processes commands, and handles lifecycle events that keep the proxy running.

## Core Architecture

The `Master` class [mitmproxy/master.py:19-145]() is the central component that ties together all of mitmproxy's functionality. It orchestrates the system's operation by managing core services and providing context to all other components.

**Master Core Components**

```mermaid
graph TD
    Master["Master"] --> options["self.options<br/>options.Options"]
    Master --> commands["self.commands<br/>command.CommandManager"]
    Master --> addons["self.addons<br/>addonmanager.AddonManager"]
    Master --> event_loop["self.event_loop<br/>asyncio.AbstractEventLoop"]
    Master --> should_exit["self.should_exit<br/>asyncio.Event"]
    
    Master --> ctx_setup["Sets up mitmproxy_ctx"]
    ctx_setup --> ctx_master["mitmproxy_ctx.master"]
    ctx_setup --> ctx_options["mitmproxy_ctx.options"]
    ctx_setup --> ctx_log["mitmproxy_ctx.log"]
```

**Sources:** [mitmproxy/master.py:19-53]()

### Key Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `self.options` | `options.Options` | Configuration options for the proxy [mitmproxy/master.py:33]() |
| `self.commands` | `command.CommandManager` | Command registry and execution [mitmproxy/master.py:34]() |
| `self.addons` | `addonmanager.AddonManager` | Manages all addons and event hooks [mitmproxy/master.py:35]() |
| `self.event_loop` | `asyncio.AbstractEventLoop` | Asyncio event loop for async operations [mitmproxy/master.py:48]() |
| `self.should_exit` | `asyncio.Event` | Signal flag for coordinated shutdown [mitmproxy/master.py:49]() |
| `self.log` | `log.Log` | Legacy logging (deprecated) [mitmproxy/master.py:41]() |

**Sources:** [mitmproxy/master.py:24-52]()

The `Master` class also sets up the global context module (`mitmproxy_ctx`) at [mitmproxy/master.py:50-52](), making these core components accessible throughout the codebase via imports like `from mitmproxy import ctx`.

## Initialization and Components

The `Master.__init__()` method [mitmproxy/master.py:27-52]() initializes the core components:

**Master Initialization Sequence**

```mermaid
sequenceDiagram
    participant App
    participant Master
    participant Options as "options.Options"
    participant CommandManager as "command.CommandManager"
    participant AddonManager as "addonmanager.AddonManager"
    participant TermLog as "termlog.TermLog"
    participant EventLoop as "asyncio event loop"
    
    App->>Master: "__init__(opts, event_loop, with_termlog)"
    Master->>Options: "self.options = opts or Options()"
    Master->>CommandManager: "self.commands = CommandManager(self)"
    Master->>AddonManager: "self.addons = AddonManager(self)"
    
    alt with_termlog is True
        Master->>TermLog: "Create TermLog instance"
        Master->>AddonManager: "addons.add(termlog)"
    end
    
    Master->>EventLoop: "self.event_loop = event_loop or asyncio.get_running_loop()"
    Master->>Master: "self.should_exit = asyncio.Event()"
    Master->>Master: "Set mitmproxy_ctx.master = self"
```

**Sources:** [mitmproxy/master.py:27-52]()

### Initialization Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `opts` | `options.Options \| None` | `None` | Configuration options; creates new instance if not provided [mitmproxy/master.py:33]() |
| `event_loop` | `asyncio.AbstractEventLoop \| None` | `None` | Event loop to use; gets current running loop if not provided [mitmproxy/master.py:48]() |
| `with_termlog` | `bool` | `False` | Whether to add the `termlog.TermLog` addon for terminal logging [mitmproxy/master.py:31]() |

**Sources:** [mitmproxy/master.py:27-32]()

The constructor expects an active event loop to already exist (via `asyncio.get_running_loop()` at [mitmproxy/master.py:48]()), as some addons may spawn async tasks during initialization.

## Event Loop and Lifecycle Management

The `Master` class manages the asyncio event loop and proxy lifecycle through key async methods:

| Method | Purpose |
|--------|---------|
| `async def run()` | Main event loop; runs until `should_exit` is set [mitmproxy/master.py:54]() |
| `async def running()` | Triggers `hooks.RunningHook()` to notify addons [mitmproxy/master.py:103]() |
| `async def done()` | Triggers `hooks.DoneHook()` and performs cleanup [mitmproxy/master.py:106]() |
| `def shutdown()` | Thread-safe shutdown by setting `should_exit` event [mitmproxy/master.py:96]() |

**Sources:** [mitmproxy/master.py:54-111]()

### The run() Method

**Master.run() Execution Flow**

```mermaid
sequenceDiagram
    participant App
    participant Master
    participant ExceptionHandler as "_asyncio_exception_handler"
    participant ErrorCheck as "errorcheck addon"
    participant ProxyServer as "proxyserver addon"
    participant AddonManager as "self.addons"
    
    App->>Master: "await run()"
    Master->>Master: "Install exception handler"
    Master->>Master: "self.should_exit.clear()"
    
    alt errorcheck addon exists
        Master->>ErrorCheck: "await shutdown_if_errored()"
    end
    
    alt proxyserver addon exists
        Master->>ProxyServer: "await setup_servers()"
        Note over Master: "Also monitors should_exit"
        Master->>ErrorCheck: "Check for server setup errors"
    end
    
    Master->>Master: "await running()"
    Master->>AddonManager: "trigger_event(RunningHook())"
    
    alt errorcheck addon exists
        Master->>ErrorCheck: "await shutdown_if_errored()"
        Master->>ErrorCheck: "finish()"
    end
    
    Master->>Master: "await should_exit.wait()"
    Note over Master: "Blocks here until shutdown() called"
    
    Master->>Master: "await done()"
    Master->>AddonManager: "trigger_event(DoneHook())"
```

**Sources:** [mitmproxy/master.py:54-94]()

The `run()` method [mitmproxy/master.py:54-94]():
1. Installs a custom asyncio exception handler at [mitmproxy/master.py:56]() via `asyncio_utils.install_exception_handler()` [mitmproxy/master.py:56]().
2. Sets up eager task factory for better performance at [mitmproxy/master.py:57]() via `asyncio_utils.set_eager_task_factory()` [mitmproxy/master.py:57]().
3. Clears the `should_exit` event flag [mitmproxy/master.py:59]().
4. Checks for startup errors via the `errorcheck` addon at [mitmproxy/master.py:62]().
5. Sets up proxy servers via the `proxyserver` addon at [mitmproxy/master.py:64-81]().
6. Calls `running()` to trigger `hooks.RunningHook()` at [mitmproxy/master.py:84]().
7. Waits on `should_exit.wait()` - the main blocking point at [mitmproxy/master.py:90]().
8. Calls `done()` in a finally block to ensure cleanup at [mitmproxy/master.py:94]().

### Thread-Safe Shutdown

The `shutdown()` method [mitmproxy/master.py:96-101]() is thread-safe and can be called from any thread:

```python
def shutdown(self):
    """
    Shut down the proxy. This method is thread-safe.
    """
    self.event_loop.call_soon_threadsafe(self.should_exit.set)
```

This uses `call_soon_threadsafe()` [mitmproxy/master.py:101]() to safely set the `should_exit` event from any thread, which unblocks the `await should_exit.wait()` call in `run()`.

**Sources:** [mitmproxy/master.py:96-101]()

## Addon System Integration

The `Master` class works closely with `AddonManager` [mitmproxy/addonmanager.py:131-230]() to provide extensibility through hooks.

**Addon System Architecture**

```mermaid
graph TD
    Master["Master"] --> addons["self.addons<br/>AddonManager"]
    
    addons --> lookup["self.lookup<br/>dict[name, addon]"]
    addons --> chain["self.chain<br/>list[addon]"]
    
    addons --> trigger_event["async trigger_event(event)"]
    addons --> trigger["trigger(event) [sync]"]
    
    trigger_event --> invoke_addon["async invoke_addon(addon, event)"]
    trigger --> invoke_addon_sync["invoke_addon_sync(addon, event)"]
    
    invoke_addon --> iter_hooks["_iter_hooks(addon, event)"]
    invoke_addon_sync --> iter_hooks
    
    iter_hooks --> hook_func["addon.hook_name(*event.args())"]
```

**Sources:** [mitmproxy/addonmanager.py:131-230](), [mitmproxy/master.py:35]()

### AddonManager Key Methods

| Method | Purpose |
|--------|---------|
| `register(addon)` | Register addon and call `LoadHook` [mitmproxy/addonmanager.py:158]() |
| `add(*addons)` | Add addons to chain and register them [mitmproxy/addonmanager.py:198]() |
| `remove(addon)` | Remove addon and call `DoneHook` [mitmproxy/addonmanager.py:206]() |
| `get(name)` | Retrieve addon by name [mitmproxy/addonmanager.py:150]() |
| `async trigger_event(event)` | Trigger event on all addons (async) [mitmproxy/addonmanager.py:131-308]() |
| `trigger(event)` | Trigger event on all addons (sync) [mitmproxy/addonmanager.py:131-308]() |
| `async invoke_addon(addon, event)` | Invoke event on specific addon and its children [mitmproxy/addonmanager.py:131-308]() |
| `invoke_addon_sync(addon, event)` | Sync version of invoke_addon [mitmproxy/addonmanager.py:131-308]() |

**Sources:** [mitmproxy/addonmanager.py:131-308]()

### Lifecycle Hooks Triggered by Master

The `Master` triggers these lifecycle hooks:

| Hook | Triggered By | Line |
|------|--------------|------|
| `hooks.LoadHook(loader)` | `AddonManager.register()` | [mitmproxy/addonmanager.py:189]() |
| `hooks.ConfigureHook(updated)` | `Options.changed` signal | [mitmproxy/addonmanager.py:139]() |
| `hooks.RunningHook()` | `Master.running()` | [mitmproxy/master.py:104]() |
| `hooks.DoneHook()` | `Master.done()` | [mitmproxy/master.py:107]() |

**Sources:** [mitmproxy/master.py:103-110](), [mitmproxy/addonmanager.py:138-140]()

## Flow Processing

The `Master.load_flow()` method [mitmproxy/master.py:125-145]() loads and replays a saved flow through the addon system:

**Flow Loading Process**

```mermaid
sequenceDiagram
    participant App
    participant Master
    participant ReverseMode as "ReverseMode.parse()"
    participant EventSeq as "eventsequence.iterate()"
    participant AddonMgr as "self.addons"
    
    App->>Master: "await load_flow(flow)"
    
    alt flow is HTTPFlow and mode is reverse
        Master->>ReverseMode: "Parse mode string"
        Master->>Master: "Adjust flow.request.host/port/scheme"
        Note over Master: "Retarget to reverse proxy destination"
    end
    
    Master->>EventSeq: "iterate(flow)"
    
    loop For each event
        EventSeq-->>Master: "yield event"
        Master->>AddonMgr: "await handle_lifecycle(event)"
        AddonMgr->>AddonMgr: "trigger_event(event)"
        Note over AddonMgr: "Invokes addon handlers"
    end
```

**Sources:** [mitmproxy/master.py:125-145](), [mitmproxy/addonmanager.py:131-308]()

### Key Steps

1. **Reverse Proxy Adjustment** [mitmproxy/master.py:130-142](): If in reverse proxy mode with a single destination, retargets the flow's request to the reverse proxy destination.
2. **Event Iteration** [mitmproxy/master.py:144](): Uses `eventsequence.iterate(f)` to generate appropriate lifecycle events.
3. **Event Processing** [mitmproxy/master.py:145](): Calls `self.addons.handle_lifecycle(e)` for each event.

This method is used by the `script.run` command [mitmproxy/addons/script.py:169-188]() to replay flows through custom scripts.

**Sources:** [mitmproxy/master.py:125-145](), [mitmproxy/addons/script.py:169-188]()

## Asyncio Exception Handling

The `Master._asyncio_exception_handler()` method [mitmproxy/master.py:112-123]() handles uncaught exceptions in asyncio tasks:

**Exception Handler Flow**

```mermaid
flowchart TD
    AsyncTask["Asyncio Task<br/>Raises Exception"] --> ExceptionHandler["_asyncio_exception_handler(loop, context)"]
    
    ExceptionHandler --> CheckException{"context has<br/>'exception' key?"}
    
    CheckException -->|No| LogContext["logger.error()<br/>Log entire context dict"]
    
    CheckException -->|Yes| GetException["exc = context['exception']"]
    GetException --> CheckOSError{"isinstance(exc, OSError)<br/>and exc.errno == 10038?"}
    
    CheckOSError -->|Yes| Suppress["return<br/>(Suppress Python bug #43253)"]
    CheckOSError -->|No| LogException["logger.error()<br/>Log with full traceback"]
```

**Sources:** [mitmproxy/master.py:112-123]()

The handler is installed in `run()` via `asyncio_utils.install_exception_handler()` [mitmproxy/master.py:56](). It:

1. Extracts the exception from the context dictionary [mitmproxy/master.py:114]().
2. Suppresses OSError with errno 10038 (Windows-specific Python bug #43253) [mitmproxy/master.py:118]().
3. Logs other exceptions with full traceback information [mitmproxy/master.py:120-123]().

**Sources:** [mitmproxy/master.py:56](), [mitmproxy/master.py:112-123]()

## Testing and Debugging

The test framework provides `taddons.context` [mitmproxy/test/taddons.py:12-82]() for testing addons with a `Master` instance:

**Testing Context Architecture**

```mermaid
graph TD
    TestCode["Test Function"] --> context["taddons.context(*addons)"]
    
    context --> master["self.master<br/>mitmproxy.master.Master"]
    context --> options["self.options<br/>mitmproxy.options.Options"]
    
    context --> configure["configure(addon, **kwargs)"]
    context --> cycle["async cycle(addon, flow)"]
    context --> script["script(path)"]
    context --> command["command(func, *args)"]
    
    master --> event_loop["event_loop<br/>(created or reused)"]
    master --> addons["self.addons<br/>AddonManager"]
    
    configure --> trigger["Triggers ConfigureHook"]
    cycle --> iterate["Iterates flow events"]
    script --> Script["Loads script.Script"]
    command --> Command["Creates command.Command"]
```

**Sources:** [mitmproxy/test/taddons.py:12-82]()

### Key Testing Methods

| Method | Purpose |
|--------|---------|
| `context(*addons, options=None, loadcore=True)` | Creates test context with master and optional addons [mitmproxy/test/taddons.py:19-35](). |
| `configure(addon, **kwargs)` | Updates options and triggers `ConfigureHook` [mitmproxy/test/taddons.py:56-68](). |
| `async cycle(addon, flow)` | Iterates flow events through addon [mitmproxy/test/taddons.py:46-54](). |
| `script(path)` | Loads a script file and returns the addon [mitmproxy/test/taddons.py:70-75](). |
| `command(func, *args)` | Invokes command in proper context [mitmproxy/test/taddons.py:77-82](). |

**Sources:** [mitmproxy/test/taddons.py:19-82]()

---

# Page: Flows and Data Model

# Flows and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/addons/websocket-inject-message.py](examples/addons/websocket-inject-message.py)
- [examples/addons/websocket-simple.py](examples/addons/websocket-simple.py)
- [mitmproxy/connection.py](mitmproxy/connection.py)
- [mitmproxy/coretypes/serializable.py](mitmproxy/coretypes/serializable.py)
- [mitmproxy/flow.py](mitmproxy/flow.py)
- [mitmproxy/http.py](mitmproxy/http.py)
- [mitmproxy/io/__init__.py](mitmproxy/io/__init__.py)
- [mitmproxy/io/io.py](mitmproxy/io/io.py)
- [mitmproxy/io/tnetstring.py](mitmproxy/io/tnetstring.py)
- [mitmproxy/net/http/url.py](mitmproxy/net/http/url.py)
- [mitmproxy/platform/windows.py](mitmproxy/platform/windows.py)
- [mitmproxy/proxy/layers/quic/_raw_layers.py](mitmproxy/proxy/layers/quic/_raw_layers.py)
- [mitmproxy/proxy/layers/tcp.py](mitmproxy/proxy/layers/tcp.py)
- [mitmproxy/proxy/layers/websocket.py](mitmproxy/proxy/layers/websocket.py)
- [mitmproxy/tcp.py](mitmproxy/tcp.py)
- [mitmproxy/websocket.py](mitmproxy/websocket.py)
- [test/mitmproxy/coretypes/test_serializable.py](test/mitmproxy/coretypes/test_serializable.py)
- [test/mitmproxy/data/dumpfile-7-websocket.mitm](test/mitmproxy/data/dumpfile-7-websocket.mitm)
- [test/mitmproxy/io/test_compat.py](test/mitmproxy/io/test_compat.py)
- [test/mitmproxy/io/test_io.py](test/mitmproxy/io/test_io.py)
- [test/mitmproxy/io/test_tnetstring.py](test/mitmproxy/io/test_tnetstring.py)
- [test/mitmproxy/net/http/test_url.py](test/mitmproxy/net/http/test_url.py)
- [test/mitmproxy/proxy/conftest.py](test/mitmproxy/proxy/conftest.py)
- [test/mitmproxy/proxy/layers/quic/test__raw_layers.py](test/mitmproxy/proxy/layers/quic/test__raw_layers.py)
- [test/mitmproxy/proxy/layers/test_tcp.py](test/mitmproxy/proxy/layers/test_tcp.py)
- [test/mitmproxy/proxy/layers/test_websocket.py](test/mitmproxy/proxy/layers/test_websocket.py)
- [test/mitmproxy/test_connection.py](test/mitmproxy/test_connection.py)
- [test/mitmproxy/test_flow.py](test/mitmproxy/test_flow.py)
- [test/mitmproxy/test_http.py](test/mitmproxy/test_http.py)
- [test/mitmproxy/test_websocket.py](test/mitmproxy/test_websocket.py)

</details>



## Purpose and Scope

This page explains the core flow data model in mitmproxy, which is fundamental to understanding how network traffic is represented, manipulated, and stored. Flows are the central abstraction in mitmproxy that represent complete network interactions (request/response pairs or stream segments) captured by the proxy.

This document covers the base `Flow` class, its protocol-specific derivatives (`HTTPFlow`, `TCPFlow`, `UDPFlow`, `DNSFlow`), connection objects, serialization via the `io` subsystem, and state management.

Sources: [mitmproxy/flow.py:44-53](), [mitmproxy/http.py:1295](), [mitmproxy/tcp.py:1-40]()

## What Are Flows?

Flows are the primary data structure in mitmproxy. A flow encapsulates a complete client-server interaction. While a connection might persist for multiple requests (e.g., HTTP/1.1 keep-alive or HTTP/2 multiplexing), each individual request/response pair is represented as a distinct `Flow` object.

```mermaid
graph TD
    subgraph "Flow Class Hierarchy"
        direction TB
        F["flow.Flow"] --> H["http.HTTPFlow"]
        F --> T["tcp.TCPFlow"]
        F --> U["udp.UDPFlow"]
        F --> D["dns.DNSFlow"]
    end
    
    subgraph "Natural Language to Code Entity Space"
        direction LR
        "Network Interaction" <--> F
        "HTTP Transaction" <--> H
        "TCP Stream Segment" <--> T
        "DNS Query/Response" <--> D
    end
```
Sources: [mitmproxy/flow.py:44-53](), [mitmproxy/http.py:1295](), [mitmproxy/tcp.py:1-40]()

## Base Flow Data Model

The `Flow` class ([mitmproxy/flow.py:44-111]()) provides the foundation for all traffic types. It manages the unique identity of the interaction, the associated connection metadata, and the interception state.

### Core Flow Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | `str` | A unique UUID v4 generated upon instantiation [mitmproxy/flow.py:118](). |
| `client_conn` | `connection.Client` | Metadata about the client that connected to mitmproxy [mitmproxy/flow.py:55-56](). |
| `server_conn` | `connection.Server` | Metadata about the server mitmproxy connected to [mitmproxy/flow.py:58-66](). |
| `error` | `Error \| None` | Captures connection/protocol errors (e.g., timeouts, killed connections) [mitmproxy/flow.py:68-69](). |
| `intercepted` | `bool` | Indicates if the flow is currently paused for user modification [mitmproxy/flow.py:71-75](). |
| `live` | `bool` | `True` if the flow belongs to a currently active connection [mitmproxy/flow.py:99-103](). |
| `metadata` | `dict[str, Any]` | A dictionary for addons to store arbitrary state [mitmproxy/flow.py:129](). |
| `marked` | `str` | A string/emoji used to flag flows in the UI [mitmproxy/flow.py:77-89](). |
| `comment` | `str` | User-provided comment for the flow [mitmproxy/flow.py:130](). |

Sources: [mitmproxy/flow.py:44-131]()

### Connection Objects

Flows reference `connection.Client` and `connection.Server` objects, which track the lifecycle and security properties of the underlying transport.

```mermaid
classDiagram
    class Connection {
        +peername: Address
        +sockname: Address
        +id: str
        +tls: bool
        +alpn: bytes
        +timestamp_start: float
        +timestamp_end: float
        +tls_established: bool
    }
    class Client {
        +mitmcert: Cert
        +proxy_mode: ProxyMode
    }
    class Server {
        +address: Address
        +sni: str
    }
    Connection <|-- Client
    Connection <|-- Server
```
Sources: [mitmproxy/connection.py:49-173](), [mitmproxy/connection.py:175-195]()

## Protocol-Specific Models

### HTTP Flows

`HTTPFlow` represents an HTTP transaction. It contains a `request` and an optional `response`.

- **Headers**: Managed by the `Headers` class, a case-insensitive multidict that stores raw byte tuples in `.fields` [mitmproxy/http.py:49-119]().
- **Request/Response Data**: Inherit from `MessageData`, which stores the `http_version`, `headers`, and `content` [mitmproxy/http.py:180-187]().
- **WebSocket**: If a flow is upgraded, the `websocket` attribute is populated with `WebSocketData` [mitmproxy/websocket.py:155-160](). WebSocket messages are stored as a list of `WebSocketMessage` objects [mitmproxy/websocket.py:21-35](). Fragmented frames are reassembled into a single message [mitmproxy/websocket.py:25-27]().

Sources: [mitmproxy/http.py:49-187](), [mitmproxy/websocket.py:21-160]()

### TCP and UDP Flows

- **TCPFlow**: Captures raw bytes in a list of messages or stream chunks (`TCPMessage`). Each message tracks the direction and content [mitmproxy/tcp.py:1-40]().
- **UDPFlow**: Represents individual datagram flows inheriting from `Flow` [mitmproxy/flow.py:52]().

Sources: [mitmproxy/flow.py:44-53](), [mitmproxy/tcp.py:1-40]()

## Serialization and the IO Subsystem

mitmproxy uses a custom serialization format based on **tnetstring** to store flows on disk. This allows for efficient streaming of large capture files.

### The Serializable Interface

The `Flow` class implements the `serializable.Serializable` interface [mitmproxy/flow.py:44]().

1. **`get_state()`**: Converts the object into a dictionary of primitive types [mitmproxy/flow.py:143-159]().
2. **`set_state(state)`**: Updates the object from a state dictionary. It performs a version check against `version.FLOW_FORMAT_VERSION` [mitmproxy/flow.py:161-182]().
3. **`from_state(state)`**: A class method that reconstructs the appropriate Flow subclass based on the `"type"` field [mitmproxy/flow.py:184-193]().

Sources: [mitmproxy/flow.py:44-193](), [mitmproxy/version.py:1-15]()

### IO Operations

The `mitmproxy.io` module handles reading and writing these serialized states to files.

- **`FlowWriter`**: Serializes flows using `tnetstring.dump` and writes them to a file-like object [test/mitmproxy/test_flow.py:41-43]().
- **`FlowReader`**: Reads a stream of flows from a file, supporting mitmproxy's native format [test/mitmproxy/test_flow.py:46-47]().
- **`FilteredFlowWriter`**: A wrapper that only writes flows matching a specific `flowfilter` [test/mitmproxy/test_flow.py:58-63]().
- **Compatibility**: The `mitmproxy.io.compat` module handles the migration of flows generated by older versions of mitmproxy [mitmproxy/io/compat.py:1-20]().

```mermaid
sequenceDiagram
    participant Addon
    participant FlowWriter
    participant tnetstring
    participant Disk

    Addon->>FlowWriter: add(flow)
    FlowWriter->>flow: get_state()
    flow-->>FlowWriter: state_dict
    FlowWriter->>tnetstring: dump(state_dict)
    tnetstring->>Disk: write(bytes)
```
Sources: [mitmproxy/io/compat.py:1-20](), [mitmproxy/flow.py:143-159](), [test/mitmproxy/test_flow.py:41-63]()

## State Management and Modification

### Backup and Revert

To support interactive editing, mitmproxy implements a backup mechanism. When a user begins editing a flow, backup state is retained in `_backup` [mitmproxy/flow.py:126]().

- **Backup / Revert logic**: Stored states can be reverted to inspect or restore original payloads [test/mitmproxy/test_flow.py:110-116]().

Sources: [mitmproxy/flow.py:112-194](), [test/mitmproxy/test_flow.py:110-116]()

## Summary Table: Flow Attributes

| Code Symbol | Role | Source |
| :--- | :--- | :--- |
| `Flow.id` | Unique identifier for the transaction. | [mitmproxy/flow.py:118]() |
| `Flow.live` | Boolean flag for active connections. | [mitmproxy/flow.py:99]() |
| `Flow.metadata` | Key-value store for addon state. | [mitmproxy/flow.py:129]() |
| `Error.msg` | Description of a non-protocol error. | [mitmproxy/flow.py:29]() |
| `Headers.fields` | Raw tuple of byte-header pairs. | [mitmproxy/http.py:119]() |

Sources: [mitmproxy/flow.py:1-288](), [mitmproxy/http.py:1-1295](), [mitmproxy/connection.py:1-359]()

---

# Page: Options and Configuration

# Options and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addons/__init__.py](mitmproxy/addons/__init__.py)
- [mitmproxy/options.py](mitmproxy/options.py)
- [mitmproxy/optmanager.py](mitmproxy/optmanager.py)
- [mitmproxy/tools/cmdline.py](mitmproxy/tools/cmdline.py)
- [mitmproxy/tools/main.py](mitmproxy/tools/main.py)
- [mitmproxy/utils/typecheck.py](mitmproxy/utils/typecheck.py)
- [test/mitmproxy/test_optmanager.py](test/mitmproxy/test_optmanager.py)
- [test/mitmproxy/test_proxy.py](test/mitmproxy/test_proxy.py)
- [test/mitmproxy/utils/test_typecheck.py](test/mitmproxy/utils/test_typecheck.py)

</details>



This document describes mitmproxy's configuration management system, including how options are defined, loaded from various sources, validated, and propagated throughout the application. The system is built around the `OptManager` base class [mitmproxy/optmanager.py:99]() and the `Options` class which defines all proxy-specific configuration [mitmproxy/options.py:12]().

## Overview

The options system provides centralized configuration management with the following characteristics:

- **Multiple configuration sources**: Command-line arguments, YAML files, and programmatic API calls [mitmproxy/tools/main.py:67-109]().
- **Type safety**: Strong type validation with support for primitives, sequences, and optional types [mitmproxy/optmanager.py:41](), [mitmproxy/utils/typecheck.py:14-59]().
- **Change notification**: Signal-based system to notify components when options change [mitmproxy/optmanager.py:114-115]().
- **Rollback support**: Automatic rollback of invalid configuration changes [mitmproxy/optmanager.py:133-146]().
- **Deferred loading**: Options can be set before they are defined, allowing addons to register their own options later [mitmproxy/optmanager.py:113]().

Sources: [mitmproxy/tools/main.py:67-109](), [mitmproxy/optmanager.py:41](), [mitmproxy/optmanager.py:113-146](), [mitmproxy/utils/typecheck.py:14-59]()

## Architecture

The following diagram maps the Natural Language concepts of the configuration system to the Code Entities found in the mitmproxy codebase.

### Configuration Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        Source["Configuration Sources"]
        Manager["Option Manager"]
        Notifier["Change Notifier"]
        Validation["Type Validation"]
    end
    
    subgraph "Code Entity Space"
        Source --> CLI["argparse.ArgumentParser<br/>(mitmproxy/tools/cmdline.py)"]
        Source --> YAML["ruamel.yaml<br/>(mitmproxy/optmanager.py)"]
        
        Manager --> OptManager["class OptManager<br/>(mitmproxy/optmanager.py:99)"]
        Manager --> Options["class Options<br/>(mitmproxy/options.py:12)"]
        Manager --> _Option["class _Option<br/>(mitmproxy/optmanager.py:30)"]
        
        Notifier --> Changed["SyncSignal: changed<br/>(mitmproxy/optmanager.py:114)"]
        Notifier --> Errored["SyncSignal: errored<br/>(mitmproxy/optmanager.py:116)"]
        
        Validation --> TypeCheck["typecheck.check_option_type<br/>(mitmproxy/utils/typecheck.py:14)"]
    end

    CLI -.->|calls| update["OptManager.update()"]
    YAML -.->|calls| load["optmanager.load()"]
    OptManager -->|contains| _Option
    _Option -->|uses| TypeCheck
```
Sources: [mitmproxy/optmanager.py:30-132](), [mitmproxy/options.py:12-14](), [mitmproxy/tools/cmdline.py:4-152](), [mitmproxy/tools/main.py:67-91](), [mitmproxy/utils/typecheck.py:14-59]()

## OptManager Base Class

The `OptManager` class provides the core infrastructure for configuration management. All option containers, including the primary `Options` class, inherit from this class [mitmproxy/optmanager.py:99]().

### Core Responsibilities and Implementation

| Responsibility | Implementation Entity |
|---------------|----------------|
| Option storage | `self._options: dict[str, Any]` [mitmproxy/optmanager.py:120]() |
| Change signaling | `self.changed = signals.SyncSignal` [mitmproxy/optmanager.py:114]() |
| Error signaling | `self.errored = signals.SyncSignal` [mitmproxy/optmanager.py:116]() |
| Rollback logic | `rollback()` context manager [mitmproxy/optmanager.py:133-146]() |
| Subscription | `subscribe()` method using weak references [mitmproxy/optmanager.py:147-159]() |

### Option Storage: The _Option Class
Each option is wrapped in an `_Option` object. It handles type checking via `typecheck.check_option_type` during initialization and updates [mitmproxy/optmanager.py:41](), [mitmproxy/optmanager.py:63-65](). It stores the name, typespec, default value, and help text [mitmproxy/optmanager.py:31-48]().

Sources: [mitmproxy/optmanager.py:30-84](), [mitmproxy/optmanager.py:99-121](), [mitmproxy/utils/typecheck.py:14-59]()

## Options Class

The `Options` class extends `OptManager` and defines the concrete configuration schema for the mitmproxy tools [mitmproxy/options.py:12]().

### Key Proxy Options
| Option Name | Type | Default | Description |
|-------------|------|---------|-------------|
| `server` | `bool` | `True` | Start a proxy server [mitmproxy/options.py:15-17]() |
| `confdir` | `str` | `"~/.mitmproxy"` | Location of config files [mitmproxy/options.py:49-53]() |
| `listen_port`| `Optional[int]` | `None` | Port to bind to [mitmproxy/options.py:101-106]() |
| `mode` | `Sequence[str]` | `["regular"]` | Proxy server type(s) [mitmproxy/options.py:108-123]() |
| `http2` | `bool` | `True` | Enable/disable HTTP/2 [mitmproxy/options.py:131-136]() |
| `ssl_insecure`| `bool` | `False` | Skip upstream SSL verification [mitmproxy/options.py:174-181]() |

Sources: [mitmproxy/options.py:12-200]()

## Configuration Loading Flow

Mitmproxy loads configuration in a specific order within `mitmproxy/tools/main.py`.

### Startup Data Flow
```mermaid
sequenceDiagram
    participant M as "main.run()"
    participant O as "Options Instance"
    participant P as "Parser (argparse)"
    participant Y as "YAML Loader"
    
    M->>O: "Instantiate Options()"
    M->>P: "make_parser(opts)"
    
    Note over M,O: "1. CLI --set arguments (Deferred)"
    M->>O: "opts.set(*args.setoptions, defer=True)"
    
    Note over M,Y: "2. YAML Configuration Files"
    M->>Y: "load_paths(opts, config.yaml)"
    
    Note over M,P: "3. Positional/Named CLI Arguments"
    M->>M: "process_options(parser, opts, args)"
    M->>O: "opts.update(**cli_vars)"
```
Sources: [mitmproxy/tools/main.py:67-109](), [mitmproxy/optmanager.py:544-578]()

### YAML Serialization
The `ruamel.yaml` library is used to manage configuration files [mitmproxy/optmanager.py:17](). The `serialize` function allows writing the current state back to a file while preserving comments [mitmproxy/optmanager.py:580-622]().

Sources: [mitmproxy/tools/main.py:67-109](), [mitmproxy/optmanager.py:17](), [mitmproxy/optmanager.py:544-622]()

## Change Notification and Rollback

Mitmproxy uses a reactive model. When an option is updated, the `changed` signal is fired [mitmproxy/optmanager.py:131](), [mitmproxy/optmanager.py:237]().

### Reactive Subscription and Rollback Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        Sub["Subscriber Management"]
        Roll["Error Rollback"]
    end
    
    subgraph "Code Entity Space"
        Sub --> Subscribe["OptManager.subscribe()<br/>(mitmproxy/optmanager.py:147)"]
        Sub --> Notify["OptManager._notify_subscribers()<br/>(mitmproxy/optmanager.py:161)"]
        Sub --> WeakRef["signals.make_weak_ref()<br/>(mitmproxy/optmanager.py:159)"]
        
        Roll --> RollbackCtx["OptManager.rollback()<br/>(mitmproxy/optmanager.py:133)"]
        Roll --> OptionsErr["exceptions.OptionsError<br/>(mitmproxy/exceptions.py)"]
    end

    Subscribe -.->|stores| WeakRef
    Notify -.->|triggers| Callback["callback(self, updated)"]
    RollbackCtx -.->|restores| OldState["copy.deepcopy(self._options)"]
```
Sources: [mitmproxy/optmanager.py:133-174](), [mitmproxy/exceptions.py]()

### Reactive Subscription Model
Components can subscribe to changes for specific options using `subscribe(func, opts)` [mitmproxy/optmanager.py:147-160](). This is used to notify specific subsystems only when relevant configuration changes. Subscriptions use weak references to avoid memory leaks if the subscriber is destroyed [mitmproxy/optmanager.py:159](), [mitmproxy/optmanager.py:161-174]().

### Option Rollback
If a configuration change causes an `exceptions.OptionsError` (e.g., during an addon's `configure` hook triggered by the signal), the `rollback` context manager restores the previous state [mitmproxy/optmanager.py:133-146]().

Sources: [mitmproxy/optmanager.py:133-174]()

## Type Validation

The system performs strict type checking via the `_Option.set` method which invokes `typecheck.check_option_type` [mitmproxy/optmanager.py:63-65](), [mitmproxy/utils/typecheck.py:14-59]().

### CLI String Parsing
The `set()` method parses string representations from the command line (e.g., `option=value`) [mitmproxy/optmanager.py:310]().
- **Booleans**: Recognizes `true`, `false`, and `toggle` [mitmproxy/optmanager.py:373-380]().
- **Sequences**: Multiple calls to `set` for the same key append to the sequence if the string starts with `+` [mitmproxy/optmanager.py:333-334]().
- **Validation**: `typecheck.check_option_type` ensures the value matches the `typespec` defined in `add_option` [mitmproxy/optmanager.py:41](), [mitmproxy/utils/typecheck.py:14-59]().

Sources: [mitmproxy/optmanager.py:41](), [mitmproxy/optmanager.py:63-65](), [mitmproxy/optmanager.py:310-406](), [mitmproxy/utils/typecheck.py:14-59]()

## Integration with Tools

### Command-line Interface
The `common_options` function in `mitmproxy/tools/cmdline.py` registers the standard set of arguments, including `--set`, `--options`, and `--commands` [mitmproxy/tools/cmdline.py:4-47](). It also facilitates mapping CLI flags to internal options using `opts.make_parser(parser, "option_name")` [mitmproxy/tools/cmdline.py:49-107]().

Sources: [mitmproxy/tools/cmdline.py:4-152]()

---

# Page: Command System

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addons/command_history.py](mitmproxy/addons/command_history.py)
- [mitmproxy/command.py](mitmproxy/command.py)
- [mitmproxy/command_lexer.py](mitmproxy/command_lexer.py)
- [mitmproxy/tools/console/commander/commander.py](mitmproxy/tools/console/commander/commander.py)
- [mitmproxy/types.py](mitmproxy/types.py)
- [test/mitmproxy/addons/test_command_history.py](test/mitmproxy/addons/test_command_history.py)
- [test/mitmproxy/test_command.py](test/mitmproxy/test_command.py)
- [test/mitmproxy/test_command_lexer.py](test/mitmproxy/test_command_lexer.py)
- [test/mitmproxy/test_types.py](test/mitmproxy/test_types.py)
- [test/mitmproxy/tools/console/test_commander.py](test/mitmproxy/tools/console/test_commander.py)
- [test/mitmproxy/tools/console/test_defaultkeys.py](test/mitmproxy/tools/console/test_defaultkeys.py)

</details>



The Command System provides a typed, extensible framework for executing user commands in mitmproxy. It enables all three user interfaces (console, web, CLI) to invoke functionality in a consistent manner, with built-in type checking, argument parsing, tab completion, and help text generation.

## Architecture Overview

The command system consists of three primary components: the `CommandManager` which maintains a registry of available commands, the `Command` class which wraps callable functions with type metadata, and the type system in `mitmproxy.types` which handles parsing and validation of command arguments [mitmproxy/command.py:1-167](), [mitmproxy/types.py:1-87]().

### System Architecture Diagram

This diagram bridges the "Natural Language Space" of user interaction to the "Code Entity Space" of the command system.

```mermaid
graph TB
    subgraph "Command Registration (Addon Space)"
        Addon["Addon"]
        AddonManager["mitmproxy.addons.AddonManager"]
        CommandManager["mitmproxy.command.CommandManager"]
    end
    
    subgraph "Command Metadata (Entity Space)"
        Command["mitmproxy.command.Command"]
        Signature["inspect.Signature"]
        Parameters["mitmproxy.command.CommandParameter"]
        ReturnType["return_type"]
    end
    
    subgraph "Type System (Validation Space)"
        TypeManager["mitmproxy.types.CommandTypes"]
        BaseType["mitmproxy.types._BaseType"]
        StrType["mitmproxy.types._StrType"]
        IntType["mitmproxy.types._IntType"]
        PathType["mitmproxy.types._PathType"]
    end
    
    subgraph "Execution Flow (Action Space)"
        ParsePartial["CommandManager.parse_partial"]
        ParseResult["mitmproxy.command.ParseResult"]
        Execute["CommandManager.execute"]
        PrepareArgs["Command.prepare_args"]
        Func["func"]
    end
    
    Addon --> AddonManager
    AddonManager --> CommandManager
    CommandManager --> Command
    Command --> Signature
    Command --> Parameters
    Command --> ReturnType
    
    CommandManager --> ParsePartial
    ParsePartial --> ParseResult
    ParseResult --> TypeManager
    
    CommandManager --> Execute
    Execute --> Command
    Command --> PrepareArgs
    PrepareArgs --> TypeManager
    PrepareArgs --> Func
    
    TypeManager --> BaseType
    BaseType --> StrType
    BaseType --> IntType
    BaseType --> PathType
```

Sources: [mitmproxy/command.py:1-167](), [mitmproxy/types.py:1-87]()

## CommandManager and Command Registration

The `CommandManager` class serves as the central registry for all commands. It is instantiated by the Master and maintains a dictionary mapping command names to `Command` objects [mitmproxy/command.py:167-172]().

### Command Registration Process

Commands are registered through the `@command` decorator. When addons are loaded, the `AddonManager` triggers introspection via `CommandManager.collect_commands()`, which identifies addon methods decorated with `command_name` and registers them [mitmproxy/command.py:174-191]().

### Command Registration Sequence Diagram

```mermaid
sequenceDiagram
    participant Master
    participant AddonManager
    participant CommandManager
    participant Addon
    participant Command
    
    Master->>AddonManager: add(addon)
    AddonManager->>CommandManager: collect_commands(addon)
    CommandManager->>Addon: dir(addon)
    
    loop For each method
        CommandManager->>Addon: getattr(method)
        alt Has command_name attribute
            CommandManager->>CommandManager: add(name, func)
            CommandManager->>Command: new Command(manager, name, func)
            Command->>Command: inspect.signature(func)
            Command->>Command: validate parameter types
            CommandManager->>CommandManager: commands[name] = Command
        end
    end
```

Sources: [mitmproxy/command.py:174-193](), [mitmproxy/command.py:65-96]()

### Command Class

The `Command` class wraps a callable and extracts its signature using Python's `inspect` module [mitmproxy/command.py:71-75](). It validates that all parameter types and return types are registered in the `CommandTypes` registry [mitmproxy/command.py:84-95]().

**Key properties:**
- `signature`: An `inspect.Signature` object with type annotations [mitmproxy/command.py:75-75]().
- `parameters`: List of `CommandParameter` objects describing arguments [mitmproxy/command.py:102-107]().
- `help`: Docstring from the function, wrapped for terminal display [mitmproxy/command.py:77-81]().

Sources: [mitmproxy/command.py:53-63](), [mitmproxy/command.py:65-159]()

## Type System

The type system in `mitmproxy.types` provides parsing, validation, and tab completion for command arguments. Each supported type is represented by a class inheriting from `_BaseType` [mitmproxy/types.py:61-61]().

### Type Classes

The `CommandTypes` registry maps Python types to their corresponding type handlers:

| Python Type | Type Class | Display Name |
|-------------|------------|--------------|
| `str` | `_StrType` | `"str"` |
| `int` | `_IntType` | `"int"` |
| `bool` | `_BoolType` | `"bool"` |
| `Path` | `_PathType` | `"path"` |
| `Cmd` | `_CmdType` | `"cmd"` |
| `CmdArgs` | `_ArgType` | `"arg"` |
| `Marker` | `_MarkerType` | `"marker"` |
| `CutSpec` | `_CutSpecType` | `"cut"` |

### BaseType Interface

Each type class implements core methods for the command lifecycle [mitmproxy/types.py:61-86]():
- `completion`: Returns a list of strings for tab completion [mitmproxy/types.py:65-71]().
- `parse`: Converts a string input into the specific Python type [mitmproxy/types.py:73-79]().
- `is_valid`: Validates if a Python value matches the type's constraints [mitmproxy/types.py:81-85]().

Sources: [mitmproxy/types.py:61-86]()

## Command Parsing and Execution

### Partial Parsing and Highlighting

`CommandManager.parse_partial()` enables real-time syntax highlighting by parsing incomplete command strings into `ParseResult` objects [mitmproxy/command.py:195-263]().

### Command Parsing Data Flow Diagram

```mermaid
graph TB
    Input["Command String Input"]
    Lexer["mitmproxy.command_lexer.expr.parseString"]
    Parts["pyparsing.ParseResults"]
    
    Loop{"For each token"}
    
    IsSpace{"Is whitespace?"}
    Space["Add ParseResult"]
    
    GetExpected["Get next CommandParameter"]
    ParseType["Get _BaseType"]
    Validate["type.parse"]
    
    Valid["ParseResult valid True"]
    Invalid["ParseResult valid False"]
    
    Result["Return ParseResult sequence"]
    
    Input --> Lexer
    Lexer --> Parts
    Parts --> Loop
    
    Loop --> IsSpace
    IsSpace -->|Yes| Space
    IsSpace -->|No| GetExpected
    
    Space --> Loop
    GetExpected --> ParseType
    ParseType --> Validate
    Validate -->|Success| Valid
    Validate -->|ValueError| Invalid
    
    Valid --> Loop
    Invalid --> Loop
    Loop -->|Done| Result
```

Sources: [mitmproxy/command.py:195-263](), [mitmproxy/command.py:161-164](), [mitmproxy/command_lexer.py:20-24]()

### Execution Flow

1. **Tokenization**: Uses `command_lexer` to split the input string [mitmproxy/command.py:203-205]().
2. **Argument Preparation**: `prepare_args()` binds arguments and converts string tokens into Python objects using `parsearg` [mitmproxy/command.py:117-141]().
3. **Invocation**: The wrapped function is called with the bound arguments [mitmproxy/command.py:149-149]().
4. **Validation**: The return value is validated against the declared return type [mitmproxy/command.py:150-158]().

Sources: [mitmproxy/command.py:117-159](), [mitmproxy/command.py:203-205]()

## Console UI and Commander

The console interface provides an interactive command bar powered by the `commander` module.

### CommandBuffer and CommandEdit

- **CommandBuffer**: Handles text manipulation logic. Its `render()` method uses `parse_partial()` to apply Urwid styles like `commander_command`, `commander_invalid`, and `commander_hint` [mitmproxy/tools/console/commander/commander.py:76-99]().
- **Tab Completion**: `cycle_completion()` utilizes `ListCompleter` and the type system's `completion()` method to provide suggestions [mitmproxy/tools/console/commander/commander.py:107-138]().
- **CommandEdit**: The Urwid widget that captures keypresses. It maps keys like `up` and `down` to history navigation [mitmproxy/tools/console/commander/commander.py:166-260]().

### Command History Addon

The `CommandHistory` addon persists user commands to a file named `command_history` in the configuration directory [mitmproxy/addons/command_history.py:27-29](). It maintains a `filtered_history` for prefix-based navigation [mitmproxy/addons/command_history.py:83-86]().

Sources: [mitmproxy/tools/console/commander/commander.py:50-260](), [mitmproxy/addons/command_history.py:10-96]()

---

# Page: Proxy Functionality

# Proxy Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/proxy/commands.py](mitmproxy/proxy/commands.py)
- [mitmproxy/proxy/context.py](mitmproxy/proxy/context.py)
- [mitmproxy/proxy/events.py](mitmproxy/proxy/events.py)
- [mitmproxy/proxy/layer.py](mitmproxy/proxy/layer.py)
- [mitmproxy/proxy/layers/__init__.py](mitmproxy/proxy/layers/__init__.py)
- [mitmproxy/proxy/tunnel.py](mitmproxy/proxy/tunnel.py)
- [test/mitmproxy/proxy/test_commands.py](test/mitmproxy/proxy/test_commands.py)
- [test/mitmproxy/proxy/test_events.py](test/mitmproxy/proxy/test_events.py)
- [test/mitmproxy/proxy/test_layer.py](test/mitmproxy/proxy/test_layer.py)
- [test/mitmproxy/proxy/test_tunnel.py](test/mitmproxy/proxy/test_tunnel.py)
- [test/mitmproxy/test_hooks.py](test/mitmproxy/test_hooks.py)

</details>



The proxy functionality is the core mechanism of mitmproxy that establishes connections with clients, intercepts and processes network traffic, and forwards it to destination servers. This page provides a high-level overview of how mitmproxy's proxy subsystem works, explaining the proxy server implementation, connection handling, protocol detection, and protocol-specific processing.

For detailed information on specific subsystems, refer to the child pages covering server handling, protocol detection, TLS, HTTP, and DNS.

## Proxy Server Architecture and Connection Handling

Mitmproxy's proxy server architecture coordinates TCP and UDP server sockets, runtime configurations, and connection lifecycles using `Context` [mitmproxy/proxy/context.py:10-32]() and event handlers. When client connections arrive, handlers wrap sockets and drive the core event-driven layer state machine.

Title: "Proxy Core Architecture and Event Flow"
```mermaid
graph TD
    subgraph "mitmproxy.proxy.context"
        CTX["Context"] -->|holds| CL["Client Connection"]
        CTX -->|holds| SR["Server Connection"]
    end

    subgraph "mitmproxy.proxy.layer"
        LY["Layer"] -->|receives| EV["events.Event"]
        LY -->|yields| CMD["commands.Command"]
    end

    subgraph "mitmproxy.proxy.events"
        EV -->|subclass| DRE["DataReceived"]
        EV -->|subclass| SCC["ConnectionClosed"]
    end

    subgraph "mitmproxy.proxy.commands"
        CMD -->|subclass| OCN["OpenConnection"]
        CMD -->|subclass| SND["SendData"]
    end

    EV -.->|handled by| LY
    LY -.->|emits| CMD
```
Sources:
- [mitmproxy/proxy/context.py:10-44]()
- [mitmproxy/proxy/layer.py:44-63]()
- [mitmproxy/proxy/events.py:20-62]()
- [mitmproxy/proxy/commands.py:23-93]()

For complete details on proxy server configuration, `mode_servers`, and platform-specific transparent proxies, see [Proxy Server and Connection Handling](#3.1).

## Protocol Detection and Layer Selection

Mitmproxy employs a sans-IO layer architecture where protocol handling is decomposed into stackable `Layer` instances [mitmproxy/proxy/layer.py:44-63](). The protocol stack utilizes `TunnelLayer` [mitmproxy/proxy/tunnel.py:21-25]() for handling tunneling protocols such as SOCKS or upstream HTTP proxies, while protocol layers like `HttpLayer` and `DNSLayer` handle application traffic [mitmproxy/proxy/layers/__init__.py:1-12]().

Title: "Layer Stack and Tunnel Abstraction"
```mermaid
graph TD
    subgraph "mitmproxy.proxy.layer"
        L["Layer._handle_event()"] -->|yields| C["CommandGenerator"]
    end

    subgraph "mitmproxy.proxy.tunnel"
        TL["TunnelLayer"] -->|wraps| TN["tunnel_connection"]
        TL -->|manages| CL["child_layer"]
    end

    subgraph "mitmproxy.proxy.layers"
        HL["HttpLayer"] -- inherits --- L
        DL["DNSLayer"] -- inherits --- L
    end

    TL -- inherits --- L
```
Sources:
- [mitmproxy/proxy/layer.py:44-127]()
- [mitmproxy/proxy/tunnel.py:21-50]()
- [mitmproxy/proxy/layers/__init__.py:1-12]()

For detailed documentation on protocol detection, the layer state machine, and the tunnel abstraction, see [Protocol Detection and Layer Selection](#3.2).

## TLS and Certificate Management

TLS interception, certificate generation via `CertStore`, ALPN negotiation, and cipher configuration are managed through the `TlsConfig` addon and TLS layers [mitmproxy/proxy/layers/__init__.py:9-10](). Mitmproxy generates on-the-fly leaf certificates matching client SNI indications to seamlessly decrypt secure connections.

For detailed information, see [TLS and Certificate Management](#3.3).

## HTTP Protocol Support

Mitmproxy supports HTTP/1.x, HTTP/2, and HTTP/3 via dedicated protocol handlers encapsulated in `HttpLayer` [mitmproxy/proxy/layers/__init__.py:3](). It handles connection management, request/response streaming, body size limits, and header rewriting options.

For detailed information, see [HTTP Protocol Support](#3.4).

## DNS Resolution and DNS Layer

DNS proxying and message manipulation are handled via the `DnsResolver` addon and the `DNSLayer` [mitmproxy/proxy/layers/__init__.py:2](). This allows mitmproxy to intercept, resolve, or spoof DNS queries over UDP and TCP.

For detailed information, see [DNS Resolution and DNS Layer](#3.5).

---

# Page: Proxy Server and Connection Handling

# Proxy Server and Connection Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addons/proxyserver.py](mitmproxy/addons/proxyserver.py)
- [mitmproxy/net/check.py](mitmproxy/net/check.py)
- [mitmproxy/net/server_spec.py](mitmproxy/net/server_spec.py)
- [mitmproxy/platform/__init__.py](mitmproxy/platform/__init__.py)
- [mitmproxy/platform/linux.py](mitmproxy/platform/linux.py)
- [mitmproxy/platform/osx.py](mitmproxy/platform/osx.py)
- [mitmproxy/platform/pf.py](mitmproxy/platform/pf.py)
- [mitmproxy/proxy/mode_servers.py](mitmproxy/proxy/mode_servers.py)
- [mitmproxy/proxy/mode_specs.py](mitmproxy/proxy/mode_specs.py)
- [mitmproxy/proxy/server.py](mitmproxy/proxy/server.py)
- [test/mitmproxy/addons/test_proxyserver.py](test/mitmproxy/addons/test_proxyserver.py)
- [test/mitmproxy/data/pf01](test/mitmproxy/data/pf01)
- [test/mitmproxy/net/test_check.py](test/mitmproxy/net/test_check.py)
- [test/mitmproxy/net/test_server_spec.py](test/mitmproxy/net/test_server_spec.py)
- [test/mitmproxy/platform/test_pf.py](test/mitmproxy/platform/test_pf.py)
- [test/mitmproxy/proxy/test_mode_servers.py](test/mitmproxy/proxy/test_mode_servers.py)
- [test/mitmproxy/proxy/test_mode_specs.py](test/mitmproxy/proxy/test_mode_specs.py)

</details>



This page documents the proxy server implementation and connection handling in mitmproxy. The proxy server component is responsible for starting and managing proxy servers based on the configured proxy modes, accepting client connections, and handling the lifecycle of those connections through the appropriate protocol layers.

For information about how specific protocols are negotiated and processed, see [Protocol Detection and Layer Selection](#3.2).

## Proxy Server Architecture

The following diagram shows the main components of the proxy server architecture and their relationships:

```mermaid
graph TD
    subgraph "Proxyserver Addon"
        Proxyserver["mitmproxy.addons.proxyserver.Proxyserver"] --> Servers["mitmproxy.addons.proxyserver.Servers"]
        Proxyserver --> connections["connections: dict[tuple|str, ProxyConnectionHandler]"]
    end
    
    subgraph "Server Instances"
        Servers --> ServerInstance["mitmproxy.proxy.mode_servers.ServerInstance"]
        ServerInstance --> AsyncioServerInstance["mitmproxy.proxy.mode_servers.AsyncioServerInstance"]
        AsyncioServerInstance --> RegularInstance["mitmproxy.proxy.mode_servers.RegularInstance"]
        AsyncioServerInstance --> TransparentInstance["mitmproxy.proxy.mode_servers.TransparentInstance"]
        AsyncioServerInstance --> ReverseInstance["mitmproxy.proxy.mode_servers.ReverseInstance"]
        AsyncioServerInstance --> Socks5Instance["mitmproxy.proxy.mode_servers.Socks5Instance"]
        AsyncioServerInstance --> DnsInstance["mitmproxy.proxy.mode_servers.DnsInstance"]
        ServerInstance --> WireGuardServerInstance["mitmproxy.proxy.mode_servers.WireGuardServerInstance"]
        ServerInstance --> LocalRedirectorInstance["mitmproxy.proxy.mode_servers.LocalRedirectorInstance"]
        ServerInstance --> TunInstance["mitmproxy.proxy.mode_servers.TunInstance"]
    end
    
    subgraph "Connection Handling"
        connections --> ProxyConnectionHandler["mitmproxy.proxy.mode_servers.ProxyConnectionHandler"]
        ProxyConnectionHandler --> LiveConnectionHandler["mitmproxy.proxy.server.LiveConnectionHandler"]
        LiveConnectionHandler --> ConnectionHandler["mitmproxy.proxy.server.ConnectionHandler"]
        ConnectionHandler --> transports["transports: MutableMapping[Connection, ConnectionIO]"]
        ConnectionHandler --> TimeoutWatchdog["mitmproxy.proxy.server.TimeoutWatchdog"]
        ConnectionHandler --> Layer["mitmproxy.proxy.layer.Layer"]
    end
    
    subgraph "Proxy Modes"
        ProxyMode["mitmproxy.proxy.mode_specs.ProxyMode"] --> RegularMode["mitmproxy.proxy.mode_specs.RegularMode"]
        ProxyMode --> TransparentMode["mitmproxy.proxy.mode_specs.TransparentMode"]
        ProxyMode --> UpstreamMode["mitmproxy.proxy.mode_specs.UpstreamMode"]
        ProxyMode --> ReverseMode["mitmproxy.proxy.mode_specs.ReverseMode"]
        ProxyMode --> Socks5Mode["mitmproxy.proxy.mode_specs.Socks5Mode"]
        ProxyMode --> DnsMode["mitmproxy.proxy.mode_specs.DnsMode"]
        ProxyMode --> WireGuardMode["mitmproxy.proxy.mode_specs.WireGuardMode"]
        ProxyMode --> LocalMode["mitmproxy.proxy.mode_specs.LocalMode"]
        ProxyMode --> TunMode["mitmproxy.proxy.mode_specs.TunMode"]
    end
    
    ServerInstance --> ProxyMode
    ProxyConnectionHandler --> ServerManager["mitmproxy.proxy.mode_servers.ServerManager"]
    Proxyserver -.-> ServerManager
```

Sources: [mitmproxy/addons/proxyserver.py:113-143](), [mitmproxy/proxy/mode_servers.py:91-147](), [mitmproxy/proxy/server.py:98-130](), [mitmproxy/proxy/mode_servers.py:81-90]()

## Proxyserver Addon

The `Proxyserver` class is the central addon that manages the proxy server lifecycle. It implements the `ServerManager` protocol and is responsible for:

1. Starting and stopping proxy servers based on configured modes [mitmproxy/addons/proxyserver.py:55-99]().
2. Managing the connection registry in `self.connections` [mitmproxy/addons/proxyserver.py:118-125]().
3. Handling message injection into flows (TCP, UDP, WebSocket) [mitmproxy/addons/proxyserver.py:31-33]().
4. Providing connection statistics via the `proxyserver.active_connections` command [mitmproxy/addons/proxyserver.py:132-134]().

```mermaid
classDiagram
    class Proxyserver {
        +connections: dict
        +servers: Servers
        +is_running: bool
        +_connect_addr: Address
        +register_connection(connection_id, handler)
        +active_connections(): int
    }
    
    class Servers {
        +changed: AsyncSignal
        +_instances: dict[ProxyMode, ServerInstance]
        +_lock: asyncio.Lock
        +_manager: ServerManager
        +is_updating: bool
        +update(modes): bool
    }
    
    class ServerManager {
        <<interface>>
        +connections: dict
        +register_connection(connection_id, handler)
    }
    
    Proxyserver --|> ServerManager
    Proxyserver *-- Servers : has
```

Sources: [mitmproxy/addons/proxyserver.py:44-112](), [mitmproxy/addons/proxyserver.py:113-145](), [mitmproxy/proxy/mode_servers.py:81-90]()

The `Servers` class manages a collection of `ServerInstance` objects [mitmproxy/addons/proxyserver.py:44-50](). Key methods include:

- `update(modes)`: Updates the set of running servers to match the specified modes, starting new servers and stopping removed ones using `asyncio.gather` [mitmproxy/addons/proxyserver.py:55-99]().
- `__getitem__(mode)`: Allows accessing server instances by mode string or spec [mitmproxy/addons/proxyserver.py:107-112]().

The `register_connection()` method provides a context manager that registers a connection handler when a new client connects and removes it when the connection terminates [mitmproxy/addons/proxyserver.py:136-145]().

Sources: [mitmproxy/addons/proxyserver.py:44-112](), [mitmproxy/addons/proxyserver.py:113-145](), [mitmproxy/proxy/mode_servers.py:81-90]()

## Server Instances and Mode Specifications

The `ServerInstance` class hierarchy represents the different types of proxy servers that can be instantiated:

```mermaid
classDiagram
    class ServerInstance {
        +mode: ProxyMode
        +manager: ServerManager
        +last_exception: Exception
        +is_running: bool
        +listen_addrs: tuple
        +make(mode, manager): ServerInstance
        +make_top_layer(context): Layer
        +start(): void
        +stop(): void
    }
    
    ServerInstance <|-- WireGuardServerInstance
    ServerInstance <|-- LocalRedirectorInstance
    ServerInstance <|-- TunInstance
```

Sources: [mitmproxy/proxy/mode_servers.py:91-174]()

Server instances are created using the `ServerInstance.make()` factory method, which takes a `ProxyMode` object and returns the appropriate `ServerInstance` subclass [mitmproxy/proxy/mode_servers.py:110-122](). Each subclass overrides `make_top_layer()` to provide mode-specific protocol layers [mitmproxy/proxy/mode_servers.py:171-173](). For example, `RegularInstance` creates a layer stack starting with protocol detection [mitmproxy/proxy/mode_servers.py:196-197]().

Proxy modes are defined using the `ProxyMode` class hierarchy:

```mermaid
classDiagram
    class ProxyMode {
        +full_spec: str
        +data: str
        +custom_listen_host: str
        +custom_listen_port: int
        +type_name: str
        +description: str
        +transport_protocol: Literal["tcp", "udp", "both"]
        +parse(spec): ProxyMode
        +listen_host(default): str
        +listen_port(default): int
    }
    
    ProxyMode <|-- RegularMode
    ProxyMode <|-- TransparentMode
    ProxyMode <|-- UpstreamMode
    ProxyMode <|-- ReverseMode
    ProxyMode <|-- Socks5Mode
    ProxyMode <|-- DnsMode
    ProxyMode <|-- WireGuardMode
    ProxyMode <|-- LocalMode
    ProxyMode <|-- TunMode
```

Sources: [mitmproxy/proxy/mode_specs.py:46-175](), [mitmproxy/proxy/mode_specs.py:187-324]()

Proxy modes are specified using a string syntax: `mode [: mode_configuration] @ [listen_addr:]listen_port` [mitmproxy/proxy/mode_specs.py:5-7]().
- `regular`: HTTP(S) proxy on port 8080 [mitmproxy/proxy/mode_specs.py:189-195]().
- `transparent`: Transparent proxy using platform-specific original destination lookup [mitmproxy/proxy/mode_specs.py:199-206]().
- `wireguard`: Spawns a WireGuard server using `mitmproxy_rs` [mitmproxy/proxy/mode_specs.py:46-60]() (see also `WireGuardServerInstance` in [mitmproxy/proxy/mode_servers.py:18-18]()).
- `socks5`: SOCKSv5 proxy [mitmproxy/proxy/mode_specs.py:46-60]().

Sources: [mitmproxy/proxy/mode_servers.py:91-147](), [mitmproxy/proxy/mode_specs.py:46-175](), [mitmproxy/proxy/mode_specs.py:187-324]()

## Connection Handling

Connection handling is managed through a hierarchy of handler classes:

```mermaid
classDiagram
    class ConnectionHandler {
        +transports: MutableMapping[Connection, ConnectionIO]
        +timeout_watchdog: TimeoutWatchdog
        +client: Client
        +layer: Layer
        +handle_client(): void
        +open_connection(command): void
        +handle_connection(connection): void
        +server_event(event): void
    }
    
    class LiveConnectionHandler {
        +__init__(reader, writer, options, mode): void
    }
    
    class ProxyConnectionHandler {
        +master: Master
        +handle_hook(hook): void
    }
    
    ConnectionHandler <|-- LiveConnectionHandler
    LiveConnectionHandler <|-- ProxyConnectionHandler
    
    class TimeoutWatchdog {
        +last_activity: float
        +timeout: int
        +can_timeout: Event
        +register_activity(): void
        +watch(): void
        +disarm(): contextmanager
    }
    
    class ConnectionIO {
        +handler: Task
        +reader: StreamReader|Stream
        +writer: StreamWriter|Stream
    }
    
    ConnectionHandler *-- TimeoutWatchdog
    ConnectionHandler *-- "many" ConnectionIO
```

Sources: [mitmproxy/proxy/server.py:50-130](), [mitmproxy/proxy/mode_servers.py:61-76]()

The `ConnectionHandler` class is responsible for the lifecycle of both client and server connections [mitmproxy/proxy/server.py:98-126](). Key methods include:

- `handle_client()`: Entry point for handling a client connection, setting up the timeout watchdog and initial layer [mitmproxy/proxy/server.py:127-181](). It triggers the `ClientConnectedHook` [mitmproxy/proxy/server.py:140]().
- `open_connection()`: Opens an upstream connection to a server, handling hooks like `ServerConnectionHookData` [mitmproxy/proxy/server.py:182-243]().
- `handle_connection()`: Continuous loop reading data from a specific connection and feeding it into the layer stack as events [mitmproxy/proxy/server.py:378-435]().
- `server_event()`: Processes events (like `Start`, `DataReceived`) through the `layer` and executes the resulting `commands` [mitmproxy/proxy/server.py:437-464]().

Sources: [mitmproxy/proxy/server.py:98-181](), [mitmproxy/proxy/server.py:378-464](), [mitmproxy/proxy/mode_servers.py:61-76]()

## Connection Lifecycle and Event Flow

The connection lifecycle is event-driven. Events represent IO actions passed to layers, while commands are actions requested by layers [mitmproxy/proxy/server.py:1-8]().

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant PCH as "mitmproxy.proxy.mode_servers.ProxyConnectionHandler"
    participant Layer as "mitmproxy.proxy.layer.Layer"
    
    Client->>PCH: Connect
    activate PCH
    PCH->>PCH: "handle_client()"
    PCH->>Layer: "mitmproxy.proxy.events.Start()"
    
    alt Layer requests server connection
        Layer->>PCH: "mitmproxy.proxy.commands.OpenConnection"
        PCH->>Server: Connect
        activate Server
    end
    
    loop Data exchange
        Client->>PCH: Send data
        PCH->>Layer: "mitmproxy.proxy.events.DataReceived"
        Layer->>PCH: "mitmproxy.proxy.commands.SendData"
        PCH->>Server: Forward data
        
        Server->>PCH: Send response
        PCH->>Layer: "mitmproxy.proxy.events.DataReceived"
        Layer->>PCH: "mitmproxy.proxy.commands.SendData"
        PCH->>Client: Forward response
    end
    
    Client->>PCH: Close connection
    PCH->>Layer: "mitmproxy.proxy.events.ConnectionClosed"
    
    alt Layer closes server connection
        Layer->>PCH: "mitmproxy.proxy.commands.CloseConnection"
        PCH->>Server: Close connection
        deactivate Server
    end
    
    deactivate PCH
```

Sources: [mitmproxy/proxy/server.py:127-181](), [mitmproxy/proxy/server.py:437-464]()

The `server_event()` method handles the recursion of events and commands, ensuring that if a command execution produces a new event (like `OpenConnectionCompleted`), it is immediately fed back into the layer [mitmproxy/proxy/server.py:437-464]().

Sources: [mitmproxy/proxy/server.py:127-181](), [mitmproxy/proxy/server.py:437-464]()

## Timeout Management

Connections are closed after inactivity using `TimeoutWatchdog` [mitmproxy/proxy/server.py:50-90]().

- **TCP Timeout**: Configurable via `options.tcp_timeout` [mitmproxy/proxy/server.py:117]().
- **UDP Timeout**: Hardcoded to 20 seconds (`UDP_TIMEOUT`) [mitmproxy/proxy/server.py:47]().

The `disarm()` context manager is used to prevent timeouts during blocking operations like addon hooks [mitmproxy/proxy/server.py:78-89](). This is used in `ProxyConnectionHandler.handle_hook` to ensure slow addons don't cause connection drops while waiting for a response [mitmproxy/proxy/mode_servers.py:69-76]().

Sources: [mitmproxy/proxy/server.py:50-90](), [mitmproxy/proxy/mode_servers.py:69-76]()

## Message Injection

`Proxyserver` allows injecting messages into live connections:

- `inject_tcp(flow, to_client, message)`: Injects data into a `TCPFlow` using `TcpMessageInjected` [mitmproxy/addons/proxyserver.py:31-31]().
- `inject_udp(flow, to_client, message)`: Injects data into a `UDPFlow` using `UdpMessageInjected` [mitmproxy/addons/proxyserver.py:32-32]().
- `inject_websocket(flow, to_client, message, is_text)`: Injects a frame into a `WebSocketFlow` using `WebSocketMessageInjected` [mitmproxy/addons/proxyserver.py:33-33]().

These methods use `self.connections` to find the active `ProxyConnectionHandler` and call `inject_event` which passes the event to `server_event` [mitmproxy/addons/proxyserver.py:118-125]().

Sources: [mitmproxy/addons/proxyserver.py:31-37](), [mitmproxy/addons/proxyserver.py:113-145]()

## Options and Configuration

`Proxyserver` registers several core options during `load()` [mitmproxy/addons/proxyserver.py:146-192]():

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `connection_strategy` | str | `eager` | When to establish upstream connections (`eager` vs `lazy`) [mitmproxy/addons/proxyserver.py:155-163](). |
| `stream_large_bodies` | str | `None` | Threshold for streaming request/response bodies [mitmproxy/addons/proxyserver.py:165-174](). |
| `body_size_limit` | str | `None` | Byte size limit for HTTP bodies [mitmproxy/addons/proxyserver.py:176-183](). |
| `keep_host_header` | bool | `False` | Prevents host header rewriting in reverse proxy mode [mitmproxy/addons/proxyserver.py:185-192](). |

Sources: [mitmproxy/addons/proxyserver.py:146-193]()

---

# Page: Protocol Detection and Layer Selection

# Protocol Detection and Layer Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addons/next_layer.py](mitmproxy/addons/next_layer.py)
- [mitmproxy/proxy/commands.py](mitmproxy/proxy/commands.py)
- [mitmproxy/proxy/context.py](mitmproxy/proxy/context.py)
- [mitmproxy/proxy/events.py](mitmproxy/proxy/events.py)
- [mitmproxy/proxy/layer.py](mitmproxy/proxy/layer.py)
- [mitmproxy/proxy/layers/modes.py](mitmproxy/proxy/layers/modes.py)
- [mitmproxy/proxy/tunnel.py](mitmproxy/proxy/tunnel.py)
- [test/mitmproxy/addons/test_next_layer.py](test/mitmproxy/addons/test_next_layer.py)
- [test/mitmproxy/proxy/layers/test_modes.py](test/mitmproxy/proxy/layers/test_modes.py)
- [test/mitmproxy/proxy/test_commands.py](test/mitmproxy/proxy/test_commands.py)
- [test/mitmproxy/proxy/test_events.py](test/mitmproxy/proxy/test_events.py)
- [test/mitmproxy/proxy/test_layer.py](test/mitmproxy/proxy/test_layer.py)
- [test/mitmproxy/proxy/test_tunnel.py](test/mitmproxy/proxy/test_tunnel.py)
- [test/mitmproxy/test_hooks.py](test/mitmproxy/test_hooks.py)

</details>



This page explains the `NextLayer` addon, which is responsible for detecting network protocols from initial connection bytes and selecting the appropriate protocol layer to handle each connection. The addon acts as the core decision-making component that routes connections through mitmproxy's protocol stack.

## NextLayer Addon Overview

The `NextLayer` addon is invoked whenever a protocol layer needs to delegate to a child layer but doesn't know which protocol comes next. It inspects the initial bytes from the connection, along with contextual information like proxy mode and configuration options, to select the appropriate protocol layer [mitmproxy/addons/next_layer.py:1-16]().

### Role in Connection Flow

```mermaid
graph TD
    ProxyServer["ProxyServerAddon"] --> ConnectionHandler["ProxyConnectionHandler"]
    ConnectionHandler --> ModeLayer["ModeLayer"]
    
    ModeLayer --> |"yields layer.NextLayer(context)"| NextLayerObject["NextLayerObject"]
    NextLayerObject --> |"triggers NextLayerHook"| NextLayerAddon["NextLayerAddon"]
    
    NextLayerAddon --> |"sets nextlayer.layer"| LayerDecision["SelectedLayer"]
    
    LayerDecision --> ChildProcess["ChildLayerProcessesData"]
```

Sources: [mitmproxy/addons/next_layer.py:1-16](), [mitmproxy/proxy/layers/modes.py:24-38](), [mitmproxy/proxy/layers/modes.py:65-88](), [mitmproxy/proxy/layer.py:131-159]()

### NextLayer Class Structure

The `NextLayer` addon class maintains configuration state and implements the main decision logic:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `ignore_hosts` | `Sequence[re.Pattern]` | Compiled regex patterns for hosts to ignore [mitmproxy/addons/next_layer.py:79-79]() |
| `allow_hosts` | `Sequence[re.Pattern]` | Compiled regex patterns for allowed hosts [mitmproxy/addons/next_layer.py:80-80]() |
| `tcp_hosts` | `Sequence[re.Pattern]` | Hosts that should use raw TCP passthrough [mitmproxy/addons/next_layer.py:81-81]() |
| `udp_hosts` | `Sequence[re.Pattern]` | Hosts that should use raw UDP passthrough [mitmproxy/addons/next_layer.py:82-82]() |

| Method | Purpose |
|--------|---------|
| `configure(updated)` | Compiles regex patterns from options when configuration changes [mitmproxy/addons/next_layer.py:84-99]() |
| `next_layer(nextlayer)` | Hook invoked to determine next layer; calls `_next_layer()` [mitmproxy/addons/next_layer.py:101-113]() |
| `_next_layer(context, data_client, data_server)` | Main decision logic for layer selection [mitmproxy/addons/next_layer.py:115-196]() |

Sources: [mitmproxy/addons/next_layer.py:78-196]()

---

## Protocol Detection from Initial Bytes

The `_next_layer()` method is called with the connection context and any available data from the client and server. It examines this data to detect the protocol being used.

### Detection Order and Logic

```mermaid
flowchart TD
    Start["NextLayer._next_layer()"] --> CheckIgnore["Step 1: _ignore_connection()<br/>Check ignore_hosts/allow_hosts"]
    
    CheckIgnore --> |"ignored=True"| IgnoredLayer["Return TCPLayer or UDPLayer<br/>with ignore=True"]
    CheckIgnore --> |"ignored=False"| CheckMode["Step 2: Check stack_match()<br/>for proxy mode"]
    
    CheckMode --> |"ReverseProxy"| ReverseSetup["_setup_reverse_proxy()<br/>Configure based on ReverseMode spec"]
    CheckMode --> |"HttpProxy or<br/>HttpUpstreamProxy"| HttpProxySetup["_setup_explicit_http_proxy()"]
    CheckMode --> |"Other modes"| CheckSecurity["Step 3: Check for<br/>security protocols"]
    
    CheckSecurity --> |"starts_like_tls_record()<br/>or starts_like_dtls_record()"| TLSLayer["Return ServerTLSLayer<br/>+ ClientTLSLayer"]
    CheckSecurity --> |"_starts_like_quic()"| QUICLayer["Return ServerQuicLayer<br/>+ ClientQuicLayer"]
    CheckSecurity --> |"No security protocol"| CheckHosts["Step 4: Check tcp_hosts<br/>or udp_hosts config"]
    
    CheckHosts --> |"Match in<br/>tcp_hosts"| RawTCP["Return TCPLayer"]
    CheckHosts --> |"Match in<br/>udp_hosts"| RawUDP["Return UDPLayer"]
    CheckHosts --> |"No match"| CheckApp["Step 5: Application<br/>protocol detection"]
    
    CheckApp --> |"context.client.alpn<br/>in HTTP_ALPNS"| HttpALPN["Return HttpLayer<br/>(transparent mode)"]
    CheckApp --> |"port 53 or 5353"| DNS["Return DNSLayer"]
    CheckApp --> |"UDP protocol"| UDPFallback["Return UDPLayer"]
    CheckApp --> |"TCP: default"| HttpFallback["Return HttpLayer"]
```

Sources: [mitmproxy/addons/next_layer.py:115-196]()

### Protocol Detection Heuristics

- **TLS/DTLS Detection**: Uses `starts_like_tls_record()` and `starts_like_dtls_record()` to check if data begins with a valid TLS or DTLS record header [mitmproxy/addons/next_layer.py:30-31](), [mitmproxy/addons/next_layer.py:144-153]().
- **QUIC Detection**: The `_starts_like_quic()` function identifies QUIC by inspecting packet headers and minimum packet size thresholds [mitmproxy/addons/next_layer.py:155-158]().
- **Incomplete Data (`NeedsMoreData`)**: If the initial buffer lacks enough bytes to make a definitive protocol determination, the addon raises `NeedsMoreData` to defer the decision until more bytes arrive [mitmproxy/addons/next_layer.py:74-77]().

Sources: [mitmproxy/addons/next_layer.py:30-31](), [mitmproxy/addons/next_layer.py:74-77](), [mitmproxy/addons/next_layer.py:144-158]()

---

## Layer Selection for Proxy Modes

The `NextLayer` addon uses the `stack_match()` helper function [mitmproxy/addons/next_layer.py:63-71]() to check the current protocol stack and determine special handling for different proxy modes defined in [mitmproxy/proxy/layers/modes.py]().

### Reverse Proxy Mode Layer Setup

The `ReverseProxy` layer configures the server address and delegates to `NextLayer` based on the configured scheme [mitmproxy/proxy/layers/modes.py:65-88]().

| Scheme | Server-side Layer | Client-side Layer | Application Layer |
|--------|-------------------|-------------------|-------------------|
| `http` | None | `ClientTLSLayer` if TLS detected | `HttpLayer` |
| `https` (TCP) | `ServerTLSLayer` | `ClientTLSLayer` if TLS detected | `HttpLayer` |
| `https` (UDP) | `ServerQuicLayer` | `ClientQuicLayer` | `HttpLayer` |
| `tcp` | None | `ClientTLSLayer` if TLS detected | `TCPLayer` |
| `tls` | `ServerTLSLayer` | `ClientTLSLayer` if TLS detected | `TCPLayer` |
| `udp` | None | `ClientTLSLayer` if DTLS detected | `UDPLayer` |
| `dtls` | `ServerTLSLayer` | `ClientTLSLayer` if DTLS detected | `UDPLayer` |
| `dns` | None | None | `DNSLayer` |
| `http3` | `ServerQuicLayer` | `ClientQuicLayer` | `HttpLayer` |
| `quic` | `ServerQuicLayer` | `ClientQuicLayer` | `RawQuicLayer` |

Sources: [mitmproxy/proxy/layers/modes.py:65-88]()

### Explicit HTTP and SOCKS5 Proxy Modes

- **`HttpProxy` / `HttpUpstreamProxy`**: These layers immediately delegate to `NextLayer` after handling the client handshake or proxy CONNECT requests [mitmproxy/proxy/layers/modes.py:24-38]().
- **`Socks5Proxy`**: Manages the SOCKS5 greeting, optional authentication via `Socks5AuthHook`, and command parsing before establishing connection routing [mitmproxy/proxy/layers/modes.py:133-198]().

Sources: [mitmproxy/proxy/layers/modes.py:24-38](), [mitmproxy/proxy/layers/modes.py:133-198]()

---

## Tunnel Abstraction and Sans-IO Design

Protocol layers and tunneling utilities follow a strict "Sans-IO" design where protocol handling logic is completely decoupled from network socket I/O using `events.Event` [mitmproxy/proxy/events.py:20-33]() and `commands.Command` [mitmproxy/proxy/commands.py:23-45]().

### TunnelLayer Abstraction

The `TunnelLayer` class simplifies the implementation of tunneling protocols such as SOCKS, upstream HTTP proxies, or TLS [mitmproxy/proxy/tunnel.py:21-25](). It manages an "outer" `tunnel_connection` (providing tunnel protocol I/O) and an "inner" `conn` (providing data I/O) through explicit `TunnelState` transitions [mitmproxy/proxy/tunnel.py:14-53]().

### Concept to Code Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Decision["LayerSelection"]
        Detection["ProtocolDetection"]
        Tunnel["TunnelingAbstraction"]
    end

    subgraph "CodeEntitySpace"
        Decision --- NextLayerAddon["NextLayer<br/>(mitmproxy/addons/next_layer.py)"]
        Detection --- StartsLikeTLS["starts_like_tls_record<br/>(mitmproxy/net/tls.py)"]
        Detection --- StackMatch["stack_match<br/>(mitmproxy/addons/next_layer.py)"]
        Tunnel --- TunnelLayer["TunnelLayer<br/>(mitmproxy/proxy/tunnel.py)"]
        Tunnel --- HttpUpstreamProxy["HttpUpstreamProxy<br/>(mitmproxy/proxy/layers/modes.py)"]
    end
```

Sources: [mitmproxy/proxy/tunnel.py:21-53](), [mitmproxy/addons/next_layer.py:63-71](), [mitmproxy/proxy/layers/modes.py:32-38]()

---

# Page: TLS and Certificate Management

# TLS and Certificate Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/contrib/tls_passthrough.py](examples/contrib/tls_passthrough.py)
- [mitmproxy/addons/tlsconfig.py](mitmproxy/addons/tlsconfig.py)
- [mitmproxy/certs.py](mitmproxy/certs.py)
- [mitmproxy/contrib/kaitaistruct/dtls_client_hello.py](mitmproxy/contrib/kaitaistruct/dtls_client_hello.py)
- [mitmproxy/net/tls.py](mitmproxy/net/tls.py)
- [mitmproxy/proxy/layers/tls.py](mitmproxy/proxy/layers/tls.py)
- [mitmproxy/tls.py](mitmproxy/tls.py)
- [test/mitmproxy/addons/test_tlsconfig.py](test/mitmproxy/addons/test_tlsconfig.py)
- [test/mitmproxy/net/data/verificationcerts/9da13359.0](test/mitmproxy/net/data/verificationcerts/9da13359.0)
- [test/mitmproxy/net/data/verificationcerts/generate.py](test/mitmproxy/net/data/verificationcerts/generate.py)
- [test/mitmproxy/net/data/verificationcerts/self-signed.crt](test/mitmproxy/net/data/verificationcerts/self-signed.crt)
- [test/mitmproxy/net/data/verificationcerts/self-signed.key](test/mitmproxy/net/data/verificationcerts/self-signed.key)
- [test/mitmproxy/net/data/verificationcerts/trusted-leaf.crt](test/mitmproxy/net/data/verificationcerts/trusted-leaf.crt)
- [test/mitmproxy/net/data/verificationcerts/trusted-leaf.key](test/mitmproxy/net/data/verificationcerts/trusted-leaf.key)
- [test/mitmproxy/net/data/verificationcerts/trusted-root.crt](test/mitmproxy/net/data/verificationcerts/trusted-root.crt)
- [test/mitmproxy/net/data/verificationcerts/trusted-root.key](test/mitmproxy/net/data/verificationcerts/trusted-root.key)
- [test/mitmproxy/net/data/verificationcerts/trusted-root.srl](test/mitmproxy/net/data/verificationcerts/trusted-root.srl)
- [test/mitmproxy/net/test_tls.py](test/mitmproxy/net/test_tls.py)
- [test/mitmproxy/proxy/layers/test_tls.py](test/mitmproxy/proxy/layers/test_tls.py)
- [test/mitmproxy/proxy/tutils.py](test/mitmproxy/proxy/tutils.py)
- [test/mitmproxy/test_certs.py](test/mitmproxy/test_certs.py)
- [test/mitmproxy/test_tls.py](test/mitmproxy/test_tls.py)
- [web/src/js/ducks/_options_gen.ts](web/src/js/ducks/_options_gen.ts)

</details>



This document covers TLS interception, certificate generation via `CertStore`, ALPN negotiation, and the `TlsConfig` addon. It explains how mitmproxy acts as a man-in-the-middle for HTTPS/DTLS connections by dynamically generating certificates and managing TLS handshakes with both clients and servers.

For information about the protocol detection that precedes TLS establishment, see [Protocol Detection and Layer Selection](3.2). For HTTP-specific functionality after TLS is established, see [HTTP Protocol Support](3.4).

---

## Overview

Mitmproxy intercepts encrypted traffic by establishing two separate security contexts: one with the client and one with the server. To accomplish this, it dynamically generates certificates that mimic the upstream server's certificate while being signed by mitmproxy's own Certificate Authority (CA). The TLS subsystem consists of:

- **Certificate Store** (`mitmproxy/certs.py`): In-memory storage and dynamic generation of certificates.
- **TlsConfig Addon** (`mitmproxy/addons/tlsconfig.py`): Configuration management and certificate selection.
- **TLS Protocol Layers** (`mitmproxy/proxy/layers/tls.py`): Protocol layer implementations for TLS and DTLS handshakes.
- **Low-level TLS Utilities** (`mitmproxy/net/tls.py`): OpenSSL context creation and cipher management.

Sources: [mitmproxy/certs.py](), [mitmproxy/addons/tlsconfig.py](), [mitmproxy/proxy/layers/tls.py](), [mitmproxy/net/tls.py]()

---

## Certificate Store Architecture

### Certificate Store Components

Title: Certificate Store Component Architecture

```mermaid
graph TB
    subgraph "CA Setup mitmproxy/certs.py"
        CA["Cert default_ca"]
        CAKey["RSAPrivateKey default_privatekey"]
        CRL["bytes default_crl"]
        DH["DHParams dhparams"]
    end
    
    subgraph "Cache Management"
        CertCache["dict TCertId CertStoreEntry certs"]
        ExpireQueue["list CertStoreEntry expire_queue"]
    end
    
    subgraph "CertStoreEntry mitmproxy/certs.py"
        CertObj["Cert cert"]
        PrivKey["RSAPrivateKey privatekey"]
        ChainFile["Path | None chain_file"]
        ChainCerts["list Cert chain_certs"]
    end
    
    CertStore["CertStore mitmproxy/certs.py"]
    
    CertStore --> CA
    CertStore --> CAKey
    CertStore --> CRL
    CertStore --> DH
    CertStore --> CertCache
    CertStore --> ExpireQueue
    
    CertCache -.-> CertStoreEntry
```

**CertStore Structure and Lifecycle**

The `CertStore` class [mitmproxy/certs.py:426-709]() maintains an in-memory cache of dynamically generated certificates. Key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `default_ca` | `Cert` | The mitmproxy CA certificate used to sign generated certificates. |
| `default_privatekey` | `RSAPrivateKey` | CA's private key for signing. |
| `default_crl` | `bytes` | DER-encoded Certificate Revocation List. |
| `dhparams` | `DHParams` | Diffie-Hellman parameters for key exchange. |
| `certs` | `dict[TCertId, CertStoreEntry]` | Cache mapping certificate identifiers to entries. |
| `expire_queue` | `list[CertStoreEntry]` | LRU queue for cache eviction (cap: 100 entries). |

Sources: [mitmproxy/certs.py:426-464](), [mitmproxy/certs.py:411-424]()

### Certificate Lookup and Generation Flow

The `CertStore.get_cert()` method [mitmproxy/certs.py:661-708]() searches for certificates using multiple strategies:

1. **Common Name matching**: Direct lookup by `cn`.
2. **Wildcard matching**: Asterisk forms like `*.example.com`, `*.com`.
3. **SAN matching**: Check all Subject Alternative Names.
4. **Catch-all**: Matches against `"*"` for custom certificates.
5. **Dynamic generation**: If no match found, generates a new certificate via `dummy_cert` [mitmproxy/certs.py:310-384]().

**Asterisk Forms**: The `asterisk_forms()` method [mitmproxy/certs.py:644-659]() converts `subdomain.example.com` into `["subdomain.example.com", "*.example.com", "*.com"]` for wildcard matching.

Sources: [mitmproxy/certs.py:661-708](), [mitmproxy/certs.py:644-659](), [mitmproxy/certs.py:310-384]()

### Certificate Generation and Expiry

The `dummy_cert()` function [mitmproxy/certs.py:310-384]() dynamically generates certificates with the following attributes:

- **Validity**: Set from 2 days ago (`CERT_VALIDITY_OFFSET`) to `CERT_EXPIRY` (199 days) into the future [mitmproxy/certs.py:41-44](), [mitmproxy/certs.py:339-341]().
- **Serial**: Randomly generated via `x509.random_serial_number()` [mitmproxy/certs.py:343]().
- **CA Expiry**: The default CA is valid for 10 years (`CA_EXPIRY`) [mitmproxy/certs.py:40]().

Sources: [mitmproxy/certs.py:40-44](), [mitmproxy/certs.py:310-384]()

---

## TlsConfig Addon

The `TlsConfig` addon [mitmproxy/addons/tlsconfig.py:117-654]() is responsible for TLS configuration and integrating the certificate store with the proxy layers.

### Configuration Options

The addon adds several options to the `loader` [mitmproxy/addons/tlsconfig.py:136-203]():

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `tls_version_client_min` | `str` | `TLS1_2` | Minimum TLS version for client connections. |
| `tls_version_client_max` | `str` | `UNBOUNDED` | Maximum TLS version for client connections. |
| `tls_version_server_min` | `str` | `TLS1_2` | Minimum TLS version for server connections. |
| `tls_version_server_max` | `str` | `UNBOUNDED` | Maximum TLS version for server connections. |
| `ciphers_client` | `str \| None` | `None` | Custom cipher list for client. |
| `ciphers_server` | `str \| None` | `None` | Custom cipher list for server. |
| `request_client_cert` | `bool` | `False` | Requests a client certificate for mTLS. |
| `certs` | `list[str]` | `[]` | Custom certificate mappings `[pattern=]path`. |

Sources: [mitmproxy/addons/tlsconfig.py:136-203](), [mitmproxy/net/tls.py:69-70]()

### Cipher Suite Management

The addon uses a default cipher list designed for compatibility [mitmproxy/addons/tlsconfig.py:34-61](). For insecure TLS versions (TLS 1.1 and below), it automatically adds `@SECLEVEL=0` [mitmproxy/addons/tlsconfig.py:66-76]() to satisfy modern OpenSSL requirements.

Sources: [mitmproxy/addons/tlsconfig.py:34-77]()

### ALPN Protocol Negotiation

Title: ALPN Selection Flow

```mermaid
graph TD
    Start["Client Hello ALPN Options"]
    
    Start --> CheckClientALPN{"client_alpn set in AppData?"}
    CheckClientALPN -->|Yes| UseClientALPN["alpn_select_callback returns client_alpn if in options"]
    CheckClientALPN -->|No| CheckServerALPN{"server_alpn available?"}
    
    CheckServerALPN -->|Yes| UseServerALPN["alpn_select_callback returns server_alpn if in options"]
    CheckServerALPN -->|No| CheckHTTP{"Negotiate HTTP?"}
    
    CheckHTTP --> UseHTTP["Iterate options and select from HTTP_ALPNS"]
```

The `alpn_select_callback()` function [mitmproxy/addons/tlsconfig.py:92-114]() determines the protocol for the encrypted stream.

**HTTP ALPN Constants** [mitmproxy/proxy/layers/tls.py:161-164]():
- `HTTP1_ALPNS`: `(b"http/1.1", b"http/1.0", b"http/0.9")`
- `HTTP2_ALPN`: `b"h2"`
- `HTTP3_ALPN`: `b"h3"`
- `HTTP_ALPNS`: `(HTTP3_ALPN, HTTP2_ALPN, *HTTP1_ALPNS)`

Sources: [mitmproxy/addons/tlsconfig.py:92-114](), [mitmproxy/proxy/layers/tls.py:161-164]()

---

## TLS Protocol Layers

### Layer Hierarchy and Data Flow

TLS interception is handled by `ClientTLSLayer` and `ServerTLSLayer` [mitmproxy/proxy/layers/tls.py](). Both inherit from a base `TLSLayer` [mitmproxy/proxy/layers/tls.py:242]() which extends `TunnelLayer` [mitmproxy/proxy/tunnel.py]().

```mermaid
graph TB
    subgraph "Layer Entities mitmproxy/proxy/layers/tls.py"
        ClientTLSLayer["ClientTLSLayer"]
        ServerTLSLayer["ServerTLSLayer"]
        TLSLayer["TLSLayer"]
    end
    
    subgraph "State Objects mitmproxy/tls.py"
        ClientHello["ClientHello"]
        TlsData["TlsData"]
    end
    
    TLSLayer --> ClientTLSLayer
    TLSLayer --> ServerTLSLayer
    
    ClientTLSLayer --"parses"--> ClientHello
    ClientTLSLayer --"triggers"--> TlsStartClientHook
    ServerTLSLayer --"triggers"--> TlsStartServerHook
```

**Handshake Parsing**:
- `parse_client_hello()` [mitmproxy/proxy/layers/tls.py:72-91]() extracts SNI and ALPN from TCP/TLS streams.
- `dtls_parse_client_hello()` [mitmproxy/proxy/layers/tls.py:139-158]() performs the equivalent for UDP/DTLS streams.

Sources: [mitmproxy/proxy/layers/tls.py:242-292](), [mitmproxy/proxy/layers/tls.py:72-91](), [mitmproxy/proxy/layers/tls.py:139-158]()

### Handshake Hooks

Addons can intercept the TLS lifecycle via specific hooks defined in `mitmproxy/proxy/layers/tls.py`:

| Hook Class | Purpose |
|------------|---------|
| `TlsClienthelloHook` | Decides if server TLS is needed first [mitmproxy/proxy/layers/tls.py:171-180](). |
| `TlsStartClientHook` | Initializes the client-side `SSL.Connection` [mitmproxy/proxy/layers/tls.py:183-191](). |
| `TlsStartServerHook` | Initializes the server-side `SSL.Connection` [mitmproxy/proxy/layers/tls.py:195-203](). |
| `TlsEstablishedClientHook` | Signals successful client handshake [mitmproxy/proxy/layers/tls.py:207-211](). |

Sources: [mitmproxy/proxy/layers/tls.py:171-221]()

---

## Low-Level TLS Context Creation

The `mitmproxy.net.tls` module provides the underlying OpenSSL context factory.

### Context Creation Flow

1. **`_create_ssl_context`** [mitmproxy/net/tls.py:149-188](): Sets TLS versions, ciphers, ECDH curves, and the master secret logger.
2. **`create_proxy_server_context`** [mitmproxy/net/tls.py:192-237](): Extends the base context with certificate verification (CA paths) and client certificates for mTLS.
3. **`create_client_proxy_context`** [mitmproxy/net/tls.py:240-292](): Configures the proxy-to-client context, including the `alpn_select_callback` and the generated certificate chain.

**Master Secret Logging**: If `SSLKEYLOGFILE` or `MITMPROXY_SSLKEYLOGFILE` is set, `MasterSecretLogger` [mitmproxy/net/tls.py:114-137]() writes TLS secrets for Wireshark decryption.

Sources: [mitmproxy/net/tls.py:114-146](), [mitmproxy/net/tls.py:149-188](), [mitmproxy/net/tls.py:192-292]()

---

## QUIC and DTLS

Mitmproxy supports QUIC and DTLS interception.

- **DTLS Parsing**: `dtls_parse_client_hello()` [mitmproxy/proxy/layers/tls.py:139-158]() uses `dtls_client_hello.DtlsClientHello` [mitmproxy/tls.py:24-27]() to extract handshake data from UDP packets.
- **ALPN**: QUIC typically negotiates `h3` via ALPN [mitmproxy/proxy/layers/tls.py:163]().
- **Record Detection**: `starts_like_tls_record` [mitmproxy/net/tls.py:83-93]() and `starts_like_dtls_record` [mitmproxy/net/tls.py:96-105]() are used to identify the protocol on the wire.

Sources: [mitmproxy/proxy/layers/tls.py:139-158](), [mitmproxy/tls.py:24-27](), [mitmproxy/net/tls.py:83-105]()

---

## Summary of Certificate Policies

- **Upstream Cert Mode**: Controlled by `upstream_cert` option [mitmproxy/addons/tlsconfig.py:128](). When enabled, mitmproxy fetches the upstream certificate to copy its CN and SANs for the generated leaf certificate.
- **Expiry**: Leaf certificates are valid for 199 days (`CERT_EXPIRY`) [mitmproxy/certs.py:41]() to comply with modern browser requirements (e.g., Apple's 398-day limit).
- **CA Setup**: Mitmproxy generates a unique CA on first run, stored in the configuration directory [mitmproxy/certs.py:445-448]().
- **DH Parameters**: Mitmproxy uses a pre-generated set of DH parameters (`DEFAULT_DHPARAM`) [mitmproxy/certs.py:47-61]() to avoid slow generation on startup.

Sources: [mitmproxy/addons/tlsconfig.py:128](), [mitmproxy/certs.py:41-61](), [mitmproxy/certs.py:445-448]()

---

# Page: HTTP Protocol Support

# HTTP Protocol Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addons/stickyauth.py](mitmproxy/addons/stickyauth.py)
- [mitmproxy/addons/stickycookie.py](mitmproxy/addons/stickycookie.py)
- [mitmproxy/net/encoding.py](mitmproxy/net/encoding.py)
- [mitmproxy/net/http/cookies.py](mitmproxy/net/http/cookies.py)
- [mitmproxy/net/http/http1/__init__.py](mitmproxy/net/http/http1/__init__.py)
- [mitmproxy/net/http/http1/read.py](mitmproxy/net/http/http1/read.py)
- [mitmproxy/net/http/status_codes.py](mitmproxy/net/http/status_codes.py)
- [mitmproxy/net/http/validate.py](mitmproxy/net/http/validate.py)
- [mitmproxy/proxy/layers/http/__init__.py](mitmproxy/proxy/layers/http/__init__.py)
- [mitmproxy/proxy/layers/http/_events.py](mitmproxy/proxy/layers/http/_events.py)
- [mitmproxy/proxy/layers/http/_hooks.py](mitmproxy/proxy/layers/http/_hooks.py)
- [mitmproxy/proxy/layers/http/_http1.py](mitmproxy/proxy/layers/http/_http1.py)
- [mitmproxy/proxy/layers/http/_http2.py](mitmproxy/proxy/layers/http/_http2.py)
- [mitmproxy/proxy/layers/http/_http3.py](mitmproxy/proxy/layers/http/_http3.py)
- [mitmproxy/proxy/layers/http/_http_h2.py](mitmproxy/proxy/layers/http/_http_h2.py)
- [mitmproxy/proxy/layers/http/_http_h3.py](mitmproxy/proxy/layers/http/_http_h3.py)
- [mitmproxy/proxy/layers/http/_upstream_proxy.py](mitmproxy/proxy/layers/http/_upstream_proxy.py)
- [test/mitmproxy/addons/test_stickyauth.py](test/mitmproxy/addons/test_stickyauth.py)
- [test/mitmproxy/addons/test_stickycookie.py](test/mitmproxy/addons/test_stickycookie.py)
- [test/mitmproxy/net/http/http1/test_read.py](test/mitmproxy/net/http/http1/test_read.py)
- [test/mitmproxy/net/http/test_cookies.py](test/mitmproxy/net/http/test_cookies.py)
- [test/mitmproxy/net/http/test_validate.py](test/mitmproxy/net/http/test_validate.py)
- [test/mitmproxy/net/test_encoding.py](test/mitmproxy/net/test_encoding.py)
- [test/mitmproxy/proxy/layers/http/test_http.py](test/mitmproxy/proxy/layers/http/test_http.py)
- [test/mitmproxy/proxy/layers/http/test_http2.py](test/mitmproxy/proxy/layers/http/test_http2.py)
- [test/mitmproxy/proxy/layers/http/test_http3.py](test/mitmproxy/proxy/layers/http/test_http3.py)
- [test/mitmproxy/proxy/layers/http/test_http_fuzz.py](test/mitmproxy/proxy/layers/http/test_http_fuzz.py)
- [test/mitmproxy/proxy/layers/http/test_http_version_interop.py](test/mitmproxy/proxy/layers/http/test_http_version_interop.py)

</details>



This document explains the HTTP layer architecture supporting HTTP/1.x, HTTP/2, and HTTP/3, including `HttpStream` lifecycle and connection management, upstream proxy support, streaming, encoding, cookies, and version interoperability.

## HTTP Protocol Architecture & HttpStream Lifecycle

Mitmproxy implements a layered architecture for handling HTTP traffic. The `HttpLayer` class serves as the main entry point, instantiating `HttpStream` objects for each concurrent request/response exchange within a connection [mitmproxy/proxy/layers/http/__init__.py:159-179](). Protocol-specific connection drivers (`Http1Server`, `Http2Server`, `Http3Server`) handle wire-level framing and feed parsed events into the stream layer.

**HTTP Layer Architecture & Code Entities**

```mermaid
graph TD
    HttpLayer["HttpLayer<br/>(mitmproxy/proxy/layers/http/__init__.py)"] --> |"spawns"| HttpStream["HttpStream<br/>(mitmproxy/proxy/layers/http/__init__.py)"]
    HttpLayer --> |"manages modes"| HTTPMode["HTTPMode enum<br/>(regular, transparent, upstream)"]
    
    subgraph "Server & Client Protocol Layers"
        Http1Connection["Http1Connection<br/>(_http1.py)"]
        Http2Connection["Http2Connection<br/>(_http2.py)"]
        Http3Connection["Http3Connection<br/>(_http3.py)"]
    end
    
    HttpLayer --> Http1Connection
    HttpLayer --> Http2Connection
    HttpLayer --> Http3Connection
    
    Http1Connection --> Http1Server["Http1Server"]
    Http1Connection --> Http1Client["Http1Client"]
    
    Http2Connection --> Http2Server["Http2Server"]
    Http2Connection --> Http2Client["Http2Client"]
    
    Http3Connection --> Http3Server["Http3Server"]
    Http3Connection --> Http3Client["Http3Client"]
```

Sources: [mitmproxy/proxy/layers/http/__init__.py:70-73](), [mitmproxy/proxy/layers/http/__init__.py:159-191](), [mitmproxy/proxy/layers/http/_http1.py:41-56](), [mitmproxy/proxy/layers/http/_http2.py:65-94](), [mitmproxy/proxy/layers/http/_http3.py:46-59]()

The HTTP processing model is event-driven. `HttpStream` maintains separate client and server state machines (`client_state`, `server_state`) [mitmproxy/proxy/layers/http/__init__.py:177-178]() that process incoming events such as `RequestHeaders`, `RequestData`, `ResponseHeaders`, and `ResponseEndOfMessage`, dispatching addon hooks via the master event loop.

**HTTP Request/Response Lifecycle & Event Flow**

```mermaid
sequenceDiagram
    participant Client
    participant HttpStream as "HttpStream<br/>(__init__.py)"
    participant AddonManager as "AddonManager<br/>(Hooks)"
    participant Server
    
    Client->>HttpStream: RequestHeaders
    HttpStream->>AddonManager: HttpRequestHeadersHook
    Note over HttpStream: "state_wait_for_request_headers"
    
    Client->>HttpStream: RequestData / RequestEndOfMessage
    HttpStream->>AddonManager: HttpRequestHook
    HttpStream->>Server: Forward request via GetHttpConnection
    
    Server->>HttpStream: ResponseHeaders
    HttpStream->>AddonManager: HttpResponseHeadersHook
    Note over HttpStream: "state_wait_for_response_headers"
    
    Server->>HttpStream: ResponseData / ResponseEndOfMessage
    HttpStream->>AddonManager: HttpResponseHook
    HttpStream->>Client: Forward response
```

Sources: [mitmproxy/proxy/layers/http/__init__.py:193-295](), [mitmproxy/proxy/layers/http/_hooks.py:7-52]()

Sources: [mitmproxy/proxy/layers/http/__init__.py:70-295](), [mitmproxy/proxy/layers/http/_hooks.py:7-52]()

---

## HTTP/1.x Support

HTTP/1.0 and HTTP/1.1 are supported via `Http1Client` and `Http1Server`, which inherit from the abstract `Http1Connection` base class [mitmproxy/proxy/layers/http/_http1.py:41](). These classes rely on the `h11` library for state machine parsing and buffer management.

**HTTP/1.x Class Structure & Parsing**

```mermaid
graph TD
    HttpConnection["HttpConnection<br/>(_base.py)"] --> Http1Connection["Http1Connection<br/>(_http1.py:41)"]
    
    Http1Connection --> Http1Server["Http1Server<br/>(_http1.py:336)<br/>client-facing"]
    Http1Connection --> Http1Client["Http1Client<br/>(_http1.py:440)<br/>server-facing"]
    
    subgraph "Parsing & Buffering"
        Http1Connection --> ReceiveBuffer["ReceiveBuffer<br/>(from h11)"]
        Http1Connection --> expected_http_body_size["expected_http_body_size()<br/>(net/http/http1/read.py:47)"]
        Http1Connection --> connection_close["connection_close()<br/>(net/http/http1/read.py:25)"]
    end
```

Sources: [mitmproxy/proxy/layers/http/_http1.py:41-56](), [mitmproxy/net/http/http1/read.py:25-59]()

Parsing helpers in `mitmproxy/net/http/http1/read.py` determine message framing rules, body sizes (chunked, content-length, or read-until-eof) [mitmproxy/net/http/http1/read.py:47-150](), and persistent connection behavior (`connection_close`) [mitmproxy/net/http/http1/read.py:25-44]().

Sources: [mitmproxy/proxy/layers/http/_http1.py:41-123](), [mitmproxy/net/http/http1/read.py:25-150]()

---

## HTTP/2 Support

HTTP/2 support is implemented through `Http2Client` and `Http2Server`, built upon the `hyper-h2` library [mitmproxy/proxy/layers/http/_http2.py:65-94](). Mitmproxy wraps `h2.connection.H2Connection` with `BufferedH2Connection` to manage internal stream buffering and flow control windows [mitmproxy/proxy/layers/http/_http_h2.py:40]().

**HTTP/2 Class Hierarchy & Frame Processing**

```mermaid
graph TD
    HttpConnection["HttpConnection"] --> Http2Connection["Http2Connection<br/>(_http2.py:65)"]
    
    Http2Connection --> Http2Server["Http2Server<br/>(_http2.py:406)"]
    Http2Connection --> Http2Client["Http2Client<br/>(_http2.py:474)"]
    
    Http2Connection --> BufferedH2Connection["BufferedH2Connection<br/>(_http_h2.py:40)"]
    BufferedH2Connection --> H2Connection["h2.connection.H2Connection<br/>(hyper-h2 library)"]
    
    subgraph "Event Translation"
        Http2Connection --> HandleEvent["_handle_event()<br/>(translates h2 events to HttpEvent)"]
    end
```

Sources: [mitmproxy/proxy/layers/http/_http2.py:65-94](), [mitmproxy/proxy/layers/http/_http2.py:406-474](), [mitmproxy/proxy/layers/http/_http_h2.py:40-66]()

Binary frames (`DataReceived`, `TrailersReceived`, `StreamEnded`, `StreamReset`) are mapped to mitmproxy's high-level `HttpEvent` objects (`RequestData`, `ResponseData`, etc.) [mitmproxy/proxy/layers/http/_http2.py:225-272]().

Sources: [mitmproxy/proxy/layers/http/_http2.py:65-311](), [mitmproxy/proxy/layers/http/_http_h2.py:40-179]()

---

## HTTP/3 Support

HTTP/3 traffic is handled by `Http3Client` and `Http3Server` over QUIC using the `aioquic` library [mitmproxy/proxy/layers/http/_http3.py:46](). `Http3Connection` utilizes `LayeredH3Connection` to decouple HTTP/3 frames from underlying QUIC packet management [mitmproxy/proxy/layers/http/_http3.py:54-59](), [mitmproxy/proxy/layers/http/_http_h3.py:113-131]().

**HTTP/3 Architecture & Layered Connection**

```mermaid
graph TD
    HttpConnection["HttpConnection"] --> Http3Connection["Http3Connection<br/>(_http3.py:46)"]
    
    Http3Connection --> Http3Server["Http3Server<br/>(_http3.py:192)"]
    Http3Connection --> Http3Client["Http3Client<br/>(_http3.py:214)"]
    
    Http3Connection --> LayeredH3Connection["LayeredH3Connection<br/>(_http_h3.py:113)"]
    LayeredH3Connection --> H3Connection["aioquic.h3.connection.H3Connection"]
    LayeredH3Connection --> MockQuic["MockQuic<br/>(_http_h3.py:59)"]
```

Sources: [mitmproxy/proxy/layers/http/_http3.py:46-59](), [mitmproxy/proxy/layers/http/_http_h3.py:59-131]()

Sources: [mitmproxy/proxy/layers/http/_http3.py:46-147](), [mitmproxy/proxy/layers/http/_http_h3.py:59-182]()

---

## Upstream Proxy Support & Connection Management

Mitmproxy manages outgoing server connections dynamically via the `GetHttpConnection` command [mitmproxy/proxy/layers/http/__init__.py:101-125](). When operating in upstream proxy mode (`UpstreamMode`), or when handling explicit `CONNECT` tunneling requests, requests are routed through configured upstream proxies using `ServerSpec` parameters [mitmproxy/proxy/layers/http/__init__.py:110]().

The `GetHttpConnection` command checks existing server connections against connection specifications (`address`, `tls`, `via`, `transport_protocol`) to reuse connections when possible or establish new upstream tunnels [mitmproxy/proxy/layers/http/__init__.py:116-123]().

Sources: [mitmproxy/proxy/layers/http/__init__.py:101-125](), [mitmproxy/net/server_spec.py]()

---

## Streaming, Encoding, and Cookies

### Body Streaming
When handling large request or response bodies, `HttpStream` can bypass full memory buffering by enabling streaming (`flow.request.stream = True` or `flow.response.stream = True`), directly streaming chunks between client and server [test/mitmproxy/proxy/layers/http/test_http2.py:154-155]().

### Content Encoding and Compression
Mitmproxy provides utility functions in `mitmproxy/net/encoding.py` to transparently encode and decode compressed message bodies [mitmproxy/net/encoding.py:1-42](). Supported compression formats include gzip, deflate, brotli (`br`), and zstd [mitmproxy/net/encoding.py:223-231]().

**Encoding & Decoding Pipeline**

```mermaid
graph LR
    CompressedContent["Compressed Body<br/>(gzip, brotli, zstd)"] --> decode["mitmproxy.net.encoding.decode()<br/>(encoding.py:40)"]
    decode --> DecodedContent["Plain Text / Binary Body"]
    DecodedContent --> Modify["Addon Modification"]
    Modify --> encode["mitmproxy.net.encoding.encode()<br/>(encoding.py:98)"]
    encode --> RecompressedContent["Re-encoded Body"]
```

Sources: [mitmproxy/net/encoding.py:40-142](), [mitmproxy/net/encoding.py:223-242]()

### Cookie Parsing and Management
Cookie parsing, formatting, and expiration management are handled by `mitmproxy/net/http/cookies.py`. The module implements robust parsing for `Cookie` and `Set-Cookie` headers, supporting quoted pairs, attributes (`Domain`, `Path`, `Expires`), and cookie refreshing [test/mitmproxy/net/test_cookies.py:84-196](). Addons like `stickycookie` leverage these routines to maintain persistent session states across flows [mitmproxy/addons/stickycookie.py]().

Sources: [mitmproxy/net/http/cookies.py](), [test/mitmproxy/net/test_cookies.py:84-196](), [mitmproxy/addons/stickycookie.py]()

---

## Version Interoperability & Protocol Validation

Mitmproxy bridges different client and server protocol versions seamlessly. Request and response headers containing pseudo-headers (`:method`, `:path`, `:scheme`, `:authority`, `:status`) are translated to and from HTTP/1.x line formats via conversion functions [mitmproxy/proxy/layers/http/_http2.py:364-703]().

### Protocol Validation & Security
To prevent request smuggling and header injection attacks, incoming requests are validated by `validate_request()` [mitmproxy/proxy/layers/http/__init__.py:76-94]() and `validate_headers()` [mitmproxy/net/http/validate.py:66-141](). These checks enforce strict adherence to RFC specifications, such as rejecting conflicting `Content-Length` and `Transfer-Encoding` headers unless validation is explicitly disabled.

Sources: [mitmproxy/proxy/layers/http/__init__.py:76-94](), [mitmproxy/net/http/validate.py:66-141](), [mitmproxy/proxy/layers/http/_http2.py:364-703]()

---

# Page: DNS Resolution and DNS Layer

# DNS Resolution and DNS Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addons/dns_resolver.py](mitmproxy/addons/dns_resolver.py)
- [mitmproxy/dns.py](mitmproxy/dns.py)
- [mitmproxy/net/dns/__init__.py](mitmproxy/net/dns/__init__.py)
- [mitmproxy/net/dns/domain_names.py](mitmproxy/net/dns/domain_names.py)
- [mitmproxy/net/dns/https_records.py](mitmproxy/net/dns/https_records.py)
- [mitmproxy/proxy/layers/dns.py](mitmproxy/proxy/layers/dns.py)
- [test/mitmproxy/addons/test_dns_resolver.py](test/mitmproxy/addons/test_dns_resolver.py)
- [test/mitmproxy/net/dns/__init__.py](test/mitmproxy/net/dns/__init__.py)
- [test/mitmproxy/net/dns/test_domain_names.py](test/mitmproxy/net/dns/test_domain_names.py)
- [test/mitmproxy/net/dns/test_https_records.py](test/mitmproxy/net/dns/test_https_records.py)
- [test/mitmproxy/proxy/layers/test_dns.py](test/mitmproxy/proxy/layers/test_dns.py)
- [test/mitmproxy/test_dns.py](test/mitmproxy/test_dns.py)

</details>



## Purpose and Scope

Mitmproxy provides comprehensive DNS proxy capabilities, enabling DNS query interception, inspection, modification, and resolution. The DNS subsystem consists of three main components:

1.  **DNS Data Model** - Classes representing DNS messages, questions, and resource records in `mitmproxy/dns.py` [mitmproxy/dns.py:1-588]().
2.  **DNS Layer** - Protocol layer in `mitmproxy/proxy/layers/dns.py` handling DNS-over-UDP and DNS-over-TCP [mitmproxy/proxy/layers/dns.py:1-190]().
3.  **DNS Resolver Addon** - Built-in DNS resolution functionality in `mitmproxy/addons/dns_resolver.py` [mitmproxy/addons/dns_resolver.py:1-182]().

The DNS proxy functionality supports:
*   DNS queries over UDP and TCP transport protocols [mitmproxy/proxy/layers/dns.py:46-54]().
*   All standard DNS record types (A, AAAA, CNAME, TXT, HTTPS, etc.) [mitmproxy/dns.py:155-167]().
*   DNS resolution using system name servers or custom name servers [mitmproxy/addons/dns_resolver.py:42-57]().
*   DNS forwarding to upstream servers for non-A/AAAA queries [mitmproxy/addons/dns_resolver.py:94-97]().
*   Full DNS message inspection and modification via hooks [mitmproxy/proxy/layers/dns.py:19-45]().

Sources: [mitmproxy/dns.py:1-588](), [mitmproxy/proxy/layers/dns.py:1-190](), [mitmproxy/addons/dns_resolver.py:1-182]()

---

## DNS Data Model

The DNS data model consists of four primary classes that represent DNS protocol structures.

### Diagram: DNS Data Structures Class Mapping
```mermaid
classDiagram
    class Question {
        +str name
        +int type
        +int class_
        +to_json() dict
        +from_json(dict) Question
    }
    note for Question "Defined in mitmproxy/dns.py:32"

    class ResourceRecord {
        +str name
        +int type
        +int class_
        +int ttl
        +bytes data
        +ipv4_address IPv4Address
        +ipv6_address IPv6Address
        +domain_name str
        +text str
        +https_alpn tuple
        +https_ech str
    }
    note for ResourceRecord "Defined in mitmproxy/dns.py:63"

    class DNSMessage {
        +int id
        +bool query
        +int op_code
        +int response_code
        +list~Question~ questions
        +list~ResourceRecord~ answers
        +unpack(bytes) DNSMessage
        +fail(response_code) DNSMessage
        +succeed(answers) DNSMessage
    }
    note for DNSMessage "Defined in mitmproxy/dns.py:252"

    class DNSFlow {
        +DNSMessage request
        +DNSMessage response
        +Error error
    }
    note for DNSFlow "Defined in mitmproxy/dns.py:565"

    Question --> mitmproxy_dns : "mitmproxy/dns.py"
    ResourceRecord --> mitmproxy_dns : "mitmproxy/dns.py"
    DNSMessage --> mitmproxy_dns : "mitmproxy/dns.py"
    DNSFlow --> mitmproxy_dns : "mitmproxy/dns.py"

    DNSMessage "1" *-- "1..*" Question
    DNSMessage "1" *-- "0..*" ResourceRecord
    DNSFlow "1" *-- "1" DNSMessage : request
    DNSFlow "1" *-- "0..1" DNSMessage : response
```
Sources: [mitmproxy/dns.py:32-34](), [mitmproxy/dns.py:63-72](), [mitmproxy/dns.py:252-270](), [mitmproxy/dns.py:565-570]()

### Question
The `Question` class (`[mitmproxy/dns.py:32]()`) represents a DNS query question. Each question specifies the domain `name`, the record `type` (A, AAAA, etc.), and the `class_` (typically `IN`) [mitmproxy/dns.py:36-38](). It provides JSON serialization methods for mitmweb integration [mitmproxy/dns.py:43-60]().

### ResourceRecord
The `ResourceRecord` class (`[mitmproxy/dns.py:63]()`) represents a DNS resource record (answer, authority, or additional data). It provides typed property accessors for common record types such as `ipv4_address` [mitmproxy/dns.py:86-92](), `ipv6_address` [mitmproxy/dns.py:94-99](), and `domain_name` [mitmproxy/dns.py:102-107](). It also includes high-level properties for `https_alpn` [mitmproxy/dns.py:110-133]() and `https_ech` [mitmproxy/dns.py:135-152]().

### DNSMessage
The `DNSMessage` class (`[mitmproxy/dns.py:252]()`) represents a complete DNS message. It includes header fields, a question section, and answer/authority/additional sections [mitmproxy/dns.py:252-276](). It provides methods to `unpack` from wire format and to generate responses using `fail()` or `succeed()`.

### DNSFlow
The `DNSFlow` class (`[mitmproxy/dns.py:565]()`) represents a complete DNS transaction, extending the base `Flow` class [mitmproxy/dns.py:17](). It holds the `request`, `response`, and any `error` encountered [mitmproxy/dns.py:567-570]().

Sources: [mitmproxy/dns.py:1-588]()

---

## DNS Protocol Layer

The `DNSLayer` (`[mitmproxy/proxy/layers/dns.py:56]()`) handles DNS protocol processing at the proxy layer level, managing both TCP and UDP transport protocols.

### Transport Protocol Handling
DNS supports both UDP and TCP transport:
*   **UDP Transport**: Messages are complete datagrams without length prefixes [mitmproxy/proxy/layers/dns.py:117-118]().
*   **TCP Transport**: Messages are prefixed with a 2-byte length field (`_LENGTH_LABEL`) [mitmproxy/proxy/layers/dns.py:16]().

The `unpack_message()` method (`[mitmproxy/proxy/layers/dns.py:112]()`) handles both protocols by maintaining `req_buf` and `resp_buf` for TCP streams [mitmproxy/proxy/layers/dns.py:62-69]().

### Request Handling Flow
The `handle_request()` method (`[mitmproxy/proxy/layers/dns.py:71]`) orchestrates query processing:
1.  Sets `flow.request` and yields `DnsRequestHook` [mitmproxy/proxy/layers/dns.py:74-75]().
2.  If an addon sets a response, it proceeds to `handle_response()` [mitmproxy/proxy/layers/dns.py:76-77]().
3.  If no response is set and an upstream server exists, it opens a connection and sends the packed message [mitmproxy/proxy/layers/dns.py:80-92]().

Sources: [mitmproxy/proxy/layers/dns.py:1-190]()

---

## DNS Resolver Addon

The `DnsResolver` addon (`[mitmproxy/addons/dns_resolver.py:20]()`) provides built-in DNS resolution functionality for `DnsMode` and `WireGuardMode` [mitmproxy/addons/dns_resolver.py:102-110]().

### Diagram: DnsResolver and Resolution Code Mapping
```mermaid
graph TD
    subgraph "Addon Space" ["mitmproxy/addons/dns_resolver.py"]
        DR["DnsResolver"] -->|dns_request| DRReq["DnsResolver.dns_request()"]
        DR -->|resolve| DRRes["DnsResolver.resolve()"]
        DR -->|select resolver| DRGet["DnsResolver.resolver()"]
    end

    subgraph "Implementation Space" ["Resolvers & External"]
        DRGet -->|returns| RustResolver["mitmproxy_rs.dns.DnsResolver"]
        DRGet -->|fallback| Fallback["GetaddrinfoFallbackResolver"]
    end

    DRRes -->|looks up ip| RustResolver
    DRRes -->|looks up ip| Fallback
```
Sources: [mitmproxy/addons/dns_resolver.py:60-78](), [mitmproxy/addons/dns_resolver.py:80-100](), [mitmproxy/addons/dns_resolver.py:116-147]()

### Resolution Strategy
1.  **Selection**: The `resolver()` method (`[mitmproxy/addons/dns_resolver.py:60]()`) returns a `mitmproxy_rs.dns.DnsResolver` if name servers are available [mitmproxy/addons/dns_resolver.py:67-72](). Otherwise, it falls back to `GetaddrinfoFallbackResolver` (`[mitmproxy/addons/dns_resolver.py:161]()`) if `dns_use_hosts_file` is enabled [mitmproxy/addons/dns_resolver.py:73-76]().
2.  **Execution**: For A/AAAA queries, `resolve()` (`[mitmproxy/addons/dns_resolver.py:116]()`) performs the lookup [mitmproxy/addons/dns_resolver.py:123-126](). For other types, it sets the upstream server address to forward the query [mitmproxy/addons/dns_resolver.py:94-97]().
3.  **Error Handling**: If name servers are unknown, it sets a `flow.error` [mitmproxy/addons/dns_resolver.py:93]().

Sources: [mitmproxy/addons/dns_resolver.py:1-182]()

---

## DNS Hooks and Flow Lifecycle

Addons interact with DNS traffic via specialized hooks defined in `mitmproxy/proxy/layers/dns.py`:

*   **`DnsRequestHook`** (`[mitmproxy/proxy/layers/dns.py:20]()`): Triggered when a query is received [mitmproxy/proxy/layers/dns.py:20-25]().
*   **`DnsResponseHook`** (`[mitmproxy/proxy/layers/dns.py:29]()`): Triggered when a response is received or set [mitmproxy/proxy/layers/dns.py:29-35]().
*   **`DnsErrorHook`** (`[mitmproxy/proxy/layers/dns.py:38]()`): Triggered when a DNS error occurs [mitmproxy/proxy/layers/dns.py:38-44]().

### Flow Lifecycle
When a message is received, `state_query` (`[mitmproxy/proxy/layers/dns.py:149]()`) in `DNSLayer` identifies the flow by message ID [mitmproxy/proxy/layers/dns.py:164-169](). If it is a new query from the client, `handle_request` is called [mitmproxy/proxy/layers/dns.py:171](); if it is a response from the server, `handle_response` is called [mitmproxy/proxy/layers/dns.py:173]().

Sources: [mitmproxy/proxy/layers/dns.py:19-45](), [mitmproxy/proxy/layers/dns.py:148-184]()

---

## HTTPS Records and Domain Names

Mitmproxy supports advanced DNS features like HTTPS records (SVCB/HTTPS) and domain name compression.

*   **HTTPS Records**: The `HTTPSRecord` class in `mitmproxy/net/dns/https_records.py` (`[mitmproxy/net/dns/https_records.py:39]()`) handles parsing and packing of service parameters like `ALPN` and `ECH` [mitmproxy/net/dns/https_records.py:25-32](). It provides `to_json` and `from_json` for serialization [mitmproxy/net/dns/https_records.py:47-73]().
*   **Domain Names**: The `domain_names` module (`[mitmproxy/net/dns/domain_names.py:1]()`) provides `unpack` and `pack` functions that handle DNS name encoding and compression pointers [mitmproxy/net/dns/domain_names.py:38-110](). It includes `unpack_from_with_compression` for handling pointer indicators [mitmproxy/net/dns/domain_names.py:38-65]().

Sources: [mitmproxy/dns.py:110-151](), [mitmproxy/net/dns/domain_names.py:1-169](), [mitmproxy/net/dns/https_records.py:1-134]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addons/__init__.py](mitmproxy/addons/__init__.py)
- [mitmproxy/options.py](mitmproxy/options.py)
- [mitmproxy/optmanager.py](mitmproxy/optmanager.py)
- [mitmproxy/tools/cmdline.py](mitmproxy/tools/cmdline.py)
- [mitmproxy/tools/main.py](mitmproxy/tools/main.py)
- [test/mitmproxy/data/addonscripts/custom_option.py](test/mitmproxy/data/addonscripts/custom_option.py)
- [test/mitmproxy/data/addonscripts/shutdown.py](test/mitmproxy/data/addonscripts/shutdown.py)
- [test/mitmproxy/test_optmanager.py](test/mitmproxy/test_optmanager.py)
- [test/mitmproxy/test_proxy.py](test/mitmproxy/test_proxy.py)
- [test/mitmproxy/tools/test_main.py](test/mitmproxy/tools/test_main.py)

</details>



This page provides a high-level overview of the three primary user interfaces provided by mitmproxy. While they share the same core proxy engine and addon architecture, each interface is optimized for a distinct operational workflow: interactive terminal navigation, graphical browser-based inspection, or automated command-line execution.

## Overview of Available User Interfaces

Mitmproxy separates core proxy event handling from the presentation layer. Each interface is driven by a specialized `Master` subclass that inherits from the base `mitmproxy.master.Master` class [mitmproxy/tools/main.py:42-50](), [mitmproxy/tools/main.py:146-174]().

1. **Console Interface (`mitmproxy`)**: An interactive terminal UI built using the `urwid` library, optimized for rapid keyboard-driven control [mitmproxy/tools/main.py:146-150]().
2. **Web Interface (`mitmweb`)**: A browser-based graphical UI utilizing a React frontend and a Tornado-based Python backend [mitmproxy/tools/main.py:170-174]().
3. **Command-line Interface (`mitmdump`)**: A non-interactive, headless tool designed for scripting, automated testing, and log output via the `Dumper` addon [mitmproxy/tools/main.py:153-167]().

### UI Architecture and Component Mapping

The following diagram bridges the natural language names of the user interfaces to their corresponding core code entities and shared state systems.

```mermaid
graph TD
    subgraph "Natural Language: User Interfaces"
        CLI["Command-line (mitmdump)"]
        Web["Web UI (mitmweb)"]
        Console["Console UI (mitmproxy)"]
    end

    subgraph "Code Entity Space: Masters"
        DumpMaster["class DumpMaster (mitmproxy/tools/dump.py)"]
        WebMaster["class WebMaster (mitmproxy/tools/web/master.py)"]
        ConsoleMaster["class ConsoleMaster (mitmproxy/tools/console/master.py)"]
        BaseMaster["class Master (mitmproxy/master.py)"]
    end

    subgraph "Shared Subsystems"
        OptMgr["class Options (mitmproxy/options.py)"]
    end

    CLI --> DumpMaster
    Web --> WebMaster
    Console --> ConsoleMaster

    DumpMaster -- "inherits" --> BaseMaster
    WebMaster -- "inherits" --> BaseMaster
    ConsoleMaster -- "inherits" --> BaseMaster

    ConsoleMaster -- "uses" --> OptMgr
    WebMaster -- "uses" --> OptMgr
```
Sources: [mitmproxy/tools/main.py:42-174](), [mitmproxy/options.py:12-37]()

---

## Console Interface (mitmproxy) {#4.1}

The console interface provides a feature-rich, windowed terminal environment built on `urwid`. It manages flow lists, detail inspectors, command editing, and custom palettes through `ConsoleMaster`.

For detailed information on the Urwid widget hierarchy, window stack management, keybindings, and command line integration, see the **[Console Interface (mitmproxy)](#4.1)** child page.

Sources: [mitmproxy/tools/main.py:146-150]()

---

## Web Interface (mitmweb) {#4.2}

`mitmweb` provides a browser-based UI backed by a Tornado application (`WebMaster`) that communicates state changes and flow data to a React frontend via WebSockets and REST endpoints.

For detailed documentation on the Tornado backend, JSON flow serialization, authentication, and React frontend components (including child topics such as React Frontend Components [4.2.1] and Frontend State Management [4.2.2]), see the **[Web Interface (mitmweb)](#4.2)** child page.

Sources: [mitmproxy/tools/main.py:170-174]()

---

## Command-line Interface (mitmdump) {#4.3}

`mitmdump` is mitmproxy's headless interface. It executes without any interactive UI components, relying instead on stream filters, log handlers, and dumpers to print or export intercepted traffic.

For detailed information on headless master initialization (`DumpMaster`), flow formatting output, and HAR export workflows, see the **[Command-line Interface (mitmdump)](#4.3)** child page.

Sources: [mitmproxy/tools/main.py:153-167]()

---

## Shared UI Subsystems and Options

All three interfaces rely on common core data structures and reactive option management systems (`OptManager`) to govern behavior and display filters [mitmproxy/optmanager.py:99-110]().

| Component | Code Entity | Role in User Interfaces |
| :--- | :--- | :--- |
| **Option Manager** | `mitmproxy.optmanager.OptManager` | Manages configuration states, type validation, and reactive updates for UI settings [mitmproxy/optmanager.py:99-110]() |
| **Options Definitions** | `mitmproxy.options.Options` | Defines global options for proxy ports, modes, and filtering [mitmproxy/options.py:12-37]() |

Sources: [mitmproxy/optmanager.py:99-110](), [mitmproxy/options.py:12-37]()

---

# Page: Console Interface (mitmproxy)

# Console Interface (mitmproxy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addons/core.py](mitmproxy/addons/core.py)
- [mitmproxy/addons/eventstore.py](mitmproxy/addons/eventstore.py)
- [mitmproxy/addons/view.py](mitmproxy/addons/view.py)
- [mitmproxy/tools/console/commandexecutor.py](mitmproxy/tools/console/commandexecutor.py)
- [mitmproxy/tools/console/commands.py](mitmproxy/tools/console/commands.py)
- [mitmproxy/tools/console/common.py](mitmproxy/tools/console/common.py)
- [mitmproxy/tools/console/consoleaddons.py](mitmproxy/tools/console/consoleaddons.py)
- [mitmproxy/tools/console/defaultkeys.py](mitmproxy/tools/console/defaultkeys.py)
- [mitmproxy/tools/console/eventlog.py](mitmproxy/tools/console/eventlog.py)
- [mitmproxy/tools/console/flowdetailview.py](mitmproxy/tools/console/flowdetailview.py)
- [mitmproxy/tools/console/flowlist.py](mitmproxy/tools/console/flowlist.py)
- [mitmproxy/tools/console/flowview.py](mitmproxy/tools/console/flowview.py)
- [mitmproxy/tools/console/grideditor/base.py](mitmproxy/tools/console/grideditor/base.py)
- [mitmproxy/tools/console/grideditor/col_bytes.py](mitmproxy/tools/console/grideditor/col_bytes.py)
- [mitmproxy/tools/console/grideditor/col_subgrid.py](mitmproxy/tools/console/grideditor/col_subgrid.py)
- [mitmproxy/tools/console/grideditor/col_text.py](mitmproxy/tools/console/grideditor/col_text.py)
- [mitmproxy/tools/console/grideditor/col_viewany.py](mitmproxy/tools/console/grideditor/col_viewany.py)
- [mitmproxy/tools/console/grideditor/editors.py](mitmproxy/tools/console/grideditor/editors.py)
- [mitmproxy/tools/console/help.py](mitmproxy/tools/console/help.py)
- [mitmproxy/tools/console/keybindings.py](mitmproxy/tools/console/keybindings.py)
- [mitmproxy/tools/console/keymap.py](mitmproxy/tools/console/keymap.py)
- [mitmproxy/tools/console/layoutwidget.py](mitmproxy/tools/console/layoutwidget.py)
- [mitmproxy/tools/console/master.py](mitmproxy/tools/console/master.py)
- [mitmproxy/tools/console/options.py](mitmproxy/tools/console/options.py)
- [mitmproxy/tools/console/overlay.py](mitmproxy/tools/console/overlay.py)
- [mitmproxy/tools/console/palettes.py](mitmproxy/tools/console/palettes.py)
- [mitmproxy/tools/console/signals.py](mitmproxy/tools/console/signals.py)
- [mitmproxy/tools/console/statusbar.py](mitmproxy/tools/console/statusbar.py)
- [mitmproxy/tools/console/window.py](mitmproxy/tools/console/window.py)
- [mitmproxy/utils/arg_check.py](mitmproxy/utils/arg_check.py)
- [test/mitmproxy/addons/test_core.py](test/mitmproxy/addons/test_core.py)
- [test/mitmproxy/addons/test_eventstore.py](test/mitmproxy/addons/test_eventstore.py)
- [test/mitmproxy/addons/test_view.py](test/mitmproxy/addons/test_view.py)
- [test/mitmproxy/tools/console/conftest.py](test/mitmproxy/tools/console/conftest.py)
- [test/mitmproxy/tools/console/test_common.py](test/mitmproxy/tools/console/test_common.py)
- [test/mitmproxy/tools/console/test_flowview.py](test/mitmproxy/tools/console/test_flowview.py)
- [test/mitmproxy/tools/console/test_integration.py](test/mitmproxy/tools/console/test_integration.py)
- [test/mitmproxy/tools/console/test_keymap.py](test/mitmproxy/tools/console/test_keymap.py)
- [test/mitmproxy/tools/test_cmdline.py](test/mitmproxy/tools/test_cmdline.py)
- [test/mitmproxy/utils/test_arg_check.py](test/mitmproxy/utils/test_arg_check.py)

</details>



## Purpose and Scope

This document details the **mitmproxy console interface** (`mitmproxy`), the interactive terminal-based user interface designed for inspecting, intercepting, and modifying network traffic in real time. Built on top of the [Urwid](http://urwid.org/) TUI library, the console interface integrates tightly with mitmproxy's core event loop, command system, and addon architecture.

For information about the web interface, see [Web Interface (mitmweb)](4.2). For the non-interactive command-line tool, see [Command-line Interface (mitmdump)](4.3). For the underlying flow management system shared across all tools, see [Flows and Data Model](2.2).

Sources: `[mitmproxy/tools/console/master.py:37-61]()`, `[mitmproxy/tools/console/window.py:52-73]()`

---

## Architecture Overview and Component Mapping

The console interface extends the core event-driven architecture by combining `ConsoleMaster` with Urwid screen management, interactive window stacks, dynamic layout managers, and command executors. 

The diagram below bridges natural language interface concepts to their precise implementation classes and file paths in the codebase:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MasterController["Central Master Controller"]
        WindowManager["Window & Layout Manager"]
        FlowListWidget["Flow List Browser"]
        FlowDetailWidget["Flow Detail Viewer"]
        StatusAndAction["Status & Action Bar"]
        OptionsEditor["Options Manager"]
    end

    subgraph "CodeEntitySpace"
        ConsoleMasterClass["ConsoleMaster<br/>[mitmproxy/tools/console/master.py:37]"]
        WindowImpl["Window & WindowStack<br/>[mitmproxy/tools/console/window.py:52-130]"]
        FlowListBoxImpl["FlowListBox & FlowListWalker<br/>[mitmproxy/tools/console/flowlist.py:43-84]"]
        FlowViewImpl["FlowView & FlowDetails<br/>[mitmproxy/tools/console/flowview.py:24-44]"]
        StatusBarImpl["StatusBar & ActionBar<br/>[mitmproxy/tools/console/statusbar.py:53-132]"]
        OptionsImpl["OptionsList & OptionListWalker<br/>[mitmproxy/tools/console/options.py:83-153]"]
    end

    MasterController --> ConsoleMasterClass
    WindowManager --> WindowImpl
    FlowListWidget --> FlowListBoxImpl
    FlowDetailWidget --> FlowViewImpl
    StatusAndAction --> StatusBarImpl
    OptionsEditor --> OptionsImpl
```

Sources: `[mitmproxy/tools/console/master.py:37-61]()`, `[mitmproxy/tools/console/window.py:52-152]()`, `[mitmproxy/tools/console/flowlist.py:43-90]()`, `[mitmproxy/tools/console/flowview.py:24-48]()`, `[mitmproxy/tools/console/statusbar.py:53-132]()`, `[mitmproxy/tools/console/options.py:83-153]()`

---

## ConsoleMaster — The Central Controller

`ConsoleMaster` inherits from `master.Master` and coordinates all terminal UI operations, background event loops, and console addons `[mitmproxy/tools/console/master.py:37]`.

### Initialization and Addon Registration

When instantiated with an `options.Options` object, `ConsoleMaster` constructs the core event store, view filters, keymaps, and injects console-specific built-in addons into the `AddonManager`:

```python
# Conceptual wiring in ConsoleMaster.__init__
self.view: view.View = view.View()
self.events = eventstore.EventStore()
self.keymap = keymap.Keymap(self)
defaultkeys.map(self.keymap)
```

It registers builtin console addons including `intercept.Intercept`, `view.View`, `eventstore.EventStore`, `readfile.ReadFile`, `consoleaddons.ConsoleAddon`, `keymap.KeymapConfig`, and `errorcheck.ErrorCheck` `[mitmproxy/tools/console/master.py:41-59]`.

### Terminal Integration and Helpers

- **TTY Check**: `running()` verifies that `sys.stdout.isatty()` is true, raising an interactive shell error if executed in a non-TTY environment `[mitmproxy/tools/console/master.py:203-210]`.
- **UI Suspension**: The `uistopped()` context manager suspends the Urwid main loop (`self.loop.stop()`) so that external subprocesses (like editors or pagers) can take over the terminal cleanly, resuming the UI and redrawing the screen afterwards `[mitmproxy/tools/console/master.py:103-112]`.
- **External Editors**: `spawn_editor(data)` and `spawn_external_viewer(data, contenttype)` create temporary files, resolve the editor executable via `MITMPROXY_EDITOR`, `EDITOR`, or platform defaults (`nano`, `vi`, `notepad`), and invoke them via `subprocess.call` inside `uistopped()` `[mitmproxy/tools/console/master.py:113-191]`.

Sources: `[mitmproxy/tools/console/master.py:37-209]()`

---

## Window System and Layouts

The console user interface is structured around a multi-pane window system managed by `Window` and `WindowStack` `[mitmproxy/tools/console/window.py:52-130]`.

### Stack-Based Window Navigation

Each layout pane maintains a `WindowStack` holding a stack of widget views (e.g., `flowlist`, `flowview`, `options`, `eventlog`, `help`, `commands`, `keybindings`, and various `grideditor` instances) `[mitmproxy/tools/console/window.py:52-73]`.

| WindowStack Method | Code Entity / Action | Description |
|-------------------|----------------|-------------|
| `push(wname)` | `WindowStack.push()` `[mitmproxy/tools/console/window.py:100-105]()` | Pushes a new named view onto the active stack. |
| `pop()` | `WindowStack.pop()` `[mitmproxy/tools/console/window.py:107-117]()` | Pops the top view off the stack or dismisses active overlays. |
| `top_window()` | `WindowStack.top_window()` `[mitmproxy/tools/console/window.py:86-90]()` | Returns the active top view widget, ignoring overlays. |
| `set_overlay(o)` | `WindowStack.set_overlay()` `[mitmproxy/tools/console/window.py:77-84]()` | Wraps and renders a modal overlay over the current window. |

### Layout Modes

The `console_layout` option controls how multiple window stacks are arranged on screen within `Window.refresh()` `[mitmproxy/tools/console/window.py:160-192]`:
1. **Single** (`"single"`): Displays a single active stack (pane 0) taking up the full screen width `[mitmproxy/tools/console/window.py:165]`.
2. **Vertical** (`"vertical"`): Stacks panes vertically using `urwid.Pile` `[mitmproxy/tools/console/window.py:179]`.
3. **Horizontal** (`"horizontal"`): Arranges panes side-by-side using `urwid.Columns` with `dividechars=1` `[mitmproxy/tools/console/window.py:184]`.

Sources: `[mitmproxy/tools/console/window.py:52-192]()`

---

## Flow Display Components

Flows are displayed and manipulated primarily through two major widgets: `FlowListBox` (the main flow list) and `FlowView` (the flow inspector).

### Flow List Rendering Pipeline

```mermaid
graph TB
    subgraph "DataModel"
        ViewStore["View Addon<br/>[mitmproxy/addons/view.py:146]"]
    end

    subgraph "WalkerAndItems"
        FlowWalker["FlowListWalker<br/>[mitmproxy/tools/console/flowlist.py:43]"]
        FlowItemWidget["FlowItem<br/>[mitmproxy/tools/console/flowlist.py:10]"]
    end

    subgraph "FormattingEngine"
        FormatFlow["format_flow()<br/>[mitmproxy/tools/console/common.py]"]
        RenderModeEnum["RenderMode.TABLE / LIST / DETAILVIEW<br/>[mitmproxy/tools/console/common.py:138]"]
    end

    ViewStore --> FlowWalker
    FlowWalker --> FlowItemWidget
    FlowItemWidget --> FormatFlow
    FormatFlow --> RenderModeEnum
```

Sources: `[mitmproxy/addons/view.py:146-202]()`, `[mitmproxy/tools/console/flowlist.py:10-82]()`, `[mitmproxy/tools/console/common.py:138-145]()`

### FlowListBox and FlowListWalker

`FlowListBox` extends `urwid.ListBox` and uses `FlowListWalker`, a custom `urwid.ListWalker` implementation that interfaces directly with the `View` addon (`self.master.view`) `[mitmproxy/tools/console/flowlist.py:43-90]`. 
- `positions()` returns the sequence indices corresponding to filtered flows `[mitmproxy/tools/console/flowlist.py:49-55]`.
- `_get(pos)` uses `@lru_cache` to instantiate and cache `FlowItem` widgets efficiently `[mitmproxy/tools/console/flowlist.py:71-76]`.
- Depending on terminal width and the `console_flowlist_layout` option (`default`, `table`, or `list`), `FlowItem` renders flows either in a compact single-line table format or a multi-line list format `[mitmproxy/tools/console/flowlist.py:16-29]`.

### FlowView and FlowDetails

`FlowView` provides an in-depth tabbed inspection interface for a selected flow `[mitmproxy/tools/console/flowview.py:44]`.
- `FlowDetails` subclasses `tabs.Tabs` and dynamically builds tabs (e.g., `Request`, `Response`, `WebSocket Messages`, `TCP Stream`, `UDP Stream`, `Detail`) based on flow type (`HTTPFlow`, `TCPFlow`, `UDPFlow`, `DNSFlow`) `[mitmproxy/tools/console/flowview.py:68-101]`.
- It integrates with `contentviews.registry` to render raw or parsed request/response bodies with syntax highlighting via `mitmproxy_rs.syntax_highlight` `[mitmproxy/tools/console/flowview.py:8, 51]`.

Sources: `[mitmproxy/tools/console/flowlist.py:1-108]()`, `[mitmproxy/tools/console/flowview.py:24-101]()`, `[mitmproxy/tools/console/common.py:138-145]()`

---

## Status Bar and Action Bar

The bottom of the console interface hosts the `StatusBar` widget, which splits into an information bar and an action/input bar (`ActionBar`) `[mitmproxy/tools/console/statusbar.py:53-62]`.

### Action Bar Interaction Modes

`ActionBar` manages several operational states triggered by signals:
- **Quick Help**: Displays context-sensitive key bindings at the bottom of the screen (`console_quickhelp_visible` option) `[mitmproxy/tools/console/statusbar.py:175-187]`.
- **Status Messages**: `sig_message` displays temporary status notifications with automatic expiration via `signals.call_in` `[mitmproxy/tools/console/statusbar.py:86-104]`.
- **Prompts**: `sig_prompt` and `sig_prompt_onekey` handle user prompts and single-key choice selections (such as Y/N confirm dialogs) `[mitmproxy/tools/console/statusbar.py:105-153]`.
- **Commander**: `sig_prompt_command` activates `commander.CommandEdit`, enabling command-line completion, syntax validation, and history searching `[mitmproxy/tools/console/statusbar.py:114-124]`.

Sources: `[mitmproxy/tools/console/statusbar.py:53-174]()`

---

## Keymap and Command System

The console interface maps keyboard input to commands through the `Keymap` addon and default keymaps `[mitmproxy/tools/console/keymap.py:1-255]()`.

### Key Bindings and Contexts

Bindings are organized by contextual scopes (e.g., `global`, `flowlist`, `flowview`, `options`, `help`). `defaultkeys.map()` registers standard mappings such as:
- `:` bound to `console.command` (opens command prompt) `[mitmproxy/tools/console/defaultkeys.py:5]`.
- `q` / `esc` bound to `console.view.pop` (exits current view or overlay) `[mitmproxy/tools/console/defaultkeys.py:19-20]`.
- `f` bound to `console.command.set view_filter` in `flowlist` `[mitmproxy/tools/console/defaultkeys.py:91]`.

Console-specific commands are exposed by `ConsoleAddon` in `[mitmproxy/tools/console/consoleaddons.py:1-763]()`, allowing users to cycle layouts (`console.layout.cycle`), switch panes (`console.panes.next`), and navigate lists.

Sources: `[mitmproxy/tools/console/keymap.py:1-255]()`, `[mitmproxy/tools/console/defaultkeys.py:1-272]()`, `[mitmproxy/tools/console/consoleaddons.py:46-120]()`

---

## Specialized Views and Editors

### Options Editor

`OptionsList` and `OptionListWalker` provide an interactive TUI for configuring all mitmproxy options `[mitmproxy/tools/console/options.py:83-153]`.
- `OptionItem` renders option names and values with distinct styles for modified settings `[mitmproxy/tools/console/options.py:27-69]`.
- Boolean options toggle instantly on `enter`, choices open selection overlays (`overlay.Chooser`), and primitive types (strings, integers) allow in-place text editing via `OptionListWalker.start_editing()` `[mitmproxy/tools/console/options.py:186-207]`.

### Grid Editors

For complex structured data (such as HTTP headers, query strings, cookies, and multipart forms), the console uses grid editors located in `[mitmproxy/tools/console/grideditor/base.py:1-100]()`. Editors like `HeaderEditor`, `QueryEditor`, and `CookieEditor` provide spreadsheet-like tabular editing backed by specialized column classes (`col_text.py`, `col_bytes.py`, `col_subgrid.py`).

Sources: `[mitmproxy/tools/console/options.py:27-207]()`, `[mitmproxy/tools/console/window.py:63-72]()`, `[mitmproxy/tools/console/grideditor/base.py:1-100]()`

---

## Signals and Event-Driven Integration

Decoupled communication between the core master, addons, and Urwid widgets relies on `signals.py` `[mitmproxy/tools/console/signals.py:1-62]()`.

Key signals include:
- `update_settings`: Triggers UI configuration updates.
- `status_message`: Pushes alert or informational text to the status bar.
- `window_refresh`: Forces a complete redraw of the Urwid layout tree.
- `focus`: Controls focus shifts between headers, bodies, and footers.

Sources: `[mitmproxy/tools/console/signals.py:1-62]()`

---

# Page: Web Interface (mitmweb)

# Web Interface (mitmweb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/tools/dump.py](mitmproxy/tools/dump.py)
- [mitmproxy/tools/web/app.py](mitmproxy/tools/web/app.py)
- [mitmproxy/tools/web/master.py](mitmproxy/tools/web/master.py)
- [mitmproxy/tools/web/static_viewer.py](mitmproxy/tools/web/static_viewer.py)
- [mitmproxy/tools/web/templates/login.html](mitmproxy/tools/web/templates/login.html)
- [mitmproxy/tools/web/webaddons.py](mitmproxy/tools/web/webaddons.py)
- [test/mitmproxy/tools/web/test_app.py](test/mitmproxy/tools/web/test_app.py)
- [test/mitmproxy/tools/web/test_webaddons.py](test/mitmproxy/tools/web/test_webaddons.py)

</details>



The web interface provides a browser-based UI for mitmproxy, offering flow inspection, manipulation, and proxy control through a React-based frontend served by a Tornado web server. This interface communicates with the proxy core through HTTP REST APIs and WebSocket connections for real-time updates.

For information about the console interface, see [4.1](). For the command-line interface, see [4.3]().

## Architecture Overview

The web interface consists of three main layers: the `WebMaster` orchestrator, the Tornado-based backend application, and the React frontend. All components communicate through well-defined APIs and WebSocket channels.

Title: mitmweb System Architecture
```mermaid
graph TB
    subgraph "Browser"
        React["React Frontend<br/>(Static Assets)"]
        WebSocket_Client["WebSocket Client"]
    end
    
    subgraph "Backend - mitmproxy.tools.web.master"
        WebMaster["WebMaster<br/>Extends Master"]
        View["View<br/>Flow Management"]
        EventStore["EventStore<br/>Log Events"]
    end
    
    subgraph "Backend - mitmproxy.tools.web.app"
        TornadoApp["Application<br/>Tornado Web App"]
        RequestHandlers["Request Handlers<br/>API Endpoints"]
        ClientConnection["ClientConnection<br/>WebSocket Handler"]
    end
    
    subgraph "Addons"
        WebAuth["WebAuth<br/>Authentication"]
        WebAddon["WebAddon<br/>Configuration"]
    end
    
    React -->|HTTP Requests| TornadoApp
    WebSocket_Client -->|WS Connection| ClientConnection
    
    TornadoApp --> RequestHandlers
    TornadoApp --> ClientConnection
    TornadoApp --> WebAuth
    
    WebMaster --> View
    WebMaster --> EventStore
    WebMaster --> TornadoApp
    WebMaster --> WebAuth
    WebMaster --> WebAddon
    
    RequestHandlers --> View
    ClientConnection --> View
    
    View -.signals.-> WebMaster
    EventStore -.signals.-> WebMaster
    WebMaster -.broadcasts.-> ClientConnection
```

Sources: [mitmproxy/tools/web/master.py:27-53](), [mitmproxy/tools/web/app.py:1-183]()

## WebMaster Class

The `WebMaster` class extends the base `Master` class and serves as the central coordinator for the web interface [mitmproxy/tools/web/master.py:27-29](). It manages the lifecycle of the Tornado HTTP server, coordinates between the proxy core and the web UI, and broadcasts updates to connected clients.

### Initialization and Components

| Component | Type | Purpose |
|-----------|------|---------|
| `view` | `View` | Manages flow filtering, ordering, and storage [mitmproxy/tools/web/master.py:30-30]() |
| `events` | `EventStore` | Stores and manages log entries [mitmproxy/tools/web/master.py:36-36]() |
| `app` | `Application` | Tornado web application with handlers [mitmproxy/tools/web/master.py:53-53]() |
| `proxyserver` | `Proxyserver` | Reference to proxy server addon [mitmproxy/tools/web/master.py:54-54]() |

### Signal Connections

The `WebMaster` connects to various signals to enable real-time updates:

```python
# Flow signals
self.view.sig_view_add.connect(self._sig_view_add)
self.view.sig_view_remove.connect(self._sig_view_remove)
self.view.sig_view_update.connect(self._sig_view_update)
self.view.sig_view_refresh.connect(self._sig_view_refresh)

# Event signals
self.events.sig_add.connect(self._sig_events_add)
self.events.sig_refresh.connect(self._sig_events_refresh)

# Options signals
self.options.changed.connect(self._sig_options_update)

# Server signals
self.proxyserver.servers.changed.connect(self._sig_servers_changed)
```
[mitmproxy/tools/web/master.py:31-55]()

Each signal handler broadcasts updates via `ClientConnection.broadcast()` to all connected WebSocket clients [mitmproxy/tools/web/master.py:57-98](). For example, when a flow is added, the handler at `_sig_view_add` broadcasts a `"flows/add"` message [mitmproxy/tools/web/master.py:57-58]().

### Server Startup

The `running()` method starts the Tornado HTTP server and listens on the configured `web_host` and `web_port` [mitmproxy/tools/web/master.py:104-122](). It uses a `max_buffer_size` of 4GB to accommodate large flow transfers [mitmproxy/tools/web/master.py:109-111]().

Sources: [mitmproxy/tools/web/master.py:27-122]()

## Tornado Application and Request Handlers

The web interface uses Tornado as its HTTP server framework. The `Application` class configures request routing, authentication, and security headers [mitmproxy/tools/web/app.py:23-26]()

### Authentication System

All request handlers inherit from `AuthRequestHandler`, which provides automatic authentication enforcement [mitmproxy/tools/web/app.py:218-273]().

The authentication system supports three mechanisms:
1. **Signed Cookie**: Set after successful authentication [mitmproxy/tools/web/app.py:241-241]().
2. **Bearer Token**: Via `Authorization: Bearer <token>` header [mitmproxy/tools/web/app.py:246-246]().
3. **Query Parameter**: Via `?token=<token>` [mitmproxy/tools/web/app.py:253-253]().

The `WebAuth` addon manages password validation, supporting both plaintext and argon2 hashed passwords [mitmproxy/tools/web/webaddons.py:22-86]().

Sources: [mitmproxy/tools/web/app.py:218-353](), [mitmproxy/tools/web/webaddons.py:22-86]()

## API Endpoints and Flow Serialization

The web interface exposes a comprehensive REST API for flow manipulation, command execution, and proxy control.

### Core Endpoints

| Route | Methods | Handler | Purpose |
|-------|---------|---------|---------|
| `/` | GET, POST | `IndexHandler` | Serve frontend HTML/login form |
| `/flows` | GET | `Flows` | Get all flows as JSON |
| `/flows/dump` | GET, POST | `DumpFlows` | Export/import flows in binary format |
| `/flows/{flow_id}` | PUT, DELETE | `FlowHandler` | Update or delete a flow |
| `/flows/{flow_id}/duplicate` | POST | `DuplicateFlow` | Create a copy of a flow |
| `/flows/{flow_id}/replay` | POST | `ReplayFlow` | Replay a flow |
| `/flows/{flow_id}/resume` | POST | `ResumeFlow` | Resume an intercepted flow |
| `/flows/{flow_id}/kill` | POST | `KillFlow` | Kill a flow |
| `/flows/resume` | POST | `ResumeFlows` | Resume all intercepted flows |
| `/flows/kill` | POST | `KillFlows` | Kill all killable flows |
| `/commands` | GET | `Commands` | List all available commands |
| `/commands/{cmd}` | POST | `ExecuteCommand` | Execute a specific command |

[mitmproxy/tools/web/app.py:881-906]()

### Flow Serialization

Flows are serialized to JSON using the `flow_to_json()` function [mitmproxy/tools/web/app.py:82-203](). This function removes large content payloads to save transmission space, providing `contentLength` and `contentHash` instead [mitmproxy/tools/web/app.py:141-142](). It handles `HTTPFlow`, `TCPFlow`, `UDPFlow`, and `DNSFlow` [mitmproxy/tools/web/app.py:136-203]().

Sources: [mitmproxy/tools/web/app.py:76-906]()

## Real-time Updates via WebSocket

The web interface maintains real-time synchronization with the proxy through WebSocket connections managed by `ClientConnection` [mitmproxy/tools/web/app.py:370-492]().

Title: WebSocket Communication Flow
```mermaid
sequenceDiagram
    participant Browser
    participant ClientConnection
    participant WebMaster
    participant View
    participant ProxyCore
    
    Browser->>ClientConnection: WebSocket Connect
    activate ClientConnection
    ClientConnection->>ClientConnection: Add to connections set
    
    ProxyCore->>View: Flow Added/Updated
    View->>WebMaster: Signal (sig_view_add/update)
    WebMaster->>ClientConnection: broadcast_flow()
    
    loop For Each Connection
        ClientConnection->>ClientConnection: Apply filters
        ClientConnection->>ClientConnection: Serialize flow
        ClientConnection->>Browser: Send JSON message
    end
    
    Browser->>ClientConnection: Update Filter Command
    ClientConnection->>ClientConnection: Parse filter expression
    ClientConnection->>View: Query matching flows
    View-->>ClientConnection: Matching flow IDs
    ClientConnection->>Browser: Filter Update Response
    
    Browser->>ClientConnection: WebSocket Close
    ClientConnection->>ClientConnection: Remove from connections set
    deactivate ClientConnection
```

### Per-Connection Filtering

Each `ClientConnection` maintains its own set of filters, allowing different browser tabs to display different subsets of flows [mitmproxy/tools/web/app.py:418-492](). The filter system uses `mitmproxy.flowfilter` to validate expressions [mitmproxy/tools/web/app.py:446-446]().

Sources: [mitmproxy/tools/web/app.py:370-492](), [mitmproxy/tools/web/master.py:57-98]()

## Frontend Architecture Overview

The web interface frontend is a React-based single-page application built with TypeScript and bundled using Vite. It utilizes Redux for state management, custom React components, and styling modules.

For detailed documentation on frontend components and state management, refer to the child pages:
- For React components, layout panels, and CSS styling, see [React Frontend Components](#4.2.1).
- For Redux store configuration, actions, reducers, and ducks, see [Frontend State Management (Ducks)](#4.2.2).

Sources: [mitmproxy/tools/web/app.py:1-183]()

## Configuration Options and Static Viewer

The web interface is configured through options managed by the `WebAddon` and `WebAuth` addons [mitmproxy/tools/web/webaddons.py:22-122]().

### Web Server Options

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `web_host` | `str` | `"127.0.0.1"` | Web UI host binding [mitmproxy/tools/web/webaddons.py:93-93]() |
| `web_port` | `int` | `8081` | Web UI port [mitmproxy/tools/web/webaddons.py:92-92]() |
| `web_open_browser` | `bool` | `True` | Auto-open browser on startup [mitmproxy/tools/web/webaddons.py:90-90]() |
| `web_password` | `str` | `""` | Password/token for web UI [mitmproxy/tools/web/webaddons.py:32-32]() |
| `web_columns` | `Sequence[str]` | `["tls", "icon", ...]` | Columns shown in flow list [mitmproxy/tools/web/webaddons.py:95-99]() |

### Static Viewer

The `StaticViewer` addon allows exporting a captured session into a standalone directory containing static HTML/JS assets and serialized flow data [mitmproxy/tools/web/static_viewer.py:98-118](). This enables viewing flows without a running mitmproxy instance.

Sources: [mitmproxy/tools/web/webaddons.py:22-152](), [mitmproxy/tools/web/static_viewer.py:1-118]()

## Testing

The web interface includes comprehensive test suites covering API endpoints, WebSocket communication, and authentication in `test/mitmproxy/tools/web/test_app.py` [test/mitmproxy/tools/web/test_app.py:1-636](). It uses `tornado.testing.AsyncHTTPTestCase` to simulate web traffic [test/mitmproxy/tools/web/test_app.py:55-55]().

Sources: [test/mitmproxy/tools/web/test_app.py:1-636]()

---

# Page: React Frontend Components

# React Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/contentviews/_api.py](mitmproxy/contentviews/_api.py)
- [mitmproxy/contentviews/_view_css.py](mitmproxy/contentviews/_view_css.py)
- [mitmproxy/contentviews/_view_javascript.py](mitmproxy/contentviews/_view_javascript.py)
- [test/mitmproxy/contentviews/test__api.py](test/mitmproxy/contentviews/test__api.py)
- [web/src/css/app.less](web/src/css/app.less)
- [web/src/css/badges.less](web/src/css/badges.less)
- [web/src/css/codemirror.less](web/src/css/codemirror.less)
- [web/src/css/command.less](web/src/css/command.less)
- [web/src/css/contentview.less](web/src/css/contentview.less)
- [web/src/css/dropdown.less](web/src/css/dropdown.less)
- [web/src/css/eventlog.less](web/src/css/eventlog.less)
- [web/src/css/flowdetail.less](web/src/css/flowdetail.less)
- [web/src/css/flowtable.less](web/src/css/flowtable.less)
- [web/src/css/footer.less](web/src/css/footer.less)
- [web/src/css/global.less](web/src/css/global.less)
- [web/src/css/header.less](web/src/css/header.less)
- [web/src/css/layout.less](web/src/css/layout.less)
- [web/src/css/modal.less](web/src/css/modal.less)
- [web/src/css/mode.less](web/src/css/mode.less)
- [web/src/css/tabs.less](web/src/css/tabs.less)
- [web/src/js/__tests__/components/EventLog/EventListSpec.tsx](web/src/js/__tests__/components/EventLog/EventListSpec.tsx)
- [web/src/js/__tests__/components/FlowTable/FlowColumnsSpec.tsx](web/src/js/__tests__/components/FlowTable/FlowColumnsSpec.tsx)
- [web/src/js/__tests__/components/FlowTable/FlowRowSpec.tsx](web/src/js/__tests__/components/FlowTable/FlowRowSpec.tsx)
- [web/src/js/__tests__/components/FlowTable/FlowTableHeadSpec.tsx](web/src/js/__tests__/components/FlowTable/FlowTableHeadSpec.tsx)
- [web/src/js/__tests__/components/FlowTable/__snapshots__/FlowColumnsSpec.tsx.snap](web/src/js/__tests__/components/FlowTable/__snapshots__/FlowColumnsSpec.tsx.snap)
- [web/src/js/__tests__/components/FlowTable/__snapshots__/FlowRowSpec.tsx.snap](web/src/js/__tests__/components/FlowTable/__snapshots__/FlowRowSpec.tsx.snap)
- [web/src/js/__tests__/components/FlowTableSpec.tsx](web/src/js/__tests__/components/FlowTableSpec.tsx)
- [web/src/js/__tests__/components/FlowViewSpec.tsx](web/src/js/__tests__/components/FlowViewSpec.tsx)
- [web/src/js/__tests__/components/FooterSpec.tsx](web/src/js/__tests__/components/FooterSpec.tsx)
- [web/src/js/__tests__/components/Header/OptionMenuSpec.tsx](web/src/js/__tests__/components/Header/OptionMenuSpec.tsx)
- [web/src/js/__tests__/components/Header/__snapshots__/MainMenuSpec.tsx.snap](web/src/js/__tests__/components/Header/__snapshots__/MainMenuSpec.tsx.snap)
- [web/src/js/__tests__/components/Header/__snapshots__/OptionMenuSpec.tsx.snap](web/src/js/__tests__/components/Header/__snapshots__/OptionMenuSpec.tsx.snap)
- [web/src/js/__tests__/components/Modal/OptionModalSpec.tsx](web/src/js/__tests__/components/Modal/OptionModalSpec.tsx)
- [web/src/js/__tests__/components/Modes/CaptureSetupSpec.tsx](web/src/js/__tests__/components/Modes/CaptureSetupSpec.tsx)
- [web/src/js/__tests__/components/Modes/LocalDropdownSpec.tsx](web/src/js/__tests__/components/Modes/LocalDropdownSpec.tsx)
- [web/src/js/__tests__/components/Modes/__snapshots__/CaptureSetupSpec.tsx.snap](web/src/js/__tests__/components/Modes/__snapshots__/CaptureSetupSpec.tsx.snap)
- [web/src/js/__tests__/components/Modes/__snapshots__/LocalDropdownSpec.tsx.snap](web/src/js/__tests__/components/Modes/__snapshots__/LocalDropdownSpec.tsx.snap)
- [web/src/js/__tests__/components/Modes/__snapshots__/RegularSpec.tsx.snap](web/src/js/__tests__/components/Modes/__snapshots__/RegularSpec.tsx.snap)
- [web/src/js/__tests__/components/ProxyAppSpec.tsx](web/src/js/__tests__/components/ProxyAppSpec.tsx)
- [web/src/js/__tests__/components/__snapshots__/FlowTableSpec.tsx.snap](web/src/js/__tests__/components/__snapshots__/FlowTableSpec.tsx.snap)
- [web/src/js/__tests__/components/__snapshots__/FlowViewSpec.tsx.snap](web/src/js/__tests__/components/__snapshots__/FlowViewSpec.tsx.snap)
- [web/src/js/__tests__/components/__snapshots__/HeaderSpec.tsx.snap](web/src/js/__tests__/components/__snapshots__/HeaderSpec.tsx.snap)
- [web/src/js/__tests__/components/common/SplitterSpec.tsx](web/src/js/__tests__/components/common/SplitterSpec.tsx)
- [web/src/js/__tests__/components/common/__snapshots__/SplitterSpec.tsx.snap](web/src/js/__tests__/components/common/__snapshots__/SplitterSpec.tsx.snap)
- [web/src/js/__tests__/components/contentviews/CodeEditorSpec.tsx](web/src/js/__tests__/components/contentviews/CodeEditorSpec.tsx)
- [web/src/js/__tests__/components/contentviews/HttpMessageSpec.tsx](web/src/js/__tests__/components/contentviews/HttpMessageSpec.tsx)
- [web/src/js/__tests__/components/contentviews/__snapshots__/CodeEditorSpec.tsx.snap](web/src/js/__tests__/components/contentviews/__snapshots__/CodeEditorSpec.tsx.snap)
- [web/src/js/__tests__/components/contentviews/__snapshots__/HttpMessageSpec.tsx.snap](web/src/js/__tests__/components/contentviews/__snapshots__/HttpMessageSpec.tsx.snap)
- [web/src/js/__tests__/components/contentviews/__snapshots__/LineRendererSpec.tsx.snap](web/src/js/__tests__/components/contentviews/__snapshots__/LineRendererSpec.tsx.snap)
- [web/src/js/__tests__/components/contentviews/__snapshots__/ViewSelectorSpec.tsx.snap](web/src/js/__tests__/components/contentviews/__snapshots__/ViewSelectorSpec.tsx.snap)
- [web/src/js/__tests__/components/helpers/AutoScrollSpec.tsx](web/src/js/__tests__/components/helpers/AutoScrollSpec.tsx)
- [web/src/js/__tests__/ducks/_tflow.ts](web/src/js/__tests__/ducks/_tflow.ts)
- [web/src/js/__tests__/ducks/ui/keyboardSpec.tsx](web/src/js/__tests__/ducks/ui/keyboardSpec.tsx)
- [web/src/js/__tests__/flow/utilsSpec.tsx](web/src/js/__tests__/flow/utilsSpec.tsx)
- [web/src/js/components/CommandBar.tsx](web/src/js/components/CommandBar.tsx)
- [web/src/js/components/EventLog.tsx](web/src/js/components/EventLog.tsx)
- [web/src/js/components/EventLog/EventList.tsx](web/src/js/components/EventLog/EventList.tsx)
- [web/src/js/components/FlowTable.tsx](web/src/js/components/FlowTable.tsx)
- [web/src/js/components/FlowTable/FlowColumns.tsx](web/src/js/components/FlowTable/FlowColumns.tsx)
- [web/src/js/components/FlowTable/FlowRow.tsx](web/src/js/components/FlowTable/FlowRow.tsx)
- [web/src/js/components/FlowView.tsx](web/src/js/components/FlowView.tsx)
- [web/src/js/components/FlowView/Messages.tsx](web/src/js/components/FlowView/Messages.tsx)
- [web/src/js/components/FlowView/TcpMessages.tsx](web/src/js/components/FlowView/TcpMessages.tsx)
- [web/src/js/components/FlowView/UdpMessages.tsx](web/src/js/components/FlowView/UdpMessages.tsx)
- [web/src/js/components/FlowView/WebSocket.tsx](web/src/js/components/FlowView/WebSocket.tsx)
- [web/src/js/components/Footer.tsx](web/src/js/components/Footer.tsx)
- [web/src/js/components/Header/FilterDocs.tsx](web/src/js/components/Header/FilterDocs.tsx)
- [web/src/js/components/Header/FlowMenu.tsx](web/src/js/components/Header/FlowMenu.tsx)
- [web/src/js/components/Header/OptionMenu.tsx](web/src/js/components/Header/OptionMenu.tsx)
- [web/src/js/components/MainView.tsx](web/src/js/components/MainView.tsx)
- [web/src/js/components/Modes/CaptureSetup.tsx](web/src/js/components/Modes/CaptureSetup.tsx)
- [web/src/js/components/Modes/Dns.tsx](web/src/js/components/Modes/Dns.tsx)
- [web/src/js/components/Modes/Local.tsx](web/src/js/components/Modes/Local.tsx)
- [web/src/js/components/Modes/LocalDropdown.tsx](web/src/js/components/Modes/LocalDropdown.tsx)
- [web/src/js/components/Modes/ModeToggle.tsx](web/src/js/components/Modes/ModeToggle.tsx)
- [web/src/js/components/Modes/Regular.tsx](web/src/js/components/Modes/Regular.tsx)
- [web/src/js/components/Modes/Reverse.tsx](web/src/js/components/Modes/Reverse.tsx)
- [web/src/js/components/Modes/Socks.tsx](web/src/js/components/Modes/Socks.tsx)
- [web/src/js/components/Modes/Transparent.tsx](web/src/js/components/Modes/Transparent.tsx)
- [web/src/js/components/Modes/Upstream.tsx](web/src/js/components/Modes/Upstream.tsx)
- [web/src/js/components/Modes/Wireguard.tsx](web/src/js/components/Modes/Wireguard.tsx)
- [web/src/js/components/common/Badge.tsx](web/src/js/components/common/Badge.tsx)
- [web/src/js/components/common/Dropdown.tsx](web/src/js/components/common/Dropdown.tsx)
- [web/src/js/components/common/FileChooser.tsx](web/src/js/components/common/FileChooser.tsx)
- [web/src/js/components/common/Icon.tsx](web/src/js/components/common/Icon.tsx)
- [web/src/js/components/common/Splitter.tsx](web/src/js/components/common/Splitter.tsx)
- [web/src/js/components/contentviews/CodeEditor.tsx](web/src/js/components/contentviews/CodeEditor.tsx)
- [web/src/js/components/contentviews/ContentRenderer.tsx](web/src/js/components/contentviews/ContentRenderer.tsx)
- [web/src/js/components/contentviews/HttpMessage.tsx](web/src/js/components/contentviews/HttpMessage.tsx)
- [web/src/js/components/contentviews/ViewSelector.tsx](web/src/js/components/contentviews/ViewSelector.tsx)
- [web/src/js/components/contentviews/useContentView.tsx](web/src/js/components/contentviews/useContentView.tsx)
- [web/src/js/components/helpers/AutoScroll.tsx](web/src/js/components/helpers/AutoScroll.tsx)
- [web/src/js/ducks/ui/keyboard.tsx](web/src/js/ducks/ui/keyboard.tsx)
- [web/src/js/flow/utils.ts](web/src/js/flow/utils.ts)

</details>



This page documents the architecture, component tree, data flow, and styling system of the mitmweb React frontend, located under `web/src/js/` and `web/src/css/`. The web interface is a single-page React application that communicates with the Tornado backend via WebSockets and REST APIs, rendering real-time network flows, editing requests/responses, managing proxy modes, and executing interactive commands.

---

## 1. Component Hierarchy and Layout Architecture

The frontend application mounts via a root component (`ProxyApp`) which structures the primary screen into a top navigation header, a resizable or split flow table, a flow detail inspection view (`FlowView`), a command execution bar, and a status footer.

```mermaid
graph TD
    ProxyApp["ProxyApp Root Component"] --> Header["Header web/src/js/components/Header/"]
    ProxyApp --> MainSplit["Main Split View web/src/js/components/common/Splitter.tsx"]
    MainSplit --> FlowTable["FlowTable web/src/js/components/FlowTable.tsx"]
    MainSplit --> FlowView["FlowView web/src/js/components/FlowView.tsx"]
    ProxyApp --> CommandBar["CommandBar web/src/js/components/CommandBar.tsx"]
    ProxyApp --> Footer["Footer web/src/js/components/Footer.tsx"]

    Header --> FlowMenu["FlowMenu web/src/js/components/Header/FlowMenu.tsx"]
    Header --> OptionMenu["OptionMenu web/src/js/components/Header/OptionMenu.tsx"]
    
    FlowTable --> FlowColumns["FlowColumns web/src/js/components/FlowTable/FlowColumns.tsx"]
    FlowView --> HttpMessage["HttpMessage web/src/js/components/contentviews/HttpMessage.tsx"]
```
*Diagram 1: Component Tree Hierarchy bridging natural language modules to code file entities.*

Sources: `web/src/js/components/CommandBar.tsx`, `web/src/js/components/FlowTable/FlowColumns.tsx`, `web/src/js/components/contentviews/HttpMessage.tsx`, `web/src/js/components/common/Splitter.tsx`

---

## 2. Flow Table and Column Rendering

The `FlowTable` component renders the list of intercepted or recorded network flows. Each row represents a `Flow` object (`HTTPFlow`, `TCPFlow`, `UDPFlow`, or `DNSFlow`). The table layout, column headers, and individual table cells are defined across `FlowTable.tsx`, `FlowRow.tsx`, and `FlowColumns.tsx`.

### Flow Columns Implementation
Columns are implemented as functional components taking `FlowColumnProps` (`flow`, `rowNumber`) and returning table cell (`<td>`) elements [web/src/js/components/FlowTable/FlowColumns.tsx:25-34](). 

| Column Identifier | File & Entity | Description & Utility |
| :--- | :--- | :--- |
| `tls` | `web/src/js/components/FlowTable/FlowColumns.tsx:36` | Renders a color-coded indicator cell (`col-tls-https` or `col-tls-http`) showing whether TLS is established [web/src/js/components/FlowTable/FlowColumns.tsx:36-47](). |
| `index` | `web/src/js/components/FlowTable/FlowColumns.tsx:50` | Displays the 1-based row index (`rowNumber + 1`) [web/src/js/components/FlowTable/FlowColumns.tsx:50-53](). |
| `icon` | `web/src/js/components/FlowTable/FlowColumns.tsx:70` | Resolves resource type using `getResourceType(flow)` [web/src/js/flow/utils.ts:214]() and maps it to a Lucide icon (`file`, `code`, `braces`, `palette`, `image`, `cable`, `globe`, etc.) [web/src/js/components/FlowTable/FlowColumns.tsx:55-78](). |
| `path` | `web/src/js/components/FlowTable/FlowColumns.tsx:80` | Displays request path (`mainPath(flow)`), replay status badges, interception pause icons, and error warnings [web/src/js/components/FlowTable/FlowColumns.tsx:80-122](). |
| `method` | `web/src/js/components/FlowTable/FlowColumns.tsx:125` | Renders HTTP method inside a `Badge` component [web/src/js/components/FlowTable/FlowColumns.tsx:125-130](). |
| `status` | `web/src/js/components/FlowTable/FlowColumns.tsx:137` | Displays HTTP status code with semantic color classing via `statusClass(code)` [web/src/js/components/FlowTable/FlowColumns.tsx:137-148](). |
| `size` | `web/src/js/components/FlowTable/FlowColumns.tsx:151` | Formats total size using `formatSize(getTotalSize(flow))` [web/src/js/components/FlowTable/FlowColumns.tsx:151-153]() [web/src/js/flow/utils.ts:174](). |
| `time` | `web/src/js/components/FlowTable/FlowColumns.tsx:156` | Computes request duration delta between `startTime(flow)` and `endTime(flow)` [web/src/js/components/FlowTable/FlowColumns.tsx:156-164]() [web/src/js/flow/utils.ts:138-172](). |
| `quickactions` | `web/src/js/components/FlowTable/FlowColumns.tsx:177` | Renders quick-action buttons for resuming intercepted flows or replaying requests [web/src/js/components/FlowTable/FlowColumns.tsx:177-209](). |

Sources: `web/src/js/components/FlowTable/FlowColumns.tsx`, `web/src/js/flow/utils.ts`, `web/src/css/flowtable.less`

---

## 3. Flow View and Content Rendering

When a flow is selected, `FlowView` renders detailed inspection tabs (Request, Response, Detail, Timing, Connection, TLS, or WebSocket messages). Content payloads are managed by specialized content view components.

```mermaid
graph TD
    Selection["Flow Selected in UI"] --> FlowView["FlowView Component"]
    FlowView --> HttpMessage["HttpMessage Component web/src/js/components/contentviews/HttpMessage.tsx"]
    HttpMessage --> CheckMode{"Is Edited?"}
    CheckMode -->|Yes| HttpMessageEdit["HttpMessageEdit (CodeEditor) web/src/js/components/contentviews/CodeEditor.tsx"]
    CheckMode -->|No| HttpMessageView["HttpMessageView"]
    HttpMessageView --> ContentHook["useContentView Hook web/src/js/components/contentviews/useContentView.ts"]
    ContentHook --> FetchAPI["MessageUtils.getContentURL() web/src/js/flow/utils.ts"]
    FetchAPI --> TornadoBackend["Tornado REST API /flows/{id}/content"]
```
*Diagram 2: Data flow for inspecting and editing message content.*

### Message Editing and Viewing
The `HttpMessage` component [web/src/js/components/contentviews/HttpMessage.tsx:23]() switches between `HttpMessageView` and `HttpMessageEdit` states:
- **`HttpMessageView`**: Renders content controls, view selectors (`ViewSelector`), file upload replacement via `FileChooser`, and content rendering via `ContentRenderer` [web/src/js/components/contentviews/HttpMessage.tsx:102-179]().
- **`HttpMessageEdit`**: Leverages `CodeEditor` to modify raw message content and dispatches `flowActions.update()` to persist changes back to the backend [web/src/js/components/contentviews/HttpMessage.tsx:50-94]().

Sources: `web/src/js/components/contentviews/HttpMessage.tsx`, `web/src/js/flow/utils.ts`, `web/src/css/flowdetail.less`

---

## 4. Header Menus and Navigation

The header section (`Header`) provides command shortcuts, filtering inputs, file operations (open, save, clear), and configuration toggles through specialized sub-menus like `FlowMenu` and `OptionMenu`.

- **Filter Bar (`.filter-input`)**: Integrates real-time syntax checking and autocomplete popovers for mitmproxy's filter expression DSL [web/src/css/header.less:158-217]().
- **Connection Indicator**: Displays synchronization state with the backend WebSocket (`init`, `fetching`, `established`, `error`, `offline`) [web/src/css/header.less:219-242]().

Sources: `web/src/css/header.less`

---

## 5. Proxy Modes Configuration Panels

The `Modes` view allows users to dynamically configure proxy operation modes (Regular, Reverse, Transparent, SOCKS5, and WireGuard) directly from the browser UI.

### Reverse Proxy Configuration (`Reverse.tsx`)
The `Reverse` component renders a list of active reverse proxy targets, allowing users to configure target protocols, destination hosts, listen ports, and advanced host bindings [web/src/js/components/Modes/Reverse.tsx:28-59]().

```tsx
export default function Reverse() {
    const servers = useAppSelector((state) => state.modes.reverse);
    // Renders ReverseToggleRow for each server instance
}
```
*Each server row encapsulates a `ModeToggle`, protocol dropdown (`ReverseProxyProtocols`), `ValueEditor` for destination specification, and a `Popover` for advanced listen-host/port settings [web/src/js/components/Modes/Reverse.tsx:61-156]().*

Sources: `web/src/js/components/Modes/Reverse.tsx`, `web/src/css/mode.less`

---

## 6. Command Bar and Modals

The `CommandBar` component [web/src/js/components/CommandBar.tsx:130] implements an interactive command-line interface inside the web UI, mirroring mitmproxy's console command prompt:
- **`CommandHelp`**: Displays argument suggestions, signature help (`help` string containing `->`), command documentation, and matching available commands [web/src/js/components/CommandBar.tsx:87-128]().
- **`Results`**: Renders execution output history with automatic DOM scroll anchoring [web/src/js/components/CommandBar.tsx:55-85]().
- **State & Dispatch**: Interacts with backend command registries via `/commands` endpoints and command history stores (`commands.history.get`, `commands.history.add`) [web/src/js/components/CommandBar.tsx:150-166]().

Sources: `web/src/js/components/CommandBar.tsx`, `web/src/css/command.less`

---

## 7. Styling Architecture (Less & CSS Custom Properties)

The frontend styling relies on LESS stylesheets bundled via Vite [web/src/css/app.less:1-17](). Theme switching and component styling are driven by CSS Custom Properties defined in `:root` and overridden under `[data-theme="dark"]` [web/src/css/global.less:4-192]().

### Semantic Design Token Categories
- **Surfaces**: `--mitmweb-bg`, `--mitmweb-bg-alt`, `--mitmweb-bg-muted`, `--mitmweb-bg-hover`, `--mitmweb-bg-active` [web/src/css/global.less:9-14]().
- **Text & Typography**: `--mitmweb-fg`, `--mitmweb-fg-muted`, `--mitmweb-fg-strong`, font family variables [web/src/css/global.less:16-20]().
- **Borders & Shadows**: `--mitmweb-border`, `--mitmweb-border-light`, `--mitmweb-shadow` [web/src/css/global.less:28-31, 94]().
- **State Colors**: `--mitmweb-info`, `--mitmweb-success`, `--mitmweb-danger`, `--mitmweb-warning` [web/src/css/global.less:42-48]().
- **Row Highlighting & Selection**: `--mitmweb-row-highlight`, `--mitmweb-row-selected` [web/src/css/global.less:82-87]().

Sources: `web/src/css/app.less`, `web/src/css/global.less`, `web/src/css/flowtable.less`, `web/src/css/flowdetail.less`, `web/src/css/header.less`, `web/src/css/mode.less`, `web/src/css/layout.less`

---

# Page: Frontend State Management (Ducks)

# Frontend State Management (Ducks)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/mitmproxy/test_version.py](test/mitmproxy/test_version.py)
- [web/eslint.config.mjs](web/eslint.config.mjs)
- [web/gen/all](web/gen/all)
- [web/gen/backend_consts.py](web/gen/backend_consts.py)
- [web/gen/options_js.py](web/gen/options_js.py)
- [web/gen/state_js.py](web/gen/state_js.py)
- [web/gen/tflow_js.py](web/gen/tflow_js.py)
- [web/jest.config.js](web/jest.config.js)
- [web/setup-global-jest.js](web/setup-global-jest.js)
- [web/setup-jest.js](web/setup-jest.js)
- [web/src/js/__tests__/backends/websocketSpec.tsx](web/src/js/__tests__/backends/websocketSpec.tsx)
- [web/src/js/__tests__/components/EventLog/__snapshots__/EventListSpec.tsx.snap](web/src/js/__tests__/components/EventLog/__snapshots__/EventListSpec.tsx.snap)
- [web/src/js/__tests__/components/FlowView/ConnectionSpec.tsx](web/src/js/__tests__/components/FlowView/ConnectionSpec.tsx)
- [web/src/js/__tests__/components/Header/FileMenuSpec.tsx](web/src/js/__tests__/components/Header/FileMenuSpec.tsx)
- [web/src/js/__tests__/components/Header/FilterInputSpec.tsx](web/src/js/__tests__/components/Header/FilterInputSpec.tsx)
- [web/src/js/__tests__/components/Header/MenuToggleSpec.tsx](web/src/js/__tests__/components/Header/MenuToggleSpec.tsx)
- [web/src/js/__tests__/components/Header/__snapshots__/FileMenuSpec.tsx.snap](web/src/js/__tests__/components/Header/__snapshots__/FileMenuSpec.tsx.snap)
- [web/src/js/__tests__/components/Header/__snapshots__/FilterInputSpec.tsx.snap](web/src/js/__tests__/components/Header/__snapshots__/FilterInputSpec.tsx.snap)
- [web/src/js/__tests__/components/Header/__snapshots__/MenuToggleSpec.tsx.snap](web/src/js/__tests__/components/Header/__snapshots__/MenuToggleSpec.tsx.snap)
- [web/src/js/__tests__/components/Modal/OptionSpec.tsx](web/src/js/__tests__/components/Modal/OptionSpec.tsx)
- [web/src/js/__tests__/components/Modal/__snapshots__/OptionSpec.tsx.snap](web/src/js/__tests__/components/Modal/__snapshots__/OptionSpec.tsx.snap)
- [web/src/js/__tests__/components/__snapshots__/EventLogSpec.tsx.snap](web/src/js/__tests__/components/__snapshots__/EventLogSpec.tsx.snap)
- [web/src/js/__tests__/components/common/__snapshots__/DropdownSpec.tsx.snap](web/src/js/__tests__/components/common/__snapshots__/DropdownSpec.tsx.snap)
- [web/src/js/__tests__/ducks/_tbackendstate.ts](web/src/js/__tests__/ducks/_tbackendstate.ts)
- [web/src/js/__tests__/ducks/flows/_utilsSpec.ts](web/src/js/__tests__/ducks/flows/_utilsSpec.ts)
- [web/src/js/__tests__/ducks/flows/indexSpec.tsx](web/src/js/__tests__/ducks/flows/indexSpec.tsx)
- [web/src/js/__tests__/ducks/modes/localSpec.tsx](web/src/js/__tests__/ducks/modes/localSpec.tsx)
- [web/src/js/__tests__/ducks/modes/regularSpec.tsx](web/src/js/__tests__/ducks/modes/regularSpec.tsx)
- [web/src/js/__tests__/ducks/modes/reverseSpec.tsx](web/src/js/__tests__/ducks/modes/reverseSpec.tsx)
- [web/src/js/__tests__/ducks/modes/utilsSpec.tsx](web/src/js/__tests__/ducks/modes/utilsSpec.tsx)
- [web/src/js/__tests__/ducks/modes/wireguardSpec.tsx](web/src/js/__tests__/ducks/modes/wireguardSpec.tsx)
- [web/src/js/__tests__/ducks/tutils.ts](web/src/js/__tests__/ducks/tutils.ts)
- [web/src/js/__tests__/ducks/ui/optionEditorSpec.tsx](web/src/js/__tests__/ducks/ui/optionEditorSpec.tsx)
- [web/src/js/__tests__/modes/socksSpec.ts](web/src/js/__tests__/modes/socksSpec.ts)
- [web/src/js/__tests__/modes/transparentSpec.ts](web/src/js/__tests__/modes/transparentSpec.ts)
- [web/src/js/__tests__/urlStateSpec.tsx](web/src/js/__tests__/urlStateSpec.tsx)
- [web/src/js/__tests__/utilsSpec.tsx](web/src/js/__tests__/utilsSpec.tsx)
- [web/src/js/app.tsx](web/src/js/app.tsx)
- [web/src/js/backends/consts.ts](web/src/js/backends/consts.ts)
- [web/src/js/backends/websocket.tsx](web/src/js/backends/websocket.tsx)
- [web/src/js/components/FlowView/Connection.tsx](web/src/js/components/FlowView/Connection.tsx)
- [web/src/js/components/FlowView/DnsMessages.tsx](web/src/js/components/FlowView/DnsMessages.tsx)
- [web/src/js/components/Header.tsx](web/src/js/components/Header.tsx)
- [web/src/js/components/Header/FilterInput.tsx](web/src/js/components/Header/FilterInput.tsx)
- [web/src/js/components/Header/FlowListMenu.tsx](web/src/js/components/Header/FlowListMenu.tsx)
- [web/src/js/components/Modal/OptionInput.tsx](web/src/js/components/Modal/OptionInput.tsx)
- [web/src/js/components/Modes.tsx](web/src/js/components/Modes.tsx)
- [web/src/js/components/Modes/MissingMode.tsx](web/src/js/components/Modes/MissingMode.tsx)
- [web/src/js/components/common/HideInStatic.tsx](web/src/js/components/common/HideInStatic.tsx)
- [web/src/js/ducks/backendState.ts](web/src/js/ducks/backendState.ts)
- [web/src/js/ducks/flows/_backend_actions.ts](web/src/js/ducks/flows/_backend_actions.ts)
- [web/src/js/ducks/flows/_utils.ts](web/src/js/ducks/flows/_utils.ts)
- [web/src/js/ducks/flows/index.ts](web/src/js/ducks/flows/index.ts)
- [web/src/js/ducks/modes.ts](web/src/js/ducks/modes.ts)
- [web/src/js/ducks/modes/local.ts](web/src/js/ducks/modes/local.ts)
- [web/src/js/ducks/modes/regular.ts](web/src/js/ducks/modes/regular.ts)
- [web/src/js/ducks/modes/reverse.ts](web/src/js/ducks/modes/reverse.ts)
- [web/src/js/ducks/modes/socks.ts](web/src/js/ducks/modes/socks.ts)
- [web/src/js/ducks/modes/transparent.ts](web/src/js/ducks/modes/transparent.ts)
- [web/src/js/ducks/modes/utils.ts](web/src/js/ducks/modes/utils.ts)
- [web/src/js/ducks/modes/wireguard.ts](web/src/js/ducks/modes/wireguard.ts)
- [web/src/js/ducks/options.ts](web/src/js/ducks/options.ts)
- [web/src/js/ducks/store.ts](web/src/js/ducks/store.ts)
- [web/src/js/ducks/ui/optionsEditor.ts](web/src/js/ducks/ui/optionsEditor.ts)
- [web/src/js/ducks/ui/tabs.ts](web/src/js/ducks/ui/tabs.ts)
- [web/src/js/flow.ts](web/src/js/flow.ts)
- [web/src/js/flow/export.ts](web/src/js/flow/export.ts)
- [web/src/js/modes/socks.ts](web/src/js/modes/socks.ts)
- [web/src/js/urlState.ts](web/src/js/urlState.ts)
- [web/src/js/utils.ts](web/src/js/utils.ts)

</details>



## Purpose and Scope

This page details the frontend state management architecture of `mitmproxy`'s web interface (`mitmweb`). It covers the Redux Toolkit store implementing the modular 'ducks' pattern, data structures for proxy flows, options, interception modes, UI states, backend synchronization via WebSockets (`WebsocketBackend`), URL state bindings, and auto-generated code pipelines located in `web/gen`.

Sources: `[web/src/js/backends/websocket.tsx:1-59]()`, `[web/src/js/ducks/options.ts:1-52]()`, `[web/src/js/__tests__/ducks/tutils.ts:1-116]()`

---

## Store Architecture and the Ducks Pattern

The state container is built using Redux Toolkit (`@reduxjs/toolkit`), adhering to the "ducks" pattern where actions, action creators, and reducers are collocated within feature-specific modules under `web/src/js/ducks/`.

The global `RootState` aggregates multiple slices including flows, options, backend state, event logs, command bars, proxy modes, and UI components (`[web/src/js/__tests__/ducks/tutils.ts:27-213]()`). The store is instantiated via `TStore` or configured with standard middlewares and reducers (`[web/src/js/__tests__/ducks/tutils.ts:215-223]()`).

```mermaid
graph TD
    subgraph "RootStoreCode [web/src/js/ducks/index.ts]"
        RootStore[RootStore] --> flowsSlice[flowsSlice]
        RootStore --> optionsSlice[optionsSlice]
        RootStore --> backendStateSlice[backendStateSlice]
        RootStore --> eventLogSlice[eventLogSlice]
        RootStore --> modesSlice[modesSlice]
        RootStore --> uiSlice[uiSlice]
    end
    subgraph "BackendSyncCode [web/src/js/backends/websocket.tsx]"
        WebsocketBackend[WebsocketBackend] -->|"dispatch(action)"| RootStore
    end
    subgraph "ReactComponentCode [web/src/js/components/]"
        ReactComponent[ReactComponents] -->|"useAppSelector()"| RootStore
        ReactComponent -->|"useAppDispatch() / thunks"| RootStore
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Redux Store Architecture mapping to core codebase entities.*

Sources: `[web/src/js/__tests__/ducks/tutils.ts:27-223]()`, `[web/src/js/backends/websocket.tsx:45-59]()`

---

## Flow Management and Data Models

Traffic captured by mitmproxy (HTTP, TCP, UDP, and DNS flows) is managed centrally in the `flows` duck. The flow model supports rich representation, indexing, sorting, and filtering.

### Flow Types and Structures
Flow definitions are strongly typed in `[web/src/js/flow.ts:1-161]()`:
* `HTTPFlow`: Encapsulates `HTTPMessage`, `HTTPRequest`, `HTTPResponse`, and `WebSocketData` (`[web/src/js/flow.ts:20-25]()`).
* `TCPFlow` / `UDPFlow`: Encapsulates message metadata (`[web/src/js/flow.ts:27-35]()`).
* `DNSFlow`: Encapsulates DNS queries, responses, questions, and resource records (`[web/src/js/flow.ts:125-161]()`).
* `Connection`, `Client`, `Server`, `Certificate`: Models underlying transport parameters, TLS handshakes, SNI, ALPN, ciphers, and peer/socket names (`[web/src/js/flow.ts:45-82]()`).

Sources: `[web/src/js/flow.ts:1-161]()`

---

## Options and Interception Configurations

The `options` duck manages mitmproxy's runtime configuration parameters (e.g., `anticache`, `body_size_limit`, `connection_strategy`, `listen_port`) (`[web/src/js/ducks/options.ts:1-52]()`, `[web/src/js/__tests__/ducks/tutils.ts:29-58]()`).

* **`OPTIONS_RECEIVE`**: Action handling initialization and bulk option synchronization from the backend (`[web/src/js/ducks/options.ts:20-41]()`).
* **`OPTIONS_UPDATE`**: Action handling incremental updates to configuration attributes (`[web/src/js/ducks/options.ts:22-48]()`).
* **`update(name, value)`**: Thunk action creator that dispatches UI editor status via `optionsEditor` and performs asynchronous puts to `/options` via `pureSendUpdate` (`[web/src/js/ducks/options.ts:54-81]()`).

```mermaid
sequenceDiagram
    participant OptionsComp as "Options Component"
    participant ThunkUpdate as "update() [web/src/js/ducks/options.ts]"
    participant FetchApiPut as "fetchApi.put() [web/src/js/utils.ts]"
    participant BackendServer as "mitmproxy Server"

    OptionsComp->>ThunkUpdate: "dispatch(update(name, value))"
    ThunkUpdate->>OptionsComp: "dispatch(startUpdate())"
    ThunkUpdate->>FetchApiPut: "pureSendUpdate(name, value, dispatch)"
    FetchApiPut->>BackendServer: "PUT /options"
    BackendServer-->>FetchApiPut: "200 OK"
    FetchApiPut-->>ThunkUpdate: "Response Success"
    ThunkUpdate->>OptionsComp: "dispatch(updateSuccess())"
```
*Figure 2: Option Update Flow sequence from UI component to backend code entities.*

Sources: `[web/src/js/ducks/options.ts:1-81]()`, `[web/src/js/utils.ts:115-124]()`

---

## Backend WebSocket Connection (`WebsocketBackend`)

Real-time synchronization between the Python backend and the React frontend is handled by `WebsocketBackend` defined in `[web/src/js/backends/websocket.tsx:45-195]()`.

### Core Responsibilities
* **Connection Lifecycle**: Establishes a WebSocket connection at `./updates` (using `location.origin` mapped to `ws://` or `wss://`) (`[web/src/js/backends/websocket.tsx:61-73]()`).
* **Initial State Fetching**: On opening (`onOpen`), dispatches `connectionActions.startFetching()`, fetches initial states (`Resource.State`, `Resource.Flows`, `Resource.Events`, `Resource.Options`) via REST endpoints, and then dispatches `connectionActions.finishFetching()` (`[web/src/js/backends/websocket.tsx:75-90]()`).
* **Message Queueing**: Queues outgoing messages if the socket is in the `CONNECTING` state via `sendMessage()` (`[web/src/js/backends/websocket.tsx:170-178]()`).
* **Filter Synchronization**: Subscribes to store updates (`onStoreUpdate`) and forwards modified search/highlight filters to the backend using `flows/updateFilter` messages (`[web/src/js/backends/websocket.tsx:92-109]()`).
* **Dispatch Routing**: Routes incoming JSON messages through `onMessage()` to appropriate duck actions (`FLOWS_ADD`, `FLOWS_UPDATE`, `EVENTS_ADD`, `OPTIONS_UPDATE`, `STATE_UPDATE`) (`[web/src/js/backends/websocket.tsx:123-168]()`).

Sources: `[web/src/js/backends/websocket.tsx:45-195]()`

---

## URL State Synchronization

URL parameters and app states are synchronized to support bookmarking, deep linking, and shareable UI states via helpers implemented in `[web/src/js/urlState.ts:1-1]()`. Changes to filters, selected flows, or active tabs synchronize bidirectionally with browser query strings (`[web/src/js/__tests__/urlStateSpec.tsx:1-1]()`).

Sources: `[web/src/js/__tests__/urlStateSpec.tsx:1-1]()`, `[web/src/js/urlState.ts:1-1]()`

---

## Generated Code (`web/gen`)

To maintain schema consistency between the Python backend and TypeScript frontend, code generation scripts (such as `[web/gen/state_js.py:1-1]()`) compile Python configuration state definitions, schemas, and backend constants into TypeScript types and mock structures (e.g., `[web/src/js/__tests__/ducks/_tbackendstate.ts:1-58]()`, `[web/src/js/ducks/_options_gen.ts]()`).

Sources: `[web/gen/state_js.py:1-1]()`, `[web/src/js/__tests__/ducks/_tbackendstate.ts:1-3]()`

---

# Page: Command-line Interface (mitmdump)

# Command-line Interface (mitmdump)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [mitmproxy/addons/dumper.py](mitmproxy/addons/dumper.py)
- [mitmproxy/addons/savehar.py](mitmproxy/addons/savehar.py)
- [mitmproxy/addons/termlog.py](mitmproxy/addons/termlog.py)
- [mitmproxy/io/har.py](mitmproxy/io/har.py)
- [mitmproxy/log.py](mitmproxy/log.py)
- [mitmproxy/net/http/headers.py](mitmproxy/net/http/headers.py)
- [mitmproxy/test/tflow.py](mitmproxy/test/tflow.py)
- [test/mitmproxy/addons/test_dumper.py](test/mitmproxy/addons/test_dumper.py)
- [test/mitmproxy/addons/test_savehar.py](test/mitmproxy/addons/test_savehar.py)
- [test/mitmproxy/addons/test_termlog.py](test/mitmproxy/addons/test_termlog.py)
- [test/mitmproxy/data/flows/compressed.zhar](test/mitmproxy/data/flows/compressed.zhar)
- [test/mitmproxy/data/flows/corrupted_gzip_body.har](test/mitmproxy/data/flows/corrupted_gzip_body.har)
- [test/mitmproxy/data/flows/corrupted_gzip_body.mitm](test/mitmproxy/data/flows/corrupted_gzip_body.mitm)
- [test/mitmproxy/data/flows/diff_data.har](test/mitmproxy/data/flows/diff_data.har)
- [test/mitmproxy/data/flows/error_log.har](test/mitmproxy/data/flows/error_log.har)
- [test/mitmproxy/data/flows/event_stream.har](test/mitmproxy/data/flows/event_stream.har)
- [test/mitmproxy/data/flows/event_stream.mitm](test/mitmproxy/data/flows/event_stream.mitm)
- [test/mitmproxy/data/flows/incomplete_log.har](test/mitmproxy/data/flows/incomplete_log.har)
- [test/mitmproxy/data/flows/successful_log.har](test/mitmproxy/data/flows/successful_log.har)
- [test/mitmproxy/data/har_files/chrome.json](test/mitmproxy/data/har_files/chrome.json)
- [test/mitmproxy/data/har_files/firefox.json](test/mitmproxy/data/har_files/firefox.json)
- [test/mitmproxy/data/har_files/safari.json](test/mitmproxy/data/har_files/safari.json)
- [test/mitmproxy/io/test_har.py](test/mitmproxy/io/test_har.py)
- [test/mitmproxy/net/http/test_headers.py](test/mitmproxy/net/http/test_headers.py)
- [test/mitmproxy/test_log.py](test/mitmproxy/test_log.py)
- [test/mitmproxy/tools/console/test_master.py](test/mitmproxy/tools/console/test_master.py)
- [test/mitmproxy/tools/test_dump.py](test/mitmproxy/tools/test_dump.py)

</details>



This page documents mitmproxy's command-line interface tool `mitmdump`, which provides a non-interactive way to intercept, display, and potentially modify network traffic. For information about the interactive console interface, see [Console Interface (mitmproxy)](4.1).

## Overview

`mitmdump` is the command-line counterpart to mitmproxy. It functions similarly to `tcpdump` but specifically for application-layer protocols like HTTP, DNS, and TCP/UDP. It is built on the `DumpMaster` class, which orchestrates the event loop and addon system without a terminal UI.

```mermaid
graph TB
    subgraph "mitmdumpTool"
        DM["DumpMaster"]
        TM["TermLog"]
        D["Dumper"]
        SH["SaveHar"]
    end

    subgraph "CoreSubsystems"
        M["Master"]
        AM["AddonManager"]
        OPT["Options"]
    end

    DM -- "inherits" --> M
    DM -- "registers" --> TM
    DM -- "registers" --> D
    DM -- "registers" --> SH
    M --> AM
    M --> OPT
    
    D -- "outputs to" --> STDOUT["sys.stdout"]
    TM -- "outputs to" --> STDOUT
    SH -- "outputs to" --> HAR[".har file"]
```

Sources: `[mitmproxy/addons/termlog.py:13-35]()`, `[mitmproxy/addons/savehar.py:30-48]()`

## DumpMaster and Terminal Logging

The `DumpMaster` class is the entry point for `mitmdump`. Unlike `ConsoleMaster`, it does not initialize a complex UI layout. Instead, it focuses on:
1. **TermLog Addon**: Handles general log messages (info, error, debug) using the standard Python `logging` module. It uses `TermLogHandler` to format logs with colors and timestamps `[mitmproxy/addons/termlog.py:37-50]()`.
2. **Dumper Addon**: Specifically handles the formatting and printing of `Flow` objects (HTTP, DNS, TCP, etc.) to the console `[mitmproxy/addons/dumper.py:48-52]()`.

### Logging and Verbosity
The `termlog_verbosity` option `[mitmproxy/addons/termlog.py:20-23]()` controls the threshold for general log messages. `MitmFormatter` `[mitmproxy/log.py:36-67]()` applies ANSI color codes (via `miniclick`) if the output stream supports VT codes. The logging system includes an `ALERT` level `[mitmproxy/log.py:16-23]()` used to draw attention to critical events even in non-interactive modes. If the `TermLogHandler` encounters an `OSError` while printing, it triggers an immediate `sys.exit(1)` to prevent silent failures `[mitmproxy/addons/termlog.py:44-50]()`.

Sources: `[mitmproxy/addons/termlog.py:13-50]()`, `[mitmproxy/log.py:16-67]()`

## The Dumper Addon

The `Dumper` addon `[mitmproxy/addons/dumper.py:48-52]()` is responsible for the "traffic log" seen in `mitmdump`. It translates complex flow objects into human-readable terminal output.

### Detail Levels (`flow_detail`)
The verbosity of flow output is controlled by the `flow_detail` option `[mitmproxy/addons/dumper.py:55-67]()`:

| Level | Description | Implementation |
| :--- | :--- | :--- |
| 0 | Quiet | No output `[mitmproxy/addons/dumper.py:61]()`. |
| 1 | Normal | Shortened URL + status code. Truncates URLs to terminal width `[mitmproxy/addons/dumper.py:177-182]()`. |
| 2 | Verbose | Full URL + response status code and HTTP headers `[mitmproxy/addons/dumper.py:63]()`. |
| 3 | Very Verbose | Level 2 + truncated message content (cutoff at `content_view_lines_cutoff`) `[mitmproxy/addons/dumper.py:64]()`. |
| 4 | Debug | Level 3 + nothing is truncated `[mitmproxy/addons/dumper.py:65]()`. |

### Flow Filtering
The `dumper_filter` option allows users to limit output to specific traffic `[mitmproxy/addons/dumper.py:75-77]()`. The addon parses this into a `flowfilter.TFilter` during configuration `[mitmproxy/addons/dumper.py:79-88]()`.

```mermaid
flowchart TD
    subgraph "DumperHookExecution"
        A["Event: response() / error()"] --> B{"self.filter?"}
        B -- "Yes" --> B2{"self.filter(flow)?"}
        B2 -- "No" --> C["Discard Output"]
        B2 -- "Yes" --> D{"flow_detail > 0?"}
        B -- "No" --> D
        D -- "Yes" --> E["echo_flow(flow)"]
    end

    subgraph "FormattingLogic"
        E --> F["_echo_request_line"]
        E --> G["_echo_headers"]
        E --> H["_echo_message"]
        H --> I["contentviews.prettify_message"]
        I --> J["mitmproxy_rs.syntax_highlight.highlight"]
    end
```

Sources: `[mitmproxy/addons/dumper.py:48-88]()`, `[mitmproxy/addons/dumper.py:113-146]()`

## Protocol Support in mitmdump

`mitmdump` provides specialized formatting for various protocols beyond standard HTTP.

### TCP and UDP Support
For non-HTTP streams, `mitmdump` displays message direction and content:
- **TCP**: `tcp_message` hook prints data chunks using `_echo_message` `[mitmproxy/addons/dumper.py:113-146]`.
- **UDP**: `udp_message` hook prints datagrams `[mitmproxy/addons/dumper.py:113-146]`.

Sources: `[mitmproxy/addons/dumper.py:48-192]()`, `[mitmproxy/test/tflow.py:21-64]()`

## Export and HAR Support

`mitmdump` supports extensive data persistence through the `SaveHar` addon `[mitmproxy/addons/savehar.py:30-48]()`.

1. **HAR Export**: Enabled via the `hardump` option `[mitmproxy/addons/savehar.py:78-88]()`. It collects flows in memory and serializes them to HTTP Archive format on exit `[mitmproxy/addons/savehar.py:122-129]()`.
2. **Filtering**: The `save_stream_filter` option restricts which flows are included in the HAR export `[mitmproxy/addons/savehar.py:90-99]()`.

```mermaid
graph LR
    subgraph "DataPersistence"
        F["HTTPFlow"] -- "make_har()" --> HAR_DICT["JSON Dict"]
        HAR_DICT -- "json.dumps" --> HAR_FILE[".har file"]
        HAR_FILE -- "zlib.compress" --> ZHAR[".zhar file"]
    end
    
    subgraph "TimingCalculation"
        F -- "timestamp_tcp_setup" --> CONN["connect time"]
        F -- "timestamp_tls_setup" --> SSL["ssl time"]
        F -- "timestamp_start/end" --> SEND["send/wait/receive"]
    end
```

Sources: `[mitmproxy/addons/savehar.py:30-178]()`

## Implementation Detail: Content Rendering

When `flow_detail >= 3`, `mitmdump` invokes the `contentviews` registry via `prettify_message` `[mitmproxy/addons/dumper.py:113-122]()`. This logic "prettifies" bodies (e.g., formatting JSON or XML). 

If syntax highlighting is possible, the `mitmproxy_rs.syntax_highlight` module is called to apply terminal colors to the formatted text based on the `CONTENTVIEW_STYLES` map `[mitmproxy/addons/dumper.py:38-45]()`.

| Style Tag | Color | Implementation |
| :--- | :--- | :--- |
| `name` | Yellow | `[mitmproxy/addons/dumper.py:39]()` |
| `string` | Green | `[mitmproxy/addons/dumper.py:40]()` |
| `number` | Blue | `[mitmproxy/addons/dumper.py:41]()` |
| `boolean` | Magenta | `[mitmproxy/addons/dumper.py:42]()` |
| `error` | Red | `[mitmproxy/addons/dumper.py:44]()` |

Sources: `[mitmproxy/addons/dumper.py:38-45]()`, `[mitmproxy/addons/dumper.py:113-146]()`

---

# Page: Addon System

# Addon System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addonmanager.py](mitmproxy/addonmanager.py)
- [mitmproxy/addons/errorcheck.py](mitmproxy/addons/errorcheck.py)
- [mitmproxy/addons/script.py](mitmproxy/addons/script.py)
- [mitmproxy/hooks.py](mitmproxy/hooks.py)
- [mitmproxy/master.py](mitmproxy/master.py)
- [mitmproxy/test/taddons.py](mitmproxy/test/taddons.py)
- [test/mitmproxy/addons/test_errorcheck.py](test/mitmproxy/addons/test_errorcheck.py)
- [test/mitmproxy/addons/test_script.py](test/mitmproxy/addons/test_script.py)
- [test/mitmproxy/proxy/test_server.py](test/mitmproxy/proxy/test_server.py)
- [test/mitmproxy/test_addonmanager.py](test/mitmproxy/test_addonmanager.py)

</details>



The mitmproxy addon system provides an extensible framework for adding and customizing functionality. It allows both built-in and user-defined components to hook into the proxy's event lifecycle, define commands, and manipulate traffic flows. This page explains how the addon system works internally, how addons are managed, and how they interact with the rest of mitmproxy.

For detailed information on specific sub-topics, see the child pages:
- Addon Architecture and Lifecycle: [Addon Architecture and Lifecycle](#5.1)
- Core Built-in Addons: [Core Built-in Addons](#5.2)
- Script System: [Script System](#5.3)
- Flow Filtering and Manipulation: [Flow Filtering and Manipulation](#5.4)

## Core Components of the Addon System

The addon system consists of several key classes and modules that work together to provide extensibility:

### Addon System Architecture
The following diagram bridges the high-level concepts to the specific classes in the codebase.

```mermaid
graph TD
    subgraph "Addon System Core (mitmproxy/)"
        Master["Master [mitmproxy/master.py:19]"] -- "owns" --> AddonManager["AddonManager [mitmproxy/addonmanager.py:131]"]
        Master -- "owns" --> CommandManager["CommandManager [mitmproxy/command.py]"]
        
        AddonManager -- "manages" --> Addon["Addon (Any Class)"]
        AddonManager -- "manages" --> ScriptLoader["ScriptLoader [mitmproxy/addons/script.py:153]"]
        
        ScriptLoader -- "spawns" --> Script["Script [mitmproxy/addons/script.py:78]"]
        Script -- "loads" --> UserModule["User Module (Python Script)"]
        
        Addon -- "defines" --> Hook["Hook Methods (e.g. request(), response())"]
        Addon -- "registers" --> Command["@command.command [mitmproxy/command.py]"]
        
        CommandManager -- "dispatches" --> Command
    end
```
Sources: 
- [mitmproxy/master.py:33-35]()
- [mitmproxy/addonmanager.py:131-136]()
- [mitmproxy/addons/script.py:153-160]()
- [mitmproxy/addons/script.py:78-80]()

### AddonManager
The `AddonManager` class defined in `mitmproxy/addonmanager.py` is the central orchestrator [mitmproxy/addonmanager.py:131-136](). It maintains the active addon `chain` and a `lookup` table for quick access by name. It handles:
1. **Registration**: Validating and adding new addons via `register()` and `add()` [mitmproxy/addonmanager.py:158-205]().
2. **Event Propagation**: Dispatching lifecycle hooks (`load`, `running`, `done`) and flow-specific hooks (`request`, `response`) [mitmproxy/addonmanager.py:232-262]().
3. **Hierarchy Management**: Recursively traversing nested sub-addons using `traverse()` [mitmproxy/addonmanager.py:110-117]().

Sources:
- [mitmproxy/addonmanager.py:110-117]()
- [mitmproxy/addonmanager.py:131-136]()
- [mitmproxy/addonmanager.py:158-205]()
- [mitmproxy/addonmanager.py:232-262]()

### Command System Integration
Commands are decorated functions exposed to the user interface and other addons. The `CommandManager` instance owned by `Master` collects these commands from registered addons during the loading phase [mitmproxy/master.py:34](), [mitmproxy/addonmanager.py:194]().

Sources:
- [mitmproxy/master.py:34]()
- [mitmproxy/addonmanager.py:194]()

## Addon Lifecycle

Each addon follows a strict lifecycle managed by `Master` and `AddonManager`.

### Lifecycle Sequence
The following diagram maps the logical lifecycle to the internal hook classes and method calls.

```mermaid
sequenceDiagram
    participant M as Master [mitmproxy/master.py:19]
    participant AM as AddonManager [mitmproxy/addonmanager.py:131]
    participant A as Addon (User Code)

    M->>AM: "add(addon)" [mitmproxy/addonmanager.py:203]
    AM->>A: "invoke load(Loader)" [LoadHook] [mitmproxy/addonmanager.py:189]
    Note over A: loader.add_option(), loader.add_command()
    
    M->>AM: "_configure_all(updated)" [mitmproxy/addonmanager.py:138]
    AM->>A: "invoke configure(updated)" [ConfigureHook] [mitmproxy/addonmanager.py:232]
    
    M->>AM: "trigger_event(RunningHook)" [mitmproxy/master.py:104]
    AM->>A: "invoke running()" [mitmproxy/addonmanager.py:246]
    
    rect loop ["Traffic Loop"]
        M->>AM: "handle_lifecycle(FlowHook)" [mitmproxy/master.py:145]
        AM->>A: "invoke request(flow) / response(flow)" [mitmproxy/addonmanager.py:246]
    end
    
    M->>AM: "done()" [mitmproxy/master.py:106]
    AM->>A: "invoke done()" [DoneHook] [mitmproxy/addonmanager.py:246]
```
Sources:
- [mitmproxy/master.py:19-22]()
- [mitmproxy/addonmanager.py:131-136]()
- [mitmproxy/addonmanager.py:203-205]()
- [mitmproxy/addonmanager.py:189]()
- [mitmproxy/addonmanager.py:138-140]()
- [mitmproxy/addonmanager.py:232-235]()
- [mitmproxy/master.py:104-105]()
- [mitmproxy/addonmanager.py:246-249]()
- [mitmproxy/master.py:145]()
- [mitmproxy/master.py:106-108]()

### Hook Execution and Safety
Hooks can be triggered synchronously via `trigger()` or asynchronously via `trigger_event()` [mitmproxy/addonmanager.py:232-246](). The `safecall()` context manager catches exceptions and ensures that errors in individual addons are logged without crashing the entire proxy process [mitmproxy/addonmanager.py:44-60]().

For detailed documentation, see [Addon Architecture and Lifecycle](#5.1).

Sources:
- [mitmproxy/addonmanager.py:44-60]()
- [mitmproxy/addonmanager.py:232-246]()

## The Script System

The `ScriptLoader` class in `mitmproxy/addons/script.py` manages loading user Python scripts as active addons [mitmproxy/addons/script.py:153-156](). 

- **Loading**: `load_script()` utilizes `importlib.machinery.SourceFileLoader` to load modules dynamically [mitmproxy/addons/script.py:23-38]().
- **Reloading**: The `Script` class runs an asynchronous `watcher()` task that polls file modification times (`mtime`) and reloads modules automatically [mitmproxy/addons/script.py:78-150]().
- **Command Execution**: The `script_run` command executes a script against a sequence of flows [mitmproxy/addons/script.py:168-189]().

For details, see [Script System](#5.3).

Sources:
- [mitmproxy/addons/script.py:23-38]()
- [mitmproxy/addons/script.py:78-150]()
- [mitmproxy/addons/script.py:153-156]()
- [mitmproxy/addons/script.py:168-189]()

## Core Built-in Addons and Flow Manipulation

Mitmproxy ships with standard built-in addons that handle foundational features, such as `Core` (`mitmproxy/addons/core.py`), which implements core commands like `set`, `flow.resume`, `flow.mark`, and `flow.kill`. 

For comprehensive documentation on built-in addons, see [Core Built-in Addons](#5.2). For details on filtering and data manipulation APIs, see [Flow Filtering and Manipulation](#5.4).

Sources:
- [mitmproxy/master.py:33-40]()

## Summary of Child Pages

- Addon Architecture and Lifecycle: [Addon Architecture and Lifecycle](#5.1)
- Core Built-in Addons: [Core Built-in Addons](#5.2)
- Script System: [Script System](#5.3)
- Flow Filtering and Manipulation: [Flow Filtering and Manipulation](#5.4)

---

# Page: Addon Architecture and Lifecycle

# Addon Architecture and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addonmanager.py](mitmproxy/addonmanager.py)
- [mitmproxy/addons/script.py](mitmproxy/addons/script.py)
- [mitmproxy/exceptions.py](mitmproxy/exceptions.py)
- [mitmproxy/master.py](mitmproxy/master.py)
- [mitmproxy/script/__init__.py](mitmproxy/script/__init__.py)
- [mitmproxy/script/concurrent.py](mitmproxy/script/concurrent.py)
- [mitmproxy/test/taddons.py](mitmproxy/test/taddons.py)
- [test/mitmproxy/addons/test_script.py](test/mitmproxy/addons/test_script.py)
- [test/mitmproxy/data/addonscripts/concurrent_decorator.py](test/mitmproxy/data/addonscripts/concurrent_decorator.py)
- [test/mitmproxy/data/addonscripts/concurrent_decorator_class.py](test/mitmproxy/data/addonscripts/concurrent_decorator_class.py)
- [test/mitmproxy/data/addonscripts/concurrent_decorator_err.py](test/mitmproxy/data/addonscripts/concurrent_decorator_err.py)
- [test/mitmproxy/proxy/test_server.py](test/mitmproxy/proxy/test_server.py)
- [test/mitmproxy/script/test_concurrent.py](test/mitmproxy/script/test_concurrent.py)
- [test/mitmproxy/test_addonmanager.py](test/mitmproxy/test_addonmanager.py)

</details>



This page explains mitmproxy's addon system architecture, focusing on the `AddonManager` class, the lifecycle of an addon, event propagation mechanisms, the concurrent execution model, and the specialized script loading system.

## Overview

Mitmproxy uses an event-driven addon architecture where functionality is modularized into components that respond to network events. The `AddonManager` orchestrates all addons, managing their registration and distributing events to registered handlers. Addons can be built-in components, user scripts, or dynamically registered Python objects.

**Addon System Architecture (Code Entity Space)**
```mermaid
graph TB
    Master["Master mitmproxy/master.py"] --> AddonManager["AddonManager mitmproxy/addonmanager.py"]
    Master --> CommandManager["CommandManager mitmproxy/command.py"]
    Master --> Options["Options mitmproxy/options.py"]
    
    AddonManager --> Chain["self.chain List[Addon]"]
    AddonManager --> Lookup["self.lookup Dict[str, Addon]"]
    
    Chain --> Builtin["Built-in Addons e.g., ProxyServer, TlsConfig"]
    Chain --> ScriptAddon["Script Addons mitmproxy/addons/script.py"]
    Chain --> CustomAddon["Custom Addons"]
    
    AddonManager -- "trigger_event()" --> EventPropagation["Event Propagation"]
    EventPropagation --> Builtin
    EventPropagation --> ScriptAddon
    EventPropagation --> CustomAddon
    
    Options -- "changed signal" --> AddonManager
    AddonManager -- "hooks.ConfigureHook" --> Chain
```
Sources: [mitmproxy/master.py:33-35](), [mitmproxy/addonmanager.py:132-137]()

## The AddonManager and Registration

The `AddonManager` is the central orchestrator instantiated by the `Master` class [mitmproxy/master.py:35](). It maintains the order of execution and provides the interface for dispatching hooks.

**AddonManager Methods and Data Flow (Code Entity Space)**
```mermaid
graph TB
    subgraph "AddonManager Class [mitmproxy/addonmanager.py]"
        Register["register(addon)<br/>line 158"]
        Add["add(*addons)<br/>line 198"]
        Remove["remove(addon)<br/>line 206"]
        Get["get(name)<br/>line 150"]
        TriggerEvent["trigger_event(event)<br/>line 285"]
        Trigger["trigger(event)<br/>line 296"]
        InvokeAddon["invoke_addon(addon, event)<br/>line 264"]
    end
    
    Register --> LoadHook["Trigger LoadHook<br/>line 189"]
    Register --> UpdateLookup["Update self.lookup<br/>line 192"]
    Register --> CollectCommands["Collect Commands<br/>line 194"]
    
    TriggerEvent --> IterChain["Iterate self.chain<br/>line 289"]
    IterChain --> InvokeAddon
    InvokeAddon --> IterHooks["_iter_hooks(addon, event)<br/>line 243"]
    IterHooks --> TraverseAddons["traverse() nested addons<br/>line 110"]
```
Sources: [mitmproxy/addonmanager.py:131-308]()

### Key Data Structures
The manager utilizes two primary collections:
*   **`self.chain`**: An ordered list of top-level addons. The sequence in this list determines the order of event processing [mitmproxy/addonmanager.py:134]().
*   **`self.lookup`**: A dictionary mapping addon names to instances. Names are derived from the `.name` attribute or the lowercase class name via `_get_name()` [mitmproxy/addonmanager.py:20-21](), [mitmproxy/addonmanager.py:133]().

### Addon Registration and Command Collection
When an addon is added via `register()`, the manager:
1.  Recursively traverses the addon and its sub-addons using `traverse()` [mitmproxy/addonmanager.py:177](), [mitmproxy/addonmanager.py:110-118]().
2.  Triggers the `LoadHook` [mitmproxy/addonmanager.py:189]().
3.  Registers the addon in the `lookup` table [mitmproxy/addonmanager.py:192]().
4.  Calls `collect_commands()` on the `CommandManager` to register any methods decorated with `@command.command` [mitmproxy/addonmanager.py:194]().

Sources: [mitmproxy/addonmanager.py:110-210]()

## Addon Lifecycle Hooks

Addons transition through a specific lifecycle managed by the `Master` and `AddonManager`.

| Hook | Class | Description |
| :--- | :--- | :--- |
| `load` | `LoadHook` | Called when addon is first loaded. Receives a `Loader` for options/commands [mitmproxy/addonmanager.py:121-128](). |
| `configure` | `ConfigureHook` | Called when options change. Receives a set of updated keys [mitmproxy/addonmanager.py:139](). |
| `running` | `RunningHook` | Called when mitmproxy is fully started and proxy servers are up [mitmproxy/master.py:104](). |
| `done` | `DoneHook` | Called during shutdown [mitmproxy/master.py:107](). |

### Event Propagation
Events are propagated through two main methods:
*   **`trigger_event(event)`**: Asynchronous propagation. It iterates through the chain and calls `invoke_addon` for each [mitmproxy/addonmanager.py:285-294]().
*   **`trigger(event)`**: Synchronous propagation. It logs an error if an asynchronous hook is encountered [mitmproxy/addonmanager.py:296-308]().

Sources: [mitmproxy/master.py:103-111](), [mitmproxy/addonmanager.py:121-140]()

## Script System and Reloader

Mitmproxy allows users to load Python files as addons. This is managed by the `Script` class [mitmproxy/addons/script.py:77]() and the `ScriptLoader` addon [mitmproxy/addons/script.py:153]().

**Script Loading and Watching**
```mermaid
graph LR
    ScriptLoader["ScriptLoader mitmproxy/addons/script.py"] --> Script["Script Addon"]
    Script -- "watcher() task" --> FS["File System"]
    FS -- "mtime change" --> Script
    Script -- "loadscript()" --> Module["load_script(path)"]
    Module -- "exec_module" --> Addon["User Addon Module"]
    Script -- "register" --> AddonManager
```
Sources: [mitmproxy/addons/script.py:23-58](), [mitmproxy/addons/script.py:113-132]()

### Key Script Features
*   **Hot Reloading**: If enabled, the `watcher()` coroutine monitors the file's `st_mtime` every `ReloadInterval` and reloads the script automatically [mitmproxy/addons/script.py:133-150](). `ReloadInterval` is set to `1` second by default but can be modified for testing [mitmproxy/addons/script.py:74](), [test/mitmproxy/addons/test_script.py:18]().
*   **Module Isolation**: Each script is loaded into a unique module namespace under `__mitmproxy_script__` using `importlib` [mitmproxy/addons/script.py:24-38]().
*   **`script.run` Command**: Allows simulating a full lifecycle (using `eventsequence.iterate`) for a script against specific flows [mitmproxy/addons/script.py:168-189]().

Sources: [mitmproxy/addons/script.py:23-199](), [test/mitmproxy/addons/test_script.py:18]()

## Concurrent Addons

To prevent blocking the main event loop, mitmproxy provides a `@concurrent` decorator [mitmproxy/script/concurrent.py:12]().

**Concurrent Execution Data Flow**
```mermaid
sequenceDiagram
    participant AM as "AddonManager"
    participant C as "@concurrent Decorator"
    participant E as "Executor (Thread Pool)"
    participant Loop as "Event Loop"

    AM->>C: invoke_addon(_concurrent)
    C->>Loop: run_in_executor(None, run)
    Loop->>E: Execute original hook function
    Note over E: Blocking logic runs in worker thread
    E-->>Loop: Return result
```
Sources: [mitmproxy/script/concurrent.py:12-32]()

The decorator wraps the hook in an `async` function that uses `run_in_executor` to offload the work [mitmproxy/script/concurrent.py:30](). If the original function is a coroutine, it creates a temporary event loop to run it to completion [mitmproxy/script/concurrent.py:22-26](). Note that `@concurrent` is not supported for `load` and `configure` hooks [mitmproxy/script/concurrent.py:13]().

Sources: [mitmproxy/script/concurrent.py:12-32]()

## Implementation Details

### Error Handling
The `safecall()` context manager [mitmproxy/addonmanager.py:45]() wraps addon calls. It catches exceptions and uses `cut_traceback()` [mitmproxy/addonmanager.py:24-41]() to remove internal mitmproxy frames, ensuring that error logs point directly to the problematic code in the user's addon [mitmproxy/addonmanager.py:52-53]().

Sources: [mitmproxy/addonmanager.py:24-60]()

### Startup Error Checking
The `ErrorCheck` addon monitors for `logging.ERROR` events. During the startup phase in `Master.run()`, the system checks `shutdown_if_errored()` [mitmproxy/master.py:61-88](). If any errors occur (e.g., a port is already in use), it triggers an immediate exit [mitmproxy/master.py:61-88]().

Sources: [mitmproxy/master.py:61-95](), [mitmproxy/addonmanager.py:24-60]()

---

# Page: Core Built-in Addons

# Core Built-in Addons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addons/asgiapp.py](mitmproxy/addons/asgiapp.py)
- [mitmproxy/addons/block.py](mitmproxy/addons/block.py)
- [mitmproxy/addons/blocklist.py](mitmproxy/addons/blocklist.py)
- [mitmproxy/addons/browser.py](mitmproxy/addons/browser.py)
- [mitmproxy/addons/clientplayback.py](mitmproxy/addons/clientplayback.py)
- [mitmproxy/addons/core.py](mitmproxy/addons/core.py)
- [mitmproxy/addons/disable_h2c.py](mitmproxy/addons/disable_h2c.py)
- [mitmproxy/addons/intercept.py](mitmproxy/addons/intercept.py)
- [mitmproxy/addons/keepserving.py](mitmproxy/addons/keepserving.py)
- [mitmproxy/addons/maplocal.py](mitmproxy/addons/maplocal.py)
- [mitmproxy/addons/mapremote.py](mitmproxy/addons/mapremote.py)
- [mitmproxy/addons/modifybody.py](mitmproxy/addons/modifybody.py)
- [mitmproxy/addons/modifyheaders.py](mitmproxy/addons/modifyheaders.py)
- [mitmproxy/addons/onboarding.py](mitmproxy/addons/onboarding.py)
- [mitmproxy/addons/proxyauth.py](mitmproxy/addons/proxyauth.py)
- [mitmproxy/addons/readfile.py](mitmproxy/addons/readfile.py)
- [mitmproxy/addons/serverplayback.py](mitmproxy/addons/serverplayback.py)
- [mitmproxy/addons/upstream_auth.py](mitmproxy/addons/upstream_auth.py)
- [mitmproxy/tools/console/consoleaddons.py](mitmproxy/tools/console/consoleaddons.py)
- [mitmproxy/tools/console/defaultkeys.py](mitmproxy/tools/console/defaultkeys.py)
- [mitmproxy/tools/console/keymap.py](mitmproxy/tools/console/keymap.py)
- [mitmproxy/tools/console/layoutwidget.py](mitmproxy/tools/console/layoutwidget.py)
- [mitmproxy/utils/arg_check.py](mitmproxy/utils/arg_check.py)
- [mitmproxy/utils/htpasswd.py](mitmproxy/utils/htpasswd.py)
- [test/helper_tools/dumperview.py](test/helper_tools/dumperview.py)
- [test/helper_tools/getcert](test/helper_tools/getcert)
- [test/helper_tools/inspect_dumpfile.py](test/helper_tools/inspect_dumpfile.py)
- [test/helper_tools/memoryleak.py](test/helper_tools/memoryleak.py)
- [test/helper_tools/passive_close.py](test/helper_tools/passive_close.py)
- [test/mitmproxy/addons/test_asgiapp.py](test/mitmproxy/addons/test_asgiapp.py)
- [test/mitmproxy/addons/test_block.py](test/mitmproxy/addons/test_block.py)
- [test/mitmproxy/addons/test_blocklist.py](test/mitmproxy/addons/test_blocklist.py)
- [test/mitmproxy/addons/test_browser.py](test/mitmproxy/addons/test_browser.py)
- [test/mitmproxy/addons/test_clientplayback.py](test/mitmproxy/addons/test_clientplayback.py)
- [test/mitmproxy/addons/test_core.py](test/mitmproxy/addons/test_core.py)
- [test/mitmproxy/addons/test_disable_h2c.py](test/mitmproxy/addons/test_disable_h2c.py)
- [test/mitmproxy/addons/test_intercept.py](test/mitmproxy/addons/test_intercept.py)
- [test/mitmproxy/addons/test_keepserving.py](test/mitmproxy/addons/test_keepserving.py)
- [test/mitmproxy/addons/test_maplocal.py](test/mitmproxy/addons/test_maplocal.py)
- [test/mitmproxy/addons/test_mapremote.py](test/mitmproxy/addons/test_mapremote.py)
- [test/mitmproxy/addons/test_modifybody.py](test/mitmproxy/addons/test_modifybody.py)
- [test/mitmproxy/addons/test_modifyheaders.py](test/mitmproxy/addons/test_modifyheaders.py)
- [test/mitmproxy/addons/test_proxyauth.py](test/mitmproxy/addons/test_proxyauth.py)
- [test/mitmproxy/addons/test_readfile.py](test/mitmproxy/addons/test_readfile.py)
- [test/mitmproxy/addons/test_serverplayback.py](test/mitmproxy/addons/test_serverplayback.py)
- [test/mitmproxy/addons/test_upstream_auth.py](test/mitmproxy/addons/test_upstream_auth.py)
- [test/mitmproxy/data/htpasswd](test/mitmproxy/data/htpasswd)
- [test/mitmproxy/test_taddons.py](test/mitmproxy/test_taddons.py)
- [test/mitmproxy/tools/console/test_keymap.py](test/mitmproxy/tools/console/test_keymap.py)
- [test/mitmproxy/tools/console/test_statusbar.py](test/mitmproxy/tools/console/test_statusbar.py)
- [test/mitmproxy/utils/test_arg_check.py](test/mitmproxy/utils/test_arg_check.py)
- [test/mitmproxy/utils/test_htpasswd.py](test/mitmproxy/utils/test_htpasswd.py)

</details>



This document describes the important built-in addons that provide core functionality in mitmproxy. These addons handle essential tasks such as proxy server management, configuration, traffic modification, proxy authentication, traffic playback, interception, onboarding, and ASGI applications.

## Overview

Mitmproxy includes several core addons that are loaded by default and provide fundamental proxy functionality. The most critical built-in addons include:

- **Proxyserver**: Manages proxy server instances, connection handling, and network communication [mitmproxy/addons/proxyserver.py:113-116]().
- **TlsConfig**: Handles TLS/DTLS configuration, certificate generation, and ALPN negotiation [mitmproxy/addons/tlsconfig.py:117-120]().
- **Core**: Provides fundamental flow operations like `resume`, `kill`, `mark`, `set`, and option manipulation [mitmproxy/addons/core.py:22-38]().
- **ProxyAuth**: Manages proxy authentication via Basic Auth, LDAP, or htpasswd [mitmproxy/addons/proxyauth.py:25-33]().
- **ClientPlayback / ServerPlayback**: Facilitate replaying recorded traffic [mitmproxy/addons/clientplayback.py:145](), [mitmproxy/addons/serverplayback.py:29]().
- **Intercept**: Pauses flows matching filter criteria [mitmproxy/addons/intercept.py:9-36]().
- **Onboarding**: Serves the onboarding web app for local CA certificate installation [mitmproxy/addons/onboarding.py:1-34]().

Sources: [mitmproxy/addons/proxyserver.py:113-116](), [mitmproxy/addons/tlsconfig.py:117-120](), [mitmproxy/addons/core.py:22-38](), [mitmproxy/addons/proxyauth.py:25-33](), [mitmproxy/addons/clientplayback.py:145](), [mitmproxy/addons/serverplayback.py:29](), [mitmproxy/addons/intercept.py:9-36](), [mitmproxy/addons/onboarding.py:1-34]()

---

## Core Addon (`core.py`)

The `Core` addon exposes critical built-in commands used across user interfaces and scripts to manipulate flows and options [mitmproxy/addons/core.py:22-38]().

### Key Commands
- **`set`**: Modifies configuration options dynamically [mitmproxy/addons/core.py:37-52]().
- **`flow.resume`**: Resumes execution for intercepted flows [mitmproxy/addons/core.py:54-62]().
- **`flow.mark` / `flow.mark.toggle`**: Applies or toggles emoji markers on flows [mitmproxy/addons/core.py:65-91]().
- **`flow.kill`**: Terminates running or intercepted flows [mitmproxy/addons/core.py:92-104]().
- **`flow.revert`**: Reverts modifications made to flows back to their backed-up state [mitmproxy/addons/core.py:106-118]().
- **`flow.set`**: Quickly modifies common request/response attributes (e.g., `host`, `status_code`, `method`, `url`) [mitmproxy/addons/core.py:130-183]().

Sources: [mitmproxy/addons/core.py:22-183]()

---

## Proxyserver Addon

The `Proxyserver` addon is the central component for starting and stopping proxy server sockets. It implements the `ServerManager` interface and coordinates with the `mode` option to instantiate specific proxy modes (regular, transparent, reverse, SOCKS5, etc.) [mitmproxy/addons/proxyserver.py:113-120]().

### Key Classes and Data Flow

| Entity | Role |
| :--- | :--- |
| `Proxyserver` | Main addon class. Manages the `Servers` container and registers active connections [mitmproxy/addons/proxyserver.py:113-131](). |
| `Servers` | Manages a collection of `ServerInstance` objects. Handles the asynchronous `update` of server states when options change [mitmproxy/addons/proxyserver.py:44-50](). |
| `ServerInstance` | Represents a running listener (e.g., a TCP server on port 8080) [mitmproxy/proxy/mode_servers.py:35](). |
| `ProxyConnectionHandler` | The bridge between the raw `asyncio` stream and the mitmproxy `Layer` stack [mitmproxy/proxy/mode_servers.py:34](). |

```mermaid
graph TD
    subgraph "AddonSpace"
        PS["Proxyserver"]
        S["Servers"]
    end

    subgraph "CodeEntitySpace"
        SI["ServerInstance"]
        PCH["ProxyConnectionHandler"]
        CH["ConnectionHandler"]
        L["LayerStack"]
    end

    PS -->|"manages"| S
    S -->|"spawns"| SI
    SI -->|"on_client_connect"| PCH
    PCH --|> CH
    PCH -->|"registers in"| PS
    PCH -->|"drives"| L
```
**Diagram: Proxyserver to Connection Handler Mapping**

Sources: [mitmproxy/addons/proxyserver.py:113-145](), [mitmproxy/proxy/mode_servers.py:34-36](), [mitmproxy/proxy/server.py:98-126]()

---

## Traffic Modification and Filtering Addons

Mitmproxy provides several built-in addons for inspecting, filtering, and modifying traffic passing through the proxy.

### Header and Body Modification

| Addon | Purpose | Implementation Details |
| :--- | :--- | :--- |
| `ModifyHeaders` | Adds, sets, or removes HTTP headers | Uses `ModifySpec` to match flows and modifies `flow.request.headers` or `flow.response.headers` [mitmproxy/addons/modifyheaders.py:84-93](). |
| `ModifyBody` | Replaces strings or regex patterns in the body | Operates on `flow.request.content` or `flow.response.content` [mitmproxy/addons/modifybody.py:53-56](). |
| `MapLocal` | Serves local files instead of fetching from remote | Intercepts requests and sets a local response from a specified path [mitmproxy/addons/maplocal.py:111-146](). |
| `Blocklist` / `Block` | Terminates connections or returns error responses | Returns an error response (e.g., 403 or 404) or closes connection for matched flows [mitmproxy/addons/blocklist.py:50-55](). |

### The Cut and Export Addons
- **`Cut` (`cut.py`)**: Extracts specific components of a flow (headers, body, connection metadata) and outputs them to the console, files, or system clipboard [mitmproxy/addons/cut.py:83-89]().
- **`Export` (`export.py`)**: Converts flows into external replay formats such as `curl`, `httpie`, `raw`, `raw_request`, and `raw_response` [mitmproxy/addons/export.py:159-165]().

Sources: [mitmproxy/addons/modifyheaders.py:56-117](), [mitmproxy/addons/modifybody.py:11-70](), [mitmproxy/addons/maplocal.py:76-110](), [mitmproxy/addons/blocklist.py:38-65](), [mitmproxy/addons/cut.py:83-176](), [mitmproxy/addons/export.py:159-210]()

---

## Proxy Authentication (`proxyauth.py`)

The `ProxyAuth` addon manages authentication for both HTTP and SOCKS5 proxies using pluggable `Validator` implementations [mitmproxy/addons/proxyauth.py:25-33]().

### Authentication Workflow
1. **HTTP**: Detects `Proxy-Authorization` or `Authorization` headers via `http_auth_header` [mitmproxy/addons/proxyauth.py:97-101](), [mitmproxy/addons/proxyauth.py:136-141]().
2. **SOCKS5**: Handles `Socks5AuthData` events via the `socks5_auth` hook [mitmproxy/addons/proxyauth.py:65-68]().
3. **Persistence**: Successfully authenticated connections are stored in `self.authenticated` (a `WeakKeyDictionary`) to authorize subsequent requests on the same connection [mitmproxy/addons/proxyauth.py:29-32]().

### Validators
- `AcceptAll`: Accepts any credentials when `proxyauth` is set to `"any"` [mitmproxy/addons/proxyauth.py:187-189]().
- `SingleUser`: Matches against a fixed `username:password` string [mitmproxy/addons/proxyauth.py:192-201]().
- `Htpasswd`: Validates against an Apache htpasswd file [mitmproxy/addons/proxyauth.py:203-211]().
- `Ldap`: Authenticates against an LDAP directory server using the `ldap3` library [mitmproxy/addons/proxyauth.py:214-220]().

```mermaid
graph TD
    subgraph "ProxyAuthAddonSpace"
        PA["ProxyAuth"]
        AuthReq["AuthenticationRequest"]
        AuthSuccess["AuthenticationSuccess"]
        AuthFail["AuthenticationFailure"]
    end

    subgraph "ValidatorCodeSpace"
        V["Validator"]
        AA["AcceptAll"]
        SU["SingleUser"]
        HT["Htpasswd"]
        LDAP["Ldap"]
    end

    subgraph "HookCodeSpace"
        Socks5AuthHook["socks5_auth"]
        HttpRequestHeadersHook["requestheaders"]
        HttpConnectHook["http_connect"]
    end

    AuthReq --> Socks5AuthHook
    AuthReq --> HttpRequestHeadersHook
    AuthReq --> HttpConnectHook

    Socks5AuthHook --> PA
    HttpRequestHeadersHook --> PA
    HttpConnectHook --> PA

    PA -->|"uses"| V
    V <|-- AA
    V <|-- SU
    V <|-- HT
    V <|-- LDAP

    PA -->|"if valid"| AuthSuccess
    PA -->|"if invalid"| AuthFail

    AuthSuccess -->|"stores in"| WeakDict["self.authenticated"]
    AuthFail -->|"sets"| ErrResp["f.response"]
```
**Diagram: ProxyAuth Addon Architecture and Workflow**

Sources: [mitmproxy/addons/proxyauth.py:25-220](), [test/mitmproxy/addons/test_proxyauth.py:87-127]()

---

## Replay Subsystem

### Client Playback (`clientplayback.py`)
The `ClientPlayback` addon replays recorded HTTP requests by creating a `ReplayHandler` that simulates client connections [mitmproxy/addons/clientplayback.py:145-156]().
- It uses a `MockServer` to inject request data into the proxy core by yielding `ReceiveHttp` events (`RequestHeaders`, `RequestData`, etc.) [mitmproxy/addons/clientplayback.py:36-69]().
- It supports concurrent replay via `client_replay_concurrency` [mitmproxy/addons/clientplayback.py:180-190]().

### Server Playback (`serverplayback.py`)
The `ServerPlayback` addon serves stored responses to incoming requests based on a pre-loaded flow map (`self.flowmap`) [mitmproxy/addons/serverplayback.py:29-35]().
- **Matching**: Requests are hashed using `_hash`, factoring in scheme, method, path, host, port, headers, and query parameters [mitmproxy/addons/serverplayback.py:177-216]().
- **Refresh**: Automatically adjusts `Date`, `Expires`, and `Last-Modified` headers via `server_replay_refresh` [mitmproxy/addons/serverplayback.py:71-78]().

Sources: [mitmproxy/addons/clientplayback.py:36-195](), [mitmproxy/addons/serverplayback.py:29-216]()

---

## Intercept Addon (`intercept.py`)

The `Intercept` addon manages interactive flow pausing [mitmproxy/addons/intercept.py:9-10]().
- It utilizes `flowfilter.parse()` to compile the `intercept` option expression [mitmproxy/addons/intercept.py:22]().
- When request, response, or message hooks fire, `should_intercept()` evaluates whether the flow matches and is not a replay flow [mitmproxy/addons/intercept.py:30-36]().
- Matching flows trigger `f.intercept()`, suspending them until resumed via `flow.resume` [mitmproxy/addons/intercept.py:38-40](), [mitmproxy/addons/core.py:54-62]().

Sources: [mitmproxy/addons/intercept.py:9-63](), [mitmproxy/addons/core.py:54-62]()

---

## File I/O, Onboarding, and ASGI Apps

- **Readfile / Save (`readfile.py`, `save.py`)**: Handles loading flows from disk (`replay.file` / `load.file`) and writing flows to dump files [mitmproxy/addons/readfile.py:1-50]().
- **Onboarding (`onboarding.py`)**: Serves a local web application (`http://mitm.it`) providing platform-specific instructions and certificate downloads (`mitmproxy-ca-cert.pem`, `.p12`, `.cer`) [mitmproxy/addons/onboarding.py:1-34](), [mitmproxy/addons/onboardingapp/templates/index.html:1-143]().
- **ASGI Apps (`asgiapp.py`)**: Allows running ASGI-compatible web applications inside mitmproxy's event loop, used primarily by internal utilities and extensions [mitmproxy/addons/asgiapp.py:1-50]().

Sources: [mitmproxy/addons/readfile.py:1-50](), [mitmproxy/addons/onboarding.py:1-34](), [mitmproxy/addons/onboardingapp/templates/index.html:1-143](), [mitmproxy/addons/asgiapp.py:1-50]()

---

# Page: Script System

# Script System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/addons/io-write-flow-file.py](examples/addons/io-write-flow-file.py)
- [examples/contrib/har_dump.py](examples/contrib/har_dump.py)
- [examples/contrib/sslstrip.py](examples/contrib/sslstrip.py)
- [examples/contrib/webscanner_helper/mapping.py](examples/contrib/webscanner_helper/mapping.py)
- [examples/contrib/webscanner_helper/proxyauth_selenium.py](examples/contrib/webscanner_helper/proxyauth_selenium.py)
- [examples/contrib/webscanner_helper/test_mapping.py](examples/contrib/webscanner_helper/test_mapping.py)
- [examples/contrib/webscanner_helper/test_proxyauth_selenium.py](examples/contrib/webscanner_helper/test_proxyauth_selenium.py)
- [examples/contrib/webscanner_helper/test_urldict.py](examples/contrib/webscanner_helper/test_urldict.py)
- [examples/contrib/webscanner_helper/test_urlindex.py](examples/contrib/webscanner_helper/test_urlindex.py)
- [examples/contrib/webscanner_helper/test_urlinjection.py](examples/contrib/webscanner_helper/test_urlinjection.py)
- [examples/contrib/webscanner_helper/test_watchdog.py](examples/contrib/webscanner_helper/test_watchdog.py)
- [examples/contrib/webscanner_helper/urldict.py](examples/contrib/webscanner_helper/urldict.py)
- [examples/contrib/webscanner_helper/watchdog.py](examples/contrib/webscanner_helper/watchdog.py)
- [mitmproxy/addonmanager.py](mitmproxy/addonmanager.py)
- [mitmproxy/addons/script.py](mitmproxy/addons/script.py)
- [mitmproxy/master.py](mitmproxy/master.py)
- [mitmproxy/script/__init__.py](mitmproxy/script/__init__.py)
- [mitmproxy/script/concurrent.py](mitmproxy/script/concurrent.py)
- [mitmproxy/test/taddons.py](mitmproxy/test/taddons.py)
- [test/mitmproxy/addons/test_script.py](test/mitmproxy/addons/test_script.py)
- [test/mitmproxy/data/addonscripts/concurrent_decorator.py](test/mitmproxy/data/addonscripts/concurrent_decorator.py)
- [test/mitmproxy/data/addonscripts/concurrent_decorator_class.py](test/mitmproxy/data/addonscripts/concurrent_decorator_class.py)
- [test/mitmproxy/data/addonscripts/concurrent_decorator_err.py](test/mitmproxy/data/addonscripts/concurrent_decorator_err.py)
- [test/mitmproxy/proxy/test_server.py](test/mitmproxy/proxy/test_server.py)
- [test/mitmproxy/script/test_concurrent.py](test/mitmproxy/script/test_concurrent.py)
- [test/mitmproxy/test_addonmanager.py](test/mitmproxy/test_addonmanager.py)

</details>



The Script System in mitmproxy enables users to extend mitmproxy's functionality through Python scripts. These scripts act as custom addons, receiving the same events, options, and lifecycle management as built-in system addons. This page details how scripts are loaded, managed, reloaded, and executed via the `ScriptLoader` and `Script` classes, along with common implementation patterns.

---

## Architecture Overview

The Script System bridges external Python script files into mitmproxy's core `AddonManager` and `Master` event loop.

```mermaid
graph TD
    subgraph "Script_System_Code_Entities"
        ScriptLoader["ScriptLoader (mitmproxy.addons.script.ScriptLoader)"] -->|manages| Script["Script (mitmproxy.addons.script.Script)"]
        Script -->|loads| PythonModule["Python Module (types.ModuleType)"]
        Script -->|monitors_mtime| ScriptFile["Script File (OS File)"]
        ScriptLoader -->|exposes| ScriptRunCmd["script.run (mitmproxy.addons.script.ScriptLoader.script_run)"]
        ScriptLoader -->|observes| ScriptsOption["scripts Option (mitmproxy.options.Options)"]
    end
    
    subgraph "Core_System_Integration"
        AddonManager["AddonManager (mitmproxy.addonmanager.AddonManager)"] -->|registers| Script
        AddonManager -->|invokes_lifecycle| PythonModule
        Master["Master (mitmproxy.master.Master)"] -->|owns| AddonManager
    end
```
Sources: [mitmproxy/addons/script.py:77-101](), [mitmproxy/addons/script.py:153-161](), [mitmproxy/master.py:33-35]()

---

## Addon Anatomy and Examples Directory

A script addon is simply a Python file that defines one or more hook functions or exposes a list of addon instances via an `addons` module-level variable.

### Addon Anatomy
- **Hook Functions**: Top-level functions matching event names (e.g., `request(flow)`, `response(flow)`, `configure(updated)`). When mitmproxy triggers a hook, it invokes the matching function in the loaded module.
- **Sub-addons (`addons`)**: A script module can define an `addons` sequence containing instantiated addon classes, allowing modular scripting [test/mitmproxy/data/addonscripts/concurrent_decorator_class.py:16-16]().
- **Option & Command Registration**: Scripts can register custom options and commands during the `load(loader)` lifecycle event using `loader.add_option()` and `loader.add_command()` [mitmproxy/addonmanager.py:70-107]().

### Examples Directory Structure
Mitmproxy provides a rich set of reference scripts in the `examples/` directory of the source tree, categorized by functionality:
- `examples/addons/`: Basic hook demonstrations, flow manipulation, content modification, and I/O (e.g., saving flow files).
- `examples/contrib/`: Contributed complex addons such as authentication helpers and custom scanners [examples/contrib/webscanner_helper/proxyauth_selenium.py:1-137]().

Sources: [mitmproxy/addonmanager.py:70-107](), [test/mitmproxy/data/addonscripts/concurrent_decorator_class.py:16-16](), [examples/contrib/webscanner_helper/proxyauth_selenium.py:1-137]()

---

## Script Loading Process

The script loading subsystem relies on `load_script`, which uses Python's `importlib.machinery.SourceFileLoader` and `importlib.util.spec_from_loader` to import arbitrary script files into isolated module namespaces (`__mitmproxy_script__.*`) [mitmproxy/addons/script.py:23-38]().

```mermaid
sequenceDiagram
    participant Options as "Options ('scripts')"
    participant ScriptLoader as "ScriptLoader (mitmproxy.addons.script.ScriptLoader)"
    participant Script as "Script (mitmproxy.addons.script.Script)"
    participant Loader as "load_script (mitmproxy.addons.script.py)"
    participant AddonManager as "AddonManager (mitmproxy.addonmanager.AddonManager)"

    Options->>ScriptLoader: "configure() updated 'scripts'"
    ScriptLoader->>Script: "Create Script(path, reload)"
    Script->>Loader: "load_script(fullpath)"
    Loader->>Loader: "SourceFileLoader & spec_from_loader"
    Loader-->>Script: "Return ModuleType"
    Script->>AddonManager: "ctx.master.addons.register(ns)"
    AddonManager->>AddonManager: "Collect commands, run LoadHook"
    Script->>AddonManager: "invoke_addon_sync(ConfigureHook)"
    Script->>AddonManager: "invoke_addon_sync(RunningHook)"
```
Sources: [mitmproxy/addons/script.py:23-58](), [mitmproxy/addons/script.py:113-132](), [mitmproxy/addons/script.py:190-213]()

---

## Script Reloading

Mitmproxy supports automatic hot-reloading of scripts [mitmproxy/addons/script.py:74-101](). When a `Script` instance is created with `reload=True`, it spawns an asynchronous `watcher` task that polls the script file's modification time (`st_mtime`) at a fixed interval (`ReloadInterval = 1`) [mitmproxy/addons/script.py:93-98](), [mitmproxy/addons/script.py:133-151]().

```mermaid
graph TD
    Start["Script.__init__(reload=True)"] -->|Creates task| Watcher["Script.watcher()"]
    Watcher -->|"asyncio.sleep(ReloadInterval)"| Check["os.stat(fullpath).st_mtime"]
    Check -->|FileNotFound| Remove["Remove from scripts option"]
    Check -->|mtime > last_mtime| Load["Script.loadscript()"]
    Load -->|"Remove old ns, register new ns"| UpdateManager["AddonManager Refresh"]
    UpdateManager --> Watcher
```
Sources: [mitmproxy/addons/script.py:74-101](), [mitmproxy/addons/script.py:133-151]()

---

## Concurrent Execution

Computationally expensive scripts can block mitmproxy's main master event loop. To prevent this, mitmproxy provides the `@concurrent` decorator in `mitmproxy.script.concurrent` [mitmproxy/script/concurrent.py:1-4]().

- **Behavior**: When a hook (such as `request` or `response`) is decorated with `@concurrent`, mitmproxy executes it inside a background thread pool executor via `run_in_executor` [mitmproxy/script/concurrent.py:12-32]().
- **Async Support**: If the decorated function is a coroutine, `@concurrent` automatically spins up a new event loop within the thread to drive the coroutine to completion [mitmproxy/script/concurrent.py:20-26]().
- **Restrictions**: The `@concurrent` decorator is supported on all standard hooks except `load` and `configure` [mitmproxy/script/concurrent.py:13-16]().

Sources: [mitmproxy/script/concurrent.py:1-32](), [test/mitmproxy/script/test_concurrent.py:12-30]()

---

## Common Patterns

### The `script.run` Command
The `script.run` command allows administrators and script authors to execute a script ad-hoc against a sequence of flows [mitmproxy/addons/script.py:168-174](). It simulates the full event lifecycle (`ConfigureHook`, `RunningHook`, and flow event iteration) without requiring a full proxy session restart [mitmproxy/addons/script.py:181-189]().

```python
# Implementation excerpt from ScriptLoader.script_run [mitmproxy/addons/script.py:178-189]
mod = load_script(path)
if mod:
    with addonmanager.safecall():
        ctx.master.addons.invoke_addon_sync(mod, hooks.ConfigureHook(ctx.options.keys()))
        ctx.master.addons.invoke_addon_sync(mod, hooks.RunningHook())
        for f in flows:
            for evt in eventsequence.iterate(f):
                ctx.master.addons.invoke_addon_sync(mod, evt)
```
Sources: [mitmproxy/addons/script.py:168-189]()

### Non-blocking Operations & HAR Dumping
- **Non-blocking Flows**: Using `@concurrent` on request/response handlers ensures that slow backend calls or Selenium automations do not stall proxy throughput [examples/contrib/webscanner_helper/proxyauth_selenium.py:87-88]().
- **HAR Export**: Flows can be collected across lifecycle hooks and serialized into HTTP Archive (HAR) format, a pattern built into mitmproxy's core `savehar` addon [examples/contrib/har_dump.py:1-3]().

### TLS Passthrough and Inspection Control
Scripts can inspect client hellos, SNI headers, or request properties to dynamically decide whether to intercept traffic, perform TLS passthrough, or alter upstream proxy targets.

Sources: [examples/contrib/har_dump.py:1-3](), [examples/contrib/webscanner_helper/proxyauth_selenium.py:87-88](), [mitmproxy/script/concurrent.py:1-32]()

---

## Error Handling and Traceback Cutting

Mitmproxy protects the master event loop from crashing due to faulty script code through robust error handling:
- **Loading Errors**: `load_script` catches `ImportError` and generic exceptions, passing them to `script_error_handler` [mitmproxy/addons/script.py:42-55](). If running inside a PyInstaller frozen binary, it adds a helpful warning regarding bundled Python environments [mitmproxy/addons/script.py:43-51]().
- **Execution Errors**: Addon method invocations are wrapped in `addonmanager.safecall()` [mitmproxy/addonmanager.py:44-60]().
- **Traceback Sanitization**: `addonmanager.cut_traceback` strips internal mitmproxy runner frames (`invoke_addon_sync`, `_call_with_frames_removed`) from exception tracebacks, presenting a clean, user-friendly stack trace pointing directly to the script error [mitmproxy/addonmanager.py:24-41](), [mitmproxy/addons/script.py:60-71]().

Sources: [mitmproxy/addons/script.py:42-55](), [mitmproxy/addons/script.py:60-71](), [mitmproxy/addonmanager.py:24-41](), [mitmproxy/addonmanager.py:44-60]()

---

# Page: Flow Filtering and Manipulation

# Flow Filtering and Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/addons/api-changelog.md](docs/src/content/addons/api-changelog.md)
- [examples/contrib/xss_scanner.py](examples/contrib/xss_scanner.py)
- [mitmproxy/addons/cut.py](mitmproxy/addons/cut.py)
- [mitmproxy/addons/export.py](mitmproxy/addons/export.py)
- [mitmproxy/addons/save.py](mitmproxy/addons/save.py)
- [mitmproxy/contentviews/__init__.py](mitmproxy/contentviews/__init__.py)
- [mitmproxy/contentviews/base.py](mitmproxy/contentviews/base.py)
- [mitmproxy/contrib/kaitaistruct/exif.py](mitmproxy/contrib/kaitaistruct/exif.py)
- [mitmproxy/contrib/kaitaistruct/gif.py](mitmproxy/contrib/kaitaistruct/gif.py)
- [mitmproxy/contrib/kaitaistruct/google_protobuf.py](mitmproxy/contrib/kaitaistruct/google_protobuf.py)
- [mitmproxy/contrib/kaitaistruct/ico.py](mitmproxy/contrib/kaitaistruct/ico.py)
- [mitmproxy/contrib/kaitaistruct/jpeg.py](mitmproxy/contrib/kaitaistruct/jpeg.py)
- [mitmproxy/contrib/kaitaistruct/png.py](mitmproxy/contrib/kaitaistruct/png.py)
- [mitmproxy/contrib/kaitaistruct/tls_client_hello.py](mitmproxy/contrib/kaitaistruct/tls_client_hello.py)
- [mitmproxy/contrib/kaitaistruct/vlq_base128_le.py](mitmproxy/contrib/kaitaistruct/vlq_base128_le.py)
- [mitmproxy/contrib/wbxml/ASCommandResponse.py](mitmproxy/contrib/wbxml/ASCommandResponse.py)
- [mitmproxy/contrib/wbxml/ASWBXML.py](mitmproxy/contrib/wbxml/ASWBXML.py)
- [mitmproxy/contrib/wbxml/ASWBXMLByteQueue.py](mitmproxy/contrib/wbxml/ASWBXMLByteQueue.py)
- [mitmproxy/contrib/wbxml/ASWBXMLCodePage.py](mitmproxy/contrib/wbxml/ASWBXMLCodePage.py)
- [mitmproxy/contrib/wbxml/GlobalTokens.py](mitmproxy/contrib/wbxml/GlobalTokens.py)
- [mitmproxy/contrib/wbxml/InvalidDataException.py](mitmproxy/contrib/wbxml/InvalidDataException.py)
- [mitmproxy/eventsequence.py](mitmproxy/eventsequence.py)
- [mitmproxy/flowfilter.py](mitmproxy/flowfilter.py)
- [mitmproxy/net/free_port.py](mitmproxy/net/free_port.py)
- [mitmproxy/utils/human.py](mitmproxy/utils/human.py)
- [mitmproxy/utils/strutils.py](mitmproxy/utils/strutils.py)
- [test/mitmproxy/addons/test_cut.py](test/mitmproxy/addons/test_cut.py)
- [test/mitmproxy/addons/test_export.py](test/mitmproxy/addons/test_export.py)
- [test/mitmproxy/addons/test_save.py](test/mitmproxy/addons/test_save.py)
- [test/mitmproxy/contentviews/test__compat.py](test/mitmproxy/contentviews/test__compat.py)
- [test/mitmproxy/contentviews/test__view_wbxml.py](test/mitmproxy/contentviews/test__view_wbxml.py)
- [test/mitmproxy/contentviews/test_base.py](test/mitmproxy/contentviews/test_base.py)
- [test/mitmproxy/net/test_free_port.py](test/mitmproxy/net/test_free_port.py)
- [test/mitmproxy/test_eventsequence.py](test/mitmproxy/test_eventsequence.py)
- [test/mitmproxy/test_flowfilter.py](test/mitmproxy/test_flowfilter.py)
- [test/mitmproxy/utils/test_human.py](test/mitmproxy/utils/test_human.py)
- [test/mitmproxy/utils/test_strutils.py](test/mitmproxy/utils/test_strutils.py)
- [web/src/js/filt/command.js](web/src/js/filt/command.js)
- [web/src/js/filt/filt.js](web/src/js/filt/filt.js)
- [web/src/js/filt/filt.peg](web/src/js/filt/filt.peg)

</details>



This page documents how network flows are filtered, rendered, and manipulated within mitmproxy. It covers the Domain Specific Language (DSL) for flow selection, the `View` addon for managing flow state, the Content View system for body rendering, data extraction via the `cut` addon, export formats, and built-in flow modification patterns.

Sources: `[mitmproxy/flowfilter.py:1-34]()`, `[mitmproxy/addons/export.py:1-189]`, `[mitmproxy/contentviews/__init__.py:1-7]`

---

## Flow Filtering DSL

Mitmproxy's flow filtering system allows users to select flows based on a concise, composable syntax. This system is implemented in `mitmproxy/flowfilter.py` and is utilized across the console UI, `mitmdump`, and the web interface.

### Filter Syntax Overview

Filter expressions consist of operators (starting with `~`) followed by arguments, such as regular expressions. The filtering engine is case-insensitive by default unless the environment variable `MITMPROXY_CASE_SENSITIVE_FILTERS` is set to `1` `[mitmproxy/flowfilter.py:57-61]`.

| Operator | Description | Implementation Class |
| :--- | :--- | :--- |
| `~all` | Match all flows | `FAll` `[mitmproxy/flowfilter.py:207-216]()` |
| `~q` | Request with no response | `FReq` `[mitmproxy/flowfilter.py:183-193]()` |
| `~s` | Flow has a response | `FResp` `[mitmproxy/flowfilter.py:195-205]()` |
| `~u rex` | URL matches `rex` | `FUrl` `[mitmproxy/flowfilter.py:445-454]()` |
| `~m rex` | HTTP Method matches `rex` | `FMethod` `[mitmproxy/flowfilter.py:434-443]()` |
| `~c code` | Response code matches `code` | `FCode` `[mitmproxy/flowfilter.py:421-432]()` |
| `~h rex` | Header matches `rex` | `FHead` `[mitmproxy/flowfilter.py:346-359]()` |
| `~b rex` | Body matches `rex` | `FBod` `[mitmproxy/flowfilter.py:387-402]()` |
| `~t rex` | Content-Type matches `rex` | `FContentType` `[mitmproxy/flowfilter.py:288-301]()` |
| `~dns` | Match DNS flows | `FDNS` `[mitmproxy/flowfilter.py:171-181]()` |
| `~websocket`| Match WebSocket flows | `FWebSocket` `[mitmproxy/flowfilter.py:135-145]()` |
| `~marked` | Match marked flows | `FMarked` `[mitmproxy/flowfilter.py:112-121]()` |

Sources: `[mitmproxy/flowfilter.py:1-34]()`, `[mitmproxy/flowfilter.py:92-454]()`

### Logical Composition

Filters can be combined using boolean logic. The parser uses `pyparsing` `[mitmproxy/flowfilter.py:49]()` to transform filter strings into an abstract syntax tree of filter evaluation objects.

*   **AND**: `~q ~c 200` (Space-separated or explicit `&`) evaluates via `FAnd` `[mitmproxy/flowfilter.py:657-670]`.
*   **OR**: `~m GET | ~m POST` evaluates via `FOr` `[mitmproxy/flowfilter.py:638-655]`.
*   **NOT**: `!~s` evaluates via `FNot` `[mitmproxy/flowfilter.py:672-677]`.

### Natural Language to Code Entity Space: Filter Parsing

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input[""~u google & !~s""]
    end
    
    subgraph "CodeEntitySpace"
        Parser["flowfilter.parse()"] --> FAnd["flowfilter.FAnd(list)"]
        FAnd --> FUrl["flowfilter.FUrl(expr='google')"]
        FAnd --> FNot["flowfilter.FNot(itm)"]
        FNot --> FResp["flowfilter.FResp()"]
    end
    
    subgraph "ExecutionSpace"
        FlowEntity["flow.Flow"] --> Match["__call__(flow)"]
        FAnd -- "evaluates" --> Match
    end

    Input -.-> Parser
```
Sources: `[mitmproxy/flowfilter.py:638-677]()`, `[mitmproxy/flowfilter.py:770-800]()`

---

## The View Addon

The `View` addon manages the master collection of flows in mitmproxy. It maintains the filtered and sorted list of flows presented to interactive user interfaces.

### Reactive Updates and Signals
The `View` component dispatches signals to notify user interfaces of mutations:
- `sig_view_add`: Triggered when a new flow enters the filtered view.
- `sig_view_remove`: Triggered when a flow is dropped from the view.
- `sig_view_update`: Triggered when an existing flow's state or contents change.

Sources: `[mitmproxy/addons/view.py:1-50]()`

---

## Content Views and Body Rendering

Content views parse, highlight, and format message bodies, translating raw bytes into structured text for interface rendering.

### Registry and Selection
The `ContentviewRegistry` `[mitmproxy/contentviews/_registry.py]()` tracks available views. The `prettify_message` function `[mitmproxy/contentviews/__init__.py:62-117]()` serves as the primary orchestration entry point:
1. Extracts data and encoding using `get_data` `[mitmproxy/contentviews/__init__.py:68]()`.
2. Resolves the appropriate content view via the registry `[mitmproxy/contentviews/__init__.py:79]()`.
3. Invokes `view.prettify()` to format the payload `[mitmproxy/contentviews/__init__.py:84]()`.

### Content View Execution Flow

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant CV as "contentviews.prettify_message"
    participant Reg as "ContentviewRegistry"
    participant View as "Contentview Implementation"

    UI->>CV: prettify_message(message, flow, view_name="auto")
    CV->>Reg: get_view(data, metadata, "auto")
    Reg-->>CV: Returns View instance (e.g. json_view)
    CV->>View: prettify(data, metadata)
    View-->>CV: Returns text + SyntaxHighlight
    CV-->>UI: ContentviewResult(text, syntax_highlight, ...)
```
Sources: `[mitmproxy/contentviews/__init__.py:62-117]()`, `[mitmproxy/contentviews/_registry.py:1-50]()`

---

## Data Extraction (The Cut Addon)

The `Cut` addon `[mitmproxy/addons/cut.py:83-176]()` provides a mechanism for extracting attributes from flows via dot-notation path specs.

### Extraction Logic
The `extract` function `[mitmproxy/addons/cut.py:31-73]()` traverses flow objects:
- **Attributes**: Standard path lookups (e.g., `request.method`) `[mitmproxy/addons/cut.py:48]()`.
- **Headers**: `header[key]` extracts individual HTTP headers case-insensitively `[mitmproxy/addons/cut.py:54-57]()`.
- **WebSockets**: Special interception for parsing WebSocket message streams via `_get_formatted_messages()` `[mitmproxy/addons/cut.py:35-40]()`.
- **Certificates**: Automatically serializes SSL certificates into PEM format `[mitmproxy/addons/cut.py:62-63]()`.

### Commands
- `cut`: Returns a nested array of extracted values `[mitmproxy/addons/cut.py:85-102]()`.
- `cut.save`: Serializes cuts to disk in CSV or raw format `[mitmproxy/addons/cut.py:104-149]()`.
- `cut.clip`: Copies extracted data to the system clipboard via `pyperclip` `[mitmproxy/addons/cut.py:150-176]()`.

Sources: `[mitmproxy/addons/cut.py:1-176]()`

---

## Export Formats

The `Export` addon `[mitmproxy/addons/export.py:168-189]` converts intercepted flows into formats consumable by external developer tools.

| Format | Function | Description |
| :--- | :--- | :--- |
| `curl` | `curl_command` `[mitmproxy/addons/export.py:63-100]()` | Generates an executable `curl` shell command. |
| `httpie` | `httpie_command` `[mitmproxy/addons/export.py:103-118]()` | Generates an HTTPie command. |
| `raw` | `raw` `[mitmproxy/addons/export.py:135-157]()` | Dumps raw request/response byte streams. |

### IP Preservation
When `export_preserve_original_ip` is active `[mitmproxy/addons/export.py:170-181]()`, `curl` commands include a `--resolve` flag to pin connections to the specific upstream IP address captured by mitmproxy `[mitmproxy/addons/export.py:71-78]()`.

Sources: `[mitmproxy/addons/export.py:1-189]`, `[test/mitmproxy/addons/test_export.py:79-163]`

---

## Flow Modification and Persistence

### The Save Addon
The `Save` addon `[mitmproxy/addons/save.py:42-197]()` handles stream-based persistence of flows to disk.
- **Stream Filters**: `save_stream_filter` accepts `flowfilter` DSL expressions to limit disk writes `[mitmproxy/addons/save.py:62-66]()`.
- **File Rotation**: Supports `strftime` patterns in `save_stream_file` for time-based log rotation `[mitmproxy/addons/save.py:88-102]()`.

### Flow Manipulation Patterns

Addons modify traffic by mutating flow fields directly during hook execution (such as `request` or `response`).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Modify[""Change Host Header""]
        Decode[""Decompress Body""]
    end

    subgraph "CodeEntitySpace"
        Flow["http.HTTPFlow"] --> Req["http.Request"]
        Req --> Hdr["http.Headers"]
        Req --> Dec["http.Request.decode()"]
    end

    Modify -.-> Hdr
    Decode -.-> Dec
```

- **Header Manipulation**: `ModifyHeaders` evaluates `modify_headers` options against filters to add, replace, or drop headers via `Headers.pop()` and `Headers.add()` `[mitmproxy/addons/modifyheaders.py:94-117]()`.
- **Local Mapping**: `MapLocal` intercepts matching requests via `flowfilter.TFilter` and substitutes mock local file content as a `http.Response` `[mitmproxy/addons/maplocal.py:111-146]()`.

Sources: `[mitmproxy/addons/save.py:42-197]()`, `[mitmproxy/addons/modifyheaders.py:56-117]()`, `[mitmproxy/addons/maplocal.py:82-146]()`

---

# Page: Build and Release Process

# Build and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/autofix.yml](.github/workflows/autofix.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document describes mitmproxy's build, testing, packaging, and release infrastructure. It covers the development setup, testing frameworks, CI/CD pipelines, build artifact generation, automated release procedures, and distribution channels. For detailed information about individual sub-topics, see the respective child pages: [Development and Testing](#6.1), [Packaging and Distribution](#6.2), and [Frontend Build System](#6.3).

Sources: [.github/workflows/main.yml:1-60](), [pyproject.toml:1-111]()

## Overview

Mitmproxy's build and release process is fully automated through GitHub Actions, producing multiple distribution formats including Python wheels, standalone binaries, platform-specific installers, and Docker images. The system supports Python 3.12+ across Windows, macOS, and Linux [.github/workflows/main.yml:37-52]().

Key components are defined across configuration and workflow files:
- **Package Manager**: `uv` manages dependency resolution, virtual environments, and lockfile synchronization via `uv.lock` [.github/workflows/main.yml:30-31](), [.github/workflows/autofix.yml:19-21]().
- **Testing and Quality**: `pytest`, `tox`, `mypy`, and `ruff` are configured in `pyproject.toml` and orchestrated via CI workflows [.github/workflows/main.yml:21-36](), [pyproject.toml:62-93]().
- **Build and Packaging**: `PyInstaller` and platform-specific packaging scripts generate standalone executables and installers [release/build.py:120-133](), [pyproject.toml:68]().

```mermaid
graph TB
    subgraph "Configuration_Layer"
        PyProject["pyproject.toml"]
        UVLock["uv.lock"]
    end
    
    subgraph "Automation_Layer"
        MainWorkflow[".github/workflows/main.yml"]
        AutoFixWorkflow[".github/workflows/autofix.yml"]
        ReleaseWorkflow[".github/workflows/release.yml"]
    end
    
    subgraph "Execution_Scripts"
        BuildPy["release/build.py"]
        ReleasePy["release/release.py"]
    end
    
    PyProject --> MainWorkflow
    UVLock --> MainWorkflow
    AutoFixWorkflow --> UVLock
    MainWorkflow --> BuildPy
    ReleaseWorkflow --> ReleasePy
    BuildPy -.-> PyProject
```
Sources: [.github/workflows/main.yml:1-60](), [.github/workflows/autofix.yml:1-41](), [.github/workflows/release.yml:1-35](), [pyproject.toml:1-111]()

## Development Workflow

The development workflow relies on `uv` for environment management and `tox` for running isolated test environments [.github/workflows/main.yml:30-35](). Developers can execute tool entry points defined in `pyproject.toml` directly or within virtual environments [.github/workflows/main.yml:30-31](), [pyproject.toml:101-105]().

Common development tasks include syncing dependencies with `uv sync`, running code style checks with `ruff`, and executing tests via `pytest` or `tox` [.github/workflows/main.yml:30-36](), [.github/workflows/autofix.yml:23-24]().

```mermaid
graph TB
    subgraph "Environment_Setup"
        Checkout["git_checkout"]
        SetupUV["mhils/workflows/setup-uv"]
        UVSync["mhils/workflows/uv-sync"]
    end
    
    subgraph "Local_Validation"
        RuffCheck["ruff_check"]
        PyTestRun["pytest"]
        ToxEnv["tox_-e_lint"]
    end
    
    Checkout --> SetupUV --> UVSync
    UVSync --> RuffCheck
    UVSync --> PyTestRun
    UVSync --> ToxEnv
```
Sources: [.github/workflows/main.yml:30-36](), [.github/workflows/autofix.yml:16-25](), [pyproject.toml:62-93]()

## Testing Infrastructure

For detailed information on the testing setup, test helpers (`taddons`, `tflow`, `tutils`), individual coverage testing, benchmarks, and CI/CD workflows, see [Development and Testing](#6.1).

Mitmproxy utilizes `pytest` alongside `tox` to execute comprehensive test suites across multiple Python versions and environments specified in `pyproject.toml` [.github/workflows/main.yml:21-36](), [pyproject.toml:142-153]().

Sources: [.github/workflows/main.yml:21-65](), [pyproject.toml:142-208]()

## CI/CD Pipeline

The primary CI pipeline defined in `.github/workflows/main.yml` automates code linting, type checking, multi-version testing, binary builds, and distribution artifact generation [.github/workflows/main.yml:1-184]().

```mermaid
graph TB
    subgraph "CI_Triggers"
        PushEvent["push"]
        PREvent["pull_request"]
    end
    
    subgraph "Jobs_Definition"
        ToxJob["job:tox"]
        TestJob["job:test"]
        BuildJob["job:build"]
        WheelJob["job:build-wheel"]
    end
    
    PushEvent --> ToxJob
    PREvent --> ToxJob
    ToxJob --> TestJob
    TestJob --> BuildJob
    TestJob --> WheelJob
```
Sources: [.github/workflows/main.yml:1-184](), [release/build.py:1-145]()

## Packaging and Distribution

For detailed information on the release process, PyInstaller configuration, platform-specific installers (MSIX, InstallBuilder, macOS), Docker images, S3/R2 deployment, and binary self-testing, see [Packaging and Distribution](#6.2).

Distribution packages are built using `release/build.py` and `PyInstaller`, generating platform-specific standalone binaries, wheel files, and installers that undergo automated verification in containerized test environments [.github/workflows/main.yml:66-184](), [release/build.py:120-151]().

Sources: [.github/workflows/main.yml:66-184](), [release/build.py:120-232]()

## Release and Automation

Releases are managed via `.github/workflows/release.yml`, which invokes `release/release.py` to handle version bumping, changelog updates, and publishing [.github/workflows/release.yml:1-35](). Additionally, `autofix.ci` automatically enforces code formatting (`ruff`), lockfile synchronization (`uv lock`), and asset generation (`web/gen/all`) on pull requests [.github/workflows/autofix.yml:1-41]().

Sources: [.github/workflows/release.yml:1-35](), [.github/workflows/autofix.yml:1-41](), [release/release.py:1-150]()

## Frontend Build System

For detailed information on the web frontend build process, TypeScript compilation, React development, Jest testing, and asset generation (`web/gen`), see [Frontend Build System](#6.3).

The web UI (`mitmweb`) builds via Node.js and Vite, with frontend unit tests integrated into CI through the `test-web-ui` job [.github/workflows/main.yml:153-176](), [web/README.md:1-13]().

Sources: [.github/workflows/main.yml:153-176](), [web/README.md:1-13]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/autofix.yml](.github/workflows/autofix.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [codecov.yml](codecov.yml)
- [examples/addons/http-trailers.py](examples/addons/http-trailers.py)
- [examples/addons/tcp-simple.py](examples/addons/tcp-simple.py)
- [examples/contrib/httpdump.py](examples/contrib/httpdump.py)
- [mitmproxy/net/http/http1/assemble.py](mitmproxy/net/http/http1/assemble.py)
- [mitmproxy/test/tutils.py](mitmproxy/test/tutils.py)
- [pyproject.toml](pyproject.toml)
- [test/bench/benchmark.py](test/bench/benchmark.py)
- [test/conftest.py](test/conftest.py)
- [test/individual_coverage.py](test/individual_coverage.py)
- [test/mitmproxy/data/dumpfile-010.mitm](test/mitmproxy/data/dumpfile-010.mitm)
- [test/mitmproxy/data/dumpfile-011.mitm](test/mitmproxy/data/dumpfile-011.mitm)
- [test/mitmproxy/data/dumpfile-018.mitm](test/mitmproxy/data/dumpfile-018.mitm)
- [test/mitmproxy/data/dumpfile-019.mitm](test/mitmproxy/data/dumpfile-019.mitm)
- [test/mitmproxy/data/dumpfile-7.mitm](test/mitmproxy/data/dumpfile-7.mitm)
- [test/mitmproxy/net/http/http1/test_assemble.py](test/mitmproxy/net/http/http1/test_assemble.py)
- [uv.lock](uv.lock)

</details>



This page documents the development setup, testing infrastructure, continuous integration pipeline, and code quality tools used in the mitmproxy project. It covers how to set up a development environment, run tests locally, understand the CI/CD system, use specialized coverage tools, work with test helpers (`taddons`, `tflow`, `tutils`), and execute benchmarks.

For information about the release and packaging process after testing, see [6.2 Packaging and Distribution](). For frontend-specific testing and build processes, see [6.3 Frontend Build System]().

---

## Development Setup

Mitmproxy uses [uv](https://docs.astral.sh/uv/) as its package manager for reproducible, fast dependency management. The development workflow is designed to be straightforward and cross-platform.

### Initial Setup

The basic setup process involves cloning the repository and using `uv` to manage the environment:

```bash
git clone https://github.com/mitmproxy/mitmproxy.git
cd mitmproxy
uv run mitmproxy --version
```

The `uv run` command automatically creates a virtual environment in `.venv/`, installs mitmproxy with all dependencies, and executes the specified command [CONTRIBUTING.md:21-28](). The project requires Python >= 3.12 [pyproject.toml:5-5]().

### Dependency Management and the `uv.lock` File

Dependencies are organized into groups in `pyproject.toml` [pyproject.toml:33-94]():

| Dependency Group | Purpose | Key Packages |
|-----------------|---------|--------------|
| `dependencies` | Core runtime dependencies | `aioquic`, `flask`, `h2`, `tornado`, `urwid` [pyproject.toml:33-60]() |
| `dev` | Development tools | `pytest`, `mypy`, `hypothesis`, `maturin`, `pdoc` [pyproject.toml:62-82]() |
| `tox` | Test environment management | `tox`, `tox-uv` [pyproject.toml:83-86]() |
| `ruff` | Code formatting and linting | `ruff` [pyproject.toml:87-89]() |
| `deploy` | Release and deployment | `awscli`, `twine` [pyproject.toml:90-93]() |

The project uses a strict `uv.lock` file to guarantee deterministic package resolutions across local development environments and CI runners [uv.lock:1-2](). Dependabot is configured to automate monthly updates for dependencies, grouping them by ecosystem such as `pytest`, `pyinstaller`, `mypy`, and `openssl` [.github/dependabot.yml:1-46]().

Sources: [pyproject.toml:1-118](), [uv.lock:1-29](), [CONTRIBUTING.md:15-45](), [.github/dependabot.yml:1-46]()

---

## Testing Infrastructure

### Test Framework Configuration

Mitmproxy uses **pytest** as its primary test framework with configuration specified in `pyproject.toml` [pyproject.toml:142-153]().

```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
asyncio_default_fixture_loop_scope = "function"
testpaths = "test"
addopts = "--capture=no --color=yes"
```

Key testing features:
- **Async support**: `asyncio_mode = "auto"` enables seamless testing of asynchronous coroutines [pyproject.toml:143-143]().
- **Test discovery**: Test modules are located under the `test/` directory [pyproject.toml:145-145]().
- **Warning filters**: Specific non-fatal warnings from dependencies such as `tornado` and `aioquic` are explicitly controlled to keep test output clean [pyproject.toml:147-152]().

### Coverage Configuration

Coverage settings define what code is included in quality metrics [pyproject.toml:119-140]().

```toml
[tool.coverage.run]
branch = false
omit = ["*contrib*", "*tnetstring*", "*platform*", "*main.py"]

[tool.coverage.report]
show_missing = true
exclude_lines = [
    "pragma: no cover",
    "raise NotImplementedError",
    "if typing.TYPE_CHECKING:",
    "@overload",
    "@abstractmethod",
    "assert_never"
]
```

The project enforces high test coverage standards across the codebase [CONTRIBUTING.md:63-65]().

Sources: [pyproject.toml:119-153](), [test/conftest.py:1-73](), [CONTRIBUTING.md:47-66]()

---

## Tox Environment Matrix and Individual Coverage

Tox manages multiple isolated test environments for different validation purposes. The GitHub Actions workflow `main.yml` executes these environments in parallel [.github/workflows/main.yml:21-35]().

### Tox Environment to Code Entity Mapping

This diagram associates Tox environments with the specific tools and configuration files they execute.

```mermaid
graph TB
    subgraph "Tox_Environments_[.github/workflows/main.yml]"
        lint["lint"]
        mypy_env["mypy"]
        indiv_cov["individual_coverage"]
        old_deps["old-dependencies"]
        offline["test-offline"]
        py_test["py3.12 / py3.13 / py3.14"]
    end
    
    subgraph "Code_Entities_&_Tools"
        ruff_tool["ruff (tool.ruff)"]
        mypy_tool["mypy (tool.mypy)"]
        pytest_tool["pytest (tool.pytest.ini_options)"]
        indiv_script["test/individual_coverage.py"]
        uv_lock["uv.lock (dependency resolution)"]
    end
    
    lint --> ruff_tool
    mypy_env --> mypy_tool
    py_test --> pytest_tool
    indiv_cov --> indiv_script
    old_deps --> uv_lock
```
*Figure 1: Tox environment mapping to execution tools and configuration definitions.*

### Environment Details

| Environment | Purpose |
|-------------|---------|
| `lint` | Enforces code style using `ruff` [.github/workflows/main.yml:25-25](). |
| `mypy` | Static type checking for `mitmproxy` and `examples` [pyproject.toml:78-78](). |
| `individual_coverage` | Ensures each file meets a 100% coverage threshold individually [test/individual_coverage.py:58-59](). |
| `old-dependencies` | Tests compatibility with minimum supported versions of dependencies [.github/workflows/main.yml:25-25](). |
| `test-offline` | Ensures tests can execute without an active internet connection [.github/workflows/main.yml:25-25](). |

### Individual Coverage Testing
The `test/individual_coverage.py` script is a specialized tool that iterates through every `.py` file in the `mitmproxy` directory [test/individual_coverage.py:92-93](). For each source file, it targets the corresponding test module and executes `pytest` with `--cov-fail-under 100` [test/individual_coverage.py:44-59](). This enforces that code additions are fully covered by dedicated tests. Files with intentional exemptions are listed under `[tool.pytest.individual_coverage]` in `pyproject.toml` [pyproject.toml:154-208]().

Sources: [pyproject.toml:78-89,154-208](), [.github/workflows/main.yml:21-35](), [test/individual_coverage.py:1-118]()

---

## Continuous Integration Pipeline

The main CI pipeline is defined in `.github/workflows/main.yml` and triggers on every push and pull request [.github/workflows/main.yml:3-11]().

### CI/CD Workflow Architecture

This diagram maps CI workflow jobs to their underlying build scripts and verification targets.

```mermaid
graph TB
    subgraph "GitHub_Actions_[main.yml]"
        job_tox["job:tox"]
        job_test["job:test"]
        job_build["job:build"]
        job_web["job:test-web-ui"]
        job_docker["job:test-docker"]
    end

    subgraph "Build_&_Release_Scripts"
        build_py["release/build.py"]
        selftest["release/selftest.py"]
        npm_test["web/ (npm test)"]
    end

    subgraph "Artifacts"
        wheel["mitmproxy-*.whl"]
        binaries["standalone binaries"]
        macos_app["mitmproxy.app"]
    end

    job_build --> build_py
    job_docker --> selftest
    job_web --> npm_test
    build_py --> binaries
    build_py --> macos_app
    job_tox --> wheel
```
*Figure 2: CI workflow job dependencies and target artifacts.*

### CI Components
1. **Multi-OS Testing**: Executes the full `pytest` matrix on `ubuntu-latest`, `windows-latest`, and `macos-latest` across Python 3.12, 3.13, and 3.14 [.github/workflows/main.yml:37-52]().
2. **Binary Compilation**: Uses PyInstaller via `release/build.py` to create standalone executables for Linux, Windows, and macOS [.github/workflows/main.yml:66-125]().
3. **Web UI**: Runs `npm test` within the `web/` directory and uploads test coverage [.github/workflows/main.yml:152-176]().
4. **Docker Validation**: Builds container images and executes `mitmdump -s /release/selftest.py` [.github/workflows/main.yml:177-190]().

### Autofix Workflow
The `autofix.yml` workflow automatically resolves formatting and lockfile inconsistencies [.github/workflows/autofix.yml:13-41]():
- Refreshes `uv.lock` [.github/workflows/autofix.yml:19-19]().
- Executes `ruff check --fix-only` and `ruff format` [.github/workflows/autofix.yml:23-24]().
- Generates web assets via `web/gen/all` [.github/workflows/autofix.yml:26-26]().
- Runs `eslint` and `prettier` checks [.github/workflows/autofix.yml:33-37]().

Sources: [.github/workflows/main.yml:1-190](), [.github/workflows/autofix.yml:1-41](), [pyproject.toml:63-94]()

---

## Test Helpers and Fixtures

Mitmproxy provides several robust helper utilities and test fixtures located in `test/conftest.py`, `mitmproxy/test/tutils.py`, and related modules.

### Test Helper Modules
- **`tutils` (`mitmproxy/test/tutils.py`)**: Provides baseline factory functions for constructing mock objects like `treq()` (HTTP requests), `tresp()` (HTTP responses), and `tdnsreq()` / `tdnsresp()` (DNS messages) [mitmproxy/test/tutils.py:5-95]().
- **`tflow`**: Provides helpers to construct `HTTPFlow`, `TCPFlow`, and `DNSFlow` instances populated with realistic requests and responses for unit testing addons and layers.
- **`taddons` (`mitmproxy/test/taddons.py`)**: Offers context managers and helper classes (such as `using(addon)`) to test addon event hooks and state transitions in isolation.

### Async Logging and Task Creation
- **`caplog_async`**: An `AsyncLogCaptureFixture` wrapper enabling tests to await specific log outputs with custom timeouts [test/conftest.py:51-73]().
- **`EagerTaskCreationEventLoopPolicy`**: Configures the event loop with `asyncio.eager_task_factory` so coroutines start executing immediately upon creation during test runs [test/conftest.py:34-43]().

### Platform Skipping Marks
Tests are frequently conditioned on host capabilities or operating systems using custom marks in `test/conftest.py`:
- `skip_windows`, `skip_not_windows`, `skip_not_linux` [test/conftest.py:12-20]().
- `skip_no_ipv6`: Skips tests if the host environment lacks IPv6 binding support [test/conftest.py:22-31]().

Sources: [test/conftest.py:1-73](), [mitmproxy/test/tutils.py:1-95](), [CONTRIBUTING.md:47-65]()

---

## Benchmarks

Performance regression testing is supported via benchmark scripts located under `test/bench/benchmark.py`. These benchmarks measure throughput, serialization overhead, and proxy layer processing performance under load, ensuring that core parsing and proxy forwarding paths maintain optimal efficiency across code changes.

Sources: [test/bench/benchmark.py:1-1]()

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [mitmproxy/io/compat.py](mitmproxy/io/compat.py)
- [mitmproxy/tools/web/index.html](mitmproxy/tools/web/index.html)
- [mitmproxy/version.py](mitmproxy/version.py)
- [release/README.md](release/README.md)
- [release/build.py](release/build.py)
- [release/docker/DockerHub-README.md](release/docker/DockerHub-README.md)
- [release/docker/Dockerfile](release/docker/Dockerfile)
- [release/docker/README.md](release/docker/README.md)
- [release/docker/docker-entrypoint.sh](release/docker/docker-entrypoint.sh)
- [release/installbuilder/mitmproxy.xml](release/installbuilder/mitmproxy.xml)
- [release/installbuilder/run.ps1](release/installbuilder/run.ps1)
- [release/selftest.py](release/selftest.py)
- [release/specs/.mitmproxy-wrapper](release/specs/.mitmproxy-wrapper)
- [release/specs/icon.icns](release/specs/icon.icns)
- [release/specs/macos-entitlements.plist](release/specs/macos-entitlements.plist)
- [release/specs/onedir.spec](release/specs/onedir.spec)

</details>



This page documents the technical implementation of mitmproxy's release engineering, including version management, the PyInstaller build system, platform-specific installers (InstallBuilder, macOS App), containerized distribution, and automated deployment pipelines.

## Version Management

The versioning system is centered in `mitmproxy/version.py`. It manages the human-readable version string and the internal binary serialization version.

- `VERSION`: The current semantic version (e.g., `13.0.0.dev`). [mitmproxy/version.py:5-5]()
- `FLOW_FORMAT_VERSION`: An integer bumped whenever the serialization format changes, ensuring backward compatibility checks. [mitmproxy/version.py:10-10]()
- `get_dev_version()`: Dynamically calculates version strings for non-tagged releases by querying git for the distance from the last tag and the current commit hash. [mitmproxy/version.py:13-50]()

During release preparation, the release workflow performs regex substitution on `VERSION` to remove the `.dev` suffix before committing. [mitmproxy/version.py:5-5]()

Sources: [mitmproxy/version.py:1-54]()

## Release Orchestration

The release process is a multi-stage automated workflow triggered via GitHub Actions and orchestrated via helper scripts and documentation checklists.

### Release Workflow Logic
The release scripts automate repository-level chores:
1. **Changelog Update**: Moves entries from "Unreleased" to a new versioned header using current dates [release/README.md:4-4]().
2. **Web Asset Compilation**: Generates production-ready frontend assets [release/build.py:1-54]().
3. **Version Bump**: Updates `mitmproxy/version.py` and prepares the next major `.dev` version [mitmproxy/version.py:5-5](), [release/README.md:59-62]().
4. **Tagging**: Creates a git tag and pushes to `origin` [release/README.md:5-5]().
5. **GitHub Release**: Automatically creates the release entry on GitHub [release/README.md:11-14]().

### Build and Deployment Flow
The build logic is encapsulated in `release/build.py`, which utilizes `click` to chain commands for different artifacts [release/build.py:26-28]().

Title: Build and Deployment Pipeline
```mermaid
graph TD
    subgraph "CI_Build_Matrix"
        L["Linux_x86_64_arm64"]
        W["Windows_x86_64"]
        M["macos_app_arm64_x86_64"]
    end

    L -->|"build.py standalone_binaries()"| P_LIN["PyInstaller Standalone"]
    W -->|"build.py standalone_binaries()"| P_WIN["PyInstaller Standalone"]
    M -->|"build.py macos_app()"| P_MAC["PyInstaller onedir.spec + App Bundle"]

    P_WIN -->|"InstallBuilder mitmproxy.xml"| IB["InstallBuilder EXE"]
    
    IB -->|"deploy.py"| S3_DL["S3/R2 Snapshots & Downloads"]
    P_LIN -->|"deploy.py"| S3_DL
    P_MAC -->|"deploy.py"| S3_DL
    
    wheel["wheel()"] -->|"deploy.py"| PYPI["PyPI (Twine)"]
```
Sources: [release/build.py:43-61](), [release/build.py:137-152](), [release/build.py:158-224](), [release/installbuilder/mitmproxy.xml:1-132](), [release/README.md:16-34]()

## PyInstaller Configuration

Mitmproxy uses PyInstaller to bundle the Python interpreter, dependencies (like `cryptography` and `mitmproxy_rs`), and static assets into single-file or directory-based distributions.

### Build Types
1. **Standalone (`standalone.spec`)**: Produces independent executables for `mitmproxy`, `mitmdump`, and `mitmweb`. Used for Linux and the portable Windows ZIP [release/build.py:137-152]().
2. **Onedir (`onedir.spec`)**: Produces a directory containing shared libraries and multiple entry-point executables. This is the foundation for the macOS `.app` bundle and Windows InstallBuilder packages [release/build.py:170-171]().

### Binary Self-Testing
To ensure the bundled environment is functional, `release/build.py` invokes `_test_binaries`. This function runs each generated tool with `--version` and executes `release/selftest.py` via the `-s` script flag to verify the addon environment [release/build.py:232-245]() (extended in script bounds).

Sources: [release/build.py:120-152](), [release/build.py:232-245]()

## Platform-Specific Distribution

### Windows: InstallBuilder
Windows uses a traditional `.exe` installer via InstallBuilder.
- **Project Configuration**: Defined in `release/installbuilder/mitmproxy.xml`, it bundles the `onedir` output [release/installbuilder/mitmproxy.xml:37-39]().
- **Shell Integration**: It uses `release/installbuilder/run.ps1` to launch tools, providing a wrapper that ensures proper terminal behavior [release/installbuilder/mitmproxy.xml:61-64](), [release/installbuilder/run.ps1:1-6]().
- **Path Management**: Automatically adds the `bin` directory to the user's `PATH` [release/installbuilder/mitmproxy.xml:42-48]().

### macOS: App Bundle and Notarization
The macOS build involves a signing and notarization process handled in `release/build.py`:
1. **App Bundle**: Created via `onedir.spec` with custom icons and entitlements [release/build.py:170-171]().
2. **Notarization**: Invokes `xcrun notarytool` to submit a ZIP of the app bundle to Apple's notary service [release/build.py:178-210]().
3. **Packaging**: The final `.app` is archived into a `.tar.gz` for distribution [release/build.py:221-223]().

### Docker
The Docker image is built using a multi-stage `Dockerfile`.
1. **Stage 1 (`wheelbuilder`)**: Uses `python:3.14-trixie` to build/collect wheels from the local directory [release/docker/Dockerfile:1-5]().
2. **Stage 2 (final)**: A `python:3.14-slim-trixie` base that installs `gosu` and `nano` [release/docker/Dockerfile:6-11]().
3. **Entrypoint**: `docker-entrypoint.sh` handles UID/GID mapping based on the owner of `mitmproxy-ca.pem` in the volume at `/home/mitmproxy/.mitmproxy` [release/docker/docker-entrypoint.sh:8-24]().

Sources: [release/installbuilder/mitmproxy.xml:1-132](), [release/build.py:158-224](), [release/docker/Dockerfile:1-27](), [release/docker/docker-entrypoint.sh:1-27]()

## Deployment Pipeline

The deployment phase handles the final transit of artifacts to production channels. It distinguishes between branch snapshots and tagged releases.

### Distribution Channels
| Channel | Technology | Target Path / URL |
| :--- | :--- | :--- |
| **Snapshots** | AWS S3 | `https://mitmproxy.org/downloads/snapshots/` |
| **Downloads** | Cloudflare R2 | `https://mitmproxy.org/downloads/` |
| **PyPI** | Twine | `https://pypi.python.org/pypi/mitmproxy` |
| **Docker** | Hub | `https://hub.docker.com/r/mitmproxy/mitmproxy/` |
| **MS Store** | Microsoft | `https://apps.microsoft.com/store/detail/mitmproxy/9NWNDLQMNZD7` |

Sources: [release/README.md:11-48](), [release/build.py:43-54]()

## Frontend Asset Generation
Before any distribution can occur, the React-based web interface must be compiled.
- **Build Process**: Release instructions run build steps inside the web assets directory [release/README.md:1-62]().
- **Asset Location**: Compiled static assets are integrated into the Python package for standalone distribution [release/build.py:137-152]().

Sources: [release/README.md:1-62](), [release/build.py:137-152]()

## Code Entity Map

The following diagram maps distribution concepts to the specific code entities that implement them.

Title: Packaging and Release Entity Mapping
```mermaid
classDiagram
    class BuildCLI {
        <<Script>>
        release/build.py
        +wheel()
        +standalone_binaries()
        +macos_app()
        +_test_binaries()
    }
    class DockerContext {
        <<Directory>>
        release/docker/
        +Dockerfile
        +docker-entrypoint.sh
    }
    class InstallBuilderProject {
        <<XML>>
        release/installbuilder/mitmproxy.xml
        +folderList
        +startMenuShortcutList
    }
    class VersionModule {
        <<Module>>
        mitmproxy/version.py
        +VERSION
        +FLOW_FORMAT_VERSION
        +get_dev_version()
    }

    BuildCLI ..> "release/specs/onedir.spec" : "Uses"
    BuildCLI ..> "release/selftest.py" : "Validates binaries"
    DockerContext ..> "wheel" : "Consumes .whl from build.py"
    InstallBuilderProject ..> BuildCLI : "Bundles onedir output"
```
Sources: [release/build.py:26-245](), [release/docker/Dockerfile:1-27](), [release/installbuilder/mitmproxy.xml:1-132](), [mitmproxy/version.py:1-50]()

---

# Page: Frontend Build System

# Frontend Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/node-version.txt](.github/node-version.txt)
- [release/deploy.py](release/deploy.py)
- [release/github-release-notes.txt](release/github-release-notes.txt)
- [release/release.py](release/release.py)
- [test/mitmproxy/test_version.py](test/mitmproxy/test_version.py)
- [web/README.md](web/README.md)
- [web/eslint.config.mjs](web/eslint.config.mjs)
- [web/gen/all](web/gen/all)
- [web/gen/backend_consts.py](web/gen/backend_consts.py)
- [web/gen/options_js.py](web/gen/options_js.py)
- [web/gen/tflow_js.py](web/gen/tflow_js.py)
- [web/jest.config.js](web/jest.config.js)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/setup-global-jest.js](web/setup-global-jest.js)
- [web/setup-jest.js](web/setup-jest.js)
- [web/src/js/__tests__/components/FlowView/ConnectionSpec.tsx](web/src/js/__tests__/components/FlowView/ConnectionSpec.tsx)
- [web/src/js/__tests__/utilsSpec.tsx](web/src/js/__tests__/utilsSpec.tsx)
- [web/src/js/backends/consts.ts](web/src/js/backends/consts.ts)
- [web/src/js/components/FlowView/Connection.tsx](web/src/js/components/FlowView/Connection.tsx)
- [web/src/js/components/FlowView/DnsMessages.tsx](web/src/js/components/FlowView/DnsMessages.tsx)
- [web/src/js/components/Modes/Popover.tsx](web/src/js/components/Modes/Popover.tsx)
- [web/src/js/flow.ts](web/src/js/flow.ts)
- [web/src/js/flow/export.ts](web/src/js/flow/export.ts)
- [web/src/js/utils.ts](web/src/js/utils.ts)

</details>



## Purpose and Scope

The mitmproxy web frontend build system is responsible for compiling, bundling, and packaging the React-based web interface (`mitmweb`). The system transforms TypeScript source code, Less stylesheets, and various assets into a deployable static bundle served by the mitmproxy Python backend [web/package.json:4-10]().

The build system utilizes **Vite**, providing a fast development experience with Hot Module Replacement (HMR) and optimized production builds [web/package.json:6-6](), [web/package.json:57-57](). The target environment requires Node.js 24 or above [.github/node-version.txt:1-1](). The output is served by the `WebMaster` as static assets. The build process is designed to ensure that the frontend remains synchronized with the backend's data models and options [web/src/js/flow.ts:1-3]().

Sources: [web/package.json:4-10](), [web/package.json:57-57](), [.github/node-version.txt:1-1](), [web/src/js/flow.ts:1-3]()

## Technologies and Dependencies

The frontend leverages a modern ecosystem focused on type safety and reactive state management.

| Category | Technologies |
|----------|-------------|
| **UI Framework** | React 19 [web/package.json:27-27]() |
| **State Management** | Redux (via @reduxjs/toolkit 2.8), React-Redux 9 [web/package.json:19-29]() |
| **Build Toolchain** | Vite 7, TypeScript 5.8, Less 4 [web/package.json:51-57]() |
| **Code Editor** | CodeMirror 6 [web/package.json:23-23]() |
| **Testing** | Jest 29, React Testing Library [web/package.json:33-48]() |
| **Code Quality** | ESLint 9, Prettier 3 [web/package.json:45-52]() |

Sources: [web/package.json:11-58](), [web/package-lock.json:8-56]()

## Build System Architecture

The build system is orchestrated via `npm` scripts defined in `package.json`, which invoke Vite for bundling, TypeScript for type checking, and Jest for testing [web/package.json:4-10]().

### Data Flow and Transformation

Title: Frontend Build Data Flow

```mermaid
flowchart TD
    subgraph SourceSpace["web/src"]
        TSX["ReactComponents"]
        TS["LogicAndDucks"]
        Styles["Stylesheets"]
    end

    subgraph GenerationSpace["web/gen"]
        TFlowGen["tflow_js.py"]
        OptionsGen["options_js.py"]
        GeneratedJS["GeneratedTypeScriptModels"]
        TFlowGen -.->|"Generates"| GeneratedJS
        OptionsGen -.->|"Generates"| GeneratedJS
    end

    subgraph BuildPipeline["ViteAndTools"]
        Vite["ViteBundler"]
        Tsc["tscNoEmit"]
        ESLint["ESLintRunner"]

        TSX --> Vite
        TS --> Vite
        Styles --> Vite
        GeneratedJS --> Vite
    end

    subgraph OutputSpace["mitmproxy/tools/web/static"]
        Bundle["StaticBundlesAndHtml"]
    end

    Vite -->|"ci-build-release"| Bundle
    Tsc -->|"Validation"| Vite
    ESLint -->|"Linting"| Vite
```

Sources: [web/package.json:4-10](), [release/release.py:79-88]()

## Key Build Scripts

The following scripts in `web/package.json` drive the frontend lifecycle:

*   `npm start`: Launches the **Vite** development server for local frontend development [web/package.json:6-6](), [web/README.md:8-8]().
*   `npm run ci-build-release`: Cleans the existing static directory and performs a production build using `vite build` [web/package.json:9-9](). The output is written to `mitmproxy/tools/web/static` as packaged assets for release [release/release.py:82-87]().
*   `npm test`: Executes a comprehensive suite including ESLint, TypeScript type-checking (`tsc --noEmit`), and Jest unit tests with code coverage [web/package.json:5-5]().
*   `npm run prettier`: Formats the codebase according to project standards using Prettier [web/package.json:7-7]().
*   `npm run eslint`: Fixes and checks linting rules across the codebase [web/package.json:8-8]().

Sources: [web/package.json:4-10](), [release/release.py:79-88](), [web/README.md:1-16]()

## Code Generation (`web/gen`)

To maintain synchronization between the Python backend's data structures and the TypeScript frontend, mitmproxy uses generation scripts located under `web/gen` [web/src/js/flow.ts:1-3](). These scripts bridge the gap between Python logic and TypeScript types, ensuring that frontend models like `Flow`, `HTTPFlow`, and backend constants (`ReverseProxyProtocols`, `SyntaxHighlight`) stay consistent [web/src/js/flow.ts:18-36](), [web/src/js/backends/consts.ts:1-21]().

### Option and Flow Synchronization

Title: Option and Flow Model Synchronization

```mermaid
sequenceDiagram
    participant PythonBackend as "PythonBackend"
    participant GenScript as "web/gen/options_js.py"
    participant TypeScriptModel as "web/src/js/flow.ts"

    GenScript->>PythonBackend: "InspectOptManagerModels"
    PythonBackend-->>GenScript: "IntrospectionData"
    GenScript->>TypeScriptModel: "WriteTypeScriptInterfaces"
    Note over GenScript,TypeScriptModel: "Ensures type safety across REST and WebSocket APIs"
```

Sources: [web/src/js/flow.ts:1-18](), [web/src/js/backends/consts.ts:1-21]()

## Frontend Internal Structure

The `web/src` directory separates UI components from state management and utility routines [web/src/js/utils.ts:1-242]().

### Directory Organization

| Path | Description |
|------|-------------|
| `web/src/js/components/` | React UI components (e.g., `Connection.tsx`, `DnsMessages.tsx`) [web/src/js/components/FlowView/Connection.tsx:1-12](). |
| `web/src/js/flow.ts` | TypeScript interface definitions for flows, connections, and messages [web/src/js/flow.ts:1-161](). |
| `web/src/js/utils.ts` | Helper utilities like `formatSize`, `formatTimeStamp`, `fetchApi`, and `runCommand` [web/src/js/utils.ts:13-147](). |
| `web/src/js/backends/consts.ts` | Auto-generated backend constants and enums [web/src/js/backends/consts.ts:1-21](). |

Sources: [web/src/js/components/FlowView/Connection.tsx:1-12](), [web/src/js/flow.ts:1-161](), [web/src/js/utils.ts:13-147](), [web/src/js/backends/consts.ts:1-21]()

### Utility Logic and API Calls

The frontend includes helper modules for formatting bytes, rendering timestamps, and interfacing with the mitmweb REST/command endpoints using `fetchApi` and `runCommand` [web/src/js/utils.ts:13-147]().

Title: Utility and API Architecture

```mermaid
flowchart LR
    subgraph Utilities["web/src/js/utils.ts"]
        FormatSize["formatSize"]
        FormatTime["formatTimeStamp"]
        FetchApi["fetchApi"]
        RunCommand["runCommand"]
    end

    subgraph Consumers["ReactComponents"]
        ConnectionComp["Connection.tsx"]
        ExportModule["export.ts"]
    end

    ConnectionComp --> FormatTime
    ConnectionComp --> FormatSize
    ExportModule --> RunCommand
    RunCommand --> FetchApi
```

Sources: [web/src/js/utils.ts:13-147](), [web/src/js/components/FlowView/Connection.tsx:1-80](), [web/src/js/flow/export.ts:1-22]()

## Testing Infrastructure

The frontend uses **Jest** and **React Testing Library** for test execution [web/package.json:33-49](). The test suite runs in a `jsdom` environment with code coverage enabled [web/package.json:5-5]().

### Testing Workflow

1.  **Linting**: `eslint .` checks for code style and syntax rules [web/package.json:5-5]().
2.  **Type Checking**: `tsc --noEmit` validates TypeScript correctness across all components and state stores without writing output files [web/package.json:5-5]().
3.  **Unit Tests**: `jest --coverage` runs specifications under `web/src/js/__tests__/` and tracks coverage [web/package.json:5-5]().

Sources: [web/package.json:5-5](), [web/package.json:33-49](), [web/src/js/__tests__/utilsSpec.tsx:1-91]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/contrib/tls_passthrough.py](examples/contrib/tls_passthrough.py)
- [mitmproxy/addons/__init__.py](mitmproxy/addons/__init__.py)
- [mitmproxy/addons/command_history.py](mitmproxy/addons/command_history.py)
- [mitmproxy/addons/proxyserver.py](mitmproxy/addons/proxyserver.py)
- [mitmproxy/addons/tlsconfig.py](mitmproxy/addons/tlsconfig.py)
- [mitmproxy/certs.py](mitmproxy/certs.py)
- [mitmproxy/command.py](mitmproxy/command.py)
- [mitmproxy/flow.py](mitmproxy/flow.py)
- [mitmproxy/http.py](mitmproxy/http.py)
- [mitmproxy/net/http/url.py](mitmproxy/net/http/url.py)
- [mitmproxy/net/server_spec.py](mitmproxy/net/server_spec.py)
- [mitmproxy/net/tls.py](mitmproxy/net/tls.py)
- [mitmproxy/options.py](mitmproxy/options.py)
- [mitmproxy/optmanager.py](mitmproxy/optmanager.py)
- [mitmproxy/proxy/layers/tls.py](mitmproxy/proxy/layers/tls.py)
- [mitmproxy/proxy/mode_servers.py](mitmproxy/proxy/mode_servers.py)
- [mitmproxy/proxy/mode_specs.py](mitmproxy/proxy/mode_specs.py)
- [mitmproxy/proxy/server.py](mitmproxy/proxy/server.py)
- [mitmproxy/tcp.py](mitmproxy/tcp.py)
- [mitmproxy/tools/cmdline.py](mitmproxy/tools/cmdline.py)
- [mitmproxy/tools/console/commander/commander.py](mitmproxy/tools/console/commander/commander.py)
- [mitmproxy/tools/main.py](mitmproxy/tools/main.py)
- [mitmproxy/types.py](mitmproxy/types.py)
- [test/mitmproxy/addons/test_command_history.py](test/mitmproxy/addons/test_command_history.py)
- [test/mitmproxy/addons/test_proxyserver.py](test/mitmproxy/addons/test_proxyserver.py)
- [test/mitmproxy/addons/test_tlsconfig.py](test/mitmproxy/addons/test_tlsconfig.py)
- [test/mitmproxy/net/http/test_url.py](test/mitmproxy/net/http/test_url.py)
- [test/mitmproxy/net/test_server_spec.py](test/mitmproxy/net/test_server_spec.py)
- [test/mitmproxy/net/test_tls.py](test/mitmproxy/net/test_tls.py)
- [test/mitmproxy/proxy/layers/test_tls.py](test/mitmproxy/proxy/layers/test_tls.py)
- [test/mitmproxy/proxy/test_mode_servers.py](test/mitmproxy/proxy/test_mode_servers.py)
- [test/mitmproxy/proxy/test_mode_specs.py](test/mitmproxy/proxy/test_mode_specs.py)
- [test/mitmproxy/proxy/tutils.py](test/mitmproxy/proxy/tutils.py)
- [test/mitmproxy/test_certs.py](test/mitmproxy/test_certs.py)
- [test/mitmproxy/test_command.py](test/mitmproxy/test_command.py)
- [test/mitmproxy/test_flow.py](test/mitmproxy/test_flow.py)
- [test/mitmproxy/test_http.py](test/mitmproxy/test_http.py)
- [test/mitmproxy/test_optmanager.py](test/mitmproxy/test_optmanager.py)
- [test/mitmproxy/test_proxy.py](test/mitmproxy/test_proxy.py)
- [test/mitmproxy/test_types.py](test/mitmproxy/test_types.py)
- [test/mitmproxy/tools/console/test_commander.py](test/mitmproxy/tools/console/test_commander.py)
- [test/mitmproxy/tools/console/test_defaultkeys.py](test/mitmproxy/tools/console/test_defaultkeys.py)
- [web/src/js/ducks/_options_gen.ts](web/src/js/ducks/_options_gen.ts)

</details>



This page provides a comprehensive reference for terms, jargon, and domain-specific concepts used within the mitmproxy codebase. It is intended to help onboarding engineers navigate the relationships between natural language concepts and their underlying code implementations.

## Overview and Scope

The mitmproxy glossary bridges high-level proxy concepts, networking terminology, and specific abstractions implemented across the codebase. Every term links directly to its authoritative definition or implementation in the source tree, facilitating rapid code navigation and architectural comprehension.

Sources: `[mitmproxy/flow.py:44-53]()`, `[mitmproxy/certs.py:64-110]()`

---

## Core Data Structures

### Flow
A **Flow** is the fundamental unit of network traffic in mitmproxy. It represents a complete interaction (e.g., an HTTP request/response pair or a sequence of TCP messages) between a client and a server.
*   **Implementation**: Defined in `mitmproxy/flow.py`. It is an abstract base class inherited by protocol-specific implementations `mitmproxy.http.HTTPFlow`, `mitmproxy.tcp.TCPFlow`, and `mitmproxy.udp.UDPFlow` [mitmproxy/flow.py:44-53]().
*   **Key Classes**:
    *   `Flow`: Base class providing metadata like `id`, `intercepted` status, `comment`, and state serialization methods [mitmproxy/flow.py:112-159]().
    *   `HTTPFlow`: Represents an HTTP transaction [mitmproxy/http.py:1]().
    *   `TCPFlow`: Represents a stream of TCP messages [mitmproxy/tcp.py:23]().
    *   `UDPFlow`: Represents a stream of UDP messages [mitmproxy/udp.py:1]().
*   **Lifecycle**: Flows are created when a connection is established and updated as the protocol layer processes data. They can be serialized to disk via `mitmproxy.io.FlowWriter` and read via `mitmproxy.io.FlowReader` [test/mitmproxy/test_flow.py:42-47]().
*   **Versioning**: Each serialized flow includes a `FLOW_FORMAT_VERSION` to ensure compatibility across updates [mitmproxy/flow.py:145]().

### Connection (Client & Server)
Mitmproxy maintains distinct objects for the two "legs" of a proxied connection.
*   **Client Connection**: Represented by `connection.Client`. It contains details about the client connecting to mitmproxy (e.g., `peername`, `tls_established`, `sni`) [mitmproxy/flow.py:55-56]().
*   **Server Connection**: Represented by `connection.Server`. It contains details about mitmproxy's connection to the destination server [mitmproxy/flow.py:58-66]().

### Error
In mitmproxy, an `Error` object represents protocol-level or connection-level failures that occur outside of a standard response (e.g., a connection timeout or a TCP reset). This is distinct from an HTTP 500 error, which is a valid `Response` object [mitmproxy/flow.py:19-27]().

Diagram: Flow Serialization and State Management
```mermaid
graph TD
    subgraph Natural_Language_Space
        NL_Flow["UserNetworkFlow"] --> NL_Serial["FlowSerializationToDisk"]
    end

    subgraph Code_Entity_Space
        NL_Flow --> CE_Flow["mitmproxy.flow.Flow"]
        CE_Flow --> CE_GetState["mitmproxy.flow.Flow.get_state"]
        CE_GetState --> CE_TNetstring["mitmproxy.io.tnetstring"]
        NL_Serial --> CE_Writer["mitmproxy.io.FlowWriter"]
        CE_Writer --> CE_Stream["mitmproxy.io.FlowReader.stream"]
    end
```
Sources: `[mitmproxy/flow.py:44-194]`, `[test/mitmproxy/test_flow.py:34-56]`

---

## Configuration and Options System

### OptManager and Options
Mitmproxy manages configuration using a reactive option management system.
*   **Implementation**: `mitmproxy/optmanager.py` and `mitmproxy/options.py`.
*   **Functionality**: `OptManager` provides type-checked option storage, rollback capabilities upon errors via `rollback()`, and a weak-reference subscription model via `subscribe()` [mitmproxy/optmanager.py:99-175](). `Options` inherits from `OptManager` and defines all built-in options such as `listen_port`, `mode`, `ignore_hosts`, and `http2` [mitmproxy/options.py:12-182]().

Sources: `[mitmproxy/optmanager.py:99-175]`, `[mitmproxy/options.py:12-182]`

---

## Command System

### CommandManager and Command
The command system allows users and extensions to invoke typed operations via the UI or CLI.
*   **Implementation**: `mitmproxy/command.py`.
*   **Functionality**: `CommandManager` collects command definitions from addons, registers them, and exposes parsing and execution functions [mitmproxy/command.py:167-194](). Each `Command` wraps a Python function, inspecting its type annotations to perform automatic argument binding, type-checking, and conversion [mitmproxy/command.py:65-159]().

Sources: `[mitmproxy/command.py:65-194]`

---

## Security and TLS Concepts

### CertStore
The central repository for managing CA certificates and generating leaf certificates on-the-fly for intercepted domains.
*   **Implementation**: `mitmproxy/certs.py`.
*   **Functionality**: It handles loading the mitmproxy CA and uses it to sign new certificates that match the `CN` or `altnames` (SANs) of the target server [mitmproxy/certs.py:64-110](), [test/mitmproxy/test_certs.py:81-92]().
*   **Expiry**: Leaf certificates are generated with a strict validity period (`CERT_EXPIRY`) to comply with modern browser and client requirements [mitmproxy/certs.py:41](), [test/mitmproxy/test_certs.py:148-157]().

### TlsConfig
An addon that supplies the proxy core with the necessary OpenSSL connection objects to negotiate TLS.
*   **Implementation**: `mitmproxy/addons/tlsconfig.py`.
*   **Responsibilities**:
    *   Configuring ALPN (`alpn_select_callback`) for protocol negotiation [mitmproxy/addons/tlsconfig.py:92-114]().
    *   Setting TLS versions (`tls_version_client_min`, `tls_version_server_min`) for client and server connections [mitmproxy/addons/tlsconfig.py:142-170]().
    *   Managing cipher suites, including security level settings (`_default_ciphers`) for older TLS versions [mitmproxy/addons/tlsconfig.py:34-77]().

Diagram: TLS Configuration and Context Creation
```mermaid
graph TD
    subgraph Natural_Language_Space
        NL_TLS["TLSConnectionSetup"] --> NL_Cipher["CipherAndProtocolConfiguration"]
    end

    subgraph Code_Entity_Space
        NL_TLS --> CE_TlsConfig["mitmproxy.addons.tlsconfig.TlsConfig"]
        CE_TlsConfig --> CE_Callback["mitmproxy.addons.tlsconfig.alpn_select_callback"]
        NL_Cipher --> CE_CreateContext["mitmproxy.net.tls.create_proxy_server_context"]
        CE_CreateContext --> CE_SSLContext["OpenSSL.SSL.Context"]
    end
```
Sources: `[mitmproxy/certs.py:40-110]`, `[mitmproxy/addons/tlsconfig.py:34-120]`, `[mitmproxy/net/tls.py:152-215]`, `[test/mitmproxy/test_certs.py:147-185]`

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ALPN** | Protocol negotiation during TLS handshake (e.g., selecting `h2` or `http/1.1`). | `[mitmproxy/addons/tlsconfig.py:92]()` |
| **CertStore** | Repository for CA certificates and dynamic leaf certificate generation. | `[mitmproxy/certs.py:64]()` |
| **CommandManager** | Registry and dispatcher for typed interactive commands. | `[mitmproxy/command.py:167]()` |
| **Error** | Non-protocol exception or connection failure object attached to a flow. | `[mitmproxy/flow.py:19-27]()` |
| **Flow Format Version** | Internal versioning for serialized flow files (increments on breaking changes). | `[mitmproxy/flow.py:145]()` |
| **Intercept** | Pausing a flow to allow manual modification before forwarding. | `[mitmproxy/flow.py:71-75]()` |
| **Marker** | A visual annotation (e.g., Unicode emoji name) applied to a flow by a user. | `[mitmproxy/flow.py:77-90]()` |
| **OptManager** | Base class providing type-checked option validation, subscription, and rollback. | `[mitmproxy/optmanager.py:99]()` |
| **Proxyserver** | Addon responsible for orchestrating proxy server instances and active connection handlers. | `[mitmproxy/addons/proxyserver.py:113]()` |
| **TlsConfig** | Addon responsible for supplying OpenSSL connection parameters and ALPN callbacks. | `[mitmproxy/addons/tlsconfig.py:117]()` |

Sources: `[mitmproxy/flow.py:19-159]`, `[mitmproxy/certs.py:64-110]`, `[mitmproxy/addons/tlsconfig.py:92-117]`, `[mitmproxy/optmanager.py:99-175]`, `[mitmproxy/command.py:167-194]`, `[mitmproxy/addons/proxyserver.py:113-145]`