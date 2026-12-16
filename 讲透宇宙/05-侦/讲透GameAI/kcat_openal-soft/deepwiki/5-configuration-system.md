<!-- source: DeepWiki mcp.deepwiki.com · repo kcat/openal-soft · page 5 Configuration System · fetched 2026-11-12 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alc/alconfig.cpp
- alsoftrc.sample
- core/ambdec.cpp
- core/ambdec.h
- core/helpers.cpp
- core/helpers.h
- utils/alsoft-config/main.cpp
- utils/alsoft-config/mainwindow.cpp
- utils/alsoft-config/mainwindow.h
- utils/alsoft-config/mainwindow.ui

</details>



This document provides a high-level overview of OpenAL Soft's configuration system. The system allows users and developers to customize library behavior, including audio quality, spatialization techniques, backend selection, and hardware-specific optimizations.

## Configuration File Format and Locations

OpenAL Soft utilizes a text-based configuration file format (typically `alsoft.conf` or `alsoft.ini`) with an INI-like structure. Options are organized into sections (blocks) containing key-value pairs.

```mermaid
graph TD
    subgraph "Configuration File Structure"
        ConfigFile["Configuration File"] --> Section["Section [name]"]
        Section --> Options["Options (key = value)"]
        Section --> Comments["Comments (#)"]
        
        Section --> GeneralSection["[general]"]
        Section --> BackendSection["[backend-name]"]
        Section --> DecoderSection["[decoder]"]
        Section --> DeviceSection["[device-name]"]
        
        Options --> EnvironmentVars["Environment Variable Expansion ($VAR)"]
    end
```

Sources: [alsoftrc.sample:1-15](), [alc/alconfig.cpp:191-285]()

### File Locations and Precedence

OpenAL Soft searches for configuration files in a specific order, where later sources override earlier ones. This allows for system-wide defaults, user-specific preferences, and application-specific overrides.

| Platform | Location Type | Path / Mechanism |
| :--- | :--- | :--- |
| **Linux/Unix** | System-wide | `/etc/xdg/alsoft.conf` (via `XDG_CONFIG_DIRS`) |
| | User-specific | `$HOME/.config/alsoft.conf` (via `XDG_CONFIG_HOME`) |
| | App-specific | `alsoft.conf` alongside the executable |
| **Windows** | User-specific | `%AppData%\alsoft.ini` |
| | App-specific | `alsoft.ini` alongside the executable |
| **All** | Override | `ALSOFT_CONF` environment variable |

Sources: [alsoftrc.sample:17-26](), [alc/alconfig.cpp:332-486]()

For more details on available options and syntax, see **[Configuration Files and Options](#5.1)**.

## Configuration Loading Process

The library initializes its configuration state during `alc_initconfig` (called during device opening). The system parses text files into an internal representation and handles environment variable substitution.

```mermaid
flowchart TD
    subgraph "Configuration System Core"
        direction TB
        ReadALConfig["ReadALConfig()"] -->|"Calls"| LoadConfigFromFile["LoadConfigFromFile()"]
        LoadConfigFromFile -->|"Populates"| ConfOpts["std::vector&lt;ConfigEntry&gt; ConfOpts"]
        
        subgraph "Access API (alconfig.cpp)"
            ConfigValueStr["ConfigValueStr()"]
            ConfigValueInt["ConfigValueInt()"]
            ConfigValueFloat["ConfigValueFloat()"]
            ConfigValueBool["ConfigValueBool()"]
        end
        
        ConfigValueStr & ConfigValueInt & ConfigValueFloat -->|"Search"| ConfOpts
        Environment["Environment Variables"] -->|"Override"| ReadALConfig
    end
```

Sources: [alc/alconfig.cpp:77-85](), [alc/alconfig.cpp:191-285](), [alc/alconfig.cpp:489-569]()

The loading logic handles:
1. **UTF-8 Validation**: Ensures config files use valid encoding [alc/alconfig.cpp:107-134]().
2. **Variable Expansion**: Replaces `$VAR` or `${VAR}` with environment values [alc/alconfig.cpp:143-189]().
3. **Precedence**: Environment variables like `ALSOFT_DRIVERS` or `ALSOFT_LOGLEVEL` take precedence over file-based settings.

For details on the internal loading logic and precedence, see **[Configuration Loading](#5.2)**.

## Key Configuration Categories

The system categorizes options to manage different aspects of the audio engine:

*   **General**: Global settings like `drivers` (backend priority), `channels` (output layout), and `frequency` [alsoftrc.sample:36-81]().
*   **HRTF**: Head-Related Transfer Function settings for binaural audio, including `hrtf-mode` and `hrtf-paths` [alsoftrc.sample:124-155]().
*   **Ambisonics**: Settings for B-Format decoding, such as `ambi-format` and `.ambdec` file paths [alsoftrc.sample:118-122](), [core/ambdec.cpp:61-72]().
*   **Backends**: Backend-specific blocks (e.g., `[wasapi]`, `[pulse]`) for fine-tuning low-level audio API behavior [alsoftrc.sample:491-645]().

## GUI Configuration Tool

OpenAL Soft provides a Qt-based graphical utility, `alsoft-config`, to simplify the management of these settings. It provides a visual way to reorder backends, manage HRTF datasets, and configure speaker layouts without manually editing text files.

```mermaid
classDiagram
    class MainWindow {
        -Ui::MainWindow* ui
        -loadConfig(QString fname)
        -saveConfig(QString fname)
        -collectHrtfs()
        +saveCurrentConfig()
    }
    class QSettings {
        <<Qt Utility>>
    }
    MainWindow --> QSettings : "Saves/Loads"
    MainWindow ..> ConfigValueStr : "Queries defaults"
```

Sources: [utils/alsoft-config/mainwindow.cpp:168-185](), [utils/alsoft-config/mainwindow.h:13-86]()

The tool handles:
*   **HRTF Discovery**: Automatically scans paths to list available `.mhr` files [utils/alsoft-config/mainwindow.cpp:520-545]().
*   **Backend Priority**: Provides a drag-and-drop interface for the `drivers` list [utils/alsoft-config/mainwindow.ui:470-520]().
*   **Validation**: Uses `QValidator` to ensure user input for period sizes and sample rates is within library limits [utils/alsoft-config/mainwindow.cpp:218-230]().

For a guide on using the utility, see **[GUI Configuration Tool](#5.3)**.

## Resource Search Infrastructure

The configuration system is tightly coupled with `core/helpers.cpp`, which provides the infrastructure for finding data files (like HRTF datasets or Ambisonic decoders) based on configured paths.

*   **`SearchDataFiles`**: A utility function that looks for files with specific extensions across configured search paths [core/helpers.cpp:152-164]().
*   **`GetProcBinary`**: Locates the application executable to support "portable" configuration files placed in the same directory [core/helpers.cpp:83-140]().

Sources: [core/helpers.h:9-25](), [core/helpers.cpp:42-74]()

---

