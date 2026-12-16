<!-- source: DeepWiki mcp.deepwiki.com · repo OpenVoiceOS/OVOS-workshop · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [downstream_report.txt](downstream_report.txt)
- [ovos_workshop/__init__.py](ovos_workshop/__init__.py)
- [ovos_workshop/skills/__init__.py](ovos_workshop/skills/__init__.py)
- [ovos_workshop/skills/idle_display_skill.py](ovos_workshop/skills/idle_display_skill.py)
- [setup.py](setup.py)

</details>



The `ovos-workshop` framework is the foundational Python package for building skills and applications within the OpenVoiceOS ecosystem. It provides base classes, specialized skill types, intent processing systems, media frameworks, and resource management utilities that enable developers to create voice-enabled applications that integrate seamlessly with the OVOS platform.

This document covers the core architecture and components of `ovos-workshop`. For detailed information about specific skill types, see [Specialized Skill Types](#3). For intent processing implementation details, see [Intent Processing System](#5). For media and playback functionality, see [Media and Playback Framework](#4).

## Framework Architecture

The `ovos-workshop` framework is structured around a hierarchical skill system where all functionality extends from the base `OVOSSkill` class. The framework provides specialized skill types for different use cases, a comprehensive intent processing system, and integration with the OVOS message bus for inter-component communication.

```mermaid
graph TB
    subgraph "Core Framework"
        OVOSSkill["OVOSSkill"]
        OVOSAbstractApplication["OVOSAbstractApplication"]
        SkillLoader["SkillLoader"]
        SkillContainer["SkillContainer"]
    end
    
    subgraph "Specialized Skills"
        FallbackSkill["FallbackSkill"]
        CommonQuerySkill["CommonQuerySkill"]
        OVOSCommonPlaybackSkill["OVOSCommonPlaybackSkill"]
        OVOSGameSkill["OVOSGameSkill"]
        IdleDisplaySkill["IdleDisplaySkill"]
        UniversalSkill["UniversalSkill"]
    end
    
    subgraph "Intent Processing"
        IntentServiceInterface["IntentServiceInterface"]
        IntentBuilder["IntentBuilder"]
        BaseIntentEngine["BaseIntentEngine"]
    end
    
    subgraph "Resource Management"
        SkillResources["SkillResources"]
        SkillSettings["SkillSettings"]
        FileSystemAccess["FileSystemAccess"]
    end
    
    subgraph "Media Framework"
        MediaEntry["MediaEntry"]
        Playlist["Playlist"]
        OCPPipeline["OCP Pipeline"]
    end
    
    OVOSSkill --> FallbackSkill
    OVOSSkill --> CommonQuerySkill
    OVOSSkill --> OVOSCommonPlaybackSkill
    OVOSSkill --> OVOSGameSkill
    OVOSSkill --> IdleDisplaySkill
    OVOSSkill --> UniversalSkill
    OVOSSkill --> OVOSAbstractApplication
    
    SkillLoader --> SkillContainer
    SkillContainer --> OVOSSkill
    
    OVOSSkill --> IntentServiceInterface
    OVOSSkill --> SkillResources
    OVOSSkill --> SkillSettings
    
    OVOSCommonPlaybackSkill --> MediaEntry
    OVOSCommonPlaybackSkill --> Playlist
    OVOSGameSkill --> OCPPipeline
```

Sources: [ovos_workshop/skills/__init__.py:1-7](), [setup.py:61-63]()

## Package Structure and Code Organization

The `ovos-workshop` package is organized into several key modules that provide distinct functionality areas. The main package structure reflects the separation of concerns between core skill functionality, specialized skill types, and supporting utilities.

```mermaid
graph LR
    subgraph "ovos_workshop Package"
        skills["skills/"]
        decorators["decorators/"]
        version["version.py"]
        skill_launcher["skill_launcher.py"]
    end
    
    subgraph "skills Module"
        ovos_skill["ovos.py - OVOSSkill"]
        fallback["fallback.py - FallbackSkill"]
        common_query["common_query_skill.py - CommonQuerySkill"]
        common_play["common_play.py - OVOSCommonPlaybackSkill"]
        idle_display["idle_display_skill.py - IdleDisplaySkill"]
        game_skill["game.py - OVOSGameSkill"]
        universal["universal.py - UniversalSkill"]
        app["app.py - OVOSAbstractApplication"]
    end
    
    subgraph "decorators Module"
        ocp_decorators["ocp.py - OCP Decorators"]
        layers["layers.py - IntentLayers"]
        api_decorators["api.py - API Decorators"]
    end
    
    skills --> ovos_skill
    skills --> fallback
    skills --> common_query
    skills --> common_play
    skills --> idle_display
    skills --> game_skill
    skills --> universal
    skills --> app
    
    decorators --> ocp_decorators
    decorators --> layers
    decorators --> api_decorators
```

The package is distributed with a console script entry point `ovos-skill-launcher` that provides a standardized way to launch skills as standalone applications.

Sources: [setup.py:61-63](), [setup.py:77-81](), [ovos_workshop/skills/__init__.py:1-7]()

## Ecosystem Dependencies and Distribution

The `ovos-workshop` framework serves as a foundational dependency for the broader OpenVoiceOS ecosystem. It provides the base functionality that skills, plugins, and core services depend on for consistent behavior and integration.

| Component Type | Examples | Dependency Relationship |
|----------------|----------|------------------------|
| Core Services | `ovos-core`, `ovos-adapt-parser`, `ovos-padatious` | Depend on `ovos-workshop` |
| Pipeline Plugins | `ovos-common-query-pipeline-plugin`, `ovos-ocp-pipeline-plugin` | Require `ovos-workshop>=0.1.7` |
| Skills | Weather, Wikipedia, News, Media skills | Require various `ovos-workshop` versions |
| Applications | Skill launchers, diagnostics tools | Use `ovos-workshop` base classes |

```mermaid
graph TB
    subgraph "Foundation Layer"
        ovos_workshop["ovos-workshop"]
    end
    
    subgraph "Core Services Layer"
        ovos_core["ovos-core"]
        ovos_adapt["ovos-adapt-parser"]
        ovos_padatious["ovos-padatious"]
        common_query_plugin["ovos-common-query-pipeline-plugin"]
        ocp_plugin["ovos-ocp-pipeline-plugin"]
    end
    
    subgraph "Skills Layer"
        weather_skill["ovos-skill-weather"]
        wikipedia_skill["ovos-skill-wikipedia"]
        media_skills["Media Skills"]
        info_skills["Information Skills"]
        system_skills["System Skills"]
    end
    
    subgraph "Applications Layer"
        phal_plugins["PHAL Plugins"]
        custom_apps["Custom Applications"]
    end
    
    ovos_workshop --> ovos_core
    ovos_workshop --> ovos_adapt
    ovos_workshop --> ovos_padatious
    ovos_workshop --> common_query_plugin
    ovos_workshop --> ocp_plugin
    
    ovos_core --> weather_skill
    ovos_core --> wikipedia_skill
    ovos_workshop --> media_skills
    ovos_workshop --> info_skills
    ovos_workshop --> system_skills
    
    ovos_workshop --> phal_plugins
    ovos_workshop --> custom_apps
```

The framework uses semantic versioning with alpha release support and maintains backward compatibility requirements across the `3.x` version series as evidenced by the downstream dependency constraints.

Sources: [downstream_report.txt:1-50](), [setup.py:8-30]()

## Core Skill Framework Components

The heart of `ovos-workshop` is the `OVOSSkill` base class which provides the foundation for all skill types. Skills are loaded and managed through the `SkillLoader` and `SkillContainer` systems, which handle the complete lifecycle from initialization to shutdown.

```mermaid
graph TD
    subgraph "Skill Lifecycle Management"
        SkillLoader["SkillLoader"]
        SkillContainer["SkillContainer"]
        PluginSkillLoader["PluginSkillLoader"]
    end
    
    subgraph "Base Skill Implementation"
        OVOSSkill["OVOSSkill"]
        IntentServiceInterface["IntentServiceInterface"]
        SkillResources["SkillResources"]
        SkillSettings["SkillSettings"]
    end
    
    subgraph "Message Bus Integration"
        MessageBusClient["MessageBusClient"]
        EventHandlers["Event Handlers"]
        IntentHandlers["Intent Handlers"]
    end
    
    subgraph "Resource Loading"
        DialogFiles["Dialog Files"]
        VocabFiles["Vocab Files"]
        IntentFiles["Intent Files"]
        SettingsFiles["Settings Files"]
    end
    
    SkillLoader --> SkillContainer
    PluginSkillLoader --> SkillContainer
    SkillContainer --> OVOSSkill
    
    OVOSSkill --> IntentServiceInterface
    OVOSSkill --> SkillResources
    OVOSSkill --> SkillSettings
    OVOSSkill --> MessageBusClient
    
    IntentServiceInterface --> EventHandlers
    IntentServiceInterface --> IntentHandlers
    
    SkillResources --> DialogFiles
    SkillResources --> VocabFiles
    SkillResources --> IntentFiles
    SkillSettings --> SettingsFiles
```

For detailed implementation of the skill lifecycle system, see [Skill Lifecycle and Loading](#2.2). For comprehensive documentation of the `OVOSSkill` base class functionality, see [OVOSSkill Base Class](#2.1).

Sources: [ovos_workshop/skills/__init__.py:2](), [setup.py:74-75]()

## Specialized Skill Types Overview

The framework provides several specialized skill types that extend `OVOSSkill` with domain-specific functionality. Each specialized type addresses common patterns in voice application development:

| Skill Type | Primary Use Case | Key Features |
|------------|------------------|--------------|
| `FallbackSkill` | Handle unmatched utterances | Priority-based fallback chain |
| `CommonQuerySkill` | Answer questions | Query processing and ranking |
| `OVOSCommonPlaybackSkill` | Media playback | OCP integration, media search |
| `IdleDisplaySkill` | Home screens | Display management, idle state handling |
| `OVOSGameSkill` | Interactive games | Game state, OCP integration |
| `UniversalSkill` | Multi-language support | Auto-translation capabilities |

```mermaid
graph LR
    subgraph "Question Answering"
        CommonQuerySkill["CommonQuerySkill"]
        query_pipeline["Query Pipeline"]
        answer_ranking["Answer Ranking"]
    end
    
    subgraph "Media & Entertainment"
        OVOSCommonPlaybackSkill["OVOSCommonPlaybackSkill"]
        OVOSGameSkill["OVOSGameSkill"]
        ocp_integration["OCP Integration"]
        media_search["Media Search"]
    end
    
    subgraph "System Integration"
        FallbackSkill["FallbackSkill"]
        IdleDisplaySkill["IdleDisplaySkill"]
        fallback_chain["Fallback Chain"]
        homescreen_manager["Homescreen Manager"]
    end
    
    subgraph "Internationalization"
        UniversalSkill["UniversalSkill"]
        translation_layer["Translation Layer"]
        multi_language["Multi-language Support"]
    end
    
    CommonQuerySkill --> query_pipeline
    CommonQuerySkill --> answer_ranking
    
    OVOSCommonPlaybackSkill --> ocp_integration
    OVOSGameSkill --> ocp_integration
    ocp_integration --> media_search
    
    FallbackSkill --> fallback_chain
    IdleDisplaySkill --> homescreen_manager
    
    UniversalSkill --> translation_layer
    UniversalSkill --> multi_language
```

For complete documentation of each specialized skill type, see [Specialized Skill Types](#3).

Sources: [ovos_workshop/skills/__init__.py:3-6](), [ovos_workshop/skills/idle_display_skill.py:21-38]()

---

