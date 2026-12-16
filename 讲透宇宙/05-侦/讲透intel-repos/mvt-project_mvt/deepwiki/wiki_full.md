# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/command_completion.md](docs/command_completion.md)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/iocs.md](docs/iocs.md)
- [pyproject.toml](pyproject.toml)
- [src/mvt/android/cli.py](src/mvt/android/cli.py)
- [src/mvt/common/completion.py](src/mvt/common/completion.py)
- [src/mvt/common/help.py](src/mvt/common/help.py)
- [src/mvt/ios/cli.py](src/mvt/ios/cli.py)
- [src/mvt/ios/modules/mixed/calls.py](src/mvt/ios/modules/mixed/calls.py)
- [tests/test_cli_entry_points.py](tests/test_cli_entry_points.py)
- [tests/test_completion.py](tests/test_completion.py)
- [uv.lock](uv.lock)

</details>



Mobile Verification Toolkit (MVT) is a collection of utilities designed to simplify and automate the process of gathering forensic traces to identify potential compromises of Android and iOS devices [README.md:15-17](). Developed originally by the Amnesty International Security Lab in July 2021 during the Pegasus Project, MVT provides open-source forensic methodology and tools for investigating sophisticated mobile spyware [README.md:17](). 

The toolkit features a high-level architecture anchored by three distinct command-line entry points (`mvt`, `mvt-ios`, and `mvt-android`), which delegate work to specialized forensic modules, command classes, and indicator matching systems [README.md:61]().

Sources: [README.md:15-18](), [pyproject.toml:47-50]()

### MVT Command Architecture and Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI_Neutral["Neutral Utilities<br/>mvt"]
        CLI_iOS["iOS Forensics<br/>mvt-ios"]
        CLI_Android["Android Forensics<br/>mvt-android"]
    end

    subgraph "CodeEntitySpace"
        MVT_Main["mvt.cli:main<br/>pyproject.toml"]
        IOS_Main["mvt.ios:main<br/>pyproject.toml"]
        Android_Main["mvt.android:main<br/>pyproject.toml"]
        
        MVT_Group["mvt.cli:cli<br/>src/mvt/cli.py"]
        IOS_Group["mvt.ios.cli:cli<br/>src/mvt/ios/cli.py"]
        Android_Group["mvt.android.cli:cli<br/>src/mvt/android/cli.py"]
    end

    CLI_Neutral --> MVT_Main
    CLI_iOS --> IOS_Main
    CLI_Android --> Android_Main

    MVT_Main --> MVT_Group
    IOS_Main --> IOS_Group
    Android_Main --> Android_Group
```

Sources: [pyproject.toml:47-50](), [src/mvt/ios/cli.py:94-119](), [src/mvt/android/cli.py:82-107]()

### High-Level Architecture of MVT

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        IOC_System["Indicators of Compromise System"]
        Core_Engine["Command Execution Framework"]
        Platform_iOS["iOS Analysis Engine"]
        Platform_Android["Android Analysis Engine"]
    end

    subgraph "CodeEntitySpace"
        STIX_Module["mvt.common.stix2"]
        Command_Base["mvt.common.command"]
        IOS_Cli["mvt.ios.cli"]
        Android_Cli["mvt.android.cli"]
    end

    IOC_System --> STIX_Module
    Core_Engine --> Command_Base
    Platform_iOS --> IOS_Cli
    Platform_Android --> Android_Cli
```

Sources: [pyproject.toml:19-40](), [src/mvt/ios/cli.py:10-16](), [src/mvt/android/cli.py:11-16]()

---

## 1.1. Command-Line Interfaces

MVT exposes its capabilities through three primary console scripts defined in [pyproject.toml:47-50](): `mvt`, `mvt-ios`, and `mvt-android`. These command groups utilize the `click` library to manage subcommands, flags, deferred module imports for fast startup, and shell completion integration. Global flags handle verbosity (`--verbose`), disable update checks (`--disable-update-check`), and manage indicator update checks (`--disable-indicator-update-check`).

For details, see [Command-Line Interfaces](#1.1).

Sources: [pyproject.toml:47-50](), [src/mvt/ios/cli.py:54-119](), [src/mvt/android/cli.py:44-107]()

---

## 1.2. Consensual Forensics and Usage Ethics

Because MVT processes sensitive personal records (such as call logs, messaging databases, and device diagnostics), it is strictly governed by a usage policy and license requiring informed consent from the device owner [README.md:90-92](). MVT is intended exclusively for digital forensic investigators and human rights defenders analyzing devices of consenting individuals targeted by spyware. Additionally, network access behavior (such as URL unshortening and IOC indicator synchronization) can be controlled via configuration parameters and environment variables like `MVT_NETWORK_ACCESS_ALLOWED` [docs/iocs.md:37-50]().

For details, see [Consensual Forensics and Usage Ethics](#1.2).

Sources: [README.md:90-92](), [docs/introduction.md:29-33](), [docs/iocs.md:37-50]()

---

# Page: Command-Line Interfaces

# Command-Line Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/command_completion.md](docs/command_completion.md)
- [docs/development/plugins.md](docs/development/plugins.md)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/iocs.md](docs/iocs.md)
- [src/mvt/android/cli.py](src/mvt/android/cli.py)
- [src/mvt/cli.py](src/mvt/cli.py)
- [src/mvt/common/cmd_plugins.py](src/mvt/common/cmd_plugins.py)
- [src/mvt/common/completion.py](src/mvt/common/completion.py)
- [src/mvt/common/help.py](src/mvt/common/help.py)
- [src/mvt/common/logo.py](src/mvt/common/logo.py)
- [src/mvt/common/updates.py](src/mvt/common/updates.py)
- [src/mvt/ios/cli.py](src/mvt/ios/cli.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_cli_verbose.py](tests/test_cli_verbose.py)
- [tests/test_completion.py](tests/test_completion.py)

</details>



This page documents the command-line interface architecture of the Mobile Verification Toolkit (MVT). It covers the three console entry points (`mvt`, `mvt-ios`, and `mvt-android`), Click command groups, global configuration flags, deferred import mechanics for rapid CLI startup, shell completion integration, version reporting, and the startup logo and automated update check systems.

---

## The Three Console Entry Points

MVT exposes three distinct console scripts corresponding to platform-neutral utilities, iOS-specific forensic operations, and Android-specific forensic operations [README.md:61]():

1. **`mvt`**: Handles neutral, non-platform-specific workflows such as downloading indicators (`download-iocs`), managing command completion (`completion`), managing plugins (`plugins`), and version reporting (`version`) [README.md:61](), [src/mvt/cli.py:70-93]().
2. **`mvt-ios`**: Manages iOS forensic analysis, including backing up decryption (`decrypt-backup`), iTunes backup extraction (`check-backup`), full filesystem dumps (`check-fs`), and sysdiagnose processing (`check-sysdiagnose`) [src/mvt/ios/cli.py](), [src/mvt/common/help.py:38-54]().
3. **`mvt-android`**: Manages Android forensic operations, including Android backups (`check-android-backup`), bug report evaluations (`check-bugreport`), Android Quick Forensics (`check-androidqf`), and intrusion logs (`check-intrusion-logs`) [src/mvt/android/cli.py](), [src/mvt/common/help.py:55-70]().

```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub6 ["Code Entity Space"]
    
    sub5_user["User Shell Input"] --> sub5_entry["mvt / mvt-ios / mvt-android"]
    
    sub5_entry -->|Neutral Commands| sub6_mvt["src/mvt/cli.py:cli"]
    sub5_entry -->|iOS Commands| sub6_ios["src/mvt/ios/cli.py:cli"]
    sub5_entry -->|Android Commands| sub6_android["src/mvt/android/cli.py:cli"]
    
    sub6_mvt -->|download-iocs| sub6_down["src/mvt/cli.py:download_iocs"]
    sub6_ios -->|decrypt-backup| sub6_dec["src/mvt/ios/cli.py:decrypt_backup"]
    sub6_android -->|check-bugreport| sub6_bug["src/mvt/android/cli.py:check_bugreport"]

    style sub6_mvt fill:none,stroke:#000,stroke-width:1px
    style sub6_ios fill:none,stroke:#000,stroke-width:1px
    style sub6_android fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Association between console entry points and underlying CLI group definitions.*

**Sources:** `README.md:59-62]`, `src/mvt/cli.py:35-110]`, `src/mvt/ios/cli.py:94-120]`, `src/mvt/android/cli.py:82-108]`

---

## Click Command Groups and Global Flags

All three entry points are built using the [Click](https://click.palletsprojects.com/) framework [src/mvt/cli.py:6](), [src/mvt/ios/cli.py:10](), [src/mvt/android/cli.py:9](). The root of each entry point is defined as a `click.group` that establishes shared execution context parameters, logging initialization, and external plugin command registration (`@load_cli_commands_option`) [src/mvt/cli.py:35-47](), [src/mvt/ios/cli.py:94-112](), [src/mvt/android/cli.py:82-99]().

### Global Flags
Across `mvt`, `mvt-ios`, and `mvt-android`, the root command group accepts the following global options:
* `--disable-update-check`: Suppresses checking PyPI or remote endpoints for newer MVT versions [src/mvt/cli.py:38-39](), [src/mvt/ios/cli.py:97-98](), [src/mvt/android/cli.py:85-86]().
* `--disable-indicator-update-check`: Suppresses automated check routines for local indicator (STIX2) updates [src/mvt/cli.py:41-44](), [src/mvt/ios/cli.py:100-103](), [src/mvt/android/cli.py:88-91]().
* `--verbose`, `-v`: Enables verbose/debug logging across all underlying extraction and parsing layers [src/mvt/cli.py:45](), [src/mvt/ios/cli.py:104](), [src/mvt/android/cli.py:92]().

Context settings standardize help flags across commands (`-h` and `--help`) [src/mvt/cli.py:29](), [src/mvt/ios/cli.py:64](), [src/mvt/android/cli.py:52]().

```mermaid
graph TD
    sub1 ["CLI Invocation Space"]
    sub2 ["Code Execution Flow"]

    sub1_cmd["mvt-ios --verbose check-backup ..."] --> sub2_group["src/mvt/ios/cli.py:cli"]
    sub2_group --> sub2_ctx["click.Context Object (ctx.obj)"]
    sub2_ctx -->|verbose=True| sub2_log["src/mvt/common/utils.py:set_verbose_logging"]
    sub2_ctx -->|disable_version_check| sub2_logo["src/mvt/common/logo.py:logo"]
    sub2_logo --> sub2_updates["src/mvt/common/updates.py:check_updates"]

    style sub2_group fill:none,stroke:#000,stroke-width:1px
    style sub2_logo fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Data flow of global flags through the Click context object to logging and logo checks.*

**Sources:** `src/mvt/cli.py:35-66]`, `src/mvt/ios/cli.py:94-120]`, `src/mvt/android/cli.py:82-108]`, `src/mvt/common/utils.py:18-22]`

---

## Deferred Imports for Fast Startup

To guarantee rapid execution — particularly when shell completion scripts execute entry points on every keystroke — CLI modules enforce a strict deferred-import architecture [src/mvt/ios/cli.py:54-58](), [src/mvt/android/cli.py:44-48]().

When `mvt-ios` or `mvt-android` is imported by Click or shell completion, the file execution initializes logging and constructs the Click command tree without importing heavy forensic modules, parsing engines, or initiating network calls [src/mvt/ios/cli.py:54-60](), [src/mvt/android/cli.py:44-50](). For example, `CmdAndroidCheckBugreport` or forensic parsers are only imported *inside* the respective subcommand function handler when the user actually invokes that subcommand [src/mvt/android/cli.py:177]().

Similarly, external command plugins are loaded lazily during `main()` rather than at module import time [src/mvt/cli.py:98-110](). This prevents third-party code execution during package initialization and avoids circular re-entry issues [src/mvt/cli.py:98-104]().

**Sources:** `src/mvt/ios/cli.py:54-58]`, `src/mvt/android/cli.py:44-48]`, `src/mvt/cli.py:98-111]`

---

## Shell Completion

MVT includes robust shell completion support for Bash, Zsh, and Fish via the Click shell completion engine [docs/command_completion.md:3-6](). 

The unified completion script is generated through the `mvt completion` command (backed by `src/mvt/common/completion.py`) [README.md:67-70](), [src/mvt/cli.py:79]():

```bash
mvt completion bash
```

### Installation Modes
* **Manual Setup**: The completion script is printed to standard output and can be redirected to a file and sourced in shell rc files (`~/.bashrc`, `~/.zshrc`) [docs/command_completion.md:15-38]().
* **Automatic Installation**: Passing the `--install` flag instructs MVT to write completion scripts and automatically update shell configuration files (for Bash and Zsh), or drop configuration snippets into `~/.config/fish/conf.d/` for Fish [docs/command_completion.md:49-57]().

```mermaid
graph TD
    sub3 ["Command Space"]
    sub4 ["Code Implementation Space"]

    sub3_comp["mvt completion <shell> --install"] --> sub4_cli["src/mvt/cli.py:cli"]
    sub4_cli --> sub4_cmd["src/mvt/common/completion.py:completion"]
    sub4_cmd --> sub4_script["Click Completion Generator"]
    sub4_script --> sub4_write["Shell Configuration Files / ~/.config/fish/conf.d/"]

    style sub4_cmd fill:none,stroke:#000,stroke-width:1px
    style sub4_script fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: Execution path for generating and installing shell completion scripts.*

**Sources:** `README.md:65-80]`, `src/mvt/cli.py:77-80]`, `docs/command_completion.md:1-66]`, `src/mvt/common/completion.py:1-40]`

---

## Logo, Version Reporting and Update Checks

Upon executing any non-completion command, MVT displays an ASCII/Rich-formatted banner (`logo()`) and runs background validation checks for updates unless disabled by flags [src/mvt/common/logo.py:149-159](), [src/mvt/cli.py:58-62]().

### Logo and Update Workflow
1. **Banner Rendering**: Prints the MVT title, official website URL, and current package version (`MVT_VERSION`) [src/mvt/common/logo.py:152-155]().
2. **Version Checks**: `MVTUpdates.check()` queries the PyPI JSON API (`settings.PYPI_UPDATE_URL`) with a 5-second timeout [src/mvt/common/updates.py:51-64](). If a newer semantic version is available, it emits an upgrade notice suggesting `pip3 install -U mvt` or `pipx upgrade mvt` [src/mvt/common/logo.py:21-38]().
3. **Indicator Checks**: `IndicatorsUpdates` validates whether downloaded local STIX2 indicators require refreshing based on a configured frequency (default: 12 hours) [src/mvt/common/updates.py:33](), [src/mvt/common/logo.py:40-80]().
4. **Plugin Updates**: `PluginUpdates` inspects installed package distributions via `importlib.metadata` entry points to report available updates for loaded forensic modules or CLI plugins [src/mvt/common/logo.py:94-147](), [src/mvt/common/updates.py:67-101]().

### Version Reporting
The `version` command acts as a lightweight stub (`@cli.command("version")`) that prints the version header via the startup logo logic without triggering long-running forensic routines [src/mvt/ios/cli.py:124-126](), [src/mvt/android/cli.py:112-114](), [src/mvt/cli.py:85-87]().

**Sources:** `src/mvt/common/logo.py:1-160]`, `src/mvt/common/updates.py:20-101]`, `src/mvt/cli.py:83-88]`, `src/mvt/ios/cli.py:124-126]`, `src/mvt/android/cli.py:112-114]`

---

# Page: Consensual Forensics and Usage Ethics

# Consensual Forensics and Usage Ethics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [docs/command_completion.md](docs/command_completion.md)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/iocs.md](docs/iocs.md)
- [docs/ios/filesystem/dump.md](docs/ios/filesystem/dump.md)
- [docs/ios/methodology.md](docs/ios/methodology.md)
- [src/mvt/common/completion.py](src/mvt/common/completion.py)
- [src/mvt/common/config.py](src/mvt/common/config.py)
- [src/mvt/ios/modules/fs/shutdownlog.py](src/mvt/ios/modules/fs/shutdownlog.py)
- [tests/common/test_config.py](tests/common/test_config.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/ios_fs/test_shutdownlog.py](tests/ios_fs/test_shutdownlog.py)
- [tests/test_completion.py](tests/test_completion.py)

</details>



## Purpose and Scope

This section documents the ethical boundaries, licensing restrictions, security policy, and runtime configuration mechanisms governing the Mobile Verification Toolkit (MVT). Specifically, it details the mandate for consensual forensics, private vulnerability reporting channels, and the network access controls managed by `MVTSettings` (`[src/mvt/common/config.py:21-109]()`) and environment variables.

Sources: `[docs/introduction.md:1-33](), [src/mvt/common/config.py:21-109]()`

---

## Consensual Forensics and Licensing

MVT is designed exclusively for the consensual forensic acquisition and analysis of mobile devices to identify signs of targeted spyware compromise (`[docs/introduction.md:3-33]()`). The toolkit processes deeply personal records—such as call histories, SMS and messaging databases, and location telemetry—for the sole purpose of detecting malicious compromise vectors.

The project license explicitly prohibits using MVT or its derivative tools to extract or analyze data from devices belonging to non-consenting individuals (`[docs/introduction.md:29-33]()`). Adversarial or non-consensual surveillance deployment violates the foundational terms of the MVT license (`[tests/conftest.py:3-4]()`).

Sources: `[docs/introduction.md:29-33](), [tests/conftest.py:1-5]()`

---

## Security Vulnerability Disclosure Policy

MVT treats security research with strict confidentiality. Discoveries of vulnerabilities or flaws in the codebase must not be publicly disclosed via standard issue trackers. Instead, they must be communicated privately to the maintenance team at Amnesty International (`[SECURITY.md:1-6]`).

Reports can be encrypted using the provided PGP public key (Key ID: `CFBF9698DCA8EB2A80F48ADEA035A030FA04ED13`) sent to `security [at] amnesty [dot] tech` (`[SECURITY.md:5-7]()`).

Sources: `[SECURITY.md:1-62]()`

---

## Network Access Configuration and Runtime Control

When scanning indicators of compromise (IOCs) involving URLs, MVT resolves shortened URL chains using HTTP `HEAD` requests (`[docs/iocs.md:37-43]()`). To protect user privacy and respect air-gapped or sensitive environments, these network interactions are governed by runtime environment variables and settings parameters (`[docs/iocs.md:44-50]()`).

### Network Environment Variables

- `MVT_NETWORK_ACCESS_ALLOWED`: A boolean flag (defaulting to `true`) dictating whether network requests are permitted (`[docs/iocs.md:45-47]`, `[src/mvt/common/config.py:34]()`). Setting this to `false` disables all remote URI resolution and shortened URL unshortening (`[docs/iocs.md:45-56]`).
- `MVT_NETWORK_TIMEOUT`: Configures the network timeout threshold in seconds (defaulting to `15`) (`[docs/iocs.md:48-49]`, `[src/mvt/common/config.py:35]()`).

```mermaid
Title: "NetworkAccessResolutionFlow"

graph TD
    Start[CheckURLIndicators] --> CheckNet["MVTSettings.NETWORK_ACCESS_ALLOWED"]
    CheckNet -->|True| Resolve["Execute HTTP HEAD Request"]
    CheckNet -->|False| Skip["Bypass Network Resolution"]
    Resolve --> Timeout["Apply MVT_NETWORK_TIMEOUT"]
    Timeout --> End[Return URL Status]
    Skip --> End
```

Sources: `[docs/iocs.md:37-56](), [src/mvt/common/config.py:34-35]()`

---

## Configuration Architecture (`MVTSettings`)

MVT configuration settings are managed by the `MVTSettings` Pydantic model (`[src/mvt/common/config.py:21-26]()`). The system combines YAML-based persistent configuration stored in the user config directory (`[src/mvt/common/config.py:17-18]()`) with environment variable overrides prefixed with `MVT_` (`[src/mvt/common/config.py:21-25]()`).

### Settings Precedence and Data Flow

To prevent leaking sensitive runtime environment variables (such as custom database passwords or disabled network access overrides) into persistent storage, `MVTSettings` executes a two-phase initialization (`[src/mvt/common/config.py:91-106]()`):
1. **Base Initialization**: Instantiates settings without environment variables (`load_env=False`) and writes defaults to `config.yaml` (`[src/mvt/common/config.py:72-73]`, `[src/mvt/common/config.py:100-102]()`).
2. **Environment Overlay**: Re-initializes settings including environment variables (`load_env=True`), applying active overrides to memory without persisting them (`[src/mvt/common/config.py:72-74]`, `[src/mvt/common/config.py:104-106]()`).

```mermaid
Title: "ConfigurationResolutionArchitecture"

graph TD
    Init[MVTSettings.initialise] --> Phase1["Construct MVTSettings load_env=False"]
    Phase1 --> YamlSource["YamlConfigSettingsSource config.yaml"]
    YamlSource --> Save["save_settings persist to MVT_CONFIG_PATH"]
    Init --> Phase2["Construct MVTSettings load_env=True"]
    Phase2 --> EnvSource["EnvSettingsSource MVT_ prefix"]
    EnvSource --> Memory["Active Runtime MVTSettings Instance"]
    Save --> Memory
```

Sources: `[src/mvt/common/config.py:21-109](), [tests/common/test_config.py:14-30]()`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mvt/common/alerts.py](src/mvt/common/alerts.py)
- [src/mvt/common/cli_plugins.py](src/mvt/common/cli_plugins.py)
- [src/mvt/common/command.py](src/mvt/common/command.py)
- [src/mvt/common/indicators.py](src/mvt/common/indicators.py)
- [src/mvt/common/module.py](src/mvt/common/module.py)
- [src/mvt/common/utils.py](src/mvt/common/utils.py)
- [tests/artifacts/generate_stix.py](tests/artifacts/generate_stix.py)
- [tests/common/test_cli_plugins.py](tests/common/test_cli_plugins.py)
- [tests/common/test_command.py](tests/common/test_command.py)
- [tests/common/test_indicators.py](tests/common/test_indicators.py)
- [tests/test_cli_startup.py](tests/test_cli_startup.py)
- [tests/utils.py](tests/utils.py)

</details>



This page documents the foundational architectural patterns that enable Mobile Verification Toolkit (MVT) to orchestrate forensic data acquisition, threat intelligence matching, and structured alerting across iOS and Android platforms. MVT follows a modular, three-layer design: the **Command Execution Framework** orchestrates workflows, the **Indicators of Compromise System** handles threat intelligence matching, and the **Module Architecture** extracts platform-specific forensic artifacts.

For detailed information about specific subsystems, see:
- [Indicators of Compromise System](#2.1) for STIX2 parsing, indicator collections, URL unshortening, and matching algorithms.
- [Command Execution Framework](#2.2) for command lifecycle methods, topological sorting, and platform workflows.
- [Module Architecture](#2.3) for plugin loading, `MVTModule` interfaces, and execution lifecycles.
- [Alerts, Results and Output Files](#2.4) for `AlertStore`, severity levels, and generated artifacts (`timeline.csv`, `alerts.json`, results JSON).

## Architectural Overview

The core architecture coordinates commands, indicators, modules, and alert stores through well-defined Python interfaces. 

Title: "Command Execution and Module Integration Architecture"
```mermaid
graph TB
    subgraph "Command Execution Layer"
        Command["Command<br/>(src/mvt/common/command.py)"]
        AlertStore["AlertStore<br/>(src/mvt/common/alerts.py)"]
    end
    
    subgraph "Intelligence Layer"
        Indicators["Indicators<br/>(src/mvt/common/indicators.py)"]
    end
    
    subgraph "Module Layer"
        MVTModule["MVTModule<br/>(src/mvt/common/module.py)"]
    end
    
    Command -->|"self.iocs"| Indicators
    Command -->|"self.alertstore"| AlertStore
    Command -->|"self.modules"| MVTModule
    MVTModule -->|"self.indicators"| Indicators
    MVTModule -->|"self.alertstore"| AlertStore
```
**Sources:** [src/mvt/common/command.py:39-92](), [src/mvt/common/indicators.py:45-55](), [src/mvt/common/module.py:42-88](), [src/mvt/common/alerts.py:35-39]()

---

## 2.1 Indicators of Compromise System

The indicators subsystem parses STIX2-formatted threat intelligence bundles and matches extracted forensic artifacts against known indicators of compromise (IOCs). The core logic resides in the `Indicators` class [src/mvt/common/indicators.py:45-48](), which loads indicator files from disk or environment settings, categorizes them into typed collections (such as domains, file hashes, app IDs, and URLs), and provides high-performance matching via Aho-Corasick automata and parallelized URL unshortening [src/mvt/common/indicators.py:56-113]().

For details, see [Indicators of Compromise System](#2.1).

**Sources:** [src/mvt/common/indicators.py:45-113]()

---

## 2.2 Command Execution Framework

Commands serve as the primary orchestration layer for MVT analysis workflows. Implemented via the `Command` base class [src/mvt/common/command.py:39-40](), they manage output storage, logging initialization, shared timeline aggregation, and module iteration. Specialized subclasses adapt this template method pattern to specific acquisition sources, such as iTunes backups, filesystem dumps, Android bugreports, and Quick Forensics packages.

For details, see [Command Execution Framework](#2.2).

**Sources:** [src/mvt/common/command.py:39-194]()

---

## 2.3 Module Architecture

MVT relies on a plugin-based module system where individual forensic parsers inherit from the `MVTModule` base class [src/mvt/common/module.py:42-43](). Each module defines its slug, metadata, and dependencies [src/mvt/common/module.py:45-48](). The execution runner manages module lifecycles, resolves dependency trees topologically, executes data extraction and indicator checks, and serializes results to structured JSON files and CSV timelines [src/mvt/common/module.py:89-176]().

For details, see [Module Architecture](#2.3).

**Sources:** [src/mvt/common/module.py:42-176]()

---

## 2.4 Alerts, Results and Output Files

Detection and logging are centralized through the `AlertStore` class [src/mvt/common/alerts.py:35-36]() and `AlertLevel` severity enumeration [src/mvt/common/alerts.py:17-23](). Modules record forensic findings and security alerts, which are subsequently serialized into standardized output artifacts including module results JSON, detected IOC JSON files, unified timeline CSVs, alert logs, and execution metadata [src/mvt/common/command.py:134-193]().

For details, see [Alerts, Results and Output Files](#2.4).

Title: "Threat Intelligence and Alerting Architecture"
```mermaid
graph LR
    subgraph "Artifact Extraction"
        MVTModule["MVTModule"]
        Indicators["Indicators"]
    end
    
    subgraph "Alerting and Results"
        AlertStore["AlertStore<br/>(src/mvt/common/alerts.py)"]
        AlertLevel["AlertLevel<br/>(INFORMATIONAL to CRITICAL)"]
    end
    
    subgraph "Output Artifacts"
        results_json["module.json"]
        detected_json["module_detected.json"]
        alerts_json["alerts.json"]
        timeline_csv["timeline.csv"]
    end
    
    MVTModule -->|checks against| Indicators
    MVTModule -->|records findings| AlertStore
    AlertStore -->|uses severity| AlertLevel
    MVTModule -->|serializes| results_json
    MVTModule -->|serializes| detected_json
    AlertStore -->|exports| alerts_json
    MVTModule -->|builds| timeline_csv
```
**Sources:** [src/mvt/common/alerts.py:17-39](), [src/mvt/common/module.py:137-176](), [src/mvt/common/command.py:134-178]()

---

# Page: Indicators of Compromise System

# Indicators of Compromise System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/command_completion.md](docs/command_completion.md)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/iocs.md](docs/iocs.md)
- [src/mvt/android/command_modules.py](src/mvt/android/command_modules.py)
- [src/mvt/common/completion.py](src/mvt/common/completion.py)
- [src/mvt/common/indicators.py](src/mvt/common/indicators.py)
- [src/mvt/common/url.py](src/mvt/common/url.py)
- [tests/artifacts/generate_stix.py](tests/artifacts/generate_stix.py)
- [tests/common/test_cmd_check_iocs.py](tests/common/test_cmd_check_iocs.py)
- [tests/common/test_indicators.py](tests/common/test_indicators.py)
- [tests/common/test_url.py](tests/common/test_url.py)
- [tests/test_completion.py](tests/test_completion.py)
- [tests/utils.py](tests/utils.py)

</details>



## Purpose and Scope

This document describes the Indicators of Compromise (IOC) system in Mobile Verification Toolkit (MVT), which enables detection of known malicious indicators in extracted forensic data. The system loads STIX2-formatted indicator files, organizes them into collections, and provides efficient matching functions that forensic modules use to flag suspicious artifacts. 

For information about how forensic modules use this system during analysis, see [Module Architecture](#2.3). For details on the command execution framework that orchestrates IOC checking, see [Command Execution Framework](#2.2).

Sources: [src/mvt/common/indicators.py:1-55](), [docs/iocs.md:1-20]()

---

## System Overview

The IOC system operates in three phases: **loading** indicators from various sources, **organizing** them into typed collections, and **matching** extracted forensic data against these indicators. The system is designed for performance, using the Aho-Corasick algorithm for multi-pattern string matching, and flexibility, supporting multiple indicator sources and formats.

```mermaid
graph TB
    subgraph "Phase 1: IOC Loading"
        CLI_Flag["--iocs CLI Flag"]
        ENV_VAR["MVT_STIX2 Environment Variable"]
        Downloaded["Downloaded Indicators<br/>MVT_INDICATORS_FOLDER"]
        Download_CMD["download-iocs Command"]
    end
    
    subgraph "Phase 2: Organization"
        Parse["parse_stix2()<br/>STIX2 Parser"]
        Collections["ioc_collections List<br/>Organized by malware/report"]
        Types["IOC Type Lists<br/>domains, processes, urls, etc."]
    end
    
    subgraph "Phase 3: Matching"
        Automaton["get_ioc_matcher()<br/>Aho-Corasick Automaton"]
        CheckMethods["Check Methods<br/>check_url(), check_process(), etc."]
        ModuleIntegration["Module check_indicators()<br/>Called by forensic modules"]
    end
    
    CLI_Flag --> Parse
    ENV_VAR --> Parse
    Downloaded --> Parse
    Download_CMD --> Downloaded
    
    Parse --> Collections
    Collections --> Types
    Types --> Automaton
    Types --> CheckMethods
    
    Automaton --> CheckMethods
    CheckMethods --> ModuleIntegration
    
    ModuleIntegration --> DetectedFiles["*_detected.json<br/>Flagged Results"]
```

**Diagram: Three-Phase IOC System Architecture**

Sources: [src/mvt/common/indicators.py:1-809](), [docs/iocs.md:1-59]()

---

## STIX2 Format Support

MVT implements a **subset** of the STIX2 specification, sufficient for most spyware and malware indicator feeds but with important limitations.

### Supported Pattern Types

The system supports single-value equality patterns only. Each pattern must follow the format `[type:property='value']`. The following table lists all supported indicator types:

| STIX2 Pattern | Internal Collection | Normalized | Example |
|---------------|---------------------|------------|---------|
| `domain-name:value` | `domains` | lowercase | `[domain-name:value='evil.com']` |
| `ipv4-addr:value` | `domains` | none | `[ipv4-addr:value='198.51.100.1']` |
| `url:value` | `urls` | none | `[url:value='http://example.com/bad']` |
| `process:name` | `processes` | none | `[process:name='Launch']` |
| `email-addr:value` | `emails` | lowercase | `[email-addr:value='bad@evil.com']` |
| `file:name` | `file_names` | none | `[file:name='malware.apk']` |
| `file:path` | `file_paths` | none | `[file:path='/var/tmp/backdoor']` |
| `file:hashes.md5` | `files_md5` | none | `[file:hashes.md5='d41d8cd...']` |
| `file:hashes.sha1` | `files_sha1` | none | `[file:hashes.sha1='da0611a3...']` |
| `file:hashes.sha256` | `files_sha256` | none | `[file:hashes.sha256='570cd76b...']` |
| `app:cert.md5` | `app_cert_hashes` | none | `[app:cert.md5='abc123...']` |
| `app:cert.sha1` | `app_cert_hashes` | none | `[app:cert.sha1='def456...']` |
| `app:cert.sha256` | `app_cert_hashes` | none | `[app:cert.sha256='789ghi...']` |
| `app:id` | `app_ids` | none | `[app:id='com.malware.app']` |
| `configuration-profile:id` | `ios_profile_ids` | none | `[configuration-profile:id='UUID']` |
| `android-property:name` | `android_property_names` | none | `[android-property:name='sys.bad']` |

### Limitations

The STIX2 parser explicitly **does not support**:
- Boolean expressions (AND, OR operators)
- Complex pattern matching (wildcards, regex)
- Multi-value comparisons
- Observation data objects
- Full STIX2 relationship graphs

As documented in [docs/iocs.md:58-64](), the system supports checks for one value and not boolean expressions over multiple comparisons.

Sources: [src/mvt/common/indicators.py:122-191](), [docs/iocs.md:58-64]()

---

## IOC Loading Mechanisms

MVT provides four distinct mechanisms for loading indicators, which can be combined. The loading order ensures that explicitly specified indicators take precedence while still benefiting from automatic loading of public indicator feeds.

```mermaid
graph LR
    User["User/Analyst"]
    
    User -->|"mvt-ios download-iocs"| DownloadCmd["download-iocs<br/>Command"]
    DownloadCmd -->|"Fetches from<br/>mvt-indicators repo"| AppDir["MVT_INDICATORS_FOLDER<br/>~/.local/share/mvt/indicators/"]
    
    User -->|"--iocs file.stix2"| CLIFlag["Command Line<br/>--iocs Argument"]
    User -->|"export MVT_STIX2=..."| EnvVar["MVT_STIX2<br/>Environment Variable"]
    
    AppDir -->|"Auto-loaded<br/>*.stix2 files"| LoadFunc["load_indicators_files()"]
    CLIFlag -->|"Explicit load"| LoadFunc
    EnvVar -->|"Auto-loaded<br/>: separated paths"| LoadFunc
    
    LoadFunc --> Parser["parse_stix2()<br/>For each file"]
    Parser --> Collections["ioc_collections<br/>Populated list"]
```

**Diagram: IOC Loading Data Flow**

### 1. Downloaded Indicators

The `download-iocs` command fetches indicator files from the [mvt-indicators](https://github.com/mvt-project/mvt-indicators) repository and stores them in the application data directory:

```
~/.local/share/mvt/indicators/  (Linux/macOS)
```

These files are **automatically loaded** on every MVT run via [src/mvt/common/indicators.py:56-63]():

```python
def _load_downloaded_indicators(self) -> None:
    if not os.path.isdir(MVT_INDICATORS_FOLDER):
        return

    for ioc_file_name in os.listdir(MVT_INDICATORS_FOLDER):
        if ioc_file_name.lower().endswith(".stix2"):
            self.parse_stix2(os.path.join(MVT_INDICATORS_FOLDER, ioc_file_name))
```

### 2. CLI Argument

The `--iocs` flag can be specified multiple times to load multiple files:

```bash
mvt-ios check-backup --iocs ~/iocs/pegasus.stix2 --iocs ~/iocs/predator.stix2 /path/to/backup
```

### 3. Environment Variable

The `MVT_STIX2` environment variable accepts colon-separated paths to STIX2 files or directories:

```bash
export MVT_STIX2="/path/to/indicators.stix2:/path/to/indicator_directory"
```

The system recursively searches directories for `*.stix2` files [src/mvt/common/indicators.py:64-84]().

### 4. Programmatic Loading

Forensic modules or custom scripts can load indicators programmatically via `load_indicators_files()`.

Sources: [src/mvt/common/indicators.py:56-84](), [docs/iocs.md:31-36]()

---

## The Indicators Class

The `Indicators` class [src/mvt/common/indicators.py:45-809]() is the central component of the IOC system. It manages the complete lifecycle from parsing STIX2 files to providing match results.

### Class Structure

```mermaid
classDiagram
    class Indicators {
        -log Logger
        -ioc_collections List~Dict~
        -total_ioc_count int
        
        +parse_stix2(file_path)
        +load_indicators_files(files, load_default)
        +get_iocs(ioc_type) Iterator
        +get_ioc_matcher(ioc_type) Automaton
        
        +check_url(url) Optional~Dict~
        +check_process(process) Optional~Dict~
        +check_email(email) Optional~Dict~
        +check_file_name(file_name) Optional~Dict~
        +check_file_path(file_path) Optional~Dict~
        +check_file_hash(file_hash) Optional~Dict~
        +check_app_id(app_id) Optional~Dict~
        +check_profile(profile_uuid) Optional~Dict~
        +check_android_property_name(name) Optional~Dict~
        +check_receiver_prefix(receiver_name) Optional~Dict~
        +check_app_certificate_hash(cert_hash) Optional~Dict~
        
        -_load_downloaded_indicators()
        -_check_stix2_env_variable()
        -_new_collection() dict
        -_add_indicator(ioc, collection, list)
        -_process_indicator(indicator, collection)
    }
    
    class ahocorasick_Automaton {
        +add_word(key, value)
        +make_automaton()
        +iter(text) Iterator
    }
    
    Indicators ..> ahocorasick_Automaton : creates
```

**Diagram: Indicators Class Architecture**

### Key Attributes

- **`ioc_collections`**: List of dictionaries, each representing a collection of related indicators (typically grouped by malware family or report)
- **`total_ioc_count`**: Running count of all indicators loaded across all collections
- **`log`**: Logger instance for diagnostic messages

Sources: [src/mvt/common/indicators.py:45-55]()

---

## IOC Collections and Storage

The STIX2 parsing process organizes indicators into **collections** based on malware definitions or reports found in the STIX2 file. This organizational structure preserves the context of indicators while enabling efficient lookups.

### Collection Structure

Each collection is a dictionary created by `_new_collection()` [src/mvt/common/indicators.py:85-113]():

```python
{
    "id": "malware--uuid-here",
    "name": "Pegasus",
    "description": "NSO Group spyware",
    "stix2_file_name": "pegasus.stix2",
    "stix2_file_path": "/full/path/to/pegasus.stix2",
    "domains": ["evil.com", "badsite.org"],
    "processes": ["Launch"],
    "emails": ["phishing@evil.com"],
    "file_names": ["malware.apk"],
    "file_paths": ["/system/bad"],
    "files_md5": ["d41d8cd98f00b204e9800998ecf8427e"],
    "files_sha1": ["da0611a300a9ce9aa7a09d1212f203fca5856794"],
    "files_sha256": ["570cd76bf49cf52e0cb347a68bdcf0590b2eaece134e1b1eba7e8d66261bdbe6"],
    "app_cert_hashes": ["abc123..."],
    "app_ids": ["com.malware.app"],
    "ios_profile_ids": ["profile-uuid"],
    "android_property_names": ["sys.malware"],
    "urls": ["http://c2server.com/path"],
    "count": 42
}
```

Sources: [src/mvt/common/indicators.py:85-113]()

---

## Matching Engine: Aho-Corasick Automaton

For efficient multi-pattern matching, the system uses the Aho-Corasick algorithm via the `pyahocorasick` library. This is critical for performance when checking URLs and domains against thousands of indicators.

### Why Aho-Corasick?

The Aho-Corasick algorithm enables **simultaneous matching** of multiple patterns in linear time complexity relative to the text length plus total pattern length and matches, which is dramatically faster than checking each indicator individually.

### Automaton Creation

The `get_ioc_matcher()` method builds an automaton and caches it using `@lru_cache`. The decorator ensures the automaton is built only once per IOC type, significantly improving performance when the same check method is called repeatedly.

Sources: [src/mvt/common/indicators.py:15-16]()

---

## Check Methods

The `Indicators` class provides specialized check methods for each IOC type. These methods encapsulate matching logic, normalization, and logging.

### Summary Table of Check Methods

| Method | IOC Type(s) | Normalization | Special Logic |
|--------|-------------|---------------|---------------|
| `check_url()` | `urls`, `domains` | Lowercase domains | URL shortener unshortening, TLD matching |
| `check_process()` | `processes` | Basename extraction | 16-char truncation handling |
| `check_email()` | `emails` | Lowercase | None |
| `check_file_name()` | `file_names` | None | None |
| `check_file_path()` | `file_paths`, `file_names` | None | Prefix matching, trailing slash strip |
| `check_file_hash()` | `files_md5`, `files_sha1`, `files_sha256` | Lowercase | Auto-detect hash type by length |
| `check_app_id()` | `app_ids` | Lowercase | None |
| `check_receiver_prefix()` | `app_ids` | Lowercase | Substring matching |
| `check_profile()` | `ios_profile_ids` | None | Substring matching |
| `check_android_property_name()` | `android_property_names` | Lowercase | None |
| `check_app_certificate_hash()` | `app_cert_hashes` | Lowercase | None |

Sources: [src/mvt/common/indicators.py:369-809]()

---

## Testing Infrastructure

MVT's IOC system includes comprehensive unit tests to ensure correct parsing and matching behavior. The test suite verifies STIX2 parsing, URL checking, file hash checking, Android property checking, and environment variable loading against generated test bundles and real-world STIX2 files.

Sources: [tests/common/test_indicators.py:1-170](), [tests/artifacts/generate_stix.py:1-116]()

---

# Page: Command Execution Framework

# Command Execution Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mvt/android/cmd_check_backup.py](src/mvt/android/cmd_check_backup.py)
- [src/mvt/android/cmd_check_bugreport.py](src/mvt/android/cmd_check_bugreport.py)
- [src/mvt/android/cmd_check_intrusion_logs.py](src/mvt/android/cmd_check_intrusion_logs.py)
- [src/mvt/common/alerts.py](src/mvt/common/alerts.py)
- [src/mvt/common/cmd_check_iocs.py](src/mvt/common/cmd_check_iocs.py)
- [src/mvt/common/command.py](src/mvt/common/command.py)
- [src/mvt/common/module.py](src/mvt/common/module.py)
- [src/mvt/ios/cmd_check_backup.py](src/mvt/ios/cmd_check_backup.py)
- [src/mvt/ios/cmd_check_fs.py](src/mvt/ios/cmd_check_fs.py)
- [src/mvt/ios/command_modules.py](src/mvt/ios/command_modules.py)
- [src/mvt/ios/modules/sysdiagnose/sysdiagnose_info.py](src/mvt/ios/modules/sysdiagnose/sysdiagnose_info.py)
- [tests/common/test_command.py](tests/common/test_command.py)
- [tests/common/test_command_modules.py](tests/common/test_command_modules.py)
- [tests/ios_sysdiagnose/__init__.py](tests/ios_sysdiagnose/__init__.py)
- [tests/ios_sysdiagnose/test_sysdiagnose_info.py](tests/ios_sysdiagnose/test_sysdiagnose_info.py)
- [tests/test_check_ios_backup.py](tests/test_check_ios_backup.py)

</details>



## Overview and Scope

The Command Execution Framework implements a template method pattern for orchestrating forensic module execution across iOS and Android analysis workflows. The `Command` base class in [src/mvt/common/command.py:39-194]() defines a standardized execution lifecycle with three customizable hooks: `init()`, `module_init()`, and `finish()`. Platform-specific command subclasses inherit from `Command` to handle diverse data acquisition sources (iTunes backups, full filesystem dumps, ADB devices, Android backups, bug reports, intrusion logs, and AndroidQF archives) while the base framework manages common tasks: IOC loading via `Indicators` [src/mvt/common/command.py:93-98](), module selection and topological dependency sorting, module replacement semantics, result aggregation, timeline writing, alert serialization, and execution logging (`command.log`) [src/mvt/common/command.py:110-133]().

This document details the command execution framework, its lifecycle methods, module selection logic, topological sorting of dependencies, module replacement mechanics, and specialized command subclass workflows.

Sources: [src/mvt/common/command.py:39-194]()

---

## Command Base Class Structure and Lifecycle

The `Command` class in [src/mvt/common/command.py:39-194]() establishes the execution skeleton for all forensic operations. Subclasses override lifecycle hooks (`init`, `module_init`, `finish`) to execute platform-specific extraction setup and teardown.

### Command Class Hierarchy & Architecture

```mermaid
classDiagram
    class Command {
        +str name
        +str platform
        +list modules
        +list custom_modules
        +str target_path
        +str results_path
        +list ioc_files
        +Indicators iocs
        +dict module_options
        +dict module_replacements
        +list executed
        +AlertStore alertstore
        +__init__(target_path, results_path, ioc_files, iocs, module_name, serial, module_options, hashes, sub_command, log, disable_version_check, disable_indicator_check, custom_modules)
        +iocs() Indicators
        +_create_storage() void
        +_setup_logging() void
        +_store_timeline() void
        +_store_alerts() void
        +_store_urls() void
        +_store_info() void
        +_available_modules() list
        +list_modules() void
        +run() void
    }

    Command <|-- CmdIOSCheckBackup
    Command <|-- CmdIOSCheckFS
    Command <|-- CmdAndroidCheckBackup
    Command <|-- CmdAndroidCheckBugreport
    Command <|-- CmdAndroidCheckIntrusionLogs
    Command <|-- CmdCheckIOCS

    class CmdIOSCheckBackup {
        +init() void
        +module_init(module) void
    }

    class CmdIOSCheckFS {
        +init() void
        +module_init(module) void
    }

    class CmdAndroidCheckBackup {
        +init() void
        +module_init(module) void
        +finish() void
        +from_ab(ab_file_bytes) void
    }

    class CmdAndroidCheckBugreport {
        +init() void
        +module_init(module) void
        +finish() void
        +_resolve_device_timezone() void
    }

    class CmdAndroidCheckIntrusionLogs {
        +init() void
        +module_init(module) void
        +finish() void
        +_pre_load_events() dict
    }

    class CmdCheckIOCS {
        +run() void
    }
```

### Core Responsibilities and Methods

| Responsibility | Code Entity / Method | Description |
|----------------|----------------------|-------------|
| Initialization & IOC Loading | `Command.__init__()` [src/mvt/common/command.py:40-92]() | Binds target paths, output paths, and sets up lazy IOC loading via cached property `iocs` [src/mvt/common/command.py:93-98](). |
| Storage & Logging Setup | `Command._create_storage()` [src/mvt/common/command.py:100-109]() & `_setup_logging()` [src/mvt/common/command.py:110-133]() | Creates the results directory and attaches a `logging.FileHandler` to record `command.log`. |
| Artifact Serialization | `_store_timeline()`, `_store_alerts()`, `_store_urls()`, `_store_info()` [src/mvt/common/command.py:134-194]() | Serializes aggregated timelines (`timeline.csv`), alerts (`alerts.json`), collected URLs (`urls.json`), and execution metadata (`info.json`). |

Sources: [src/mvt/common/command.py:39-194]()

---

## Module Selection, Topological Sorting, and Replacement

When a `Command` executes, it determines the active set of modules by combining built-in platform modules with any custom user modules (`custom_modules`). It then resolves module replacements and performs topological sorting based on module dependencies.

### Module Selection & Dependency Resolution

Modules inherit from `MVTModule` [src/mvt/common/module.py:42-43]() and declare prerequisites via the `dependencies` attribute [src/mvt/common/module.py:47](). They can also supersede built-in modules using the `replaces` attribute [src/mvt/common/module.py:53]().

```mermaid
flowchart TD
    Start["Command.run() / list_modules()"] --> LoadModules["Gather built-in modules & custom_modules"]
    LoadModules --> ResolveReplacements["Apply module replacement logic (replaces attribute)"]
    ResolveReplacements --> FilterModules["Filter by module_name or supported_commands"]
    FilterModules --> TopoSort["Topological sort using Kahn's / topological queue algorithm"]
    TopoSort --> ExecLoop["Iterate through sorted MVTModule classes"]
    ExecLoop --> InstantiateMod["Instantiate MVTModule and resolve dependency results"]
    InstantiateMod --> RunMod["run_module(m) execution"]
```

### Topological Sorting and Module Replacement Mechanics
- **Module Replacement**: If a custom or third-party module defines `replaces = TargetModule`, the command registry substitutes `TargetModule` with the replacement module across all dependency chains.
- **Topological Sorting**: Before execution, modules are topologically sorted so that prerequisite modules (declared in `dependencies`) execute before dependent modules. Dependency results are retrieved at runtime via `module.get_dependency_results(PrerequisiteModule)` [src/mvt/common/module.py:94-98]().

Sources: [src/mvt/common/command.py:39-194](), [src/mvt/common/module.py:42-98](), [tests/common/test_command.py:18-203]()

---

## Specialized Command Subclasses and Platform Workflows

Specialized command subclasses tailor the extraction lifecycle for specific operating systems and acquisition artifacts.

### iOS Extraction Commands
- `CmdIOSCheckBackup` [src/mvt/ios/cmd_check_backup.py:26-107](): Orchestrates backup analysis by validating backup structures (`Manifest.db` and `Info.plist`) and setting `module.is_backup = True` in `module_init()`.
- `CmdIOSCheckFS` [src/mvt/ios/cmd_check_fs.py:19-58](): Orchestrates full filesystem analysis by setting `module.is_fs_dump = True` in `module_init()`.

### Android Extraction Commands
- `CmdAndroidCheckBackup` [src/mvt/android/cmd_check_backup.py:35-164](): Manages Android backup files (`.ab`) or unpacked backup directories. It parses backup headers (`parse_ab_header`), handles AES-256/PBKDF2 decryption (`parse_backup_file`), unwraps tar archives (`tarfile.open`), and passes file streams to backup modules via `module_init()` [src/mvt/android/cmd_check_backup.py:75-161]().
- `CmdAndroidCheckBugreport` [src/mvt/android/cmd_check_bugreport.py:23-154](): Handles bug report archives (ZIP or directory format). It automatically resolves the device timezone from `persist.sys.timezone` in the system properties section (`_resolve_device_timezone`) and configures modules via `from_zip()` or `from_dir()` [src/mvt/android/cmd_check_bugreport.py:63-151]().
- `CmdAndroidCheckIntrusionLogs` [src/mvt/android/cmd_check_intrusion_logs.py:23-119](): Pre-loads advanced intrusion logging events (`_pre_load_events()`) once and injects them into all intrusion log modules (`module.il_events_by_type`) to avoid redundant file parsing [src/mvt/android/cmd_check_intrusion_logs.py:79-119]().

### Retroactive IOC Checking (`CmdCheckIOCS`)
- `CmdCheckIOCS` [src/mvt/common/cmd_check_iocs.py:18-104](): Overrides `run()` to scan existing JSON output files in `target_path`, deserialize results using `module.from_json()`, and evaluate indicators without re-running data extraction modules [src/mvt/common/cmd_check_iocs.py:52-99]().

Sources: [src/mvt/ios/cmd_check_backup.py:26-107](), [src/mvt/ios/cmd_check_fs.py:19-58](), [src/mvt/android/cmd_check_backup.py:35-164](), [src/mvt/android/cmd_check_bugreport.py:23-154](), [src/mvt/android/cmd_check_intrusion_logs.py:23-119](), [src/mvt/common/cmd_check_iocs.py:18-104]()

---

## Environment Variables and Configuration

The command execution framework utilizes configuration settings and environment variables (prefixed with `MVT_`) managed by `settings` [src/mvt/common/config.py]() to pass options down to commands and modules:

| Setting / Variable | Purpose |
|--------------------|---------|
| `MVT_STIX2` | Path to STIX2 indicator files loaded by `Indicators` [src/mvt/common/command.py:93-98](). |
| `MVT_IOS_BACKUP_PASSWORD` / `MVT_ANDROID_BACKUP_PASSWORD` | Default passwords for encrypted backups. |
| `MVT_VT_API_KEY` | API key for VirusTotal lookups executed by modules. |
| `MVT_NETWORK_TIMEOUT` | Timeout duration for network requests. |

Sources: [src/mvt/common/command.py:39-98](), [src/mvt/common/config.py:20-102]()

---

# Page: Module Architecture

# Module Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/android/backup.md](docs/android/backup.md)
- [docs/ios/records.md](docs/ios/records.md)
- [src/mvt/android/modules/androidqf/__init__.py](src/mvt/android/modules/androidqf/__init__.py)
- [src/mvt/android/modules/backup/__init__.py](src/mvt/android/modules/backup/__init__.py)
- [src/mvt/android/modules/intrusion_logs/__init__.py](src/mvt/android/modules/intrusion_logs/__init__.py)
- [src/mvt/common/alerts.py](src/mvt/common/alerts.py)
- [src/mvt/common/command.py](src/mvt/common/command.py)
- [src/mvt/common/module.py](src/mvt/common/module.py)
- [src/mvt/common/module_loader.py](src/mvt/common/module_loader.py)
- [src/mvt/common/module_types.py](src/mvt/common/module_types.py)
- [src/mvt/ios/modules/backup/__init__.py](src/mvt/ios/modules/backup/__init__.py)
- [src/mvt/ios/modules/fs/__init__.py](src/mvt/ios/modules/fs/__init__.py)
- [src/mvt/ios/modules/mixed/__init__.py](src/mvt/ios/modules/mixed/__init__.py)
- [tests/common/test_command.py](tests/common/test_command.py)
- [tests/common/test_module_loader.py](tests/common/test_module_loader.py)
- [tests/test_custom_modules.py](tests/test_custom_modules.py)

</details>



## Purpose and Scope

This document describes MVT's plugin-based forensic module system, which powers data acquisition, artifact parsing, and indicator matching across iOS and Android devices. Forensic modules are self-contained analysis units inheriting from `MVTModule` [src/mvt/common/module.py:42](). Each module targets a specific data source (e.g., SQLite databases, plist files, system dumps, JSON artifacts), extracts records, checks them against Indicators of Compromise (IOCs), and serializes results into JSON outputs and timeline entries.

For details on how commands orchestrate these modules, see [Command Execution Framework](#2.2). For details on indicator matching, see [Indicators of Compromise System](#2.1).

**Sources:** [src/mvt/common/module.py:42-45]()

---

## MVTModule Interface and Lifecycle

All forensic modules derive from the `MVTModule` base class defined in `src/mvt/common/module.py` [src/mvt/common/module.py:42](). The base class establishes standard attributes and lifecycle methods that subclasses must implement or override.

### Core Lifecycle Methods and Data Structures

```mermaid
graph TB
    subgraph "Code Entity Space: MVTModule Lifecycle"
        Init["MVTModule.__init__(file_path, target_path, results_path, module_options, log, results)"]
        Run["MVTModule.run()"]
        CheckInd["MVTModule.check_indicators()"]
        Serialize["MVTModule.serialize(result)"]
        SaveJson["MVTModule.save_to_json()"]
        
        Init --> Run
        Run --> CheckInd
        CheckInd --> Serialize
        Serialize --> SaveJson
    end
    
    style Init fill:#f9f9f9
    style Run fill:#f9f9f9
    style CheckInd fill:#f9f9f9
    style Serialize fill:#f9f9f9
    style SaveJson fill:#f9f9f9
```

| Method / Attribute | Code Entity | Description |
|----------------|-------------|-------------|
| `__init__()` | `MVTModule.__init__` [src/mvt/common/module.py:55-88]() | Initializes module instance with paths, logger, `module_options`, and preloaded `results`. |
| `run()` | `MVTModule.run()` | Main extraction logic; parses data sources and appends extracted records to `self.results`. |
| `check_indicators()` | `MVTModule.check_indicators()` [src/mvt/common/module.py:117-118]() | Evaluates extracted records against `self.indicators` and populates `self.alertstore`. |
| `serialize()` | `MVTModule.serialize()` [src/mvt/common/module.py:177-178]() | Formats a single atomic result (`ModuleAtomicResult`) into a serialized dictionary (`ModuleSerializedResult`). |
| `save_to_json()` | `MVTModule.save_to_json()` [src/mvt/common/module.py:137-176]() | Persists `self.results` to `<slug>.json` and alerts to `<slug>_detected.json`. |

**Sources:** [src/mvt/common/module.py:42-195]()

---

## Platform Registries and Discovery

Modules are organized into platform-specific registries—Python lists containing module classes that the command classes iterate over during execution.

### Android and iOS Registries

```mermaid
graph TB
    subgraph "Code Entity Space: Registries & Command Orchestration"
        Cmd["Command (src/mvt/common/command.py)"]
        AndroidQF["ANDROIDQF_MODULES (src/mvt/android/modules/androidqf/__init__.py)"]
        Mixed["MIXED_MODULES (src/mvt/ios/modules/mixed/__init__.py)"]
        ModClass["MVTModule Subclasses"]
        
        Cmd --> AndroidQF
        Cmd --> Mixed
        AndroidQF --> AQFPkg["AQFPackages"]
        AndroidQF --> AQFProc["AQFProcesses"]
        Mixed --> Whatsapp["Whatsapp"]
        Mixed --> SMS["SMS"]
        
        AndroidQF --> ModClass
        Mixed --> ModClass
    end
    
    style Cmd fill:#f9f9f9
    style AndroidQF fill:#f9f9f9
    style Mixed fill:#f9f9f9
```

For instance, the Android Quick Forensics (`androidqf`) command iterates over `ANDROIDQF_MODULES` defined in `src/mvt/android/modules/androidqf/__init__.py`:

```python
ANDROIDQF_MODULES: list[type[MVTModule]] = [
    AQFPackages,
    AQFProcesses,
    AQFGetProp,
    AQFSettings,
    AQFFiles,
    AQFLogTimestamps,
    RootBinaries,
    Mounts,
]
```
[src/mvt/android/modules/androidqf/__init__.py:17-26]()

Similarly, iOS mixed modules are grouped in `MIXED_MODULES` (`src/mvt/ios/modules/mixed/__init__.py`), which are executed across both backup and filesystem analysis modes.

**Sources:** [src/mvt/android/modules/androidqf/__init__.py:1-26](), [src/mvt/ios/modules/mixed/__init__.py:33-58]()

---

## Dynamic Module Loading and Extension

MVT supports loading custom modules dynamically via the `--load-module` CLI flag, the `MVT_CUSTOM_MODULES` environment variable, or Python entry points (`mvt.modules`) [src/mvt/common/module_loader.py:26]().

### Module Loading Architecture

```mermaid
graph TB
    subgraph "Code Entity Space: Dynamic Loading & Discovery"
        CliArg["--load-module CLI Flag"] --> LoadPath["load_custom_modules_from_path() (src/mvt/common/module_loader.py)"]
        EnvVar["MVT_CUSTOM_MODULES Env Var"] --> LoadPath
        EntryPoint["mvt.modules Entry Points"] --> LoadPlugin["load_custom_modules()"]
        
        LoadPath --> Discover["discover_mvt_modules() (src/mvt/common/module_loader.py)"]
        LoadPlugin --> Discover
        
        Discover --> Origin["ModuleOrigin dataclass (src/mvt/common/module_loader.py)"]
        Origin --> Logger["get_module_logger() (src/mvt/common/module_loader.py)"]
    end
    
    style CliArg fill:#f9f9f9
    style LoadPath fill:#f9f9f9
    style Discover fill:#f9f9f9
    style Origin fill:#f9f9f9
```

When custom modules are loaded, `load_custom_modules_from_path()` inspects Python source files or packages, verifying that discovered classes inherit from `MVTModule` [src/mvt/common/module_loader.py:176-187](). The `ModuleOrigin` dataclass records their source origin (builtin, package, or file path) for auditability and logging [src/mvt/common/module_loader.py:39-53]().

**Sources:** [src/mvt/common/module_loader.py:22-194](), [tests/test_custom_modules.py:115-210]()

---

## Result Serialization, Alerts, and Timelines

Once modules complete extraction and IOC checking, `Command` aggregates results, alerts, URL records, and timeline items.

### Data Flow for Serialization and Output

```mermaid
graph TB
    subgraph "Code Entity Space: Serialization & Storage Pipeline"
        Mod["MVTModule Instance"] --> SaveJson["MVTModule.save_to_json() (src/mvt/common/module.py)"]
        SaveJson --> ResultFile["<slug>.json"]
        SaveJson --> DetectedFile["<slug>_detected.json"]
        
        Mod --> AlertStore["AlertStore (src/mvt/common/alerts.py)"]
        AlertStore --> AlertsJSON["alerts.json"]
        
        Command["Command (src/mvt/common/command.py)"] --> StoreTimeline["Command._store_timeline()"]
        StoreTimeline --> SaveTimeline["save_timeline() (src/mvt/common/module.py)"]
        SaveTimeline --> TimelineCSV["timeline.csv"]
    end
    
    style Mod fill:#f9f9f9
    style SaveJson fill:#f9f9f9
    style AlertStore fill:#f9f9f9
    style Command fill:#f9f9f9
    style SaveTimeline fill:#f9f9f9
```

- **`save_to_json()`**: Converts dataclasses or raw dictionaries using `CustomJSONEncoder` and outputs `<slug>.json` alongside detected indicators in `<slug>_detected.json` [src/mvt/common/module.py:137-176]().
- **`AlertStore`**: Automatically detects calling modules via stack inspection (`_get_calling_module()`) and records timestamped alerts across severity levels (`AlertLevel`) [src/mvt/common/alerts.py:17-101]().
- **Timelines**: Aggregated module timelines are written out to `timeline.csv` via `save_timeline()` in `Command._store_timeline()` [src/mvt/common/command.py:134-151]().

**Sources:** [src/mvt/common/command.py:134-194](), [src/mvt/common/module.py:137-176](), [src/mvt/common/alerts.py:17-101]()

---

# Page: Alerts, Results and Output Files

# Alerts, Results and Output Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/android/backup.md](docs/android/backup.md)
- [docs/ios/records.md](docs/ios/records.md)
- [src/mvt/android/modules/bugreport/__init__.py](src/mvt/android/modules/bugreport/__init__.py)
- [src/mvt/common/alerts.py](src/mvt/common/alerts.py)
- [src/mvt/common/command.py](src/mvt/common/command.py)
- [src/mvt/common/module.py](src/mvt/common/module.py)
- [src/mvt/common/module_types.py](src/mvt/common/module_types.py)
- [tests/artifacts/androidqf/dumpsys.txt](tests/artifacts/androidqf/dumpsys.txt)
- [tests/common/test_command.py](tests/common/test_command.py)
- [tests/common/test_utils.py](tests/common/test_utils.py)

</details>



## Purpose and Scope

This page documents the alerting system, severity framework, data serialization types, and disk output artifacts generated during forensic analysis executions in the Mobile Verification Toolkit (MVT). It covers the `AlertStore` and `AlertLevel` severity models, the process by which modules serialize records and indicator matches (`<module>.json` and `<module>_detected.json`), timeline generation (`timeline.csv`), consolidated findings (`alerts.json`, `urls.json`, `info.json`, `command.log`), and typing definitions.

Sources: `[src/mvt/common/command.py:1-194]()`, `[src/mvt/common/alerts.py:1-35]()`, `[src/mvt/common/module_types.py:1-44]()`

---

## 1. AlertStore and Severity Model

MVT uses a structured severity model to categorize matches and suspicious artifacts discovered during indicator checks or heuristic analysis. 

### `AlertLevel` Severity Enum
Severity levels are defined as integer-backed values in `AlertLevel`:
* `INFORMATIONAL` (`0`): General notable events `[src/mvt/common/alerts.py:18]()`.
* `LOW` (`10`): Low-priority findings or weak indicators `[src/mvt/common/alerts.py:19]()`.
* `MEDIUM` (`20`): Moderate risk items or ambiguous indicators `[src/mvt/common/alerts.py:20]()`.
* `HIGH` (`30`): High-confidence matches or known IOC hits `[src/mvt/common/alerts.py:21]()`.
* `CRITICAL` (`40`): Critical forensic artifacts, active exploitation indicators, or severe indicators `[src/mvt/common/alerts.py:22]()`.

### `Alert` Dataclass and `AlertStore`
Each alert is instantiated as an `Alert` dataclass containing the severity level, calling module slug, message, event timestamp, raw event dictionary (`ModuleAtomicResult`), and an optional matched indicator object `[src/mvt/common/alerts.py:25-33]()`.

The `AlertStore` class manages collection, logging, counting, and serialization of all alerts during a command run `[src/mvt/common/alerts.py:35-39]`. When an alert method (`info`, `low`, `medium`, `high`, `critical`) is called, `AlertStore` automatically determines the calling module using stack inspection `[src/mvt/common/alerts.py:40-72]()`.

```mermaid
graph TD
    A["AlertStore._get_calling_module"] --> B["inspect.currentframe"]
    B --> C["Walk frame.f_back stack"]
    C --> D{"frame.f_locals has 'self'?"}
    D -- Yes --> E{"hasattr(obj, 'get_slug')?"}
    E -- Yes --> F["Return str(obj.get_slug())"]
    E -- No --> C
    D -- No --> C
    C -- "frame is None" --> G["Return 'unknown'"]

    sub5["Sources: [src/mvt/common/alerts.py:40-72]()"]
    style sub5 fill:none,stroke:none
```

Sources: `[src/mvt/common/alerts.py:1-174]()`

---

## 2. Generated Output Artifacts and Storage Architecture

When a forensic command executes with a specified `--output` results path (`results_path`), MVT initializes storage and writes structured artifacts to disk via `Command` and `MVTModule` helper methods.

### Storage Initialization and Logging
* `_create_storage()`: Ensures the destination directory exists prior to saving artifacts `[src/mvt/common/command.py:100-109]()`.
* `_setup_logging()`: Attaches a `logging.FileHandler` to the `"mvt"` logger, writing all execution logs to `command.log` inside the results directory `[src/mvt/common/command.py:110-133]()`.

### Module-Level Output Files
Each executed `MVTModule` serializes its extracted records and detected alerts independently via `save_to_json()` `[src/mvt/common/module.py:137-176]()`:
* `<module>.json`: Contains all extracted atomic records (e.g., `applications.json`, `calls.json`, `sms.json`) converted via `CustomJSONEncoder` `[src/mvt/common/module.py:154-168]()`.
* `<module>_detected.json`: Written only if `alertstore.alerts` contains entries, storing serialized alerts matching the module's slug `[src/mvt/common/module.py:169-175]()`.

### Command-Level Consolidated Files
After modules complete execution, `Command` writes aggregated outputs:
* `timeline.csv`: Consolidated chronological timeline of all module events, saved via `_store_timeline()` and `save_timeline()` `[src/mvt/common/command.py:134-151]()`.
* `alerts.json`: JSON serialization of all alerts across all modules via `AlertStore.as_json()` `[src/mvt/common/command.py:152-163]()`.
* `urls.json`: Extracted URL records and expanded domains gathered across modules, serialized via `_store_urls()` `[src/mvt/common/command.py:164-171]()`.
* `alerts_timeline.csv`: Chronological CSV of all severity alerts generated via `AlertStore.save_timeline()` `[src/mvt/common/command.py:172-178]()`.
* `info.json`: Execution metadata recording `target_path`, `mvt_version`, execution timestamp, checked IOC files, and hashes `[src/mvt/common/command.py:179-194]()`.
* `command.log`: Complete execution log captured from the root logger.

```mermaid
graph TD
    subgraph Execution["Command Execution Space"]
        CMD["Command.run"] --> MOD["MVTModule.run"]
        MOD --> AST["AlertStore"]
    end

    subgraph Storage["File System Storage"]
        CMD --> LOG["command.log"]
        CMD --> INF["info.json"]
        CMD --> ALR["alerts.json"]
        CMD --> URL["urls.json"]
        CMD --> TIM["timeline.csv"]
        CMD --> ALRTIM["alerts_timeline.csv"]
        MOD --> MODJSON["<module>.json"]
        MOD --> DETJSON["<module>_detected.json"]
    end

    sub4["Sources: [src/mvt/common/command.py:110-194](), [src/mvt/common/module.py:137-176]()"]
    style sub4 fill:none,stroke:none
```

Sources: `[src/mvt/common/command.py:100-194]()`, `[src/mvt/common/module.py:137-176]()`

---

## 3. Record and Serialization Types

MVT defines strict typing aliases and helper structures in `src/mvt/common/module_types.py` and `src/mvt/common/utils.py` to ensure consistency during JSON serialization and timeline generation.

### Type Definitions Table

| Type Name | Python Definition | Description |
| :--- | :--- | :--- |
| `ModuleAtomicResult` | `Dict[str, Any]` | Flexible dictionary representing a single extracted forensic record (e.g., timestamp, isodate, matched_indicator) `[src/mvt/common/module_types.py:10-16]()`. |
| `ModuleResults` | `Any` | Collection type for module extraction results (historically a list of records or grouped dictionaries keyed by source path) `[src/mvt/common/module_types.py:19-22]()`. |
| `URLResult` | `TypedDict` | Dictionary structure containing `url`, `expanded_url`, `timestamp`, and `source` `[src/mvt/common/module_types.py:25-30]()`. |
| `ModuleAtomicTimeline` | `@dataclass` | Dataclass with `timestamp`, `module`, `event`, and `data` fields `[src/mvt/common/module_types.py:32-38]()`. |
| `ModuleTimeline` | `List[ModuleAtomicTimeline]` | Ordered list of timeline entries `[src/mvt/common/module_types.py:40]()`. |
| `ModuleSerializedResult` | `Union` | Union type supporting atomic timelines, full timelines, or raw dictionaries/lists `[src/mvt/common/module_types.py:42-44]()`. |

### `CustomJSONEncoder`
To handle non-JSON-native objects (such as `datetime` instances, dataclasses, and raw `bytes`), MVT provides `CustomJSONEncoder` in `src/mvt/common/utils.py` `[src/mvt/common/utils.py:13]()`. It automatically formats timestamps to ISO strings and safely decodes or escapes binary blobs prior to writing JSON artifacts.

Sources: `[src/mvt/common/module_types.py:1-44]()`, `[src/mvt/common/utils.py:13-22]()`

---

# Page: iOS Analysis

# iOS Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/macos-backup.jpg](docs/img/macos-backup.jpg)
- [docs/img/macos-backup2.png](docs/img/macos-backup2.png)
- [docs/img/macos-backups.png](docs/img/macos-backups.png)
- [docs/ios/backup/check.md](docs/ios/backup/check.md)
- [docs/ios/backup/itunes.md](docs/ios/backup/itunes.md)
- [src/mvt/android/artifacts/dumpsys_battery_history.py](src/mvt/android/artifacts/dumpsys_battery_history.py)
- [src/mvt/android/artifacts/dumpsys_dbinfo.py](src/mvt/android/artifacts/dumpsys_dbinfo.py)
- [src/mvt/android/cli.py](src/mvt/android/cli.py)
- [src/mvt/android/parsers/backup.py](src/mvt/android/parsers/backup.py)
- [src/mvt/common/help.py](src/mvt/common/help.py)
- [src/mvt/ios/cli.py](src/mvt/ios/cli.py)
- [src/mvt/ios/modules/base.py](src/mvt/ios/modules/base.py)
- [src/mvt/ios/modules/fs/analytics.py](src/mvt/ios/modules/fs/analytics.py)
- [src/mvt/ios/modules/net_base.py](src/mvt/ios/modules/net_base.py)
- [tests/android/test_artifact_dumpsys_battery_history.py](tests/android/test_artifact_dumpsys_battery_history.py)
- [tests/android/test_artifact_dumpsys_dbinfo.py](tests/android/test_artifact_dumpsys_dbinfo.py)

</details>



## Purpose and Scope

This document provides a high-level overview of MVT's iOS forensic capabilities, including data acquisition methods, module organization, version tracking, and sysdiagnose analysis. iOS analysis in MVT operates through specialized command-line interfaces and extraction pipelines that process SQLite databases, property lists, and system logs from various Apple device acquisitions.

For detailed technical documentation, implementation specifics, and deep-dives, please refer to the child pages:
- **Data Acquisition**: See [iOS Data Sources](#3.1)
- **Forensic Modules**: See [iOS Forensic Modules](#3.2)
- **Version Tracking**: See [iOS Version Management](#3.3)
- **Sysdiagnose Parsing**: See [iOS Sysdiagnose Analysis](#3.4)

```mermaid
graph TB
    subgraph "CLI Entry Points [src/mvt/ios/cli.py]"
        CLI["cli()"] --> CheckBackup["CmdIOSCheckBackup"]
        CLI --> CheckFS["CmdIOSCheckFS"]
        CLI --> DecryptCmd["decrypt_backup()"]
        CLI --> ExtractKey["extract-key"]
    end

    subgraph "Extraction Base Classes [src/mvt/ios/modules/base.py]"
        DecryptCmd --> Decrypt["DecryptBackup"]
        CheckBackup --> IOSExt["IOSExtraction"]
        CheckFS --> IOSExt
        IOSExt --> MVTMod["MVTModule"]
    end

    subgraph "Sysdiagnose Analysis [src/mvt/ios/modules/sysdiagnose/]"
        SysCmd["check-sysdiagnose"] --> SysExt["SysdiagnoseExtraction"]
        SysExt --> MVTMod
    end
```
Sources: [src/mvt/ios/cli.py:94-199](), [src/mvt/ios/modules/base.py:38-64]()

---

## iOS Data Acquisition Methods

MVT supports multiple acquisition vectors for iOS devices, ranging from user-generated iTunes backups to full filesystem dumps and `libimobiledevice`-based live extractions. Decryption utilities like `decrypt.py` handle password-protected or key-file-secured backups.

For comprehensive instructions on acquiring backups, handling encryption keys, and performing filesystem extractions, see [iOS Data Sources](#3.1).

Sources: [src/mvt/ios/cli.py:131-199](), [docs/ios/backup/itunes.md:1-41]()

---

## iOS Forensic Modules

The iOS forensic architecture relies on specialized modules categorized into backup-only, filesystem-only, and mixed modules. These modules inherit from `IOSExtraction` [src/mvt/ios/modules/base.py:38-40]() or `NetBase`, providing robust SQLite connection management, malformed database recovery via `.clone`, and property list parsing.

```mermaid
graph LR
    subgraph "Data Source Input"
        Backup["iTunes Backup Folder"]
        FS["Filesystem Dump"]
        Sys["Sysdiagnose Archive"]
    end

    subgraph "Extraction Logic [src/mvt/ios/modules/base.py]"
        Base["IOSExtraction"] --> DB["_open_sqlite_db()"]
        Base --> Rec["_recover_sqlite_db_if_needed()"]
        DB --> Mod["MVTModule.run()"]
    end

    subgraph "Matching and Output"
        Mod --> Ind["Indicators.check_app_id()"]
        Ind --> Alert["AlertStore"]
        Alert --> JSON["ModuleResults Serialization"]
    end

    Backup --> Base
    FS --> Base
    Sys --> Base
```
Sources: [src/mvt/ios/modules/base.py:65-144]()

For a detailed breakdown of available modules, data availability matrices, and JSON output schemas, see [iOS Forensic Modules](#3.2).

Sources: [src/mvt/ios/modules/base.py:38-184]()

---

## iOS Version Management

MVT tracks iOS builds and version histories automatically using internal databases (`ios_versions.json` and `ios_models.json`). An automated GitHub Actions workflow queries Apple's RSS feed to update version mappings regularly, allowing MVT to correlate forensic findings with specific platform vulnerabilities and security patches.

For details on the version database structure and update automation, see [iOS Version Management](#3.3).

Sources: [README.md:1-20]()

---

## iOS Sysdiagnose Analysis

In addition to backups and filesystem dumps, MVT supports the analysis of iOS `sysdiagnose` diagnostic archives via the `check-sysdiagnose` command. The `SysdiagnoseExtraction` base class orchestrates a dedicated module registry (such as `sysdiagnose_info`) to extract system logs, diagnostic state files, and execution traces.

For instructions on analyzing sysdiagnose packages and parsing diagnostic logs, see [iOS Sysdiagnose Analysis](#3.4).

Sources: [src/mvt/common/help.py:51-54]()

---

# Page: iOS Data Sources

# iOS Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/macos-backup.jpg](docs/img/macos-backup.jpg)
- [docs/img/macos-backup2.png](docs/img/macos-backup2.png)
- [docs/img/macos-backups.png](docs/img/macos-backups.png)
- [docs/ios/backup/check.md](docs/ios/backup/check.md)
- [docs/ios/backup/itunes.md](docs/ios/backup/itunes.md)
- [docs/ios/backup/libimobiledevice.md](docs/ios/backup/libimobiledevice.md)
- [src/mvt/android/cmd_check_backup.py](src/mvt/android/cmd_check_backup.py)
- [src/mvt/android/cmd_check_bugreport.py](src/mvt/android/cmd_check_bugreport.py)
- [src/mvt/android/cmd_check_intrusion_logs.py](src/mvt/android/cmd_check_intrusion_logs.py)
- [src/mvt/common/cmd_check_iocs.py](src/mvt/common/cmd_check_iocs.py)
- [src/mvt/ios/cmd_check_backup.py](src/mvt/ios/cmd_check_backup.py)
- [src/mvt/ios/cmd_check_fs.py](src/mvt/ios/cmd_check_fs.py)
- [src/mvt/ios/decrypt.py](src/mvt/ios/decrypt.py)
- [tests/ios_backup/test_decrypt.py](tests/ios_backup/test_decrypt.py)
- [tests/ios_fs/test_filesystem.py](tests/ios_fs/test_filesystem.py)
- [tests/test_check_ios_backup.py](tests/test_check_ios_backup.py)

</details>



## Purpose and Scope

This page explains the mechanics of iOS data acquisition and preparation within the Mobile Verification Toolkit (MVT). It covers unencrypted and encrypted iTunes/Finder backups, cryptographic key extraction and backup decryption via `src/mvt/ios/decrypt.py`, full filesystem dumps analyzed through `CmdIOSCheckFS`, and device acquisition workflows utilizing `libimobiledevice`.

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        Device["iOS Device"]
        EncryptedBackup["Encrypted iTunes Backup"]
        FSdump["Filesystem Dump"]
    end
    
    subgraph "CodeEntitySpace"
        DecryptPy["src/mvt/ios/decrypt.py<br/>MVTEncryptedBackup"]
        CmdCheckBackup["src/mvt/ios/cmd_check_backup.py<br/>CmdIOSCheckBackup"]
        CmdCheckFS["src/mvt/ios/cmd_check_fs.py<br/>CmdIOSCheckFS"]
    end
    
    Device -->|"idevicebackup2"| EncryptedBackup
    Device -->|"jailbreak/exploit"| FSdump
    EncryptedBackup -->|"extract-key / decrypt-backup"| DecryptPy
    EncryptedBackup --> CmdCheckBackup
    FSdump --> CmdCheckFS
```

Sources: [src/mvt/ios/decrypt.py:50-141](), [src/mvt/ios/cmd_check_backup.py:26-61](), [src/mvt/ios/cmd_check_fs.py:19-52]()

---

## iTunes and Finder Backups

### Backup Structure and Validation

iTunes and Finder backups organize iOS backup directories under a device UDID path. MVT validates backup directories in `CmdIOSCheckBackup` [src/mvt/ios/cmd_check_backup.py:26-61]() using `is_ios_backup_folder()` [src/mvt/ios/cmd_check_backup.py:20-23](), which checks for the presence of `Manifest.db` and `Info.plist`.

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        CheckBackup["CmdIOSCheckBackup<br/>src/mvt/ios/cmd_check_backup.py"]
        Validate["is_ios_backup_folder()<br/>src/mvt/ios/cmd_check_backup.py:20"]
    end
    
    subgraph "NaturalLanguageSpace"
        Target["Target Backup Path"]
        Manifest["Manifest.db"]
        Info["Info.plist"]
    end
    
    Target --> CheckBackup
    CheckBackup --> Validate
    Validate --> Manifest
    Validate --> Info
```

Sources: [src/mvt/ios/cmd_check_backup.py:20-107]()

---

## Key Extraction and Backup Decryption

Encrypted iTunes backups secure data classes using a backup keybag stored in `Manifest.plist` (`BackupKeyBag`). MVT implements `MVTEncryptedBackup` [src/mvt/ios/decrypt.py:50-141]() extending `EncryptedBackup` from `iphone_backup_decrypt` to allow extracting cryptographic keys and unlocking keybags without repeatedly running expensive PBKDF2 rounds.

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        MVTBackup["MVTEncryptedBackup<br/>src/mvt/ios/decrypt.py:50"]
        KeybagUnlock["_read_and_unlock_keybag()<br/>src/mvt/ios/decrypt.py:86"]
        DerivedUnlock["_unlock_keybag_with_derived_key()<br/>src/mvt/ios/decrypt.py:143"]
        PBKDF2Unlock["_unlock_keybag_and_capture_key()<br/>src/mvt/ios/decrypt.py:160"]
    end
    
    ManifestPlist["Manifest.plist (BackupKeyBag)"] --> MVTBackup
    MVTBackup --> KeybagUnlock
    KeybagUnlock -->|"pre-derived key provided"| DerivedUnlock
    KeybagUnlock -->|"passphrase provided"| PBKDF2Unlock
```

### Key Extraction Mechanism
Using `mvt-ios extract-key`, MVT performs the PBKDF2 iterations using `pbkdf2_hmac` [src/mvt/ios/decrypt.py:44-47]() and extracts the 32-byte raw encryption key via `get_decryption_key()` [src/mvt/ios/decrypt.py:114-118](). This enables subsequent fast decryption via `decrypt-backup`.

Sources: [src/mvt/ios/decrypt.py:50-182](), [docs/ios/backup/check.md:5-30]()

---

## Full Filesystem Dumps

When an unencrypted or encrypted backup is insufficient (e.g., missing system logs, diagnostics, or Safari favicons), MVT supports full filesystem dumps through `CmdIOSCheckFS` [src/mvt/ios/cmd_check_fs.py:19-52]().

```mermaid
flowchart LR
    subgraph "CodeEntitySpace"
        FSCommand["CmdIOSCheckFS<br/>src/mvt/ios/cmd_check_fs.py:19"]
        InitMethod["module_init()<br/>src/mvt/ios/cmd_check_fs.py:57"]
    end
    
    subgraph "NaturalLanguageSpace"
        DumpDir["Filesystem Dump Directory<br/>(/private/var, /var/mobile)"]
        FSModules["FS_MODULES + MIXED_MODULES"]
    end
    
    DumpDir --> FSCommand
    FSCommand --> InitMethod
    InitMethod -->|"sets is_fs_dump=True"| FSModules
```

Sources: [src/mvt/ios/cmd_check_fs.py:1-58]()

---

## Libimobiledevice-Based Acquisition

MVT relies on external tooling from `libimobiledevice` (specifically `idevicebackup2`) to perform logical acquisitions and generate iTunes backups directly from connected iOS devices.

```mermaid
flowchart TD
    Device["Connected iPhone / iPad"] -->|"Lightning / USB Cable"| LibiMobile["libimobiledevice<br/>idevicebackup2"]
    LibiMobile -->|"idevicebackup2 -i encryption on"| EncryptedFlag["Enables Backup Encryption"]
    EncryptedFlag --> BackupExec["idevicebackup2 backup --full /path/to/backup/"]
    BackupExec --> OutputBackup["Target Backup Folder<br/>(Manifest.db, Info.plist)"]
```

Sources: [docs/ios/backup/libimobiledevice.md:1-19]()

---

# Page: iOS Forensic Modules

# iOS Forensic Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/mvt/android/artifacts/dumpsys_battery_history.py](src/mvt/android/artifacts/dumpsys_battery_history.py)
- [src/mvt/android/artifacts/dumpsys_dbinfo.py](src/mvt/android/artifacts/dumpsys_dbinfo.py)
- [src/mvt/android/modules/backup/sms.py](src/mvt/android/modules/backup/sms.py)
- [src/mvt/android/parsers/backup.py](src/mvt/android/parsers/backup.py)
- [src/mvt/ios/modules/backup/manifest.py](src/mvt/ios/modules/backup/manifest.py)
- [src/mvt/ios/modules/base.py](src/mvt/ios/modules/base.py)
- [src/mvt/ios/modules/fs/analytics.py](src/mvt/ios/modules/fs/analytics.py)
- [src/mvt/ios/modules/fs/cache_files.py](src/mvt/ios/modules/fs/cache_files.py)
- [src/mvt/ios/modules/fs/safari_favicon.py](src/mvt/ios/modules/fs/safari_favicon.py)
- [src/mvt/ios/modules/mixed/calls.py](src/mvt/ios/modules/mixed/calls.py)
- [src/mvt/ios/modules/mixed/chrome_favicon.py](src/mvt/ios/modules/mixed/chrome_favicon.py)
- [src/mvt/ios/modules/mixed/chrome_history.py](src/mvt/ios/modules/mixed/chrome_history.py)
- [src/mvt/ios/modules/mixed/firefox_favicon.py](src/mvt/ios/modules/mixed/firefox_favicon.py)
- [src/mvt/ios/modules/mixed/firefox_history.py](src/mvt/ios/modules/mixed/firefox_history.py)
- [src/mvt/ios/modules/mixed/safari_browserstate.py](src/mvt/ios/modules/mixed/safari_browserstate.py)
- [src/mvt/ios/modules/mixed/safari_history.py](src/mvt/ios/modules/mixed/safari_history.py)
- [src/mvt/ios/modules/mixed/shortcuts.py](src/mvt/ios/modules/mixed/shortcuts.py)
- [src/mvt/ios/modules/mixed/sms.py](src/mvt/ios/modules/mixed/sms.py)
- [src/mvt/ios/modules/mixed/sms_attachments.py](src/mvt/ios/modules/mixed/sms_attachments.py)
- [src/mvt/ios/modules/mixed/tcc.py](src/mvt/ios/modules/mixed/tcc.py)
- [src/mvt/ios/modules/mixed/webkit_session_resource_log.py](src/mvt/ios/modules/mixed/webkit_session_resource_log.py)
- [src/mvt/ios/modules/mixed/whatsapp.py](src/mvt/ios/modules/mixed/whatsapp.py)
- [src/mvt/ios/modules/net_base.py](src/mvt/ios/modules/net_base.py)
- [tests/android/test_artifact_dumpsys_battery_history.py](tests/android/test_artifact_dumpsys_battery_history.py)
- [tests/android/test_artifact_dumpsys_dbinfo.py](tests/android/test_artifact_dumpsys_dbinfo.py)
- [tests/ios_backup/test_safari_browserstate.py](tests/ios_backup/test_safari_browserstate.py)
- [tests/ios_backup/test_safari_history.py](tests/ios_backup/test_safari_history.py)
- [tests/ios_backup/test_sms.py](tests/ios_backup/test_sms.py)
- [tests/test_cli_entry_points.py](tests/test_cli_entry_points.py)
- [uv.lock](uv.lock)

</details>



This page documents the iOS forensic modules implemented across backup, filesystem (`fs`), and mixed execution categories. It details their core base classes (`IOSExtraction` and `NetBase`), robust SQLite and property list (`plist`) parsing mechanisms, output artifact structures, and functional availability across iTunes backups versus full filesystem dumps.

Sources: [src/mvt/ios/modules/base.py:38-64](), [src/mvt/ios/modules/mixed/sms.py:28-48]()

## Base Classes: IOSExtraction and NetBase

All iOS-specific extraction modules inherit from `IOSExtraction` [src/mvt/ios/modules/base.py:38-40](), which itself extends the core `MVTModule` framework. `IOSExtraction` manages environment states (`self.is_backup`, `self.is_fs_dump`) [src/mvt/ios/modules/base.py:60-61](), provides database discovery helpers (`_find_ios_database()`, `_get_backup_files_from_manifest()`) [src/mvt/ios/modules/base.py:146-158](), and handles SQLite connection management and recovery.

```mermaid
graph TD
    MVTModule["MVTModule"] --> IOSExtraction["IOSExtraction<br/>(src/mvt/ios/modules/base.py:38)"]
    NetBase["NetBase<br/>(src/mvt/ios/modules/net_base.py)"] --> IOSExtraction
    IOSExtraction --> SMS["SMS<br/>(src/mvt/ios/modules/mixed/sms.py:28)"]
    IOSExtraction --> Whatsapp["Whatsapp<br/>(src/mvt/ios/modules/mixed/whatsapp.py:88)"]
    IOSExtraction --> Manifest["Manifest<br/>(src/mvt/ios/modules/backup/manifest.py:26)"]
    IOSExtraction --> WebkitSessionResourceLog["WebkitSessionResourceLog<br/>(src/mvt/ios/modules/mixed/webkit_session_resource_log.py:27)"]

    IOSExtraction --> TemporarySQLiteConnection["TemporarySQLiteConnection<br/>(src/mvt/ios/modules/base.py:24)"]
    IOSExtraction --> RecoverSQLite["_recover_sqlite_db_if_needed()<br/>(src/mvt/ios/modules/base.py:65)"]
    IOSExtraction --> OpenSQLite["_open_sqlite_db()<br/>(src/mvt/ios/modules/base.py:120)"]
```
*Diagram 1: iOS Module Base Architecture and SQLite Integration*

Sources: [src/mvt/ios/modules/base.py:24-64](), [src/mvt/ios/modules/mixed/sms.py:28-48]()

## SQLite and Plist Handling

iOS forensic modules frequently interact with SQLite databases and binary or XML property lists (`plist`). 

### SQLite Recovery and Safe Connection
When interacting with live or extracted SQLite databases that may suffer from corruption, `IOSExtraction` uses `TemporarySQLiteConnection` [src/mvt/ios/modules/base.py:24-36]() and `_recover_sqlite_db_if_needed()` [src/mvt/ios/modules/base.py:65-119](). If a database scan encounters a malformed disk image error, MVT spawns the system `sqlite3` utility to execute a `.clone` operation into a secure temporary directory (`mvt_sqlite_recover_`), ensuring forensic integrity without mutating source files [src/mvt/ios/modules/base.py:93-118](). Read-only URIs with WAL (Write-Ahead Logging) sidecar file replication are handled automatically in `_open_sqlite_db()` [src/mvt/ios/modules/base.py:120-144]().

### Plist Parsing
Structured metadata and system property files (such as manifest files and Safari resource logs) are parsed using Python's standard `plistlib` module [src/mvt/ios/modules/backup/manifest.py:10](), [src/mvt/ios/modules/mixed/webkit_session_resource_log.py:8](). Modules such as `Manifest` implement helper strategies (e.g., `_get_key()`) to seamlessly handle dictionary keys stored as either `str` or `bytes` types [src/mvt/ios/modules/backup/manifest.py:47-55]().

Sources: [src/mvt/ios/modules/base.py:24-144](), [src/mvt/ios/modules/backup/manifest.py:47-55]()

## Module Categories: Backup, Filesystem, and Mixed

iOS forensic modules are partitioned based on their execution compatibility:
- **Backup Modules**: Designed specifically for iTunes/Finder backup directory structures (e.g., querying `Manifest.db` tables via `Manifest` [src/mvt/ios/modules/backup/manifest.py:26]()).
- **Filesystem Modules**: Operate directly on extracted full filesystem root layouts (e.g., Keychain analytics, shutdown logs, and cache files).
- **Mixed Modules**: Capable of resolving paths across both backup database representations and raw filesystem directory trees (e.g., `SMS` [src/mvt/ios/modules/mixed/sms.py:28](), `Whatsapp` [src/mvt/ios/modules/mixed/whatsapp.py:88](), and `WebkitSessionResourceLog` [src/mvt/ios/modules/mixed/webkit_session_resource_log.py:27]()).

```mermaid
graph TD
    ExtractionEngine["IOSExtraction Execution Engine"] --> BackupCat["Backup-Specific Modules<br/>Manifest<br/>(src/mvt/ios/modules/backup/manifest.py)"]
    ExtractionEngine --> FSCat["Filesystem-Specific Modules<br/>Analytics, CacheFiles, Netusage<br/>(src/mvt/ios/modules/fs/)"]
    ExtractionEngine --> MixedCat["Mixed Target Modules"]

    MixedCat --> SMSMod["SMS<br/>(src/mvt/ios/modules/mixed/sms.py)"]
    MixedCat --> WAMod["Whatsapp<br/>(src/mvt/ios/modules/mixed/whatsapp.py)"]
    MixedCat --> WebKitMod["WebkitSessionResourceLog<br/>(src/mvt/ios/modules/mixed/webkit_session_resource_log.py)"]

    SMSMod --> QuerySMS["SELECT message.*, handle.id FROM message, handle"]
    WAMod --> QueryWA["CHAT_SESSIONS_QUERY & LID_PAIRS_QUERY"]
    WebKitMod --> PlistParse["plistlib.load(handle)"]
```
*Diagram 2: Concrete Forensic Module Subclasses and Data Extraction Routines*

Sources: [src/mvt/ios/modules/backup/manifest.py:26-30](), [src/mvt/ios/modules/mixed/sms.py:28-48](), [src/mvt/ios/modules/mixed/whatsapp.py:39-67](), [src/mvt/ios/modules/mixed/webkit_session_resource_log.py:27-34]()

## Output JSON Files, Timelines, and IOC Matching

As modules execute their parsing loops (e.g., `SMS.run()` [src/mvt/ios/modules/mixed/sms.py:109](), `Whatsapp` [src/mvt/ios/modules/mixed/whatsapp.py:88](), or `WebkitSessionResourceLog._extract_browsing_stats()` [src/mvt/ios/modules/mixed/webkit_session_resource_log.py:136]()), they populate internal result lists and timelines.

- **Record Serialization**: Each module implements a `serialize(record)` method [src/mvt/ios/modules/mixed/sms.py:49](), [src/mvt/ios/modules/mixed/whatsapp.py:111]() to format atomic forensic records into standardized timeline events.
- **Indicator Matching**: Modules invoke `check_indicators()` [src/mvt/ios/modules/mixed/sms.py:72](), [src/mvt/ios/modules/mixed/whatsapp.py:182](), [src/mvt/ios/modules/mixed/webkit_session_resource_log.py:69]() to compare parsed records (such as extracted SMS message URLs or web redirect chains) against loaded STIX2 indicators using batch URL checking (`indicators.check_url_batches()`) [src/mvt/ios/modules/mixed/sms.py:96]().
- **Generated Artifacts**: Execution writes out comprehensive JSON results, specialized `*_detected.json` files for indicator hits, and chronological CSV timelines.

Sources: [tests/ios_backup/test_sms.py:16-40](), [src/mvt/ios/modules/mixed/sms.py:49-108]()

## Availability and Data Source Constraints

Module availability depends strictly on whether the underlying acquisition is an unencrypted backup, an encrypted backup, or a full filesystem dump:
- **Unencrypted Backups**: Limited to standard files included by Apple in unencrypted iTunes/Finder backups (omitting sensitive databases such as full call history, certain web session logs, and restricted application containers).
- **Encrypted Backups**: Unlocks encrypted container domains, allowing extraction of rich communication histories, Safari browser states, and authentication caches.
- **Filesystem Dumps**: Provides total visibility across all system domains, daemon logs (`shutdown.log`), cache databases (`Cache.db`), and raw application container file paths.

Sources: [src/mvt/ios/modules/base.py:38-64](), [src/mvt/ios/modules/mixed/sms.py:20-25]()

---

# Page: iOS Version Management

# iOS Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/add-issue-to-project.yml](.github/workflows/add-issue-to-project.yml)
- [.github/workflows/mypy.yml](.github/workflows/mypy.yml)
- [.github/workflows/publish-release-docker.yml](.github/workflows/publish-release-docker.yml)
- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/scripts/update-ios-releases.py](.github/workflows/scripts/update-ios-releases.py)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/update-ios-data.yml](.github/workflows/update-ios-data.yml)
- [src/mvt/ios/data/ios_models.json](src/mvt/ios/data/ios_models.json)
- [src/mvt/ios/data/ios_versions.json](src/mvt/ios/data/ios_versions.json)
- [tests/test_ios_versions.py](tests/test_ios_versions.py)

</details>



## Purpose and Scope

The iOS Version Management system within MVT handles the tracking, updating, and verification of iOS version and model information. This system is essential for determining whether a device's iOS version is outdated, which could indicate security vulnerabilities or unpatched exploits. For information about the broader iOS analysis capabilities, see [iOS Analysis](#3).

Sources: [src/mvt/ios/data/ios_versions.json](), [src/mvt/ios/data/ios_models.json]()

## iOS Version and Model Databases

MVT maintains structured reference databases for iOS releases and hardware models inside the package data directory.

- `src/mvt/ios/data/ios_versions.json`: Contains an array of objects mapping iOS build numbers and version strings.
- `src/mvt/ios/data/ios_models.json`: Maps hardware identifiers (e.g., `iPhone14,2`) to user-friendly model descriptions (e.g., `iPhone 13 Pro`).

### Data Structures

| Database File | Key Fields | Description |
|---------------|------------|-------------|
| `ios_versions.json` | `build`, `version` | Associates Apple build identifiers with public release versions. |
| `ios_models.json` | `identifier`, `description` | Connects device board/hardware identifiers with commercial names. |

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        VJSON["src/mvt/ios/data/ios_versions.json"]
        MJSON["src/mvt/ios/data/ios_models.json"]
        CheckFn["mvt.ios.versions.is_ios_version_outdated"]
    end
    
    VJSON -->|"Provides build mapping"| CheckFn
    MJSON -->|"Provides model mapping"| DeviceAnalysis["Device Forensic Analysis"]
    CheckFn -->|"Reports outdated status"| DeviceAnalysis
```

Sources: [src/mvt/ios/data/ios_versions.json:1-1279](), [src/mvt/ios/data/ios_models.json:1-234](), [tests/test_ios_versions.py:6-13]()

## Automated Update Mechanism

MVT employs a GitHub Actions workflow to automatically keep its iOS version database current by querying Apple's developer release feeds.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        Workflow[".github/workflows/update-ios-data.yml"]
        Script[".github/workflows/scripts/update-ios-releases.py"]
        TargetJSON["src/mvt/ios/data/ios_versions.json"]
    end
    
    Workflow -->|"Executes every 6h"| Script
    Script -->|"download_apple_rss()"| AppleRSS["Apple RSS Feed"]
    Script -->|"parse_latest_ios_versions()"| ParsedData["Parsed Versions"]
    Script -->|"update_mvt()"| TargetJSON
```

Sources: [.github/workflows/update-ios-data.yml:1-32](), [.github/workflows/scripts/update-ios-releases.py:1-96]()

### Update Workflow Implementation

The automated update pipeline functions through the following components:

1. **GitHub Workflow Definition**: [.github/workflows/update-ios-data.yml]() defines a scheduled cron job (`0 */6 * * *`) and workflow dispatch trigger that installs Python dependencies (`packaging`) and invokes the update script.
2. **RSS Extraction Script**: [.github/workflows/scripts/update-ios-releases.py]() downloads the Apple RSS feed from `https://developer.apple.com/news/releases/rss/releases.rss`, parses XML items via `minidom`, and extracts build/version combinations using regular expressions.
3. **Database Merge and Sort**: The `update_mvt()` function loads `src/mvt/ios/data/ios_versions.json`, checks for missing build identifiers, appends new entries, sorts them using `packaging.version.Version`, and saves the updated JSON file.

Sources: [.github/workflows/update-ios-data.yml:1-32](), [.github/workflows/scripts/update-ios-releases.py:13-96]()

## Version Checking Functionality

MVT provides version validation logic via the `is_ios_version_outdated()` utility function, which evaluates whether a target build or version string lags behind the latest cataloged releases.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        InputVal["Target iOS Build/Version"] --> CheckFunc["mvt.ios.versions.is_ios_version_outdated()"]
        CheckFunc --> LoadDB["Load ios_versions.json"]
        LoadDB --> Compare["Compare Version/Build"]
        Compare --> ReturnRes["Return Boolean Result"]
    end
```

Sources: [tests/test_ios_versions.py:6-13]()

### Testing and Validation

Test coverage for version management is implemented in `tests/test_ios_versions.py`. The test suite verifies:
- Recognition of historical builds like `"20B110"` as outdated.
- Evaluation of version strings such as `"16.3"`.
- Correct handling of non-outdated or futuristic version strings like `"38.2"`.

Sources: [tests/test_ios_versions.py:9-13]()

## Integration with Device Analysis

Version data loaded from `ios_versions.json` and `ios_models.json` is integrated directly into forensic extraction workflows. When parsing system info plists or backup manifests, MVT correlates hardware identifiers and build numbers to report device posture, highlighting potential exposure to unpatched vulnerabilities.

Sources: [src/mvt/ios/data/ios_versions.json](), [src/mvt/ios/data/ios_models.json](), [tests/test_ios_versions.py:6]()

---

# Page: iOS Sysdiagnose Analysis

# iOS Sysdiagnose Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ios/sysdiagnose.md](docs/ios/sysdiagnose.md)
- [src/mvt/ios/cmd_check_sysdiagnose.py](src/mvt/ios/cmd_check_sysdiagnose.py)
- [src/mvt/ios/command_modules.py](src/mvt/ios/command_modules.py)
- [src/mvt/ios/modules/sysdiagnose/__init__.py](src/mvt/ios/modules/sysdiagnose/__init__.py)
- [src/mvt/ios/modules/sysdiagnose/base.py](src/mvt/ios/modules/sysdiagnose/base.py)
- [src/mvt/ios/modules/sysdiagnose/sysdiagnose_info.py](src/mvt/ios/modules/sysdiagnose/sysdiagnose_info.py)
- [tests/common/test_command_modules.py](tests/common/test_command_modules.py)
- [tests/ios_sysdiagnose/__init__.py](tests/ios_sysdiagnose/__init__.py)
- [tests/ios_sysdiagnose/test_sysdiagnose_info.py](tests/ios_sysdiagnose/test_sysdiagnose_info.py)
- [tests/test_check_ios_sysdiagnose.py](tests/test_check_ios_sysdiagnose.py)
- [tests/test_cmd_check_sysdiagnose.py](tests/test_cmd_check_sysdiagnose.py)

</details>



## Purpose and Scope
This page documents the technical implementation of iOS sysdiagnose analysis within the Mobile Verification Toolkit (MVT). It covers the `mvt-ios check-sysdiagnose` command (`CmdIOSCheckSysdiagnose`), the `SysdiagnoseExtraction` base class for custom and built-in modules, the sysdiagnose module registry (`SYSDIAGNOSE_MODULES`), and the specific forensic artifacts recoverable from sysdiagnose archives (`.tar.gz`) or extracted directories.

Sources: `docs/ios/sysdiagnose.md:1-18]`, `src/mvt/ios/cmd_check_sysdiagnose.py:26-66`

---

## 1. The `check-sysdiagnose` Command Architecture

The `check-sysdiagnose` command is orchestrated by the `CmdIOSCheckSysdiagnose` class, which inherits from the shared `Command` execution framework [src/mvt/ios/cmd_check_sysdiagnose.py:17-26](). It accepts either an expanded directory or a gzip-compressed tar archive (`.tar.gz`) containing a sysdiagnose bundle [src/mvt/ios/cmd_check_sysdiagnose.py:86-119]().

### Initialization and Safety Controls (`init`)
During the initialization phase (`init()`), MVT determines whether the target path is a directory or an archive file:

1. **Directory Mode**: Iterates through the directory using `os.walk`, ignoring AppleDouble sidecar files (`._*`) and tracking `.ips` crash logs via `_add_ips_file()` [src/mvt/ios/cmd_check_sysdiagnose.py:86-99]().
2. **Archive Mode**: Opens the archive via `tarfile.open(..., "r:gz")` and invokes `_extract_sysdiagnose_archive()` into a secure temporary directory (`TemporaryDirectory`) [src/mvt/ios/cmd_check_sysdiagnose.py:101-125]().

To protect against path traversal vulnerabilities and malicious archives, the extraction routine enforces strict checks on archive members [src/mvt/ios/cmd_check_sysdiagnose.py:129-169]():
- Rejects absolute paths or members containing `..` path traversal sequences [src/mvt/ios/cmd_check_sysdiagnose.py:130-133]().
- Validates that extracted destination paths remain strictly relative to the temporary extraction root [src/mvt/ios/cmd_check_sysdiagnose.py:135-138]().
- Skips AppleDouble metadata files (`._*`) [src/mvt/ios/cmd_check_sysdiagnose.py:145-146]().
- Materializes only regular files and directories (`member.isfile()` / `member.isdir()`), explicitly ignoring symbolic links, hard links, and device nodes [src/mvt/ios/cmd_check_sysdiagnose.py:149-157]().

```mermaid
graph TD
    Start[CmdIOSCheckSysdiagnose.init] --> CheckType{Target Path Type?}
    CheckType -->|Directory| WalkDir[os.walk directory tree]
    CheckType -->|Archive .tar.gz| OpenTar[tarfile.open r:gz]
    
    OpenTar --> Extract[CmdIOSCheckSysdiagnose._extract_sysdiagnose_archive]
    Extract --> MemberLoop[Iterate tarfile members]
    
    MemberLoop --> ValidatePath{Path Safe & Relative?}
    ValidatePath -->|No| Skip[Skip Unsafe Member]
    ValidatePath -->|Yes| CheckTypeMember{Member Type?}
    
    CheckTypeMember -->|Directory| Mkdir[Create Directory]
    CheckTypeMember -->|Symlink/Device| Skip
    CheckTypeMember -->|Regular File| CopyFile[Extract File to TemporaryDirectory]
    
    WalkDir --> RegFiles[Populate sysdiagnose_files & ips_files]
    CopyFile --> RegFiles
```
Sources: `src/mvt/ios/cmd_check_sysdiagnose.py:26-170]`, `tests/test_cmd_check_sysdiagnose.py:91-124`

---

## 2. The `SysdiagnoseExtraction` Base Class

Custom and built-in sysdiagnose forensic modules inherit from `SysdiagnoseExtraction`, which extends `MVTModule` [src/mvt/ios/modules/sysdiagnose/base.py:18-19](). It abstracts away whether the underlying data source is a raw directory or an extracted tar archive.

### Core Methods and Helpers
- `from_sysdiagnose_folder(target_path, sysdiagnose_files)`: Initializes state for directory-backed analysis, recording `parent_path` and `files` [src/mvt/ios/modules/sysdiagnose/base.py:44-48]().
- `from_sysdiagnose_tar(sysdiagnose_archive, sysdiagnose_files)`: Initializes state for archive-backed analysis, storing the `tarfile.TarFile` handle and `tar_files` list [src/mvt/ios/modules/sysdiagnose/base.py:50-54]().
- `_get_files_by_pattern(pattern)`: Filters available files using `fnmatch.filter` against either `tar_files` or `files` [src/mvt/ios/modules/sysdiagnose/base.py:90-92]().
- `_get_file_content(file_path)`: Safely retrieves raw `bytes` for a given file path from disk or via `tar.extractfile()` [src/mvt/ios/modules/sysdiagnose/base.py:94-105]().
- `_extract_timezone()`: Parses `sysdiagnose.log` filenames to extract the archive generation timestamp and its offset, falling back to `timezone.utc` if unavailable [src/mvt/ios/modules/sysdiagnose/base.py:56-88]().

```mermaid
graph LR
    Module[SysdiagnoseExtraction] -->|Folder Mode| FolderInit[from_sysdiagnose_folder]
    Module -->|Tar Mode| TarInit[from_sysdiagnose_tar]
    
    FolderInit --> ReadDisk[Open file from parent_path]
    TarInit --> ReadTar[Extract from tarfile handle]
    
    ReadDisk --> Helpers[_get_files_by_pattern / _get_file_content]
    ReadTar --> Helpers
```
Sources: `src/mvt/ios/modules/sysdiagnose/base.py:18-106]`

---

## 3. Sysdiagnose Module Registry and `SysdiagnoseInfo`

The sysdiagnose module registry is defined in `src/mvt/ios/modules/sysdiagnose/__init__.py` and currently registers the core `SysdiagnoseInfo` analyzer [src/mvt/ios/modules/sysdiagnose/__init__.py:1-11](). Furthermore, `IOS_CHECK_IOCS_MODULES` includes sysdiagnose modules when re-checking historical indicators [src/mvt/ios/command_modules.py:14-23]().

### `SysdiagnoseInfo` Implementation
`SysdiagnoseInfo` extracts critical device telemetry and provenance metadata from four primary locations within the sysdiagnose bundle [src/mvt/ios/modules/sysdiagnose/sysdiagnose_info.py:40-51]():

1. **Remotectl Dump State (`remotectl_dumpstate.txt`)**: Extracts device properties such as `ProductType`, `OSVersion`, `SerialNumber`, and `RegionCode` from the `Properties` block [src/mvt/ios/modules/sysdiagnose/sysdiagnose_info.py:159-174]().
2. **Mobile Activation Request (`logs/MobileActivation/collection_oob_request.txt`)**: Parses the JSON body for `serial-number`, `productType`, `imei`, `udid`, `meid`, and `os-build` [src/mvt/ios/modules/sysdiagnose/sysdiagnose_info.py:133-157]().
3. **App Store Daemon Database (`logs/appinstallation/appstored.sqlitedb`)**: Queries SQLite tables (`asset` and `job_software`) to recover Apple ID account names and email addresses [src/mvt/ios/modules/sysdiagnose/sysdiagnose_info.py:90-132](). 
   - *WAL Support*: Implements `_copy_sqlite_db()` to safely copy SQLite databases alongside their `-wal` and `-shm` sidecar files into a temporary directory, ensuring uncommitted transactions are fully queryable [src/mvt/ios/modules/sysdiagnose/sysdiagnose_info.py:73-89]().
4. **Sysdiagnose Log (`sysdiagnose.log`)**: Extracts the original archive filename and creation timestamp [src/mvt/ios/modules/sysdiagnose/sysdiagnose_info.py:175-184]().

Sources: `src/mvt/ios/modules/sysdiagnose/__init__.py:1-11]`, `src/mvt/ios/modules/sysdiagnose/sysdiagnose_info.py:40-184]`, `src/mvt/ios/command_modules.py:14-23]`

---

## 4. Recoverable Artifacts and Data Flow

Sysdiagnose archives encompass extensive diagnostic logs, crash reports, and system telemetry. MVT processes these artifacts and serializes results into standard JSON outputs.

### Generated Output Artifacts
When running `mvt-ios check-sysdiagnose --output ./results`, MVT generates:
- `sysdiagnose_info.json`: Contains structured device metadata recovered by `SysdiagnoseInfo` [docs/ios/sysdiagnose.md:3-5]().
- `.ips` Crash Reports: Tracked via `CmdIOSCheckSysdiagnose.ips_files` with parsed `bug_type` headers [src/mvt/ios/cmd_check_sysdiagnose.py:67-79]().

```mermaid
graph TD
    Archive["Sysdiagnose Archive (.tar.gz) or Folder"] --> Cmd[CmdIOSCheckSysdiagnose]
    Cmd --> Init[CmdIOSCheckSysdiagnose.init]
    
    Init --> SafeExtract["Secure Extraction (Prevent Path Traversal)"]
    SafeExtract --> ModuleExec["Module Execution Loop (SysdiagnoseExtraction subclasses)"]
    
    ModuleExec --> SysInfo[SysdiagnoseInfo]
    ModuleExec --> CustomMods[Custom Modules via --load-module]
    
    SysInfo --> Remotectl["remotectl_dumpstate.txt"]
    SysInfo --> Activation["MobileActivation collection_oob_request.txt"]
    SysInfo --> AppStored["appstored.sqlitedb (+WAL sidecars)"]
    
    SysInfo --> OutputJSON["sysdiagnose_info.json"]
    CustomMods --> ModuleJSON["[module_slug].json"]
```
Sources: `docs/ios/sysdiagnose.md:1-18]`, `src/mvt/ios/cmd_check_sysdiagnose.py:67-170]`, `src/mvt/ios/modules/sysdiagnose/sysdiagnose_info.py:73-174]`

---

# Page: Android Analysis

# Android Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/android/adb.md](docs/android/adb.md)
- [docs/android/intrusion_logs.md](docs/android/intrusion_logs.md)
- [docs/android/methodology.md](docs/android/methodology.md)
- [src/mvt/android/artifacts/file_timestamps.py](src/mvt/android/artifacts/file_timestamps.py)
- [src/mvt/android/artifacts/getprop.py](src/mvt/android/artifacts/getprop.py)
- [src/mvt/android/cli.py](src/mvt/android/cli.py)
- [src/mvt/android/modules/androidqf/base.py](src/mvt/android/modules/androidqf/base.py)
- [src/mvt/android/modules/bugreport/base.py](src/mvt/android/modules/bugreport/base.py)
- [src/mvt/android/modules/bugreport/dumpsys_getprop.py](src/mvt/android/modules/bugreport/dumpsys_getprop.py)
- [src/mvt/android/modules/bugreport/fs_timestamps.py](src/mvt/android/modules/bugreport/fs_timestamps.py)
- [src/mvt/common/help.py](src/mvt/common/help.py)
- [src/mvt/ios/cli.py](src/mvt/ios/cli.py)
- [tests/android/test_artifact_getprop.py](tests/android/test_artifact_getprop.py)
- [tests/test_check_android_bugreport.py](tests/test_check_android_bugreport.py)

</details>



## Purpose and Scope

This page provides a high-level overview of Mobile Verification Toolkit's (MVT) Android forensic analysis capabilities, data acquisition methods, and artifact parser architecture. Android analysis centers on the `mvt-android` command-line interface, which orchestrates artifact processing from static archives, system dumps, and logs [src/mvt/android/cli.py:1-211](), [docs/android/methodology.md:1-24]().

Because Android device fragmentation and security architectures limit live direct access, MVT relies on structured static acquisitions and diagnostic exports [docs/android/methodology.md:1-6](). 

For detailed technical descriptions, refer to the child pages:
- **Android Data Sources**: [Android Data Sources](#4.1) — Acquisition methods, bugreports, AndroidQF archives, and the removal of live ADB inspection [docs/android/methodology.md:7-68]().
- **Android Backup Analysis**: [Android Backup Analysis](#4.2) — Decryption, decompression, tar extraction, and SMS/MMS parsing from `.ab` files.
- **Android System Parsing**: [Android System Parsing](#4.3) — Overview of dumpsys parsing, getprop, settings, mounts, processes, and crash analysis.
- **Android Quick Forensics**: [Android Quick Forensics (AndroidQF)](#4.4) — Composite archive analysis workflow, file collections, and VirusTotal APK hash checking [docs/android/methodology.md:9-55]().
- **Android Intrusion Logs**: [Android Intrusion Logs](#4.5) — Analysis of security events, DNS resolution, and outbound connections from structured Advanced Protection logs [docs/android/intrusion_logs.md:1-82]().

Sources: [src/mvt/android/cli.py:1-211](), [docs/android/methodology.md:1-68](), [docs/android/intrusion_logs.md:1-82]()

---

## Android Forensic Capabilities & Architecture

The `mvt-android` execution engine processes forensic inputs through registered modular parsers, cross-referencing extracted artifacts against STIX2-formatted Indicators of Compromise (IOCs). 

```mermaid
graph TB
    CLI["cli.py (mvt-android)"]
    
    subgraph "Commands"
        CB["check-bugreport<br/>CmdAndroidCheckBugreport"]
        CQF["check-androidqf<br/>CmdAndroidCheckAndroidQF"]
        CIL["check-intrusion-logs<br/>CmdAndroidCheckIntrusionLogs"]
        CAB["check-backup<br/>CmdAndroidCheckBackup"]
    end
    
    subgraph "Artifact Parsers"
        GP["GetProp<br/>getprop.py"]
        TS["Tombstones<br/>BugReportModule"]
        FS["FileTimestampsArtifact<br/>fs_timestamps.py"]
    end
    
    CLI --> CB
    CLI --> CQF
    CLI --> CIL
    CLI --> CAB
    
    CB --> GP
    CB --> TS
    CB --> FS
    CQF --> CB
    CQF --> CAB
```
*Figure 1: Architectural bridge from CLI entry points in `src/mvt/android/cli.py` to artifact parsers.*

Sources: [src/mvt/android/cli.py:120-211](), [src/mvt/android/modules/bugreport/base.py:17-156]()

---

## Android Data Sources

MVT supports multiple standardized archival formats for Android forensics. Direct inspection over ADB (`check-adb`) has been deprecated and removed in favor of offline reproducible acquisitions using [AndroidQF](https://github.com/mvt-project/androidqf) and bugreport dumps [docs/android/methodology.md:65-68](), [docs/android/adb.md:1-29]().

```mermaid
graph LR
    subgraph "Acquisition Inputs"
        AB[".ab Backup Archive"]
        BR["Bugreport ZIP Archive"]
        AQF["AndroidQF Composite Archive"]
        IL["Intrusion Logs Directory/ZIP"]
    end
    
    subgraph "MVT Commands"
        CmdAB["check-backup"]
        CmdBR["check-bugreport"]
        CmdQF["check-androidqf"]
        CmdIL["check-intrusion-logs"]
    end
    
    AB --> CmdAB
    BR --> CmdBR
    AQF --> CmdQF
    IL --> CmdIL
    AQF -.-> CmdAB
    AQF -.-> CmdBR
```
*Figure 2: Data source mapping to underlying `mvt-android` extraction subcommands.*

For comprehensive details on backup formats, bugreport layouts, and wrapper archives, see [Android Data Sources](#4.1).

Sources: [docs/android/methodology.md:7-39](), [docs/android/adb.md:1-29](), [docs/android/intrusion_logs.md:23-50]()

---

## Artifact Parser Architecture

The artifact parsing layer transforms raw system dump sections, logs, and properties into normalized dictionary representations that are evaluated against `Indicators` [src/mvt/android/artifacts/getprop.py:28-73]().

```mermaid
graph TD
    RawContent["Raw System Output<br/>(e.g., dumpstate.txt)"] --> Parser["AndroidArtifact Subclass<br/>(e.g., GetProp.parse)"]
    Parser --> Structured["Structured Results List<br/>self.results"]
    Structured --> IndicatorCheck["check_indicators()<br/>Match vs STIX2 IOCs"]
    IndicatorCheck --> AlertStore["AlertStore<br/>Critical / Medium Alerts"]
    IndicatorCheck --> Serialization["Timeline & JSON Output"]
```
*Data Processing Flow in Android Artifact Parsers.*

For detailed breakdowns of individual system parsers, see [Android System Parsing](#4.3), [Dumpsys Artifact Parsers](#4.3.1), [Settings, Getprop and System State](#4.3.2), and [Tombstone Crash Analysis](#4.3.3).

Sources: [src/mvt/android/artifacts/getprop.py:28-73](), [src/mvt/android/modules/bugreport/base.py:108-156]()

---

## Quick Forensics and Intrusion Logging

Modern Android triage in MVT strongly emphasizes composite data sources:
1. **AndroidQF**: Gathers raw package information, file attributes, running processes, and settings into a standard structure [docs/android/methodology.md:9-26](). Optional VirusTotal lookups allow APK hash validation [docs/android/methodology.md:41-55]().
2. **Advanced Protection Intrusion Logs**: Structured JSON logs tracking DNS queries, network connections, and security events [docs/android/intrusion_logs.md:1-38]().

For details on configuration options, module registries, and scanning workflows, refer to [Android Quick Forensics (AndroidQF)](#4.4) and [Android Intrusion Logs](#4.5).

Sources: [docs/android/methodology.md:9-64](), [docs/android/intrusion_logs.md:1-78]()

---

# Page: Android Data Sources

# Android Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/android/adb.md](docs/android/adb.md)
- [docs/android/backup.md](docs/android/backup.md)
- [docs/android/intrusion_logs.md](docs/android/intrusion_logs.md)
- [docs/android/methodology.md](docs/android/methodology.md)
- [docs/ios/records.md](docs/ios/records.md)
- [src/mvt/android/cmd_check_androidqf.py](src/mvt/android/cmd_check_androidqf.py)
- [src/mvt/android/cmd_check_backup.py](src/mvt/android/cmd_check_backup.py)
- [src/mvt/android/cmd_check_bugreport.py](src/mvt/android/cmd_check_bugreport.py)
- [src/mvt/android/cmd_check_intrusion_logs.py](src/mvt/android/cmd_check_intrusion_logs.py)
- [src/mvt/common/cmd_check_iocs.py](src/mvt/common/cmd_check_iocs.py)
- [src/mvt/common/module_types.py](src/mvt/common/module_types.py)
- [src/mvt/ios/cmd_check_backup.py](src/mvt/ios/cmd_check_backup.py)
- [src/mvt/ios/cmd_check_fs.py](src/mvt/ios/cmd_check_fs.py)
- [tests/android/test_check_backup_optional_failure.py](tests/android/test_check_backup_optional_failure.py)
- [tests/test_check_android_androidqf.py](tests/test_check_android_androidqf.py)
- [tests/test_check_ios_backup.py](tests/test_check_ios_backup.py)

</details>



This document describes the various Android data sources that MVT can analyze, detailing their acquisition methods, capabilities, limitations, and architectural integration. Android forensic analysis presents unique challenges due to limited device observability and inconsistent diagnostic logging across vendors. MVT supports structured static acquisition artifacts rather than live extraction.

---

## Overview of Android Acquisition Methods

MVT supports four primary static acquisition sources for Android forensic analysis: Android Backup files (`.ab`), bugreport archives (`bugreport.zip`), Android Quick Forensics (`AndroidQF`) composite archives, and structured Android Intrusion Logs. 

Direct live device acquisition via the Android Debug Bridge (`check-adb`) has been removed from MVT. Direct ADB extraction proved error-prone and frequently resulted in inconsistent data collection between live sessions and standardized forensic bundles [docs/android/methodology.md:65-68](). Consequently, MVT relies on pre-acquired artifacts, with **AndroidQF** serving as the recommended standard workflow [docs/android/methodology.md:9-62]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SF["AndroidQF Composite Archive"]
        BF[".ab Backup File"]
        BR["Bugreport Archive"]
        IL["Intrusion Logs"]
    end

    subgraph "CodeEntitySpace"
        AQF_CMD["CmdAndroidCheckAndroidQF<br/>src/mvt/android/cmd_check_androidqf.py"]
        BK_CMD["CmdAndroidCheckBackup<br/>src/mvt/android/cmd_check_backup.py"]
        BR_CMD["CmdAndroidCheckBugreport<br/>src/mvt/android/cmd_check_bugreport.py"]
        IL_CMD["CmdAndroidCheckIntrusionLogs<br/>src/mvt/android/cmd_check_intrusion_logs.py"]
        
        AQF_MOD["ANDROIDQF_MODULES"]
        BK_MOD["BACKUP_MODULES"]
        BR_MOD["BUGREPORT_MODULES"]
        IL_MOD["INTRUSION_LOGS_MODULES"]
    end

    SF --> AQF_CMD
    BF --> BK_CMD
    BR --> BR_CMD
    IL --> IL_CMD

    AQF_CMD --> AQF_MOD
    BK_CMD --> BK_MOD
    BR_CMD --> BR_MOD
    IL_CMD --> IL_MOD

    style AQF_CMD fill:#f9f9f9
    style BK_CMD fill:#f9f9f9
    style BR_CMD fill:#f9f9f9
    style IL_CMD fill:#f9f9f9
```

Sources: [src/mvt/android/cmd_check_androidqf.py:41-76](), [src/mvt/android/cmd_check_backup.py:35-70](), [src/mvt/android/cmd_check_bugreport.py:23-57](), [src/mvt/android/cmd_check_intrusion_logs.py:23-60](), [docs/android/methodology.md:9-68]()

---

## Android Backup Files (`.ab`)

Android backup files (`.ab` extension) contain application data exported via the legacy `adb backup` mechanism [docs/android/backup.md:1-5](). Although Android has largely migrated to cloud synchronization and many app developers opt out of local exports, backup files remain valuable for recovering SMS and MMS messages [docs/android/backup.md:3-7]().

### Implementation and Processing

Backup analysis is orchestrated by `CmdAndroidCheckBackup` in `src/mvt/android/cmd_check_backup.py` [src/mvt/android/cmd_check_backup.py:35-37]() using the `BACKUP_MODULES` registry [src/mvt/android/cmd_check_backup.py:26](). When an `.ab` file is provided, `CmdAndroidCheckBackup.from_ab()` performs the following steps:
1. Parses the backup header using `parse_ab_header()` [src/mvt/android/cmd_check_backup.py:77]() from `src/mvt/android/parsers/backup.py`.
2. Checks encryption parameters (`header["encryption"] != "none"`) [src/mvt/android/cmd_check_backup.py:87]().
3. Prompts for or loads the backup password using `prompt_or_load_android_backup_password()` [src/mvt/android/cmd_check_backup.py:88]() (supporting CLI flags `--backup-password`, environment variable `MVT_ANDROID_BACKUP_PASSWORD`, or interactive prompting) [docs/android/backup.md:38-42]().
4. Decrypts and unpacks the backup stream via `parse_backup_file()` [src/mvt/android/cmd_check_backup.py:95]() using PBKDF2 and AES-256 decryption.
5. Loads the resulting tar archive into memory (`tarfile.open`) to extract application and SMS database paths [src/mvt/android/cmd_check_backup.py:112-122]().

Alternatively, analysts can unpack `.ab` files externally using the Java-based Android Backup Extractor (ABE) or `ab-decrypt` and pass the resulting directory to `check-backup` [docs/android/backup.md:46-59]().

### Capabilities and Limitations
- **Capabilities:** High-fidelity SMS/MMS extraction (`com.android.providers.telephony`), URL harvesting from message bodies into `urls.json` [docs/android/backup.md:61-65]().
- **Limitations:** Deprecated by Google, limited app support due to developer opt-outs, and encryption hurdles requiring user credentials [docs/android/backup.md:3-7]().

Sources: [src/mvt/android/cmd_check_backup.py:35-164](), [docs/android/backup.md:1-65]()

---

## Bugreport Archives (`bugreport.zip`)

Android bugreports are comprehensive diagnostic ZIP archives generated by the `adb bugreport` command. They bundle system logs, process dumps, and crash artifacts into a single container.

### Implementation and Processing

Bugreport analysis is handled by `CmdAndroidCheckBugreport` in `src/mvt/android/cmd_check_bugreport.py` [src/mvt/android/cmd_check_bugreport.py:23-23]() using the `BUGREPORT_MODULES` registry [src/mvt/android/cmd_check_bugreport.py:18](). 

The command supports initialization from either a compressed ZIP archive (`from_zip()`) or an uncompressed directory (`from_dir()`) [src/mvt/android/cmd_check_bugreport.py:63-78](). During initialization, `_resolve_device_timezone()` extracts `persist.sys.timezone` from the `------ SYSTEM PROPERTIES` section of the internal `dumpstate` file to ensure correct wall-clock timestamp interpretation [src/mvt/android/cmd_check_bugreport.py:106-136]().

### Capabilities and Limitations
- **Capabilities:** Access to historical crash dumps (tombstones), system properties, package states, and deep diagnostic logs (`dumpstate.txt`). Essential for post-incident analysis.
- **Limitations:** Data format can vary significantly across Android versions and device manufacturers, making automated parsing prone to structural shifts [docs/android/methodology.md:4-5]().

Sources: [src/mvt/android/cmd_check_bugreport.py:23-154](), [docs/android/methodology.md:1-6]()

---

## Android Quick Forensics (AndroidQF) Archives

Android Quick Forensics (`AndroidQF`) is a composite container format that bundles an Android backup (`backup.ab`), a bugreport ZIP (`bugreport.zip`), intrusion logs, and collection metadata (`acquisition.json`, `adb_host_key.pub`) into a single uniform package [src/mvt/android/cmd_check_androidqf.py:105-139](), [docs/android/methodology.md:9-12]().

### Architecture and Data Flow

`CmdAndroidCheckAndroidQF` (`src/mvt/android/cmd_check_androidqf.py`) coordinates the analysis of AndroidQF acquisitions [src/mvt/android/cmd_check_androidqf.py:41-41](). It inspects whether the target path is a ZIP archive or an uncompressed directory, parses `acquisition.json` to extract metadata (such as acquisition timestamps and ADB host public keys), and delegates execution to nested specialized commands (`CmdAndroidCheckBugreport`, `CmdAndroidCheckBackup`, `CmdAndroidCheckIntrusionLogs`) [src/mvt/android/cmd_check_androidqf.py:81-186]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AQF_INPUT["AndroidQF Target Path<br/>(.zip or Directory)"]
    end

    subgraph "CodeEntitySpace"
        CMD["CmdAndroidCheckAndroidQF<br/>src/mvt/android/cmd_check_androidqf.py"]
        INIT["init() / _load_acquisition_context()"]
        
        SUB_BR["CmdAndroidCheckBugreport<br/>load_bugreport()"]
        SUB_BK["CmdAndroidCheckBackup<br/>load_backup()"]
        SUB_IL["CmdAndroidCheckIntrusionLogs<br/>run_intrusion_logs_cmd()"]
        
        MODS["ANDROIDQF_MODULES"]
    end

    AQF_INPUT --> CMD
    CMD --> INIT
    INIT --> SUB_BR
    INIT --> SUB_BK
    INIT --> SUB_IL
    CMD --> MODS

    style CMD fill:#f9f9f9
    style SUB_BR fill:#f9f9f9
    style SUB_BK fill:#f9f9f9
    style SUB_IL fill:#f9f9f9
```

### Capabilities and Limitations
- **Capabilities:** Complete, raw data extraction via a standalone Go-based collection binary, ensuring consistency across devices without requiring local Python or MVT dependencies on the target device [docs/android/methodology.md:13-26](). Automatically chains backup password prompting and VirusTotal APK hash lookups [docs/android/methodology.md:41-55]().
- **Limitations:** Requires the device to be unlocked during initial collection by the external `androidqf` utility.

Sources: [src/mvt/android/cmd_check_androidqf.py:41-397](), [docs/android/methodology.md:9-39]()

---

## Android Intrusion Logs

On devices enrolled in Google's Advanced Protection Mode with optional Intrusion Logging enabled, Android generates structured, encrypted security event logs [docs/android/methodology.md:57-60](). These logs capture DNS queries, outbound network connections, process starts, and ADB interactions [docs/android/methodology.md:59]().

`CmdAndroidCheckIntrusionLogs` (`src/mvt/android/cmd_check_intrusion_logs.py`) pre-loads and parses these event logs into memory via `_pre_load_events()` for high-performance consumption across `INTRUSION_LOGS_MODULES` [src/mvt/android/cmd_check_intrusion_logs.py:23-119](). When present in an AndroidQF package, these checks execute automatically alongside other forensic modules [docs/android/methodology.md:61]().

Sources: [src/mvt/android/cmd_check_intrusion_logs.py:23-119](), [docs/android/methodology.md:57-64]()

---

## Why `check-adb` Was Removed

Direct live device analysis via `check-adb` was deprecated and removed from MVT due to architectural and operational shortcomings:
1. **Inconsistent Collection:** Direct ADB execution depended heavily on the host environment's installed ADB binary version, shell utilities, and device USB driver states.
2. **Divergent Artifacts:** Live queries produced differing output structures compared to standardized static artifacts like bugreports and AndroidQF bundles.
3. **Forensic Integrity:** Static acquisitions (`AndroidQF`) preserve point-in-time state without altering device runtime memory or caches during enumeration.

Sources: [docs/android/methodology.md:65-68]()

---

# Page: Android Backup Analysis

# Android Backup Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mvt/android/artifacts/dumpsys_battery_history.py](src/mvt/android/artifacts/dumpsys_battery_history.py)
- [src/mvt/android/artifacts/dumpsys_dbinfo.py](src/mvt/android/artifacts/dumpsys_dbinfo.py)
- [src/mvt/android/modules/backup/helpers.py](src/mvt/android/modules/backup/helpers.py)
- [src/mvt/android/parsers/backup.py](src/mvt/android/parsers/backup.py)
- [src/mvt/common/password.py](src/mvt/common/password.py)
- [src/mvt/ios/modules/base.py](src/mvt/ios/modules/base.py)
- [src/mvt/ios/modules/fs/analytics.py](src/mvt/ios/modules/fs/analytics.py)
- [src/mvt/ios/modules/net_base.py](src/mvt/ios/modules/net_base.py)
- [tests/android/test_artifact_dumpsys_battery_history.py](tests/android/test_artifact_dumpsys_battery_history.py)
- [tests/android/test_artifact_dumpsys_dbinfo.py](tests/android/test_artifact_dumpsys_dbinfo.py)
- [tests/android/test_backup_module.py](tests/android/test_backup_module.py)
- [tests/android/test_backup_parser.py](tests/android/test_backup_parser.py)
- [tests/artifacts/android_backup/apps/com.android.providers.telephony/d_f/000000_sms_backup](tests/artifacts/android_backup/apps/com.android.providers.telephony/d_f/000000_sms_backup)
- [tests/artifacts/android_backup/apps/com.android.providers.telephony/d_f/000001_mms_backup](tests/artifacts/android_backup/apps/com.android.providers.telephony/d_f/000001_mms_backup)
- [tests/artifacts/android_backup/backup.ab](tests/artifacts/android_backup/backup.ab)
- [tests/artifacts/android_backup/backup2.ab](tests/artifacts/android_backup/backup2.ab)
- [tests/common/test_password.py](tests/common/test_password.py)
- [tests/test_check_android_backup.py](tests/test_check_android_backup.py)

</details>



This document details the Android backup parsing system in MVT, which processes Android backup files (`.ab` format) to extract forensic artifacts. The parsing workflow handles unencrypted, encrypted, and compressed backups, converting them into tar archives that modules can process.

For information about other Android data sources, see [Android Data Sources](#4.1). For details on modules that analyze the extracted data, see [Android System Parsing](#4.3). For the Android Quick Forensics format that bundles backups with bug reports, see [Android Quick Forensics (AndroidQF)](#4.4).

Sources: [src/mvt/android/parsers/backup.py:1-211](), [tests/android/test_backup_parser.py:1-89]()

## Android Backup File Format

Android backup files use the `.ab` extension and contain a structured header followed by payload data. The format supports encryption via AES-256 and optional zlib compression.

```mermaid
graph TB
    subgraph "Android Backup File Structure"
        HEADER["Header Section"]
        VERSION["Version Line (1 or 5)"]
        COMPRESSED["Compression Flag (0/1)"]
        ENCRYPTION["Encryption Type (none/AES-256)"]
        CRYPTO_PARAMS["Encryption Parameters<br/>(user salt, checksum, IV, master key)"]
        PAYLOAD["Payload Data<br/>(tar archive or encrypted data)"]
    end
    
    HEADER --> VERSION
    VERSION --> COMPRESSED
    COMPRESSED --> ENCRYPTION
    ENCRYPTION --> CRYPTO_PARAMS
    CRYPTO_PARAMS --> PAYLOAD
    
    PAYLOAD --> TAR_ARCHIVE["Tar Archive<br/>(apps, shared, data)"]
    PAYLOAD --> ENCRYPTED_DATA["Encrypted Data<br/>(requires password)"]
```

**Android Backup Header Format:**

| Field | Description | Example Values |
|-------|-------------|----------------|
| Magic String | File type identifier | `"ANDROID BACKUP"` |
| Version | Backup format version | `1` (unencrypted), `5` (with encryption support) |
| Compression | Zlib compression flag | `0` (none), `1` (compressed) |
| Encryption | Encryption algorithm | `"none"`, `"AES-256"` |
| User Salt | PBKDF2 salt (hex) | 64 hex caps |
| Checksum | Master key checksum (hex) | 64 hex chars |
| Rounds | PBKDF2 iteration count | `10000` |
| IV | AES initialization vector (hex) | 32 hex chars |
| Master Key | Encrypted master key (hex) | Variable length |

Sources: [src/mvt/android/parsers/backup.py:44-63](), [tests/artifacts/android_backup/backup.ab:1-10]()

## Backup Parsing Workflow & Code Entities

The backup parsing subsystem relies on specific core functions within `src/mvt/android/parsers/backup.py` to inspect headers, derive cryptographic keys, decrypt payloads, and unpack tar archives.

```mermaid
flowchart TD
    INPUT["Input: .ab file bytes"]
    PARSE_FUNC["parse_backup_file(data, password=None)"]
    PARSE_HEADER["parse_ab_header(data)"]
    DECRYPT_DATA["decrypt_backup_data(encrypted_backup, password, encryption_algo, format_version)"]
    DECRYPT_KEY["decrypt_master_key(password, user_salt, user_iv, pbkdf2_rounds, master_key_blob, format_version, checksum_salt)"]
    DECOMPRESS["zlib.decompress(tar_data)"]
    OUTPUT["Output: decrypted tar bytes"]

    INPUT --> PARSE_FUNC
    PARSE_FUNC --> PARSE_HEADER
    PARSE_FUNC --> DECRYPT_DATA
    DECRYPT_DATA --> DECRYPT_KEY
    PARSE_FUNC --> DECOMPRESS
    DECOMPRESS --> OUTPUT
```

Sources: [src/mvt/android/parsers/backup.py:44-201](), [tests/android/test_backup_parser.py:14-89]()

## Parsing Function Interface

The backup parsing system exposes two primary functions:

### parse_backup_file

```python
parse_backup_file(data: bytes, password: str = None) -> bytes
```

**Parameters:**
- `data`: Raw `.ab` file contents
- `password`: Optional password for encrypted backups (default: `None`)

**Returns:** Decompressed tar archive as bytes

**Behavior:**
1. Validates `ANDROID BACKUP` magic header using `parse_ab_header` [src/mvt/android/parsers/backup.py:44-63]()
2. Parses version, compression, and encryption fields [src/mvt/android/parsers/backup.py:172-191]()
3. For encrypted backups (version 5 with AES-256): delegates to `decrypt_backup_data` [src/mvt/android/parsers/backup.py:123-170]()
   - Derives AES key using `PBKDF2HMAC` with user password and salt [src/mvt/android/parsers/backup.py:78-82]()
   - Decrypts master key blob using `decrypt_master_key` [src/mvt/android/parsers/backup.py:65-120]()
   - Decrypts payload using AES-256-CBC with master key and IV [src/mvt/android/parsers/backup.py:164-169]()
4. For compressed backups: applies `zlib.decompress()` [src/mvt/android/parsers/backup.py:192-199]()
5. Returns raw tar data [src/mvt/android/parsers/backup.py:200]()

Sources: [src/mvt/android/parsers/backup.py:65-201]()

### parse_tar_for_sms

```python
parse_tar_for_sms(data: bytes) -> List[Dict]
```

**Parameters:**
- `data`: Tar archive bytes from `parse_backup_file`

**Returns:** List of SMS message dictionaries with extracted links

**Behavior:**
1. Opens tar archive from bytes using `tarfile.open` [src/mvt/android/parsers/backup.py:203-211]()
2. Locates SMS backup files: `apps/com.android.providers.telephony/d_f/*_sms_backup`
3. Decompresses zlib-compressed SMS data
4. Parses SMS records and extracts URLs via `check_for_links` [src/mvt/common/utils.py]()
5. Returns structured SMS list with metadata and detected links

Sources: [src/mvt/android/parsers/backup.py:203-211](), [tests/android/test_backup_parser.py:49-54]()

## Encryption Handling

Encrypted backups (version 5 with `AES-256`) require user-provided passwords for decryption.

```mermaid
graph TB
    subgraph "Key Derivation Process"
        PASSWORD["User Password"]
        SALT["User Salt (from header)"]
        PBKDF2["PBKDF2HMAC<br/>(hashes.SHA1, 32 bytes)"]
        DERIVED_KEY["Derived AES Key"]
    end
    
    subgraph "Master Key Decryption"
        ENCRYPTED_MK["Encrypted Master Key Blob"]
        DECRYPT_MK["Cipher(algorithms.AES, modes.CBC)<br/>decrypt_master_key()"]
        MASTER_KEY["Master Key"]
    end
    
    subgraph "Payload Decryption"
        ENCRYPTED_PAYLOAD["Encrypted Payload Data"]
        IV["Master IV"]
        DECRYPT_PAYLOAD["Cipher(algorithms.AES, modes.CBC)<br/>decrypt_backup_data()"]
        DECRYPTED_TAR["PKCS7 Unpadded Tar Data"]
    end
    
    PASSWORD --> PBKDF2
    SALT --> PBKDF2
    PBKDF2 --> DERIVED_KEY
    
    DERIVED_KEY --> DECRYPT_MK
    ENCRYPTED_MK --> DECRYPT_MK
    DECRYPT_MK --> MASTER_KEY
    
    MASTER_KEY --> DECRYPT_PAYLOAD
    IV --> DECRYPT_PAYLOAD
    ENCRYPTED_PAYLOAD --> DECRYPT_PAYLOAD
    DECRYPT_PAYLOAD --> DECRYPTED_TAR
```

**Test Cases:**

| Test File | Encryption | Password | Compression | Output SHA256 |
|-----------|------------|----------|-------------|---------------|
| `backup.ab` | None | N/A | No | `ce1ac5009fea5187a9f546b51e1446ba450243ae91d31dc779233ec0937b5d18` |
| `backup2.ab` | AES-256 | `"123456"` | No | `f365ace1effbc4902c6aeba241ca61544f8a96ad456c1861808ea87b7dd03896` |
| `backup3.ab` | None | N/A | Yes (zlib) | `33e73df2ede9798dcb3a85c06200ee41c8f52dd2f2e50ffafcceb0407bc13e3a` |

Sources: [tests/android/test_backup_parser.py:37-89]()

## Password Prompting and Loading

Handling backup passwords across CLI commands and forensic modules involves helper functions located in `src/mvt/android/modules/backup/helpers.py`.

```mermaid
graph TD
    CLI_CALL["cli_load_android_backup_password(log, backup_password)"]
    MODULE_CALL["prompt_or_load_android_backup_password(log, module_options)"]
    SETTINGS["settings.ANDROID_BACKUP_PASSWORD<br/>(Env: MVT_ANDROID_BACKUP_PASSWORD)"]
    PROMPT["prompt_password('Enter backup password: ')"]
    
    CLI_CALL --> SETTINGS
    MODULE_CALL --> SETTINGS
    MODULE_CALL --> PROMPT
```

**Key Functions:**
- `cli_load_android_backup_password`: Evaluates command-line arguments (`--backup-password`) versus `settings.ANDROID_BACKUP_PASSWORD` populated via the `MVT_ANDROID_BACKUP_PASSWORD` environment variable [src/mvt/android/modules/backup/helpers.py:13-37]().
- `prompt_or_load_android_backup_password`: Handles module options, respecting interactive settings or failing if interactivity is disabled without a supplied password [src/mvt/android/modules/backup/helpers.py:39-60]().

Sources: [src/mvt/android/modules/backup/helpers.py:1-60](), [tests/test_check_android_backup.py:20-79]()

## Module Integration & SMS Parsing

Android backup modules extend the standard module interface with the `from_ab()` method to process backup archives.

```mermaid
graph LR
    subgraph "Code Entity Integration Flow"
        AB_FILE[".ab File Path"]
        PARSE["parse_backup_file(data, password)"]
        TAR_BYTES["Tar Archive Bytes"]
        TAR_OPEN["tarfile.open(fileobj=BytesIO)"]
        SMS_MOD["SMS Class<br/>mvt.android.modules.backup.sms.SMS"]
        FROM_AB["from_ab(target_path, tar, files)"]
        RUN_MOD["run_module(mod)"]
        RESULTS["mod.results"]
    end
    
    AB_FILE --> PARSE
    PARSE --> TAR_BYTES
    TAR_BYTES --> TAR_OPEN
    TAR_OPEN --> FROM_AB
    AB_FILE --> FROM_AB
    FROM_AB --> SMS_MOD
    SMS_MOD --> RUN_MOD
    RUN_MOD --> RESULTS
```

### SMS Module Implementation

The `SMS` class demonstrates typical backup module implementation:

**Class:** `mvt.android.modules.backup.sms.SMS`

**Methods:**
- `from_dir(target_path, files)` - Process uncompressed backup directory [tests/android/test_backup_module.py:18-26]()
- `from_ab(target_path, tar, files)` - Process `.ab` file via tar object [tests/android/test_backup_module.py:42]()

**Workflow:**
1. Receives tar object and file list from command execution [tests/android/test_backup_module.py:38-42]()
2. Searches for SMS backup files in `apps/com.android.providers.telephony/d_f/`
3. Extracts `*_sms_backup` and `*_mms_backup` files
4. Parses records, extracts URLs, and stores in `results` [tests/android/test_backup_module.py:43-46]()

Sources: [tests/android/test_backup_module.py:10-77](), [src/mvt/android/modules/backup/sms.py]()

## Tar Archive Structure

The extracted tar archive contains Android application data organized by package name:

```mermaid
graph TB
    subgraph "Tar Archive Contents"
        ROOT["/ (root)"]
        APPS["apps/"]
        SHARED["shared/"]
        DATA["data/"]
        
        PKG["com.android.providers.telephony/"]
        DB_DIR["db/"]
        DF_DIR["d_f/"]
        FILES_DIR["f/"]
        
        SMS_BACKUP["000000_sms_backup"]
        MMS_BACKUP["000001_mms_backup"]
        
        SMS_DATA["Zlib-compressed SMS records"]
    end
    
    ROOT --> APPS
    ROOT --> SHARED
    ROOT --> DATA
    
    APPS --> PKG
    PKG --> DB_DIR
    PKG --> DF_DIR
    PKG --> FILES_DIR
    
    DF_DIR --> SMS_BACKUP
    DF_DIR --> MMS_BACKUP
    
    SMS_BACKUP --> SMS_DATA
```

**Common Paths:**
- `apps/com.android.providers.telephony/d_f/*_sms_backup` - SMS messages [tests/android/test_backup_parser.py:49-53]()
- `apps/com.android.providers.telephony/d_f/*_mms_backup` - MMS messages
- `apps/[package_name]/db/` - SQLite databases
- `apps/[package_name]/f/` - Application files
- `shared/` - Shared storage data

Sources: [tests/android/test_backup_parser.py:49-54](), [tests/android/test_backup_module.py:17-46]()

---

# Page: Android System Parsing

# Android System Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mvt/android/artifacts/file_timestamps.py](src/mvt/android/artifacts/file_timestamps.py)
- [src/mvt/android/artifacts/getprop.py](src/mvt/android/artifacts/getprop.py)
- [src/mvt/android/artifacts/settings.py](src/mvt/android/artifacts/settings.py)
- [src/mvt/android/artifacts/tombstone_crashes.py](src/mvt/android/artifacts/tombstone_crashes.py)
- [src/mvt/android/modules/androidqf/aqf_settings.py](src/mvt/android/modules/androidqf/aqf_settings.py)
- [src/mvt/android/modules/androidqf/base.py](src/mvt/android/modules/androidqf/base.py)
- [src/mvt/android/modules/bugreport/base.py](src/mvt/android/modules/bugreport/base.py)
- [src/mvt/android/modules/bugreport/dumpsys_getprop.py](src/mvt/android/modules/bugreport/dumpsys_getprop.py)
- [src/mvt/android/modules/bugreport/fs_timestamps.py](src/mvt/android/modules/bugreport/fs_timestamps.py)
- [src/mvt/android/modules/bugreport/settings.py](src/mvt/android/modules/bugreport/settings.py)
- [src/mvt/android/modules/bugreport/tombstones.py](src/mvt/android/modules/bugreport/tombstones.py)
- [tests/android/test_artifact_getprop.py](tests/android/test_artifact_getprop.py)
- [tests/android/test_artifact_settings.py](tests/android/test_artifact_settings.py)
- [tests/android/test_artifact_tombstone_caused_by.py](tests/android/test_artifact_tombstone_caused_by.py)
- [tests/android/test_artifact_tombstones.py](tests/android/test_artifact_tombstones.py)
- [tests/android_androidqf/test_settings.py](tests/android_androidqf/test_settings.py)
- [tests/android_bugreport/test_bugreport.py](tests/android_bugreport/test_bugreport.py)
- [tests/artifacts/android_data/bugreport/FS/data/tombstones/tombstone_00](tests/artifacts/android_data/bugreport/FS/data/tombstones/tombstone_00)
- [tests/artifacts/android_data/bugreport/FS/data/tombstones/tombstone_01](tests/artifacts/android_data/bugreport/FS/data/tombstones/tombstone_01)
- [tests/artifacts/android_data/bugreport/dumpstate.txt](tests/artifacts/android_data/bugreport/dumpstate.txt)
- [tests/artifacts/android_data/tombstone_process.pb](tests/artifacts/android_data/tombstone_process.pb)
- [tests/artifacts/android_data/tombstone_process.txt](tests/artifacts/android_data/tombstone_process.txt)
- [tests/test_check_android_bugreport.py](tests/test_check_android_bugreport.py)

</details>



## Purpose and Scope

This page provides a high-level overview of Mobile Verification Toolkit's (MVT) artifact parser layer for Android system dumps, bugreports, and diagnostic logs. MVT extracts and analyzes critical operating system state from components such as `dumpsys` service outputs, system properties (`getprop`), settings namespaces, process states, mount tables, file timestamps, and native crash tombstones.

As a parent page, this document summarizes the core components and architecture. For detailed technical information, refer to the child pages:
- [Dumpsys Artifact Parsers](#4.3.1) — Detailed breakdown of individual `dumpsys` service parsers (e.g., appops, packages, receivers, accessibility, and platform compatibility) and their indicator checks.
- [Settings, Getprop and System State](#4.3.2) — Documentation on `Settings` namespaces, change histories, `ANDROID_DANGEROUS_SETTINGS`, `getprop` property extraction, mounts, processes, and timestamp artifacts.
- [Tombstone Crash Analysis](#4.3.3) — In-depth coverage of text and protobuf tombstone parsing, generated `tombstone.proto` bindings, caused-by detection, and crash-derived alerting.

---

## Architectural Overview

Android system parsing in MVT revolves around the `BugReportModule` base class [src/mvt/android/modules/bugreport/base.py:17-18]() and specialized artifact parsers extending `AndroidArtifact` [src/mvt/android/artifacts/tombstone_crashes.py:76](). These modules navigate bugreport archives or unpacked directories, locate specific service logs or filesystem paths, and parse them into structured dictionaries for timeline generation and IOC matching.

```mermaid
graph TD
    Input["Android BugReport / Dump Directory"] --> BugReportModule["BugReportModule Base Class"]
    
    BugReportModule --> Dumpsys["Dumpsys Parsers<br/>(AppOps, Packages, Receivers)"]
    BugReportModule --> StateParsers["System State Parsers<br/>(Settings, GetProp, Timestamps)"]
    BugReportModule --> CrashParsers["Tombstone Crash Artifacts<br/>(Text & Protobuf)"]
    
    Dumpsys --> Indicators["Indicators & AlertStore"]
    StateParsers --> Indicators
    CrashParsers --> Indicators
```

**Sources:** [src/mvt/android/modules/bugreport/base.py:17-156](), [src/mvt/android/artifacts/tombstone_crashes.py:76-129]()

---

## Sub-Topic Summary

### 1. Dumpsys Artifact Parsers

MVT parses various Android `dumpsys` service outputs to reconstruct system state and permission activity. Key services analyzed include AppOps (permission usage and grants), installed packages, broadcast receivers, accessibility services, ADB state, database info, and battery history. 

For details, see [Dumpsys Artifact Parsers](#4.3.1).

**Sources:** [tests/android_bugreport/test_bugreport.py:20-120]()

### 2. Settings, Getprop and System State

The `Settings` artifact parser processes namespaces (`config`, `global`, `secure`, `system`) and tracks change histories against known security baselines such as `ANDROID_DANGEROUS_SETTINGS` [src/mvt/android/artifacts/settings.py:15-66](). Similarly, the `GetProp` parser extracts system properties and checks security patch levels [src/mvt/android/artifacts/getprop.py:13-62](). Additional parsers handle mounts, running processes, and filesystem timestamp artifacts.

For details, see [Settings, Getprop and System State](#4.3.2).

**Sources:** [src/mvt/android/artifacts/settings.py:15-66](), [src/mvt/android/artifacts/getprop.py:13-62]()

### 3. Tombstone Crash Analysis

Native process crashes are captured in Android tombstone files. MVT supports parsing both legacy text formats and modern protobuf formats (`.pb`) via `TombstoneCrashArtifact` [src/mvt/android/artifacts/tombstone_crashes.py:76-81](). Parsed crash records are evaluated for process name indicators, command line anomalies, and execution under privileged UIDs (`0`, `1000`, `2000`) [src/mvt/android/artifacts/tombstone_crashes.py:94-129]().

For details, see [Tombstone Crash Analysis](#4.3.3).

**Sources:** [src/mvt/android/artifacts/tombstone_crashes.py:76-129]()

---

# Page: Dumpsys Artifact Parsers

# Dumpsys Artifact Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mvt/android/artifacts/artifact.py](src/mvt/android/artifacts/artifact.py)
- [src/mvt/android/artifacts/dumpsys_accessibility.py](src/mvt/android/artifacts/dumpsys_accessibility.py)
- [src/mvt/android/artifacts/dumpsys_adb.py](src/mvt/android/artifacts/dumpsys_adb.py)
- [src/mvt/android/artifacts/dumpsys_appops.py](src/mvt/android/artifacts/dumpsys_appops.py)
- [src/mvt/android/artifacts/dumpsys_battery_daily.py](src/mvt/android/artifacts/dumpsys_battery_daily.py)
- [src/mvt/android/artifacts/dumpsys_package_activities.py](src/mvt/android/artifacts/dumpsys_package_activities.py)
- [src/mvt/android/artifacts/dumpsys_packages.py](src/mvt/android/artifacts/dumpsys_packages.py)
- [src/mvt/android/artifacts/dumpsys_platform_compat.py](src/mvt/android/artifacts/dumpsys_platform_compat.py)
- [src/mvt/android/artifacts/dumpsys_receivers.py](src/mvt/android/artifacts/dumpsys_receivers.py)
- [src/mvt/android/artifacts/package_resolvers.py](src/mvt/android/artifacts/package_resolvers.py)
- [src/mvt/android/modules/bugreport/dumpsys_accessibility.py](src/mvt/android/modules/bugreport/dumpsys_accessibility.py)
- [src/mvt/android/modules/bugreport/dumpsys_adb_state.py](src/mvt/android/modules/bugreport/dumpsys_adb_state.py)
- [src/mvt/android/modules/bugreport/dumpsys_packages.py](src/mvt/android/modules/bugreport/dumpsys_packages.py)
- [src/mvt/android/modules/bugreport/dumpsys_platform_compat.py](src/mvt/android/modules/bugreport/dumpsys_platform_compat.py)
- [src/mvt/android/modules/bugreport/dumpsys_receivers.py](src/mvt/android/modules/bugreport/dumpsys_receivers.py)
- [src/mvt/ios/modules/backup/backup_info.py](src/mvt/ios/modules/backup/backup_info.py)
- [tests/android/test_artifact_dumpsys_accessibility.py](tests/android/test_artifact_dumpsys_accessibility.py)
- [tests/android/test_artifact_dumpsys_adb.py](tests/android/test_artifact_dumpsys_adb.py)
- [tests/android/test_artifact_dumpsys_appops.py](tests/android/test_artifact_dumpsys_appops.py)
- [tests/android/test_artifact_dumpsys_battery_daily.py](tests/android/test_artifact_dumpsys_battery_daily.py)
- [tests/android/test_artifact_dumpsys_package_activities.py](tests/android/test_artifact_dumpsys_package_activities.py)
- [tests/android/test_artifact_dumpsys_packages.py](tests/android/test_artifact_dumpsys_packages.py)
- [tests/android/test_artifact_dumpsys_platform_compat.py](tests/android/test_artifact_dumpsys_platform_compat.py)
- [tests/android/test_artifact_dumpsys_receivers.py](tests/android/test_artifact_dumpsys_receivers.py)
- [tests/artifacts/android_data/dumpsys_accessibility_v14_or_later.txt](tests/artifacts/android_data/dumpsys_accessibility_v14_or_later.txt)
- [tests/artifacts/android_data/dumpsys_adb_wifi.txt](tests/artifacts/android_data/dumpsys_adb_wifi.txt)
- [tests/artifacts/android_data/dumpsys_adb_xml.txt](tests/artifacts/android_data/dumpsys_adb_xml.txt)
- [tests/artifacts/android_data/dumpsys_battery.txt](tests/artifacts/android_data/dumpsys_battery.txt)
- [tests/artifacts/android_data/dumpsys_platform_compat.txt](tests/artifacts/android_data/dumpsys_platform_compat.txt)

</details>



## Purpose and Scope

This page details the implementation and internal architecture of individual `dumpsys` artifact parsers within the Android forensic subsystem of Mobile Verification Toolkit (MVT). These parsers process raw service state dumps, bug reports, and system state snapshots extracted from Android devices, converting unstructured text or binary-structured dumps into normalized atomic forensic records, timelines, and security alerts.

---

## 1. Base Android Artifact Architecture

All `dumpsys` parsers inherit from the abstract base class `AndroidArtifact` [src/mvt/android/artifacts/artifact.py]() (or specialized subclasses), which provides standard interfaces for parsing text input, matching STIX2 indicators of compromise (IOCs), and writing findings into an `AlertStore`.

```mermaid
graph TD
    A["AndroidArtifact"] --> B["DumpsysPackagesArtifact"]
    A --> C["DumpsysAppopsArtifact"]
    A --> D["DumpsysADBArtifact"]
    A --> E["DumpsysAccessibilityArtifact"]
    A --> F["DumpsysBatteryDailyArtifact"]
    A --> G["DumpsysReceiversArtifact"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: `src/mvt/android/artifacts/artifact.py`*

---

## 2. Individual Dumpsys Parsers

### 2.1. Packages (`DumpsysPackagesArtifact`)

The package parser extracts installed application packages, permissions, signatures, installation timestamps, and user states from `dumpsys package` outputs.

* **Key Class**: `DumpsysPackagesArtifact` [src/mvt/android/artifacts/dumpsys_packages.py:26]()
* **Parsing Logic**: Iterates through output lines, identifying package blocks (`Package [name]`), extracting `versionCode`, `minSdk`, `target_sdk`, user installation states, and permission sub-sections (`declared permissions`, `install permissions`, `requested permissions`, `runtime permissions`) [src/mvt/android/artifacts/dumpsys_packages.py:86-178]().
* **Indicator & Heuristic Checks**: 
  * Checks package identifiers against loaded STIX2 IOC collections via `self.indicators.check_app_id(package_name)` [src/mvt/android/artifacts/dumpsys_packages.py:43]().
  * Inspects packages against known root/jailbreak package lists (`ROOT_PACKAGES`), issuing `MEDIUM` severity alerts if matched [src/mvt/android/artifacts/dumpsys_packages.py:31-40]().
* **Timeline Serialization**: Extracts installation and update timestamps (`package_install`, `package_last_update`, `package_first_install`) to populate module timelines [src/mvt/android/artifacts/dumpsys_packages.py:49-67]().

```mermaid
graph TD
    Raw["RawDumpsysPackageOutput"] --> Parse["DumpsysPackagesArtifact.parse_dumpsys_package_for_details"]
    Parse --> Records["ModuleAtomicResultRecords"]
    Records --> CheckIOC["check_indicators"]
    CheckIOC -->|IOC Match| Crit["AlertStore.critical"]
    CheckIOC -->|Root Package Match| Med["AlertStore.medium"]

    style Raw fill:none,stroke:#000,stroke-width:1px
    style Parse fill:none,stroke:#000,stroke-width:1px
    style Records fill:none,stroke:#000,stroke-width:1px
    style CheckIOC fill:none,stroke:#000,stroke-width:1px
    style Crit fill:none,stroke:#000,stroke-width:1px
    style Med fill:none,stroke:#000,stroke-width:1px
```
*Sources: `src/mvt/android/artifacts/dumpsys_packages.py`*

### 2.2. AppOps (`DumpsysAppopsArtifact`)

The AppOps parser tracks application operations, permission access modes, and state histories from `dumpsys appops`.

* **Key Class**: `DumpsysAppopsArtifact` [src/mvt/android/artifacts/dumpsys_appops.py:19]()
* **Parsing Logic**: Parses UID blocks (`Uid X:`), app attributes (`state`, `capability`), default modes, and nested package operations with timestamps and durations (e.g., camera/microphone usage, wake locks) [src/mvt/android/artifacts/dumpsys_appops.py:87-179]().
* **Indicator & Heuristic Checks**:
  * Evaluates package IDs against indicators [src/mvt/android/artifacts/dumpsys_appops.py:46-52]().
  * Flags high-risk permissions such as `REQUEST_INSTALL_PACKAGES` or sensitive packages like `com.android.shell` using heuristic rules [src/mvt/android/artifacts/dumpsys_appops.py:57-86]().

*Sources: `src/mvt/android/artifacts/dumpsys_appops.py`*

### 2.3. ADB State (`DumpsysADBArtifact`)

The ADB state parser processes debugging manager states, trusted user keys, and ADB keystores from `dumpsys adb`.

* **Key Class**: `DumpsysADBArtifact` [src/mvt/android/artifacts/dumpsys_adb.py:14]()
* **Parsing Logic**: Utilizes an indented dump parser (`indented_dump_parser`) to handle structured tree dumps generated by `DualDumpOutputStream` in Android [src/mvt/android/artifacts/dumpsys_adb.py:24-85](). Also includes XML and binary XML (ABX) recovery parsers to extract trusted public keys and MD5 fingerprints (`calculate_key_info`) [src/mvt/android/artifacts/dumpsys_adb.py:87-152]().
* **Indicator Checks**: Logs authorized ADB debugging keys and compares them against acquisition contexts (e.g., AndroidQF metadata) to identify unverified authorized hosts [src/mvt/android/artifacts/dumpsys_adb.py:153-162]().

*Sources: `src/mvt/android/artifacts/dumpsys_adb.py`*, `tests/android/test_artifact_dumpsys_adb.py`

### 2.4. Accessibility (`DumpsysAccessibilityArtifact`)

The accessibility service parser extracts registered, enabled, bound, or crashed accessibility services from `dumpsys accessibility`.

* **Key Class**: `DumpsysAccessibilityArtifact` [src/mvt/android/artifacts/dumpsys_accessibility.py:12]()
* **Parsing Logic**: Tracks per-user attributes (`attributes:{id=X}`) and scans service states (`installed services`, `enabled services`, `bound services`) to map service components (`package_name/service_name`) [src/mvt/android/artifacts/dumpsys_accessibility.py:29-102]().
* **Indicator Checks**: Accessibility services are frequently abused by malware for UI interaction and screen scraping. MVT flags any active accessibility service as a `MEDIUM` alert (or `CRITICAL` if matched against IOC app IDs) [src/mvt/android/artifacts/dumpsys_accessibility.py:13-28]().

*Sources: `src/mvt/android/artifacts/dumpsys_accessibility.py`*, `tests/android/test_artifact_dumpsys_accessibility.py`

### 2.5. Receivers (`DumpsysReceiversArtifact`)

The receiver resolver parser processes broadcast receiver tables from `dumpsys package` / receiver resolver sections.

* **Key Class**: `DumpsysReceiversArtifact` [src/mvt/android/artifacts/dumpsys_receivers.py:15]() (inheriting from `DumpsysReceiversArtifact` base parser).
* **Parsing Logic**: Parses intent filter tables, non-data actions, data actions, and MIME type resolvers, extracting target package names and registered broadcast actions [src/mvt/android/artifacts/dumpsys_receivers.py:1-60]().
* **Indicator Checks**: Cross-references resolved package names with indicator collections to flag malicious broadcast listeners.

*Sources: `src/mvt/android/artifacts/dumpsys_receivers.py`*, `tests/android/test_artifact_dumpsys_receivers.py`

### 2.6. Battery Daily (`DumpsysBatteryDailyArtifact`)

The battery history and daily update parser extracts historical package installation, update, downgrade, and uninstallation events recorded in battery statistics (`dumpsys batterystats`).

* **Key Class**: `DumpsysBatteryDailyArtifact` [src/mvt/android/artifacts/dumpsys_battery_daily.py:13]()
* **Parsing Logic**: Parses `Daily from [start] to [end]:` sections and `Update [package] vers=[code]` entries [src/mvt/android/artifacts/dumpsys_battery_daily.py:50-110]().
* **Downgrade & Uninstall Detection**: Maintains version history per package across daily periods. If a version drops to `0`, it records an `uninstall` action; if `current_vers < previous_vers`, it flags a `downgrade` action and generates `MEDIUM` severity alerts [src/mvt/android/artifacts/dumpsys_battery_daily.py:117-157]().

*Sources: `src/mvt/android/artifacts/dumpsys_battery_daily.py`*, `tests/android/test_artifact_dumpsys_battery_daily.py`

### 2.7. Platform Compat & Package Activities

Additional lightweight parsers handle system compatibility changes and package activity records:
* **Platform Compat (`DumpsysPlatformCompatArtifact`)**: Parses compatibility gating changes and enabled/disabled change IDs per package.
* **Package Activities (`DumpsysPackageActivitiesArtifact`)**: Extracts activity component resolvers, intents, and task histories.

*Sources: `src/mvt/android/artifacts/dumpsys_platform_compat.py`*, `src/mvt/android/artifacts/dumpsys_package_activities.py`

---

## 3. Data Flow and Code Entity Mapping

The following diagram illustrates how raw forensic artifacts flow from bug report archives and system dumps into specific parser classes and alert structures within MVT's codebase.

```mermaid
graph TD
    BugReport["BugReport Archive / Dump"] --> Extract["BugReportModule / _get_dumpstate_file"]
    Extract --> Sec["extract_dumpsys_section"]
    
    Sec -->|service package| Pkg["DumpsysPackagesArtifact"]
    Sec -->|service appops| Ops["DumpsysAppopsArtifact"]
    Sec -->|service adb| Adb["DumpsysADBArtifact"]
    Sec -->|service accessibility| Acc["DumpsysAccessibilityArtifact"]
    Sec -->|service batterystats| Bat["DumpsysBatteryDailyArtifact"]

    Pkg --> Store["AlertStore"]
    Ops --> Store
    Adb --> Store
    Acc --> Store
    Bat --> Store

    style BugReport fill:none,stroke:#000,stroke-width:1px
    style Extract fill:none,stroke:#000,stroke-width:1px
    style Sec fill:none,stroke:#000,stroke-width:1px
    style Pkg fill:none,stroke:#000,stroke-width:1px
    style Ops fill:none,stroke:#000,stroke-width:1px
    style Adb fill:none,stroke:#000,stroke-width:1px
    style Acc fill:none,stroke:#000,stroke-width:1px
    style Bat fill:none,stroke:#000,stroke-width:1px
    style Store fill:none,stroke:#000,stroke-width:1px
```
*Sources: `src/mvt/android/modules/bugreport/dumpsys_receivers.py`, `src/mvt/android/artifacts/artifact.py`*

---

# Page: Settings, Getprop and System State

# Settings, Getprop and System State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mvt/android/artifacts/file_timestamps.py](src/mvt/android/artifacts/file_timestamps.py)
- [src/mvt/android/artifacts/getprop.py](src/mvt/android/artifacts/getprop.py)
- [src/mvt/android/artifacts/mounts.py](src/mvt/android/artifacts/mounts.py)
- [src/mvt/android/artifacts/processes.py](src/mvt/android/artifacts/processes.py)
- [src/mvt/android/artifacts/settings.py](src/mvt/android/artifacts/settings.py)
- [src/mvt/android/modules/androidqf/aqf_settings.py](src/mvt/android/modules/androidqf/aqf_settings.py)
- [src/mvt/android/modules/androidqf/base.py](src/mvt/android/modules/androidqf/base.py)
- [src/mvt/android/modules/androidqf/mounts.py](src/mvt/android/modules/androidqf/mounts.py)
- [src/mvt/android/modules/bugreport/base.py](src/mvt/android/modules/bugreport/base.py)
- [src/mvt/android/modules/bugreport/dumpsys_getprop.py](src/mvt/android/modules/bugreport/dumpsys_getprop.py)
- [src/mvt/android/modules/bugreport/fs_timestamps.py](src/mvt/android/modules/bugreport/fs_timestamps.py)
- [src/mvt/android/modules/bugreport/mounts.py](src/mvt/android/modules/bugreport/mounts.py)
- [src/mvt/android/modules/bugreport/processes.py](src/mvt/android/modules/bugreport/processes.py)
- [src/mvt/android/modules/bugreport/settings.py](src/mvt/android/modules/bugreport/settings.py)
- [tests/android/test_artifact_getprop.py](tests/android/test_artifact_getprop.py)
- [tests/android/test_artifact_processes.py](tests/android/test_artifact_processes.py)
- [tests/android/test_artifact_settings.py](tests/android/test_artifact_settings.py)
- [tests/android_androidqf/test_mounts.py](tests/android_androidqf/test_mounts.py)
- [tests/android_androidqf/test_settings.py](tests/android_androidqf/test_settings.py)
- [tests/android_bugreport/test_bugreport.py](tests/android_bugreport/test_bugreport.py)
- [tests/artifacts/android_data/bugreport/dumpstate.txt](tests/artifacts/android_data/bugreport/dumpstate.txt)
- [tests/test_check_android_bugreport.py](tests/test_check_android_bugreport.py)

</details>



## Purpose and Scope
This page documents the artifact parser architecture for Android system state components in the Mobile Verification Toolkit (MVT). It covers the `Settings` provider parser (namespaces, change history, and dangerous settings heuristics), the `GetProp` system properties parser, mount tables, process listings, and file/log timestamp extraction mechanisms used across bug reports and Android Quick Forensics (`AndroidQF`) datasets.

---

## 1. Settings Artifact Parser (`src/mvt/android/artifacts/settings.py`)

The `Settings` artifact parser processes the output of `dumpsys settings` from Android bug reports or dedicated SQLite/JSON dumps [src/mvt/android/artifacts/settings.py:91-100](). It handles multiple namespaces (`CONFIG`, `GLOBAL`, `SECURE`, `SYSTEM`) across different user IDs [src/mvt/android/artifacts/settings.py:85-88]().

### Namespaces and Record Fields
The parser uses regular expressions (`NAMESPACE_PATTERN`) to detect namespace headings and user IDs [src/mvt/android/artifacts/settings.py:85-88](). Each setting record prints fields in a strict order defined by `SETTING_FIELDS`:
* `_id`: Unique row identifier within the settings provider database [src/mvt/android/artifacts/settings.py:73-82]()
* `name`: The dot-separated or slash-separated setting key [src/mvt/android/artifacts/settings.py:73-82]()
* `pkg`: The package name that last recorded or modified the setting [src/mvt/android/artifacts/settings.py:73-82]()
* `value`: The current string value of the setting (supporting multiline payloads) [src/mvt/android/artifacts/settings.py:73-82]()
* `default`, `defaultSystemSet`, `tag`, `isValuePreservedInRestore`: Metadata tokens accompanying vendor-specific and AOSP default configurations [src/mvt/android/artifacts/settings.py:73-82]()

Change history entries are parsed according to `HISTORY_FIELDS` (`time`, `mode`, `oldValue`, `newValue`, `package`), tracking historical transitions of individual keys [src/mvt/android/artifacts/settings.py:83]().

### Change History Serialization and Timestamps
The `Settings.serialize()` method converts historical setting modifications into timeline-ready records [src/mvt/android/artifacts/settings.py:101-121](). Each history entry matching a valid timestamp produces a timeline event with the `settings_change` event type, detailing the namespace, key, old value, new value, and modifying package [src/mvt/android/artifacts/settings.py:101-121]().

### `ANDROID_DANGEROUS_SETTINGS` Detection
MVT defines a built-in heuristic security policy via `ANDROID_DANGEROUS_SETTINGS` [src/mvt/android/artifacts/settings.py:15-66](). This structure flags insecure configurations such as:
* Disabled Google Play Services or APK package verification (`verifier_verify_adb_installs`, `package_verifier_enable`, `package_verifier_state`) [src/mvt/android/artifacts/settings.py:15-35]()
* Disabled ADB installation confirmation (`adb_install_need_confirm`) [src/mvt/android/artifacts/settings.py:42-45]()
* Enabled accessibility services (`accessibility_enabled` set to an unsafe value) [src/mvt/android/artifacts/settings.py:62-65]()

When `Settings.check_indicators()` encounters an unsafe value for any monitored setting, it generates a medium-severity alert via the `AlertStore`, recording the final change timestamp and associated package history [src/mvt/android/artifacts/settings.py:123-141]().

```mermaid
graph TD
  A["dumpsys settings output"] -->|Settings.parse| B["NAMESPACE_PATTERN Match"]
  B --> C["_build_record List"]
  C -->|Settings.check_indicators| D{"Matches ANDROID_DANGEROUS_SETTINGS?"}
  D -->|Yes & Unsafe Value| E["AlertStore.medium Alert"]
  C -->|Settings.serialize| F["Timeline Event: settings_change"]
```
*Sources: [src/mvt/android/artifacts/settings.py:15-141](), [tests/android/test_artifact_settings.py:24-170]()*

---

## 2. System Properties (`getprop`) Parser (`src/mvt/android/artifacts/getprop.py`)

The `GetProp` artifact parser processes system property dumps (typically sourced from `------ SYSTEM PROPERTIES (getprop) ------` or standalone property files) [src/mvt/android/artifacts/getprop.py:28-41]().

### Property Extraction and Multiline Values
Properties follow the standard `[name]: [value]` format [src/mvt/android/artifacts/getprop.py:34-37](). Because certain property values (such as boot history or reason logs in `persist.sys.boot.reason.history`) span multiple lines, `GetProp.parse()` utilizes multiline and dot-all regular expressions to capture complex payloads up to the closing bracket [src/mvt/android/artifacts/getprop.py:31-41]().

### Timezone Extraction and Security Patch Level Warnings
* `GetProp.get_device_timezone()` scans property results for `persist.sys.timezone`, providing critical timezone context needed by other forensic modules (e.g., tombstone and timestamp parsers) to resolve local device times [src/mvt/android/artifacts/getprop.py:42-51]().
* `GetProp.check_indicators()` inspects `ro.build.version.security_patch` against known patch evaluation utilities (`warn_android_patch_level`), raising medium-severity alerts for outdated or anomalous security patch levels [src/mvt/android/artifacts/getprop.py:53-62]().
* Indicator matching checks property names against loaded STIX2 indicator collections (`android_property_names`), generating critical alerts when malicious property names are detected [src/mvt/android/artifacts/getprop.py:63-73]().

*Sources: [src/mvt/android/artifacts/getprop.py:13-73](), [tests/android/test_artifact_getprop.py:13-67]()*

---

## 3. Mounts, Processes and File Timestamps

Android system state analysis extends beyond settings and properties to include mount points, active processes, and filesystem metadata timestamps.

### Mounts and Processes Artifact Parsers
* **Mounts (`Mounts`)**: Parses `/proc/mounts` or `mountinfo` structures (such as `/proc/mounts` entries like `/dev/block/by-name/system on /system type ext4`) to track active filesystem mounts, mount options (`ro`, `rw`, `noatime`), and mount IDs [tests/android_androidqf/test_mounts.py:16-88](). Supports IOC path matching against mount points [tests/android_androidqf/test_mounts.py:89-120]().
* **Processes (`Processes`)**: Parses process listing tables (e.g., `ps` outputs or process registry snapshots) to inventory running binaries, process IDs (PIDs), user IDs, and command-line arguments.

### File and Log Timestamp Artifacts (`BugReportTimestamps`)
Bug reports and composite archives contain deep filesystem metadata. The `BugReportTimestamps` module (inheriting from `FileTimestampsArtifact` and `BugReportModule`) scans filesystem trees (such as `FS/*` within bug report archives) to harvest modification times [src/mvt/android/modules/bugreport/fs_timestamps.py:15-68]().

Depending on acquisition format, timestamps are derived from zip archive metadata (reflecting the device's wall clock) or filesystem metadata (`os.stat().st_mtime` read as UTC) [src/mvt/android/modules/bugreport/fs_timestamps.py:43-67]().

```mermaid
graph TD
  subgraph CodeEntitySpace
    A["Settings (src/mvt/android/artifacts/settings.py)"]
    B["GetProp (src/mvt/android/artifacts/getprop.py)"]
    C["Mounts (src/mvt/android/artifacts/mounts.py)"]
    D["Processes (src/mvt/android/artifacts/processes.py)"]
    E["BugReportTimestamps (src/mvt/android/modules/bugreport/fs_timestamps.py)"]
  end
  subgraph SystemStateArtifacts
    S1["dumpsys settings"]
    S2["system properties getprop"]
    S3["proc/mounts & mountinfo"]
    S4["Process Tables / ps"]
    S5["Filesystem & Zip Timestamps"]
  end
  S1 -->|parsed by| A
  S2 -->|parsed by| B
  S3 -->|parsed by| C
  S4 -->|parsed by| D
  S5 -->|parsed by| E
```
*Sources: [src/mvt/android/artifacts/settings.py:91](), [src/mvt/android/artifacts/getprop.py:28](), [src/mvt/android/artifacts/mounts.py](), [src/mvt/android/artifacts/processes.py](), [src/mvt/android/modules/bugreport/fs_timestamps.py:15-68]()*

---

# Page: Tombstone Crash Analysis

# Tombstone Crash Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile](Makefile)
- [src/mvt/android/artifacts/tombstone_crashes.py](src/mvt/android/artifacts/tombstone_crashes.py)
- [src/mvt/android/modules/bugreport/tombstones.py](src/mvt/android/modules/bugreport/tombstones.py)
- [src/mvt/android/parsers/proto/__init__.py](src/mvt/android/parsers/proto/__init__.py)
- [src/mvt/android/parsers/proto/tombstone.proto](src/mvt/android/parsers/proto/tombstone.proto)
- [src/mvt/android/parsers/proto/tombstone.py](src/mvt/android/parsers/proto/tombstone.py)
- [src/mvt/common/version.py](src/mvt/common/version.py)
- [tests/android/test_artifact_tombstone_caused_by.py](tests/android/test_artifact_tombstone_caused_by.py)
- [tests/android/test_artifact_tombstones.py](tests/android/test_artifact_tombstones.py)
- [tests/artifacts/android_data/bugreport/FS/data/tombstones/tombstone_00](tests/artifacts/android_data/bugreport/FS/data/tombstones/tombstone_00)
- [tests/artifacts/android_data/bugreport/FS/data/tombstones/tombstone_01](tests/artifacts/android_data/bugreport/FS/data/tombstones/tombstone_01)
- [tests/artifacts/android_data/tombstone_process.pb](tests/artifacts/android_data/tombstone_process.pb)
- [tests/artifacts/android_data/tombstone_process.txt](tests/artifacts/android_data/tombstone_process.txt)

</details>



## Purpose and Scope
This document details the architecture and implementation of Android tombstone crash parsing within the Mobile Verification Toolkit (MVT). Android tombstones capture vital diagnostic information when a process crashes, including system signals, register states, backtraces, and abort messages. MVT parses both legacy plaintext tombstones and modern Protocol Buffer (`.pb`) tombstones extracted from Android bugreport archives or filesystem dumps. This page covers artifact parsing models, protocol buffer bindings, text reconciliation logic, robust caused-by handling, and automated indicator matching that generates security alerts.

Sources: `src/mvt/android/artifacts/tombstone_crashes.py:1-82`, `src/mvt/android/modules/bugreport/tombstones.py:1-121`

---

## 1. Tombstone Artifact & Parser Architecture

The core parsing logic resides in `TombstoneCrashArtifact`, which inherits from `AndroidArtifact` (`[src/mvt/android/artifacts/tombstone_crashes.py:76-82]()`). To ensure data consistency across text and protobuf formats, records are validated and structured using the `TombstoneCrashResult` Pydantic model (`[src/mvt/android/artifacts/tombstone_crashes.py:48-75]()`).

```mermaid
graph TD
    A["RawTombstoneFile"] --> B["TombstoneCrashArtifact"]
    B --> C{"Format Type"}
    C -->|Text Log| D["parse_text_record()"]
    C -->|Protobuf File| E["parse_protobuf_record()"]
    D --> F["TombstoneCrashResult"]
    E --> F
    F --> G["ModuleAtomicResult"]
    
    sub5["Sources: src/mvt/android/artifacts/tombstone_crashes.py:48-186"]
    style sub5 fill:none,stroke:none
```
*Figure 1: Tombstone parsing data flow.*

Sources: `src/mvt/android/artifacts/tombstone_crashes.py:48-186`

---

## 2. Text vs. Protobuf Parsing & Source Reconciliation

Android bugreports frequently contain dual representations of the same crash event: a legacy plaintext tombstone (`tombstone_XX`) and a structured protobuf tombstone (`tombstone_XX.pb`). The `Tombstones` bugreport module coordinates the extraction, parsing, and merging of both formats (`[src/mvt/android/modules/bugreport/tombstones.py:14-120]()`).

### Reconciliation Workflow
1. **Grouping**: Files matching `*/tombstone_*` are grouped by their base crash identifier (`[src/mvt/android/modules/bugreport/tombstones.py:46-52]()`).
2. **Independent Parsing**: Each available source format is parsed independently into dictionary records (`[src/mvt/android/modules/bugreport/tombstones.py:53-85]()`).
3. **Canonical Merging**: Protobuf records are preferred as the base canonical structure, while missing fields are backfilled from the text record (`[src/mvt/android/modules/bugreport/tombstones.py:89-96]()`).
4. **Difference Tracking**: Discrepancies between text and protobuf fields are captured under a `"differences"` dictionary in the final result (`[src/mvt/android/modules/bugreport/tombstones.py:97-115]()`).

Sources: `src/mvt/android/modules/bugreport/tombstones.py:14-121`

---

## 3. Protocol Buffer Bindings & `tombstone.proto`

Modern Android builds serialize tombstones into Protocol Buffer messages defined in `tombstone.proto`. MVT generates Python dataclass bindings using `python-betterproto2` (`[src/mvt/android/parsers/proto/tombstone.py:1-87]()`). 

The compilation step is integrated into the development workflow via the project's build automation (`[Makefile:24-28]()`):
```bash
PROTO_FILES=$(find src/mvt/android/parsers/proto/ -iname "*.proto"); \
uv run protoc -Isrc/mvt/android/parsers/proto/ --python_betterproto2_out=src/mvt/android/parsers/proto/ $PROTO_FILES
```

Key generated structures include:
- `Tombstone`: Root message containing build fingerprint, architecture, PID/TID/UID, thread maps, and memory mappings (`[src/mvt/android/parsers/proto/tombstone.py:57-86]()`).
- `Signal`: Signal metadata including code names and fault addresses (`[src/mvt/android/parsers/proto/tombstone.py:89-102]()`).
- `Cause`: Human-readable explanations and structured memory errors (`[src/mvt/android/parsers/proto/tombstone.py:122-126]()`).

Sources: `src/mvt/android/parsers/proto/tombstone.py:1-102`, `Makefile:24-28`

---

## 4. Caused-By Detection & Robust Line Mapping

Plaintext tombstones often include verbose stack traces and abort messages containing substrings like `Caused by: …` (`[tests/android/test_artifact_tombstone_caused_by.py:5-37]()`). 

To prevent lines matching `Caused by:` inside abort messages from triggering false positive key comparisons or causing parsing exceptions that drop entire tombstone records, MVT employs strict prefix mapping via `TOMBSTONE_TEXT_KEY_MAPPINGS` (`[src/mvt/android/artifacts/tombstone_crashes.py:22-38]()`). This ensures real `Cause:` keys are correctly parsed while inner stack traces are safely preserved (`[tests/android/test_artifact_tombstone_caused_by.py:38-54]()`).

Sources: `src/mvt/android/artifacts/tombstone_crashes.py:22-38`, `tests/android/test_artifact_tombstone_caused_by.py:1-55`

---

## 5. Indicator Matching and Crash-Derived Alerts

Once records are parsed, `TombstoneCrashArtifact.check_indicators()` evaluates each crash against loaded STIX2 indicators (`[src/mvt/android/artifacts/tombstone_crashes.py:94-129]()`).

```mermaid
graph TD
    A["TombstoneCrashResult"] --> B["check_indicators()"]
    B --> C{"Check Process Name in IOCs?"}
    C -->|Match Found| D["alertstore.critical()"]
    C -->|No Match| E{"Check Command Line Arguments?"}
    E -->|Match Found| D
    E -->|No Match| F{"Check Suspicious UID?"}
    F -->|UID in 0, 1000, 2000| G["alertstore.medium()"]
    F -->|Standard UID| H["No Alert Generated"]

    sub6["Sources: src/mvt/android/artifacts/tombstone_crashes.py:94-129"]
    style sub6 fill:none,stroke:none
```
*Figure 2: Indicator matching and alert evaluation flow.*

### Alert Severity Rules
- **Critical Alerts**: Triggered when a crashing process name or the base binary path extracted from `command_line` matches a known indicator of compromise (`[src/mvt/android/artifacts/tombstone_crashes.py:98-114]()`).
- **Medium Alerts**: Triggered when a process crashes under highly privileged system UIDs (`0` for root, `1000` for system, or `2000` for shell), signaling potentially suspicious behavior (`[src/mvt/android/artifacts/tombstone_crashes.py:115-128]()`).

Sources: `src/mvt/android/artifacts/tombstone_crashes.py:94-129`

---

## Component Architecture Mapping

The following diagram bridges natural language concepts to concrete code entities within the MVT codebase for tombstone analysis:

```mermaid
graph TB
    subgraph NaturalLanguageSpace
        A["Text Tombstone Parser"]
        B["Protobuf Tombstone Parser"]
        C["Bugreport Integration Module"]
        D["Indicator Matching Engine"]
    end

    subgraph CodeEntitySpace
        E["TombstoneCrashArtifact.parse_text_record()"]
        F["TombstoneCrashArtifact.parse_protobuf_record()"]
        G["Tombstones (BugReportModule)"]
        H["TombstoneCrashArtifact.check_indicators()"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    sub7["Sources: src/mvt/android/artifacts/tombstone_crashes.py:76-186, src/mvt/android/modules/bugreport/tombstones.py:14-121"]
    style sub7 fill:none,stroke:none
```
*Figure 3: Natural language to code entity mapping.*

Sources: `src/mvt/android/artifacts/tombstone_crashes.py:76-186`, `src/mvt/android/modules/bugreport/tombstones.py:14-121`

---

# Page: Android Quick Forensics (AndroidQF)

# Android Quick Forensics (AndroidQF)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mvt/android/cmd_check_androidqf.py](src/mvt/android/cmd_check_androidqf.py)
- [src/mvt/android/modules/androidqf/__init__.py](src/mvt/android/modules/androidqf/__init__.py)
- [src/mvt/android/modules/androidqf/aqf_files.py](src/mvt/android/modules/androidqf/aqf_files.py)
- [src/mvt/android/modules/androidqf/aqf_getprop.py](src/mvt/android/modules/androidqf/aqf_getprop.py)
- [src/mvt/android/modules/androidqf/aqf_log_timestamps.py](src/mvt/android/modules/androidqf/aqf_log_timestamps.py)
- [src/mvt/android/modules/androidqf/aqf_packages.py](src/mvt/android/modules/androidqf/aqf_packages.py)
- [src/mvt/android/modules/androidqf/aqf_processes.py](src/mvt/android/modules/androidqf/aqf_processes.py)
- [src/mvt/android/modules/androidqf/root_binaries.py](src/mvt/android/modules/androidqf/root_binaries.py)
- [src/mvt/android/modules/backup/__init__.py](src/mvt/android/modules/backup/__init__.py)
- [src/mvt/android/modules/backup/base.py](src/mvt/android/modules/backup/base.py)
- [src/mvt/android/modules/intrusion_logs/__init__.py](src/mvt/android/modules/intrusion_logs/__init__.py)
- [src/mvt/common/virustotal.py](src/mvt/common/virustotal.py)
- [src/mvt/ios/modules/backup/__init__.py](src/mvt/ios/modules/backup/__init__.py)
- [src/mvt/ios/modules/fs/__init__.py](src/mvt/ios/modules/fs/__init__.py)
- [src/mvt/ios/modules/mixed/__init__.py](src/mvt/ios/modules/mixed/__init__.py)
- [tests/android/test_check_backup_optional_failure.py](tests/android/test_check_backup_optional_failure.py)
- [tests/android_androidqf/test_packages.py](tests/android_androidqf/test_packages.py)
- [tests/android_androidqf/test_root_binaries.py](tests/android_androidqf/test_root_binaries.py)
- [tests/artifacts/androidqf/packages.json](tests/artifacts/androidqf/packages.json)
- [tests/artifacts/androidqf/root_binaries.json](tests/artifacts/androidqf/root_binaries.json)
- [tests/test_check_android_androidqf.py](tests/test_check_android_androidqf.py)

</details>



## Purpose and Scope

Android Quick Forensics (`AndroidQF`) is a specialized subsystem within Mobile Verification Toolkit (MVT) that enables rapid forensic triage and analysis of Android device acquisitions [src/mvt/android/cmd_check_androidqf.py:41-76](). It operates on structured artifact archives or directories collected from Android devices (such as those generated by Android Quick Forensics acquisition tools or custom triage scripts), parsing system states, installed packages, process lists, logs, and filesystem snapshots without requiring a full logical or physical backup.

For full device backup analysis, see [Android Backup Analysis](#4.2). For system-level bugreport diagnostics, refer to [Android System Parsing](#4.3).

Sources: [src/mvt/android/cmd_check_androidqf.py:41-76](), [src/mvt/android/modules/androidqf/__init__.py]()

---

## Workflow and Command Execution (`check-androidqf`)

The execution of Android Quick Forensics is orchestrated by the `CmdAndroidCheckAndroidQF` class [src/mvt/android/cmd_check_androidqf.py:41](). This command handles both directory-based and ZIP archive-based target paths, initializes the appropriate extraction context, and runs registered `AndroidQFModule` instances [src/mvt/android/cmd_check_androidqf.py:81-151]().

### Command Execution Flow

```mermaid
graph TD
    subgraph "CmdAndroidCheckAndroidQF Execution"
        Start["CLI Invocation: check-androidqf"] --> Init["CmdAndroidCheckAndroidQF.init()"]
        Init --> CheckType{Target Type?}
        CheckType -->|Directory| Walk["os.walk() collection"]
        CheckType -->|ZIP Archive| ZipList["zipfile.ZipFile.namelist()"]
        Walk --> LoadCtx["_load_acquisition_context()"]
        ZipList --> LoadCtx
        LoadCtx --> RunModules["Iterate ANDROIDQF_MODULES"]
        RunModules --> ModuleInit["module_init(module)"]
        ModuleInit --> RunModule["run_module(module)"]
        RunModule --> CheckIOC["check_indicators()"]
    end
```

Sources: [src/mvt/android/cmd_check_androidqf.py:81-151](), [src/mvt/android/modules/androidqf/__init__.py]()

### Acquisition Context Loading

During initialization, `CmdAndroidCheckAndroidQF._load_acquisition_context()` scans the target archive or directory for metadata files such as `acquisition.json` or `adb_host_key.pub` [src/mvt/android/cmd_check_androidqf.py:102-140](). It extracts fields such as `started` timestamp and `adb_host_public_key`, passing them into `self.module_options["androidqf_acquisition"]` for downstream artifact analysis and nested commands (e.g., bugreport or backup verification) [src/mvt/android/cmd_check_androidqf.py:139]().

Sources: [src/mvt/android/cmd_check_androidqf.py:102-140](), [tests/test_check_android_androidqf.py:54-96]()

---

## Module Registry and Architecture

All AndroidQF analysis modules inherit from `AndroidQFModule` [src/mvt/android/modules/androidqf/base.py](), which extends the core `MVTModule` [src/mvt/common/module.py](). The active registry of analysis modules is defined by `ANDROIDQF_MODULES` [src/mvt/android/modules/androidqf/__init__.py:17-26]().

### Module Inheritance & Registry Mapping

```mermaid
classDiagram
    class MVTModule {
        <<abstract>>
        +run()
        +serialize()
    }
    
    class AndroidQFModule {
        +parent_path
        +files
        +from_dir()
        +from_zip()
    }
    
    class AQFPackages {
        +check_indicators()
        +check_virustotal()
    }
    
    class AQFProcesses {
        +check_indicators()
    }
    
    class AQFGetProp {
        +check_indicators()
    }
    
    class AQFSettings {
        +check_indicators()
    }
    
    class AQFFiles {
        +check_indicators()
    }
    
    class AQFLogTimestamps {
        +serialize()
    }
    
    class RootBinaries {
        +check_indicators()
    }
    
    class Mounts {
        +check_indicators()
    }
    
    MVTModule <|-- AndroidQFModule
    AndroidQFModule <|-- AQFPackages
    AndroidQFModule <|-- AQFProcesses
    AndroidQFModule <|-- AQFGetProp
    AndroidQFModule <|-- AQFSettings
    AndroidQFModule <|-- AQFFiles
    AndroidQFModule <|-- AQFLogTimestamps
    AndroidQFModule <|-- RootBinaries
    AndroidQFModule <|-- Mounts
```

Sources: [src/mvt/android/modules/androidqf/__init__.py:17-26](), [src/mvt/android/modules/androidqf/base.py]()

---

## Core AndroidQF Modules

The `ANDROIDQF_MODULES` list contains eight specialized forensic analyzers [src/mvt/android/modules/androidqf/__init__.py:17-26]() operating on specific artifacts within an AndroidQF collection:

| Module Class | Source Artifact / File | Primary Forensic Purpose |
|--------------|-------------------------|--------------------------|
| `AQFPackages` | `packages.json` [src/mvt/android/modules/androidqf/aqf_packages.py]() | Examines installed application packages, installer provenance, disabled security/OTA packages, and performs VirusTotal hash lookups. |
| `AQFProcesses` | Process listings | Analyzes running processes, user IDs, and flags unauthorized execution contexts or suspicious binaries. |
| `AQFGetProp` | System properties | Parses device build properties, security patch levels, and system configurations. |
| `AQFSettings` | System settings | Examines secure, global, and system setting namespaces for unauthorized modifications or dangerous configurations. |
| `AQFFiles` | Filesystem file listings | Inspects file permissions, ownership, timestamps, and searches for unauthorized binaries in sensitive paths (e.g., `/data/local/tmp/`). |
| `AQFLogTimestamps` | System logs | Extracts and normalizes log timestamps into timeline-ready structures. |
| `RootBinaries` | Binary scans | Detects known root binaries, su binaries, and privilege escalation tools. |
| `Mounts` | Mount tables | Inspects mount points and file system mount flags (e.g., remounted read-write partitions). |

Sources: [src/mvt/android/modules/androidqf/__init__.py:17-26](), [src/mvt/android/modules/androidqf/aqf_packages.py:27-29]()

---

## Package Analysis and VirusTotal Integration (`AQFPackages`)

The `AQFPackages` module (`aqf_packages.py`) processes `packages.json` [src/mvt/android/modules/androidqf/aqf_packages.py:28]() to evaluate installed apps against known heuristics and indicators of compromise [src/mvt/android/modules/androidqf/aqf_packages.py:48-136]().

### Heuristic Checks in `AQFPackages`
1. **Rootging Packages**: Compares package names against `ROOT_PACKAGES` and raises medium-severity alerts [src/mvt/android/modules/androidqf/aqf_packages.py:49-56]().
2. **Installation Provenance**: 
   - Third-party stores (`THIRD_PARTY_STORE_INSTALLERS`) generate info/medium alerts [src/mvt/android/modules/androidqf/aqf_packages.py:59-64]().
   - Browser installers (`BROWSER_INSTALLERS`) generate medium alerts [src/mvt/android/modules/androidqf/aqf_packages.py:65-70]().
   - Sideloaded / ADB installations (`installer == "null"` and `system == False`) generate medium alerts [src/mvt/android/modules/androidqf/aqf_packages.py:71-76]().
3. **Disabled Security / OTA Packages**: Flags disabled security components (`SECURITY_PACKAGES`) and system update packages (`SYSTEM_UPDATE_PACKAGES`) [src/mvt/android/modules/androidqf/aqf_packages.py:80-94]().
4. **IOC Matching**: Checks package names, file SHA256 hashes, and certificate hashes (`Md5`, `Sha1`, `Sha256`) against loaded STIX2 indicators [src/mvt/android/modules/androidqf/aqf_packages.py:96-131]().
5. **VirusTotal Lookups**: When `--virustotal` is enabled, non-system package files are queried via `virustotal_lookup()` with optional delay throttling [src/mvt/android/modules/androidqf/aqf_packages.py:132-181]().

Sources: [src/mvt/android/modules/androidqf/aqf_packages.py:48-181](), [tests/android_androidqf/test_packages.py:42-181]()

---

## Relationship to Other MVT Android Subsystems

AndroidQF integrates seamlessly alongside live device debugging (`check-adb`), backup parsing (`check-backup`), and bugreport analysis (`check-bugreport`) within the unified MVT framework.

```mermaid
flowchart TD
    subgraph "MVT Android Execution Subsystems"
        CLI["mvt-android CLI"] --> ADB["check-adb"]
        CLI --> Backup["check-backup"]
        CLI --> Bugreport["check-bugreport"]
        CLI --> AQF["check-androidqf"]
        
        AQF --> Cmd["CmdAndroidCheckAndroidQF"]
        Cmd --> Reg["ANDROIDQF_MODULES"]
        
        Reg --> Pkg["AQFPackages"]
        Reg --> Proc["AQFProcesses"]
        Reg --> Files["AQFFiles"]
        Reg --> Root["RootBinaries"]
        
        Pkg --> VT["VirusTotal API"]
        Pkg --> IOC["Indicators System"]
        Proc --> IOC
        Files --> IOC
        Root --> IOC
        
        IOC --> Store["AlertStore & Timeline"]
    end
```

Sources: [src/mvt/android/cmd_check_androidqf.py:41-76](), [src/mvt/android/modules/androidqf/__init__.py:17-26]()

---

# Page: Android Intrusion Logs

# Android Intrusion Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/android/adb.md](docs/android/adb.md)
- [docs/android/intrusion_logs.md](docs/android/intrusion_logs.md)
- [docs/android/methodology.md](docs/android/methodology.md)
- [src/mvt/android/cmd_check_backup.py](src/mvt/android/cmd_check_backup.py)
- [src/mvt/android/cmd_check_bugreport.py](src/mvt/android/cmd_check_bugreport.py)
- [src/mvt/android/cmd_check_intrusion_logs.py](src/mvt/android/cmd_check_intrusion_logs.py)
- [src/mvt/android/modules/intrusion_logs/base.py](src/mvt/android/modules/intrusion_logs/base.py)
- [src/mvt/android/modules/intrusion_logs/connect_event.py](src/mvt/android/modules/intrusion_logs/connect_event.py)
- [src/mvt/android/modules/intrusion_logs/dns_event.py](src/mvt/android/modules/intrusion_logs/dns_event.py)
- [src/mvt/android/modules/intrusion_logs/security_event.py](src/mvt/android/modules/intrusion_logs/security_event.py)
- [src/mvt/common/cmd_check_iocs.py](src/mvt/common/cmd_check_iocs.py)
- [src/mvt/ios/cmd_check_backup.py](src/mvt/ios/cmd_check_backup.py)
- [src/mvt/ios/cmd_check_fs.py](src/mvt/ios/cmd_check_fs.py)
- [tests/android/test_intrusion_logs.py](tests/android/test_intrusion_logs.py)
- [tests/test_check_ios_backup.py](tests/test_check_ios_backup.py)

</details>



## Purpose and Scope

This page documents the Android Intrusion Logs analysis subsystem in the Mobile Verification Toolkit (`mvt-android`). It details the `check-intrusion-logs` command, its supporting execution framework (`CmdAndroidCheckIntrusionLogs`), the underlying parsing base class (`IntrusionLogsModule`), and the specialized forensic modules (`DnsEvent`, `ConnectEvent`, and `SecurityEvent`). 

Android Intrusion Logs are structured newline-delimited JSON (NDJSON) records derived from the platform's `SecurityLog` API [docs/android/intrusion_logs.md:3](). When users opt into Android's Advanced Protection Mode with optional Intrusion Logging enabled, the device archives high-fidelity records of process starts, DNS queries, outbound network connections, ADB activity, keyguard interactions, and other security-sensitive events [docs/android/methodology.md:59](), [docs/android/intrusion_logs.md:3]().

Sources: [docs/android/methodology.md:57-64](), [docs/android/intrusion_logs.md:1-5]()

---

## Command Execution Framework and Data Flow

The intrusion log analysis is orchestrated by the `CmdAndroidCheckIntrusionLogs` class. This command accepts either a directory containing intrusion log `.txt` files or a `.zip` archive containing them, recursively walking inputs and pre-loading events to optimize performance [src/mvt/android/cmd_check_intrusion_logs.py:68-87]().

### Pre-Loading and Event Dispatch

To prevent redundant file I/O across multiple forensic modules, `CmdAndroidCheckIntrusionLogs._pre_load_events()` reads and parses all records during initialization [src/mvt/android/cmd_check_intrusion_logs.py:85-87](). The parsed events are stored in a centralized dictionary categorized by top-level event type (`il_events_by_type`), which is then injected into each active module via `module_init()` [src/mvt/android/cmd_check_intrusion_logs.py:79-80]().

```mermaid
graph TD
    A["TargetInputPath"] --> B["CmdAndroidCheckIntrusionLogs.init()"]
    B --> C["CmdAndroidCheckIntrusionLogs._pre_load_events()"]
    C --> D["IntrusionLogsModule.load_all_events()"]
    D --> E["ParsedEventsDictionary"]
    E --> F["CmdAndroidCheckIntrusionLogs.module_init()"]
    F --> G["DnsEvent"]
    F --> H["ConnectEvent"]
    F --> I["SecurityEvent"]
```
*Sources: [src/mvt/android/cmd_check_intrusion_logs.py:62-119]()*

Sources: [src/mvt/android/cmd_check_intrusion_logs.py:23-119]()

---

## Base Class and Parsing Architecture: `IntrusionLogsModule`

The base class `IntrusionLogsModule` provides shared parsing utilities, log ingestion routines, and indicator matching hooks for all intrusion log modules [src/mvt/android/modules/intrusion_logs/base.py]().

### Input Parsing and De-duplication

Intrusion logs are supplied as NDJSON files where each line encapsulates a single event nested under a top-level schema key [docs/android/intrusion_logs.md:30-36]() (e.g., `dns_event`, `connect_event`, `security_event`). 
- **File Discovery:** The loader inspects target directories or unpacks `.zip` archives recursively [src/mvt/android/cmd_check_intrusion_logs.py:68-74]().
- **De-duplication:** Identical events appearing across overlapping log files (such as daily rotations) are de-duplicated on a first-seen basis.
- **Unknown Event Handling:** If top-level keys outside of `KNOWN_INTRUSION_LOG_EVENT_TYPES` are encountered, the parser preserves them in the event mapping and emits a warning advising developers to submit a GitHub issue [tests/android/test_intrusion_logs.py:26-49](), [src/mvt/android/cmd_check_intrusion_logs.py:107-117]().

```mermaid
graph TD
    Z["ZipOrDirectoryInput"] --> L["IntrusionLogsModule.load_all_events"]
    L --> W["WalkFilesAndExtractNDJSON"]
    W --> P["ParseJSONLine"]
    P --> U{"KnownEventType?"}
    U -- Yes --> D["StoreInEventTypeBucket"]
    U -- No --> UW["LogWarningAndPreserveEvent"]
    UW --> D
```
*Sources: [tests/android/test_intrusion_logs.py:26-73](), [src/mvt/android/cmd_check_intrusion_logs.py:85-119]()*

Sources: [tests/android/test_intrusion_logs.py:12-49](), [src/mvt/android/cmd_check_intrusion_logs.py:85-119]()

---

## Forensic Modules

MVT implements three core analytical modules that inherit from `IntrusionLogsModule` to parse specific subsets of intrusion events.

| Module Name | File/Class Location | Target Event Type | Forensic Focus |
| --- | --- | --- | --- |
| `DnsEvent` | `mvt.android.modules.intrusion_logs.dns_event` | `dns_event` | DNS resolution queries, resolving hostnames and IP addresses against domain/app indicators [docs/android/intrusion_logs.md:67]() |
| `ConnectEvent` | `mvt.android.modules.intrusion_logs.connect_event` | `connect_event` | Outbound TCP/UDP connection attempts, checking remote IP addresses and ports [docs/android/intrusion_logs.md:68]() |
| `SecurityEvent` | `mvt.android.modules.intrusion_logs.security_event` | `security_event` | System-level security audits via Android `SecurityLog` tag IDs [src/mvt/android/modules/intrusion_logs/security_event.py:13](), [docs/android/intrusion_logs.md:69]() |

### `SecurityEvent` and Android SecurityLog Tags

The `SecurityEvent` module maps numeric or string-based security event tags to descriptive audit categories defined in `SECURITY_EVENT_TAGS` [src/mvt/android/modules/intrusion_logs/security_event.py:13](). Key tracked categories include:

- **ADB Activity:** Interrogates shell sessions and file transfers (`adb_shell_interactive`, `adb_shell_cmd`, `adb_sync_recv_file`, `adb_sync_send_file`) [src/mvt/android/modules/intrusion_logs/security_event.py:15-34]().
- **Process Lifecycles:** Tracks application startup events (`app_process_start`) [src/mvt/android/modules/intrusion_logs/security_event.py:36-40]().
- **Keyguard & Authentication:** Monitors lock screen state transitions and authorization attempts (`keyguard_dismissed`, `keyguard_dismiss_auth_attempt`, `keyguard_secured`) [src/mvt/android/modules/intrusion_logs/security_event.py:42-56]().
- **Device Provisioning & Cryptography:** Flags root certificate installations (`cert_authority_installed`), cryptographic key generations (`key_generated`), and OS startups (`os_startup`) [src/mvt/android/modules/intrusion_logs/security_event.py:58-191]().

Sources: [tests/android/test_intrusion_logs.py:75-146](), [src/mvt/android/modules/intrusion_logs/security_event.py:1-197]()

---

## Detection Logic, Timestamps, and Alert Generation

### Indicator Matching and Alerts
When STIX2 indicator files are supplied (`-i / --iocs`) [docs/android/intrusion_logs.md:56](), the modules execute checks against loaded events:
- **`DnsEvent` Checks:** Hostnames and resolved IP addresses are evaluated against domain indicators; requesting `package_name` values are evaluated against package/app-identifier indicators [docs/android/intrusion_logs.md:67]().
- **`ConnectEvent` Checks:** Destination IP addresses (excluding localhost variants) are evaluated against domain indicators; `package_name` attributes are checked against app indicators [docs/android/intrusion_logs.md:68]().

A successful indicator match triggers a `CRITICAL` severity alert containing the matched indicator, the triggering event record, and the exact event timestamp [docs/android/intrusion_logs.md:73-75]().

### Timezone Normalization
Intrusion log event timestamps are recorded in epoch milliseconds (or nanoseconds for select security events). By default, MVT renders timestamps in UTC. If the `--timezone` parameter (or an explicit device timezone identified from companion artifacts like `getprop.txt` during AndroidQF workflows) is passed, MVT converts all event timestamps to the device's local wall-clock time for timeline generation and reporting [docs/android/intrusion_logs.md:17, 60, 77]().

Sources: [docs/android/intrusion_logs.md:52-78]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile.android](Dockerfile.android)
- [Dockerfile.ios](Dockerfile.ios)
- [docs/command_completion.md](docs/command_completion.md)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/iocs.md](docs/iocs.md)
- [src/mvt/common/completion.py](src/mvt/common/completion.py)
- [tests/test_completion.py](tests/test_completion.py)

</details>



This page provides an overview of Mobile Verification Toolkit (MVT) deployment options, including native installation via `pip` or `pipx`, containerized execution through Docker, and system requirements for iOS and Android analysis workflows. 

As a parent page, this section outlines the high-level deployment architecture and options. For detailed implementation steps, platform-specific package lists, and configuration guides, refer to the child pages linked below.

Sources: [docs/install.md:1-5](), [Dockerfile:1-5]()

## 5.1 Installation

Native installation allows running MVT directly on host operating systems such as Linux and macOS, or via Windows Subsystem for Linux (WSL). MVT requires Python 3.6+ (with Python 3.10+ recommended) and leverages packaging tools like `pipx` or virtual environments (`venv`) to isolate dependencies [docs/install.md:3-30]().

When deploying natively, platform-specific dependencies must be configured depending on whether the analyst targets iOS, Android, or both:
- **iOS Analysis**: Requires the `libimobiledevice` ecosystem (`libplist`, `libusbmuxd`, etc.) to communicate with devices and decrypt backups [docs/install.md:33-51]().
- **Android Analysis**: Requires Android SDK Platform Tools (`adb`) and a Java Runtime Environment (JRE) for the Android Backup Extractor (`abe.jar`) [docs/install.md:31-32](), [Dockerfile:120-154]().
- **Shell Integration**: MVT supports tab-completion configuration for Bash, Zsh, and Fish shells via `src/mvt/common/completion.py` [src/mvt/common/completion.py:15-38]().

```mermaid
graph TB
    subgraph "Installation Methods"
        pipx_inst["pipx install mvt<br/>[docs/install.md:61-65]()"]
        venv_inst["venv + pip install mvt<br/>[docs/install.md:69-86]()"]
        git_inst["pipx install git+...<br/>[docs/install.md:89-94]()"]
    end
    
    subgraph "Entry Points & Modules"
        cli_entry["mvt, mvt-ios, mvt-android<br/>[src/mvt/common/completion.py:52]()"]
        completion["Completion Script Generator<br/>[src/mvt/common/completion.py:89-108]()"]
    end
    
    pipx_inst --> cli_entry
    venv_inst --> cli_entry
    git_inst --> cli_entry
    cli_entry --> completion
```

**Native Installation and CLI Mapping**

For detailed instructions on Python version requirements, package manager commands for Linux and macOS, toolchain configuration, and shell completion setup, see [Installation](#5.1).

Sources: [docs/install.md:1-104](), [src/mvt/common/completion.py:15-108]()

## 5.2 Docker Deployment

For isolated or reproducible forensic environments, MVT provides containerized deployment options. The project maintains three distinct container configurations optimized for general use or platform-specific triage [Dockerfile:1-168](), [Dockerfile.android:1-37](), [Dockerfile.ios:1-138]():
- **General Image (`Dockerfile`)**: Built on Ubuntu 24.04, bundling full iOS (`libimobiledevice` multi-stage build) and Android (`adb`, `abe.jar`) toolchains [Dockerfile:1-168]().
- **iOS-Only Image (`Dockerfile.ios`)**: Built on Alpine 3.20 with multi-stage compiled `libimobiledevice` libraries, exposing the `mvt-ios` entry point [Dockerfile.ios:1-138]().
- **Android-Only Image (`Dockerfile.android`)**: Built on Alpine 3.20, bundling `android-tools`, OpenJDK, and exposing the `mvt-android` entry point [Dockerfile.android:1-37]().

```mermaid
graph TB
    subgraph "Docker Source Files"
        docker_general["Dockerfile<br/>[Dockerfile:1-168]()"]
        docker_ios["Dockerfile.ios<br/>[Dockerfile.ios:1-138]()"]
        docker_android["Dockerfile.android<br/>[Dockerfile.android:1-37]()"]
    end
    
    subgraph "Containerized Runtimes"
        ubuntu_main["Ubuntu 24.04 Runtime<br/>[Dockerfile:106]()"]
        alpine_ios["Alpine 3.20 iOS Runtime<br/>[Dockerfile.ios:107]()"]
        alpine_android["Alpine 3.20 Android Runtime<br/>[Dockerfile.android:2]()"]
    end
    
    subgraph "Device Access"
        usb_passthrough["USB Passthrough<br/>--privileged / --device"]
    end
    
    docker_general --> ubuntu_main
    docker_ios --> alpine_ios
    docker_android --> alpine_android
    
    ubuntu_main --> usb_passthrough
    alpine_ios --> usb_passthrough
    alpine_android --> usb_passthrough
```

**Docker Image Architecture Mapping**

For complete details on container build stages, ABE integration, USB passthrough configuration on Linux hosts, and execution patterns, see [Docker Deployment](#5.2).

Sources: [Dockerfile:1-168](), [Dockerfile.ios:1-138](), [Dockerfile.android:1-37]()

## 5.3 Update and Maintenance System

MVT incorporates automated workflows to track upstream changes, manage releases, and ensure code quality. This includes automated tracking of iOS versions via Apple RSS feeds (`ios_versions.json` / `ios_models.json`), continuous integration pipelines enforcing code standards (`ruff`, `mypy`, `pytest`), and release automation for PyPI and container registries.

For details on the automated maintenance workflows, release pipelines, and version check mechanisms, see [Update and Maintenance System](#5.3).

Sources: [docs/install.md:1-104]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/command_completion.md](docs/command_completion.md)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/iocs.md](docs/iocs.md)
- [docs/ios/install.md](docs/ios/install.md)
- [pyproject.toml](pyproject.toml)
- [src/mvt/common/completion.py](src/mvt/common/completion.py)
- [src/mvt/ios/modules/mixed/calls.py](src/mvt/ios/modules/mixed/calls.py)
- [tests/test_cli_entry_points.py](tests/test_cli_entry_points.py)
- [tests/test_completion.py](tests/test_completion.py)
- [uv.lock](uv.lock)

</details>



This page details the native installation procedures for Mobile Verification Toolkit (MVT) across Linux, macOS, and Windows environments. It covers Python version requirements, platform-specific system dependencies (`libimobiledevice`, ADB, `libusb`), package installation via `pipx`, `pip`, or `uv`, and unified shell command completion setup.

Sources: [docs/install.md:1-104](), [docs/command_completion.md:1-66]()

---

## Python Version Requirements

MVT requires a minimum Python version of `3.10`. This constraint is enforced in the build configuration:

```toml
requires-python = ">= 3.10"
```
Sources: [pyproject.toml:41-41]()

The core runtime dependencies specified in `pyproject.toml` include CLI frameworks (`click`), terminal formatting (`rich`), device communication (`adb-shell[usb]`, `libusb1`), and cryptographic/backup parsing tools (`iphone_backup_decrypt`, `cryptography`).

Sources: [pyproject.toml:19-40]()

---

## Platform-Specific Dependencies

### Linux Dependencies
On Linux distributions (e.g., Ubuntu/Debian), base build utilities, SQLite, and USB subsystem libraries must be installed:

```bash
sudo apt install python3 python3-venv python3-pip sqlite3 libusb-1.0-0
```
*Note:* `libusb-1.0-0` is required for `mvt-android` USB communication via `libusb1` and `adb-shell[usb]`. It is optional if only using `mvt-ios`.

For iOS forensic acquisitions (such as extracting crash logs and generating backups), install `libimobiledevice-utils`:
```bash
sudo apt install libimobiledevice-utils
```
Sources: [docs/install.md:5-13](), [docs/ios/install.md:1-7]()

For Android workflows, install the Android SDK Platform Tools (`adb`):
```bash
sudo apt install android-sdk-platform-tools
```
Sources: [docs/install.md:31-32]()

### macOS Dependencies
On macOS, use Homebrew to install runtimes and libraries:
```bash
brew install python3 pipx libusb sqlite3
brew install --cask android-platform-tools
brew install --HEAD libimobiledevice
```
Sources: [docs/install.md:33-51](), [docs/ios/install.md:9-13]()

### Windows Support
MVT does not officially support native Windows execution. Windows users should utilize [Windows Subsystem for Linux (WSL)](https://docs.microsoft.com/en-us/windows/wsl/about) and follow the Linux installation instructions.
Sources: [docs/install.md:53-57]()

---

## CLI Entry Points and Code Architecture

MVT exposes three distinct console script entry points (`mvt`, `mvt-ios`, `mvt-android`) mapped to their respective package runner functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI_MVT["General MVT CLI"]
        CLI_IOS["iOS Forensic CLI"]
        CLI_ANDROID["Android Forensic CLI"]
    end

    subgraph "Code Entity Space [pyproject.toml]"
        SCRIPT_MVT["mvt = mvt.cli:main"]
        SCRIPT_IOS["mvt-ios = mvt.ios:main"]
        SCRIPT_ANDROID["mvt-android = mvt.android:main"]
    end

    CLI_MVT --> SCRIPT_MVT
    CLI_IOS --> SCRIPT_IOS
    CLI_ANDROID --> SCRIPT_ANDROID

    style CLI_MVT fill:#f9f9f9
    style CLI_IOS fill:#f9f9f9
    style CLI_ANDROID fill:#f9f9f9
    style SCRIPT_MVT fill:#f9f9f9
    style SCRIPT_IOS fill:#f9f9f9
    style SCRIPT_ANDROID fill:#f9f9f9
```
Sources: [pyproject.toml:47-50]()

---

## Installation Methods

### Method 1: Installing via `pipx` (Recommended)
`pipx` isolates MVT and its dependencies in a dedicated virtual environment while exposing the CLI entry points globally.

1. Install `pipx`:
   ```bash
   sudo apt install pipx  # Ubuntu 23.04+
   pipx ensurepath
   ```
2. Install MVT from PyPI:
   ```bash
   pipx install mvt
   ```
3. Or install the latest development version directly from Git:
   ```bash
   pipx install --force git+https://github.com/mvt-project/mvt.git
   ```
Sources: [docs/install.md:15-30](), [docs/install.md:61-94]()

### Method 2: Manual Virtual Environment (`venv` / `pip` / `uv`)
To install MVT inside an isolated manual virtual environment:

```bash
python3 -m venv env
source env/bin/activate
pip install mvt
```
Alternatively, using `uv` or standard pip workflows:
```bash
python3 -m pip install mvt
```
Sources: [docs/install.md:69-88]()

---

## Command Completion Setup

MVT uses the Click library to provide unified shell completion for Bash, Zsh, and Fish through the `mvt completion` command. A single generated script covers `mvt`, `mvt-ios`, and `mvt-android`.

```mermaid
graph TD
    subgraph "CLI Command [src/mvt/common/completion.py]"
        CMD["completion(shell, install)"]
    end

    subgraph "Core Functions [src/mvt/common/completion.py]"
        GEN["generate_mvt_completion_script(shell)"]
        INST["install_completion_script(shell)"]
        PROGS["_mvt_programs()"]
    end

    subgraph "Target Shells"
        BASH["Bash (~/.mvt-complete.bash)"]
        ZSH["Zsh (~/.mvt-complete.zsh)"]
        FISH["Fish (~/.config/fish/conf.d/)"]
    end

    CMD --> GEN
    CMD --> INST
    GEN --> PROGS
    INST --> BASH
    INST --> ZSH
    INST --> FISH

    style CMD fill:#f9f9f9
    style GEN fill:#f9f9f9
    style INST fill:#f9f9f9
    style PROGS fill:#f9f9f9
```
Sources: [src/mvt/common/completion.py:41-120]()

### Generating and Installing Completion Scripts

You can manually generate or automatically install completion scripts using the `--install` flag:

```bash
# Automatically write completion scripts and update ~/.bashrc or ~/.zshrc
mvt completion bash --install
mvt completion zsh --install
mvt completion fish --install
```

If performing manual configuration:
- **Bash:**
  ```bash
  mvt completion bash > ~/.mvt-complete.bash
  echo '[ -f ~/.mvt-complete.bash ] && . ~/.mvt-complete.bash' >> ~/.bashrc
  ```
- **Zsh:**
  ```bash
  mvt completion zsh > ~/.mvt-complete.zsh
  echo '[ -f ~/.mvt-complete.zsh ] && . ~/.mvt-complete.zsh' >> ~/.zshrc
  ```
- **Fish:**
  ```bash
  mkdir -p ~/.config/fish/conf.d
  mvt completion fish > ~/.config/fish/conf.d/mvt-completion.fish
  ```

Sources: [src/mvt/common/completion.py:18-38](), [docs/command_completion.md:1-58]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile.android](Dockerfile.android)
- [Dockerfile.ios](Dockerfile.ios)
- [docs/docker.md](docs/docker.md)

</details>



This page explains how to deploy and run the Mobile Verification Toolkit (MVT) using Docker containers. Docker provides a consistent environment with all necessary dependencies pre-installed, making it easier to run MVT across different systems. For information about non-Docker installation options, see [Installation](#5.1).

## Overview

MVT provides several Docker images to accommodate different forensic analysis needs for iOS and Android devices. Using Docker simplifies the installation process by bundling all required system tools, including libimobiledevice libraries, Android Debug Bridge (ADB), Java Runtime Environment, and the Android Backup Extractor (ABE).

```mermaid
flowchart TD
    subgraph "MVTDockerImages"
        Main["MainImage<br>(All Capabilities)"]
        iOS["iOSImage<br>(mvt-ios entrypoint)"]
        Android["AndroidImage<br>(mvt-android entrypoint)"]
    end
    
    User["User"] --> Obtain["ObtainDockerImage"]
    Obtain --> Pull["PullPrebuiltImage"]
    Obtain --> Build["BuildFromSource"]
    
    Pull --> Registry["GitHubContainerRegistry<br>ghcr.io/mvt-project/mvt"]
    Build --> Source["CloneRepository<br>docker build"]
    
    Registry --> Main
    Registry --> iOS
    Registry --> Android
    Source --> Main
    Source --> iOS
    Source --> Android
    
    Main --> Run["RunContainer"]
    iOS --> Run
    Android --> Run
    
    Run --> Cases["AnalyzeDevices<br>/home/cases"]
```

Sources: [Dockerfile](), [Dockerfile.android](), [Dockerfile.ios](), [docs/docker.md]()

## Available Docker Images

MVT provides three distinct Docker images tailored to specific deployment scopes:

1. **Main Image** (`ghcr.io/mvt-project/mvt`) - Built on Ubuntu, containing both iOS and Android analysis tools, comprehensive runtime utilities, and an interactive shell environment [Dockerfile:105-168]().
2. **iOS-specific Image** (`ghcr.io/mvt-project/mvt:ios`) - Lightweight image built on Alpine Linux utilizing `mvt-ios` as the direct container entrypoint [Dockerfile.ios:107-138]().
3. **Android-specific Image** (`ghcr.io/mvt-project/mvt:android`) - Lightweight image built on Alpine Linux utilizing `mvt-android` as the direct container entrypoint [Dockerfile.android:2-37]().

```mermaid
flowchart LR
    subgraph "MainImageComponents"
        direction TB
        MainBase["UbuntuBase"]
        LibIMD["libimobiledeviceStack"]
        MVT["MVTPythonPackage"]
        AndroidTools["ADBAndTools"]
        ABE["ABEJar"]
    end
    
    subgraph "iOSImageComponents"
        direction TB
        iOSBase["AlpineBase"]
        iOSLibIMD["libimobiledeviceStack"]
        iOSMVT["MVTPythonPackage"]
        iOSEP["Entrypoint:mvt-ios"]
    end
    
    subgraph "AndroidImageComponents"
        direction TB
        AndroidBase["AlpineBase"]
        AndroidMVT["MVTPythonPackage"]
        ADB["ADBTools"]
        AndroidABE["ABEJar"]
        AndroidEP["Entrypoint:mvt-android"]
    end
```

Sources: [Dockerfile:105-168](), [Dockerfile.android:1-37](), [Dockerfile.ios:107-138]()

## Multi-Stage libimobiledevice Builds

To guarantee compatibility with modern iOS versions and provide bug fixes not always available in standard Linux package repositories, MVT compiles `libimobiledevice` and its dependencies from source using a multi-stage Docker build pattern [Dockerfile:3-103](), [Dockerfile.ios:3-103]().

The build pipeline consists of specialized build stages:
- `build-base`: Ubuntu 22.04 base equipped with compilation tools, `autoconf`, `automake`, `libtool`, and USB development headers [Dockerfile:3-20]().
- `build-libplist`: Compiles `libplist` for property list handling [Dockerfile:23-30]().
- `build-libimobiledevice-glue`: Compiles common utility functions [Dockerfile:33-43]().
- `build-libtatsu`: Compiles Apple Tatsu signing verification library [Dockerfile:46-56]().
- `build-libusbmuxd`: Compiles client-side USB multiplexer communication library [Dockerfile:59-70]().
- `build-libimobiledevice`: Compiles the core device communication library with debug enabled [Dockerfile:73-86]().
- `build-usbmuxd`: Compiles host-side USB connection daemon components [Dockerfile:89-103]().

```mermaid
flowchart TD
    subgraph "BuildStages"
        Base["build-base<br>Ubuntu 22.04 + build-essential"] --> Plist["build-libplist"]
        Plist --> Glue["build-libimobiledevice-glue"]
        Plist --> Tatsu["build-libtatsu"]
        Plist --> Usbmuxd["build-libusbmuxd"]
        Usbmuxd --> LibIMD["build-libimobiledevice"]
        Usbmuxd --> UsbmuxdDaemon["build-usbmuxd"]
    end
    
    subgraph "TargetImages"
        LibIMD --> MainImage["main / Dockerfile"]
        LibIMD --> iOSImage["main / Dockerfile.ios"]
    end
```

Sources: [Dockerfile:3-103](), [Dockerfile.ios:3-103]()

## ABE (Android Backup Extractor) Integration

For analyzing Android `.ab` backup files, MVT containers integrate the Android Backup Extractor (`abe.jar`) from the upstream repository [Dockerfile:152-156](), [Dockerfile.android:27-31]().

Key integration aspects include:
- **Download and Checksum Verification**: Automatically fetched during image build with an explicit SHA-256 checksum verification (`sha256:a20e07f8b2ea47620aff0267f230c3f1f495f097081fd709eec51cf2a2e11632`) [Dockerfile:152-154](), [Dockerfile.android:27-29]().
- **Runtime Location**: Placed at `/opt/abe/abe.jar` [Dockerfile:154](), [Dockerfile.android:29]().
- **Shell Alias**: Configured with a convenient shell alias `alias abe="java -jar /opt/abe/abe.jar"` in `~/.bashrc` to simplify execution [Dockerfile:156](), [Dockerfile.android:31]().

Sources: [Dockerfile:152-156](), [Dockerfile.android:27-31]()

## USB Passthrough and Device Access

Interacting with physical devices connected via USB requires passing host USB controllers or socket daemons into the container environment.

### Android USB Access via ADB
For Android devices connected over USB, container access can be established using either privileged mode or direct device mounting:
- **Privileged Mode (Less Secure)**: Grants full host bus access [docs/docker.md:41-43]()
  ```bash
  docker run -it --privileged -v /dev/bus/usb:/dev/bus/usb mvt
  ```
- **Device Flag (More Secure)**: Limits access to specific bus paths [docs/docker.md:45-47]()
  ```bash
  docker run -it --device=/dev/bus/usb/XXX/YYY mvt
  ```

### iOS USB Access via usbmuxd
For iOS devices, the host system runs `usbmuxd`, exposing a UNIX domain socket at `/var/run/usbmuxd`. MVT communicates with connected iOS devices by mounting this socket into the container [docs/docker.md:36-46]():
```bash
docker run -it \
    --mount type=bind,source=/var/run/usbmuxd,target=/var/run/usbmuxd \
    ghcr.io/mvt-project/mvt
```

```mermaid
flowchart TD
    subgraph "HostSystem"
        HostUSBMuxd["usbmuxd daemon<br>/var/run/usbmuxd"]
        HostUSB["USB Bus<br>/dev/bus/usb"]
    end
    
    subgraph "ContainerEnvironment"
        ContainerSocket["Bound Socket"]
        ContainerDevice["Bound Device"]
        MVTiOS["mvt-ios"]
        MVTAndroid["mvt-android"]
    end
    
    HostUSBMuxd -.->|"Bind Mount"| ContainerSocket
    HostUSB -.->|"Device Passthrough"| ContainerDevice
    
    ContainerSocket --> MVTiOS
    ContainerDevice --> MVTAndroid
```

Sources: [docs/docker.md:36-48]()

## Container Usage Patterns and Investigation Environment

The main MVT container provides a structured investigation workspace inside `/home/cases` [Dockerfile:162-164]().

Key environment features:
- **Default Working Directory**: Set to `/home/cases` for isolating artifact processing and outputs [Dockerfile:164]().
- **ADB Key Management**: Automatically checks and generates ADB keys in `/root/.android/adbkey` upon shell initialization if missing [Dockerfile:158-160](), [Dockerfile.android:33-35]().
- **Startup Banner**: Displays instructional text directing analysts to iOS and Android documentation resources [Dockerfile:165-167]().

Sources: [Dockerfile:158-168](), [Dockerfile.android:33-36]()

## Security Considerations and Troubleshooting

When deploying MVT inside Docker, adhere to the following operational security and troubleshooting guidelines:
1. **Privileged Access**: Avoid `--privileged` where possible; use `--device` bindings to restrict container capabilities [docs/docker.md:44-48]().
2. **Volume Permissions**: Ensure mounted backup volumes have appropriate read permissions to avoid permission-denied errors during SQLite extraction.
3. **Daemon Availability**: Verify that `usbmuxd` is running actively on the host before attempting iOS device discovery [docs/docker.md:36-38]().

Sources: [docs/docker.md:36-48]()

---

# Page: Update and Maintenance System

# Update and Maintenance System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/add-issue-to-project.yml](.github/workflows/add-issue-to-project.yml)
- [.github/workflows/mypy.yml](.github/workflows/mypy.yml)
- [.github/workflows/publish-release-docker.yml](.github/workflows/publish-release-docker.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/scripts/update-ios-releases.py](.github/workflows/scripts/update-ios-releases.py)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/update-ios-data.yml](.github/workflows/update-ios-data.yml)
- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [.readthedocs.yaml](.readthedocs.yaml)
- [Makefile](Makefile)
- [docs/development/plugins.md](docs/development/plugins.md)
- [src/mvt/android/parsers/proto/tombstone.py](src/mvt/android/parsers/proto/tombstone.py)
- [src/mvt/cli.py](src/mvt/cli.py)
- [src/mvt/common/cmd_plugins.py](src/mvt/common/cmd_plugins.py)
- [src/mvt/common/logo.py](src/mvt/common/logo.py)
- [src/mvt/common/updates.py](src/mvt/common/updates.py)
- [src/mvt/common/version.py](src/mvt/common/version.py)
- [tests/test_cli_verbose.py](tests/test_cli_verbose.py)

</details>



## Purpose and Scope

This document describes the automated maintenance systems that ensure MVT remains current and maintains code quality. The system encompasses automated iOS version tracking, continuous integration/continuous deployment (CI/CD) pipelines for testing and code quality, release and Docker publishing pipelines, and runtime update checks for software versions and threat intelligence indicators.

For information about the IOC system architecture and how indicators are used during analysis, see page 2.1. For installation procedures, see page 5.1. For testing infrastructure details, see page 6.2.

Sources: [.github/workflows/update-ios-data.yml:1-32](), [.github/workflows/publish-release-docker.yml:1-84](), [.github/workflows/tests.yml:1-56]()

## Overview

MVT's maintenance system consists of automated workflows and runtime checks that ensure code quality, current data, and up-to-date threat intelligence.

| System Component | Mechanism | Trigger | Purpose |
|------------------|-----------|---------|---------|
| iOS Version Updates | `update-ios-data.yml` | Every 6 hours (cron) | Keep `ios_versions.json` current |
| Test Suite | `tests.yml` | Push/PR to main | Validate code across Python 3.10-3.14 |
| Code Linting | `ruff.yml` | Push/PR to main | Enforce code style standards |
| Type Checking | `mypy.yml` | Manual dispatch / PR | Static type validation |
| Docker Publishing | `publish-release-docker.yml` | Push/Release/Dispatch | Build and publish multi-platform container images |
| MVT Version Check | `MVTUpdates.check()` | CLI startup | Notify users of new releases |
| IOC Updates | `IndicatorsUpdates.check()` | CLI startup (12hr cache) | Notify of updated indicators |

```mermaid
graph TB
    subgraph "GitHub_Actions_Workflows"
        IOS_WF[".github/workflows/update-ios-data.yml"]
        TESTS_WF[".github/workflows/tests.yml"]
        RUFF_WF[".github/workflows/ruff.yml"]
        MYPY_WF[".github/workflows/mypy.yml"]
        DOCKER_WF[".github/workflows/publish-release-docker.yml"]
    end
    
    subgraph "External_Data_Sources"
        APPLE_RSS["Apple RSS Feed"]
        PYPI_API["PyPI API"]
        GITHUB_API["GitHub API<br/>mvt-indicators repo"]
        GHCR["GitHub Container Registry<br/>ghcr.io"]
    end
    
    subgraph "Repository_Artifacts"
        IOS_JSON["src/mvt/ios/data/ios_versions.json"]
        VERSION_PY["src/mvt/common/version.py<br/>MVT_VERSION"]
        TEST_SUITE["tests/ directory<br/>pytest suite"]
        CODE["src/mvt/ codebase"]
    end
    
    subgraph "Runtime_Checks"
        CLI_STARTUP["src/mvt/cli.py<br/>logo() function"]
        MVT_CHECK["MVTUpdates.check()"]
        IOC_CHECK["IndicatorsUpdates.check()"]
    end
    
    IOS_WF -->|"Scrapes"| APPLE_RSS
    IOS_WF -->|"Updates"| IOS_JSON
    
    TESTS_WF -->|"Runs"| TEST_SUITE
    TESTS_WF -->|"Coverage on"| CODE
    
    RUFF_WF -->|"Lints"| CODE
    MYPY_WF -->|"Type checks"| CODE
    DOCKER_WF -->|"Builds & Pushes"| GHCR
    
    CLI_STARTUP --> MVT_CHECK
    CLI_STARTUP --> IOC_CHECK
    
    MVT_CHECK -->|"Queries"| PYPI_API
    MVT_CHECK -->|"Compares"| VERSION_PY
    
    IOC_CHECK -->|"Queries"| GITHUB_API
```

**Diagram: MVT Maintenance System Overview**

Sources: [.github/workflows/update-ios-data.yml:1-32](), [.github/workflows/tests.yml:1-56](), [.github/workflows/ruff.yml:1-29](), [.github/workflows/mypy.yml:1-28](), [.github/workflows/publish-release-docker.yml:1-84](), [src/mvt/common/logo.py:1-159]()

## iOS Version Database Updates

### Automated Workflow

The iOS version database is maintained through a GitHub Actions workflow that automatically discovers new iOS releases and updates the version mapping database.

```mermaid
graph LR
    subgraph "GitHub Actions Runner"
        TRIGGER["Workflow Trigger<br/>schedule or manual"]
        CHECKOUT["actions/checkout@v7"]
        SETUP["actions/setup-python@v7"]
        EXECUTE["Execute Script<br/>.github/workflows/scripts/update-ios-releases.py"]
        CREATE_PR["peter-evans/create-pull-request@v8"]
        
        TRIGGER --> CHECKOUT
        CHECKOUT --> SETUP
        SETUP --> EXECUTE
        EXECUTE --> CREATE_PR
    end
    
    subgraph "External Data"
        RSS["releases.rss<br/>developer.apple.com"]
    end
    
    subgraph "Repository Files"
        VERSION_JSON["src/mvt/ios/data/ios_versions.json"]
        DRAFT_PR["Draft Pull Request<br/>Branch: auto/add-new-ios-releases"]
    end
    
    EXECUTE -->|"GET"| RSS
    EXECUTE -->|"Reads/Writes"| VERSION_JSON
    CREATE_PR -->|"Creates"| DRAFT_PR
```

**Diagram: iOS Version Update Workflow**

The workflow is defined in [.github/workflows/update-ios-data.yml:1-32]() with two trigger mechanisms:
- **Scheduled**: Runs every 6 hours via cron expression `'0 */6 * * *'` [.github/workflows/update-ios-data.yml:5-7]()
- **Manual**: Can be triggered via `workflow_dispatch` [.github/workflows/update-ios-data.yml:4]()

Sources: [.github/workflows/update-ios-data.yml:1-32]()

### Update Script Implementation

The Python script [.github/workflows/scripts/update-ios-releases.py:1-96]() performs three key operations:

| Function | Implementation | Details |
|----------|---------------|---------|
| `download_apple_rss()` | Fetches feed via `urllib.request.urlopen()` | [.github/workflows/scripts/update-ios-releases.py:13-17]() |
| `parse_latest_ios_versions()` | Regex: `iOS (?P<version>[\d\.]+) (?P<beta>beta )?(\S*)?\((?P<build>.*)\)` | [.github/workflows/scripts/update-ios-releases.py:31-33]() <br/> Skips beta releases [.github/workflows/scripts/update-ios-releases.py:40-43]() <br/> Splits multiple builds on `" | "` [.github/workflows/scripts/update-ios-releases.py:47-51]() |
| `update_mvt()` | Loads `ios_versions.json`, merges new entries, sorts by `packaging.version.Version()` | [.github/workflows/scripts/update-ios-releases.py:56-80]() |

Sources: [.github/workflows/scripts/update-ios-releases.py:1-96]()

## CI/CD Testing Pipeline

### Test Workflow Configuration

The test workflow [.github/workflows/tests.yml:1-56]() validates MVT against multiple Python versions on every push or pull request to the main branch.

The matrix strategy [.github/workflows/tests.yml:16-19]() runs tests across Python versions `3.10`, `3.11`, `3.12`, `3.13`, and `3.14` with `fail-fast: false`.

Test execution steps:
1. Install dependencies via `uv sync --locked --group dev` [.github/workflows/tests.yml:35-37]()
2. Run tests with `make test-ci` [.github/workflows/tests.yml:38-41]()
3. Generate coverage reports and post PR comments via `MishaKav/pytest-coverage-comment` [.github/workflows/tests.yml:42-56]()

Sources: [.github/workflows/tests.yml:1-56]()

## Code Quality Pipelines

### Ruff Linting

The Ruff linting workflow [.github/workflows/ruff.yml:1-29]() enforces code style standards on all pushes and pull requests targeting `main` [.github/workflows/ruff.yml:2-6]() using `make ruff` [.github/workflows/ruff.yml:29]().

Sources: [.github/workflows/ruff.yml:1-29]()

### Mypy Type Checking

The Mypy workflow [.github/workflows/mypy.yml:1-28]() provides static type checking via `make mypy` [.github/workflows/mypy.yml:28](), triggered on pull requests and workflow dispatch [.github/workflows/mypy.yml:2-6]().

Sources: [.github/workflows/mypy.yml:1-28]()

## Release and Docker Publishing Pipelines

MVT automates container image publishing using [.github/workflows/publish-release-docker.yml:1-84](). This pipeline handles cross-platform container builds for the general toolkit as well as platform-specific variants.

```mermaid
graph TB
    subgraph "Triggers"
        PUSH["push to main"]
        RELEASE["release published"]
        DISPATCH["workflow_dispatch"]
    end
    
    subgraph "Matrix Strategy"
        DOCKER["Dockerfile<br/>tag-suffix: ''"]
        DOCKER_IOS["Dockerfile.ios<br/>tag-suffix: '-ios'"]
        DOCKER_ANDROID["Dockerfile.android<br/>tag-suffix: '-android'"]
    end
    
    subgraph "Build Pipeline"
        CHECKOUT["actions/checkout@v7"]
        LOGIN["docker/login-action<br/>ghcr.io"]
        META["docker/metadata-action<br/>tags and labels"]
        QEMU["docker/setup-qemu-action<br/>ARM64/AMD64 emulation"]
        BUILDX["docker/setup-buildx-action"]
        PUSH_ACTION["docker/build-push-action<br/>linux/amd64, linux/arm64"]
    end
    
    subgraph "Registry"
        GHCR["ghcr.io/mvt-project/mvt"]
    end
    
    PUSH --> CHECKOUT
    RELEASE --> CHECKOUT
    DISPATCH --> CHECKOUT
    
    CHECKOUT --> LOGIN
    LOGIN --> META
    META --> QEMU
    QEMU --> BUILDX
    BUILDX --> PUSH_ACTION
    
    DOCKER --> PUSH_ACTION
    DOCKER_IOS --> PUSH_ACTION
    DOCKER_ANDROID --> PUSH_ACTION
    
    PUSH_ACTION --> GHCR
```

**Diagram: Release and Docker Publishing Pipeline**

Key features of [.github/workflows/publish-release-docker.yml:1-84]():
- **Matrix Build Strategy**: Evaluates three Dockerfile variants (`Dockerfile`, `Dockerfile.ios`, `Dockerfile.android`) with corresponding tag suffixes [.github/workflows/publish-release-docker.yml:28-36]().
- **Multi-Architecture Support**: Uses QEMU and Docker Buildx to build and push images for both `linux/amd64` and `linux/arm64` platforms [.github/workflows/publish-release-docker.yml:65-79]().
- **Provenance & SBOM**: Generates security attestations (`provenance: mode=max`, `sbom: true`) during the build process [.github/workflows/publish-release-docker.yml:83-84]().

Sources: [.github/workflows/publish-release-docker.yml:1-84]()

## Runtime MVT Version Checks

### MVTUpdates Class

The `MVTUpdates` class in `src/mvt/common/updates.py` checks for new MVT software releases by querying the PyPI API.

The `check()` method sends a GET request to the PyPI JSON API with a timeout, extracts the latest version string, and compares it against `MVT_VERSION` using semantic versioning parsers [src/mvt/common/version.py:1-8]().

Sources: [src/mvt/common/updates.py:1-270](), [src/mvt/common/version.py:1-8]()

### Startup Integration

Version checks are integrated into the CLI startup via the `logo()` function [src/mvt/common/logo.py:149-159]() and `check_updates()` [src/mvt/common/logo.py:130-148]() in `src/mvt/common/logo.py`. Both iOS and Android CLI entry points invoke `logo()` upon startup unless disabled via `--disable-update-check` or `--disable-indicator-update-check` [src/mvt/cli.py:35-65]().

Sources: [src/mvt/common/logo.py:130-159](), [src/mvt/cli.py:35-65]()

## Version Management

### MVT_VERSION Constant

The MVT software version is retrieved dynamically via `importlib.metadata.version("mvt")` in [src/mvt/common/version.py:8]():

```python
MVT_VERSION = version("mvt")
```

This constant is displayed in CLI output and compared during update checks.

Sources: [src/mvt/common/version.py:1-8]()

## Indicators Update System

### IndicatorsUpdates Class

The `IndicatorsUpdates` class manages IOC file synchronization from remote repositories. It implements frequency-based checks (12-hour default cache frequency) via `should_check()` and updates indicators using a remote YAML index (`indicators.yaml`).

Sources: [src/mvt/common/updates.py:1-270]()

## Storage Locations

All update-related state is stored in the MVT data directory (`~/.local/share/mvt/`), including:
- `latest_indicators_check`: Timestamp of last check attempt
- `latest_indicators_update`: Timestamp of last successful update
- `indicators/`: Downloaded IOC files with sanitized filenames (`https_..._file.json`)

Sources: [src/mvt/common/updates.py:15-178]()

## Error Handling and User Feedback

Connection failures during update checks are caught gracefully (e.g., `requests.exceptions.ConnectionError`, `requests.exceptions.Timeout`), displaying non-blocking offline warnings via Rich print statements in `src/mvt/common/logo.py` without halting forensic execution [src/mvt/common/logo.py:21-39]().

Sources: [src/mvt/common/logo.py:21-39]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/development/custom_commands.md](docs/development/custom_commands.md)
- [docs/development/index.md](docs/development/index.md)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [src/mvt/ios/modules/mixed/calls.py](src/mvt/ios/modules/mixed/calls.py)
- [tests/test_cli_entry_points.py](tests/test_cli_entry_points.py)
- [uv.lock](uv.lock)

</details>



This page serves as a high-level guide for developers contributing to the Mobile Verification Toolkit (MVT). It covers project structure, build and configuration management, testing methodologies, and documentation practices. 

As a parent overview, this page introduces the core pillars of MVT's development environment. For detailed technical specifications, dependency lockfiles, custom tooling configurations, test execution specifics, and documentation pipelines, please refer to the child sections linked below.

Sources: [docs/development/index.md:1-22](), [pyproject.toml:1-127]()

## 6.1 Project Configuration

MVT relies on modern Python packaging standards, utilizing `pyproject.toml` as the primary configuration manifest and `uv` for lightning-fast dependency management and lockfile resolution (`uv.lock`) [pyproject.toml:1-52](). The build system leverages `setuptools` along with `setuptools_scm` to dynamically track package versions from git tags [pyproject.toml:75-77](). Console script entry points such as `mvt`, `mvt-ios`, and `mvt-android` map directly to their respective command-line execution groups [pyproject.toml:47-50]().

Tooling configurations for code quality, linting, and type safety—including `pytest`, `ruff`, and `mypy`—are centrally defined within `pyproject.toml` [pyproject.toml:85-114](). Additionally, developers use `Makefile` targets to orchestrate local installations, checks, and test runs consistently across environments.

For details, see [Project Configuration](#6.1).

Sources: [pyproject.toml:1-127](), [docs/development/index.md:5-22]()

```mermaid
graph TD
    subgraph "Project Manifest"
        PYPROJECT["pyproject.toml<br/>[project], [build-system], [tool.*]"]
        UV_LOCK["uv.lock<br/>Locked Dependencies"]
    end
    
    subgraph "Build & Packaging"
        SETUPTOOLS["setuptools & setuptools_scm<br/>Dynamic Versioning"]
        SCRIPTS["Entry Points<br/>mvt, mvt-ios, mvt-android"]
    end
    
    subgraph "Quality & Test Tools"
        RUFF["Ruff Linter"]
        MYPY["MyPy Type Checker"]
        PYTEST["Pytest Framework"]
    end
    
    PYPROJECT --> UV_LOCK
    PYPROJECT --> SETUPTOOLS
    PYPROJECT --> SCRIPTS
    PYPROJECT --> RUFF
    PYPROJECT --> MYPY
    PYPROJECT --> PYTEST
```
Sources: [pyproject.toml:1-127]()

## 6.2 Testing Framework

The MVT testing infrastructure is built upon `pytest`, organizing tests logically around platform-specific forensic modules, acquisition fixtures, and helper modules [pyproject.toml:90-93](). Configuration isolation and test environment setup are managed via `conftest.py` and reusable fixtures, ensuring tests run reliably without polluting local states or requiring live device hardware.

Test artifacts include mock iOS backups, Android extraction dumps, AndroidQF archives, and generated STIX2 indicators of compromise. Code coverage metrics are automatically computed and enforced through `pytest-cov`, providing visibility into untested code paths during local development and continuous integration runs [pyproject.toml:91]().

For details, see [Testing Framework](#6.2).

Sources: [pyproject.toml:90-93](), [.github/workflows/tests.yml:1-39]()

```mermaid
graph LR
    subgraph "Testing Suite"
        PYTEST_CFG["pytest.ini_options<br/>pyproject.toml"]
        TEST_DIR["tests/<br/>Platform Tests"]
    end
    
    subgraph "Fixtures & Artifacts"
        CONFTEST["conftest.py<br/>Config Isolation"]
        ARTIFACTS["Test Artifacts<br/>ios_backup, android_data, stix2"]
    end
    
    subgraph "Execution & Coverage"
        RUN_TESTS["pytest Execution"]
        COV_REPORT["pytest-cov<br/>Coverage Reports"]
    end
    
    PYTEST_CFG --> TEST_DIR
    TEST_DIR --> CONFTEST
    CONFTEST --> ARTIFACTS
    TEST_DIR --> RUN_TESTS
    RUN_TESTS --> COV_REPORT
```
Sources: [pyproject.toml:90-93](), [.github/workflows/tests.yml:1-39]()

## 6.3 Documentation System

MVT maintains comprehensive documentation using MkDocs combined with the Material theme (`mkdocs-material`), providing an intuitive and accessible guide for forensic researchers and developers alike [mkdocs.yml:1-21](). The documentation structure is governed by `mkdocs.yml`, mapping navigation across welcome guides, installation tutorials, platform-specific forensic methodologies for iOS and Android, and developer guidelines [mkdocs.yml:29-57]().

Integration with Read the Docs ensures seamless building and deployment of the documentation site on every commit. Furthermore, specialized methodology documents for iOS and Android forensic analysis are maintained alongside API references generated automatically via `mkdocstrings` [mkdocs.yml:22-24]().

For details, see [Documentation System](#6.3).

Sources: [mkdocs.yml:1-57](), [.readthedocs.yaml:1-20]()

```mermaid
graph TB
    subgraph "Documentation Source"
        MKDOCS_YML["mkdocs.yml<br/>Navigation & Theme"]
        DOCS_DIR["docs/<br/>Markdown Files"]
    end
    
    subgraph "Generation Pipeline"
        MKDOCS["MkDocs Engine"]
        MATERIAL["Material Theme & mkdocstrings"]
    end
    
    subgraph "Publishing"
        RTD["Read the Docs Integration"]
        SITE["docs.mvt.re"]
    end
    
    MKDOCS_YML --> MKDOCS
    DOCS_DIR --> MKDOCS
    MKDOCS --> MATERIAL
    MKDOCS --> RTD
    RTD --> SITE
```
Sources: [mkdocs.yml:1-57](), [.readthedocs.yaml:1-20]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [.readthedocs.yaml](.readthedocs.yaml)
- [.safety-policy.yml](.safety-policy.yml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [src/mvt/android/parsers/proto/tombstone.py](src/mvt/android/parsers/proto/tombstone.py)
- [src/mvt/common/version.py](src/mvt/common/version.py)
- [src/mvt/ios/modules/mixed/calls.py](src/mvt/ios/modules/mixed/calls.py)
- [tests/test_cli_entry_points.py](tests/test_cli_entry_points.py)
- [uv.lock](uv.lock)

</details>



This document explains MVT's project configuration system, centered on `pyproject.toml`, `uv.lock` dependency management, build system settings, CLI entry points, Makefile targets, and tool configurations for code quality enforcement (`pytest`, `ruff`, `mypy`, and the safety security policy).

---

## Project Structure Overview

MVT uses modern Python packaging specifications centered around `pyproject.toml` [pyproject.toml:1-127]() and managed via Astral's `uv` tool [`uv.lock:1-3`](). The repository follows a `src/` layout [pyproject.toml:117-120]() with version information managed dynamically via `setuptools_scm` [pyproject.toml:76,125-127]() and `importlib.metadata` [src/mvt/common/version.py:6-8]().

```mermaid
graph TB
    subgraph "Project Root"
        PyProject["pyproject.toml<br/>[project] metadata<br/>[build-system]<br/>[tool.*] configs"]
        UVLock["uv.lock<br/>Locked dependency graph"]
        Makefile["Makefile<br/>Development automation"]
        SafetyPolicy[".safety-policy.yml<br/>Vulnerability ignore rules"]
        Version["src/mvt/common/version.py<br/>MVT_VERSION via importlib.metadata"]
    end
    
    subgraph "Entry Points"
        MVT_CLI["mvt command"]
        iOS_CLI["mvt-ios command"]
        Android_CLI["mvt-android command"]
    end
    
    subgraph "Tool Configurations"
        Setuptools["setuptools<br/>Build backend"]
        Pytest["pytest<br/>Test runner"]
        Ruff["ruff<br/>Linter"]
        Mypy["mypy<br/>Type checker"]
    end
    
    PyProject -->|"[project.scripts]"| MVT_CLI
    PyProject -->|"[project.scripts]"| iOS_CLI
    PyProject -->|"[project.scripts]"| Android_CLI
    PyProject -->|"[build-system]"| Setuptools
    PyProject -->|"[tool.pytest.ini_options]"| Pytest
    PyProject -->|"[tool.ruff]"| Ruff
    PyProject -->|"[tool.mypy]"| MyPy
    
    UVLock -->|"pins versions for"| PyProject
    PyProject -->|"dynamic version"| Version
    Makefile -->|"invokes uv run"| Pytest
    Makefile -->|"invokes uv run"| Ruff
    Makefile -->|"invokes uv run"| MyPy
```

**Sources:** [pyproject.toml:1-127](), [uv.lock:1-3](), [Makefile:1-34](), [src/mvt/common/version.py:1-8](), [.safety-policy.yml:1-10]()

---

## Project Metadata & Build System

The `[project]` section specifies package metadata, runtime dependencies, Python constraints (`>= 3.10`), and script entry points [pyproject.toml:1-42](). 

### Build Configuration and Versioning
The build system utilizes `setuptools>=61.0` combined with `setuptools-scm>=8` under the `setuptools.build_meta` backend [pyproject.toml:75-78](). The version is determined dynamically via Git tags using the configuration defined in `[tool.setuptools_scm]` [pyproject.toml:125-127]():

```ini
[tool.setuptools_scm]
git_describe_command = "git describe --dirty --tags --long --match 'v*'"
```

At runtime, the version is retrieved via `importlib.metadata` in [src/mvt/common/version.py:6-8]():
```python
from importlib.metadata import version

MVT_VERSION = version("mvt")
```

**Sources:** [pyproject.toml:1-42, 75-78, 125-127](), [src/mvt/common/version.py:1-8]()

---

## Dependency Management via `uv.lock`

MVT uses Astral's `uv` for high-performance dependency resolution and virtual environment management, anchored by `uv.lock` [uv.lock:1-3]().

### Dependency Groups
- **Runtime Dependencies**: Defined under `[project.dependencies]` [pyproject.toml:19-40](), including essential forensic libraries like `iphone_backup_decrypt` [pyproject.toml:27](), `adb-shell[usb]` [pyproject.toml:29](), `pyahocorasick` [pyproject.toml:33](), and `betterproto2` [pyproject.toml:34]().
- **Development Dependency Group (`dev`)**: Specified in `[dependency-groups]` [pyproject.toml:52-66](), containing test frameworks (`pytest`, `pytest-cov`, `pytest-mock`), quality enforcement tools (`ruff`, `mypy`), and type stubs.
- **Documentation Group (`docs`)**: Contains `mkdocs`, `mkdocs-material`, and related extensions for documentation builds [pyproject.toml:67-73]().

```mermaid
graph LR
    subgraph "Manifest"
        PyProject["pyproject.toml<br/>[project.dependencies]<br/>[dependency-groups.dev]<br/>[dependency-groups.docs]"]
    end
    
    subgraph "Lockfile Engine"
        UVLock["uv.lock<br/>Version: 1, Revision: 3<br/>Platform resolution markers"]
    end
    
    subgraph "Environment Sync"
        UVSync["uv sync / uv sync --group dev"]
        VEnv[".venv/<br/>Isolated Python Environment"]
    end
    
    PyProject -->|pin resolution| UVLock
    UVLock --> UVSync
    UVSync --> VEnv
```

**Sources:** [pyproject.toml:19-73](), [uv.lock:1-15]()

---

## CLI Entry Points

Console entry points are defined under `[project.scripts]` [pyproject.toml:47-50](), mapping directly to internal Click command groups:

| Command | Entry Point Function | Description |
|---|---|---|
| `mvt` | `mvt.cli:main` [pyproject.toml:48]() | General multi-platform forensic utilities and coordinator |
| `mvt-ios` | `mvt.ios:main` [pyproject.toml:49]() | iOS extraction, backup decryption, and analysis CLI |
| `mvt-android` | `mvt.android:main` [pyproject.toml:50]() | Android backup, bugreport, and quick forensics CLI |

**Sources:** [pyproject.toml:47-50](), [tests/test_cli_entry_points.py:51-60]()

---

## Makefile Development Targets

Development tasks and CI pipeline scripts are automated via the project `Makefile` [Makefile:1-34](). All tool invocations prefix commands with `$(UV) run` to ensure execution within the managed virtual environment.

```mermaid
graph TB
    subgraph "Makefile Targets"
        CheckTarget["make check<br/>Runs ruff & mypy"]
        TestTarget["make test<br/>Runs pytest"]
        SyncTarget["make install / test-requirements<br/>Executes uv sync"]
        ProtoTarget["make generate-proto-parsers<br/>Compiles protobuf files"]
        DistTarget["make dist<br/>Builds source & wheel packages"]
    end
    
    subgraph "Underlying Tools"
        RuffExec["uv run ruff check ."]
        MypyExec["uv run mypy"]
        PytestExec["uv run pytest"]
        ProtocExec["uv run protoc (betterproto2)"]
        UvBuild["uv build"]
    end
    
    CheckTarget --> RuffExec
    CheckTarget --> MypyExec
    TestTarget --> PytestExec
    ProtoTarget --> ProtocExec
    DistTarget --> UvBuild
```

### Key Targets
- `make check`: Executes `ruff` and `mypy` static analysis [Makefile:4-10]().
- `make test` / `make test-ci`: Executes `pytest` with coverage configurations [Makefile:12-16]().
- `make install` / `make test-requirements`: Synchronizes dependencies using `uv sync` [Makefile:18-22]().
- `make generate-proto-parsers`: Compiles `.proto` definitions in `src/mvt/android/parsers/proto/` using `betterproto2` [Makefile:24-28]().
- `make clean`: Purges build directories and egg-info [Makefile:29-30]().

**Sources:** [Makefile:1-34]()

---

## Tool Configurations

### Pytest Configuration
Configured under `[tool.pytest.ini_options]` [pyproject.toml:90-93](), pytest is set up with strict coverage and reporting flags:
```ini
[tool.pytest.ini_options]
addopts = "-ra -q --cov=mvt --cov-report html --junitxml=pytest.xml --cov-report=term-missing:skip-covered"
testpaths = ["tests"]
```
Coverage runs omit test directories via `[tool.coverage.run]` [pyproject.toml:79-80]().

### Ruff Linter Configuration
Ruff is configured under `[tool.ruff]` [pyproject.toml:94-113]() to enforce code style and catch logical errors:
- **Lint selections**: `C90`, `E`, `F`, `W` (Flake8 default rules) [pyproject.toml:95]().
- **Ignored Rules**: Line length checks (`E501`) and complexity checks (`C901`) are omitted to accommodate forensic string formatting [pyproject.toml:96-97]().
- **Per-file ignores**: `__init__.py` files allow unused imports (`F401`) [pyproject.toml:109-110]().
- **Complexity limit**: Maximum McCabe complexity is constrained to `10` [pyproject.toml:112-113]().

### Mypy Static Type Checking
Configured under `[tool.mypy]` [pyproject.toml:85-89]() to verify type safety across source packages:
```ini
[tool.mypy]
install_types = false
ignore_missing_imports = true
packages = "src"
```

### Safety Policy Configuration
Dependency vulnerability scanning is guided by `.safety-policy.yml` [.safety-policy.yml:1-10](), which allows explicit exclusion of disputed or inapplicable CVE items during security audits:
```yaml
security:
    ignore-vulnerabilities:
        67599:
            reason: disputed, inapplicable
        70612:
            reason: disputed, inapplicable
```

**Sources:** [pyproject.toml:79-113](), [.safety-policy.yml:1-10]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mvt/android/modules/bugreport/__init__.py](src/mvt/android/modules/bugreport/__init__.py)
- [src/mvt/common/config.py](src/mvt/common/config.py)
- [src/mvt/common/indicators.py](src/mvt/common/indicators.py)
- [src/mvt/ios/modules/fs/shutdownlog.py](src/mvt/ios/modules/fs/shutdownlog.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/android/__init__.py](tests/android/__init__.py)
- [tests/android_androidqf/__init__.py](tests/android_androidqf/__init__.py)
- [tests/artifacts/androidqf/dumpsys.txt](tests/artifacts/androidqf/dumpsys.txt)
- [tests/artifacts/generate_stix.py](tests/artifacts/generate_stix.py)
- [tests/artifacts/ios_backup/0d/0d609c54856a9bb2d56729df1d68f2958a88426b](tests/artifacts/ios_backup/0d/0d609c54856a9bb2d56729df1d68f2958a88426b)
- [tests/artifacts/ios_backup/64/64d0019cb3d46bfc8cce545a8ba54b93e7ea9347](tests/artifacts/ios_backup/64/64d0019cb3d46bfc8cce545a8ba54b93e7ea9347)
- [tests/artifacts/ios_backup/Info.plist](tests/artifacts/ios_backup/Info.plist)
- [tests/artifacts/ios_backup/Manifest.db](tests/artifacts/ios_backup/Manifest.db)
- [tests/common/__init__.py](tests/common/__init__.py)
- [tests/common/test_config.py](tests/common/test_config.py)
- [tests/common/test_indicators.py](tests/common/test_indicators.py)
- [tests/common/test_utils.py](tests/common/test_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/ios_backup/__init__.py](tests/ios_backup/__init__.py)
- [tests/ios_fs/__init__.py](tests/ios_fs/__init__.py)
- [tests/ios_fs/test_shutdownlog.py](tests/ios_fs/test_shutdownlog.py)
- [tests/utils.py](tests/utils.py)

</details>



This document describes MVT's pytest-based testing infrastructure, including test organization, fixtures, artifact management, module testing patterns, and continuous integration setup. For information about project configuration and dependencies, see [Project Configuration](#6.1). For documentation generation, see [Documentation System](#6.3).

## Test Infrastructure

MVT uses `pytest` as its primary testing framework with coverage reporting and continuous integration (CI) integration. The test infrastructure is configured through `pyproject.toml` and includes specialized test dependencies and config isolation mechanisms.

### Pytest Configuration

The pytest configuration is defined in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
addopts = "-ra -q --cov=mvt --cov-report html --cov-report=term-missing:skip-covered"
testpaths = ["tests"]
```

This configuration:
- Enables short test summary info (`-ra`) for all test outcomes
- Runs in quiet mode (`-q`)
- Generates coverage reports for the `mvt` package
- Produces HTML coverage reports in the `htmlcov/` directory
- Shows missing coverage lines in terminal output

### Configuration Isolation and Conftest Setup

To ensure that the test suite neither reads nor writes the developer's personal MVT settings, downloaded indicators, or update-check state, `tests/conftest.py` isolates MVT configuration and data folders prior to importing any MVT modules [tests/conftest.py:16-25]():

```python
MVT_TEST_HOME = tempfile.mkdtemp(prefix="mvt-tests-")
atexit.register(shutil.rmtree, MVT_TEST_HOME, ignore_errors=True)
os.environ["MVT_CONFIG_FOLDER"] = os.path.join(MVT_TEST_HOME, "config")
os.environ["MVT_DATA_FOLDER"] = os.path.join(MVT_TEST_HOME, "data")
```

Furthermore, settings are initialized via `MVTSettings.initialise()` [src/mvt/common/config.py:91-106](), ensuring that environment variables do not get inadvertently persisted back into `config.yaml` [tests/common/test_config.py:14-30]().

**Sources:** [tests/conftest.py:1-25](), [src/mvt/common/config.py:91-106](), [tests/common/test_config.py:14-30]()

## Test Organization

```mermaid
graph TB
    subgraph "tests/"
        CONFTEST["conftest.py<br/>Global fixtures"]
        UTILS["utils.py<br/>Helper functions"]
        
        subgraph "tests/common/"
            TEST_IND["test_indicators.py<br/>Indicators system tests"]
            TEST_CFG["test_config.py<br/>Configuration isolation tests"]
            TEST_UTL["test_utils.py<br/>Utility tests"]
        end
        
        subgraph "tests/ios/"
            TEST_IOS_MOD["test_*.py<br/>iOS module tests"]
        end
        
        subgraph "tests/android/"
            TEST_AND_ART["test_artifact_*.py<br/>Artifact parser tests"]
        end
        
        subgraph "tests/android_androidqf/"
            TEST_AQF["test_packages.py<br/>AndroidQF module tests"]
        end
        
        subgraph "tests/artifacts/"
            GEN_STIX["generate_stix.py<br/>STIX generator"]
            IOS_BACKUP["ios_backup/<br/>iOS backup samples"]
            ANDROIDQF["androidqf/<br/>AndroidQF samples"]
            STIX_FILES["stix2/<br/>STIX IOC files"]
        end
    end
    
    CONFTEST --> TEST_IND
    CONFTEST --> TEST_CFG
    CONFTEST --> TEST_IOS_MOD
    CONFTEST --> TEST_AND_ART
    CONFTEST --> TEST_AQF
    
    UTILS --> TEST_IOS_MOD
    UTILS --> TEST_AND_ART
    UTILS --> TEST_AQF
    
    GEN_STIX -.-> CONFTEST
    
    IOS_BACKUP -.-> TEST_IOS_MOD
    ANDROIDQF -.-> TEST_AQF
    STIX_FILES -.-> TEST_IND
```

Tests are organized by platform and component:

- **`tests/common/`** - Core infrastructure tests (`test_indicators.py`, `test_config.py`, `test_utils.py`) [tests/common/test_indicators.py:1-15](), [tests/common/test_config.py:1-12](), [tests/common/test_utils.py:1-23]()
- **`tests/ios/`** - iOS module and artifact tests [tests/ios_fs/test_shutdownlog.py:1-8]()
- **`tests/android/`** - Android artifact parser tests
- **`tests/android_androidqf/`** - Android Quick Forensics module tests
- **`tests/artifacts/`** - Test data and artifact generation scripts (`generate_stix.py`, backup samples, `androidqf` files) [tests/artifacts/generate_stix.py:1-116](), [tests/utils.py:21-36]()

**Sources:** [tests/utils.py:21-36](), [tests/conftest.py:1-25](), [tests/artifacts/generate_stix.py:1-116]()

## Test Fixtures and Utilities

### Global Fixtures

The `conftest.py` file provides session-scoped and function-scoped fixtures available across the test suite [tests/conftest.py:27-108]().

```mermaid
graph LR
    subgraph "Fixtures in conftest.py"
        TMP_FACTORY["tmp_path_factory<br/>Session fixture"]
        CLEAN_ENV["clean_test_env<br/>Session autouse fixture"]
        IND_FILE["indicator_file<br/>Session fixture"]
        IND_FACTORY["indicators_factory<br/>Function fixture"]
        RESTORE_CLI["restore_cli_commands<br/>Function fixture"]
    end
    
    subgraph "Target Objects"
        STIX_PATH["indicators.stix2"]
        IND_OBJ["Indicators instance"]
        CLI_GROUPS["mvt CLI groups"]
    end
    
    TMP_FACTORY --> IND_FILE
    IND_FILE --> STIX_PATH
    CLEAN_ENV -.-> "Removes MVT_STIX2 env"
    IND_FILE --> IND_FACTORY
    IND_FACTORY --> IND_OBJ
    RESTORE_CLI --> CLI_GROUPS
```

#### indicator_file Fixture
Generates a temporary STIX2 file populated with test indicators for IOC matching tests [tests/conftest.py:27-32]():
```python
@pytest.fixture(scope="session", autouse=True)
def indicator_file(request, tmp_path_factory):
    indicator_dir = tmp_path_factory.mktemp("indicators")
    stix_path = indicator_dir / "indicators.stix2"
    generate_test_stix_file(stix_path)
    return str(stix_path)
```

#### indicators_factory Fixture
Provides a factory function for instantiating custom `Indicators` objects prepopulated with specific artifact test vectors [tests/conftest.py:43-73]():
```python
@pytest.fixture()
def indicators_factory(indicator_file):
    def f(
        domains=[],
        emails=[],
        file_names=[],
        file_paths=[],
        processes=[],
        app_ids=[],
        app_cert_hashes=[],
        android_property_names=[],
        files_sha256=[],
    ):
        ...
```

#### restore_cli_commands Fixture
Isolates external CLI command registrations between tests by taking snapshots of command groups (`neutral_cli`, `ios_cli`, `android_cli`) and restoring them after each test [tests/conftest.py:76-108]().

**Sources:** [tests/conftest.py:27-108]()

### Test Utilities

The `tests/utils.py` module exposes helper routines to locate test files and mutate test databases [tests/utils.py:11-78]():

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_artifact(fname)` | Resolve absolute path to test artifact | `str` or `None` [tests/utils.py:11-18]() |
| `get_artifact_folder()` | Get root path of `tests/artifacts/` | `str` [tests/utils.py:21-22]() |
| `get_ios_backup_folder()` | Get iOS backup test artifacts directory | `str` [tests/utils.py:25-26]() |
| `get_android_backup_folder()` | Get Android backup test artifacts directory | `str` [tests/utils.py:29-30]() |
| `get_android_androidqf()` | Get AndroidQF artifacts directory | `str` [tests/utils.py:33-34]() |
| `add_backup_manifest_entry(...)` | Register test entry in iOS backup `Manifest.db` | `None` [tests/utils.py:41-54]() |
| `delete_tmp_db_files(file_path)` | Clean up SQLite temp (`-wal`, `-shm`) sidecars | `None` [tests/utils.py:57-67]() |
| `list_files(path)` | Recursively collect relative paths from directory | `List[str]` [tests/utils.py:69-78]() |

**Sources:** [tests/utils.py:11-78]()

## Test Artifacts

### STIX2 IOC Generation

Test IOC bundles are programmatically generated via `tests/artifacts/generate_stix.py` [tests/artifacts/generate_stix.py:11-112]() using the official `stix2` Python library [tests/artifacts/generate_stix.py:8]():

```mermaid
graph LR
    subgraph "generate_test_stix_file()"
        GEN_DOM["Domains<br/>example.org"]
        GEN_IP["IPs<br/>198.51.100.1"]
        GEN_PROC["Processes<br/>Launch"]
        GEN_FILE["Files<br/>/var/foobar/txt"]
        GEN_HASH["Hashes<br/>SHA-256, SHA-1"]
        GEN_URL["URLs<br/>http://example.com/thisisbad"]
    end
    
    subgraph "STIX Objects"
        MALWARE["Malware<br/>TestMalware"]
        INDICATOR["Indicator<br/>malicious-activity"]
        REL["Relationship<br/>indicates"]
    end
    
    subgraph "Output File"
        BUNDLE["Bundle<br/>indicators.stix2"]
    end
    
    GEN_DOM --> INDICATOR
    GEN_IP --> INDICATOR
    GEN_PROC --> INDICATOR
    GEN_FILE --> INDICATOR
    GEN_HASH --> INDICATOR
    GEN_URL --> INDICATOR
    
    MALWARE --> BUNDLE
    INDICATOR --> BUNDLE
    REL --> BUNDLE
```

**Sources:** [tests/artifacts/generate_stix.py:1-116]()

## Module and System Testing Patterns

### Indicators System Tests

Core indicator parsing, URL verification, and pattern matching are thoroughly tested in `tests/common/test_indicators.py` [tests/common/test_indicators.py:1-170](). Tests cover:
- Parsing custom and real-world STIX bundles (e.g., Cytrox investigation STIX files and AlienVault OTX pulses) [tests/common/test_indicators.py:32-69]().
- URL unshortening limits, batching order preservation, and network access toggle enforcement via `settings.NETWORK_ACCESS_ALLOWED` [tests/common/test_indicators.py:93-167]().

### iOS Module Testing Example

iOS modules such as `ShutdownLog` are tested by mocking or passing filesystem target paths [tests/ios_fs/test_shutdownlog.py:17-59]() and calling `run_module(module)` [tests/ios_fs/test_shutdownlog.py:31]():

```python
def test_discovers_rotated_shutdown_logs(self, tmp_path):
    diagnostics_path = tmp_path / "private/var/db/diagnostics"
    diagnostics_path.mkdir(parents=True)
    (diagnostics_path / "shutdown.log").write_text(
        _shutdown_log_entry(100, "/usr/libexec/first", 1_700_000_000),
        encoding="utf-8",
    )
    module = ShutdownLog(target_path=str(tmp_path))
    run_module(module)
    assert {result["client"] for result in module.results} == {"/usr/libexec/first"}
```

**Sources:** [tests/common/test_indicators.py:1-170](), [tests/ios_fs/test_shutdownlog.py:1-59]()

## Coverage Reporting

Coverage reporting is executed via `pytest-cov` and integrated into the build configuration [pyproject.toml:79-81](). Coverage exclusions are applied to test folders (`tests/*`) [pyproject.toml:67-71]():

```toml
[tool.coverage.run]
omit = ["tests/*"]

[tool.coverage.html]
directory = "htmlcov"
```

**Sources:** [pyproject.toml:67-81]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/android/adb.md](docs/android/adb.md)
- [docs/android/intrusion_logs.md](docs/android/intrusion_logs.md)
- [docs/android/methodology.md](docs/android/methodology.md)
- [docs/development/custom_commands.md](docs/development/custom_commands.md)
- [docs/development/index.md](docs/development/index.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This page details the technical architecture of the documentation system used by the Mobile Verification Toolkit (MVT). It covers the MkDocs-based static site generator, the `mkdocs.yml` navigation configuration, Read the Docs integration via `.readthedocs.yaml`, the Material theme, and how platform-specific methodology documentation for iOS and Android is organized and maintained.

Sources: [mkdocs.yml:1-57](), [.readthedocs.yaml:1-21]()

## Overview and Build System

The MVT documentation system uses [MkDocs](https://www.mkdocs.org/) combined with the `material` theme [mkdocs.yml:18-19]() to build a responsive technical documentation site. The build process transforms Markdown source files located in the `docs/` directory into static HTML artifacts.

```mermaid
flowchart TB
    subgraph "Code Entity Space"
        MkDocsConfig["mkdocs.yml"]
        ReadTheDocsConfig[".readthedocs.yaml"]
        MarkdownDocs["docs/ directory"]
    end
    
    subgraph "Documentation System"
        MkDocsEngine["MkDocs Static Site Generator"]
        MaterialTheme["material theme plugin"]
        SearchPlugin["search plugin"]
        DocstringsPlugin["mkdocstrings plugin"]
    end
    
    subgraph "Output Space"
        StaticHTML["site/ HTML Output"]
        RTDPlatform["Read the Docs Hosting Platform"]
    end

    MarkdownDocs --> MkDocsEngine
    MkDocsConfig --> MkDocsEngine
    ReadTheDocsConfig --> RTDPlatform
    MkDocsEngine --> MaterialTheme
    MkDocsEngine --> SearchPlugin
    MkDocsEngine --> DocstringsPlugin
    MkDocsEngine --> StaticHTML
    StaticHTML --> RTDPlatform
```

Sources: [mkdocs.yml:1-24](), [.readthedocs.yaml:1-21]()

## Read the Docs Integration

Documentation deployment is automated via Read the Docs, controlled by the root-level configuration file `.readthedocs.yaml` [.readthedocs.yaml:1-21](). 

The build environment executes under Ubuntu 24.04 using Python 3.11 [.readthedocs.yaml:8-11](). Dependency resolution and environment synchronization are handled by `uv` using the `sync` command targeting the `docs` dependency group [.readthedocs.yaml:16-21]():

```yaml
version: 2

build:
  os: "ubuntu-24.04"
  tools:
    python: "3.11"

mkdocs:
  configuration: mkdocs.yml

python:
  install:
    - method: uv
      command: sync
      groups:
        - docs
```

Sources: [.readthedocs.yaml:1-21]()

## Navigation and Site Structure

The site navigation is explicitly defined within the `nav` section of `mkdocs.yml` [mkdocs.yml:29-57](). Certain documentation pages, such as the deprecated ADB analysis notes, are excluded from the rendered navigation tree using the `not_in_nav` configuration [mkdocs.yml:6-7]().

```mermaid
flowchart LR
    subgraph "Configuration Space"
        MKConfig["mkdocs.yml nav block"]
    end

    subgraph "Natural Language Space"
        RootIndex["Welcome (index.md)"]
        Intro["Introduction (introduction.md)"]
        Install["Installation (install.md)"]
        IOSSec["MVT for iOS"]
        AndroidSec["MVT for Android"]
        DevSec["Development Section"]
    end

    subgraph "Hidden Source Files"
        ADBPage["android/adb.md<br>(not_in_nav)"]
    end

    MKConfig --> RootIndex
    MKConfig --> Intro
    MKConfig --> Install
    MKConfig --> IOSSec
    MKConfig --> AndroidSec
    MKConfig --> DevSec
    MKConfig -.-> ADBPage
```

Sources: [mkdocs.yml:1-57]()

## Maintaining iOS and Android Methodology Docs

Platform-specific forensic methodologies are maintained as dedicated Markdown documents under the `docs/ios/` and `docs/android/` subdirectories, and are integrated directly into the `mkdocs.yml` navigation hierarchy [mkdocs.yml:35-50]().

### iOS Methodology
The iOS documentation set covers backup creation via iTunes and `libimobiledevice` [mkdocs.yml:38-40](), filesystem dump extraction and verification [mkdocs.yml:42-44](), sysdiagnose analysis [mkdocs.yml:45](), and a catalog of extracted forensic records [mkdocs.yml:46]() (`docs/ios/records.md`).

### Android Methodology
The Android methodology documents address the constraints of Android data acquisition, detailing the transition away from direct ADB inspection [docs/android/adb.md:1-29]() toward structured extraction tools like [AndroidQF](https://github.com/mvt-project/androidqf) [docs/android/methodology.md:9-39](). It also documents newer telemetry sources such as encrypted Android Intrusion Logs (`docs/android/intrusion_logs.md`) [mkdocs.yml:50]().

Sources: [mkdocs.yml:35-50](), [docs/android/methodology.md:1-75](), [docs/android/intrusion_logs.md:1-82](), [docs/android/adb.md:1-29]()

## Markdown Extensions and Plugins

MVT leverages several MkDocs plugins and Python-Markdown extensions to support rich technical documentation features [mkdocs.yml:8-24]().

### Markdown Extensions
- `attr_list`: Allows custom HTML attributes on Markdown elements [mkdocs.yml:9]().
- `admonition`: Renders styled callout boxes (notes, warnings, info) [mkdocs.yml:10]().
- `pymdownx.emoji`: Translates emoji shortcuts into SVG icons via twemoji [mkdocs.yml:11-13]().
- `pymdownx.superfences`: Provides nested and advanced fenced code block formatting [mkdocs.yml:14]().
- `pymdownx.inlinehilite`: Enables inline code syntax highlighting [mkdocs.yml:15]().
- `pymdownx.highlight`: Integrates Pygments for code block syntax highlighting [mkdocs.yml:16-17]().

### MkDocs Plugins
- `search`: Builds a client-side search index for documentation pages [mkdocs.yml:23]().
- `mkdocstrings`: Dynamically extracts Python docstrings from codebase modules to generate inline API documentation [mkdocs.yml:24]().

Sources: [mkdocs.yml:8-24]()

---

# Page: Extensibility and Plugins

# Extensibility and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/development/custom_commands.md](docs/development/custom_commands.md)
- [docs/development/index.md](docs/development/index.md)
- [docs/development/plugin_configuration.md](docs/development/plugin_configuration.md)
- [mkdocs.yml](mkdocs.yml)
- [src/mvt/common/module_loader.py](src/mvt/common/module_loader.py)
- [src/mvt/plugin.py](src/mvt/plugin.py)
- [tests/common/test_module_loader.py](tests/common/test_module_loader.py)
- [tests/common/test_plugin.py](tests/common/test_plugin.py)
- [tests/plugin_fixtures.py](tests/plugin_fixtures.py)
- [tests/test_custom_modules.py](tests/test_custom_modules.py)

</details>



## Purpose and Scope

This page provides a high-level overview of Mobile Verification Toolkit's (MVT) extension mechanisms [docs/development/index.md:1-4](). MVT supports adding custom forensic modules [docs/development/index.md:49-56](), registering custom CLI commands [docs/development/custom_commands.md:3-8](), and managing namespaced plugin configurations [docs/development/plugin_configuration.md:1-8](). 

As a parent page, this document outlines the core extension workflows and links to specialized child pages for deeper technical implementation details.

Sources: `docs/development/index.md:1-4`, `docs/development/custom_commands.md:3-8`, `docs/development/plugin_configuration.md:1-8`

---

## 7.1. Custom Modules

MVT allows developers to write custom forensic modules that integrate into existing execution pipelines [docs/development/index.md:49-56](). Custom modules can be distributed as installable Python packages registering through the `mvt.modules` entry point group [src/mvt/common/module_loader.py:26] or loaded locally via the `--load-module` CLI flag and the `MVT_CUSTOM_MODULES` environment variable [docs/development/index.md:58-62](). 

Modules subclass `MVTModule` or platform-specific extraction helpers (`IOSExtraction`, `SysdiagnoseExtraction`, `AndroidQFModule`, `AndroidBackupModule`, or `BugReportModule`) and declare the commands they support in `supported_commands` [docs/development/index.md:85-142]().

For detailed documentation on module loading mechanics, entry points, module replacement, and logging namespaces (`mvt.ext`), see [Custom Modules](#7.1).

```mermaid
graph TD
    A["CustomModuleFile"] -->|"--load-module"| B["load_custom_modules_from_path()"]
    C["InstalledPythonPackage"] -->|"mvt.modules"| D["discover_mvt_modules()"]
    B --> E["MVTModule"]
    D --> E
    E --> F["CmdIOSCheckBackup"]
```
*Diagram: Flow of custom module discovery and loading into MVT execution commands.*

Sources: `docs/development/index.md:49-142`, `src/mvt/common/module_loader.py:25-28`

---

## 7.2. Custom Commands and CLI Plugins

In addition to analysis modules, MVT supports extending the command-line interface by registering custom top-level commands or subcommands on `mvt`, `mvt-ios`, and `mvt-android` [docs/development/custom_commands.md:3-5](). Click-based command packages expose their operations via the `mvt.cli_plugins`, `mvt.ios.cli_plugins`, and `mvt.android.cli_plugins` entry point groups [docs/development/custom_commands.md:36-48](). 

During development, commands can be loaded dynamically using `--load-command` or the `MVT_*_CUSTOM_COMMANDS` environment variables [docs/development/custom_commands.md:118-126](). Modules that orchestrate their own execution flows inherit from the `Command` base class [docs/development/custom_commands.md:128-135]().

For details on command registration, execution hooks, and the `mvt plugins` management commands, see [Custom Commands and CLI Plugins](#7.2).

```mermaid
graph TD
    A["PluginPackage"] -->|"mvt.ios.cli_plugins"| B["Click Command Group"]
    C["--load-command"] -->|Path Loading| D["cli"]
    E["Environment Variables"] -->|"MVT_IOS_CUSTOM_COMMANDS"| D
    B --> F["mvt-ios CLI"]
    D --> F
```
*Diagram: Integration of CLI plugins into MVT console entry points.*

Sources: `docs/development/custom_commands.md:3-8,36-48,118-135`, `src/mvt/plugin.py:16`

---

## 7.3. Plugin Configuration and Updates

To safely persist credentials, API keys, and operational state without interfering with MVT's internal configuration (`config.yaml`), plugins utilize a namespaced configuration architecture [docs/development/plugin_configuration.md:1-14](). The stable public API for plugin development is exposed via `src/mvt/plugin.py`, providing unified access to logging, data directories, timestamp utilities, and configuration classes [src/mvt/plugin.py:6-80]().

Plugin settings subclass `MVTPluginSettings`, automatically resolving values from direct arguments, environment variables (`MVT_PLUGIN_*`), and isolated YAML files located under `~/.config/mvt/plugins/` [docs/development/plugin_configuration.md:16-23,70-87,140-147]().

For detailed specifications on the metadata API, settings validation, and plugin update checks, see [Plugin Configuration and Updates](#7.3).

```mermaid
graph TD
    A["MVTPluginSettings Subclass"] -->|Load Settings| B["~/.config/mvt/plugins/*.yaml"]
    A -->|Plugin Data| C["plugin_data_folder()"]
    D["src/mvt/plugin.py"] -->|Exposes API| E["Custom Plugin Modules"]
```
*Diagram: Plugin settings and data isolation structures.*

Sources: `docs/development/plugin_configuration.md:1-23,70-87,140-147`, `src/mvt/plugin.py:1-80`

---

# Page: Custom Modules

# Custom Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/development/custom_commands.md](docs/development/custom_commands.md)
- [docs/development/index.md](docs/development/index.md)
- [mkdocs.yml](mkdocs.yml)
- [src/mvt/common/alerts.py](src/mvt/common/alerts.py)
- [src/mvt/common/command.py](src/mvt/common/command.py)
- [src/mvt/common/module.py](src/mvt/common/module.py)
- [src/mvt/common/module_loader.py](src/mvt/common/module_loader.py)
- [tests/common/test_command.py](tests/common/test_command.py)
- [tests/common/test_module_loader.py](tests/common/test_module_loader.py)
- [tests/test_custom_modules.py](tests/test_custom_modules.py)

</details>



## Purpose and Scope

This page documents the internal architecture and implementation of Mobile Verification Toolkit's (MVT) custom module extension system. It details how MVT discovers, loads, and executes forensic modules supplied outside the core codebase via package entry points (`mvt.modules`), environment variables (`MVT_CUSTOM_MODULES`), and command-line flags (`--load-module`). Additionally, it covers module replacement semantics, logging namespace isolation via `mvt.ext`, and the underlying `module_loader` implementation.

Sources: `src/mvt/common/module_loader.py:1-415()`, `src/mvt/common/command.py:39-92()`

---

## 1. Module Loading Mechanisms

MVT supports three primary entry vectors for custom forensic modules:
1. **Installed Python Packages (`mvt.modules`)**: Packages register module factories or lists via standard setuptools entry points under the `mvt.modules` group [src/mvt/common/module_loader.py:26-26]().
2. **Environment Variables (`MVT_CUSTOM_MODULES`)**: Paths to python files or directories defined in the environment are loaded automatically at runtime [src/mvt/common/module_loader.py:25-25]().
3. **Command-Line Arguments (`--load-module`)**: Explicit file or directory paths passed directly to `check-*` CLI commands [tests/test_custom_modules.py:49-69]().

```title="Module Discovery Architecture"
graph TD
    A["CLIInvocation"] --> B["load_custom_modules()"]
    B --> C["importlib.metadata.entry_points(group='mvt.modules')"]
    B --> D["os.getenv('MVT_CUSTOM_MODULES')"]
    B --> E["CLIArgs '--load-module'"]
    D --> F["load_custom_modules_from_path()"]
    E --> F
    C --> G["Package Modules"]
    F --> H["_load_python_file()"]
    H --> I["discover_mvt_modules()"]
    I --> J["Extracted MVTModule Subclasses"]
```
Sources: `src/mvt/common/module_loader.py:25-30()`, `tests/test_custom_modules.py:49-144()`

---

## 2. The `module_loader` Implementation

The core logic for parsing and importing external modules resides in `src/mvt/common/module_loader.py`. 

### Key Functions and Classes
- `ModuleOrigin`: A frozen dataclass recording the origin provenance (`kind` as `builtin`, `package`, or `path`), package/file name, version, commit hash, and file SHA-256 checksum [src/mvt/common/module_loader.py:39-53]().
- `load_custom_modules(file_paths)`: Coordinates loading from package entry points and optional path arguments while deduplicating classes [tests/test_custom_modules.py:137-168]().
- `load_custom_modules_from_path(path)`: Recursively or directly iterates through file systems via `_iter_module_files()`, executing python files in sorted order while ignoring hidden files and `__init__.py` [src/mvt/common/module_loader.py:136-194]().
- `_load_python_file(path)`: Dynamically creates a module spec using `importlib.util.spec_from_file_location`, registers it into `sys.modules`, and executes the module loader [src/mvt/common/module_loader.py:158-174]().
- `discover_mvt_modules(module)`: Inspects module members for valid subclasses of `MVTModule` defined within that module namespace [src/mvt/common/module_loader.py:176-187]().

Sources: `src/mvt/common/module_loader.py:39-194()`

---

## 3. Module Replacement Semantics

Custom modules can supersede existing built-in or custom modules by declaring the `replaces` attribute [src/mvt/common/module.py:49-53]() and [docs/development/index.md:26-36]().

```title="Module Resolution and Replacement Flow"
graph TD
    A["Command.__init__()"] --> B["Collect Builtin & Custom Modules"]
    B --> C["Evaluate 'replaces' Attributes"]
    C --> D["Build module_replacements Map"]
    D --> E["Filter Out Superseded Classes"]
    E --> F["Topological Dependency Sort"]
    F --> G["Run Final Module Execution List"]
```

When both a target module and a replacement module are present in a command context:
- The base module class specified in `replaces` is removed from execution [src/mvt/common/module.py:49-53]().
- The replacement module inherits or assumes the dependencies and position of the superseded module [docs/development/index.md:26-36]().
- The `Command` instance records these substitutions within its `module_replacements` mapping dictionary [src/mvt/common/command.py:76-78]().

Sources: `src/mvt/common/module.py:45-54()`, `src/mvt/common/command.py:76-78()`, `docs/development/index.md:26-36()`

---

## 4. Logging Namespaces and Isolation

External modules and plugins do not share the core `mvt` logger hierarchy directly. This prevents logging pollution and ensures external log messages route correctly to handlers and output files [src/mvt/common/module_loader.py:91-113]().

### Logging Helper Functions
- `get_module_logger(module_class)`: Determines whether a module belongs to the builtin namespace (`mvt.*`) or maps external plugin/file modules under the `mvt.ext` logger namespace [src/mvt/common/module_loader.py:91-113]().
- `get_plugin_logger(name)`: Provides an isolated logger for general custom scripts or command plugins, stripping plugin package prefixes (e.g., `mvt_plugin_`) and rooting them under `mvt.ext` [src/mvt/common/module_loader.py:115-134]().

| Module Origin | Logger Namespace Pattern | Example Resolved Logger |
| :--- | :--- | :--- |
| **Builtin Module** | `mvt.*` | `mvt.ios.modules.mixed.whatsapp` [src/mvt/common/module_loader.py:157-157]() |
| **Installed Package** | `mvt.ext.<package_name>` | `mvt.ext.example_org.ios.custom` [src/mvt/common/module_loader.py:172-178]() |
| **Local File Path** | `mvt.ext.<file_stem>` | `mvt.ext.my_custom_module` [src/mvt/common/module_loader.py:190-194]() |

Sources: `src/mvt/common/module_loader.py:91-134()`

---

# Page: Custom Commands and CLI Plugins

# Custom Commands and CLI Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/development/plugins.md](docs/development/plugins.md)
- [pyproject.toml](pyproject.toml)
- [src/mvt/cli.py](src/mvt/cli.py)
- [src/mvt/common/cli_plugins.py](src/mvt/common/cli_plugins.py)
- [src/mvt/common/cmd_plugins.py](src/mvt/common/cmd_plugins.py)
- [src/mvt/common/logo.py](src/mvt/common/logo.py)
- [src/mvt/common/updates.py](src/mvt/common/updates.py)
- [src/mvt/common/utils.py](src/mvt/common/utils.py)
- [src/mvt/ios/modules/mixed/calls.py](src/mvt/ios/modules/mixed/calls.py)
- [tests/common/test_cli_plugins.py](tests/common/test_cli_plugins.py)
- [tests/common/test_cmd_plugins.py](tests/common/test_cmd_plugins.py)
- [tests/test_cli_entry_points.py](tests/test_cli_entry_points.py)
- [tests/test_cli_startup.py](tests/test_cli_startup.py)
- [tests/test_cli_verbose.py](tests/test_cli_verbose.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This page documents the extensibility framework governing MVT command-line interfaces (`mvt`, `mvt-ios`, and `mvt-android`). It details how third-party packages register custom Click commands via standard Python entry point groups, how analysts can dynamically load local Python scripts or directories using the `--load-command` option and environment variables, and how MVT isolates failures gracefully using `BrokenPluginCommand`.

Sources: `[src/mvt/common/cli_plugins.py:1-199]`, `[src/mvt/cli.py:1-110]`, `[pyproject.toml:47-50]()`

---

## 1. CLI Plugin Entry Point Groups
MVT segregates extensions into three discrete entry point groups corresponding to its primary console scripts. These groups allow installed Python distribution packages to contribute subcommands to specific command-line interfaces without modifying core code.

| Entry Point Group Constant | Target CLI Console Script | Description |
| :--- | :--- | :--- |
| `NEUTRAL_CLI_PLUGIN_GROUP` (`"mvt.cli_plugins"`) | `mvt` (`src/mvt/cli.py`) | Platform-neutral commands registered on the global `mvt` tool. |
| `IOS_CLI_PLUGIN_GROUP` (`"mvt.ios.cli_plugins"`) | `mvt-ios` (`src/mvt/ios/cli.py`) | Forensic workflow commands specific to iOS data analysis. |
| `ANDROID_CLI_PLUGIN_GROUP` (`"mvt.android.cli_plugins"`) | `mvt-android` (`src/mvt/android/cli.py`) | Forensic workflow commands specific to Android data analysis. |

During startup, `main()` queries `importlib.metadata.entry_points()` for the corresponding group and registers discovered commands dynamically.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        MVTCLI["mvt.cli:main()"] --> NeutralGroup["NEUTRAL_CLI_PLUGIN_GROUP: mvt.cli_plugins"]
        IOSCLI["mvt.ios:main()"] --> IOSGroup["IOS_CLI_PLUGIN_GROUP: mvt.ios.cli_plugins"]
        AndroidCLI["mvt.android:main()"] --> AndroidGroup["ANDROID_CLI_PLUGIN_GROUP: mvt.android.cli_plugins"]
        
        NeutralGroup --> RegPlugin["register_cli_plugins()"]
        IOSGroup --> RegPlugin
        AndroidGroup --> RegPlugin
    end
```

Sources: `[src/mvt/common/cli_plugins.py:22-28]`, `[src/mvt/cli.py:98-110]`, `[tests/test_cli_entry_points.py:51-60]()`

---

## 2. File-Based Custom Commands (`--load-command` and Environment Variables)
In addition to installed Python package distributions, MVT permits loading custom Click commands from arbitrary local `.py` files or directories at runtime. This mechanism is governed by the `--load-command` CLI option and corresponding environment variables.

### Environment Variable Mapping
Each console entry point inspects a dedicated environment variable for paths pointing to custom command files or directories:
* `mvt`: `MVT_CUSTOM_COMMANDS` (`src/mvt/common/cli_plugins.py`)
* `mvt-ios`: `MVT_IOS_CUSTOM_COMMANDS` (`src/mvt/common/cli_plugins.py`)
* `mvt-android`: `MVT_ANDROID_CUSTOM_COMMANDS` (`src/mvt/common/cli_plugins.py`)

### Execution Flow for File Loading
When `--load-command` is invoked or an environment variable is present, MVT executes `register_cli_commands_from_path()`, which delegates file loading to `_load_python_file()`.

```mermaid
graph TD
    CLI["Click CLI Group"] --> Opt["--load-command Option / Env Var"]
    Opt --> PathCheck["register_cli_commands_from_path()"]
    PathCheck --> IterFiles["_iter_command_files()"]
    IterFiles --> LoadFile["_load_python_file()"]
    LoadFile --> Spec["importlib.util.spec_from_file_location()"]
    Spec --> Exec["spec.loader.exec_module()"]
    Exec --> Validate["load_cli_command_file()"]
    Validate --> AddCmd["_register_command()"]
```

Sources: `[src/mvt/common/cli_plugins.py:70-118]`, `[src/mvt/common/cli_plugins.py:148-197]`, `[tests/common/test_cli_plugins.py:65-108]()`

---

## 3. Registration and Error Isolation (`BrokenPluginCommand`)
To guarantee that a malformed third-party plugin or syntax error in a custom script does not crash the entire MVT CLI tool suite, command registration implements strict error trapping via `BrokenPluginCommand`.

### Key Functions and Classes
* **`_load_python_file(path: Path) -> ModuleType`**: Dynamically compiles and executes a Python module from disk using a pseudo-module name prefixed with `_mvt_custom_command_` and a SHA-256 digest `[src/mvt/common/cli_plugins.py:65-105]()`.
* **`load_cli_command_file(path: Path) -> click.Command`**: Imports the target module and extracts the attribute named `cli`, asserting it is an instance of `click.Command` `[src/mvt/common/cli_plugins.py:108-118]()`.
* **`BrokenPluginCommand`**: A subclass of `click.Command` acting as a placeholder when an external command fails to load due to syntax errors, missing dependencies, or contract violations (`[src/mvt/common/cli_plugins.py:40-62]()`). Invoking a broken command raises a descriptive `click.ClickException`.

```mermaid
classDiagram
    class Command {
        <<Click>>
        +parse_args()
        +invoke()
    }
    class BrokenPluginCommand {
        +str source
        +BaseException exception
        +__init__(name, source, exception)
        +parse_args(ctx, args)
        +invoke(ctx)
    }
    Command <|-- BrokenPluginCommand : inherits
```

Sources: `[src/mvt/common/cli_plugins.py:36-62]`, `[src/mvt/common/cli_plugins.py:90-118]`, `[tests/common/test_cli_plugins.py:152-180]()`

---

## 4. Plugin Management Command (`mvt plugins`)
MVT includes a built-in command, `plugins` (`src/mvt/common/cmd_plugins.py`), registered directly on the base CLI group before any external plugins are evaluated. This command inspects installed package distributions across all plugin entry point groups, reporting active extensions, their installed versions, and available updates.

Sources: `[src/mvt/cli.py:90-93]`, `[src/mvt/common/updates.py:36-42]`, `[src/mvt/common/updates.py:67-102]()`

---

# Page: Plugin Configuration and Updates

# Plugin Configuration and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/development/plugin_configuration.md](docs/development/plugin_configuration.md)
- [src/mvt/common/plugin_config.py](src/mvt/common/plugin_config.py)
- [src/mvt/plugin.py](src/mvt/plugin.py)
- [tests/common/test_plugin.py](tests/common/test_plugin.py)
- [tests/common/test_plugin_config.py](tests/common/test_plugin_config.py)
- [tests/common/test_plugin_updates.py](tests/common/test_plugin_updates.py)
- [tests/plugin_fixtures.py](tests/plugin_fixtures.py)

</details>



This page documents the stable plugin metadata API (`src/mvt/plugin.py`), the namespaced settings loading and validation system (`src/mvt/common/plugin_config.py`), and the plugin update checking infrastructure (`src/mvt/common/updates.py`), alongside their associated test fixtures and test suites.

---

## 1. Plugin Metadata API (`src/mvt/plugin.py`)

MVT provides a stable import surface for custom plugins (`src/mvt/plugin.py`). While plugins can technically import any module within the internal MVT codebase, modules imported from `mvt.plugin` constitute the officially supported API surface that guarantees stability across minor version releases [src/mvt/plugin.py:6-10]().

The exported symbols cover core forensic base classes, result structures, alert management, error types, settings management, utility timestamp converters, and version identifiers [src/mvt/plugin.py:44-80]():
- **Base Classes**: `MVTModule`, `IOSExtraction`, `SysdiagnoseExtraction`, `AndroidQFModule`, `AndroidBackupModule`, `BugReportModule`, and `Command` [src/mvt/plugin.py:46-52]().
- **Result & Alert Types**: `ModuleAtomicResult`, `ModuleResults`, `ModuleSerializedResult`, `Alert`, and `AlertLevel` [src/mvt/plugin.py:54-58]().
- **Exceptions**: `DatabaseNotFoundError` and `DatabaseCorruptedError` [src/mvt/plugin.py:60-61]().
- **Configuration**: `settings`, `MVTPluginSettings`, `PluginConfigLoadError`, `plugin_config_path`, `plugin_data_folder`, and `plugin_env_prefix` [src/mvt/plugin.py:63-68]().
- **Utilities**: Logger utility `get_plugin_logger` and timestamp conversion helpers (`convert_chrometime_to_datetime`, `convert_mactime_to_datetime`, etc.) [src/mvt/plugin.py:70-77]().

```mermaid
graph TD
    A["PluginModule"] -->|"imports"| B["mvt.plugin"]
    B --> C["MVTModule / IOSExtraction"]
    B --> D["MVTPluginSettings"]
    B --> E["Alert / AlertLevel"]
    B --> F["get_plugin_logger"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Plugin import dependency flow mapping natural plugin extension points to `mvt.plugin` code entities.*

Sources: `src/mvt/plugin.py:1-80](), [tests/common/test_plugin.py:1-34]()`

---

## 2. Plugin Configuration and Validation (`src/mvt/common/plugin_config.py`)

Plugin packages often require storing persistent configuration parameters (such as API keys or synchronization timestamps). MVT provides the `MVTPluginSettings` base class [src/mvt/common/plugin_config.py:153-166]() built on top of Pydantic `BaseSettings` to manage these settings independently of MVT's main configuration file (`config.yaml`).

### Storage Paths and Permissions
Each plugin manages its configuration inside a namespaced YAML file and a dedicated data directory:
- **Configuration File**: Stored under `~/.config/mvt/plugins/<plugin_name>.yaml` (resolved via `plugin_config_path()`) [docs/development/plugin_configuration.md:22-27]().
- **Data Folder**: Stored under `~/.local/share/mvt/plugin-data/<plugin_name>/` (Linux) or equivalent application support paths (resolved via `plugin_data_folder()`) [docs/development/plugin_configuration.md:43-46]().

To secure credentials, folders are created with `0700` permissions and configuration files are written with `0600` permissions via atomic temporary file replacement [docs/development/plugin_configuration.md:31-34]().

### Validation and Resolution Priority
Plugin names must conform to `PLUGIN_NAME_PATTERN` (lowercase letters, numbers, and dashes) [src/mvt/common/plugin_config.py:30-56](). Settings fields are resolved according to the following precedence order (highest to lowest):
1. Constructor arguments passed directly to the settings class instance [docs/development/plugin_configuration.md:142-143]().
2. Environment variables prefixed with `MVT_PLUGIN_<PLUGIN_NAME>_<FIELD_NAME>` [docs/development/plugin_configuration.md:128-134]().
3. The plugin's YAML configuration file [docs/development/plugin_configuration.md:145]().
4. Field default values declared on the settings class [docs/development/plugin_configuration.md:146]().

```mermaid
graph TD
    A["ConstructorArguments"] -->|"Priority 1"| E["ResolvedSettingValue"]
    B["EnvironmentVariables<br/>MVT_PLUGIN_NAME_FIELD"] -->|"Priority 2"| E
    C["YamlConfigFile<br/>plugins/name.yaml"] -->|"Priority 3"| E
    D["FieldDefaults"] -->|"Priority 4"| E

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Resolution order mapping from configuration sources to final runtime values in `MVTPluginSettings`.*

If a YAML configuration file is malformed or contains invalid mappings, `_plugin_yaml_source()` raises a `PluginConfigLoadError` [src/mvt/common/plugin_config.py:131-151]().

Sources: `src/mvt/common/plugin_config.py:1-189](), [docs/development/plugin_configuration.md:1-157](), [tests/common/test_plugin_config.py:1-208]()`

---

## 3. Plugin Update Checks (`src/mvt/common/updates.py`)

MVT includes an update checking mechanism capable of inspecting installed plugin packages across multiple entry-point groups [tests/common/test_plugin_updates.py:93-120]().

### Discovering Installed Plugins
`installed_plugin_distributions()` queries `importlib.metadata` for registered entry points across standard plugin groups:
- Modules entry points (`MODULES_ENTRY_POINT_GROUP`) [tests/common/test_plugin_updates.py:99-100]()
- iOS CLI plugins (`IOS_CLI_PLUGIN_GROUP`) [tests/common/test_plugin_updates.py:101-102]()
- Android CLI plugins (`ANDROID_CLI_PLUGIN_GROUP`) [tests/common/test_plugin_updates.py:103-104]()
- Neutral CLI plugins (`NEUTRAL_CLI_PLUGIN_GROUP`) [tests/common/test_plugin_updates.py:105-106]()

The discovery utility automatically filters out built-in `mvt` distributions and orphan entry points lacking associated distribution metadata [tests/common/test_plugin_updates.py:122-136]().

### Update Verification Logic
The `PluginUpdates` class iterates over discovered distributions, inspecting PyPI indexes or direct VCS URLs (`direct_url.json`) to determine if a newer version or commit is available, respecting `settings.NETWORK_TIMEOUT` [tests/common/test_plugin_updates.py:150-188]().

Sources: `tests/common/test_plugin_updates.py:1-215]()`

---

## 4. Testing Infrastructure and Fixtures (`tests/plugin_fixtures.py`)

Testing plugin initialization, entry point discovery, and configuration file I/O requires isolation from the local user environment. MVT implements robust test harnesses in `tests/plugin_fixtures.py` [tests/plugin_fixtures.py:6-13]().

### Key Test Helpers
- `write_cli_plugin_distribution()`: Dynamically writes a throwaway Python package distribution (including `.dist-info`, `METADATA`, and `entry_points.txt`) into a specified `site_path` folder [tests/plugin_fixtures.py:26-57]().
- `run_isolated_python()`: Spawns a fresh Python interpreter in a subprocess, stripping existing `MVT_` environment variables and isolating `HOME`, `XDG_CONFIG_HOME`, and `XDG_DATA_HOME` to a temporary test directory [tests/plugin_fixtures.py:60-86]().

```mermaid
graph TD
    A["test_the_surface_imports_before_anything_else_of_mvt"] -->|"calls"| B["run_isolated_python"]
    B -->|"sets HOME/XDG_CONFIG_HOME"| C["IsolatedSubprocessInterpreter"]
    C -->|"imports"| D["mvt.plugin"]
    D -->|"validates"| E["MVT_VERSION & settings"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Subprocess isolation data flow during integration tests (`run_isolated_python`).*

Sources: `tests/plugin_fixtures.py:1-87](), [tests/common/test_plugin.py:21-34]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/android/backup.md](docs/android/backup.md)
- [docs/ios/records.md](docs/ios/records.md)
- [src/mvt/android/artifacts/dumpsys_battery_history.py](src/mvt/android/artifacts/dumpsys_battery_history.py)
- [src/mvt/android/artifacts/dumpsys_dbinfo.py](src/mvt/android/artifacts/dumpsys_dbinfo.py)
- [src/mvt/android/artifacts/file_timestamps.py](src/mvt/android/artifacts/file_timestamps.py)
- [src/mvt/android/artifacts/getprop.py](src/mvt/android/artifacts/getprop.py)
- [src/mvt/android/modules/androidqf/base.py](src/mvt/android/modules/androidqf/base.py)
- [src/mvt/android/modules/bugreport/base.py](src/mvt/android/modules/bugreport/base.py)
- [src/mvt/android/modules/bugreport/dumpsys_getprop.py](src/mvt/android/modules/bugreport/dumpsys_getprop.py)
- [src/mvt/android/modules/bugreport/fs_timestamps.py](src/mvt/android/modules/bugreport/fs_timestamps.py)
- [src/mvt/android/parsers/backup.py](src/mvt/android/parsers/backup.py)
- [src/mvt/common/alerts.py](src/mvt/common/alerts.py)
- [src/mvt/common/command.py](src/mvt/common/command.py)
- [src/mvt/common/indicators.py](src/mvt/common/indicators.py)
- [src/mvt/common/module.py](src/mvt/common/module.py)
- [src/mvt/common/module_types.py](src/mvt/common/module_types.py)
- [src/mvt/ios/modules/base.py](src/mvt/ios/modules/base.py)
- [src/mvt/ios/modules/fs/analytics.py](src/mvt/ios/modules/fs/analytics.py)
- [src/mvt/ios/modules/net_base.py](src/mvt/ios/modules/net_base.py)
- [tests/android/test_artifact_dumpsys_battery_history.py](tests/android/test_artifact_dumpsys_battery_history.py)
- [tests/android/test_artifact_dumpsys_dbinfo.py](tests/android/test_artifact_dumpsys_dbinfo.py)
- [tests/android/test_artifact_getprop.py](tests/android/test_artifact_getprop.py)
- [tests/artifacts/generate_stix.py](tests/artifacts/generate_stix.py)
- [tests/common/test_command.py](tests/common/test_command.py)
- [tests/common/test_indicators.py](tests/common/test_indicators.py)
- [tests/test_check_android_bugreport.py](tests/test_check_android_bugreport.py)
- [tests/utils.py](tests/utils.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural jargon, core classes, data structures, and external forensic concepts used across the Mobile Verification Toolkit (MVT) codebase. Each entry includes technical context and code citations to help developers map natural language concepts to concrete code entities in `mvt`, `mvt-ios`, and `mvt-android`.

---

## Core Architectural & Framework Concepts

### MVT (Mobile Verification Toolkit)
The overarching forensic framework and command-line toolset designed to parse artifacts from mobile devices to detect signs of compromise. It splits execution into platform-specific entry points (`mvt-ios`, `mvt-android`) managed via Click command groups [src/mvt/common/command.py:39-92]().

### IOC (Indicator of Compromise)
A forensic artifact (such as a malicious domain, file hash, or URL) indicating potential unauthorized access or malware presence. IOCs are ingested into MVT via STIX2 threat intelligence bundles [src/mvt/common/indicators.py:45-48]().

### STIX2
Structured Threat Information Expression version 2. MVT parses `.stix2` JSON bundles to extract pattern-based indicators [src/mvt/common/indicators.py:56-63](). MVT supports standard STIX pattern selectors (e.g., `domain-name:value`, `file:hashes.'SHA-256'`) [src/mvt/common/indicators.py:122-191]() and custom extensions like `android-property:name` [tests/artifacts/generate_stix.py:73-78]().

### Indicators
The core class responsible for loading, parsing, and caching STIX2 indicator files, and executing artifact matching logic [src/mvt/common/indicators.py:45-55](). It organizes indicators into collections containing domain lists, hashes, emails, file paths, and URLs [src/mvt/common/indicators.py:85-113]().

### IndicatorMatch
A dataclass pairing a matched `Indicator` instance with a descriptive alert message when an artifact successfully triggers an IOC check [src/mvt/common/indicators.py:40-44]().

### AlertStore / AlertLevel
`AlertStore` manages collections of detected security alerts across modules, converting them to JSON formats [src/mvt/common/command.py:91](), while `AlertLevel` defines severity classifications (e.g., info, warning, high) for recorded alerts [src/mvt/common/command.py:19]().

### MVTModule
The base class for all forensic extraction and analysis modules [src/mvt/common/module.py:42-43](). Defines standard lifecycle hooks including `run()`, `check_indicators()`, and result serialization [src/mvt/common/module.py:117-178]().

### slug
A canonical string identifier for an MVT module, automatically generated in snake_case from the module class name (e.g., `Applications` becomes `applications`) or overridden via `slug` [src/mvt/common/module.py:110-116](). Slugs dictate the filenames of output JSON reports (`<slug>.json`) [src/mvt/common/module.py:141-155]().

### Command
The base execution orchestrator class handling directory creation, logging setup (`command.log`), indicator loading, module dependency sorting, and artifact stores (`timeline.csv`, `alerts.json`, `urls.json`, `info.json`) [src/mvt/common/command.py:39-194]().

### module replacement
An extension mechanism where a custom or subclass module declares a `replaces` attribute pointing to another module class [src/mvt/common/module.py:53](). When both are available during a command execution, the target module is dropped and replaced by the overriding module, preserving dependency chains [tests/common/test_command.py:76-78]().

### plugin group
Python setuptools entry point groups used for dynamic discovery and extension loading, such as `mvt.modules` for forensic modules [src/mvt/common/module_loader.py]() and `cli_plugins` for command line expansions.

### unshortening
The process of recursively resolving shortened URLs (using HTTP HEAD/GET requests) to uncover their ultimate redirection targets during indicator matching [src/mvt/common/indicators.py]() [src/mvt/common/url.py]().

### appdir
Platform-specific user data directory management handled via the `appdirs` library to store downloaded default indicators and update states [src/mvt/common/indicators.py:16-23]().

### timeline
A chronological stream of forensic events collected across modules, serialized into `timeline.csv` for analysis [src/mvt/common/command.py:85]().

### mactime conversion
Utility functions converting raw filesystem timestamps (Modified, Accessed, Changed, Created) into standardized ISO format timelines.

```mermaid
title "Core Architecture to Code Mapping"
graph TD
    A["CLI Entry Point"] --> B["Command class\nsrc/mvt/common/command.py:39"]
    B --> C["Indicators class\nsrc/mvt/common/indicators.py:45"]
    B --> D["AlertStore class\nsrc/mvt/common/alerts.py"]
    B --> E["MVTModule base class\nsrc/mvt/common/module.py:42"]
    E -->|Subclass| F["IOSExtraction\nsrc/mvt/ios/modules/base.py:38"]
    E -->|Subclass| G["BugReportModule\nsrc/mvt/android/modules/bugreport/base.py:17"]
    C -->|Produces| H["IndicatorMatch dataclass\nsrc/mvt/common/indicators.py:40"]
```
*Sources: [src/mvt/common/command.py:39-92](), [src/mvt/common/indicators.py:40-55](), [src/mvt/common/module.py:42-43](), [src/mvt/ios/modules/base.py:38-41](), [src/mvt/android/modules/bugreport/base.py:17-19]()*

---

## iOS-Specific Terms

### IOSExtraction
The base class for all iOS filesystem and iTunes backup extraction modules, providing SQLite database recovery (`_recover_sqlite_db_if_needed`), secure read-only querying, and Manifest parsing [src/mvt/ios/modules/base.py:38-64]().

### SysdiagnoseExtraction
The base class for analyzing iOS diagnostic system archives (`sysdiagnose`), providing access to unified logs, crash reports, and system configurations.

### sysdiagnose
A diagnostic collection package generated on iOS containing logs, configuration states, and diagnostics.

### libimobiledevice
A cross-platform native software library suite used by MVT to communicate with iOS devices over USB/Wi-Fi for tasks such as remote acquisition and diagnostics.

### usbmuxd
The USB multiplexer daemon that facilitates multiplexed connections between a host machine and iOS devices over USB.

```mermaid
title "iOS Forensic Processing Pipeline"
graph TD
    I["ios subcommand"] --> J["IOSExtraction\nsrc/mvt/ios/modules/base.py:38"]
    J --> K["TemporarySQLiteConnection\nsrc/mvt/ios/modules/base.py:24"]
    J --> L["_recover_sqlite_db_if_needed\nsrc/mvt/ios/modules/base.py:65"]
    J --> M["_get_backup_files_from_manifest\nsrc/mvt/ios/modules/base.py:146"]
    K --> N["SQLite Database / Plist Artifacts"]
```
*Sources: [src/mvt/ios/modules/base.py:24-146]()*.

---

## Android-Specific Terms & Artifacts

### AndroidQF
Android Quick Forensics (`AndroidQF`), a composite archive format containing gathered Android system files, dumps, logs, and backups.

### AndroidQFModule
Base class for modules parsing artifacts extracted via Android Quick Forensics packages [src/mvt/android/modules/androidqf/base.py]().

### BugReportModule
The base class for all Android Bug Report modules, providing ZIP/directory traversal helpers, pattern matching for file sections, and timestamp extraction [src/mvt/android/modules/bugreport/base.py:17-41]().

### AndroidBackupModule
The base class for modules analyzing Android backup archives (`.ab`).

### ABE (Android Backup Extractor)
An external Java utility (`abe.jar`) frequently used to unpack and decrypt proprietary Android backup archives into standard POSIX tarballs [docs/android/backup.md:46-55]().

### .ab backup
Android Backup file format. MVT includes a built-in parser supporting uncompressed and AES-256 encrypted backups via PBKDF2 key derivation [src/mvt/android/parsers/backup.py:44-200]().

### dumpsys
An Android tool running on the device that dumps system service information. MVT parses individual `dumpsys` sections (e.g., `appops`, `packages`, `dbinfo`) for anomalies [src/mvt/android/artifacts/dumpsys_dbinfo.py]().

### dumpstate
A comprehensive Android diagnostic report containing system service dumps (`dumpsys`), kernel logs, process states, and bugreport metadata [src/mvt/android/modules/bugreport/base.py:89-107]().

### tombstone
An Android native crash log file generated when a native process crashes (segmentation fault, abort, etc.), containing register dumps and stack traces.

### getprop
An Android shell utility used to read system property values (`getprop`). MVT parses system property dumps to detect custom indicators or anomalous configuration changes [src/mvt/android/artifacts/getprop.py]().

```mermaid
title "Android Artifact Parser Architecture"
graph TD
    O["mvt-android check-bugreport"] --> P["BugReportModule\nsrc/mvt/android/modules/bugreport/base.py:17"]
    P --> Q["_get_dumpsys_file\nsrc/mvt/android/modules/bugreport/base.py:89"]
    P --> R["extract_command_section\nsrc/mvt/android/modules/bugreport/base.py:109"]
    P --> S["Artifact Parsers\nsrc/mvt/android/artifacts/"]
    S --> T["getprop.py"]
    S --> U["dumpsys_dbinfo.py"]
    S --> V["file_timestamps.py"]
```
*Sources: [src/mvt/android/modules/bugreport/base.py:17-156](), [src/mvt/android/artifacts/getprop.py](), [src/mvt/android/artifacts/dumpsys_dbinfo.py](), [src/mvt/android/artifacts/file_timestamps.py]()*.