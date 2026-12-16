<!-- source: DeepWiki mcp.deepwiki.com · repo renpy/renpy · page 6 Data Management · fetched 2026-11-12 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launcher/game/distribute_gui.rpy](launcher/game/distribute_gui.rpy)
- [launcher/game/installer.py](launcher/game/installer.py)
- [launcher/game/wavedash.rpy](launcher/game/wavedash.rpy)
- [pyproject.toml](pyproject.toml)
- [renpy/common/00updater.rpy](renpy/common/00updater.rpy)
- [renpy/loadsave.py](renpy/loadsave.py)
- [renpy/persistent.py](renpy/persistent.py)
- [renpy/savelocation.py](renpy/savelocation.py)
- [renpy/savetoken.py](renpy/savetoken.py)

</details>



This page serves as the parent section covering Ren'Py's data management subsystems: save and load orchestration, asset loading from archives and remote sources, internationalization and translation processing, and persistent data storage across sessions. 

For detailed technical references, refer to the respective child pages:
- [Save and Load System](#6.1)
- [Asset Loading and Archives](#6.2)
- [Translation System](#6.3)
- [Persistent Data and Revertable Objects](#6.4)

## Architecture Overview

The data management architecture coordinates game state persistence, resource loading, localization lookup, and session-persistent flags. The primary modules handle file serialization (`renpy/loadsave.py`), archive extraction and scanning (`renpy/loader.py`), persistent state management (`renpy/persistent.py`), and storage backend routing (`renpy/savelocation.py`).

### Data Management Subsystem Routing

```mermaid
graph TB
    subgraph DataManagementCodeSpace["Code Entity Space"]
        LS["renpy.loadsave<br/>save(), load(), SaveRecord"]
        SL["renpy.savelocation<br/>FileLocation, MultiLocation"]
        LD["renpy.loader<br/>load(), loadable(), ArchiveHandlers"]
        PS["renpy.persistent<br/>Persistent, find_changes()"]
        TK["renpy.savetoken<br/>sign_data(), verify_data()"]
    end

    subgraph SystemSpace["Natural Language Space"]
        SaveSys["Save & Load Pipeline"]
        StoreLoc["Storage Backends"]
        AssetMgr["Asset Loader & RPA Archives"]
        PersState["Persistent State & Preferences"]
        SecTok["Cryptographic Signatures"]
    end

    SaveSys --> LS
    StoreLoc --> SL
    AssetMgr --> LD
    PersState --> PS
    SecTok --> TK

    LS --> SL
    LS --> TK
    PS --> SL
```

Sources: [renpy/loadsave.py:1-199](), [renpy/savelocation.py:106-234](), [renpy/persistent.py:38-226](), [renpy/savetoken.py:81-122]()

---

## 6.1 Save and Load System

The save and load system serializes game execution states, variable stores, and rollback logs into compressed archive slots, validated via cryptographic tokens.

For complete details on save records, slot scanning, and file location handlers, see [Save and Load System](#6.1).

```mermaid
graph TB
    subgraph SaveLoadCodeSpace["Code Entity Space"]
        SaveFn["renpy.loadsave.save()"]
        RecCls["renpy.loadsave.SaveRecord"]
        LocCls["renpy.savelocation.FileLocation"]
        TokMod["renpy.savetoken.sign_data()"]
    end

    SaveFn --> RecCls
    RecCls --> TokMod
    RecCls --> LocCls
```

Sources: [renpy/loadsave.py:73-199](), [renpy/savelocation.py:106-222](), [renpy/savetoken.py:81-96]()

---

## 6.2 Asset Loading and Archives

The asset loading pipeline provides uniform file access across loose disk files, RPA archives, Android APK assets, and web progressive downloads.

For complete details on archive handlers, file open callbacks, and web remote asset resolution, see [Asset Loading and Archives](#6.2).

```mermaid
graph TB
    subgraph AssetCodeSpace["Code Entity Space"]
        LoadFn["renpy.loader.load()"]
        LoadableFn["renpy.loader.loadable()"]
        Handlers["renpy.loader.ArchiveHandlers"]
    end

    LoadFn --> Handlers
    LoadableFn --> Handlers
```

Sources: [renpy/loader.py:107-228]()

---

## 6.3 Translation System

The translation subsystem manages string translation mapping, script translation blocks, and language switching mechanics during runtime.

For complete details on script translation parsing, `ScriptTranslator`, `StringTranslator`, and export generation, see [Translation System](#6.3).

Sources: [renpy/persistent.py:54-56]()

---

## 6.4 Persistent Data and Revertable Objects

Persistent data management handles variables and configuration states that persist across different game launches, utilizing specialized revertable collections integrated with the rollback and save engines.

For complete details on the `Persistent` class, `MultiPersistent`, and revertable collection wrappers (`RevertableList`, `RevertableDict`, `RevertableSet`), see [Persistent Data and Revertable Objects](#6.4).

```mermaid
graph TB
    subgraph PersistentCodeSpace["Code Entity Space"]
        PersCls["renpy.persistent.Persistent"]
        FindChg["renpy.persistent.find_changes()"]
        SafeDp["renpy.persistent.safe_deepcopy()"]
    end

    PersCls --> FindChg
    FindChg --> SafeDp
```

Sources: [renpy/persistent.py:38-216]()

---

