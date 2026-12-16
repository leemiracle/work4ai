<!-- source: DeepWiki mcp.deepwiki.com · repo OpenVoiceOS/OVOS-workshop · page 3 Specialized Skill Types · fetched 2026-11-25 -->

# Specialized Skill Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/__init__.py](ovos_workshop/__init__.py)
- [ovos_workshop/decorators/killable.py](ovos_workshop/decorators/killable.py)
- [ovos_workshop/skills/__init__.py](ovos_workshop/skills/__init__.py)
- [ovos_workshop/skills/auto_translatable.py](ovos_workshop/skills/auto_translatable.py)
- [ovos_workshop/skills/common_query_skill.py](ovos_workshop/skills/common_query_skill.py)
- [ovos_workshop/skills/fallback.py](ovos_workshop/skills/fallback.py)
- [ovos_workshop/skills/idle_display_skill.py](ovos_workshop/skills/idle_display_skill.py)
- [test/unittests/test_intent.py](test/unittests/test_intent.py)

</details>



This document covers the various specialized skill types that extend the base `OVOSSkill` class to provide specific functionality patterns. These specialized types handle common use cases like fallback processing, question answering, media playback, multi-language support, and idle display management.

For information about the core skill framework and base `OVOSSkill` class, see [Core Skill Framework](#2). For media and playback-specific skills, see [Media and Playback Framework](#4).

## Overview

The OVOS workshop provides several specialized skill base classes that extend `OVOSSkill` with specific capabilities:

| Skill Type | Purpose | Key Features |
|------------|---------|-------------|
| `FallbackSkill` | Handle unmatched utterances | Priority-based processing, consume/observe patterns |
| `CommonQuerySkill` | Answer questions | Confidence scoring, query matching, deprecated |
| `UniversalSkill` | Multi-language support | Auto-translation of input/output |
| `IdleDisplaySkill` | Manage idle screens | Homescreen integration, display management |

### Skill Type Hierarchy

```mermaid
graph TD
    OVOSSkill["OVOSSkill"]
    FallbackSkill["FallbackSkill"]
    CommonQuerySkill["CommonQuerySkill"]
    UniversalSkill["UniversalSkill"]
    IdleDisplaySkill["IdleDisplaySkill"]
    
    UniversalFallback["UniversalFallback"]
    UniversalCommonQuerySkill["UniversalCommonQuerySkill"]
    
    OVOSSkill --> FallbackSkill
    OVOSSkill --> CommonQuerySkill
    OVOSSkill --> UniversalSkill
    OVOSSkill --> IdleDisplaySkill
    
    UniversalSkill --> UniversalFallback
    FallbackSkill --> UniversalFallback
    
    UniversalSkill --> UniversalCommonQuerySkill
    CommonQuerySkill --> UniversalCommonQuerySkill
    
    subgraph "Core Extensions"
        FallbackSkill
        CommonQuerySkill
        IdleDisplaySkill
    end
    
    subgraph "Translation Layer"
        UniversalSkill
        UniversalFallback
        UniversalCommonQuerySkill
    end
```

Sources: [ovos_workshop/skills/__init__.py:1-7](), [ovos_workshop/skills/auto_translatable.py:14-464]()

## Fallback Skills

`FallbackSkill` handles utterances that don't match any regular intents. Multiple fallback skills work together in a priority-based system to provide responses when no other skill can handle the user's input.

### Priority System

Fallback skills use a numeric priority system where lower numbers are processed first:

| Priority Range | Purpose |
|---------------|---------|
| 0-4 | High-priority fallbacks before medium-confidence Padatious |
| 5-89 | Medium-priority fallbacks between medium and low Padatious |
| 90-100 | Low-priority fallbacks after all other intent matches |

### Fallback Processing Flow

```mermaid
graph TD
    UR["User Request"]
    IP["Intent Processing"]
    NM["No Match Found"]
    FS["Fallback Service"]
    
    FB1["Priority 0-4<br/>Fallbacks"]
    FB2["Priority 5-89<br/>Fallbacks"]
    FB3["Priority 90-100<br/>Fallbacks"]
    
    FH1["fallback_handler_1"]
    FH2["fallback_handler_2"]
    FH3["fallback_handler_n"]
    
    RES["Response Generated"]
    FAIL["No Response"]
    
    UR --> IP
    IP --> NM
    NM --> FS
    
    FS --> FB1
    FB1 --> FB2
    FB2 --> FB3
    
    FB1 --> FH1
    FB2 --> FH2
    FB3 --> FH3
    
    FH1 --> RES
    FH2 --> RES
    FH3 --> RES
    
    FH1 --> FAIL
    FH2 --> FAIL
    FH3 --> FAIL
```

### Key Methods and Registration

The `FallbackSkill` class provides these essential methods:

- `register_fallback(handler, priority)` - Register a fallback handler with specific priority
- `can_answer(utterances, lang)` - Check if skill can handle the query
- `remove_fallback(handler)` - Remove a registered fallback handler

```python
# Example fallback registration pattern
def initialize(self):
    self.register_fallback(self.handle_fallback, 50)

def handle_fallback(self, message):
    # Process fallback request
    # Return True if handled, False otherwise
    return False
```

### Message Bus Integration

Fallback skills communicate through specific message bus events:

- `ovos.skills.fallback.ping` - Check if skill can handle fallbacks
- `ovos.skills.fallback.{skill_id}.request` - Handle fallback request
- `ovos.skills.fallback.{skill_id}.response` - Return fallback result

Sources: [ovos_workshop/skills/fallback.py:30-262]()

## Common Query Skills

`CommonQuerySkill` provides a framework for question-answering skills. **Note: This class is deprecated in favor of the `@common_query` decorator pattern with regular `OVOSSkill`.**

### Match Levels and Confidence

Common Query Skills use confidence levels to indicate match quality:

```python
class CQSMatchLevel(IntEnum):
    EXACT = 1      # Specific answer for the question
    CATEGORY = 2   # Answer from a category in the query  
    GENERAL = 3    # Processed as a general query
```

### Query Processing Flow

```mermaid
graph TD
    QP["question:query"]
    CQS["CommonQuerySkill"]
    MATCH["CQS_match_query_phrase"]
    CONF["__calc_confidence"]
    RESP["question:response"]
    ACT["question:action"]
    CQSA["CQS_action"]
    
    QP --> CQS
    CQS --> MATCH
    MATCH --> CONF
    CONF --> RESP
    RESP --> ACT
    ACT --> CQSA
    
    subgraph "Confidence Calculation"
        CONF --> TOK["Token Matching"]
        CONF --> REL["Relevance Scoring"]
        CONF --> LEN["Answer Length"]
    end
```

### Abstract Methods

Skills extending `CommonQuerySkill` must implement:

- `CQS_match_query_phrase(phrase)` - Return match data or None
- `CQS_action(phrase, data)` - Optional additional actions when selected

### Confidence Calculation Factors

The confidence calculation considers multiple factors:

| Factor | Weight/Purpose |
|--------|---------------|
| `TOPIC_MATCH_RELEVANCE` | Points for topic words found in answer (5 points) |
| `RELEVANCE_MULTIPLIER` | Boost relevance above other factors (2x) |
| `MAX_ANSWER_LEN_FOR_CONFIDENCE` | Cap answer length consideration (50 words) |
| `WORD_COUNT_DIVISOR` | Reduce bias for word length (100) |

Sources: [ovos_workshop/skills/common_query_skill.py:25-287]()

## Universal and Translatable Skills

The Universal skill types provide automatic translation capabilities, allowing skills to operate in one internal language while handling input/output in any language.

### UniversalSkill Core Concepts

`UniversalSkill` automatically translates between the user's language and the skill's `internal_language`:

- **Input Translation**: User utterances → `internal_language`
- **Output Translation**: Skill responses → user's language
- **Resource Loading**: All resources loaded in `internal_language`

### Translation Architecture

```mermaid
graph LR
    UI["User Input<br/>(any language)"]
    DET["detect_language"]
    TRANS_IN["translate_utterance"]
    SKILL["Skill Logic<br/>(internal_language)"]
    TRANS_OUT["translate_utterance"]
    UO["User Output<br/>(original language)"]
    
    UI --> DET
    DET --> TRANS_IN
    TRANS_IN --> SKILL
    SKILL --> TRANS_OUT
    TRANS_OUT --> UO
    
    subgraph "Translation Layer"
        DET
        TRANS_IN
        TRANS_OUT
    end
```

### Universal Skill Variants

Three universal skill types combine translation with specialized functionality:

| Class | Combines | Purpose |
|-------|----------|---------|
| `UniversalSkill` | Base translation | Standard skills with auto-translation |
| `UniversalFallback` | `UniversalSkill` + `FallbackSkill` | Fallback handling with translation |
| `UniversalCommonQuerySkill` | `UniversalSkill` + `CommonQuerySkill` | Q&A with translation |

### Configuration Parameters

```python
def __init__(self, 
             internal_language=None,     # Skill's internal language
             translate_tags=True,        # Translate adapt entities
             autodetect=False,          # Auto-detect input language
             translate_keys=None):      # Keys to translate in message.data
```

### Translation Message Handling

Universal skills wrap intent handlers to automatically translate messages:

```python
def create_universal_handler(self, handler):
    def universal_intent_handler(message):
        message = self.translate_message(message)
        handler(message)
    return universal_intent_handler
```

Sources: [ovos_workshop/skills/auto_translatable.py:14-464]()

## Idle Display Skills

`IdleDisplaySkill` manages what appears on a device's display when no other skill is actively using it. This includes home screens, clock displays, or any idle state visualization.

### Homescreen Manager Integration

```mermaid
graph TD
    IDS["IdleDisplaySkill"]
    HSM["Homescreen Manager"]
    REG["register_homescreen"]
    ACT["handle_homescreen_request"]
    IDLE["handle_idle"]
    
    IDS --> REG
    REG --> HSM
    HSM --> ACT
    ACT --> IDLE
    
    subgraph "Message Bus Events"
        PING["homescreen.manager.reload.list"]
        ADD["homescreen.manager.add"]
        ACTIVATE["homescreen.manager.activate.display"]
        REMOVE["homescreen.manager.remove"]
    end
    
    REG --> ADD
    PING --> REG
    ACTIVATE --> ACT
    REMOVE --> HSM
```

### Abstract Methods

Skills extending `IdleDisplaySkill` must implement:

```python
@abc.abstractmethod
def handle_idle(self):
    """Override this method to display the idle screen."""
    raise NotImplementedError("Subclass must override the handle_idle method")
```

### Lifecycle Management

The skill automatically:
- Registers with the homescreen manager on initialization
- Responds to homescreen activation requests  
- Removes itself from the homescreen manager on shutdown

### Message Bus Events

| Event | Purpose |
|-------|---------|
| `homescreen.manager.add` | Register this skill as idle display |
| `homescreen.manager.activate.display` | Request to show idle screen |
| `homescreen.manager.reload.list` | Re-register with manager |
| `homescreen.manager.remove` | Unregister from manager |

Sources: [ovos_workshop/skills/idle_display_skill.py:21-94]()

## Specialized Skill Integration

### Message Bus Event Patterns

Each specialized skill type uses specific message bus patterns for integration:

```mermaid
graph TD
    subgraph "FallbackSkill Events"
        FP["ovos.skills.fallback.ping"]
        FR["ovos.skills.fallback.{skill_id}.request"]
        FRESP["ovos.skills.fallback.{skill_id}.response"]
    end
    
    subgraph "CommonQuerySkill Events"
        QQ["question:query"]
        QA["question:action"]
        CQP["ovos.common_query.ping"]
    end
    
    subgraph "IdleDisplaySkill Events"
        HMA["homescreen.manager.add"]
        HMAD["homescreen.manager.activate.display"]
        HMR["homescreen.manager.reload.list"]
        HMRM["homescreen.manager.remove"]
    end
    
    subgraph "Universal Translation"
        TM["translate_message"]
        TU["translate_utterance"]
        UH["create_universal_handler"]
    end
```

### Decorator Integration

Specialized skills work with the OVOS decorator system:

- `@killable_event` - Used in fallback request handling
- `@resting_handler` - Equivalent to `IdleDisplaySkill`
- `@common_query` - Modern replacement for `CommonQuerySkill`

Sources: [ovos_workshop/decorators/killable.py:24-125](), [ovos_workshop/skills/fallback.py:166-168]()

---

