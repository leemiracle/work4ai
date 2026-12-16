<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page Triggers and Interactive Objects · fetched 2026-11-16 -->

# Triggers and Interactive Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/vobs/Camera.hh](include/zenkit/vobs/Camera.hh)
- [include/zenkit/vobs/Light.hh](include/zenkit/vobs/Light.hh)
- [include/zenkit/vobs/Misc.hh](include/zenkit/vobs/Misc.hh)
- [include/zenkit/vobs/Trigger.hh](include/zenkit/vobs/Trigger.hh)
- [include/zenkit/vobs/Zone.hh](include/zenkit/vobs/Zone.hh)
- [include/zenkit/world/BspTree.hh](include/zenkit/world/BspTree.hh)
- [mkdocs.yml](mkdocs.yml)
- [src/vobs/Camera.cc](src/vobs/Camera.cc)
- [src/vobs/Light.cc](src/vobs/Light.cc)
- [src/vobs/MovableObject.cc](src/vobs/MovableObject.cc)
- [src/vobs/Trigger.cc](src/vobs/Trigger.cc)
- [src/world/BspTree.cc](src/world/BspTree.cc)
- [src/world/VobTree.cc](src/world/VobTree.cc)
- [tests/TestModelAnimation.cc](tests/TestModelAnimation.cc)

</details>



This page documents the trigger system and interactive object framework in ZenKit. Triggers are event-driven VObjects that respond to player actions and relay events to other objects, while interactive objects are entities the player can directly interact with such as doors, chests, and switches.

For general VOB system information, see [VOB System Overview](#3.2.1). For a complete reference of all VOB types, see [VOB Types Reference](#3.2.2).

## Overview

The Gothic engine implements event-driven gameplay through two complementary systems:

- **Triggers**: VObjects that filter, process, and relay events (`OnTrigger`, `OnUntrigger`, `OnTouch`, `OnDamage`) to other objects based on configurable conditions
- **Interactive Objects**: VObjects with state machines that the player can directly interact with (use, open, activate) to trigger gameplay mechanics

Both systems work together to create dynamic, responsive game worlds where objects react to player actions and environmental conditions.

Sources: [include/zenkit/vobs/Trigger.hh:85-494](), [include/zenkit/vobs/MovableObject.hh]()

## Event-Driven Architecture

### Event Types

The trigger system processes four primary event types:

| Event Type | Source | Purpose |
|------------|--------|---------|
| `OnTrigger` | Scripts, other triggers | Generic activation signal |
| `OnUntrigger` | Scripts, other triggers | Generic deactivation signal |
| `OnTouch` | Collision detection | Physical contact with an entity |
| `OnDamage` | Combat system | Damage dealt to the object |

Additional control events manage trigger state:

- `OnEnable`: Enable a disabled trigger
- `OnDisable`: Disable an active trigger  
- `OnToggleEnabled`: Toggle trigger enabled state

Sources: [include/zenkit/vobs/Trigger.hh:85-94]()

### Event Flow Model

```mermaid
graph TB
    Source["Event Source<br/>(Player, NPC, Script)"]
    
    Trigger["VTrigger<br/>Event Processor"]
    
    SourceFilter{"Source Filter<br/>respond_to_pc<br/>respond_to_npc<br/>respond_to_object<br/>vob_target"}
    
    EventFilter{"Event Filter<br/>react_to_on_trigger<br/>react_to_on_touch<br/>react_to_on_damage"}
    
    StateCheck{"State Check<br/>start_enabled<br/>max_activation_count<br/>retrigger_delay_sec"}
    
    Delay["Fire Delay<br/>fire_delay_sec"]
    
    Target["Target VObject<br/>Receives Event"]
    
    Source -->|"OnTrigger<br/>OnTouch<br/>OnDamage"| Trigger
    Trigger --> SourceFilter
    SourceFilter -->|Accept| EventFilter
    SourceFilter -->|Reject| Discard[Discard Event]
    EventFilter -->|Accept| StateCheck
    EventFilter -->|Reject| Discard
    StateCheck -->|Valid| Delay
    StateCheck -->|Invalid| Discard
    Delay --> Target
```

Sources: [include/zenkit/vobs/Trigger.hh:85-194](), [src/vobs/Trigger.cc:7-67]()

## Trigger System

### Base Trigger: VTrigger

`VTrigger` is the foundation for all trigger types, providing event filtering, processing, and relay functionality.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:95-194]()

**Key Properties**:

| Property | Type | Purpose |
|----------|------|---------|
| `target` | `std::string` | Name of VObject to send events to |
| `start_enabled` | `bool` | Whether trigger is initially active |
| `send_untrigger` | `bool` | Whether to forward `OnUntrigger` events |
| `react_to_on_trigger` | `bool` | Process `OnTrigger` events |
| `react_to_on_touch` | `bool` | Process `OnTouch` events |
| `react_to_on_damage` | `bool` | Process `OnDamage` events |
| `respond_to_object` | `bool` | Accept events from inanimate objects |
| `respond_to_pc` | `bool` | Accept events from player |
| `respond_to_npc` | `bool` | Accept events from NPCs |
| `vob_target` | `std::string` | Accept events only from named VObject |
| `max_activation_count` | `std::int32_t` | Max activations (-1 = infinite) |
| `retrigger_delay_sec` | `float` | Cooldown between activations |
| `damage_threshold` | `float` | Minimum damage to trigger |
| `fire_delay_sec` | `float` | Delay before forwarding event |

**Save Game State**: [include/zenkit/vobs/Trigger.hh:176-179]()
- `s_next_time_triggerable`: Next valid trigger time
- `s_count_can_be_activated`: Remaining activations
- `s_other_vob`: Reference to triggering object
- `s_is_enabled`: Current enabled state

Sources: [include/zenkit/vobs/Trigger.hh:95-194](), [src/vobs/Trigger.cc:7-71]()

### Specialized Trigger Types

#### VTriggerScript

Executes a Daedalus script function when activated.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:387-407]()

```mermaid
graph LR
    Event["OnTrigger Event"] --> VTriggerScript
    VTriggerScript --> Check["VTrigger<br/>Event Filters"]
    Check --> Script["Execute<br/>Daedalus Function<br/>function"]
    Check --> Target["Forward to<br/>target"]
```

**Additional Properties**:
- `function` (`std::string`): Name of script function to call

Sources: [include/zenkit/vobs/Trigger.hh:387-407](), [src/vobs/Trigger.cc:239-255]()

#### VTriggerList

Relays events to multiple targets with individual delays.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:340-382]()

**Batch Modes** (`TriggerBatchMode`):
- `ALL`: Send to all targets simultaneously
- `NEXT`: Send to next target in sequence
- `RANDOM`: Send to random target

**Target Structure**:
```cpp
struct Target {
    std::string name;  // Target VObject name
    float delay;       // Individual fire delay
};
```

Sources: [include/zenkit/vobs/Trigger.hh:340-382](), [src/vobs/Trigger.cc:195-237]()

#### VTriggerChangeLevel

Loads a new level when activated.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:412-437]()

**Additional Properties**:
- `level_name` (`std::string`): Level file name (with extension)
- `start_vob` (`std::string`): Spawn point VObject name in new level

Sources: [include/zenkit/vobs/Trigger.hh:412-437](), [src/vobs/Trigger.cc:257-275]()

#### VTriggerWorldStart

Fires automatically when the world is loaded and started.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:441-468]()

**Additional Properties**:
- `target` (`std::string`): VObject to trigger on world start
- `fire_once` (`bool`): Only trigger on first world load

Sources: [include/zenkit/vobs/Trigger.hh:441-468](), [src/vobs/Trigger.cc:277-305]()

#### VTriggerUntouch

Triggers when an object leaves its bounding box.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:473-493]()

**Behavior**: Fires `OnTrigger` event to `target` when receiving `OnUntouch` from inanimate objects within its bounds.

Sources: [include/zenkit/vobs/Trigger.hh:473-493](), [src/vobs/Trigger.cc:307-323]()

#### VCutsceneTrigger

Starts a cutscene by name.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:202-206]()

**Behavior**: The `VTrigger::target` property specifies the cutscene name (without extension). Cutscene must be pre-loaded.

Sources: [include/zenkit/vobs/Trigger.hh:202-206](), [src/vobs/Trigger.cc:73-75]()

### Trigger Control Objects

#### VMessageFilter

Transforms incoming events before forwarding.

**Class Definition**: [include/zenkit/vobs/Misc.hh:200-233]()

**Transform Actions** (`MessageFilterAction`):
- `NONE`: Discard event
- `TRIGGER`: Forward as `OnTrigger`
- `UNTRIGGER`: Forward as `OnUntrigger`
- `ENABLE`: Send `OnEnable` to target
- `DISABLE`: Send `OnDisable` to target
- `TOGGLE`: Send `OnToggleEnabled` to target

**Properties**:
- `target` (`std::string`): VObject to forward transformed events to
- `on_trigger` (`MessageFilterAction`): Transform for `OnTrigger` events
- `on_untrigger` (`MessageFilterAction`): Transform for `OnUntrigger` events

```mermaid
graph LR
    Input["OnTrigger<br/>OnUntrigger"]
    VMessageFilter["VMessageFilter"]
    Transform{"Transform<br/>Action"}
    Target["Target VObject"]
    
    Input --> VMessageFilter
    VMessageFilter --> Transform
    Transform -->|"on_trigger /<br/>on_untrigger"| Target
```

Sources: [include/zenkit/vobs/Misc.hh:200-233]()

#### VCodeMaster

Tracks activation state of multiple "slave" VObjects and triggers when all have fired in the correct sequence.

**Class Definition**: [include/zenkit/vobs/Misc.hh:242-294]()

**Key Properties**:

| Property | Type | Purpose |
|----------|------|---------|
| `target` | `std::string` | VObject to trigger on success |
| `ordered` | `bool` | Whether activation order matters |
| `first_false_is_failure` | `bool` | Fail immediately on wrong order |
| `failure_target` | `std::string` | VObject to trigger on failure |
| `untriggered_cancels` | `bool` | `OnUntrigger` deactivates slave |
| `slaves` | `std::vector<std::string>` | Names of slave VObjects |

**Behavior**:
1. Receives `OnTrigger` events from slave VObjects
2. Tracks which slaves have activated
3. If `ordered == true`, verifies activation sequence matches `slaves` list order
4. Fires `OnTrigger` to `target` when all slaves activated correctly
5. Fires `OnTrigger` to `failure_target` if sequence fails

Sources: [include/zenkit/vobs/Misc.hh:242-294]()

#### VMoverController

Controls `VMover` objects with `MoverBehavior::SINGLE_KEYS` behavior.

**Class Definition**: [include/zenkit/vobs/Misc.hh:303-332]()

**Message Types** (`MoverMessageType`):
- `FIXED_DIRECT`: Jump directly to keyframe
- `FIXED_ORDER`: Move sequentially to keyframe
- `NEXT`: Advance to next keyframe
- `PREVIOUS`: Return to previous keyframe

**Properties**:
- `target` (`std::string`): Name of `VMover` to control
- `message` (`MoverMessageType`): Type of movement command
- `key` (`std::int32_t`): Target keyframe index (for `FIXED_*` modes)

Sources: [include/zenkit/vobs/Misc.hh:303-332]()

## Mover System

`VMover` is a specialized trigger that animates movement along a predefined path. It inherits from `VTrigger`, so it includes all trigger filtering and processing capabilities.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:230-336]()

### Mover States and Behaviors

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Moving : OnTrigger
    Moving --> Open : Animation Complete
    Open --> Moving : OnTrigger / Timeout
    Moving --> Closed : Animation Complete
    
    note right of Open
        Keyframe 0
        S_OPEN animation
    end note
    
    note right of Closed
        Last Keyframe
        S_CLOSED animation
    end note
    
    note right of Moving
        Interpolating keyframes
        T_CLOSED_2_OPEN or
        T_OPEN_2_CLOSED
    end note
```

**Mover Behaviors** (`MoverBehavior`):

| Behavior | Description | Trigger Response |
|----------|-------------|------------------|
| `TOGGLE` | Swap state on each trigger | Any event reverses direction |
| `TRIGGER_CONTROL` | Direct state control | `OnTrigger` → open, `OnUntrigger` → closed |
| `OPEN_TIME` | Timed auto-close | `OnTrigger` → open, waits `stay_open_time_sec`, then closes |
| `LOOP` | Continuous loop | Cycles open/closed indefinitely |
| `SINGLE_KEYS` | Per-keyframe control | Each keyframe is an addressable state |

Sources: [include/zenkit/vobs/Trigger.hh:17-44](), [include/zenkit/vobs/Trigger.hh:230-336]()

### Mover Animation

Movers support two animation methods:

#### Keyframe-Based Animation

Manually defined keyframes with interpolation control.

**Properties**:
- `keyframes` (`std::vector<AnimationSample>`): Position and rotation samples
- `speed` (`float`): Movement speed (units/ms)
- `lerp_mode` (`MoverLerpType`): `LINEAR` or `CURVE` interpolation
- `speed_mode` (`MoverSpeedType`): Acceleration/deceleration profile

**Speed Modes** (`MoverSpeedType`):
- `CONSTANT`: Uniform speed
- `SLOW_START_END`: Ease in and out
- `SLOW_START`: Ease in only
- `SLOW_END`: Ease out only
- `SEGMENT_SLOW_START_END`: Ease in/out per segment
- `SEGMENT_SLOW_START`: Ease in per segment
- `SEGMENT_SLOW_END`: Ease out per segment

Sources: [include/zenkit/vobs/Trigger.hh:55-72](), [include/zenkit/vobs/Trigger.hh:264-278]()

#### Visual-Based Animation

Uses the attached visual's skeletal animation. Requires these animations in the visual:
- `S_OPEN`: Open state
- `S_CLOSED`: Closed state
- `T_CLOSED_2_OPEN`: Transition to open
- `T_OPEN_2_CLOSED`: Transition to closed
- `S_LOCKED`: Locked state
- `S_UNLOCKED`: Unlocked state
- `T_UNLOCKED_TO_LOCKED`: Lock transition
- `T_LOCKED_TO_UNLOCKED`: Unlock transition

Sources: [include/zenkit/vobs/Trigger.hh:210-214]()

### Mover Configuration

**Key Properties**:

| Property | Type | Purpose |
|----------|------|---------|
| `behavior` | `MoverBehavior` | Animation control mode |
| `touch_blocker_damage` | `float` | Damage dealt to blocking objects |
| `stay_open_time_sec` | `float` | Duration to stay open (`OPEN_TIME` mode) |
| `locked` | `bool` | Whether mover is locked |
| `auto_link` | `bool` | Attach triggering object to mover |
| `auto_rotate` | `bool` | Auto-rotate along trajectory (G2 only) |

**Sound Effects**:
- `sfx_open_start`: Sound at opening start
- `sfx_open_end`: Sound at opening end
- `sfx_transitioning`: Looping sound while moving
- `sfx_close_start`: Sound at closing start
- `sfx_close_end`: Sound at closing end
- `sfx_lock`: Sound when locking
- `sfx_unlock`: Sound when unlocking
- `sfx_use_locked`: Sound when using while locked

Sources: [include/zenkit/vobs/Trigger.hh:230-336](), [src/vobs/Trigger.cc:77-189]()

### Mover Save Game State

[include/zenkit/vobs/Trigger.hh:312-322]()

| Property | Purpose |
|----------|---------|
| `s_act_key_pos_delta` | Current position offset |
| `s_act_keyframe_f` | Current keyframe (float) |
| `s_act_keyframe` | Current keyframe index |
| `s_next_keyframe` | Target keyframe index |
| `s_move_speed_unit` | Calculated speed per frame |
| `s_advance_dir` | Direction of movement (1.0 or -1.0) |
| `s_mover_state` | Internal state enum |
| `s_trigger_event_count` | Number of pending trigger events |
| `s_stay_open_time_dest` | Time when auto-close triggers |

Sources: [include/zenkit/vobs/Trigger.hh:312-322]()

## Interactive Objects

Interactive objects are VObjects that the player can directly interact with through use actions.

### VMovableObject

Base class for objects that can be picked up, destroyed, and focused.

**Class Definition**: [include/zenkit/vobs/MovableObject.hh:20-59]()

**Properties**:

| Property | Type | Purpose |
|----------|------|---------|
| `name` | `std::string` | Focus name displayed to player |
| `hp` | `int` | Hit points |
| `damage` | `int` | Damage dealt when used as weapon |
| `movable` | `bool` | Can be moved by physics |
| `takable` | `bool` | Can be picked up by player |
| `focus_override` | `bool` | Force focus even when behind objects |
| `material` | `SoundMaterialType` | Material for sound effects |
| `visual_destroyed` | `std::string` | Visual to use when destroyed |
| `owner` | `std::string` | Owner character name |
| `owner_guild` | `std::string` | Owner guild name |
| `destroyed` | `bool` | Whether object is destroyed |

Sources: [include/zenkit/vobs/MovableObject.hh:20-59](), [src/vobs/MovableObject.cc:7-43]()

### VInteractiveObject

Base class for interactive objects with state machines.

**Class Definition**: [include/zenkit/vobs/MovableObject.hh:61-84]()

**Properties**:

| Property | Type | Purpose |
|----------|------|---------|
| `state_count` | `int` | Number of states in state machine |
| `target` | `std::string` | VObject to trigger on state change |
| `item` | `std::string` | Required item instance to use object |
| `condition_function` | `std::string` | Script function to check usability |
| `on_state_change_function` | `std::string` | Script function called on state change |
| `rewind` | `bool` | Whether to rewind state after reaching end |

Sources: [include/zenkit/vobs/MovableObject.hh:61-84](), [src/vobs/MovableObject.cc:45-71]()

### Concrete Interactive Types

#### VContainer

Chests, boxes, and other storage containers.

**Class Definition**: [include/zenkit/vobs/MovableObject.hh:86-124]()

```mermaid
graph TB
    Player["Player"] -->|"Use"| VContainer
    VContainer --> Check{"Check<br/>Conditions"}
    Check -->|"locked == true"| Locked["Play sfx_use_locked<br/>Display pick_string"]
    Check -->|"!locked && has_key"| Unlock["Unlock<br/>Play sfx_unlock"]
    Check -->|"!locked"| Open["Open Container"]
    Open --> Inventory["Display Inventory<br/>contents items"]
    
    VContainer -->|"OnTrigger"| Script["condition_function<br/>on_state_change_function"]
```

**Properties**:
- `locked` (`bool`): Whether container is locked
- `key` (`std::string`): Item instance required to unlock
- `pick_string` (`std::string`): Lockpicking difficulty/description
- `contents` (`std::string`): Script defining initial contents

**Save Game State**:
- `s_items` (`std::vector<std::shared_ptr<VItem>>`): Current inventory contents

Sources: [include/zenkit/vobs/MovableObject.hh:86-124](), [src/vobs/MovableObject.cc:73-114]()

#### VDoor

Doors with lock mechanics.

**Class Definition**: [include/zenkit/vobs/MovableObject.hh:126-145]()

**Properties**:
- `locked` (`bool`): Whether door is locked
- `key` (`std::string`): Item instance required to unlock
- `pick_string` (`std::string`): Lockpicking difficulty/description

**Behavior**: Doors typically use their visual's animation for opening/closing. State transitions trigger `on_state_change_function`.

Sources: [include/zenkit/vobs/MovableObject.hh:126-145](), [src/vobs/MovableObject.cc:116-136]()

#### VFire

Campfires and torches that can be lit/extinguished.

**Class Definition**: [include/zenkit/vobs/MovableObject.hh:152-171]()

**Properties**:
- `slot` (`std::string`): Attachment slot for fire effect
- `vob_tree` (`std::string`): VObject tree to activate when lit

**Behavior**: State changes toggle particle effects and light sources defined in `vob_tree`.

Sources: [include/zenkit/vobs/MovableObject.hh:152-171](), [src/vobs/MovableObject.cc:142-160]()

#### VBed

Beds and sleeping locations.

**Class Definition**: [include/zenkit/vobs/MovableObject.hh:147-150]()

**Behavior**: Uses state machine to manage sleeping/waking animations and time passage.

Sources: [include/zenkit/vobs/MovableObject.hh:147-150](), [src/vobs/MovableObject.cc:138-140]()

## Advanced Trigger Mechanics

### VTouchDamage

Applies damage to colliding entities.

**Class Definition**: [include/zenkit/vobs/Misc.hh:336-404]()

**Damage Types** (boolean flags):
- `barrier`: Barrier damage
- `blunt`: Blunt weapon damage
- `edge`: Sharp weapon damage
- `fire`: Fire damage
- `fly`: Knockout damage
- `magic`: Magic damage
- `point`: Projectile damage (bows/crossbows)
- `fall`: Fall damage

**Collision Detection** (`TouchCollisionType`):
- `NONE`: Disabled
- `BOX`: Scale VObject bbox by `volume_scale`, test collision
- `POINT`: Test if colliding object bbox contains VObject center point

**Properties**:
- `damage` (`float`): Damage amount per tick
- `repeat_delay_sec` (`float`): Delay between damage ticks (0 = once)
- `volume_scale` (`float`): Scale factor for collision detection
- `collision` (`TouchCollisionType`): Collision detection method

Sources: [include/zenkit/vobs/Misc.hh:336-404]()

### VEarthquake

Creates screen shake camera effect.

**Class Definition**: [include/zenkit/vobs/Misc.hh:411-439]()

**Properties**:
- `radius` (`float`): Effect radius
- `duration` (`float`): Duration in seconds
- `amplitude` (`Vec3`): Shake intensity per axis

**Behavior**: Activated by `OnTrigger` event. Shakes camera for entities within `radius` for `duration` seconds.

Sources: [include/zenkit/vobs/Misc.hh:411-439]()

## Complete Trigger and Interactive Type Hierarchy

```mermaid
graph TB
    VirtualObject["VirtualObject<br/>Base class"]
    
    VTrigger["VTrigger<br/>Event filtering & relay"]
    VirtualObject --> VTrigger
    
    VMover["VMover<br/>Animated movement"]
    VTrigger --> VMover
    
    VTriggerList["VTriggerList<br/>Multi-target relay"]
    VTrigger --> VTriggerList
    
    VTriggerScript["VTriggerScript<br/>Script execution"]
    VTrigger --> VTriggerScript
    
    VTriggerChangeLevel["VTriggerChangeLevel<br/>Level transitions"]
    VTrigger --> VTriggerChangeLevel
    
    VCutsceneTrigger["VCutsceneTrigger<br/>Cutscene activation"]
    VTrigger --> VCutsceneTrigger
    
    VTriggerWorldStart["VTriggerWorldStart<br/>World start events"]
    VirtualObject --> VTriggerWorldStart
    
    VTriggerUntouch["VTriggerUntouch<br/>Exit detection"]
    VirtualObject --> VTriggerUntouch
    
    VMessageFilter["VMessageFilter<br/>Event transformation"]
    VirtualObject --> VMessageFilter
    
    VCodeMaster["VCodeMaster<br/>Slave coordination"]
    VirtualObject --> VCodeMaster
    
    VMoverController["VMoverController<br/>Mover control"]
    VirtualObject --> VMoverController
    
    VTouchDamage["VTouchDamage<br/>Collision damage"]
    VirtualObject --> VTouchDamage
    
    VEarthquake["VEarthquake<br/>Screen shake"]
    VirtualObject --> VEarthquake
    
    VMovableObject["VMovableObject<br/>Movable base"]
    VirtualObject --> VMovableObject
    
    VInteractiveObject["VInteractiveObject<br/>Interactive base"]
    VMovableObject --> VInteractiveObject
    
    VContainer["VContainer<br/>Storage"]
    VInteractiveObject --> VContainer
    
    VDoor["VDoor<br/>Doors"]
    VInteractiveObject --> VDoor
    
    VFire["VFire<br/>Fires"]
    VInteractiveObject --> VFire
    
    VBed["VBed<br/>Beds"]
    VInteractiveObject --> VBed
```

Sources: [include/zenkit/vobs/Trigger.hh](), [include/zenkit/vobs/Misc.hh](), [include/zenkit/vobs/MovableObject.hh]()

## Implementation Notes

### Loading and Saving

All trigger and interactive object types implement the `Object` serialization interface:

```cpp
void load(ReadArchive& r, GameVersion version) override;
void save(WriteArchive& w, GameVersion version) const override;
uint16_t get_version_identifier(GameVersion game) const override;
```

**Loading Implementation**: [src/vobs/Trigger.cc:7-323](), [src/vobs/MovableObject.cc:7-161]()

**Key Considerations**:
1. Save games contain additional runtime state variables prefixed with `s_`
2. Gothic 2 may have additional properties not present in Gothic 1
3. Flags are often stored as bitfields requiring manual bit extraction
4. Child VObjects are parsed recursively through the VOB tree system

Sources: [src/vobs/Trigger.cc](), [src/vobs/MovableObject.cc]()

### Flags and Bitfields

Many trigger properties are serialized as packed bitfields:

**VTrigger Flags** [src/vobs/Trigger.cc:14-29]():
```cpp
// flags byte
start_enabled = flags & 1;
send_untrigger = (flags & 4) >> 2;

// filter_flags byte  
react_to_on_trigger = filter_flags & 1;
react_to_on_touch = (filter_flags & 2) >> 1;
react_to_on_damage = (filter_flags & 4) >> 2;
respond_to_object = (filter_flags & 8) >> 3;
respond_to_pc = (filter_flags & 16) >> 4;
respond_to_npc = (filter_flags & 32) >> 5;
```

Sources: [src/vobs/Trigger.cc:14-29]()

### Enumerations

Trigger and interactive systems use several enumerations for behavior configuration:

**Defined Enums**:
- `MessageFilterAction` [include/zenkit/vobs/Misc.hh:16-31]()
- `MoverMessageType` [include/zenkit/vobs/Misc.hh:33-44]()
- `TouchCollisionType` [include/zenkit/vobs/Misc.hh:47-70]()
- `MoverBehavior` [include/zenkit/vobs/Trigger.hh:17-44]()
- `MoverLerpType` [include/zenkit/vobs/Trigger.hh:46-53]()
- `MoverSpeedType` [include/zenkit/vobs/Trigger.hh:55-72]()
- `TriggerBatchMode` [include/zenkit/vobs/Trigger.hh:74-83]()

Sources: [include/zenkit/vobs/Misc.hh:16-70](), [include/zenkit/vobs/Trigger.hh:17-83]()

---

