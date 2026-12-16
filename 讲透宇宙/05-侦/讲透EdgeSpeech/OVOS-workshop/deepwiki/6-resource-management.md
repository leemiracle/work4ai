<!-- source: DeepWiki mcp.deepwiki.com · repo OpenVoiceOS/OVOS-workshop · page 6 Resource Management · fetched 2026-11-25 -->

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/decorators/__init__.py](ovos_workshop/decorators/__init__.py)
- [ovos_workshop/filesystem.py](ovos_workshop/filesystem.py)
- [ovos_workshop/permissions.py](ovos_workshop/permissions.py)
- [ovos_workshop/resource_files.py](ovos_workshop/resource_files.py)
- [ovos_workshop/settings.py](ovos_workshop/settings.py)
- [test/unittests/test_filesystem.py](test/unittests/test_filesystem.py)
- [test/unittests/test_resource_files.py](test/unittests/test_resource_files.py)

</details>



Resource Management in OVOS Workshop provides a comprehensive system for skills to load, manage, and access various types of resource files including dialogs, vocabularies, intents, regex patterns, and configuration data. This system handles language localization, file location strategies, settings management, and secure filesystem access.

For information about intent processing and parsing, see [Intent Processing System](#5). For details about skill lifecycle and loading mechanisms, see [Skill Lifecycle and Loading](#2.2).

## Overview

The resource management system is built around the `SkillResources` class which provides a unified interface for loading different types of resource files. Skills access resources through well-defined APIs that handle language fallbacks, user customizations, and secure file access patterns.

### Core Resource Management Architecture

```mermaid
graph TB
    subgraph "Resource Access Layer"
        SR["SkillResources"]
        FSA["FileSystemAccess"]
        PS["PrivateSettings"]
    end
    
    subgraph "Resource Types"
        DF["DialogFile"]
        VF["VocabularyFile"]
        IF["IntentFile"]
        RF["RegexFile"]
        NVF["NamedValueFile"]
        QF["QmlFile"]
        JF["JsonFile"]
    end
    
    subgraph "Resource Location Strategy"
        UD["User Directory"]
        SD["Skill Directory"]
        WD["Workshop Directory"]
    end
    
    subgraph "Language Support"
        LL["Language Locator"]
        DR["Dialog Renderer"]
        LF["Language Fallback"]
    end
    
    SR --> DF
    SR --> VF
    SR --> IF
    SR --> RF
    SR --> NVF
    SR --> QF
    SR --> JF
    
    DF --> UD
    VF --> UD
    IF --> UD
    RF --> SD
    NVF --> WD
    
    SR --> LL
    SR --> DR
    LL --> LF
    
    FSA --> UD
    PS --> UD
    
    style SR fill:#e1f5fe
    style FSA fill:#f3e5f5
    style LL fill:#fff3e0
```

Sources: [ovos_workshop/resource_files.py:552-621](), [ovos_workshop/filesystem.py:25-71](), [ovos_workshop/settings.py:45-52]()

### Resource File Types and Extensions

| Resource Type | File Extension | Purpose | Example Usage |
|---------------|----------------|---------|---------------|
| dialog | `.dialog` | Text responses for TTS | Speaking responses to users |
| vocabulary | `.voc` | Intent matching keywords | Adapt intent vocabulary |
| intent | `.intent` | Padatious intent patterns | Training data for intents |
| regex | `.rx` | Regular expression patterns | Entity extraction |
| entity | `.entity` | Named entity definitions | Adapt entity keywords |
| named_value | `.value` | Key-value mappings | Configuration data |
| list | `.list` | Lists of items | Enumerated options |
| template | `.template` | Template strings | Dynamic content generation |
| word | `.word` | Single word definitions | Localized keywords |
| qml | `.qml` | GUI definitions | User interface layouts |
| json | `.json` | Structured data | Complex configuration |

Sources: [ovos_workshop/resource_files.py:32-47](), [ovos_workshop/resource_files.py:602-614]()

## Resource Loading System

### SkillResources Class

The `SkillResources` class is the primary interface for all resource management operations. It automatically handles language detection, resource location, and provides type-safe loading methods for different resource types.

```mermaid
graph TD
    subgraph "SkillResources Initialization"
        SRI["SkillResources.__init__"]
        DRT["_define_resource_types"]
        LBD["locate_base_directory"]
        LUD["locate_user_directory"]
        LWD["locate_workshop_directory"]
    end
    
    subgraph "Resource Loading Methods"
        LDF["load_dialog_file"]
        LVF["load_vocabulary_file"]
        LIF["load_intent_file"]
        LRF["load_regex_file"]
        LNVF["load_named_value_file"]
        RD["render_dialog"]
    end
    
    subgraph "Resource Location Hierarchy"
        UDir["User Override Directory"]
        SDir["Skill Base Directory"]
        WDir["Workshop Fallback Directory"]
    end
    
    SRI --> DRT
    DRT --> LBD
    DRT --> LUD
    DRT --> LWD
    
    LDF --> UDir
    LVF --> UDir
    LIF --> UDir
    LRF --> SDir
    LNVF --> SDir
    RD --> WDir
    
    UDir --> SDir
    SDir --> WDir
    
    style SRI fill:#e1f5fe
    style UDir fill:#f3e5f5
    style WDir fill:#fff3e0
```

Sources: [ovos_workshop/resource_files.py:552-621](), [ovos_workshop/resource_files.py:594-620]()

### Resource Type System

Each resource type is defined by a `ResourceType` instance that specifies file extensions, directory locations, and language handling:

```mermaid
graph LR
    subgraph "ResourceType Configuration"
        RT["ResourceType"]
        FE["file_extension"]
        BD["base_directory"]
        UD["user_directory"]
        WD["workshop_directory"]
        LANG["language"]
    end
    
    subgraph "Directory Location Methods"
        LBD["locate_base_directory"]
        LLD["locate_lang_directories"]
        LUD["locate_user_directory"]
        LWD["locate_workshop_directory"]
    end
    
    subgraph "Resource Subdirectories"
        DIALOG["dialog/"]
        VOCAB["vocab/"]
        REGEX["regex/"]
        GUI["gui/"]
        LOCALE["locale/"]
    end
    
    RT --> FE
    RT --> BD
    RT --> UD
    RT --> WD
    RT --> LANG
    
    LBD --> DIALOG
    LBD --> VOCAB
    LBD --> REGEX
    LBD --> GUI
    
    LLD --> LOCALE
    LUD --> UD
    LWD --> WD
    
    style RT fill:#e1f5fe
    style LOCALE fill:#f3e5f5
```

Sources: [ovos_workshop/resource_files.py:143-265](), [ovos_workshop/resource_files.py:245-264]()

### Language Support and Localization

The resource system provides sophisticated language support with automatic fallback mechanisms:

```mermaid
graph TB
    subgraph "Language Resolution Process"
        LR["Language Request"]
        LLD["locate_lang_directories"]
        TD["tag_distance calculation"]
        SF["Score and Filter"]
        FB["Fallback to en-us"]
    end
    
    subgraph "Directory Structure"
        SD["skill_directory/"]
        LD["locale/"]
        LANG1["en-us/"]
        LANG2["en-gb/"]
        LANG3["de-de/"]
        LANG4["fr-fr/"]
    end
    
    subgraph "Resource Files"
        DIALOG["dialog/"]
        VOCAB["vocab/"]
        REGEX["regex/"]
        RF1["file1.dialog"]
        RF2["file2.voc"]
        RF3["file3.rx"]
    end
    
    LR --> LLD
    LLD --> TD
    TD --> SF
    SF --> FB
    
    SD --> LD
    LD --> LANG1
    LD --> LANG2
    LD --> LANG3
    LD --> LANG4
    
    LANG1 --> DIALOG
    LANG1 --> VOCAB
    LANG1 --> REGEX
    
    DIALOG --> RF1
    VOCAB --> RF2
    REGEX --> RF3
    
    style LR fill:#e1f5fe
    style LANG1 fill:#f3e5f5
    style FB fill:#fff3e0
```

Sources: [ovos_workshop/resource_files.py:69-99](), [ovos_workshop/resource_files.py:175-182]()

## Resource File Types

### Dialog Files

Dialog files contain text templates that skills use for TTS responses. They support variable substitution and template rendering:

```mermaid
graph LR
    subgraph "DialogFile Processing"
        DF["DialogFile"]
        LOAD["load()"]
        RENDER["render()"]
        DR["dialog_renderer"]
    end
    
    subgraph "Template Processing"
        RAW["Raw Template"]
        VAR["Variable Substitution"]
        FMT["Format Processing"]
        OUT["Final Output"]
    end
    
    subgraph "MustacheDialogRenderer"
        MDR["MustacheDialogRenderer"]
        RAND["Random Selection"]
        CACHE["Template Cache"]
    end
    
    DF --> LOAD
    DF --> RENDER
    RENDER --> DR
    
    LOAD --> RAW
    RAW --> VAR
    VAR --> FMT
    FMT --> OUT
    
    DR --> MDR
    MDR --> RAND
    MDR --> CACHE
    
    style DF fill:#e1f5fe
    style MDR fill:#f3e5f5
```

Sources: [ovos_workshop/resource_files.py:379-413](), [ovos_workshop/resource_files.py:774-786]()

### Vocabulary and Intent Files

Vocabulary files define keywords for intent matching, while intent files contain training patterns for Padatious:

```mermaid
graph TD
    subgraph "VocabularyFile"
        VF["VocabularyFile"]
        VL["load()"]
        ET["expand_template"]
        PERM["Permutation Generation"]
    end
    
    subgraph "IntentFile"
        IF["IntentFile"]
        IL["load(entities=True)"]
        ENT["Entity Processing"]
        FLAT["flatten_list"]
    end
    
    subgraph "Template Expansion"
        BT["Bracket Templates"]
        OPTS["(option1|option2)"]
        EXP["Expanded Variations"]
    end
    
    VF --> VL
    VL --> ET
    ET --> PERM
    
    IF --> IL
    IL --> ENT
    ENT --> FLAT
    
    ET --> BT
    BT --> OPTS
    OPTS --> EXP
    
    style VF fill:#e1f5fe
    style IF fill:#f3e5f5
    style BT fill:#fff3e0
```

Sources: [ovos_workshop/resource_files.py:415-434](), [ovos_workshop/resource_files.py:437-473]()

## Settings and Configuration

### PrivateSettings Management

Skills can manage persistent settings through the `PrivateSettings` class, which provides JSON-based storage with automatic metadata generation:

```mermaid
graph LR
    subgraph "Settings Architecture"
        PS["PrivateSettings"]
        JSX["JsonStorageXDG"]
        SM["settings2meta"]
        META["settingsmeta"]
    end
    
    subgraph "Setting Types"
        BOOL["Boolean Settings"]
        STR["String Settings"]
        NUM["Number Settings"]
        FIELD["Field Generation"]
    end
    
    subgraph "Storage Location"
        XDG["XDG_DATA_HOME"]
        SKILL["skill_id/"]
        JSON["settings.json"]
    end
    
    PS --> JSX
    PS --> META
    META --> SM
    
    SM --> BOOL
    SM --> STR
    SM --> NUM
    BOOL --> FIELD
    STR --> FIELD
    NUM --> FIELD
    
    PS --> XDG
    XDG --> SKILL
    SKILL --> JSON
    
    style PS fill:#e1f5fe
    style XDG fill:#f3e5f5
    style META fill:#fff3e0
```

Sources: [ovos_workshop/settings.py:4-52](), [ovos_workshop/settings.py:45-52]()

### FileSystemAccess

The `FileSystemAccess` class provides secure, sandboxed filesystem access for skills with automatic directory management:

```mermaid
graph TB
    subgraph "FileSystemAccess"
        FSA["FileSystemAccess"]
        INIT["__init_path"]
        OPEN["open(filename, mode)"]
        EXISTS["exists(filename)"]
    end
    
    subgraph "Path Resolution"
        OLD["~/.mycroft/skill_name"]
        XDG["XDG_DATA_HOME/filesystem/skill_name"]
        MIG["Migration Logic"]
        CREATE["Directory Creation"]
    end
    
    subgraph "File Operations"
        READ["Read Operations"]
        WRITE["Write Operations"]
        CHECK["Existence Checks"]
        SAND["Sandboxed Access"]
    end
    
    FSA --> INIT
    FSA --> OPEN
    FSA --> EXISTS
    
    INIT --> OLD
    INIT --> XDG
    OLD --> MIG
    MIG --> XDG
    XDG --> CREATE
    
    OPEN --> READ
    OPEN --> WRITE
    EXISTS --> CHECK
    READ --> SAND
    WRITE --> SAND
    
    style FSA fill:#e1f5fe
    style XDG fill:#f3e5f5
    style SAND fill:#fff3e0
```

Sources: [ovos_workshop/filesystem.py:25-71](), [ovos_workshop/filesystem.py:34-52]()

## Decorators and Annotations

### Skill Decorators System

The decorator system provides annotations for intent handlers, API methods, and various skill capabilities:

```mermaid
graph TD
    subgraph "Intent Decorators"
        IH["@intent_handler"]
        FH["@fallback_handler"]
        CH["@converse_handler"]
        CQH["@common_query"]
    end
    
    subgraph "Context Decorators"
        AC["@adds_context"]
        RC["@removes_context"]
        EL["@enables_layer"]
        DL["@disables_layer"]
    end
    
    subgraph "OCP Decorators"
        OP["@ocp_play"]
        OPA["@ocp_pause"]
        OR["@ocp_resume"]
        OS["@ocp_search"]
    end
    
    subgraph "Application Decorators"
        SA["@skill_api_method"]
        HA["@homescreen_app"]
        RS["@resting_screen_handler"]
        KI["@killable_intent"]
    end
    
    IH --> AC
    FH --> RC
    CH --> EL
    CQH --> DL
    
    OP --> SA
    OPA --> HA
    OR --> RS
    OS --> KI
    
    style IH fill:#e1f5fe
    style OP fill:#f3e5f5
    style SA fill:#fff3e0
```

Sources: [ovos_workshop/decorators/__init__.py:57-184](), [ovos_workshop/decorators/__init__.py:16-55]()

### Permission Management

The permission system allows for skill access control through blacklisting, whitelisting, and mode-based restrictions:

```mermaid
graph LR
    subgraph "Permission Modes"
        CM["ConverseMode"]
        FM["FallbackMode"] 
        CAM["ConverseActivationMode"]
    end
    
    subgraph "Access Control"
        BL["blacklist_skill"]
        WL["whitelist_skill"]
        CFG["mycroft.conf"]
    end
    
    subgraph "Mode Values"
        AA["ACCEPT_ALL"]
        WLM["WHITELIST"]
        BLM["BLACKLIST"]
        PRI["PRIORITY"]
    end
    
    CM --> AA
    FM --> WLM
    CAM --> BLM
    CAM --> PRI
    
    BL --> CFG
    WL --> CFG
    
    AA --> BL
    WLM --> WL
    BLM --> BL
    
    style CM fill:#e1f5fe
    style CFG fill:#f3e5f5
    style AA fill:#fff3e0
```

Sources: [ovos_workshop/permissions.py:6-75](), [ovos_workshop/permissions.py:38-74]()

---

