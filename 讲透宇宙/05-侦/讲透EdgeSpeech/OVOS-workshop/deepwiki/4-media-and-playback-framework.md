<!-- source: DeepWiki mcp.deepwiki.com · repo OpenVoiceOS/OVOS-workshop · page 4 Media and Playback Framework · fetched 2026-11-25 -->

# Media and Playback Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [ovos_workshop/decorators/layers.py](ovos_workshop/decorators/layers.py)
- [ovos_workshop/decorators/ocp.py](ovos_workshop/decorators/ocp.py)
- [ovos_workshop/locale/en/cant_load_game.dialog](ovos_workshop/locale/en/cant_load_game.dialog)
- [ovos_workshop/locale/en/cant_save_game.dialog](ovos_workshop/locale/en/cant_save_game.dialog)
- [ovos_workshop/locale/en/game_pause.dialog](ovos_workshop/locale/en/game_pause.dialog)
- [ovos_workshop/locale/en/game_unpause.dialog](ovos_workshop/locale/en/game_unpause.dialog)
- [ovos_workshop/skills/common_play.py](ovos_workshop/skills/common_play.py)
- [ovos_workshop/skills/game_skill.py](ovos_workshop/skills/game_skill.py)
- [ovos_workshop/version.py](ovos_workshop/version.py)

</details>



The Media and Playback Framework provides the foundation for integrating media playback capabilities into OpenVoiceOS skills through the OCP (Open Common Play) system. This framework enables skills to respond to media queries, provide search results, and handle playback control through a unified interface.

This document covers the OCP framework, specialized media skill types, and the decorator system for media integration. For general skill development patterns, see [Core Skill Framework](#2). For intent processing specifics, see [Intent Processing System](#5).

## OCP Framework Overview

The OCP framework centralizes media search and playback across multiple skills, allowing users to request media without knowing which specific skill provides it. The system handles media type classification, result ranking, and playback routing.

```mermaid
graph TB
    subgraph "User Interface"
        UI["User: 'play music by Beatles'"]
    end
    
    subgraph "OCP Pipeline"
        OCPP["OCP Pipeline"]
        MT["MediaType Classification"]
        QD["Query Distribution"]
        RR["Result Ranking"]
        PR["Playback Routing"]
    end
    
    subgraph "Media Skills"
        CPS1["OVOSCommonPlaybackSkill - Spotify"]
        CPS2["OVOSCommonPlaybackSkill - YouTube"] 
        GS["OVOSGameSkill - Trivia"]
        CPS3["OVOSCommonPlaybackSkill - Podcast"]
    end
    
    subgraph "Media Framework"
        ME["MediaEntry"]
        PL["Playlist"]
        PS["PluginStream"]
        SH["Search Handlers"]
        PH["Playback Handlers"]
    end
    
    UI --> OCPP
    OCPP --> MT
    MT --> QD
    QD --> CPS1
    QD --> CPS2
    QD --> GS
    QD --> CPS3
    
    CPS1 --> SH
    CPS2 --> SH
    GS --> SH
    CPS3 --> SH
    
    SH --> ME
    SH --> PL
    SH --> PS
    
    QD --> RR
    RR --> PR
    PR --> PH
```

**Sources:** [ovos_workshop/skills/common_play.py:44-86](), [ovos_workshop/skills/common_play.py:120-145]()

## Media Types and Core Abstractions

The OCP framework uses standardized media abstractions imported from `ovos_utils.ocp` to represent different types of media content and their properties.

| Media Type | Description | Usage |
|------------|-------------|--------|
| `MediaType.GENERIC` | General media content | Default fallback type |
| `MediaType.MUSIC` | Music tracks and albums | Audio streaming services |
| `MediaType.VIDEO` | Video content | Video platforms |
| `MediaType.PODCAST` | Podcast episodes | Podcast applications |
| `MediaType.GAME` | Interactive games | Game skills |
| `MediaType.AUDIOBOOK` | Audio books | Book reading services |

```mermaid
graph TB
    subgraph "Media Abstractions"
        ME["MediaEntry"]
        PL["Playlist"]
        PS["PluginStream"]
    end
    
    subgraph "MediaEntry Properties"
        URI["uri: str"]
        TITLE["title: str"]
        ARTIST["artist: str"] 
        IMAGE["image: str"]
        MT["media_type: MediaType"]
        PT["playback: PlaybackType"]
        CONF["match_confidence: int"]
        LEN["length: int"]
    end
    
    subgraph "Playlist Properties"
        PLURI["uri: str"]
        PLTITLE["title: str"]
        PLENTRIES["entries: List[MediaEntry]"]
        PLIMAGE["image: str"]
    end
    
    ME --> URI
    ME --> TITLE
    ME --> ARTIST
    ME --> IMAGE
    ME --> MT
    ME --> PT
    ME --> CONF
    ME --> LEN
    
    PL --> PLURI
    PL --> PLTITLE
    PL --> PLENTRIES
    PL --> PLIMAGE
    
    PLENTRIES --> ME
```

**Sources:** [ovos_workshop/skills/common_play.py:15-16](), [ovos_workshop/skills/game_skill.py:6]()

## OVOSCommonPlaybackSkill Base Class

The `OVOSCommonPlaybackSkill` class provides the foundation for skills that integrate with the OCP framework. Skills inherit from this class to automatically participate in media search and playback.

### Core Architecture

```mermaid
graph TB
    subgraph "OVOSCommonPlaybackSkill"
        INIT["__init__()"]
        BIND["bind()"]
        REGISTER["_register_decorated()"]
        QUERY["__handle_ocp_query()"]
        PLAY["__handle_ocp_play()"]
        PAUSE["__handle_ocp_pause()"]
        RESUME["__handle_ocp_resume()"]
        STOP["__handle_ocp_stop()"]
    end
    
    subgraph "Skill Implementation"
        SH["@ocp_search handlers"]
        PH["@ocp_play handlers"]
        FH["@ocp_featured_media handlers"]
    end
    
    subgraph "Message Bus Events"
        QE["ovos.common_play.query"]
        PE["ovos.common_play.{skill_id}.play"]
        PSE["ovos.common_play.{skill_id}.pause"]
        RE["ovos.common_play.{skill_id}.resume"]
        SE["ovos.common_play.{skill_id}.stop"]
    end
    
    INIT --> BIND
    BIND --> QE
    BIND --> PE
    BIND --> PSE
    BIND --> RE
    BIND --> SE
    
    REGISTER --> SH
    REGISTER --> PH
    REGISTER --> FH
    
    QE --> QUERY
    PE --> PLAY
    PSE --> PAUSE
    RE --> RESUME
    SE --> STOP
    
    QUERY --> SH
    PLAY --> PH
```

**Sources:** [ovos_workshop/skills/common_play.py:110-145](), [ovos_workshop/skills/common_play.py:308-371]()

### Keyword Matching System

The framework includes an efficient keyword matching system using the Aho-Corasick algorithm for entity recognition:

```mermaid
graph LR
    subgraph "Keyword System"
        REG["register_ocp_keyword()"]
        MATCH["ocp_voc_match()"]
        EXPORT["export_ocp_keywords_csv()"]
        LOAD["load_ocp_keyword_from_csv()"]
    end
    
    subgraph "Storage"
        MEM["In-Memory KeywordFeatures"]
        CSV["CSV Cache Files"]
        BUS["Message Bus Registration"]
    end
    
    subgraph "Usage"
        ENTITY["Entity Recognition"]
        CLASS["Media Type Classification"]
        SEARCH["Search Enhancement"]
    end
    
    REG --> MEM
    REG --> CSV
    REG --> BUS
    
    LOAD --> MEM
    EXPORT --> CSV
    
    MATCH --> MEM
    MATCH --> ENTITY
    ENTITY --> CLASS
    CLASS --> SEARCH
```

**Sources:** [ovos_workshop/skills/common_play.py:174-306](), [ovos_workshop/skills/common_play.py:257-294]()

## Game Skills Framework

Game skills extend the OCP framework to support interactive games with specialized lifecycle management and conversational interfaces.

### OVOSGameSkill Architecture

```mermaid
graph TB
    subgraph "OVOSGameSkill"
        INIT["__init__(skill_voc_filename)"]
        FEATURED["_ocp_featured()"]
        SEARCH["_ocp_search()"]
        PLAY["on_play_game()"]
        PAUSE["on_pause_game()"]
        RESUME["on_resume_game()"]
        STOP["on_stop_game()"]
        SAVE["on_save_game()"]
        LOAD["on_load_game()"]
    end
    
    subgraph "State Management"
        PLAYING["_playing: Event"]
        PAUSED["_paused: Event"]
        PROPS["is_playing, is_paused properties"]
    end
    
    subgraph "Required Implementation"
        ABS_PLAY["on_play_game() - abstract"]
        ABS_PAUSE["on_pause_game() - abstract"]
        ABS_RESUME["on_resume_game() - abstract"]
        ABS_STOP["on_stop_game() - abstract"]
        ABS_SAVE["on_save_game() - abstract"]
        ABS_LOAD["on_load_game() - abstract"]
    end
    
    INIT --> FEATURED
    INIT --> SEARCH
    INIT --> PLAYING
    INIT --> PAUSED
    
    PLAY --> ABS_PLAY
    PAUSE --> ABS_PAUSE
    RESUME --> ABS_RESUME
    STOP --> ABS_STOP
    SAVE --> ABS_SAVE
    LOAD --> ABS_LOAD
    
    PLAYING --> PROPS
    PAUSED --> PROPS
```

**Sources:** [ovos_workshop/skills/game_skill.py:14-149]()

### ConversationalGameSkill Extensions

The `ConversationalGameSkill` adds conversational capabilities for turn-based interaction:

```mermaid
graph TB
    subgraph "ConversationalGameSkill"
        CONVERSE["converse()"]
        CMD["on_game_command()"]
        TRIGGER["skill_will_trigger()"]
        ABANDON["on_abandon_game()"]
        AUTOSAVE["_autosave()"]
        DEACTIVATE["handle_deactivate()"]
    end
    
    subgraph "Conversation Flow"
        INPUT["User Input"]
        CHECK["Check Intent Trigger"]
        PIPE["Pipe to Game"]
        RESPOND["Game Response"]
    end
    
    subgraph "Auto-Save System"
        SETTING["settings.auto_save"]
        IMPL["save_is_implemented"]
        SAVE_CALL["on_save_game()"]
    end
    
    INPUT --> CONVERSE
    CONVERSE --> CHECK
    CHECK --> TRIGGER
    TRIGGER --> PIPE
    PIPE --> CMD
    CMD --> RESPOND
    
    CONVERSE --> AUTOSAVE
    DEACTIVATE --> AUTOSAVE
    AUTOSAVE --> SETTING
    AUTOSAVE --> IMPL
    SETTING --> SAVE_CALL
    IMPL --> SAVE_CALL
```

**Sources:** [ovos_workshop/skills/game_skill.py:151-294](), [ovos_workshop/skills/game_skill.py:240-273]()

## OCP Decorators System

The decorator system provides a clean interface for marking methods as OCP handlers:

| Decorator | Purpose | Method Signature |
|-----------|---------|------------------|
| `@ocp_search` | Mark search handler | `func(phrase, media_type=None)` |
| `@ocp_play` | Mark playback handler | `func(message=None)` |
| `@ocp_pause` | Mark pause handler | `func(message=None)` |
| `@ocp_resume` | Mark resume handler | `func(message=None)` |
| `@ocp_next` | Mark next handler | `func(message=None)` |
| `@ocp_previous` | Mark previous handler | `func(message=None)` |
| `@ocp_featured_media` | Mark featured media handler | `func()` |

```mermaid
graph LR
    subgraph "Decorator Registration"
        DEC["@ocp_* decorators"]
        FLAG["Set handler flags"]
        SCAN["get_non_properties()"]
        REG["_register_decorated()"]
    end
    
    subgraph "Handler Storage"
        SEARCH_H["_search_handlers[]"]
        FEATURED_H["_featured_handlers[]"]
        PLAY_H["__playback_handler"]
        PAUSE_H["__pause_handler"]
        NEXT_H["__next_handler"]
        PREV_H["__prev_handler"]
        RESUME_H["__resume_handler"]
    end
    
    DEC --> FLAG
    FLAG --> SCAN
    SCAN --> REG
    REG --> SEARCH_H
    REG --> FEATURED_H
    REG --> PLAY_H
    REG --> PAUSE_H
    REG --> NEXT_H
    REG --> PREV_H
    REG --> RESUME_H
```

**Sources:** [ovos_workshop/decorators/ocp.py:5-127](), [ovos_workshop/skills/common_play.py:308-357]()

## Message Bus Integration

The OCP framework uses specific message bus events for coordination between skills and the central OCP service:

### Registration and Discovery

```mermaid
graph TB
    subgraph "Skill Registration"
        ANNOUNCE["ovos.common_play.announce"]
        SKILLS_GET["ovos.common_play.skills.get"]
        DETACH["ovos.common_play.skills.detach"]
    end
    
    subgraph "Keyword Registration"
        REG_KW["ovos.common_play.register_keyword"]
        DEREG_KW["ovos.common_play.deregister_keyword"]
    end
    
    subgraph "Query Processing"
        QUERY["ovos.common_play.query"]
        SKILL_QUERY["ovos.common_play.query.{skill_id}"]
        RESPONSE["ovos.common_play.query.response"]
        SEARCH_START["ovos.common_play.skill.search_start"]
        SEARCH_END["ovos.common_play.skill.search_end"]
    end
    
    subgraph "Playback Control"
        PLAY["ovos.common_play.{skill_id}.play"]
        PAUSE["ovos.common_play.{skill_id}.pause"]
        RESUME["ovos.common_play.{skill_id}.resume"]
        STOP["ovos.common_play.{skill_id}.stop"]
        NEXT["ovos.common_play.{skill_id}.next"]
        PREV["ovos.common_play.{skill_id}.previous"]
    end
    
    ANNOUNCE --> SKILLS_GET
    QUERY --> SKILL_QUERY
    SKILL_QUERY --> SEARCH_START
    SEARCH_START --> RESPONSE
    RESPONSE --> SEARCH_END
```

**Sources:** [ovos_workshop/skills/common_play.py:120-145](), [ovos_workshop/skills/common_play.py:154-172](), [ovos_workshop/skills/common_play.py:465-541]()

### Query Flow and Response Handling

The query processing system supports both immediate results and streaming responses:

```mermaid
sequenceDiagram
    participant U as "User/OCP"
    participant MB as "Message Bus"
    participant S as "OVOSCommonPlaybackSkill"
    participant H as "Search Handler"
    
    U->>MB: ovos.common_play.query
    MB->>S: __handle_ocp_query()
    S->>MB: ovos.common_play.skill.search_start
    S->>H: handler(phrase, media_type)
    H-->>S: List[MediaEntry] or Generator
    S->>MB: ovos.common_play.query.response (results)
    S->>MB: ovos.common_play.skill.search_end
    Note over S,H: For generators, multiple response messages sent
```

**Sources:** [ovos_workshop/skills/common_play.py:465-541](), [ovos_workshop/skills/common_play.py:487-529]()

---

