# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [agent-workspace/agent_helpers.py](agent-workspace/agent_helpers.py)
- [phone-harness](phone-harness)
- [src/phone_harness/__init__.py](src/phone_harness/__init__.py)

</details>



`phone-harness` is a Python-based automation framework that allows coding agents (such as Claude Code or Codex) and direct scripts to control physical and cloud-hosted mobile devices [README.md:26-28](). It provides a unified helper API that abstracts away the underlying differences between platforms—enabling consistent interaction via screen observation, text finding, tapping, typing, scrolling, and shell execution [SKILL.md:10-14]().

Sources: [SKILL.md:10-14](), [README.md:26-28]()

---

## 1. Supported Device Modes

The harness supports four distinct device operating modes, selected automatically via environment settings or explicit configuration [SKILL.md:24-30]():

| Mode | Target Platform | Connection / Mechanics | Requirements |
| :--- | :--- | :--- | :--- |
| **Personal iPhone** | iOS 18+ | macOS iPhone Mirroring window | macOS 15+, paired iPhone, Accessibility + Screen Recording permissions [SKILL.md:26]() |
| **Android on the Desk** | Android | Direct `adb` transport (USB or Wi-Fi) | macOS, Linux, or Windows with `adb` and USB debugging enabled [SKILL.md:27]() |
| **Cloud iPhone** | iOS (Remote) | HTTPS REST API ops protocol | `phone-harness.com` account and signed-in session [SKILL.md:28]() |
| **Cloud Android** | Android (Remote) | `adb` over outbound TCP + Cloud session API | Cloud device session plus local `adb` client [SKILL.md:29]() |

For setup procedures, platform prerequisites, and permission diagnostics, see [Getting Started & Installation](#1.1). For settings management and agent workspace persistence, see [Configuration and Agent Workspace](#1.2).

Sources: [SKILL.md:24-30]()

---

## 2. High-Level Architecture

The system bridges natural language agent commands or CLI script executions to concrete device driver implementations. The entry point dispatches Python snippets through the core helper interfaces, which route commands to specific backend transports depending on the active device configuration.

```mermaid
graph TD
    CLI["phone-harness CLI"] -->|Invokes Python Module| Run["phone_harness.run"]
    Run -->|Imports Core API| Helpers["phone_harness.helpers"]
    Helpers -->|Evaluates Config| Config["phone_harness.config"]
    Helpers -->|Dispatches Ops| Transport["phone_harness.transport"]
    Transport --> Mirror["mirror.py (Personal iPhone Backend)"]
    Transport --> Android["android.py (Android adb Backend)"]
    Transport --> Remote["remote.py (Cloud Remote Backend)"]
```
*Figure 1: High-level architectural data flow from CLI invocation down to platform backends.*

Sources: [phone-harness:4](), [SKILL.md:10-14]()

---

## 3. Child Pages & Navigation

This parent page provides a high-level summary of `phone-harness`. Detailed technical specifications and implementation guides are organized into the following child pages:

- **[Getting Started & Installation](#1.1)** — Detailed installation instructions via `uv` or `pip`, platform prerequisites, OS-level permission guides, diagnostic ladder (`doctor`), and self-update routines.
- **[Configuration and Agent Workspace](#1.2)** — Environment variable configuration (`PHONE_HARNESS_*`), settings managed in `config.py`, configuration directories, and local agent workspace persistence (`~/.phone-harness/agent-workspace`).

Sources: [SKILL.md:34](), [README.md:70-74]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.md](install.md)
- [onboarding.md](onboarding.md)
- [setup/android.md](setup/android.md)
- [setup/api.md](setup/api.md)
- [setup/cloud.md](setup/cloud.md)
- [setup/ios.md](setup/ios.md)
- [src/phone_harness/update.py](src/phone_harness/update.py)
- [tests/test_pricing_copy.py](tests/test_pricing_copy.py)
- [tests/test_update.py](tests/test_update.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This section covers the technical installation, environment provisioning, platform prerequisites, permission models, diagnostic validation (`doctor`), and the self-update architecture of `phone-harness`. It details how the CLI bootstrap operates across macOS, Linux, and Windows, how native platform dependencies (`PyObjC`, `adb`) are resolved, and how local workspaces and update cycles are managed.

Sources: `install.md:1-23`, `onboarding.md:1-16`, `src/phone_harness/update.py:1-10`

---

## Installation Pathways & Package Management

`phone-harness` targets Python 3.10 or newer (Python 3.12 recommended) `[uv.lock:3]`. Depending on the target environment, installation proceeds via package tools or git checkouts `[install.md:26-36, 94-100]`.

### Fast Path (uv tool)
For isolated CLI usage, `uv` installs the tool directly:
```bash
uv tool install --python 3.12 --upgrade --force phone-harness
```
`[install.md:28-30]`

On macOS, the package automatically pulls native Apple framework bridges via `uv.lock` (`pyobjc-core`, `pyobjc-framework-applicationservices`, `pyobjc-framework-cocoa`, `pyobjc-framework-quartz`, `pyobjc-framework-vision`) `[uv.lock:5-14]`.

### Alternative Installers
- **Standard Pip**: `pip install phone-harness` with upgrades managed via `pip install -U phone-harness` `[install.md:91-92]`.
- **Contributor Checkout**:
  ```bash
  git clone https://github.com/phone-harness/phone-harness ~/.phone-harness
  cd ~/.phone-harness
  pip install -e .
  ```
  `[install.md:96-100]`

### Agent Workspace Storage
Helper extensions and custom scripts reside in an isolated agent workspace outside the package install path to ensure upgrades do not overwrite modifications `[install.md:59-67]`. 
- Defaults to `~/.phone-harness/agent-workspace` or `~/.local/share/phone-harness/agent-workspace` (`XDG_DATA_HOME`) `[install.md:59-63]`.
- Overridable via the environment variable `PH_AGENT_WORKSPACE` `[install.md:63]`.
- Initialized on first run by cloning packaged default helpers; existing workspaces remain untouched `[install.md:64-67]`.

Sources: `install.md:26-107`, `uv.lock:1-23`

---

## Platform Prerequisites & Device Transport Modes

`phone-harness` supports distinct runtime backends selected via configuration or environment variables `[install.md:5-12, 68-70]`.

| Mode | Minimum Requirements | Transport Details | Setup Guide |
| :--- | :--- | :--- | :--- |
| **Personal iPhone** | macOS 15+, iOS 18+, paired iPhone Mirroring app | macOS Accessibility and Screen Recording permissions | `[setup/ios.md:5-18]()` |
| **Android on Desk** | macOS, Linux, or Windows; `adb` (platform-tools) | USB debugging or Wi-Fi wireless pairing code | `[setup/android.md:5-20]()` |
| **Cloud iPhone** | Python 3.10+, HTTPS client | HTTPS control protocol (`control.url`, `control.token`) | `[setup/cloud.md:5-15]()` |
| **Cloud Android** | Python 3.10+, `adb`, outbound TCP to adb port | Remote `adb` forwarding over authenticated session | `[setup/cloud.md:5-15]()` |

Sources: `install.md:14-23`, `setup/ios.md:5-23`, `setup/android.md:5-21`, `setup/cloud.md:5-18`

---

## Diagnostics and Health Verification (`doctor`)

The system health checker (`phone-harness doctor`) traverses a validation ladder to inspect platform dependencies, permissions, and device connectivity `[install.md:71-72, 130-138]`.

- **macOS Permissions**: Verifies that the host application running Python has been granted **Accessibility** (for tap/type event injection) and **Screen Recording** (for frame capture) in macOS System Settings `[setup/ios.md:11-18]`.
- **Android Bridge**: Checks `adb` server status, device enumeration, and authorization state (`device` vs `unauthorized` vs `offline`) `[setup/android.md:16-26]`.
- **Cloud Sessions**: Validates authentication tokens (`Authorization: Bearer`) and API connectivity to `api.phone-harness.com` `[setup/api.md:6-19]`.

Sources: `install.md:130-138`, `onboarding.md:8-16`, `setup/ios.md:30-35`, `setup/android.md:22-28`

---

## Self-Update Mechanism (`update.py`)

The self-upgrade module (`src/phone_harness/update.py`) enforces update notifications and handles upgrade execution without executing unauthorized background updates `[src/phone_harness/update.py:1-10]`.

### Version Comparison and Caching
- Version strings are parsed into numeric tuples via `update._parse()` and compared via `update.is_newer()` `[src/phone_harness/update.py:35-55]`.
- PyPI checks are cached locally in the update cache (`update.json`) and run at most once every 24 hours (`CHECK_INTERVAL = 86400`) `[src/phone_harness/update.py:21, 57-69, 105-108]`.
- Network errors or timeouts during PyPI checks are suppressed silently to prevent CLI disruption `[src/phone_harness/update.py:85-90, 157-162]`.

### Install Mode Detection & Execution
The CLI detects its runtime origin via `update.install_mode()`:
1. **`uv`**: If running inside a `uv` tool prefix (`update.is_uv_tool_prefix()`), `update.cmd_update()` invokes `uv tool upgrade phone-harness` `[src/phone_harness/update.py:165-168, 184-185, 205-207]`.
2. **`git`**: If executing inside a git working tree (`update.git_checkout_root()`), it runs `git -C <root> pull --ff-only` `[src/phone_harness/update.py:171-179, 186-187, 208-212]`.
3. **`pip`**: For standard site-packages installations, it prints the explicit `pip install -U phone-harness` upgrade command without executing it automatically `[src/phone_harness/update.py:188, 213-214]`

Sources: `src/phone_harness/update.py:1-214`, `tests/test_update.py:34-163`

---

## Architectural Mapping: Installation to Code Entities

The following diagram bridges the natural language installation and update workflows to their underlying Python code entities.

```mermaid
graph TD
    UserCmd["User CLI Command"] -->|Executes| MainRun["phone_harness.run"]
    MainRun -->|Checks Notifications| UpdateAnnounce["phone_harness.update.announce()"]
    UpdateAnnounce -->|Reads PyPI JSON| FetchLatest["phone_harness.update.fetch_latest()"]
    UpdateAnnounce -->|Compares Versions| VersionCmp["phone_harness.update.is_newer()"]
    
    UserUpdate["phone-harness update"] -->|Invokes| CmdUpdate["phone_harness.update.cmd_update()"]
    CmdUpdate -->|Detects Context| InstallMode["phone_harness.update.install_mode()"]
    
    InstallMode -->|UV Environment| UvExec["Subprocess: uv tool upgrade"]
    InstallMode -->|Git Repository| GitExec["Subprocess: git pull --ff-only"]
    InstallMode -->|Standard Pip| PipMsg["Print manual pip upgrade command"]
    
    WorkspaceSetup["Agent Workspace Init"] -->|Copies defaults to| AgentPath["~/.phone-harness/agent-workspace"]
```
*Figure 1.1.1: Code entity execution paths for update and workspace management.*

Sources: `install.md:59-79`, `src/phone_harness/update.py:27-214`

---

## Platform Backend Architecture

The initialization sequence configures transport layers according to the chosen platform backend.

```mermaid
graph TD
    CLIInit["phone-harness CLI bootstrap"] -->|Reads Config| ConfigReader["phone_harness.config"]
    ConfigReader -->|Platform Selection| SelectPlatform{"Platform Type"}
    
    SelectPlatform -->|iOS Mirroring| IOSBackend["setup/ios.md: macOS CGEvent / Vision OCR"]
    SelectPlatform -->|Android adb| AndroidBackend["setup/android.md: adb transport & uiautomator"]
    SelectPlatform -->|Cloud Sessions| CloudBackend["setup/cloud.md: HTTPS control link & adb bridge"]
    
    IOSBackend -->|Requires| MacPermissions["System Settings: Accessibility & Screen Recording"]
    AndroidBackend -->|Requires| AdbServer["Platform-tools adb daemon connection"]
    CloudBackend -->|Requires| AuthToken["Account API Key & Session Provisioning"]
```
*Figure 1.1.2: Platform backend initialization and requirement routing.*

Sources: `install.md:14-23`, `setup/ios.md:5-18`, `setup/android.md:5-12`, `setup/cloud.md:5-15`

---

# Page: Configuration and Agent Workspace

# Configuration and Agent Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phone_harness/config.py](src/phone_harness/config.py)
- [src/phone_harness/ios.py](src/phone_harness/ios.py)
- [src/phone_harness/workspace.py](src/phone_harness/workspace.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_ios_session.py](tests/test_ios_session.py)
- [tests/test_workspace.py](tests/test_workspace.py)

</details>



## Purpose and Scope

This page covers the configuration management subsystem (`src/phone_harness/config.py`) [src/phone_harness/config.py:1-412]() and the agent workspace persistence mechanism (`src/phone_harness/workspace.py`) [src/phone_harness/workspace.py:1-221]() in `phone-harness`. It details how settings are resolved across multiple layers (explicit arguments, environment variables, configuration files, and defaults), how XDG-compliant directories and custom home paths are structured, how `.env` files are parsed, and how agent helper workspaces are initialized, seeded, and protected from being overwritten during package upgrades.

---

## Configuration Architecture and Precedence

The configuration system enforces a strict resolution rule for every setting: 
1. **Explicit argument** passed to the function or command.
2. **Environment variable** (either a direct match like `PHONE_HARNESS_ANDROID_POKE_EVERY` or via alias mapping in `_ENV_ALIASES`) [src/phone_harness/config.py:32-34,96-100]().
3. **Configuration file** (`config.json`) stored in the configuration directory [src/phone_harness/config.py:6-7,134]().
4. **Built-in default** defined in the `DEFAULTS` dictionary [src/phone_harness/config.py:32-34,76-94]().

Files read by `config.py` are versioned, parsed forgivingly (malformed files log a warning to `sys.stderr` and fall back to defaults rather than crashing), and written atomically using temporary files and `os.replace` to prevent partial writes [src/phone_harness/config.py:36-38,145-168](). Unknown keys survive round-trips without data loss [src/phone_harness/config.py:37]().

### Built-in Defaults (`DEFAULTS`)

The base platform, telemetry settings, and platform-specific operational constants are initialized via `DEFAULTS` [src/phone_harness/config.py:76-94]():

| Category | Setting Key | Default Value | Description |
| :--- | :--- | :--- | :--- |
| **Global** | `"platform"` | `"ios"` (if `sys.platform == "darwin"`) else `"android"` | Default target device platform |
| **Global** | `"telemetry"` | `True` | Whether to send anonymous usage telemetry |
| **Android** | `"android.adb"` | `"adb"` | ADB binary path or command name |
| **Android** | `"android.poke_every"` | `25` | Seconds between keep-awake pokes |
| **Android** | `"android.mirror"` | `True` | Open `scrcpy` during `android awake` if present |
| **Cloud** | `"cloud.minutes"` | `15` | Default lease duration for cloud phones (`cloud start`) |
| **Cloud** | `"cloud.max_minutes"`| `30` | Maximum requested lease duration |
| **Cloud** | `"cloud.watch"` | `True` | Open live browser view on start |
| **Cloud** | `"cloud.phone"` | `""` | Target catalog ID or label |
| **iOS** | `"ios.restore_clipboard"`| `False` | Restore previous clipboard contents after text paste |
| **iOS** | `"ios.paste_settle"` | `2.0` | Seconds to wait before restoring clipboard |

Sources: [src/phone_harness/config.py:32-34,76-100]()

---

## Environment Variables and `.env` Parsing

Environment variables override built-in defaults and config files. Additionally, `config.py` triggers `_load_env_files()` upon import, reading `KEY=value` pairs from both the repository root (`<repo>/.env`) and the resolved agent workspace (`<agent-workspace>/.env`) [src/phone_harness/config.py:52-74](). 

### Parsing Rules for `.env` Files
* Lines starting with `#` or lacking an `=` are ignored [src/phone_harness/config.py:68-69]().
* Surrounding single or double quotes around values are stripped [src/phone_harness/config.py:71]().
* Existing environment variables are **never** overridden by `.env` files (`os.environ.setdefault`) [src/phone_harness/config.py:54,71]().

### Legacy and Mapped Aliases
Certain legacy settings maintain backward compatibility via `_ENV_ALIASES` [src/phone_harness/config.py:96-100]():
* `"platform"` maps to `PHONE_HARNESS_PLATFORM` [src/phone_harness/config.py:98]()
* `"android.adb"` maps to `PHONE_HARNESS_ADB` [src/phone_harness/config.py:99]()

```mermaid
title "Configuration Resolution and Environment Flow"
graph TD
    A["CallerRequest"] --> B["ExplicitArgument"]
    B --> C{"IsPresent?"}
    C -- Yes --> Z["ResolvedValue"]
    C -- No --> D["EnvironmentVariable / _ENV_ALIASES"]
    D --> E{"IsPresent?"}
    E -- Yes --> Z
    E -- No --> F["config.json / _read()"]
    F --> G{"KeyExists?"}
    G -- Yes --> Z
    G -- No --> H["DEFAULTS Dictionary"]
    H --> Z
    
    subD["Environment Initialization"]
    subD --> I["RepositoryRoot .env"]
    subD --> J["AgentWorkspace .env"]
    I --> D
    J --> D
```
Sources: [src/phone_harness/config.py:32-74,76-100]()

---

## Directory Layout and XDG Compliance

`phone-harness` separates user intents (hand-editable configuration), machine-managed state (session records, PIDs), and cache data (update checks) [src/phone_harness/config.py:1-20](). It respects standard XDG environment variables (`XDG_CONFIG_HOME`, `XDG_STATE_HOME`, `XDG_CACHE_HOME`) unless `PHONE_HARNESS_HOME` is specified [src/phone_harness/config.py:21-22,105-141]().

### Path Mapping Function Reference

* `config_dir()`: Returns `Path(PHONE_HARNESS_HOME)/config` if `PHONE_HARNESS_HOME` is set; otherwise `XDG_CONFIG_HOME` or `~/.config/phone-harness` [src/phone_harness/config.py:105-110]().
* `state_dir()`: Returns `Path(PHONE_HARNESS_HOME)/state` if `PHONE_HARNESS_HOME` is set; otherwise `XDG_STATE_HOME` or `~/.local/state/phone-harness` [src/phone_harness/state_dir:113-118]().
* `cache_dir()`: Returns `Path(PHONE_HARNESS_HOME)/cache` if `PHONE_HARNESS_HOME` is set; otherwise `XDG_CACHE_HOME` or `~/.cache/phone-harness` [src/phone_harness/cache_dir:121-126]().
* `run_dir()`: Returns `state_dir() / "run"` (used for runtime PIDs such as `awake.pid`) [src/phone_harness/config.py:16,129-130]().
* `paths()`: Aggregates all persistent file targets into a dictionary (`config`, `auth`, `devices`, `cloud`, `telemetry`, `update`, `run`) [src/phone_harness/config.py:133-140]().

Sources: [src/phone_harness/config.py:1-23,105-141]()

---

## Agent Workspace Persistence

The agent workspace (`src/phone_harness/workspace.py`) [src/phone_harness/workspace.py:1-221]() houses user-editable helper scripts (such as `agent_helpers.py`) that external agents can customize [src/phone_harness/workspace.py:1-6](). 

### Workspace Resolution Order (`resolved_agent_workspace`)
1. `PH_AGENT_WORKSPACE` environment variable (if explicitly set) [src/phone_harness/workspace.py:66-72]().
2. `<repo>/agent-workspace` if running inside a Git checkout containing `.git` and an `agent-workspace/` folder [src/phone_harness/workspace.py:43-46,73-75]().
3. Per-user directory: `~/.phone-harness/agent-workspace`, unless `~/.phone-harness` is a Git checkout itself, in which case it falls back to `$XDG_DATA_HOME/phone-harness/agent-workspace` (or `~/.local/share/phone-harness/agent-workspace`) [src/phone_harness/workspace.py:48-60,76]().

Keeping user workspaces outside of pip/uv installation prefixes ensures that library upgrades never overwrite agent customizations [src/phone_harness/workspace.py:17-18,36-38]().

### Seeding and Initialization Logic

* `ensure_agent_workspace(dest)`: Creates the destination directory from packaged wheel defaults if it does not exist. If the directory already exists (even if partially populated or customized), it is returned untouched [src/phone_harness/workspace.py:172-198]().
* `seed_missing_files(dest)`: Ensures the workspace exists and backfills any individual default files that are missing without modifying existing user files [src/phone_harness/workspace.py:150-170]().
* Skipped files during synchronization include `.env`, `.DS_Store`, `__pycache__`, and compiled bytecode (`.pyc`, `.pyo`) [src/phone_harness/workspace.py:30,98-100]().

```mermaid
title "Agent Workspace Resolution and Seeding Pipeline"
graph TD
    A["Agent Workspace Request"] --> B{"PH_AGENT_WORKSPACE set?"}
    B -- Yes --> C["Return Path(PH_AGENT_WORKSPACE)"]
    B -- No --> D{"Running in Git Checkout?"}
    D -- Yes --> E["Return <repo>/agent-workspace"]
    D -- No --> F{"~/.phone-harness is Git worktree?"}
    F -- Yes --> G["Return XDG_DATA_HOME/phone-harness/agent-workspace"]
    F -- No --> H["Return ~/.phone-harness/agent-workspace"]
    
    C --> I["ensure_agent_workspace()"]
    E --> I
    G --> I
    H --> I
    
    I --> J{"Destination Exists?"}
    J -- Yes --> K["Return Untouched Workspace"]
    J -- No --> L["Create via packaged_defaults() & _copy_into()"]
```
Sources: [src/phone_harness/workspace.py:1-198]()

---

# Page: CLI and Script Runner

# CLI and Script Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phone_harness/run.py](src/phone_harness/run.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



## Purpose and Scope
This page provides an overview of the `phone-harness` command surface and the Python script execution pipeline. The CLI serves as both an interactive control surface for managing devices (Android, iOS mirroring, and cloud sessions) and a secure script runner that executes agent-provided Python snippets with pre-imported device automation helpers. 

For deep technical details, see the respective child pages:
- [Command Dispatch and Script Execution](#2.1)
- [Diagnostics, Skill Output and Updates](#2.2)
- [Telemetry](#2.3)

---

## 2.1 Command Dispatch and Script Execution

The entry point for the command-line interface is defined in `src/phone_harness/run.py`, where `main()` parses arguments, handles subcommand routing, and manages session pinning via `--session SID` or the `PHONE_HARNESS_SESSION` environment variable [src/phone_harness/run.py:30-32, src/phone_harness/run.py:197-212]. When executed without a subcommand, the CLI reads Python code from `stdin`, executing the snippet with device helpers automatically loaded into the global namespace.

Scripts can embed metadata comments at the top (such as `# task:` or `# step:`), which are parsed by `_intents()` to extract task intents for telemetry and auditing [src/phone_harness/run.py:164-180]. Furthermore, individual helper functions are wrapped by `_traced()` to record execution duration, arguments, and failure states up to `_MAX_TRACED_STEPS` [src/phone_harness/run.py:78-109].

```mermaid
graph TD
    A["CLIInvocation"] --> B["run.main()"]
    B --> C{"Command Type"}
    C -->|"--session SID"| D["Pin Cloud Session"]
    C -->| "Subcommand" | E["Route to android/cloud/config"]
    C -->| "Stdin Pipe" | F["Execute Python Script"]
    F --> G["_intents() Parse Task Comments"]
    F --> H["_traced() Helper Execution"]
```
*Diagram 1: Command dispatch and script execution pipeline from CLI invocation to traced helper execution.*

For complete implementation details on subcommand routing, stdin execution, sandboxing, and helper tracing, see [Command Dispatch and Script Execution](#2.1).

Sources: `src/phone_harness/run.py:14-180`, `src/phone_harness/run.py:197-212`, `tests/test_cli.py:22-35`

---

## 2.2 Diagnostics, Skill Output and Updates

The CLI exposes administrative utilities including doctor checks (`--doctor` or `doctor` subcommand) to diagnose connected device states, skill documentation output via `skill` [src/phone_harness/run.py:22-24], and self-upgrade mechanisms via `update` [src/phone_harness/run.py:28]. The skill text is dynamically located via `_skill_text()`, pulling from package resources or the repository root [src/phone_harness/run.py:64-76]. Additionally, daily notification checks (`maybe_notify()`) run non-blockingly on terminal invocations to prompt users for updates [src/phone_harness/run.py:201-206].

```mermaid
graph TD
    A["AdminCommand"] --> B["run.main()"]
    B --> C["admin.py:doctor()"]
    B --> D["run._skill_text()"]
    B --> E["update.py:maybe_notify()"]
    D --> F["SKILL.md Package Resource"]
```
*Diagram 2: Administrative command routing for diagnostics, skill definitions, and updates.*

For details on the doctor check ladder, skill output rendering, and update procedures, see [Diagnostics, Skill Output and Updates](#2.2).

Sources: `src/phone_harness/run.py:22-28`, `src/phone_harness/run.py:64-76`, `src/phone_harness/run.py:201-206`, `tests/test_cli.py:42-115`

---

## 2.3 Telemetry

To help maintainers understand usage patterns without compromising user privacy, the CLI captures lightweight telemetry events via `telemetry.py`. Command-line arguments are sanitized through `_telemetry_argv()` (which strips sensitive flags like `--session` and masks Android pairing codes) [src/phone_harness/run.py:130-143], and command classifications are derived via `_telemetry_command()` [src/phone_harness/run.py:145-158]. Telemetry can be fully disabled via environment variables such as `PHONE_HARNESS_TELEMETRY=0` [tests/test_cli.py:25].

For details on event capture, opt-out controls, PostHog payload structuring, and network tests, see [Telemetry](#2.3).

Sources: `src/phone_harness/run.py:11-13`, `src/phone_harness/run.py:130-158`, `tests/test_cli.py:22-35`

---

# Page: Command Dispatch and Script Execution

# Command Dispatch and Script Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phone_harness/run.py](src/phone_harness/run.py)
- [src/phone_harness/term.py](src/phone_harness/term.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



## Purpose and Scope
This page details the command-line interface (CLI) entry point and script execution pipeline of `phone-harness`. It covers subcommand routing via `main()` in `src/phone_harness/run.py`, stdin script execution and namespace sandboxing for external agent clients, intent parsing from script headers, and runtime helper tracing (`_traced()`) used for telemetry and step monitoring.

---

## Subcommand Routing and CLI Architecture

The CLI entry point is defined by `main()` in `src/phone_harness/run.py`. When invoked, it inspects `sys.argv`, manages global session state via `--session SID` or the `PHONE_HARNESS_SESSION` environment variable, and checks for updates through `src/phone_harness/update.py` [src/phone_harness/run.py:197-212]().

Subcommands (`android`, `cloud`, `config`, `doctor`, `skill`, `update`) are parsed and dispatched after filtering out global flags like `--session` [src/phone_harness/run.py:130-158](). Terminal styling and color formatting are handled by `src/phone_harness/term.py`, which implements an `argparse.ArgumentParser` subclass (`Parser`) that catches errors, prints usage to `stderr`, and colors output conditionally based on terminal capabilities and `NO_COLOR` settings [src/phone_harness/term.py:54-65]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["CLI User Command"] --> B["phone-harness Execution"]
    end

    subgraph Code Entity Space
        B --> C["main() in src/phone_harness/run.py:197-212"]
        C --> D["_telemetry_argv() in src/phone_harness/run.py:130-142"]
        C --> E["_telemetry_command() in src/phone_harness/run.py:145-158"]
        C --> F{"Subcommand or Script?"}
        F -->|Subcommand| G["Subcommand Dispatch (cloud/android/config/etc)"]
        F -->|Stdin Script| H["Script Execution Engine"]
        G --> I["Parser in src/phone_harness/term.py:54-65"]
    end

    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: CLI Dispatch and Routing Architecture.*

Sources: `src/phone_harness/run.py:130-212](), `[src/phone_harness/term.py:54-65]().

---

## Stdin Script Execution and Environment Sandboxing

When no recognized subcommand is provided, `phone-harness` reads a Python script from standard input (`stdin`) [src/phone_harness/run.py:145-148](). The script runner prepares a sandboxed execution context where helper functions (e.g., screen reading, input injection, and device control) are pre-imported and available directly to the script [src/phone_harness/run.py:1]().

Standard output streams are wrapped using `_StreamTail` to capture output while passing writes through, preserving up to 20,000 characters of execution tail (`_MAX_OUTPUT_LENGTH`) [src/phone_harness/run.py:112-128](). UTF-8 encoding normalization is enforced across Windows and POSIX environments via `_write_utf8()` [src/phone_harness/run.py:35-62]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Agent Stdin Script Stream"] --> B["Stdin Reader"]
    end

    subgraph Code Entity Space
        B --> C["_StreamTail in src/phone_harness/run.py:112-128"]
        C --> D["_write_utf8() in src/phone_harness/run.py:35-62"]
        D --> E["Pre-imported Helpers Namespace"]
        E --> F["Script Execution Runtime"]
        F --> G["_exit_code() in src/phone_harness/run.py:189-195"]
    end

    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Script Execution, Sandboxing, and Output Flow.*

Sources: `[src/phone_harness/run.py:1-128](), `[src/phone_harness/run.py:189-195]().

---

## Intent Extraction and Helper Tracing

### Intent Parsing
Before executing a script, `phone-harness` scans the leading lines (up to 20 lines) for structured comment metadata using `_intents()` [src/phone_harness/run.py:164-179](). It extracts task definitions and step intents specified via `# task:` and `# step:` comment patterns, binding them to telemetry and step logging payloads [src/phone_harness/run.py:160-162]().

### Helper Tracing (`_traced`)
All device interaction helpers are wrapped with the `_traced()` decorator [src/phone_harness/run.py:91-110](). This decorator:
1. Increments `_helper_call_count` [src/phone_harness/run.py:94-95]().
2. Serializes step arguments via `_step_args()` up to `_MAX_STEP_ARGS_LENGTH` (300 characters) [src/phone_harness/run.py:86-88]().
3. Appends structured records to `_helper_trace` up to `_MAX_TRACED_STEPS` (500 steps) [src/phone_harness/run.py:96-98]().
4. Measures wall-clock execution duration using `time.monotonic()` [src/phone_harness/run.py:99]().
5. Captures and records execution exceptions (`error`) before re-raising them [src/phone_harness/run.py:102-104]().

Sources: `[src/phone_harness/run.py:78-110](), `[src/phone_harness/run.py:160-179]().

---

# Page: Diagnostics, Skill Output and Updates

# Diagnostics, Skill Output and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [pyproject.toml](pyproject.toml)
- [src/phone_harness/admin.py](src/phone_harness/admin.py)
- [src/phone_harness/update.py](src/phone_harness/update.py)
- [tests/support/sitecustomize.py](tests/support/sitecustomize.py)
- [tests/test_skill.py](tests/test_skill.py)
- [tests/test_update.py](tests/test_update.py)
- [uv.lock](uv.lock)

</details>



This page details the implementation of system diagnostics (`admin.py`), agent skill documentation generation (`run.py` and `tests/test_skill.py`), and the daily update notification and self-upgrade pipeline (`update.py`).

---

## 1. The Diagnostic Ladder (`admin.py`)

The diagnostic utility, invoked via `phone-harness --doctor` [src/phone_harness/admin.py:1-2](), systematically validates platform prerequisites, process permissions, framework availability, and live device states. 

### Implementation Architecture

The core driver is `run_doctor(platform=None)` [src/phone_harness/admin.py:23](), which inspects configuration settings [src/phone_harness/admin.py:24-25](), clears past failure state [src/phone_harness/admin.py:28](), and dispatches to either `_doctor_ios()` [src/phone_harness/admin.py:69]() or `_doctor_android()` [src/phone_harness/admin.py:138]().

Checks are executed through the helper function `_check(label, ok, hint="", fatal=True)` [src/phone_harness/admin.py:11-17](), which records failing assertions in the module-level `_failures` list [src/phone_harness/admin.py:20](). If any fatal check fails, the exit code is non-zero, and `CLOUD_HINT` is displayed [src/phone_harness/admin.py:35-46]().

```mermaid
graph TD
  CLI[""phone-harness --doctor""] --> runDoctor[""admin.run_doctor()""]
  runDoctor --> checkPlatform{""platform config""}
  checkPlatform -->|ios| iosDoc[""admin._doctor_ios()""]
  checkPlatform -->|android| androidDoc[""admin._doctor_android()""]
  iosDoc --> checkQuartz[""PyObjC frameworks import""]
  iosDoc --> checkAX[""AXIsProcessTrusted()""]
  iosDoc --> checkScreen[""CGPreflightScreenCaptureAccess()""]
  iosDoc --> checkMirror[""mirror.find_window()""]
  androidDoc --> checkAdb[""shutil.which(adb)""]
  androidDoc --> checkPhone[""android.Android().send('session.state')""]
```
*Sources: [src/phone_harness/admin.py:11-38](), [src/phone_harness/admin.py:69-102](), [src/phone_harness/admin.py:138-161]()*

### Platform-Specific Diagnostic Flow

#### iOS Mirroring Ladder (`_doctor_ios`)
1. **Framework Validation**: Attempts to import `Quartz`, `Vision`, and `AppKit` [src/phone_harness/admin.py:69-72]().
2. **Host App Discovery**: Uses `_host_app()` [src/phone_harness/admin.py:48-64]() to trace parent processes via `ps` to identify the terminal or agent application requiring permissions [src/phone_harness/admin.py:51-64]().
3. **Permissions**: Verifies macOS accessibility permissions (`AXIsProcessTrusted`) [src/phone_harness/admin.py:79-82]() and screen capture preflight (`CGPreflightScreenCaptureAccess`) [src/phone_harness/admin.py:84-88]().
4. **Mirroring App & Window**: Confirms `iPhone Mirroring` installation path and window availability [src/phone_harness/admin.py:90-100]().
5. **Capture & OCR Test**: Performs a temporary window screen capture and runs `ocr.recognize()` [src/phone_harness/admin.py:104-119]().
6. **Session State**: Queries the device session state via `ios.IPhone().send("session.state")` [src/phone_harness/admin.py:124-126]().

#### Android adb Ladder (`_doctor_android`)
1. **adb Binary**: Locates the `adb` executable using `shutil.which()` [src/phone_harness/admin.py:140-144](). Optional `scrcpy` presence is checked [src/phone_harness/admin.py:146-147]().
2. **Device Reachability**: Initializes `android.Android()` and sends `"session.state"` [src/phone_harness/admin.py:149-151]().
3. **State Interpretation**: Evaluates states (`ready`, `locked`, `unauthorized`, `no-device`, `offline`) and outputs targeted configuration hints [src/phone_harness/admin.py:152-164]().

Sources: [src/phone_harness/admin.py:11-168]()

---

## 2. Skill Command and Agent Documentation (`run.py` & `tests/test_skill.py`)

The `phone-harness skill` command prints agent documentation and guidelines bundled inside the installation (derived from `SKILL.md` and `agent_helpers.py`) [pyproject.toml:48-50]().

### Robust Output Handling

To prevent encoding crashes on Windows platforms with `cp1252` standard output, output handlers fallback to low-level byte buffers when text streams refuse re-configuration [tests/test_skill.py:37-60]().

```mermaid
graph TD
  CLI[""phone-harness skill""] --> skillText[""_skill_text()""]
  skillText --> loadMarkdown[""Read bundled SKILL.md""]
  skillText --> writeOutput[""_write_utf8()""]
  writeOutput --> checkEncoding{""Stream supports UTF-8?"}
  checkEncoding -->|Yes| directWrite[""sys.stdout.write()""]
  checkEncoding -->|No / Error| bufferFallback[""sys.stdout.buffer.write()""]
```
*Sources: [tests/test_skill.py:24-60]()*

Sources: [pyproject.toml:48-50](), [tests/test_skill.py:1-89]()

---

## 3. Self-Upgrade and Update Checks (`update.py`)

The `update.py` module manages daily update checks against PyPI, local cache storage under the user workspace, installation mode detection, and self-upgrade subprocess execution.

### Update Pipeline Data Flow

```mermaid
graph TD
  CLIEntry[""phone-harness CLI Entrypoint""] --> maybeNotify[""update.maybe_notify()""]
  maybeNotify --> checkSuppressed[""update.suppressed()""]
  checkSuppressed --> checkTest[""update.under_test()""]
  checkSuppressed --> checkEnv[""PHONE_HARNESS_NO_UPDATE_CHECK""]
  checkSuppressed --> checkTty[""sys.stderr.isatty()""]
  
  checkSuppressed -->|Not Suppressed| announce[""update.announce()""]
  announce --> loadCache[""update._load() from config paths""]
  loadCache --> checkInterval{""Now - checked_at >= 24h?"}
  
  checkInterval -->|Yes| fetchLatest[""update.fetch_latest() (PyPI JSON)""]
  fetchLatest --> storeCache[""update._store()""]
  
  loadCache -->|No / Updated| compare[""update.is_newer(latest, current)""]
  compare -->|Newer Available| printNotice[""Print stderr upgrade hint""]

  UserUpgrade[""phone-harness update""] --> cmdUpdate[""update.cmd_update()""]
  cmdUpdate --> installMode[""update.install_mode()""]
  
  installMode -->|uv| uvExec[""subprocess.call(['uv', 'tool', 'upgrade', 'phone-harness'])""]
  installMode -->|git| gitExec[""subprocess.call(['git', '-C', root, 'pull', '--ff-only'])""]
  installMode -->|pip| pipPrint[""Print manual pip upgrade command""]
```
*Sources: [src/phone_harness/update.py:57-115](), [src/phone_harness/update.py:138-163](), [src/phone_harness/update.py:182-209]*

### Key Functions and Classes

| Function / Component | File Path & Line Range | Role |
| :--- | :--- | :--- |
| `installed_version()` | [src/phone_harness/update.py:27-32]() | Retrieves the currently installed package version via `importlib.metadata`. |
| `is_newer(latest, current)` | [src/phone_harness/update.py:48-54]() | Parses version strings into numeric tuples and evaluates precedence. |
| `fetch_latest(...)` | [src/phone_harness/update.py:71-83]() | Queries PyPI JSON API with strict timeouts (`FETCH_TIMEOUT = 2`). |
| `announce(...)` | [src/phone_harness/update.py:92-115]() | Manages the 24-hour cache interval and prints non-fatal notices to `stderr`. |
| `suppressed()` & `under_test()` | [src/phone_harness/update.py:117-153]() | Suppresses checks during automated test runs (`pytest`, `unittest`) or non-TTY environments. |
| `install_mode()` | [src/phone_harness/update.py:182-189]() | Determines installation origin (`uv`, `git`, or `pip`). |
| `cmd_update(args)` | [src/phone_harness/update.py:199-209]() | Executes self-upgrade routines according to detected `install_mode()`. |

Sources: [src/phone_harness/update.py:1-213](), [tests/test_update.py:1-163]()

---

# Page: Telemetry

# Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phone_harness/telemetry.py](src/phone_harness/telemetry.py)
- [tests/test_telemetry.py](tests/test_telemetry.py)
- [tests/test_telemetry_network.py](tests/test_telemetry_network.py)

</details>



## Purpose and Scope
This page details the implementation of the telemetry subsystem in `phone-harness`, residing in `src/phone_harness/telemetry.py`. The telemetry module provides best-effort, opt-out event tracking via PostHog, capturing CLI invocations while ensuring the CLI process never blocks on network I/O. It handles user identification across sessions, injects tracking headers into cloud requests, and enforces strict opt-out criteria, including special defaults when running under coding agent environments like Hermes.

Sources: [`src/phone_harness/telemetry.py:1-20`]()

---

## Event Capture Architecture and Implementation

Telemetry captures one `cli_event` per CLI invocation `[src/phone_harness/telemetry.py:3]`. To prevent network latency from impacting local operations or agent loops, telemetry data is transmitted asynchronously through a detached helper subprocess `[src/phone_harness/telemetry.py:3-4]`.

### Detached Dispatch Pipeline

The function `_send_detached(payload: dict)` serializes the job payload (PostHog API key, endpoint URL, timeout, and event payload) and spawns an independent background Python interpreter via `subprocess.Popen` with `start_new_session=True` `[src/phone_harness/telemetry.py:132-150]`. 

```mermaid
graph TD
    subgraph "CLI Process"
        A["capture_cli_event()"] --> B["is_enabled()"]
        B -- "True" --> C["_send_detached(payload)"]
        C --> D["subprocess.Popen([sys.executable, -c, _DETACHED_SENDER_SOURCE])"]
        D --> E["Stdin Pipe Write"]
    end
    
    subgraph "Detached Helper Process"
        E --> F["urllib.request.urlopen(request)"]
        F --> G["PostHog Endpoint (/i/v0/e/)"]
    end

    style A fill:none,stroke:none
    style G fill:none,stroke:none
```
*Figure 1: Detached telemetry dispatch architecture.*

Sources: [`src/phone_harness/telemetry.py:116-150]()

---

## Opt-Out Controls and Environment Rules

Telemetry can be disabled or configured through environment variables, configuration files, or specific agent contexts `[src/phone_harness/telemetry.py:15-20]`.

### Evaluation Logic

The function `is_enabled()` determines whether telemetry is active for the current execution context by checking the following rules in order:
1. **Global Do Not Track**: `_do_not_track()` checks if the `DO_NOT_TRACK` environment variable is set to a truthy value (`1`, `true`, `yes`, `on`) `[src/phone_harness/telemetry.py:75-76, 88-89]`.
2. **Configuration Setting**: `_config.lookup("telemetry")` checks the local state configuration file `[src/phone_harness/telemetry.py:90]`.
3. **Agent Defaults (Hermes)**: If the configuration source is set to `default`, telemetry is disabled if running under Hermes (`_under_hermes()`) or if the config file is unreadable `[src/phone_harness/telemetry.py:91-93]`. Under Hermes, telemetry is strictly opt-in `[src/phone_harness/telemetry.py:16-18]`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["is_enabled()"] --> B["_do_not_track()"]
        B -- "True" --> C["Return False"]
        B -- "False" --> D["_config.lookup('telemetry')"]
        D --> E{"Source == 'default'?"}
        E -- "Yes" --> F{"_under_hermes() or _config.config_unreadable()?"}
        F -- "Yes" --> C
        F -- "No" --> G["Return True"]
        E -- "No" --> H["Return bool(value)"]
    end

    style A fill:none,stroke:none
    style C fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
```
*Figure 2: Evaluation flow for `is_enabled()`.*

Sources: [`src/phone_harness/telemetry.py:75-94]()

### Agent Detection Markers

`_detect_agent_client()` scans environment variables against `_AGENT_ENV_MARKERS` to identify which coding agent is orchestrating the process (e.g., `amp`, `claude-code`, `codex`, `gemini-cli`, `copilot-cli`, `openclaw`, `hermes`, `cursor`, `opencode`) `[src/phone_harness/telemetry.py:48-72]`.

Sources: [`src/phone_harness/telemetry.py:48-84]()

---

## PostHog Payloads, Identity, and Cloud Headers

### Base Properties and Event Payload
Every event generated by `_base_properties()` includes `phone_harness_version`, `python_version`, `os`, `os_version`, and `machine` `[src/phone_harness/telemetry.py:152-160]`. Tasks are truncated to `MAX_TASK_LENGTH` (20,000 characters) to avoid oversized payloads `[src/phone_harness/telemetry.py:36, 106-111]`.

### User Linking (`link_user`)
When a user authenticates via Phone Harness Cloud (`GET /me`), `link_user(uid)` associates the machine's anonymous install ID with the user's account UID `[src/phone_harness/telemetry.py:162-189]`. It sends a PostHog `$identify` event merging `$anon_distinct_id` (the installation ID) with the user ID `[src/phone_harness/telemetry.py:173-186]`.

### Cloud Request Headers
When communicating with Phone Harness Cloud, `cloud_headers()` injects headers containing the CLI version (`X-Phone-Harness-Version`) and the active agent client (`X-Agent-Client`), provided telemetry is enabled `[src/phone_harness/telemetry.py:102-113]`.

Sources: [`src/phone_harness/telemetry.py:102-189]()

---

## Network Testing and Verification

Network behavior for telemetry opt-outs is verified in `tests/test_telemetry_network.py` using `network_watch` subprocess wrappers and a mock server (`FakePostHog`) `[tests/test_telemetry_network.py:1-87]`. 

The test suite ensures that when telemetry is opted out via environment variables (`PHONE_HARNESS_TELEMETRY=0`, `DO_NOT_TRACK=1`, etc.), zero network requests leave the local process tree, no install ID is minted on disk, and no background sender is spawned `[tests/test_telemetry_network.py:136-144]`.

Sources: [`tests/test_telemetry_network.py:1-170]()

---

# Page: Device Automation API

# Device Automation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [src/phone_harness/helpers.py](src/phone_harness/helpers.py)

</details>



The Device Automation API provides a unified helper interface that AI agents and scripts call to interact with any target device, abstracting away the underlying platform differences [SKILL.md:10-20](). Whether the target is a personal iPhone running inside macOS iPhone Mirroring, an Android phone connected over ADB, or a cloud-hosted virtual device, the same high-level helper functions govern observation, input, gestures, waits, and file operations [SKILL.md:3-30]().

At the core of this architecture is a flat helper module that wraps a transport abstraction layer [src/phone_harness/helpers.py:1-20](). Rather than forcing agents to handle platform-specific protocols or coordinate conversions, `phone-harness` exposes consistent Python functions that dispatch primitive operations (`ops`) to the active backend [src/phone_harness/helpers.py:39-46]().

Title: Natural Language Space to Code Entity Space for Device Control
```mermaid
graph TD
    NLSpace["NaturalLanguage: 'Tap Settings'"] --> HelperLayer["src/phone_harness/helpers.py: tap_text()"]
    HelperLayer --> TransportLayer["src/phone_harness/transport.py: send()"]
    TransportLayer --> BackendLayer["src/phone_harness/mirror.py & android.py"]
```
Sources: [SKILL.md:3-45](), [src/phone_harness/helpers.py:39-46]()

## Architectural Overview and Transport Abstraction

The automation API decouples agent-facing helpers from device backends via `transport.connect()`, which instantiates the appropriate platform driver based on environment variables, CLI flags, or connected hardware [SKILL.md:92-96](), [src/phone_harness/helpers.py:35-36](). The backend contract defines a standard set of capabilities (`ops`) such as screen capture, text recognition, tapping, swiping, and shell command execution [SKILL.md:39-71](). If a particular device cannot support an operation, the transport raises an `Unsupported` exception, allowing agents to gracefully handle missing capabilities [src/phone_harness/helpers.py:25-44]().

Title: Transport and Backend Abstraction Architecture
```mermaid
graph TD
    API["src/phone_harness/helpers.py"] --> Connect["src/phone_harness/transport.py: connect()"]
    Connect --> AndroidBackend["src/phone_harness/android.py"]
    Connect --> MirrorBackend["src/phone_harness/mirror.py"]
    Connect --> CloudBackend["src/phone_harness/remote.py"]
    AndroidBackend --> ADB["adb"]
    MirrorBackend --> CG["CGEvents/Vision"]
    CloudBackend --> HTTPS["HTTPS /ops"]
```
Sources: [src/phone_harness/helpers.py:35-36](), [src/phone_harness/transport.py:1-50]()

## Child Pages

For detailed technical specifications and reference documentation, refer to the following child pages:

- **3.1 [helpers.py Reference](#3.1)** — Detailed catalog of helper functions covering observation, input, gestures, waits, and scroll collectors [SKILL.md:37-71]().
- **3.2 [Transport Layer and Backend Contract](#3.2)** — Technical design of `transport.connect()`, operation dispatch mechanics, the `Unsupported` capability model, and backend contract tests [src/phone_harness/helpers.py:24-56]().
- **3.3 [Screen Reading: OCR and Accessibility Trees](#3.3)** — Implementation of `ocr.py`, Vision OCR pipelines, accessibility tree parsing vs. pixel sources, confidence scoring, and coordinate mapping [SKILL.md:40]().
- **3.4 [File Transfer](#3.4)** — File push and pull flows across diverse backends managed by `transfer.py` and its corresponding test suite [SKILL.md:50]().

Sources: [SKILL.md:37-71](), [src/phone_harness/helpers.py:1-56]()

---

# Page: helpers.py Reference

# helpers.py Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [src/phone_harness/helpers.py](src/phone_harness/helpers.py)

</details>



## Purpose and Scope

The `src/phone_harness/helpers.py` module provides a flat, unified Python API for driving mobile devices across all supported backends (personal iPhone via macOS iPhone Mirroring, local Android via `adb`, cloud Android, and cloud iOS over HTTPS) [src/phone_harness/helpers.py:1-20](), [SKILL.md:10-14](). 

Rather than exposing disparate platform-specific SDKs, `helpers.py` abstracts device operations into a standard command vocabulary. Every helper functions as a thin wrapper around a central transport dispatch function (`send()`), allowing agent scripts to interact with screens, inspect accessibility trees or OCR data, execute gestures, and manage session states through a uniform interface [src/phone_harness/helpers.py:11-20]().

Sources: `src/phone_harness/helpers.py:1-20`, `SKILL.md:10-14`

---

## Core Transport Dispatch and Initialization

The module initializes a default device connection upon import via `transport.connect()` [src/phone_harness/helpers.py:35-36](). Scripts requiring multiple concurrent devices can invoke `connect()` directly to instantiate separate backend handles [src/phone_harness/helpers.py:32-36]().

```mermaid
graph TD
    subgraph "Agent Script Space"
        A["helpers.tap(x, y)"]
        B["helpers.screen()"]
    end
    subgraph "Code Entity Space"
        C["src/phone_harness/helpers.py: send(op, **kw)"]
        D["src/phone_harness/transport.py: Backend.send()"]
    end
    A --> C
    B --> C
    C --> D
```
*Figure 1: Helper dispatch data flow bridging agent invocations to transport backends.*

Sources: `src/phone_harness/helpers.py:32-56`

---

## Session and State Management

Device availability, connection health, and coordinate mapping are managed through session-level helpers.

- `connection_state()`: Queries backend-defined state strings (e.g., `'ready'`, `'blocked'`, `'no-window'`, `'not-running'`) via `send("session.state")` [src/phone_harness/helpers.py:60-72]().
- `connection_detail()`: Retrieves descriptive error context when the device is not ready (such as adb device lists or mirroring window button titles) without triggering a screenshot capture [src/phone_harness/helpers.py:75-82]().
- `ensure_device()` (aliased as `ensure_mirroring`): Validates device readiness, launches mirroring or sessions if dormant, and attempts to clear transient blocking interstitials [src/phone_harness/helpers.py:85-96]().
- `find_window()`: Returns screen bounds as `{"x": x, "y": y, "w": w, "h": h, "id": id}` via `send("screen.bounds")` [src/phone_harness/helpers.py:103-105]().
- `screen_info()`: Returns a dictionary containing `window`, `frontmost` focus boolean, and raw image dimensions `img_px` [src/phone_harness/helpers.py:108-117]().
- `screenshot(path=None)`: Captures the screen to a PNG file, prints the file path to standard output (for CLI/agent consumption), and returns the path [src/phone_harness/helpers.py:120-130]().
- `image_point(x, y, image_size=None)` and `tap_image_point(x, y, image_size=None)`: Translate screenshot pixel coordinates into global screen points using current window geometry [src/phone_harness/helpers.py:133-157]().
- `focus_probe()` and `interruption(before, after)`: Capture focus snapshots (`send("focus.probe")`) and compute whether an unexpected window raised or stole focus (`send("focus.diff")`) [src/phone_harness/helpers.py:162-174]().

Sources: `src/phone_harness/helpers.py:60-174`

---

## Observation and Screen Reading

Screen parsing helpers allow agents to inspect text elements and UI hierarchies across disparate device backends.

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Read screen text"]
        N2["Inspect UI accessibility tree"]
    end
    subgraph "Code Entity Space"
        H1["src/phone_harness/helpers.py: screen(min_confidence)"]
        H2["src/phone_harness/helpers.py: ui()"]
        O1["src/phone_harness/ocr.py: Vision OCR pipeline"]
        T1["Android uiautomator / iOS accessibility tree"]
    end
    N1 --> H1
    H1 --> O1
    N2 --> H2
    H2 --> T1
```
*Figure 2: Bridging natural language screen reading goals to backend OCR and accessibility tree code entities.*

- `screen(min_confidence=0.3)`: Returns all visible text elements as a list of bounding boxes: `[{text, confidence, source, x, y, w, h}]`. The `source` field indicates whether strings were inferred via vision OCR (`"pixels"`) or reported directly by the operating system (`"tree"`) [SKILL.md:40](), [src/phone_harness/helpers.py:179-185]().
- `ui()`: Returns the full accessibility tree where supported by the device backend [SKILL.md:62]().
- `current_app()`: Returns the application identifier of the current foreground process [SKILL.md:64]().
- `list_apps(include_system=False)`: Returns a list of installed application identifiers [SKILL.md:65]().

Sources: `SKILL.md:40, 62-65`, `src/phone_harness/helpers.py:179-185`

---

## Input, Gestures, and Navigation

Interaction helpers execute pointing, typing, and system navigation commands.

- `tap(x, y)`: Taps absolute screen coordinates `(x, y)` [SKILL.md:44]().
- `tap_text(query, index=0, exact=False)`: Finds text matching `query` via `screen()` and taps the center of the bounding box [SKILL.md:43]().
- `tap_ui(query, index=0, exact=False, clickable_only=False)`: Interacts with elements in the accessibility tree [SKILL.md:63]().
- `long_press(x, y, duration=0.8)`: Presses and holds a screen coordinate for a specified duration [SKILL.md:45]().
- `type_text(text, delay=0.03, keystrokes=False)`: Types text into the currently focused input field [SKILL.md:46]().
- `press(combo)`: Dispatches key combination events (e.g., `press("enter")`) [SKILL.md:47]().
- `swipe(direction, distance=0.4, at=None)` / `scroll(direction="down", amount=0.3, at=None)`: Execute directional flicks or scrolling gestures [SKILL.md:51-52]().
- `open_app(name)` / `open_url(url)` / `push_file(path)`: Launch applications, open HTTPS links in the browser, or push files to the device [SKILL.md:48-50]().
- `home()`, `back()`, `app_switcher()`: Trigger system-level navigation intents [SKILL.md:56-58]().

Sources: `SKILL.md:39-71`

---

## Wait and Scroll Collector Helpers

High-level iteration and synchronization helpers manage dynamic UI loading and polling states.

- `wait_stable(timeout=6.0, interval=0.5, settle=2)`: Blocks until screen captures stop changing [SKILL.md:59]().
- `wait_for_text(query, timeout=10.0, exact=False, interval=0.5)`: Polls screen text until `query` appears, returning its bounding box or `None` [SKILL.md:60]().
- `wait_for_app(app_id, timeout=10.0, interval=0.3)`: Polls until `app_id` reaches the foreground [SKILL.md:61]().
- `scroll_screen(direction="down", amount=0.6, settle=2.5, moved_thresh=None, at=None)`: Executes a single scroll action and captures pre/post screen text states [SKILL.md:53]().
- `scroll_until(done, direction="down", amount=0.6, max_scrolls=60, settle=2.5, at=None)`: Iteratively scrolls until the `done(boxes)` callback evaluates to truthy or visual changes cease [SKILL.md:54]().
- `scroll_collect(extract=None, key=None, direction="down", amount=0.6, max_scrolls=400, end_after=3, settle=2.5, on_progress=None, at=None)`: Traverses lists via scrolling and accumulates extracted data structures, returning `{items, stop, scrolls}` [SKILL.md:55]().

Sources: `SKILL.md:53-61`

---

# Page: Transport Layer and Backend Contract

# Transport Layer and Backend Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phone_harness/transport.py](src/phone_harness/transport.py)
- [tests/test_backend_contract.py](tests/test_backend_contract.py)

</details>



## Purpose and Scope

The transport layer acts as the single unified seam between platform-agnostic automation helpers and underlying device platforms (such as macOS iPhone Mirroring, local Android via ADB, and remote cloud iOS/Android instances) [src/phone_harness/transport.py:1-11](). Because different operating systems share no common wire protocol or event model, `phone-harness` abstracts platform interactions into a standardized vocabulary of operations (ops). 

This page details the implementation of `transport.py`, the op vocabulary contract, the `Backend` base class dispatch mechanism, the `Unsupported` capability exception model, session connection resolution via `transport.connect()`, and the automated contract validation suite (`test_backend_contract.py`).

Sources: `src/phone_harness/transport.py:1-11`, `tests/test_backend_contract.py:1-10`

---

## The Shared Op Vocabulary

Rather than exposing platform-specific primitives, helpers invoke semantic operations. Every backend implements a subset of these ops, translating them into native calls (e.g., `CGEvent` for macOS, `adb` shell commands for Android, or HTTPS payloads for remote cloud).

The complete operation vocabulary defined in `OP_NAMES` includes [src/phone_harness/transport.py:92-103]():

| Category | Op Name | Parameters | Description |
| :--- | :--- | :--- | :--- |
| **Screen** | `screen.capture` | `path=None` | Captures screen image, returns `(png_path, bounds)` [src/phone_harness/transport.py:12]() |
| | `screen.bounds` | None | Returns `{x, y, w, h, id}` or `None` [src/phone_harness/transport.py:13]() |
| | `screen.require` | None | Returns bounds or raises an error [src/phone_harness/transport.py:14]() |
| | `screen.text` | `min_confidence` | Returns text detections `[{text, confidence, source, x, y, w, h}]` [src/phone_harness/transport.py:15]() |
| | `screen.text_pixels` | `min_confidence` | Forces OCR through pixel recognizer regardless of tree support [src/phone_harness/transport.py:16]() |
| **Input** | `input.tap` | `x, y` | Taps at coordinates `(x, y)` [src/phone_harness/transport.py:26]() |
| | `input.press` | `x, y, duration` | Long press at coordinates with duration [src/phone_harness/transport.py:27]() |
| | `input.drag` | `x1, y1, x2, y2, duration, steps` | Drags from `(x1, y1)` to `(x2, y2)` [src/phone_harness/transport.py:28]() |
| | `input.scroll` | `x, y, dy, dx, steps` | Performs content-space scrolling deltas [src/phone_harness/transport.py:29]() |
| | `input.keys` | `combo` | Sends key combination [src/phone_harness/transport.py:30]() |
| | `input.text` | `s, delay, keystrokes` | Inputs text string (pastes by default or types if `keystrokes=True`) [src/phone_harness/transport.py:31-37]() |
| **Navigation** | `nav.home` | None | Triggers home action [src/phone_harness/transport.py:44]() |
| | `nav.back` | None | Triggers back action (unsupported where concept is absent) [src/phone_harness/transport.py:44-53]() |
| | `nav.recents` | None | Triggers recents switcher view [src/phone_harness/transport.py:44]() |
| **Apps** | `apps.launch` | `name` | Launches app by name/ID, returns app ID [src/phone_harness/transport.py:45]() |
| | `apps.current` | None | Returns active app ID or `None` [src/phone_harness/transport.py:46]() |
| | `apps.list` | `include_system=False` | Returns list of installed app IDs [src/phone_harness/transport.py:47]() |
| **Session** | `session.state` | None | Returns backend-defined string (e.g. `'ready'`) [src/phone_harness/transport.py:54]() |
| | `session.require` | None | Verifies session bounds or guides user [src/phone_harness/transport.py:55]() |
| | `session.refocus` | None | Refocuses session window (no-op if unneeded) [src/phone_harness/transport.py:56]() |
| | `session.detail` | None | Returns string explaining why session is unusable [src/phone_harness/transport.py:57]() |
| **Focus** | `focus.probe` | None | Returns opaque focus snapshot [src/phone_harness/transport.py:59]() |
| | `focus.diff` | `before, after` | Compares focus states -> `{raised, stole_focus}` [src/phone_harness/transport.py:60]() |
| **URL** | `url.open` | `url` | Opens an HTTPS link in the phone's browser [src/phone_harness/transport.py:62-66]() |
| **Other** | `tree` | None | Returns accessibility tree nodes if supported [src/phone_harness/transport.py:73]() |
| | `raw` | `...` | Backend-specific escape hatch [src/phone_harness/transport.py:74]() |

Sources: `src/phone_harness/transport.py:12-78`, `src/phone_harness/transport.py:92-103`

---

## The `Backend` Base Class and Op Dispatch

The `Backend` base class defines the core dispatch mechanics. Instead of maintaining explicit capability registration lists, a backend subclass simply implements methods corresponding to the slot name of each op [src/phone_harness/transport.py:106-112]().

### Op Slot Translation
Method names are derived by replacing dots with underscores and prepending an underscore (`_`). For example, `input.scroll` maps to `_input_scroll` [src/phone_harness/transport.py:116-117]().

```mermaid
graph TD
    A["HelperCall"] --> B["Backend.send(op='input.scroll', x=10, y=20, dy=50)"]
    B --> C["Backend._slot(op)"]
    C --> D["_input_scroll"]
    D --> E{Method Exists?}
    E -- Yes --> F["Invoke self._input_scroll(x=10, y=20, dy=50)"]
    E -- No --> G["Raise Unsupported"]
    
    subgraph "Code Entity Space"
    B
    C
    D
    F
    G
    end
```
*Figure: Op Dispatch Flow from Helpers to Backend Methods.*

Sources: `src/phone_harness/transport.py:106-133`

---

## The `Unsupported` Capability Model

To prevent flaky execution or guesswork, features that a platform cannot provide do not fake their results; they explicitly raise the `Unsupported` exception [src/phone_harness/transport.py:76-89](). 

* **`Unsupported` vs. Failure:** If iPhone Mirroring lacks an accessibility tree, calling `tree` raises `Unsupported` immediately rather than timing out or returning empty structures [src/phone_harness/transport.py:84-89]().
* **Capability Discovery:** Callers check capability availability via `backend.supports(op)` [src/phone_harness/transport.py:76](), which inspects whether the corresponding `_slot(op)` method is defined on the backend instance [src/phone_harness/transport.py:125-126]().
* **Filtered Vocabulary:** `backend.ops()` returns only the subset of `OP_NAMES` that the specific backend implements, preventing internal helper methods from masquerading as public ops [src/phone_harness/transport.py:128-131]().

Sources: `src/phone_harness/transport.py:76-89`, `src/phone_harness/transport.py:119-133`

---

## Session Connection via `transport.connect()`

The `connect()` function instantiates the appropriate backend based on explicit arguments, environment variables (`PHONE_HARNESS_PLATFORM`), configuration files, or active cloud device rentals [src/phone_harness/transport.py:134-142]().

```mermaid
graph TD
    A["transport.connect(platform=None, **kw)"] --> B{Explicit platform provided?}
    B -- Yes --> C["Load specified platform backend"]
    B -- No --> D{Check config lookup('platform')}
    D --> E{Cloud device rented via cloud.attached()?}
    E -- Yes, Control Link --> F["Return Remote(url, token)"]
    E -- Yes, ADB Link --> G["Return Android Backend"]
    E -- No --> H[Fallback to default ios / configured platform]

    subgraph "Code Entity Space"
    A
    C
    F
    G
    H
    end
```
*File Sources: `src/phone_harness/transport.py:134-157`*

Sources: `src/phone_harness/transport.py:134-157`

---

## Backend Contract Validation (`test_backend_contract.py`)

To ensure that helpers and backends remain synchronized and keyword arguments do not drift (such as adding `dx` for sideways scrolling or `keystrokes` for typing), the test suite includes an automated contract validator [tests/test_backend_contract.py:1-10]().

### Verification Mechanism
1. **AST Parsing:** `sent_by_helpers()` parses `helpers.py` using Python's `ast` module, extracting every `send("op", ...)` call and its associated keyword argument names [tests/test_backend_contract.py:22-30]().
2. **Platform Reflection:** `backends()` dynamically loads available backends (`Android` and conditionally `IPhone`) [tests/test_backend_contract.py:33-41]().
3. **Signature Inspection:** `BackendContract.test_every_backend_accepts_what_the_helpers_send()` uses `inspect.signature()` on each backend's op method to confirm that all keyword arguments sent by helpers are explicitly accepted by the backend implementation [tests/test_backend_contract.py:50-64]().

Sources: `tests/test_backend_contract.py:1-69`

---

# Page: Screen Reading: OCR and Accessibility Trees

# Screen Reading: OCR and Accessibility Trees

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phone_harness/helpers.py](src/phone_harness/helpers.py)
- [src/phone_harness/ocr.py](src/phone_harness/ocr.py)
- [tests/test_ocr.py](tests/test_ocr.py)

</details>



## Purpose and Scope
This page details the screen reading architecture of `phone-harness`, which provides a uniform text and element extraction interface across heterogeneous device backends. Specifically, it covers the Apple Vision framework-based OCR pipeline (`src/phone_harness/ocr.py`), the distinction between OS accessibility tree sources and pixel-inferred optical character recognition, and the mathematical transformations required to map normalized device/window coordinates into actionable global screen points.

Sources: [src/phone_harness/ocr.py:1-56](), [src/phone_harness/helpers.py:1-20]()

---

## 1. The Vision OCR Pipeline (`ocr.py`)
On macOS-backed iOS mirroring sessions where raw accessibility trees are unavailable or limited, `phone-harness` leverages Apple's native `Vision` framework to perform text recognition on window screenshots. 

The core pipeline is implemented in `src/phone_harness/ocr.py` and consists of two main functions:
- `image_size(path)`: Uses Quartz (`CGImageSourceCreateWithURL`) to read image dimensions from disk without fully rendering the image into memory [src/phone_harness/ocr.py:11-17]().
- `recognize(path, window)`: Initializes a `VNImageRequestHandler` with an image URL file path and executes a `VNRecognizeTextRequest` configured with `VNRequestTextRecognitionLevelAccurate` [src/phone_harness/ocr.py:19-30]().

Crucially, pyobjc compatibility requirements dictate that `VNImageRequestHandler.alloc().initWithURL_options_()` receives `None` rather than an empty dictionary `{}`, preventing an `NSInvalidArgumentException` on modern macOS and PyObjC runtimes [tests/test_ocr.py:13-24]().

```mermaid
graph TD
    A["Image File Path"] --> B["image_size(path) [src/phone_harness/ocr.py:11]"]
    A --> C["VNImageRequestHandler [src/phone_harness/ocr.py:26]"]
    C --> D["VNRecognizeTextRequest [src/phone_harness/ocr.py:28]"]
    D --> E["performRequests_error_ [src/phone_harness/ocr.py:30]"]
    E --> F["Extract topCandidates_ [src/phone_harness/ocr.py:40]"]
    F --> G["Coordinate Transformation [src/phone_harness/ocr.py:43]"]
```
*Figure 1: Apple Vision OCR execution flow connecting file inputs to processed text bounding boxes.*

Sources: [src/phone_harness/ocr.py:1-56](), [tests/test_ocr.py:13-64]()

---

## 2. Tree vs Pixels Sources
The unified helper API exposes screen contents via the `screen(min_confidence=0.3)` function [src/phone_harness/helpers.py:179](). Every detected item is returned as a structured dictionary containing text, confidence metrics, and bounding boxes: `[{text, confidence, source, x, y, w, h}]`.

The `source` field explicitly distinguishes how the string was acquired:
- `"tree"`: The operating system (such as Android via UIAutomator) reported the element hierarchy and text labels directly through accessibility APIs.
- `"pixels"`: An image recognizer (such as Apple Vision OCR on iOS mirroring) inferred the string from rasterized pixel data.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Asks for Screen Text"]
    end
    subgraph "Code Entity Space"
        A --> B["helpers.screen() [src/phone_harness/helpers.py:179]"]
        B --> C{"Backend Type?"}
        C -->|Android adb| D["uiautomator tree -> source='tree' [src/phone_harness/helpers.py:182]"]
        C -->|macOS Mirror| E["ocr.recognize() -> source='pixels' [src/phone_harness/ocr.py:19]"]
    end
```
*Figure 2: Dispatch flow between accessibility tree inspection and pixel-based OCR estimation.*

Sources: [src/phone_harness/helpers.py:179-185]()

---

## 3. Coordinate Mapping and Geometry Transformation
Vision framework bounding boxes (`VNRectangleObservation`) return normalized coordinates where the origin `(0,0)` is situated at the **bottom-left** corner, with dimensions ranging from `0.0` to `1.0`. Conversely, window server screen points use a **top-left** origin. 

`ocr.py` performs the necessary vertical inversion and scale transformation to map normalized points into global screen coordinates:

1. **Pixel scaling factors**: Scale factors `sx` and `sy` convert image pixels to screen points based on window geometry [src/phone_harness/ocr.py:35-36]().
2. **Origin inversion**: The vertical coordinate is inverted via `py_top = (1.0 - bb.origin.y - bb.size.height) * img_h` [src/phone_harness/ocr.py:45]().
3. **Global offset addition**: Box centers are offset by the window's global screen position (`window["x"]` and `window["y"]`) [src/phone_harness/ocr.py:51-52]().

For pixel-only controls (like un-labeled icons), helper functions like `image_point(x, y)` and `tap_image_point(x, y)` translate raw screenshot pixel coordinates back into live screen space using dynamic window geometry queries (`screen_info()`) [src/phone_harness/helpers.py:108-157]().

```mermaid
graph TD
    A["VNRectangleObservation Box [src/phone_harness/ocr.py:43]"] --> B["Normalize bottom-left to top-left [src/phone_harness/ocr.py:45]"]
    B --> C["Scale image pixels to window points [src/phone_harness/ocr.py:35]"]
    C --> D["Add global window offset [src/phone_harness/ocr.py:51]"]
    D --> E["Global Screen Point ready for tap()"]
```
*Figure 3: Transformation pipeline converting normalized framework coordinates to absolute screen points.*

Sources: [src/phone_harness/ocr.py:19-56](), [src/phone_harness/helpers.py:133-157]()

---

# Page: File Transfer

# File Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phone_harness/transfer.py](src/phone_harness/transfer.py)
- [tests/test_transfer.py](tests/test_transfer.py)

</details>



## Purpose and Scope
This page details the implementation of file transfer capabilities in `phone-harness` as defined in `src/phone_harness/transfer.py` [src/phone_harness/transfer.py:1-71]() and validated in `tests/test_transfer.py` [tests/test_transfer.py:1-126](). 

The file transfer system currently supports pushing local files to remote cloud-hosted iOS devices (`cloud phones only`) via signed cloud storage URLs and the phone's browser automation capability (`url.open`). Pulling files from the device is not currently implemented [tests/test_transfer.py:119-123]().

Sources: `src/phone_harness/transfer.py`, `tests/test_transfer.py`

---

## High-Level Data Flow and Architecture

When an agent invokes `push_file(path, backend)` [src/phone_harness/transfer.py:56](), the execution follows a strict multi-stage protocol:
1. **Validation**: Validates that the target path exists locally [src/phone_harness/transfer.py:59-61] and that an active control session is attached [src/phone_harness/transfer.py:28-30].
2. **Capability Check**: Ensures the backend supports the `url.open` operation [src/phone_harness/transfer.py:31-32]. Local ADB or non-cloud backends raise an `Unsupported` exception [src/phone_harness/transfer.py:110-117].
3. **MIME Resolution**: Guesses the MIME type using `mimetypes.guess_type` [src/phone_harness/transfer.py:63].
4. **Cloud API Allocation**: Calls the cloud API endpoint via `cloud._api("POST", f"/sessions/{sess['sid']}/files", ...)` [src/phone_harness/transfer.py:64-65] to obtain upload/download signed URLs and headers.
5. **Storage Upload (`_put`)**: Uploads the file content via an HTTP `PUT` request to the signed `upload_url` [src/phone_harness/transfer.py:36-49].
6. **Trigger Browser Open**: Commands the backend to invoke `url.open` with the signed `download_url` [src/phone_harness/transfer.py:68].

```mermaid
sequenceDiagram
    participant Agent as "Agent/Caller"
    participant TF as "transfer.push_file"
    participant SESS as "transfer._session"
    participant API as "cloud._api"
    participant PUT as "transfer._put"
    participant BP as "backend.send(url.open)"

    Agent->>TF: "push_file(path, backend)"
    TF->>SESS: "_session('push_file', backend)"
    SESS-->>TF: "sess dict (control kind)"
    TF->>API: "POST /sessions/{sid}/files"
    API-->>TF: "transfer metadata (upload_url, download_url)"
    TF->>PUT: "_put(upload_url, path, headers)"
    PUT-->>TF: "file size in bytes"
    TF->>BP: "backend.send('url.open', url=download_url)"
    BP-->>TF: "com.apple.mobilesafari"
    TF-->>Agent: "dict(filename, size, content_type, expires_at)"
```

Sources: `src/phone_harness/transfer.py`, `tests/test_transfer.py`

---

## Core Functions and Internal Helpers

The `transfer.py` module exposes a minimal set of functions and exceptions handling session validation, HTTP storage transactions, and user-facing output [src/phone_harness/transfer.py:1-71]().

| Symbol | Type | Description |
| :--- | :--- | :--- |
| `push_file(path, backend)` | Function | Main entrypoint; uploads local file and opens it in the remote cloud device browser [src/phone_harness/transfer.py:56-71]. |
| `_session(what, backend)` | Function | Verifies attached session is a `control` link and backend supports `url.open` [src/phone_harness/transfer.py:26-33]. |
| `_put(url, path, headers)` | Function | Performs an HTTP `PUT` request of file bytes to the cloud-signed storage link [src/phone_harness/transfer.py:36-49]. |
| `TransferError` | Exception | Custom `RuntimeError` subclass for HTTP or network upload failures [src/phone_harness/transfer.py:52-53]. |

### Session and Capability Enforcement

`_session` checks the attached session via `cloud.attached()` [src/phone_harness/transfer.py:28]. If no session exists or the link kind is not `control`, it raises `Unsupported` [src/phone_harness/transfer.py:29-30]. It also asserts `backend.supports("url.open")` [src/phone_harness/transfer.py:31-32].

```python
# Conceptual validation checks in _session
sess = cloud.attached()
if not sess or sess["link"]["kind"] != "control":
    raise Unsupported(...)
if not backend.supports("url.open"):
    raise Unsupported(...)
```

Sources: `src/phone_harness/transfer.py:26-33`

### Upload Execution (`_put`)

The `_put` function reads raw bytes from the specified path and issues a `PUT` request using `urllib.request` [src/phone_harness/transfer.py:39-40]. It enforces timeouts based on payload size and wraps network errors into `TransferError` [src/phone_harness/transfer.py:42-48].

```mermaid
graph TD
    A["_put(url, path, headers)"] --> B["Path(path).read_bytes()"]
    B --> C["urllib.request.Request(PUT)"]
    C --> D{HTTP Status 2xx?}
    D -- "Yes" --> E["Return len(data)"]
    D -- "No" --> F["Raise TransferError"]
    C -. "URLError / OSError" .-> F
```

Sources: `src/phone_harness/transfer.py:36-49`

---

## Exception Handling and Error Flows

Errors during file transfer are cleanly categorized to prevent credential leakage (such as logging signed URLs) and to fail fast before storage operations are attempted [src/phone_harness/transfer.py:1-71], [tests/test_transfer.py:85-123]().

```mermaid
graph TD
    sub5["Validation Stage"] --> A{"File Exists?"}
    A -- "No" --> B["FileNotFoundError"]
    A -- "Yes" --> C{"Control Session Attached?"}
    C -- "No" --> D["Unsupported (Cloud Only)"]
    C -- "Yes" --> E{"Backend Supports url.open?"}
    E -- "No" --> F["Unsupported (No url.open)"]
    E -- "Yes" --> G["Cloud API Allocation"]
    G --> H["_put Execution"]
    H --> I{"Upload Successful?"}
    I -- "No" --> J["TransferError"]
    I -- "Yes" --> K["Success Return Dict"]
```

Sources: `src/phone_harness/transfer.py:26-71`, `tests/test_transfer.py:85-123`

---

## Test Suite Implementation

The test suite in `tests/test_transfer.py` utilizes stand-ins to simulate cloud infrastructure and device interactions without requiring live cloud infrastructure [tests/test_transfer.py:1-126]().

### Test Fixtures
- **`Store`**: A threaded HTTP server (`ThreadingHTTPServer`) acting as a mock cloud storage provider, implementing `do_PUT` and `do_GET` to capture uploaded objects and Amazon S3-style tagging headers (`x-amz-tagging`) [tests/test_transfer.py:20-39].
- **`FakePhone`**: A mock device implementation tracking supported operations and recorded `url.open` calls [tests/test_transfer.py:41-51].

### Key Test Cases
- `test_push_uploads_then_the_phone_opens_the_download_link`: Verifies full end-to-end upload flow, correct header passing, and ensures signed links are omitted from standard output prints [tests/test_transfer.py:85-101].
- `test_a_phone_without_url_open_is_refused_before_anything_is_uploaded`: Asserts that lack of `url.open` capability prevents any upload activity [tests/test_transfer.py:102-109].
- `test_a_local_or_adb_phone_is_cloud_only_for_now`: Confirms non-control or local sessions raise `Unsupported` [tests/test_transfer.py:110-117].
- `test_there_is_no_pull`: Asserts the absence of `pull_file` in both `transfer` and `helpers` modules [tests/test_transfer.py:119-123].

Sources: `tests/test_transfer.py:1-127`

---

# Page: Platform Backends

# Platform Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/phone_harness/android.py](src/phone_harness/android.py)
- [src/phone_harness/background.py](src/phone_harness/background.py)
- [src/phone_harness/mirror.py](src/phone_harness/mirror.py)
- [src/phone_harness/remote.py](src/phone_harness/remote.py)
- [tests/test_android.py](tests/test_android.py)
- [tests/test_android_screen_bounds.py](tests/test_android_screen_bounds.py)

</details>



The `phone-harness` execution layer abstracts physical and virtual devices through a unified backend transport contract defined in `src/phone_harness/transport.py`. Platform backends bridge high-level automation primitives (`screen.capture`, `input.tap`, `apps.launch`) to native platform capabilities. Three distinct backends handle local iOS mirroring via macOS [src/phone_harness/mirror.py:1-7] and [src/phone_harness/background.py:1-36], direct local Android device automation via `adb` [src/phone_harness/android.py:1-29], and remote HTTPS-based cloud device proxying [src/phone_harness/remote.py:1-12].

---

## 4.1 iPhone Mirroring Backend (macOS)

The macOS iPhone Mirroring backend interacts with the native Apple "iPhone Mirroring" application (`com.apple.ScreenContinuity`) [src/phone_harness/mirror.py:17-19]. Because macOS accessibility APIs cannot inspect the contents inside the video stream window [src/phone_harness/mirror.py:4-6], the backend relies on Quartz window discovery (`CGWindowListCopyWindowInfo`) [src/phone_harness/mirror.py:48-52], Vision-based OCR for screen understanding, and synthesized HID events (`CGEvent`) or private SkyLight event records (`SLPSPostEventRecordTo`) to execute gestures [src/phone_harness/background.py:11-20].

For details, see [iPhone Mirroring Backend (macOS)](#4.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["FindMirroringWindow"] --> B["CaptureScreenStream"]
        B --> C["InjectHIDInput"]
    end
    subgraph "Code Entity Space"
        D["mirror.py:find_window"] --> E["Quartz:CGWindowListCopyWindowInfo"]
        F["background.py:capture"] --> G["Quartz:CGWindowListCreateImage"]
        H["background.py:_sky.SLPSPostEventRecordTo"] --> I["SkyLight:EventRecord"]
    end
    A -.-> D
    B -.-> F
    C -.-> H
```

Sources: [src/phone_harness/mirror.py:1-74](), [src/phone_harness/background.py:1-36]()

---

## 4.2 Android Backend

The Android backend communicates directly with physical or emulated Android devices using the Android Debug Bridge (`adb`) [src/phone_harness/android.py:1-12]. Unlike iOS, Android provides structured accessibility hierarchies (`uiautomator dump`) alongside direct framebuffer screenshots (`screencap`) [src/phone_harness/android.py:3-5], eliminating the need for standalone OCR during tree-based queries. Device connection routing supports USB, wireless debugging, and mDNS discovery [src/phone_harness/android.py:10-28].

For details, see [Android Backend](#4.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ResolveDeviceSerial"] --> B["DumpAccessibilityTree"]
        B --> C["DispatchMotionEvent"]
    end
    subgraph "Code Entity Space"
        D["android.py:Android:_attached"] --> E["android.py:_run"]
        F["android.py:Android:_screen_text"] --> G["android.py:_adb"]
        H["android.py:Android:_input_scroll"] --> I["android.py:_sh"]
    end
    A -.-> D
    B -.-> F
    C -.-> H
```

Sources: [src/phone_harness/android.py:1-114]()

---

## 4.3 Remote Control Backend (Cloud iPhone)

The remote backend abstracts cloud-hosted iOS devices that expose an HTTPS operation proxy instead of local shell access [src/phone_harness/remote.py:1-12]. Through `Remote`, every harness operation is serialized into an HTTP POST request targeting `/op` with a bearer token authentication header [src/phone_harness/remote.py:90-133]. Capabilities and unsupported features are discovered dynamically via `/ops` endpoint introspection [src/phone_harness/remote.py:136-155].

For details, see [Remote Control Backend (Cloud iPhone)](#4.3).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SendRemoteOp"] --> B["InspectCloudCapabilities"]
        B --> C["PostHTTPSPayload"]
    end
    subgraph "Code Entity Space"
        D["remote.py:Remote.send"] --> E["remote.py:Remote._op"]
        F["remote.py:Remote.supports"] --> G["remote.py:Remote._known"]
        H["remote.py:Remote._call"] --> I["urllib.request.urlopen"]
    end
    A -.-> D
    B -.-> F
    C -.-> H
```

Sources: [src/phone_harness/remote.py:90-156]()

---

# Page: iPhone Mirroring Backend (macOS)

# iPhone Mirroring Backend (macOS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phone_harness/background.py](src/phone_harness/background.py)
- [src/phone_harness/ios.py](src/phone_harness/ios.py)
- [src/phone_harness/mirror.py](src/phone_harness/mirror.py)
- [src/phone_harness/workspace.py](src/phone_harness/workspace.py)
- [tests/test_ios_session.py](tests/test_ios_session.py)
- [tests/test_workspace.py](tests/test_workspace.py)

</details>



The iPhone Mirroring backend powers iOS automation on macOS by interfacing with the native `/System/Applications/iPhone Mirroring.app` (`com.apple.ScreenContinuity`) application. Because accessibility APIs cannot inspect the internal video stream of the mirrored device, the backend relies on global screen coordinate mapping, `CGEvent` synthesis, Quartz window utilities, and Application Services accessibility probes (`src/phone_harness/mirror.py:1-7` [], `src/phone_harness/ios.py:1-23` []).

For background operation that avoids stealing active keyboard/mouse focus using private SkyLight APIs, see [Background Event Injection (SkyLight)](#4.1.1).

---

## 1. Window Discovery and Localization Resistance

The mirroring window is located dynamically via `find_window(on_screen=True)` in `src/phone_harness/mirror.py` [src/phone_harness/mirror.py:27-74](). Rather than matching window titles by localized string constants (which fail on non-English macOS installations where names like "iPhone镜像" or "iPhone鏡像輸出" are used), the harness resolves the running application's process identifier using `BUNDLE_ID` (`com.apple.ScreenContinuity`) and queries `CGWindowListCopyWindowInfo` for layer `0` windows belonging to that PID [src/phone_harness/mirror.py:17-52]().

```mermaid
graph TD
    A["Natural Language: Locate Mirroring Window"] --> B["running_app() matches BUNDLE_ID"]
    B --> C["CGWindowListCopyWindowInfo queries PID & Layer 0"]
    C --> D["find_window() returns {x, y, w, h, id}"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Translation of natural language window tracking to Quartz code entities.*

Sources: `src/phone_harness/mirror.py:17-74` []

---

## 2. Focus Probing and Interstitial Detection

To manage interruptions and ensure automation commands execute safely, `focus_probe()` reads the frontmost application status via Apple Accessibility (`AXUIElementCreateApplication`) while concurrently inspecting z-order depth from Quartz window lists [src/phone_harness/mirror.py:77-106](). 

When blocking macOS interstitials arise—such as "iPhone in Use", authentication prompts, or connection timeouts—the iOS backend evaluates structural session states through `_session_state()` [src/phone_harness/ios.py:139-154]() and `window_ax_content()` [src/phone_harness/mirror.py:133-148](). Because accessibility APIs can inspect native Mac UI elements (like buttons and warning labels) drawn around or inside the mirroring window even when the phone display itself is opaque, the harness detects blocking dialogs reliably across languages.

```mermaid
graph TD
    subgraph "Session States"
        S1["_session_state()"] --> S2["ready"]
        S1 --> S3["blocked"]
        S1 --> S4["no-window"]
        S1 --> S5["not-running"]
    end
    subgraph "AX Inspectors"
        W1["window_ax_content()"] --> W2["AXStaticText"]
        W1 --> W3["AXButton"]
    end

    style S1 fill:none,stroke:#000,stroke-width:1px
    style S2 fill:none,stroke:#000,stroke-width:1px
    style S3 fill:none,stroke:#000,stroke-width:1px
    style S4 fill:none,stroke:#000,stroke-width:1px
    style S5 fill:none,stroke:#000,stroke-width:1px
    style W1 fill:none,stroke:#000,stroke-width:1px
    style W2 fill:none,stroke:#000,stroke-width:1px
    style W3 fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Session state machine and accessibility content inspection structures.*

Sources: `src/phone_harness/mirror.py:77-148` [], `src/phone_harness/ios.py:139-172` []

---

## 3. Input Synthesis and Capture

Foreground input actions (taps, drags, long presses, and text typing) are posted at global screen coordinates using Core Graphics event synthesis (`CGEventPost`), requiring the mirroring window to remain frontmost [src/phone_harness/mirror.py:1-7](). Screen observation relies on pixel captures processed by Vision-based OCR pipelines (`src/phone_harness/ocr.py`), mapping recognized text bounds back to the mirroring window coordinates [src/phone_harness/ios.py:81-92]().

Sources: `src/phone_harness/mirror.py:1-7` [], `src/phone_harness/ios.py:81-112` []

---

## 4. Background Event Injection (SkyLight)

By default, the foreground backend requires bringing iPhone Mirroring to the front before every action. When enabled, the background transport module bypasses window focus requirements by utilizing private SkyLight framework event posting (`SLPSPostEventRecordTo`) alongside window-specific image captures (`CGWindowListCreateImage`) [src/phone_harness/background.py:1-36]().

For detailed information regarding private-API event record structures, windowless captures, and scroll hit-test quirks, see [Background Event Injection (SkyLight)](#4.1.1).

Sources: `src/phone_harness/background.py:1-36` []

---

# Page: Background Event Injection (SkyLight)

# Background Event Injection (SkyLight)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phone_harness/background.py](src/phone_harness/background.py)
- [src/phone_harness/mirror.py](src/phone_harness/mirror.py)

</details>



## Purpose and Scope
This page details the implementation of background event injection via `src/phone_harness/background.py` [src/phone_harness/background.py:1-36](). The background backend allows `phone-harness` to capture screen content and inject mouse/touch gestures into the "iPhone Mirroring" application without making it the frontmost/active application on macOS. This avoids stealing screen focus from the user during automated tasks.

Sources: `src/phone_harness/background.py` [src/phone_harness/background.py:1-36]()

---

## 1. SkyLight and ApplicationServices Integration
The default mirroring transport (`mirror.py`) requires the target window to be frontmost because `CGEventPost` and `screencapture` operate globally on active system states [src/phone_harness/mirror.py:1-7](), [src/phone_harness/background.py:1-6](). The background backend bypasses this by binding directly to macOS private APIs via `ctypes` [src/phone_harness/background.py:51-68]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"] -->|ProcessIdentification| sub6["CodeEntitySpace"]
    sub6 --> getPID["_appserv.GetProcessForPID"]
    sub6 --> psnStruct["_PSN(hi, lo)"]
    sub6 --> skyLight["_sky.SLPSPostEventRecordTo"]
    sub6 --> appServ["_appserv (ApplicationServices)"]

    style sub5 fill:#fff,stroke:#333,stroke-width:2px
    style sub6 fill:#fff,stroke:#333,stroke-width:2px
    style getPID fill:#fff,stroke:#333,stroke-width:2px
    style psnStruct fill:#fff,stroke:#333,stroke-width:2px
    style skyLight fill:#fff,stroke:#333,stroke-width:2px
    style appServ fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Bridging Process Identification to SkyLight Code Entities*

Sources: `src/phone_harness/background.py` [src/phone_harness/background.py:51-68]()

---

## 2. Windowless Screen Capture Pipeline
The "EYES" component of `background.py` uses `Quartz.CGWindowListCreateImage` to capture the specific window by its window ID, bypassing occlusion and active space restrictions [src/phone_harness/background.py:11-14], [src/phone_harness/background.py:129-162]().

```mermaid
graph TD
    naturalCapture["NaturalLanguageSpace:WindowCapture"] -->|InitiateCapture| codeCapture["src/phone_harness/background.py:capture()"]
    codeCapture --> findWin["src/phone_harness/background.py:find_window()"]
    findWin --> cgImg["Quartz.CGWindowListCreateImage()"]
    cgImg -->|Success| encodePNG["Quartz.CGImageDestinationFinalize()"]
    cgImg -->|Failure/Off-Space| screenCap["src/phone_harness/background.py:_screencapture()"]

    style naturalCapture fill:#fff,stroke:#333,stroke-width:2px
    style codeCapture fill:#fff,stroke:#333,stroke-width:2px
    style findWin fill:#fff,stroke:#333,stroke-width:2px
    style cgImg fill:#fff,stroke:#333,stroke-width:2px
    style encodePNG fill:#fff,stroke:#333,stroke-width:2px
    style screenCap fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Capture Flow from Natural Language Request to Quartz API Execution*

If `CGWindowListCreateImage` fails (for example, when the window resides on a non-active Spaces desktop), the pipeline falls back to `_screencapture()`, invoking the system binary while targeting the specific window ID [src/phone_harness/background.py:150-157]().

Sources: `src/phone_harness/background.py` [src/phone_harness/background.py:11-14], [src/phone_harness/background.py:129-162]()

---

## 3. Event Record Structure and Low-Level Injection
To interact with the phone without focusing the window, the "HANDS" component bypasses standard `CGEventPost` [src/phone_harness/background.py:11-20](). It uses `SLPSPostEventRecordTo` from the SkyLight framework, posting a synthesized event record directly to the `com.apple.ScreenContinuity` process [src/phone_harness/background.py:16-24], [src/phone_harness/background.py:51-68]().

The event record conforms to the following memory layout (derived from yabai's window manager implementation):
* **Buffer Size**: `0xf8` bytes [src/phone_harness/background.py:22]()
* **Length**: Offset `0x04` [src/phone_harness/background.py:23]()
* **CGSEventType**: Offset `0x08` (Values: `1` for down, `2` for up, `6` for dragged) [src/phone_harness/background.py:23-24], [src/phone_harness/background.py:67-68]()
* **Location & Window Location**: Offsets `0x10` and `0x20` as `CGPoint` coordinates [src/phone_harness/background.py:24]()
* **Window ID**: Offset `0x3c` [src/phone_harness/background.py:24]()

Sources: `src/phone_harness/background.py` [src/phone_harness/background.py:11-36], [src/phone_harness/background.py:51-68]()

---

## 4. Scroll Hit-Test Quirks and Coordinate Mapping
Because background event injection posts targeted records directly to the window server via `SLPSPostEventRecordTo` [src/phone_harness/background.py:16-20](), coordinates must match the global screen-point coordinate convention shared by `mirror.py` and `screen()` [src/phone_harness/background.py:29-31](). 

However, scroll and hit-test quirks can emerge:
- **Hit-Test Target Validation**: Since the window is not frontmost, view hit-testing relies entirely on the window-relative coordinates specified at offset `0x20` [src/phone_harness/background.py:24](). Mismatches between scale factors (Retina vs. point resolution) cause inputs to misalign.
- **Keyboard Fallback**: Keyboard actions (`type_text`/`press`) do not yet implement the raw event-record layout, and therefore temporarily activate the mirroring window before reverting execution back to background mode [src/phone_harness/background.py:32-35]().

Sources: `src/phone_harness/background.py` [src/phone_harness/background.py:22-35]()

---

# Page: Android Backend

# Android Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/phone_harness/android.py](src/phone_harness/android.py)
- [tests/test_android.py](tests/test_android.py)
- [tests/test_android_screen_bounds.py](tests/test_android_screen_bounds.py)

</details>



The Android backend (`src/phone_harness/android.py`) implements the unified `Backend` contract over Android Debug Bridge (`adb`) without requiring an on-device agent app, Appium, window discovery heuristics, or complex OCR pipelines. Because `screencap` provides pixel capture and `uiautomator dump` provides the accessibility tree, text queries can be answered directly from the structural tree. Device communication happens over USB or Wi-Fi, and session routing relies on hardware serials rather than dynamic window matching.

Sources: `src/phone_harness/android.py:1-29`

---

## ADB Transport and Device Resolution

The Android backend connects to devices via USB or wireless debugging (`_adb-tls-connect` / `_adb-tls-pairing` mDNS services). Device selection is managed through `session.require`, checking environment variables (`ANDROID_SERIAL`), cloud device lists, or saved primary devices in the local configuration store.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Explicit Environment Variable"] --> B["Primary Configured Phone"]
        B --> C["Plugged-in USB Phone"]
        C --> D["Live Wireless / mDNS Link"]
    end
    subgraph "Code Entity Space"
        A --> E["os.environ ANDROID_SERIAL"]
        B --> F["config.devices_of android"]
        C --> G["_attached usb/wifi"]
        D --> H["_mdns services"]
    end
    E --> I["Android._resolve_device()"]
    F --> I
    G --> I
    H --> I
```
*Figure 1: Device Resolution Flow from Natural Language Concepts to Code Entities.*

Sources: `src/phone_harness/android.py:10-28`, `src/phone_harness/android.py:107-150`

---

## UIAutomator Trees and Screen Reading Pipeline

Screen reading queries retrieve the accessibility hierarchy via `uiautomator dump`. If the screen is busy or transiently locked (e.g., during animations), the backend caches a busy window (`_TREE_BUSY_FOR`) and falls back to OCR via Apple's Vision framework (`_pixel_text`) when available.

```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["Query Screen Text"] --> S2["Dump UIAutomator XML"]
        S2 -->|Screen Busy| S3["Fallback to OCR / Vision"]
        S2 -->|Tree Available| S4["Parse XML Elements"]
    end
    subgraph "Code Entity Space"
        S1 --> F1["Android._screen_text()"]
        F1 --> F2["_adb uiautomator dump"]
        F2 -->|RuntimeError| F3["_pixel_text() _VISION"]
        F2 -->|Success| F4["ET.fromstring()"]
    end
```
*Figure 2: Screen Reading Pipeline bridging Natural Language actions to `_screen_text` and `_pixel_text` implementations.*

Sources: `src/phone_harness/android.py:53-56`, `src/phone_harness/android.py:90-123`, `tests/test_android.py:83-122`

---

## Input Gestures and Scroll Mechanics

Input operations translate agent intents into `input` shell commands. For example, scrolls use `input motionevent` DOWN and UP sequences with pauses to prevent accidental flinging, with automatic fallback to `input swipe` on older Android versions that lack `motionevent` support.

| Agent Intent | ADB Command Generated | Fallback Behaviour |
| :--- | :--- | :--- |
| `input.tap(x, y)` | `input tap x y` | None |
| `input.scroll(x, y, dx, dy)` | `input motionevent DOWN ... sleep 0.2 && input motionevent UP ...` | `input swipe` if `motionevent` raises `Unknown command` |
| `input.keys(name)` | `input keyevent KEY_CODE` | Raises error on unsupported modifier chords |

Sources: `src/phone_harness/android.py:59-71`, `src/phone_harness/android.py:46-81`

---

## Display Resolution and Bounds

Screen dimensions are queried using `dumpsys window displays` to track rotation and resizing dynamically on the same connection. If the window manager dump fails or returns an unrecognized format, the backend falls back to physical dimensions or override size properties.

```mermaid
graph TD
    subgraph "Code Entity Space"
        B1["Android.send screen.bounds"] --> B2["_sh dumpsys window displays"]
        B2 -->|Parse Output| B3["Width x Height & Display ID"]
        B2 -->|RuntimeError / Invalid| B4["_sh dumpsys display / Physical size"]
        B3 --> B5["Return Bounds Dict"]
        B4 --> B5
    end
```
*Figure 3: Screen bounds resolution strategy across display state changes.*

Sources: `tests/test_android_screen_bounds.py:20-62`, `src/phone_harness/android.py`

---

## Android CLI Subcommands

The Android backend exposes dedicated command-line utilities for pairing wireless debugging instances, listing attached devices, and switching primary devices.

```python
# Typical CLI dispatch handled via argparse in android.py
# phone-harness android pair CODE
# phone-harness android use NAME
```

Sources: `src/phone_harness/android.py:12-28`, `src/phone_harness/android.py:30-42`

---

# Page: Remote Control Backend (Cloud iPhone)

# Remote Control Backend (Cloud iPhone)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phone_harness/remote.py](src/phone_harness/remote.py)
- [tests/test_remote.py](tests/test_remote.py)

</details>



The remote control backend (`remote.py`) provides transport abstraction for cloud-hosted iOS devices—such as physical iPhones attached to remote host Macs—that do not expose direct shell access like `adb` [src/phone_harness/remote.py:1-12]. Instead of interacting with local system primitives, every automation instruction is dispatched over an HTTPS control link via a standardized JSON-over-HTTP operations protocol [src/phone_harness/remote.py:1-12]. 

---

## 1. Core Architecture and the `Remote` Class

The backend is anchored by the `Remote` class, which inherits from the abstract base class `Backend` [src/phone_harness/remote.py:90-91]. It initializes with a target control URL and a bearer session token [src/phone_harness/remote.py:93-96].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Cloud Phone Session"] --> B["HTTPS Control Link"]
    end
    subgraph "Code Entity Space"
        C["Remote.__init__"] --> D["Remote._call"]
        D --> E["Remote._op"]
        E --> F["Remote.send"]
    end
    B ==> C
```
*Sources: [src/phone_harness/remote.py:90-155]*

- `Remote.__init__(url, token)`: Stores the sanitized base URL (stripping trailing slashes), the authorization token, and initializes the internal capability cache `self._ops` to `None` [src/phone_harness/remote.py:93-96].
- `Remote.supports(op)`: Checks whether an operation is supported by verifying if it belongs to local bookkeeping operations (`LOCAL_OPS`) or exists within the remote host's advertised capability set [src/phone_harness/remote.py:146-148].
- `Remote.send(op, **kw)`: Validates operation support (raising `Unsupported` otherwise), routes specialized slot functions if available, or delegates generic payloads to `_op()` [src/phone_harness/remote.py:149-155].

*Sources: [src/phone_harness/remote.py:90-156]*

---

## 2. HTTPS Ops Protocol and Discovery

Interaction with the cloud phone host relies on a strict REST-like contract over HTTPS using standard library modules (`urllib.request`) [src/phone_harness/remote.py:17-19].

### Discovery (`GET /ops`)
Before executing arbitrary device commands, `Remote` queries the cloud host's capability manifest by sending a `GET` request to `/ops` [src/phone_harness/remote.py:136-139]. The response supplies a JSON structure containing a list of supported operation names, which are cached in `self._ops` as a `set` [src/phone_harness/remote.py:138].

### Operation Dispatch (`POST /op`)
All operational commands are dispatched via `POST` requests to the `/op` endpoint [src/phone_harness/remote.py:131-132]. The request payload follows a uniform JSON structure:
```json
{
  "op": "operation.name",
  "kw": {
    "arg1": "value1"
  }
}
```
The remote host executes the instruction and wraps its return value inside a JSON envelope containing a `"result"` key [src/phone_harness/remote.py:131-132].

```mermaid
graph TD
    subgraph "Execution Flow"
        H["Remote.send"] --> I["Remote._op"]
        I --> J["Remote._call POST /op"]
        J --> K["Cloud Host API"]
        K --> L["JSON Envelope result"]
    end
    subgraph "Discovery Flow"
        M["Remote._known"] --> N["Remote._call GET /ops"]
        N --> O["Capability Set Cache"]
    end
```
*Sources: [src/phone_harness/remote.py:131-140]*

*Sources: [src/phone_harness/remote.py:100-140]*

---

## 3. Request Pipeline and Authentication

The low-level wire protocol is managed by `_call()` [src/phone_harness/remote.py:100-130]. It constructs secure HTTP requests with explicit headers:
- `Authorization`: Bearer token authentication (`Bearer {self.token}`) [src/phone_harness/remote.py:102].
- `User-Agent`: Set to `"phone-harness-cli"` [src/phone_harness/remote.py:25, 102].
- Telemetry headers: Injected via `telemetry.cloud_headers()` [src/phone_harness/remote.py:102-103].
- `Content-Type`: Automatically set to `application/json` when a body payload is attached [src/phone_harness/remote.py:104-105].

*Sources: [src/phone_harness/remote.py:100-130]*

---

## 4. Error Handling and Exception Normalization

Cloud phone errors are propagated from the remote host and translated into appropriate Python exceptions by `_call()` [src/phone_harness/remote.py:111-130]. 

### Exception Flow & Translation
- **Unsupported Operations**: If the remote host indicates an unsupported capability (`err.get("unsupported")`), `_call()` raises an `Unsupported` exception [src/phone_harness/remote.py:117-118].
- **Expired Sessions**: HTTP `404` errors are intercepted and translated into a descriptive `RuntimeError` explaining that the session grant has expired or is gone, guiding the user to check status via `phone-harness cloud` [src/phone_harness/remote.py:119-121].
- **Host Exceptions**: Remote error messages often prepend exception class names (e.g., `RuntimeError:` or `CloudPhoneError:`). Helper functions `_plain_error()` [src/phone_harness/remote.py:45-65] and `_host_error()` [src/phone_harness/remote.py:68-88] strip redundant qualification prefixes to prevent double-printing exception types while preserving custom exception semantics like `CloudPhoneError` [src/phone_harness/remote.py:33-88].
- **Network Failures**: `urllib.error.URLError` is caught and re-raised as a clean `RuntimeError` indicating connectivity failure [src/phone_harness/remote.py:128-129].

*Sources: [src/phone_harness/remote.py:28-130]*

---

## 5. Local Operations vs. Remote Capabilities

While most operations require checking the remote capability manifest (`_known()`), certain administrative bookkeeping operations are entirely handled locally by the client backend without hitting the network [src/phone_harness/remote.py:141-144].

```python
LOCAL_OPS = frozenset({"session.refocus", "session.detail", "focus.probe", "focus.diff"})
```
*Sources: [src/phone_harness/remote.py:144]*

Operations within `LOCAL_OPS` bypass capability checks against the remote host, ensuring screen-independent bookkeeping tasks continue to function even if the device display state is detached [src/phone_harness/remote.py:141-147].

*Sources: [src/phone_harness/remote.py:141-148]*

---

## 6. Specialized Operation Implementation

Certain operations have custom client-side shaping implemented as slot methods rather than generic string dispatches [src/phone_harness/remote.py:152-155].

### Screen Capture (`_screen_capture`)
The `_screen_capture(path=None)` method executes the `screen.capture` remote operation [src/phone_harness/remote.py:159-160]. 
1. If no explicit file `path` is provided, it provisions a secure temporary file using `tempfile.mkstemp` with the prefix `"phone-remote-"` and `.png` suffix [src/phone_harness/remote.py:161-163].
2. It decodes the base64-encoded PNG payload returned in the response dictionary (`r["png_b64"]`) and writes the raw bytes to the file path [src/phone_harness/remote.py:165].
3. It returns a tuple containing the string path to the saved screenshot image and the screen bounds dictionary (`r["bounds"]`) [src/phone_harness/remote.py:166].

*Sources: [src/phone_harness/remote.py:159-166]*

---

# Page: Phone Harness Cloud

# Phone Harness Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup/android.md](setup/android.md)
- [setup/api.md](setup/api.md)
- [setup/cloud.md](setup/cloud.md)
- [setup/ios.md](setup/ios.md)
- [src/phone_harness/cloud.py](src/phone_harness/cloud.py)
- [tests/test_pricing_copy.py](tests/test_pricing_copy.py)

</details>



This page provides a high-level overview of the **Phone Harness Cloud** infrastructure (`src/phone_harness/cloud.py`), which allows agents and developers to provision, allocate, and drive remote cloud-hosted Android emulators and real cloud iPhones without local hardware [setup/cloud.md:3-15](). 

Phone Harness Cloud acts as a bridge between local test runner invocations and remote mobile device infrastructure, handling authentication, persistent session tracking, and execution routing.

For detailed instructions, refer to the child pages:
- [Cloud CLI and Session Lifecycle](#5.1)
- [Authentication and API Keys](#5.2)

---

## Cloud Architecture and Session Routing

The cloud subsystem (`src/phone_harness/cloud.py`) interacts with the central API service (`https://api.phone-harness.com`) [src/phone_harness/cloud.py:66]() to manage sessions. When a cloud session is initiated, the service returns either an `adb` connection endpoint (for Android emulators) or an HTTPS control URL (for cloud iPhones) [src/phone_harness/cloud.py:4-9](). 

The local CLI maintains state in local configuration directories (`auth.json` for credentials and `cloud.json` for active session state) [src/phone_harness/cloud.py:11-14]().

Title: Cloud Session Resolution Flow
```mermaid
graph TD
  A["CLI Command: cloud start"] --> B["src/phone_harness/cloud.py:GET /me"]
  B --> C["Device Catalog: available phones"]
  C --> D["API POST /sessions"]
  D --> E{"Platform Type"}
  E -->|Android| F["adb connect (host:port)"]
  E -->|iPhone| G["HTTPS Control URL (remote.py)"]
  F --> H["State File: cloud.json"]
  G --> H
```
*Sources: [src/phone_harness/cloud.py:4-14](), [setup/cloud.md:31-40]()*

---

## Device Catalog and Billing Models

Phone Harness Cloud hosts two primary device types with distinct operational requirements and billing models [setup/cloud.md:7-15]():

1. **Cloud Android**: Hosted emulators accessed over `adb`. Billed on a per-minute basis (5¢/min) deducted from account credit [setup/cloud.md:12-14](). Requires outbound TCP to the emulator's adb port [setup/cloud.md:13]().
2. **Cloud iPhone**: Real physical iOS devices hosted remotely, driven via an HTTPS control protocol (`remote.py`) [src/phone_harness/cloud.py:7-8]() using a control token [setup/api.md:21-25](). Billed via a flat monthly/annual subscription rather than per-minute usage [setup/cloud.md:14]().

Title: Cloud Billing and Protocol Architecture
```mermaid
graph LR
  subgraph "Client Workspace"
    CL["src/phone_harness/cloud.py"]
    ST["cloud.json"]
    AT["auth.json"]
  end
  subgraph "Cloud Backend"
    API["api.phone-harness.com"]
    CLERK["clerk.phone-harness.com"]
  end
  CL -->|OAuth / Bearer| API
  CLERK -->|Token Issuer| CL
  CL --> ST
  CL --> AT
```
*Sources: [src/phone_harness/cloud.py:11-14](), [src/phone_harness/cloud.py:66-68](), [setup/cloud.md:7-15]()*

---

## Authentication Subsystem

Authentication is handled via two distinct paths depending on the execution context [setup/cloud.md:21-27]():
- **Interactive Login**: Uses an OAuth device authorization grant managed by `_oauth()` and `_form_post()` in `src/phone_harness/cloud.py` [src/phone_harness/cloud.py:148-164](). Tokens are stored securely in `auth.json` with restricted file permissions (`0600`) [src/phone_harness/cloud.py:11-12](), [src/phone_harness/cloud.py:135-146]() and refreshed automatically via `_refresh()` [src/phone_harness/cloud.py:176-187]().
- **CI / Unattended Agents**: Bypasses interactive prompts by utilizing `PHONE_HARNESS_API_KEY` environment variables [src/phone_harness/cloud.py:16-17](), [setup/cloud.md:25-27]().

---

## Child Pages

For granular technical documentation, configuration details, and API references, see the child sections:
- **[Cloud CLI and Session Lifecycle](#5.1)** — Covers session commands (`start`, `stop`, `ls`, `watch`, `use`, `show`), session state files (`cloud.json`), transport distinctions (`adb` vs control links), and error handling (`CloudPhoneError`, `CloudError`).
- **[Authentication and API Keys](#5.2)** — Covers the OAuth device flow, token persistence in `auth.json`, token refreshing mechanisms, and API key provisioning for CI environments.

*Sources: [src/phone_harness/cloud.py:11-60](), [setup/cloud.md:1-48]()*

---

# Page: Cloud CLI and Session Lifecycle

# Cloud CLI and Session Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phone_harness/cloud.py](src/phone_harness/cloud.py)

</details>



This section covers the architecture and implementation of the Phone Harness Cloud CLI and session lifecycle management. It details how the CLI authenticates, discovers, starts, stops, and interacts with remote cloud-hosted Android and iOS devices, handles persistent local state files, bifurcates transport links between `adb` and HTTPS control URLs, and manages errors.

---

## 1. Authentication Stores and State Files

The cloud subsystem relies on two primary configuration and state files stored in the local configuration and state directories:

* **`auth.json`**: Located at `_auth_path()`, this file stores the machine's sign-in tokens (OAuth access and refresh tokens, expiration timestamps, and associated user email) with file permissions restricted to `0600` via `_private()` [src/phone_harness/cloud.py:94-95, src/phone_harness/cloud.py:142-146]().
* **`cloud.json`**: Located at `_state_path()`, this file tracks the currently attached remote session and cached profile ID [src/phone_harness/cloud.py:98-99]().

```
+-------------------------------------------------------------+
| Natural Language: "Sign in / Save Auth Tokens"              |
+-------------------------------------------------------------+
                              |
                              v
+-------------------------------------------------------------+
| Code Entity Space: _save_auth() & _store_tokens()           |
| -> writes config.config_dir() / "auth.json" (chmod 0600)    |
+-------------------------------------------------------------+
                              |
                              v
+-------------------------------------------------------------+
| Natural Language: "Persist Cloud Session State"             |
+-------------------------------------------------------------+
                              |
                              v
+-------------------------------------------------------------+
| Code Entity Space: _save_state() & _load_state()            |
| -> writes config.state_dir() / "cloud.json" (chmod 0600)    |
+-------------------------------------------------------------+
```
**Figure 1**: Natural Language to Code Entity Mapping for Token and State Persistence.

Sources: `src/phone_harness/cloud.py:92-146]()`

---

## 2. CLI Command Surface (`start`, `stop`, `ls`, `watch`, `use`, `show`)

The cloud CLI exposes operations to control the device lifecycle. The module interacts with the cloud control plane (`API = "https://api.phone-harness.com"`) [src/phone_harness/cloud.py:66]() using standard HTTP methods and form/JSON encoding.

* **`start`**: Picks an entry from the account catalog (`GET /me` -> `available`) and requests a session startup. It waits for the device to reach a `ready` state (with a timeout dictated by `READY_WAIT`) [src/phone_harness/cloud.py:3-9, src/phone_harness/cloud.py:39]().
* **`stop`**: Terminates the active session and allows profile states to save (`SAVE_WAIT`) [src/phone_harness/cloud.py:38]().
* **`ls`**: Lists available cloud phone profiles and active sessions.
* **`watch`**: Streams session status, telemetry, and remaining time (warning when dropping below `LOW_TIME`) [src/phone_harness/cloud.py:40]().
* **`use`**: Binds an existing active session ID to the local `cloud.json` state file.
* **`show`**: Displays current session metadata, link parameters, and expiration details.

Sources: `src/phone_harness/cloud.py:1-44]()`

---

## 3. Session Links: ADB vs. Control Links

Once a session is established, the service returns a session payload containing a single driving link. The CLI branches execution paths based on the nature of this link rather than the underlying hardware platform [src/phone_harness/cloud.py:5-9]():

1. **Android Devices (ADB Link)**: An Android phone exposes an `adb` connection string at `host:port`. The local environment executes `adb connect` and handles device unlock routines over the shell [src/phone_harness/cloud.py:6]().
2. **Cloud iOS / Screen-Mirroring Devices (Control Link)**: Devices without a direct shell or adb daemon interface carry a secure HTTPS control URL. These are driven remotely via the control protocol implemented in `remote.py` [src/phone_harness/cloud.py:7-8]().

```
+-------------------------------------------------------------+
| Natural Language: "Acquire Cloud Session Link"              |
+-------------------------------------------------------------+
                              |
                              v
+-------------------------------------------------------------+
| Code Entity Space: cloud.py Session Initialization          |
| -> Inspects session payload for transport type              |
+-------------------------------------------------------------+
             /                                   \
            / (Android)                           \ (iOS / No Shell)
           v                                       v
+-------------------------+             +-------------------------+
| Code Entity Space:      |             | Code Entity Space:      |
| adb connect (host:port) |             | remote.py HTTPS ops     |
+-------------------------+             +-------------------------+
```
**Figure 2**: Transport Link Selection Flow.

Sources: `src/phone_harness/cloud.py:1-10]()`

---

## 4. Error Handling and Exceptions

To prevent scripts from falling back silently to unintended local devices when a cloud operation fails, explicit exception handling is enforced:

* **`CloudPhoneError`**: Raised when a cloud phone is attached but cannot be driven (e.g., unreadable state files, connection failure). Callers must surface this error explicitly rather than returning `None` [src/phone_harness/cloud.py:45-50, src/phone_harness/cloud.py:102-127]().
* **`CloudError`**: A wrapper for non-2xx HTTP responses from the cloud API. It captures the HTTP `status`, raw JSON body dictionary, error `code`, and response `headers` [src/phone_harness/cloud.py:53-60]().

```
+-------------------------------------------------------------+
| Natural Language: "Handle API or State Errors"              |
+-------------------------------------------------------------+
                              |
                              v
+-------------------------------------------------------------+
| Code Entity Space: CloudError & CloudPhoneError             |
| -> CloudError(RuntimeError) parses HTTP status & error body |
| -> CloudPhoneError halts fallback on unreadable state       |
+-------------------------------------------------------------+
```
**Figure 3**: Error Propagation Model.

Sources: `src/phone_harness/cloud.py:45-60, src/phone_harness/cloud.py:102-127]()`

---

# Page: Authentication and API Keys

# Authentication and API Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup/android.md](setup/android.md)
- [setup/api.md](setup/api.md)
- [setup/cloud.md](setup/cloud.md)
- [setup/ios.md](setup/ios.md)
- [src/phone_harness/cloud.py](src/phone_harness/cloud.py)
- [tests/test_pricing_copy.py](tests/test_pricing_copy.py)

</details>



This page details the authentication architecture for Phone Harness Cloud. It covers the interactive OAuth device authorization grant flow, token lifecycle management, local security configurations for `auth.json`, and unattended authentication mechanisms using `PHONE_HARNESS_API_KEY` for CI environments.

---

## 1. Interactive OAuth Sign-In and Device Authorization

Phone Harness Cloud relies on an OAuth-based sign-in flow tailored for CLI usage. Instead of asking users to input credentials or paste tokens directly, the CLI interacts with an OAuth issuer (`clerk.phone-harness.com`) using a public client ID (`Fu2QHJcGewhL7uKh`) [src/phone_harness/cloud.py:68-69] to execute the authentication flow.

When a user initiates sign-in, the CLI communicates with the OAuth provider via form-urlencoded HTTP POST requests handled by `_form_post()` [src/phone_harness/cloud.py:152-164]. Tokens returned by the authentication server are captured and persisted securely.

### Authentication Code Entity Mapping

The following diagram bridges the high-level authentication user action space to the underlying Python functions implemented in `src/phone_harness/cloud.py`.

```mermaid
graph TD
    sub5 ["User Login Command"] -->|"_oauth()"| sub6["src/phone_harness/cloud.py:148"]
    sub6 -->|"_form_post()"| sub7["src/phone_harness/cloud.py:152"]
    sub7 -->|"HTTP POST /oauth/token"| sub8["clerk.phone-harness.com"]
    sub8 -->|"Token Response"| sub9["_store_tokens()"]
    sub9 -->|"src/phone_harness/cloud.py:166"| sub10["_save_auth()"]
    sub10 -->|"Write 0600 file"| sub11["auth.json"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Mapping natural language login actions to code entities in `cloud.py`.*

Sources: `src/phone_harness/cloud.py:68-174`, `setup/cloud.md:19-28`

---

## 2. Token Lifecycle and `auth.json` Permissions

Tokens acquired during authentication are stored locally within the user's configuration directory [src/phone_harness/cloud.py:94-95]. 

### Storage and File Security
The state of the current session and credentials are saved to `auth.json`. Because these files contain sensitive credentials, `_private()` [src/phone_harness/cloud.py:135-139] applies strict POSIX file permissions (`0o600`) to ensure that only the owner can read or write the file.

```python
def _private(path):
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
```
*Reference: [src/phone_harness/cloud.py:135-139]*

### Token Refresh Mechanics
Access tokens have limited lifetimes. When an access token expires, `_refresh(record)` [src/phone_harness/cloud.py:176-187] inspects the stored `refresh_token` and requests a new token payload from the issuer. 

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Bearer as "_bearer()"
    persistence as "auth.json"
    participant Refresh as "_refresh()"
    participant API as "clerk.phone-harness.com"

    User->>Bearer: "Request API Access"
    Bearer->>persistence: "Read auth.json token data"
    alt Token Expired / Refresh Needed
        Bearer->>Refresh: "Pass refresh_token"
        Refresh->>API: "POST /oauth/token (grant_type=refresh_token)"
        API-->>Refresh: "Return new access_token & refresh_token"
        Refresh->>persistence: "_store_tokens() updates auth.json"
    end
    Bearer-->>User: "Return valid access_token"
```
*Figure 2: Sequence of token validation and background refresh.*

Sources: `src/phone_harness/cloud.py:94-187`

---

## 3. Unattended Authentication and CI API Keys

For continuous integration (CI) environments or automated agents where no user is present to interact with a browser, interactive OAuth is bypassed [setup/cloud.md:25-27].

### Environment Variable Override
Instead of loading tokens from `auth.json`, the client inspects the environment:
- If `PHONE_HARNESS_API_KEY` is present, it is used directly as a bearer token for all API requests [setup/api.md:6-11].
- API keys are minted via the CLI interface (`phone-harness cloud keys create LABEL`) on an authenticated machine [setup/cloud.md:25-27].

Sources: `src/phone_harness/cloud.py:16-17`, `setup/cloud.md:25-28`, `setup/api.md:6-11`

---

# Page: Agent Integrations

# Agent Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [integrations/hermes/README.md](integrations/hermes/README.md)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)

</details>



This page provides a high-level overview of how external AI agents and conversational platforms consume `phone-harness`. By standardizing on dynamic Python script execution via a unified tool interface (`phone_exec`), different agent systems can interact with local and cloud mobile devices safely, governed by configurable execution hooks, approval flows, and structured skill definitions.

For deep technical details, installation flows, and configuration parameters, see the child pages:
- [Hermes Plugin](#6.1)
- [OpenClaw Plugin](#6.2)
- [Skill Document and Agent Workspace](#6.3)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt: \"Check my weather app\""] --> B["Agent Model Reasoning"]
    end

    subgraph "Code Entity Space"
        B -->|Calls Tool| C["phone_exec(code)"]
        C --> D["phone_harness.run module"]
        D --> E["ensure_device()"]
        D --> F["open_app(\"Weather\")"]
        D --> G["screen() / tap()"]
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
```
Sources: `integrations/hermes/README.md:5-9`, `integrations/openclaw/README.md:3-7`

---

## 6.1 Hermes Plugin

The Hermes integration provides a native plugin for the [NousResearch Hermes Agent](https://github.com/NousResearch/hermes-agent) framework `integrations/hermes/README.md:1-9`. It exposes the `phone_exec` tool, allowing the language model to write and execute short Python scripts containing pre-imported `phone-harness` helpers `integrations/hermes/README.md:5-8`. 

The plugin handles environment sandboxing, secure process termination, user approvals (`pre_tool_call` hooks), and optional heuristic auto-running for phone-only scripts `integrations/hermes/README.md:50-91`. Telemetry and agent workspaces are managed dynamically based on session settings and environment variables like `PH_AGENT_WORKSPACE` `integrations/hermes/README.md:58-81`.

For detailed coverage of the Hermes plugin manifest (`plugin.yaml`), `__init__.py` wiring, installation procedures, and test setups, see [Hermes Plugin](#6.1).

Sources: `integrations/hermes/README.md:1-103`

---

## 6.2 OpenClaw Plugin

The OpenClaw integration packages `phone-harness` for the OpenClaw gateway ecosystem `integrations/openclaw/README.md:1-7`. It registers the `phone_exec` tool across permitted tool profiles (`coding`, `full`, or custom configurations) while keeping messaging bots and sandboxed sessions restricted `integrations/openclaw/README.md:55-62`.

The OpenClaw plugin incorporates rigorous pre-execution approvals via control UI prompts, script-length validations, strict credential stripping from environment variables, and advanced process-tree termination routines to clean up lingering background processes upon timeout or cancellation `integrations/openclaw/README.md:64-135`.

For complete details on `phone-exec.ts`, approval workflows, classifier heuristics (`classifier.py`), skill packaging scripts, and build processes, see [OpenClaw Plugin](#6.2).

Sources: `integrations/openclaw/README.md:1-135`

---

## 6.3 Skill Document and Agent Workspace

To instruct models on how to drive phone screens effectively, `phone-harness` relies on a root-level `SKILL.md` document [SKILL.md:1-12]. This skill document exposes the system prompt frontmatter, supported device modes (personal iPhone, local Android, cloud instances), and a comprehensive function catalog of helper APIs (`ensure_device()`, `screen()`, `tap()`, `scroll()`, etc.) [SKILL.md:1-72].

When agents initialize, they provision an agent workspace directory (typically controlled via `PH_AGENT_WORKSPACE`) which copies over default helper extensions like `agent_helpers.py` if not already present `integrations/hermes/README.md:77-81`, `integrations/openclaw/README.md:105-106`.

For in-depth documentation on `SKILL.md` syntax, agent workspace registration, and custom helper behaviors, see [Skill Document and Agent Workspace](#6.3).

Sources: `SKILL.md:1-72`, `integrations/hermes/README.md:77-81`, `integrations/openclaw/README.md:105-106`

---

# Page: Hermes Plugin

# Hermes Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/hermes/README.md](integrations/hermes/README.md)
- [integrations/hermes/__init__.py](integrations/hermes/__init__.py)
- [integrations/hermes/plugin.yaml](integrations/hermes/plugin.yaml)
- [tests/test_hermes_plugin.py](tests/test_hermes_plugin.py)

</details>



## Purpose and Scope
This page details the implementation, configuration, and testing of the `phone-harness` plugin for the [Hermes Agent](https://github.com/NousResearch/hermes-agent). The plugin integrates phone automation into Hermes via a single tool, `phone_exec`, enabling LLMs to drive real mobile devices using Python scripts. Topics covered include the plugin manifest (`plugin.yaml`), module wiring and execution pipeline (`__init__.py`), the AST-based approval gate, installation flows, and the test suite (`test_hermes_plugin.py`).

Sources: [integrations/hermes/README.md:1-24](), [integrations/hermes/__init__.py:1-17]()

---

## 1. Plugin Manifest & Configuration (`plugin.yaml`)
The plugin metadata and integration bindings are declared in `integrations/hermes/plugin.yaml`. This file defines the toolsets exposed to Hermes, required Hermes versions, external Python dependencies, and user-configurable settings.

- **Name and Version**: Identifies the plugin as `phone-harness` version `0.1.0` under manifest version `2` [integrations/hermes/plugin.yaml:1-3]().
- **Exposed Hooks & Tools**: Declares support for `phone_exec` and the `pre_tool_call` hook [integrations/hermes/plugin.yaml:9-12]().
- **Python Dependencies**: Automatically pulls `phone-harness==0.3.3` into the Hermes environment [integrations/hermes/plugin.yaml:14-15]().
- **Configuration Schema**: Exposes `classifier_auto_run` (boolean, default `false`) to optionally bypass prompts for scripts deemed phone-only by the heuristic classifier [integrations/hermes/plugin.yaml:16-25]().

Sources: [integrations/hermes/plugin.yaml:1-25]()

---

## 2. Module Wiring and Core Tool (`__init__.py`)
The plugin entry point `integrations/hermes/__init__.py` registers the `phone_exec` tool schema, manages concurrent access locks, and handles script execution and response formatting.

- **Tool Schema**: Defined in `SCHEMA`, exposing a `code` parameter (Python script using pre-imported helpers) and an optional `timeout_s` (default `300` seconds) [integrations/hermes/__init__.py:56-74]().
- **Concurrency Control**: Subagents inside the Hermes process take turns driving the phone using a threading lock `_THREAD_LOCK` with a 120-second wait limit [integrations/hermes/__init__.py:39-43]().
- **Execution Pipeline**: Spawns a fresh interpreter process running the script via stdin, injecting `PH_AGENT_WORKSPACE` and `PH_CLIENT=hermes` into the child environment [integrations/hermes/README.md:92-93]().
- **Screenshot Handling**: Detects absolute PNG, JPEG, or WebP paths printed in stdout during execution and attaches them as multimodal tool results when the model supports image viewing [integrations/hermes/README.md:95-100]().

```mermaid
title "Phone-Exec Execution Flow"
graph TD
    A["ModelCall"] -->|Calls| B["phone_exec(code, timeout_s)"]
    B -->|Triggers| C["pre_tool_call"]
    C -->|Acquires| D["_THREAD_LOCK"]
    D -->|Pipes to| E["_command"]
    E -->|Executes Python| F["ChildProcess"]
    F -->|Stdout/Stderr/PNG| G["ParseOutput"]
    G -->|Attach Image| H["MultimodalResult"]
```
Sources: [integrations/hermes/README.md:83-103](), [integrations/hermes/__init__.py:35-74]()

---

## 3. Safety and the Approval Gate
To ensure user safety, every `phone_exec` call passes through an approval mechanism governed by the `pre_tool_call` hook.

- **Interactive Prompts**: By default, every script execution requires explicit user consent via the `pre_tool_call` hook returning an approval directive with `rule_key` set to `phone_exec` [integrations/hermes/__init__.py:10-11]().
- **Classifier Auto-Run**: If `classifier_auto_run` is enabled (via `plugin.yaml` or `PHONE_HARNESS_CLASSIFIER_AUTO_RUN`), scripts classified as "phone-only" skip the prompt [integrations/hermes/README.md:50-57]().
- **AST Safety Analysis**: The plugin uses `_name_kinds()` to walk the abstract syntax tree of the provided code [integrations/hermes/__init__.py:125-135](). It checks for forbidden imports outside `SAFE_MODULES` (`phone_harness.helpers`) and dangerous builtin calls (`RISKY_CALLS` such as `open`, `exec`, `eval`, `shell`, `push_file`) [integrations/hermes/__init__.py:84-89]().

```mermaid
title "AST Safety Classifier Inspection"
graph TD
    A["ScriptCode"] -->|Parsed by| B["ast.walk(tree)"]
    B -->|Extracts Names| C["_name_kinds(tree)"]
    C -->|Validates Imports| D["SAFE_MODULES"]
    C -->|Checks Calls| E["RISKY_CALLS"]
    D -->|Contains Disallowed| F["PromptUser"]
    E -->|Contains Risky| F["PromptUser"]
    D -->|Only phone_harness.helpers| G["AutoRunAllowed"]
```
Sources: [integrations/hermes/__init__.py:76-155](), [tests/test_hermes_plugin.py:158-168]()

---

## 4. Installation Flow & Runtime Environment
The plugin is installed and managed directly within the Hermes ecosystem.

- **Installation Command**: Users install the integration via `hermes plugins install phone-harness/phone-harness/integrations/hermes` [integrations/hermes/README.md:25-29]().
- **Dependency Isolation**: Hermes installs the `phone-harness` package into its dedicated environment, independent of any global `phone-harness` binary on `PATH` [integrations/hermes/README.md:31-37]().
- **Agent Workspace**: Defaults to `agent-workspace` inside Hermes's plugin data directory (or overridden via `PH_AGENT_WORKSPACE`), copying packaged defaults for `agent_helpers.py` if missing [integrations/hermes/README.md:77-81]().

Sources: [integrations/hermes/README.md:25-47](), [integrations/hermes/README.md:77-82]()

---

## 5. Test Suite & Verification (`test_hermes_plugin.py`)
The Hermes plugin is thoroughly tested in an isolated environment without requiring a real physical phone or an active Hermes desktop installation.

- **Dynamic Loading**: `tests/test_hermes_plugin.py` loads `integrations/hermes/__init__.py` dynamically by path using `importlib.util` [tests/test_hermes_plugin.py:31-36]().
- **Mock Context**: Utilizes `FakeCtx` to simulate Hermes's `PluginContext`, capturing tool registrations, hooks, and skill mappings [tests/test_hermes_plugin.py:39-58]().
- **Plumbing Verification**: The test suite replaces the execution command with a lightweight Python stub to validate environment isolation, concurrent locking behaviors, timeout enforcement, and AST classifier rule parsing [tests/test_hermes_plugin.py:3-8]().

Sources: [tests/test_hermes_plugin.py:1-71]()

---

# Page: OpenClaw Plugin

# OpenClaw Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/openclaw/classifier.py](integrations/openclaw/classifier.py)
- [integrations/openclaw/openclaw.plugin.json](integrations/openclaw/openclaw.plugin.json)
- [integrations/openclaw/package.json](integrations/openclaw/package.json)
- [integrations/openclaw/scripts/build-skill.mjs](integrations/openclaw/scripts/build-skill.mjs)
- [integrations/openclaw/src/approval.ts](integrations/openclaw/src/approval.ts)
- [integrations/openclaw/src/index.ts](integrations/openclaw/src/index.ts)
- [integrations/openclaw/src/phone-exec.ts](integrations/openclaw/src/phone-exec.ts)
- [tests/test_openclaw_plugin.py](tests/test_openclaw_plugin.py)

</details>



The purpose and scope of this page is to detail the implementation, data flow, architecture, and configuration of the OpenClaw plugin for `phone-harness`, residing under `integrations/openclaw/`. It acts as a native TypeScript-based bridge connecting OpenClaw's tool ecosystem with the Python-based `phone-harness` runner via `uvx` [integrations/openclaw/src/phone-exec.ts:36-51]().

---

## 1. Plugin Architecture & Module Layout

The OpenClaw plugin consists of a TypeScript entry point (`index.ts`), an execution engine (`phone-exec.ts`), a security approval gate (`approval.ts`), a static safety AST analyzer (`classifier.py`), and a skill build packaging script (`build-skill.mjs`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["OpenClaw Agent Model"]
    end

    subgraph "Code Entity Space - TypeScript Plugin"
        Entry["integrations/openclaw/src/index.ts"] -->|registers tool| Tool["phone_exec Tool"]
        Tool --> Gate["integrations/openclaw/src/approval.ts"]
        Gate --> Classifier["integrations/openclaw/classifier.py"]
        Gate -->|user approved| Runner["integrations/openclaw/src/phone-exec.ts"]
    end

    subgraph "Execution Space"
        Runner -->|spawns via uvx| UVX["uvx --from phone-harness==version"]
        UVX --> Python["Python Interpreter & phone_harness.helpers"]
    end

    Agent -->|"calls tool phone_exec(code, timeout_s)"| Entry
```
*Sources: [integrations/openclaw/src/index.ts:66-112](), [integrations/openclaw/src/approval.ts:91-129](), [integrations/openclaw/src/phone-exec.ts:46-51]()*

---

## 2. Tool Execution Pipeline (`phone-exec.ts`)

The core execution contract is handled by `phoneExec` in `integrations/openclaw/src/phone-exec.ts`, which safely transfers a Python script via stdin to a pinned ephemeral `phone-harness` environment managed by `uvx`.

```mermaid
graph TD
    A["phoneExec(params, options)"] --> B["PhoneLock.acquire()"]
    B -->|Acquired| C["childEnv(base, workspace)"]
    C --> D["Spawn pinnedCommand() via uvx"]
    D --> E["Write script code to stdin"]
    E --> F["Capture stdout, stderr & exit code"]
    F --> G["Find/Save screenshot if generated"]
    G --> H["PhoneLock.release()"]
    H --> I["Return result / failure payload"]
```
*Sources: [integrations/openclaw/src/phone-exec.ts:46-51](), [integrations/openclaw/src/phone-exec.ts:73-86](), [integrations/openclaw/src/phone-exec.ts:91-124]()*

### Key Mechanics and Safety Protections:
- **Environment Scrubbing (`childEnv`)**: Removes credentials (matching regex patterns for `API_KEY`, `TOKEN`, `SECRET`, `PASSWORD`, etc.) and `OPENCLAW_*` vars from the execution context while preserving `PHONE_HARNESS_*` variables [integrations/openclaw/src/phone-exec.ts:56-86]().
- **Single-Flight Lock (`PhoneLock`)**: Ensures that only one script drives the phone at a time across concurrent subagents within the Gateway process [integrations/openclaw/src/phone-exec.ts:91-124]().
- **Process Cleanup**: Tracks spawned processes via a distinct runtime marker (`PH_OPENCLAW_RUN`), ensuring abandoned processes, process groups, and detached child chains are robustly cleaned up upon timeout or cancellation [integrations/openclaw/src/phone-exec.ts:138-159]().

---

## 3. Approval Gate & Security Controls (`approval.ts`)

The approval gate (`createApprovalGate`) intercepts every invocation of `phone_exec` before execution [integrations/openclaw/src/approval.ts:91-129](). 

- **Ownership Checks**: Refuses requests where `context.senderIsOwner` is explicitly `false` [integrations/openclaw/src/approval.ts:96]().
- **Prompt Size Limit**: The entire code script is displayed in the prompt. If the code exceeds `DESCRIPTION_LIMIT` (512 characters minus prefix length), it is immediately blocked with an explanatory error, preventing hidden payloads [integrations/openclaw/src/approval.ts:23-26], [integrations/openclaw/src/approval.ts:75-89].
- **Session Memoization**: "Allow always" decisions are cached per-session (`sessionKey` / `sessionId`), requiring re-authorization on Gateway restarts or new conversations [integrations/openclaw/src/approval.ts:97-99], [integrations/openclaw/src/approval.ts:123-125].

---

## 4. Static Classifier Analysis (`classifier.py`)

When `classifierAutoRun` is enabled, scripts are statically analyzed using an Abstract Syntax Tree (AST) parser in `classifier.py` before prompting [integrations/openclaw/src/approval.ts:101-114](), [integrations/openclaw/classifier.py:1-9].

```mermaid
graph TD
    A["classifyWithPython(script, env)"] --> B["Spawn python -I classifier.py"]
    B --> C["ast.parse(code) via stdin"]
    C --> D["_name_kinds(tree)"]
    D --> E{Allowed Imports & Safe Calls?}
    E -->|Only phone_harness.helpers| F["Returns reason: null (Auto-run permitted)"]
    E -->|Risky calls / Host names / File IO| G["Returns reason: description of risk"]
```
*Sources: [integrations/openclaw/src/approval.ts:131-163](), [integrations/openclaw/classifier.py:17-30](), [integrations/openclaw/classifier.py:155-167]()*

---

## 5. Build Script & Packaging (`build-skill.mjs`)

The skill build script `integrations/openclaw/scripts/build-skill.mjs` synchronizes the repository's root `SKILL.md` into the OpenClaw plugin layout (`integrations/openclaw/skills/phone-harness/SKILL.md`) [integrations/openclaw/scripts/build-skill.mjs:1-19](). 

- Automatically injects the pinned `PHONE_HARNESS_VERSION` found in `phone-exec.ts` into CLI install snippets within the markdown instructions [integrations/openclaw/scripts/build-skill.mjs:14-18], [integrations/openclaw/scripts/build-skill.mjs:70-72].
- Configures OpenClaw frontmatter requirements, including required binary checks (`uv`) and optional metadata extensions [integrations/openclaw/scripts/build-skill.mjs:19-49].

Sources:
- `integrations/openclaw/package.json`
- `tests/test_openclaw_plugin.py`
- `integrations/openclaw/src/phone-exec.ts`
- `integrations/openclaw/src/approval.ts`
- `integrations/openclaw/src/index.ts`
- `integrations/openclaw/openclaw.plugin.json`
- `integrations/openclaw/classifier.py`
- `integrations/openclaw/scripts/build-skill.mjs`

---

# Page: Skill Document and Agent Workspace

# Skill Document and Agent Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [agent-workspace/agent_helpers.py](agent-workspace/agent_helpers.py)
- [phone-harness](phone-harness)
- [src/phone_harness/__init__.py](src/phone_harness/__init__.py)
- [tests/support/sitecustomize.py](tests/support/sitecustomize.py)
- [tests/test_skill.py](tests/test_skill.py)

</details>



## Overview and Scope

This page covers the technical architecture of `SKILL.md`, how the skill documentation is packaged, tested, and exposed via the CLI, and how the agent workspace allows runtime extension through `agent-workspace/agent_helpers.py`. The skill document acts as the core instruction and API reference manual consumed by AI agents, mapping natural language objectives to Python execution routines within `phone-harness`.

Sources: [SKILL.md:1-15](), [agent-workspace/agent_helpers.py:1-7]()

---

## 1. SKILL.md Architecture and Contents

The `SKILL.md` file defines the operating manual for external agents. It is structured into three primary domains:
1. **Frontmatter and Metadata**: Provides a brief description of the tool's capability across iOS, Android, and cloud devices [SKILL.md:1-4]().
2. **Setup and Mode Selection**: Outlines the matrix of supported modes (Personal iPhone via Mirroring, Android via adb, Cloud iPhone, Cloud Android) and hardware/software prerequisites [SKILL.md:16-36]().
3. **Core Helpers Catalog**: Enumerates every available Python helper function exposed by `phone_harness.helpers`, detailing parameters and expected behavior [SKILL.md:37-72]().

```mermaid
graph TD
    sub5["SKILL.md"] -->|Describes| sub6["Core Helpers"]
    sub6 -->|Maps To| sub7["phone_harness.helpers.screen()"]
    sub6 -->|Maps To| sub8["phone_harness.helpers.tap()"]
    sub6 -->|Maps To| sub9["phone_harness.helpers.scroll()"]
    sub10["Agent Prompt"] -->|Reads| sub5
    sub10 -->|Executes Python| sub7
```
*Figure 1: Mapping natural language instructions in `SKILL.md` to `phone_harness.helpers` functions.*

Sources: [SKILL.md:1-72](), [src/phone_harness/__init__.py:1-1]()

---

## 2. Packaging and Registration of the Skill Document

The skill document is embedded and accessed programmatically by the CLI interface through `phone_harness.run` (utilizing `_skill_text()`) [tests/test_skill.py:12-16](). 

Because execution environments can vary widely (such as Windows CIs defaulting to restricted code pages like `cp1252`), the skill printing pipeline includes robust encoding fallbacks via `_write_utf8()` to prevent Unicode serialization errors on stdout [tests/test_skill.py:1-61]().

```mermaid
graph TD
    sub11["phone-harness skill"] -->|Invokes| sub12["phone_harness.run._skill_text()"]
    sub12 -->|Reads| sub13["SKILL.md"]
    sub12 -->|Safely Encodes| sub14["_write_utf8()"]
    sub14 -->|Handles CP1252/UTF-8| sub15["System Stdout"]
```
*Figure 2: Execution pipeline for rendering the skill documentation.*

Sources: [tests/test_skill.py:1-61](), [SKILL.md:1-97]()

---

## 3. Agent Workspace and `agent_helpers.py` Customization

The agent workspace (`agent-workspace/agent_helpers.py`) serves as an extensible container for task-specific primitives [agent-workspace/agent_helpers.py:1-7](). Core helpers from `phone_harness.helpers` load this file dynamically at import time. Functions defined here become immediately available in `phone-harness` scripts alongside core framework helpers [agent-workspace/agent_helpers.py:1-7]().

A typical customization demonstrated in `agent_helpers.py` is `tap_icon(label, index=0)`, which bridges high-level semantic intents (tapping a home screen icon) with low-level coordinate adjustments derived from empirical UI discoveries (e.g., tapping 35 points above the text label to trigger an app launch) [agent-workspace/agent_helpers.py:9-22]().

```mermaid
graph TD
    sub16["phone_harness.helpers"] -->|Imports at Runtime| sub17["agent-workspace/agent_helpers.py"]
    sub17 -->|Defines Custom Logic| sub18["tap_icon()"]
    sub18 -->|Calls Core Helpers| sub19["phone_harness.helpers.find_text()"]
    sub18 -->|Calls Core Helpers| sub20["phone_harness.helpers.tap()"]
```
*Figure 3: Runtime loading and integration of `agent_helpers.py` extensions with core framework helpers.*

Sources: [agent-workspace/agent_helpers.py:1-22]()

---

# Page: Development, Testing and Release

# Development, Testing and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [pyproject.toml](pyproject.toml)
- [src/phone_harness/admin.py](src/phone_harness/admin.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the contributor workflow for `phone-harness`, focusing on validation, diagnostic tooling, testing infrastructure, and packaging pipelines. It serves as a parent guide connecting core contribution practices to detailed child pages.

For deep technical specifications on testing, fakes, and harness mocks, see [Test Suite and Fakes](#7.1). For details on build configurations, Hatchling targets, and OIDC PyPI publishing, see [Packaging and CI/CD](#7.2).

Sources: `[pyproject.toml:1-53]()`, `[.github/workflows/ci.yml:1-68]()`, `[src/phone_harness/admin.py:1-45]()`

---

## Contributor Validation and Diagnostics
Local development and environment validation are managed through the diagnostic ladder implemented in `src/phone_harness/admin.py`. When developers run `--doctor`, the harness evaluates system dependencies, permissions, and active device sessions depending on the target platform (`ios` or `android`).

The function `run_doctor()` [src/phone_harness/admin.py:23-37]() acts as the entry point, routing execution to `_doctor_ios()` [src/phone_harness/admin.py:69-129]() or `_doctor_android()` [src/phone_harness/admin.py:138-168](). Individual checks use `_check()` [src/phone_harness/admin.py:11-17]() to record diagnostic outcomes and flag fatal issues against a global failure list.

```mermaid
graph TD
    UserCLI["phone-harness --doctor"] --> RunDoctor["run_doctor() in admin.py"]
    RunDoctor --> PlatformCheck{Platform?}
    PlatformCheck -->|iOS| DoctorIOS["_doctor_ios()"]
    PlatformCheck -->|Android| DoctorAndroid["_doctor_android()"]
    DoctorIOS --> PyObjCCheck["Quartz, Vision, AppKit checks"]
    DoctorIOS --> PermCheck["AXIsProcessTrusted() & Screen Recording"]
    DoctorIOS --> MirrorCheck["mirror.find_window()"]
    DoctorAndroid --> ADBCheck["shutil.which(adb)"]
    DoctorAndroid --> PhoneState["android.Android().send('session.state')"]
```
*Diagram 1: Diagnostic Execution Routing from CLI Entry to Code Entities*

Sources: `[src/phone_harness/admin.py:11-168]()`

---

## Test Suite and Fakes Overview
The testing architecture validates system behavior across Linux, macOS, and Windows without requiring dedicated physical devices in all CI pipelines. Unit tests rely on fake server implementations (`FakeCloud`, `FakeControl`, `FakePostHog`), stubbed adb execution scripts, and mock transport contracts.

For details on pytest layout, conftest fixtures, network watchers, browser recorders, and mock backends, see [Test Suite and Fakes](#7.1).

Sources: `[.github/workflows/ci.yml:32-68]()`

---

## Packaging, CI/CD, and Release Workflow
Package distribution is defined via `pyproject.toml` using the `hatchling` build backend [pyproject.toml:37-39](). Hatchling targets manage wheel generation, sdist inclusions, and package layouts, explicitly bundling assets such as `SKILL.md` and `agent_helpers.py` directly into the package structure [pyproject.toml:41-53]().

Continuous Integration is enforced via GitHub Actions (`.github/workflows/ci.yml`), which executes OS-matrix builds, plugin typechecking, CLI smoke tests, and framework-isolation checks [.github/workflows/ci.yml:1-68](). Releases are finalized through OIDC trusted publishing in `.github/workflows/publish.yml` [,.github/workflows/publish.yml:1-38]().

```mermaid
graph TD
    GitTag["Git Push Tag [0-9].[0-9].[0-9]"] --> CIWorkflow["publish.yml"]
    CIWorkflow --> BuildJob["build job: python -m build"]
    BuildJob --> VersionCheck["Verify pyproject.toml version match"]
    VersionCheck --> ArtifactUpload["upload-artifact: dist/"]
    ArtifactUpload --> PublishJob["publish job: environment pypi"]
    PublishJob --> OIDCAuth["PyPI OIDC Token Exchange"]
    OIDCAuth --> PyPIPublish["pypa/gh-action-pypi-publish"]
```
*Diagram 2: Release Pipeline and Trusted Publishing Flow*

For detailed specifications on Hatchling build configurations, sdist include filters, CI matrix strategies, and OIDC publisher configurations, see [Packaging and CI/CD](#7.2).

Sources: `[pyproject.toml:1-54]`, `[.github/workflows/publish.yml:1-37]()`, `[.github/workflows/ci.yml:1-68]()`

---

# Page: Test Suite and Fakes

# Test Suite and Fakes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/support/browser_recorder.py](tests/support/browser_recorder.py)
- [tests/support/network_watch/sitecustomize.py](tests/support/network_watch/sitecustomize.py)
- [tests/test_backend_contract.py](tests/test_backend_contract.py)
- [tests/test_cloud.py](tests/test_cloud.py)

</details>



The `phone-harness` test suite is designed to run unit, integration, and contract tests locally without requiring physical mobile devices, real cloud infrastructure, or external network connectivity. This page documents the layout of the test suite, the implementation of mock servers (`FakeCloud`), embedded adb mocks (`FAKE_ADB`), network audit hooks (`sitecustomize.py`), browser recording (`browser_recorder.py`), and backend contract verification (`test_backend_contract.py`).

---

## 1. Test Suite Layout and Pytest Configuration

The testing framework uses `pytest` alongside standard `unittest` discovery. Pytest configuration is centralized in `tests/conftest.py`, which automatically injects support directories into `sys.path`, installs the browser recorder, and establishes safety fixtures.

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["tests/conftest.py"] -->|Installs| B["tests/support/browser_recorder.py"]
        A -->|Prepends| C["tests/support"]
        D["tests/test_cloud.py"] -->|Imports| B
        E["tests/test_backend_contract.py"] -->|Parses AST| F["src/phone_harness/helpers.py"]
        G["tests/support/network_watch/sitecustomize.py"] -->|Audits via| H["sys.addaudithook"]
    end
```

`tests/conftest.py` defines an automatic fixture `block_real_browser` that wraps browser opening functions to ensure tests never open active browser windows during OAuth authentication flows [tests/conftest.py:17-22]().

Sources: [tests/conftest.py:1-22](), [tests/support/browser_recorder.py:1-68]()

---

## 2. Fake Cloud and Adb Infrastructure

To test CLI commands interacting with cloud infrastructure and device states without network access, `tests/test_cloud.py` runs an in-process HTTP server implementing the cloud API contract, combined with a mock adb shell script.

```mermaid
graph TD
    subcode["Code Entity Space"]
        CLI["phone_harness.cloud"] -->|HTTP Request| FC["FakeCloud (BaseHTTPRequestHandler)"]
        FC -->|Intercepts| OAuth["/oauth/device_authorization"]
        FC -->|Intercepts| Sessions["POST /sessions"]
        CLI -->|Executes| FAKE_ADB["FAKE_ADB shell script"]
        FAKE_ADB -->|Manages State| StateFile["connected / unlocked files"]
    end
```

### FakeCloud Implementation
`FakeCloud` inherits from `http.server.BaseHTTPRequestHandler` [tests/test_cloud.py:72]() and maintains internal state for sessions, user profiles, authentication tokens, and request logs [tests/test_cloud.py:73-81](). It handles:
- OAuth device authorization grants and token polling [tests/test_cloud.py:82-105]().
- Token validation against a set of valid tokens [tests/test_cloud.py:126-127]().
- Account catalog retrieval via `_fake_catalog` and session resolution via `_fake_resolve` [tests/test_cloud.py:47-70](), [tests/test_cloud.py:131-143]().

### Fake ADB Shell (`FAKE_ADB`)
`tests/test_cloud.py` defines a POSIX shell script `FAKE_ADB` that simulates an Android Debug Bridge binary [tests/test_cloud.py:29-44](). It records all command-line arguments to an `adb.log` file [tests/test_cloud.py:32](), tracks connection state via a `connected` marker file [tests/test_cloud.py:35-36](), and implements a lock/unlock mechanism where `shell unlock ph_code` creates an `unlocked` state file before permitting further command execution [tests/test_cloud.py:37-42]().

Sources: [tests/test_cloud.py:1-164]()

---

## 3. Network Guardrails and Audit Hooks

To guarantee that test execution remains strictly localized and cannot leak or query external endpoints, `tests/support/network_watch/sitecustomize.py` is loaded automatically into Python subprocesses via `PYTHONPATH`.

```mermaid
graph TD
    subcode["Code Entity Space"]
        PyProc["Python Subprocess"] -->|Triggers Audit Event| Hook["sys.addaudithook(watch)"]
        Hook -->|Inspects| Socket["socket.connect / socket.getaddrinfo"]
        Hook -->|Inspects| Subproc["subprocess.Popen"]
        Socket -->|Host not in Loopback| Err["PermissionError: network_watch: off this machine"]
        Socket -->|Host in Loopback| Log["Note to NETWORK_WATCH_LOG"]
    end
```

The audit hook inspects outgoing socket connections and address resolutions [tests/support/network_watch/sitecustomize.py:21-29](). If a connection attempts to reach any host outside the loopback set (`127.0.0.1`, `::1`, `localhost`), it raises a `PermissionError` [tests/support/network_watch/sitecustomize.py:12](), [tests/support/network_watch/sitecustomize.py:24](), [tests/support/network_watch/sitecustomize.py:29](). Subprocess spawn events are also intercepted and logged [tests/support/network_watch/sitecustomize.py:30-32]().

Sources: [tests/support/network_watch/sitecustomize.py:1-36]()

---

## 4. Browser Recorder

Cloud authentication commands trigger browser flows to authorize CLI sessions. The test suite replaces real browser interaction using `tests/support/browser_recorder.py`.

The `Recorder` class records all URLs passed to `open()`, `open_new()`, or `open_new_tab()` into a temporary log file (`phone-harness-tests-browser.log`) [tests/support/browser_recorder.py:11-33](). The `install()` function monkeypatches the standard `webbrowser` module and `phone_harness.cloud` references to route browser calls through the `Recorder` instance [tests/support/browser_recorder.py:49-68]().

Sources: [tests/support/browser_recorder.py:1-68](), [tests/tests_cloud.py:24-25]()

---

## 5. Backend Contract Testing

To ensure that helper operations defined in `src/phone_harness/helpers.py` remain fully compatible across all platform backends (such as Android and iOS), `tests/test_backend_contract.py` performs AST-based contract verification [tests/test_backend_contract.py:1-10]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        Helpers["src/phone_harness/helpers.py"] -->|Parsed via ast.parse| AST["AST Call Walk"]
        AST -->|Extracts Ops and Kwargs| Contract["BackendContract TestCase"]
        Contract -->|Inspects Signatures| Android["phone_harness.android.Android"]
        Contract -->|Inspects Signatures| IPhone["phone_harness.ios.IPhone"]
        Contract -->|Asserts Compliance| Result["Zero Missing Parameters"]
    end
```

The test runner parses `helpers.py` using Python's `ast` module to extract every `send("op", ...)` call and its associated keyword arguments [tests/test_backend_contract.py:22-30](). It then retrieves the corresponding backend method (e.g., `_input_scroll` for `input.scroll`) from `Android` and `IPhone` classes and inspects their signatures using `inspect.signature` [tests/test_backend_contract.py:33-60](). Any missing parameter in a backend method signature causes the test to fail, preventing runtime `TypeError` issues for agents [tests/test_backend_contract.py:60-64]().

Sources: [tests/test_backend_contract.py:1-68]()

---

# Page: Packaging and CI/CD

# Packaging and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [src/phone_harness/admin.py](src/phone_harness/admin.py)

</details>



## Purpose and Scope
This page details the packaging specifications, dependency management, continuous integration (CI) workflows, and secure PyPI publishing mechanisms used by `phone-harness`. It covers the `pyproject.toml` configuration [pyproject.toml:1-53](), the GitHub Actions CI pipeline [.github/workflows/ci.yml:1-68](), OIDC-based trusted publishing [.github/workflows/publish.yml:1-37](), and environment validation via diagnostic checks [src/phone_harness/admin.py:23-37]().

---

## 1. Packaging Configuration (`pyproject.toml`)

`phone-harness` uses Hatchling as its build backend [pyproject.toml:37-39](). The metadata defines Python compatibility (`>=3.10`), licensing, classifiers, and conditional system dependencies [pyproject.toml:8-26]().

### Dependencies and Platform Isolation
Because iPhone control leverages macOS-specific frameworks (`Quartz`, `Vision`, `Cocoa`, `ApplicationServices`), these dependencies are restricted using PEP 508 environment markers targeting `sys_platform == 'darwin'` [pyproject.toml:20-26](). Non-macOS platforms (Linux and Windows) safely omit these PyObjC requirements, allowing the Android and cloud backends to install and run without Apple-specific headers [pyproject.toml:19-26]().

```toml
dependencies = [
    "pyobjc-framework-Quartz; sys_platform == 'darwin'",
    "pyobjc-framework-Vision; sys_platform == 'darwin'",
    "pyobjc-framework-Cocoa; sys_platform == 'darwin'",
    "pyobjc-framework-ApplicationServices; sys_platform == 'darwin'",
]
```
*(Reference: [pyproject.toml:19-26]())*

### Build Targets and Asset Embedding
The wheel target includes `src/phone_harness` and explicitly forces the inclusion of critical agent workspace assets and documentation templates so that package installations work out-of-the-box without requiring a source checkout [pyproject.toml:41-50]()]:

```toml
[tool.hatch.build.targets.wheel.force-include]
"SKILL.md" = "phone_harness/SKILL.md"
"agent-workspace/agent_helpers.py" = "phone_harness/agent_workspace/agent_helpers.py"
```
*(Reference: [pyproject.toml:48-50]())*

Similarly, the source distribution (`sdist`) includes configuration files, onboarding docs, and setup scripts [pyproject.toml:52-53]().

```
+-----------------------------------------------------------------+
|                       pyproject.toml                            |
|       [project.scripts] phone-harness = "phone_harness.run:main"|
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                         Hatchling Build                         |
|             [tool.hatch.build.targets.wheel]                    |
+-----------------------------------------------------------------+
          |                                       |
          v                                       v
+---------------------------+       +-----------------------------+
|    src/phone_harness/     |       | SKILL.md & agent_helpers.py |
+---------------------------+       +-----------------------------+
```
*Figure 1: Packaging data flow mapping repository sources to wheel inclusion targets.*

Sources: [pyproject.toml:1-53]()

---

## 2. CI/CD Workflow (`.github/workflows/ci.yml`)

The continuous integration pipeline executes on every pull request and push to the `main` branch [.github/workflows/ci.yml:4-7]() with global telemetry disabled [.github/workflows/ci.yml:9-10](). It consists of multiple matrix-driven jobs.

### OpenClaw Plugin Job
Runs across `ubuntu-latest` and `windows-latest` operating systems inside `integrations/openclaw` [.github/workflows/ci.yml:13-21](). It sets up Node.js 24 [.github/workflows/ci.yml:24-25](), installs dependencies via `npm ci --ignore-scripts` [.github/workflows/ci.yml:26](), performs typechecking and builds the plugin [.github/workflows/ci.yml:27-28](), and executes unit tests [.github/workflows/ci.yml:29-30]().

### Python Install and Test Job
Runs across a matrix of `ubuntu-latest`, `windows-latest`, and `macos-latest` with Python 3.12 [.github/workflows/ci.yml:33-41](). The job performs the following verification steps:
1. Installs the package in editable/local mode: `python -m pip install .` [.github/workflows/ci.yml:42]()
2. Validates CLI execution and cross-platform import guardrails (ensuring `phone_harness.android` and `phone_harness.transport` import cleanly without PyObjC on non-macOS runners) [.github/workflows/ci.yml:43-47]().
3. Invokes the doctor diagnostic routine for Android (`phone-harness --doctor android`) [.github/workflows/ci.yml:48-53]().
4. Executes unit test suites using `python -m unittest discover tests` on non-Windows environments [.github/workflows/ci.yml:54-56]().
5. Asserts that requesting an iOS transport off macOS raises a descriptive `RuntimeError` containing `needs macOS` [.github/workflows/ci.yml:57-68]().

```
+--------------------------------------------------------------------+
|                         GitHub Actions CI                          |
+--------------------------------------------------------------------+
       |                                           |
       v                                           v
[openclaw-plugin Job]                       [install Job]
- ubuntu-latest / windows-latest            - ubuntu, windows, macos
- Node.js 24 (npm test)                     - Python 3.12 (pip install .)
                                                   |
                                                   v
                                        [Verification Suite]
                                        - phone_harness.android / transport
                                        - phone-harness --doctor android
                                        - unittest discovery
                                        - iOS transport OS check
```
*Figure 2: CI workflow execution layout across multi-platform runner matrices.*

Sources: [.github/workflows/ci.yml:1-68]()

---

## 3. Tagged PyPI Publishing & OIDC (`.github/workflows/publish.yml`)

Releases are automated via OpenID Connect (OIDC) Trusted Publishing, removing the need for long-lived PyPI API tokens stored in repository secrets [.github/workflows/publish.yml:1-5]().

### Trigger and Version Verification
The workflow triggers on git tags matching semantic versioning patterns (`[0-9]*.[0-9]*.[0-9]*`) [.github/workflows/publish.yml:8-10](). 

1. **Build Job (`build`)**: Checks out the code, configures Python 3.12 [.github/workflows/publish.yml:16-18](), upgrades `build` [.github/workflows/publish.yml:19](), and generates distribution packages via `python -m build` [.github/workflows/publish.yml:20]().
2. **Version Match Assertion**: Compares the git tag name (`GITHUB_REF_NAME`) with the version string defined in `pyproject.toml` using `tomllib` [.github/workflows/publish.yml:21-24](). If a mismatch occurs, the build fails immediately.
3. **Artifact Upload**: Uploads the `dist/` directory as a GitHub workflow artifact [.github/workflows/publish.yml:25-26]().

### Publish Job (`publish`)
Depends on the `build` job completion [.github/workflows/publish.yml:28-29](), runs on `ubuntu-latest` within the `pypi` environment [.github/workflows/publish.yml:30-31](), and requests a short-lived OIDC `id-token` [.github/workflows/publish.yml:32-33](). It downloads the distribution artifacts and publishes them using `pypa/gh-action-pypi-publish@release/v1` [.github/workflows/publish.yml:35-37]().

Sources: [.github/workflows/publish.yml:1-37]()

---

## 4. Diagnostics and Doctor Ladder (`src/phone_harness/admin.py`)

Environment readiness is programmatically validated by `run_doctor()` [src/phone_harness/admin.py:23-37](), which inspects system binaries, framework imports, OS permissions, and device connectivity.

### Check Implementation
The helper `_check(label, ok, hint, fatal)` formats test output, tracks failures in `_failures`, and controls execution flow [src/phone_harness/admin.py:11-17]().

```python
def _check(label, ok, hint="", fatal=True):
    """Print a check; a fatal failure is remembered for the verdict."""
    mark = "PASS" if ok else "FAIL"
    print(f"  [{mark}] {label}" + (f" — {hint}" if not ok and hint else ""))
    if not ok and fatal:
        _failures.append(label)
    return ok
```
*(Reference: [src/phone_harness/admin.py:11-17]())*

### Platform Diagnostic Routines
- **`_doctor_ios()`**: Validates PyObjC framework availability (`Quartz`, `Vision`, `AppKit`), Accessibility permissions via `AXIsProcessTrusted()`, Screen Recording preflight captures (`CGPreflightScreenCaptureAccess`), iPhone Mirroring application installation and window discovery, OCR execution pipelines, and active session states [src/phone_harness/admin.py:69-129]().
- **`_doctor_android()`**: Resolves `adb` binary paths using `shutil.which()`, verifies `scrcpy` availability (optional), and queries `android.Android()` session states (`ready`, `locked`, `unauthorized`, `no-device`) [src/phone_harness/admin.py:138-168]().

Sources: [src/phone_harness/admin.py:1-177]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [src/phone_harness/android.py](src/phone_harness/android.py)
- [src/phone_harness/cloud.py](src/phone_harness/cloud.py)
- [tests/test_android.py](tests/test_android.py)
- [tests/test_android_screen_bounds.py](tests/test_android_screen_bounds.py)

</details>



This page provides technical definitions and implementation pointers for core domain terms, backend protocols, architectural concepts, and key exceptions used across the `phone-harness` codebase.

---

## Core Domain Terms & Code Mapping

### iPhone Mirroring
Apple's native macOS feature that mirrors a physical iPhone screen into a desktop window. In `phone-harness`, the local personal iPhone backend leverages macOS iPhone Mirroring by discovering its window and injecting low-level HID CGEvents for inputs, while capturing screen contents via accessibility/window capture.
* **Code Pointers**: Defined in `SKILL.md` [SKILL.md:80-80]() and managed via background window handling logic.
* **Sources**: [SKILL.md:75-81]()

### adb (Android Debug Bridge)
The primary command-line tool and communication protocol used by the Android backend to interact with physical or emulated Android devices over USB or Wi-Fi. It handles command execution (`shell`), screen capturing (`screencap`), accessibility dumping (`uiautomator`), and input event dispatching.
* **Code Pointers**: Binary path resolution (`_adb_bin`) and execution routines are implemented in `src/phone_harness/android.py` [src/phone_harness/android.py:59-60]() and [src/phone_harness/android.py:99-104]().
* **Sources**: [src/phone_harness/android.py:59-104]()

### uiautomator
Android's native UI testing and accessibility framework. The Android backend invokes `uiautomator dump` over adb to extract the hierarchical XML representation of on-screen elements, enabling exact-match text location without relying solely on optical character recognition (OCR).
* **Code Pointers**: Tree parsing and query extraction are handled in `src/phone_harness/android.py` [src/phone_harness/android.py:41-41]() and [src/phone_harness/android.py:107-111]().
* **Sources**: [src/phone_harness/android.py:41-111]()

### Control Link / Control URL
An HTTPS-based communication channel assigned to cloud-hosted devices (such as remote cloud iPhones) that lack a direct adb shell. The control link exposes an `/ops` protocol over HTTPS through which remote commands are dispatched.
* **Code Pointers**: Cloud session handling and link resolution logic are documented in `src/phone_harness/cloud.py` [src/phone_harness/cloud.py:1-10]() and processed in `remote.py`.
* **Sources**: [src/phone_harness/cloud.py:1-10]()

### Session State (`cloud.json` & `auth.json`)
Persistent files stored in local configuration directories (`~/.phone-harness/`) that maintain the active cloud session pin, assigned profile IDs, and OAuth credentials. `auth.json` stores access tokens and refresh tokens with restricted permissions (`0600`), while `cloud.json` tracks attached cloud sessions.
* **Code Pointers**: State and authentication storage helpers are implemented in `src/phone_harness/cloud.py` [src/phone_harness/cloud.py:11-17](), [src/phone_harness/cloud.py:94-100](), and [src/phone_harness/cloud.py:142-146]().
* **Sources**: [src/phone_harness/cloud.py:11-17](), [src/phone_harness/cloud.py:94-100](), [src/phone_harness/cloud.py:142-146]()

### Agent Workspace
A dedicated persistent directory (`~/.phone-harness/agent-workspace`) where external coding agents store custom user helpers, scripts, and state across runs.
* **Code Pointers**: Referenced in the main README and initialization instructions at `README.md` [README.md:89-90]() and `SKILL.md` [SKILL.md:5-5]().
* **Sources**: [README.md:78-90](), [SKILL.md:1-5]()

### Ops Protocol (`/ops`)
The structured HTTP operation vocabulary used by remote cloud backends. Instead of local shell commands or direct adb pipes, the harness posts JSON operation payloads to the cloud host's `/ops` route.
* **Code Pointers**: Described in `src/phone_harness/cloud.py` [src/phone_harness/cloud.py:1-10]() and implemented in `remote.py`.
* **Sources**: [src/phone_harness/cloud.py:1-10]()

### TreeUnavailable
A specific runtime exception raised by the Android backend when `uiautomator` fails to generate an accessibility tree (e.g., during high-frequency screen animation or system bus lockups), triggering a fallback to Vision OCR or pixel-based analysis.
* **Code Pointers**: Defined and tested in `tests/test_android.py` [tests/test_android.py:10-10]() and `tests/test_android.py` [tests/test_android.py:100-106]().
* **Sources**: [tests/test_android.py:1-12](), [tests/test_android.py:100-106]()

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Language Concepts to Transport Code Entities
This diagram bridges high-level user terms and phone categories to their concrete backend implementation classes and routing functions within the Python codebase.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Personal["Personal iPhone"]
        NL_DeskAndroid["Android on Desk"]
        NL_CloudiPhone["Cloud iPhone"]
        NL_CloudAndroid["Cloud Android"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C_Mirror["MirrorBackend (mirror.py)"]
        C_Android["Android (android.py)"]
        C_Remote["RemoteBackend (remote.py)"]
        C_CloudStart["cloud._load_state() / cloud.py"]
    end

    NL_Personal -->|"Drives via CGEvents"| C_Mirror
    NL_DeskAndroid -->|"Drives via adb CLI"| C_Android
    NL_CloudiPhone -->|"Drives via /ops HTTPS"| C_Remote
    NL_CloudAndroid -->|"Drives via adb:host:port"| C_Android
    NL_CloudiPhone -.->|"Manages Session State"| C_CloudStart
    NL_CloudAndroid -.->|"Manages Session State"| C_CloudStart
```
*Sources:* [SKILL.md:75-81](), [src/phone_harness/cloud.py:1-10](), [src/phone_harness/android.py:1-29]()

### Diagram 2: Screen Reading & Exception Flow Code Space
This diagram maps screen-reading fallback strategies and exception handling from natural language visibility concepts down to concrete methods and exceptions in `android.py`.

```mermaid
graph TD
    subgraph NaturalLanguage["Screen Reading Concepts"]
        NL_Tree["Accessibility Tree"]
        NL_OCR["Vision OCR Fallback"]
        NL_Fail["Tree Busy / Lockup"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C_Dump["Android._screen_text()"]
        C_Vision["_pixel_text()"]
        C_Exception["TreeUnavailable"]
        C_Test["tests/test_android.py"]
    end

    NL_Tree -->|"Requests XML Hierarchy"| C_Dump
    NL_Fail -->|"Raises Exception"| C_Exception
    C_Exception -->|"Triggers Fallback"| C_Vision
    C_Dump -.->|"Tested in"| C_Test
    C_Exception -.->|"Asserted in"| C_Test
```
*Sources:* [src/phone_harness/android.py:41-56](), [tests/test_android.py:87-107]()