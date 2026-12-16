<!-- source: DeepWiki mcp.deepwiki.com · repo M-HT/SR · page 7 Configuration System · fetched 2026-11-16 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SR-games/README.md](SR-games/README.md)
- [SRW-games/README.md](SRW-games/README.md)
- [games/Albion/SR-Main/Game_config.c](games/Albion/SR-Main/Game_config.c)
- [games/Albion/SR-Main/Game_vars.h](games/Albion/SR-Main/Game_vars.h)
- [games/Albion/release/linux/Albion.cfg](games/Albion/release/linux/Albion.cfg)
- [games/Albion/release/windows/Albion.cfg](games/Albion/release/windows/Albion.cfg)
- [games/README.md](games/README.md)
- [games/Warcraft/SR-War/Game_config.c](games/Warcraft/SR-War/Game_config.c)
- [games/Warcraft/SR-War/Game_vars.h](games/Warcraft/SR-War/Game_vars.h)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Game_config.c](games/X-Com - Terror from the Deep/SR-Xcom2/Game_config.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Game_vars.h](games/X-Com - Terror from the Deep/SR-Xcom2/Game_vars.h)
- [games/X-Com - Ufo Defense/SR-Xcom1/Game_config.c](games/X-Com - Ufo Defense/SR-Xcom1/Game_config.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Game_vars.h](games/X-Com - Ufo Defense/SR-Xcom1/Game_vars.h)
- [llasm/README.md](llasm/README.md)
- [midi-plugins/README.md](midi-plugins/README.md)
- [pycfg/README.md](pycfg/README.md)
- [pycfg/pycfg.py](pycfg/pycfg.py)
- [scaler-plugins/README.md](scaler-plugins/README.md)

</details>



The configuration system provides a unified mechanism for users to customize the behavior of recompiled games. Each game uses a plain-text `.cfg` file to manage settings for display, audio, input, and game-specific enhancements. The system is designed to be human-readable while also supporting programmatic access via the `pycfg` utility.

### System Overview

At startup, the game runtime invokes `Game_ReadConfig` to parse the configuration file [games/Albion/SR-Main/Game_config.c:52-53](). This function iterates through the file, identifies key-value pairs separated by `=`, and updates the global runtime variables defined in `Game_vars.h` [games/Albion/SR-Main/Game_vars.h:51-135]().

The configuration system bridges the gap between the recompiled original game logic and the modern host environment provided by SDL2 and the various MIDI and scaler plugins.

#### Logic Flow: Configuration Loading
```mermaid
graph TD
    subgraph "Filesystem"
        CFG["Game.cfg File"]
    end

    subgraph "Game Runtime (C/C++)"
        RC["Game_ReadConfig()"]
        VAR["Global Variables (Game_vars.h)"]
        
        subgraph "Subsystem Parsers"
            P_DISP["Config_Display()"]
            P_AUD["Config_Audio()"]
            P_INP["Config_Input()"]
        end
    end

    CFG -->|Read Line| RC
    RC -->|Tokenize| P_DISP
    RC -->|Tokenize| P_AUD
    RC -->|Tokenize| P_INP
    
    P_DISP -->|Update| VAR
    P_AUD -->|Update| VAR
    P_INP -->|Update| VAR
```
**Sources:** [games/Albion/SR-Main/Game_config.c:52-108](), [games/Albion/SR-Main/Game_vars.h:51-135]()

---

### Configuration File Format

The `.cfg` files use a simple `Key=Value` format with support for `#` comments [games/Albion/release/windows/Albion.cfg:1-6](). Settings are generally grouped into logical categories:

*   **Display:** Controls resolution (`Display_ScaledWidth`), fullscreen mode, and scaling algorithms (hqx, xBRZ) [games/Albion/release/windows/Albion.cfg:50-60]().
*   **Audio:** Configures sample rates, buffer sizes, and the MIDI subsystem (e.g., `adlmidi`, `wildmidi`, `nativewindows`) [games/Albion/release/windows/Albion.cfg:22-32]().
*   **Input:** Manages game controller support and key remapping (e.g., `Keys_WSAD`) [games/Albion/release/windows/Albion.cfg:95-106]().
*   **Game-Specific:** Unique settings such as `Intro=on/off` or Albion's `Display_Enhanced_3D_Rendering` [games/Albion/release/windows/Albion.cfg:4-6, 53-55]().

For a full list of keys and valid values, see **[Configuration File Format](#7.1)**.

**Sources:** [games/Albion/release/windows/Albion.cfg:1-111](), [games/Albion/SR-Main/Game_config.c:109-210]()

---

### pycfg: GTK Configuration Utility

`pycfg` is a Python-based graphical utility (supporting both Python 2 and 3) that provides a user-friendly interface for editing configuration files without manual text editing [pycfg/pycfg.py:1-2](). It uses GTK+ (via `pygtk` or `gi.repository`) to render a tabbed interface [pycfg/pycfg.py:31-62]().

The utility is built around the `ConfigEntry` class, which defines data types for every setting, including `ListOfValues` (e.g., `on/off`) and `IntegerRange` [pycfg/pycfg.py:64-84](). This ensures that users can only select valid options supported by the game runtime.

#### Logic Flow: pycfg Architecture
```mermaid
graph TD
    subgraph "GUI Layer (GTK)"
        GUI["ConfigGUI (Notebook Tabs)"]
    end

    subgraph "Data Management"
        CF["ConfigFile Class"]
        CE["ConfigEntry Class"]
    end

    subgraph "I/O Layer"
        READ["ReadConfigFile()"]
        WRITE["WriteConfigFile()"]
    end

    GUI <-->|Get/Set Value| CE
    CF *-- CE
    READ -->|Parse| CF
    CF -->|Serialize| WRITE
```
**Sources:** [pycfg/pycfg.py:64-84, 147-151, 600-610]()

For details on the utility's implementation and platform requirements, see **[pycfg: GTK Configuration Utility](#7.2)**.

**Sources:** [pycfg/pycfg.py:1-191](), [README.md:46-47]()

---

