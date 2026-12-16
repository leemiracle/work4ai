<!-- source: DeepWiki mcp.deepwiki.com · repo OpenVoiceOS/OVOS-workshop · page 2 Core Skill Framework · fetched 2026-11-25 -->

# Core Skill Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/__init__.py](ovos_workshop/__init__.py)
- [ovos_workshop/app.py](ovos_workshop/app.py)
- [ovos_workshop/skills/__init__.py](ovos_workshop/skills/__init__.py)
- [ovos_workshop/skills/idle_display_skill.py](ovos_workshop/skills/idle_display_skill.py)
- [ovos_workshop/skills/ovos.py](ovos_workshop/skills/ovos.py)
- [requirements/requirements.txt](requirements/requirements.txt)

</details>



## Purpose and Scope

The Core Skill Framework provides the foundational architecture for building skills and applications in the OpenVoiceOS ecosystem. This framework centers around the `OVOSSkill` base class and its supporting systems for skill lifecycle management, resource loading, intent handling, and message bus communication.

This document covers the fundamental `OVOSSkill` base class, the skill initialization and lifecycle management systems, resource loading mechanisms, and the `OVOSAbstractApplication` framework for standalone applications. For information about specialized skill types that extend this framework, see [Specialized Skill Types](#3). For details about intent processing systems, see [Intent Processing System](#5).

## Core Framework Architecture

The skill framework is built around a hierarchical class structure with `OVOSSkill` as the base class that provides core functionality for all skill types.

### Framework Component Overview

```mermaid
graph TB
    subgraph "Core Framework Classes"
        OVOSSkill["OVOSSkill Base Class"]
        OVOSAbstractApplication["OVOSAbstractApplication"]
    end
    
    subgraph "Core Systems"
        IntentService["IntentServiceInterface"]
        EventScheduler["EventSchedulerInterface"]
        SkillResources["SkillResources"]
        FileSystemAccess["FileSystemAccess"]
        PrivateSettings["PrivateSettings & JsonStorage"]
    end
    
    subgraph "Message Bus Integration"
        MessageBusClient["MessageBusClient"]
        EventContainer["EventContainer"]
        GUIInterface["GUIInterface"]
        EnclosureAPI["EnclosureAPI"]
    end
    
    subgraph "Resource Management"
        DialogFiles["Dialog Files"]
        VocabFiles["Vocabulary Files"]
        RegexFiles["Regex Files"]
        IntentFiles["Intent Files"]
    end
    
    OVOSSkill --> IntentService
    OVOSSkill --> EventScheduler
    OVOSSkill --> SkillResources
    OVOSSkill --> FileSystemAccess
    OVOSSkill --> PrivateSettings
    OVOSSkill --> MessageBusClient
    OVOSSkill --> EventContainer
    OVOSSkill --> GUIInterface
    OVOSSkill --> EnclosureAPI
    
    OVOSAbstractApplication --> OVOSSkill
    
    SkillResources --> DialogFiles
    SkillResources --> VocabFiles
    SkillResources --> RegexFiles
    SkillResources --> IntentFiles
```

**Sources:** [ovos_workshop/skills/ovos.py:70-169](), [ovos_workshop/app.py:12-93]()

## OVOSSkill Base Class Structure

The `OVOSSkill` class serves as the foundation for all skills in the OVOS ecosystem, providing essential functionality for initialization, resource management, and message bus communication.

### Key OVOSSkill Components and Methods

```mermaid
graph TB
    subgraph "OVOSSkill Core Properties"
        skill_id["skill_id"]
        root_dir["root_dir"]
        res_dir["res_dir"]
        settings["settings: JsonStorage"]
        bus["bus: MessageBusClient"]
        gui["gui: GUIInterface"]
    end
    
    subgraph "Lifecycle Methods"
        __init__["__init__()"]
        initialize["initialize()"]
        shutdown["shutdown()"]
        _startup["_startup()"]
    end
    
    subgraph "Resource Loading"
        load_lang["load_lang()"]
        load_data_files["load_data_files()"]
        load_dialog_files["load_dialog_files()"]
        load_vocab_files["load_vocab_files()"]
        load_regex_files["load_regex_files()"]
    end
    
    subgraph "Intent & Event Handling"
        converse["converse()"]
        register_converse_intent["register_converse_intent()"]
        stop["stop()"]
        handle_activate["handle_activate()"]
        handle_deactivate["handle_deactivate()"]
    end
    
    subgraph "Language & Localization"
        lang["lang property"]
        core_lang["core_lang property"]
        native_langs["native_langs property"]
        resources["resources property"]
    end
    
    __init__ --> _startup
    _startup --> load_data_files
    _startup --> initialize
    load_data_files --> load_dialog_files
    load_data_files --> load_vocab_files
    load_data_files --> load_regex_files
    
    lang --> load_lang
    load_lang --> resources
```

**Sources:** [ovos_workshop/skills/ovos.py:86-169](), [ovos_workshop/skills/ovos.py:171-290](), [ovos_workshop/skills/ovos.py:574-621]()

### Essential OVOSSkill Properties

| Property | Type | Description |
|----------|------|-------------|
| `skill_id` | `str` | Unique identifier for the skill instance |
| `root_dir` | `str` | Directory containing the skill's source code |
| `res_dir` | `str` | Directory containing skill resources |
| `settings` | `JsonStorage` | Persistent skill-specific configuration |
| `bus` | `MessageBusClient` | Message bus connection for communication |
| `gui` | `GUIInterface` | Interface for GUI interactions |
| `lang` | `str` | Current language (BCP-47 format) |
| `native_langs` | `List[str]` | Languages supported by this skill |

**Sources:** [ovos_workshop/skills/ovos.py:86-169](), [ovos_workshop/skills/ovos.py:356-613]()

## Skill Lifecycle Management

The skill lifecycle consists of several phases from initialization to shutdown, with specific hooks for skill developers to implement custom behavior.

### Skill Initialization Flow

```mermaid
flowchart TD
    Start["Skill Instantiation"] --> CheckInit["Check if skill_id and bus provided"]
    CheckInit -->|Yes| CallStartup["Call _startup()"]
    CheckInit -->|No| DelayedInit["Delayed initialization"]
    
    CallStartup --> SetSkillId["Set skill_id and initialize logging"]
    SetSkillId --> InitSettings["_init_settings()"]
    InitSettings --> BindBus["bind(bus)"]
    BindBus --> InitGUI["_init_skill_gui()"]
    InitGUI --> LoadData["load_data_files()"]
    LoadData --> RegisterDecorated["_register_decorated()"]
    RegisterDecorated --> RegisterApp["_register_app_launcher()"]
    RegisterApp --> UserInit["Call initialize()"]
    UserInit --> FirstRun["_check_for_first_run()"]
    FirstRun --> SetReady["Set _init_event and status.ready"]
    
    DelayedInit --> WaitForLoader["Wait for SkillLoader to call _startup()"]
    WaitForLoader --> CallStartup
    
    subgraph "Error Handling"
        SetReady --> ErrorCheck{Exception?}
        ErrorCheck -->|Yes| SetError["status.set_error()"]
        ErrorCheck -->|No| Ready["Skill Ready"]
        SetError --> DefaultShutdown["default_shutdown()"]
    end
```

**Sources:** [ovos_workshop/skills/ovos.py:767-825](), [ovos_workshop/skills/ovos.py:863-890]()

### Skill Developer Lifecycle Hooks

| Method | Purpose | When Called |
|--------|---------|-------------|
| `initialize()` | Custom skill setup logic | After framework initialization |
| `get_intro_message()` | First-run welcome message | On first skill execution |
| `handle_activate()` | Skill becomes active | When skill enters active state |
| `handle_deactivate()` | Skill becomes inactive | When skill leaves active state |
| `converse()` | Handle utterances while active | For each utterance when active |
| `stop()` | Handle stop commands | When user says "stop" |
| `shutdown()` | Cleanup resources | During skill termination |

**Sources:** [ovos_workshop/skills/ovos.py:172-290]()

## Resource Management System

The framework provides comprehensive resource loading and management capabilities for multi-language support and skill assets.

### Resource Loading Architecture

```mermaid
graph TB
    subgraph "SkillResources System"
        SkillResources["SkillResources"]
        ResourceFile["ResourceFile"]
        CoreResources["CoreResources"]
    end
    
    subgraph "Resource Types"
        DialogType["DialogFiles (.dialog)"]
        VocabType["VocabularyFiles (.voc)"]
        RegexType["RegexFiles (.rx)"]
        IntentType["IntentFiles (.intent)"]
        JsonType["JsonFiles (.json)"]
    end
    
    subgraph "Loading Methods"
        load_lang["load_lang(root_dir, lang)"]
        load_dialog_files["load_dialog_files()"]
        load_vocab_files["load_vocab_files()"]
        load_regex_files["load_regex_files()"]
        find_resource["find_resource()"]
    end
    
    subgraph "Language Support"
        native_langs["native_langs property"]
        core_lang["core_lang property"]
        secondary_langs["secondary_langs property"]
        lang_resources["_lang_resources cache"]
    end
    
    load_lang --> SkillResources
    SkillResources --> DialogType
    SkillResources --> VocabType
    SkillResources --> RegexType
    SkillResources --> IntentType
    SkillResources --> JsonType
    
    load_dialog_files --> load_lang
    load_vocab_files --> load_lang
    load_regex_files --> load_lang
    
    native_langs --> load_lang
    core_lang --> native_langs
    secondary_langs --> native_langs
    load_lang --> lang_resources
```

**Sources:** [ovos_workshop/skills/ovos.py:623-693](), [ovos_workshop/skills/ovos.py:574-613]()

### Resource File Organization

The framework expects resources to be organized in a specific directory structure:

```
skill_directory/
├── locale/
│   ├── en-us/
│   │   ├── dialog/
│   │   ├── vocab/
│   │   ├── regex/
│   │   └── intents/
│   └── es-es/
│       ├── dialog/
│       ├── vocab/
│       ├── regex/
│       └── intents/
└── gui/
    └── (GUI resources)
```

**Sources:** [ovos_workshop/skills/ovos.py:695-726]()

## Message Bus Integration

Skills integrate with the OVOS message bus system through multiple interfaces and event handling mechanisms.

### Message Bus Communication Flow

```mermaid
sequenceDiagram
    participant Skill as "OVOSSkill"
    participant EventContainer as "EventContainer"
    participant MessageBus as "MessageBusClient"
    participant IntentService as "IntentServiceInterface"
    participant EventScheduler as "EventSchedulerInterface"
    
    Skill->>EventContainer: add_event(event_type, handler)
    EventContainer->>MessageBus: on(event_type, wrapped_handler)
    
    MessageBus->>EventContainer: emit(message)
    EventContainer->>Skill: handler(message)
    
    Skill->>IntentService: register_intent(intent_parser)
    IntentService->>MessageBus: emit(register_intent_message)
    
    Skill->>EventScheduler: schedule_repeating_event(handler, interval)
    EventScheduler->>MessageBus: emit(scheduled_event)
```

**Sources:** [ovos_workshop/skills/ovos.py:139-151](), [ovos_workshop/skills/ovos.py:26-32]()

## Applications Framework

The `OVOSAbstractApplication` class extends `OVOSSkill` to support standalone applications that can run independently of the intent service.

### OVOSAbstractApplication Architecture

```mermaid
graph TB
    subgraph "Application Lifecycle"
        AppInit["OVOSAbstractApplication.__init__()"]
        BusCheck{"Bus provided?"}
        CreateBus["get_mycroft_bus()"]
        SuperInit["super().__init__()"]
        SetDedicated["_dedicated_bus = True/False"]
    end
    
    subgraph "Application Features"
        SettingsPath["settings_path in 'apps' directory"]
        ClearIntents["clear_intents() method"]
        DefaultShutdown["default_shutdown() with bus cleanup"]
        LanguageDir["get_language_dir() method"]
    end
    
    subgraph "Difference from OVOSSkill"
        OVOSSkill["OVOSSkill settings in 'skills/'"]
        Application["Application settings in 'apps/'"]
        SkillBus["Shared bus connection"]
        AppBus["Dedicated bus connection option"]
    end
    
    AppInit --> BusCheck
    BusCheck -->|No| CreateBus
    BusCheck -->|Yes| SetDedicated
    CreateBus --> SetDedicated
    SetDedicated --> SuperInit
    
    SuperInit --> SettingsPath
    SuperInit --> ClearIntents
    SuperInit --> DefaultShutdown
    SuperInit --> LanguageDir
```

**Sources:** [ovos_workshop/app.py:12-93]()

### Key Application Framework Differences

| Aspect | OVOSSkill | OVOSAbstractApplication |
|--------|-----------|-------------------------|
| Settings Path | `~/.config/skills/{skill_id}/` | `~/.config/apps/{skill_id}/` |
| Bus Connection | Shared with skill service | Can create dedicated connection |
| Intent Service | Required dependency | Optional, can run standalone |
| Shutdown Behavior | Basic cleanup | Includes bus connection cleanup |

**Sources:** [ovos_workshop/app.py:36-50]()

---

