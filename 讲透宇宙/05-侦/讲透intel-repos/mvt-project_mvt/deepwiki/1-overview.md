<!-- source: DeepWiki mcp.deepwiki.com · repo mvt-project/mvt · page 1 Overview · fetched 2026-11-19 -->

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

