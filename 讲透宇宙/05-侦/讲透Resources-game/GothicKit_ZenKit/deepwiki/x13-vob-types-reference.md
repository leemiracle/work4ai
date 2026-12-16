<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page VOB Types Reference · fetched 2026-11-16 -->

# VOB Types Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/vobs/Camera.hh](include/zenkit/vobs/Camera.hh)
- [include/zenkit/vobs/Light.hh](include/zenkit/vobs/Light.hh)
- [include/zenkit/vobs/Misc.hh](include/zenkit/vobs/Misc.hh)
- [include/zenkit/vobs/Trigger.hh](include/zenkit/vobs/Trigger.hh)
- [include/zenkit/vobs/VirtualObject.hh](include/zenkit/vobs/VirtualObject.hh)
- [include/zenkit/vobs/Zone.hh](include/zenkit/vobs/Zone.hh)
- [mkdocs.yml](mkdocs.yml)
- [src/vobs/Light.cc](src/vobs/Light.cc)
- [src/vobs/Misc.cc](src/vobs/Misc.cc)
- [src/vobs/Trigger.cc](src/vobs/Trigger.cc)
- [src/vobs/VirtualObject.cc](src/vobs/VirtualObject.cc)

</details>



This page provides a comprehensive reference of all Virtual Object (VOB) types supported by ZenKit. For an overview of the VOB system architecture and composition model, see [VOB System Overview](#3.2.1). For specialized information about trigger-based VOBs and interactive objects, see [Triggers and Interactive Objects](#3.2.3).

## Overview

ZenKit supports over 40 specialized VOB types that represent different entities in Gothic game worlds. All VOB types inherit from `VirtualObject` and extend it with type-specific properties and behaviors. VOB types are identified by the `ObjectType` enumeration during serialization and by C++ class types in the API.

Sources: [include/zenkit/vobs/VirtualObject.hh:245-293]()

## VOB Type Hierarchy

The following diagram shows the complete class hierarchy of all VOB types in ZenKit:

```mermaid
graph TB
    VirtualObject["VirtualObject<br/>(base class)"]
    
    subgraph "Simple VOBs"
        VSpot["VSpot<br/>Position marker"]
        VStair["VStair<br/>Staircase marker"]
        VStartpoint["VStartpoint<br/>Player spawn"]
    end
    
    subgraph "Static/Decorative"
        VAnimate["VAnimate<br/>Animated decoration"]
        VItem["VItem<br/>Pickable items"]
        VLensFlare["VLensFlare<br/>Lens flare effect"]
        VParticleEffectController["VParticleEffectController<br/>Particle systems"]
        VScreenEffect["VScreenEffect<br/>Post-processing effects"]
    end
    
    subgraph "Triggers"
        VTrigger["VTrigger<br/>(base trigger)"]
        VTriggerList["VTriggerList<br/>Multiple targets"]
        VTriggerScript["VTriggerScript<br/>Script execution"]
        VTriggerChangeLevel["VTriggerChangeLevel<br/>Level transition"]
        VCutsceneTrigger["VCutsceneTrigger<br/>Cutscene start"]
        VTriggerWorldStart["VTriggerWorldStart<br/>World start event"]
        VTriggerUntouch["VTriggerUntouch<br/>Untouch detection"]
        VMover["VMover<br/>Moving platforms"]
    end
    
    subgraph "Interactive Objects"
        VMovableObject["VMovableObject<br/>(base interactive)"]
        VInteractiveObject["VInteractiveObject"]
        VContainer["VContainer<br/>Chests, boxes"]
        VDoor["VDoor<br/>Doors"]
        VFire["VFire<br/>Campfires"]
    end
    
    subgraph "Control/Logic"
        VMessageFilter["VMessageFilter<br/>Event transformer"]
        VCodeMaster["VCodeMaster<br/>Combination lock"]
        VMoverController["VMoverController<br/>Mover control"]
        VTouchDamage["VTouchDamage<br/>Damage zones"]
        VEarthquake["VEarthquake<br/>Screen shake"]
    end
    
    subgraph "NPCs"
        VNpc["VNpc<br/>Full NPC data"]
    end
    
    subgraph "Environment"
        VLight["VLight<br/>Light sources"]
        VSound["VSound<br/>Sound emitters"]
        VSoundDaytime["VSoundDaytime<br/>Time-based sound"]
        VZoneMusic["VZoneMusic<br/>Music zones"]
        VZoneMusicDefault["VZoneMusicDefault"]
        VZoneFog["VZoneFog<br/>Fog zones"]
        VZoneFogDefault["VZoneFogDefault"]
        VZoneFarPlane["VZoneFarPlane<br/>Far plane zones"]
        VZoneFarPlaneDefault["VZoneFarPlaneDefault"]
    end
    
    subgraph "Camera"
        VCutsceneCamera["VCutsceneCamera<br/>Camera paths"]
        VCameraTrajectoryFrame["VCameraTrajectoryFrame<br/>Keyframes"]
    end
    
    VirtualObject --> VSpot
    VirtualObject --> VStair
    VirtualObject --> VStartpoint
    VirtualObject --> VAnimate
    VirtualObject --> VItem
    VirtualObject --> VLensFlare
    VirtualObject --> VParticleEffectController
    VirtualObject --> VScreenEffect
    VirtualObject --> VTrigger
    VirtualObject --> VMovableObject
    VirtualObject --> VMessageFilter
    VirtualObject --> VCodeMaster
    VirtualObject --> VMoverController
    VirtualObject --> VTouchDamage
    VirtualObject --> VEarthquake
    VirtualObject --> VNpc
    VirtualObject --> VLight
    VirtualObject --> VSound
    VirtualObject --> VZoneMusic
    VirtualObject --> VZoneFog
    VirtualObject --> VZoneFarPlane
    VirtualObject --> VCutsceneCamera
    VirtualObject --> VCameraTrajectoryFrame
    VirtualObject --> VTriggerWorldStart
    VirtualObject --> VTriggerUntouch
    
    VTrigger --> VTriggerList
    VTrigger --> VTriggerScript
    VTrigger --> VTriggerChangeLevel
    VTrigger --> VCutsceneTrigger
    VTrigger --> VMover
    
    VMovableObject --> VInteractiveObject
    VInteractiveObject --> VContainer
    VInteractiveObject --> VDoor
    VInteractiveObject --> VFire
    
    VSound --> VSoundDaytime
    VZoneMusic --> VZoneMusicDefault
    VZoneFog --> VZoneFogDefault
    VZoneFarPlane --> VZoneFarPlaneDefault
```

Sources: [include/zenkit/vobs/VirtualObject.hh:245-293](), [include/zenkit/vobs/Misc.hh](), [include/zenkit/vobs/Trigger.hh](), [include/zenkit/vobs/Light.hh](), [include/zenkit/vobs/Zone.hh](), [include/zenkit/vobs/Camera.hh]()

## ObjectType to Class Mapping

The following table maps `ObjectType` enumeration values to their corresponding C++ classes:

| ObjectType | C++ Class | Category | Description |
|------------|-----------|----------|-------------|
| `zCVob` | `VirtualObject` | Base | Base class for all VOBs |
| `zCVobLevelCompo` | N/A | Structural | VOB grouping container |
| `oCItem` | `VItem` | Static | Pickable world items |
| `oCNpc` | `VNpc` | Dynamic | Non-player characters |
| `zCMoverController` | `VMoverController` | Control | Controls mover VOBs |
| `zCVobScreenFX` | `VScreenEffect` | Visual | Screen effects |
| `zCVobStair` | `VStair` | Marker | Staircase marker (G1 only) |
| `zCPFXController` | `VParticleEffectController` | Visual | Particle effects |
| `zCVobAnimate` | `VAnimate` | Static | Animated decoration |
| `zCVobLensFlare` | `VLensFlare` | Visual | Lens flare effects |
| `zCVobLight` | `VLight` | Environment | Light sources |
| `zCVobSpot` | `VSpot` | Marker | Position marker |
| `zCVobStartpoint` | `VStartpoint` | Marker | Player spawn point |
| `zCMessageFilter` | `VMessageFilter` | Control | Event transformer |
| `zCCodeMaster` | `VCodeMaster` | Control | Combination lock logic |
| `zCTriggerWorldStart` | `VTriggerWorldStart` | Trigger | World start trigger |
| `zCCSCamera` | `VCutsceneCamera` | Camera | Cutscene camera |
| `zCCamTrj_KeyFrame` | `VCameraTrajectoryFrame` | Camera | Camera keyframe |
| `oCTouchDamage` | `VTouchDamage` | Control | Damage zones |
| `zCTriggerUntouch` | `VTriggerUntouch` | Trigger | Untouch trigger |
| `zCEarthquake` | `VEarthquake` | Control | Screen shake effect |
| `oCMOB` | N/A | Interactive | Base for movable objects |
| `oCMobInter` | `VInteractiveObject` | Interactive | Base for interactive objects |
| `oCMobBed` | N/A | Interactive | Bed (sleep) |
| `oCMobFire` | `VFire` | Interactive | Campfire |
| `oCMobLadder` | N/A | Interactive | Ladder |
| `oCMobSwitch` | N/A | Interactive | Switch/button |
| `oCMobWheel` | N/A | Interactive | Grindstone |
| `oCMobContainer` | `VContainer` | Interactive | Chest/container |
| `oCMobDoor` | `VDoor` | Interactive | Door |
| `zCTrigger` | `VTrigger` | Trigger | Base trigger |
| `zCTriggerList` | `VTriggerList` | Trigger | Multi-target trigger |
| `oCTriggerScript` | `VTriggerScript` | Trigger | Script trigger |
| `oCTriggerChangeLevel` | `VTriggerChangeLevel` | Trigger | Level change trigger |
| `oCCSTrigger` | `VCutsceneTrigger` | Trigger | Cutscene trigger |
| `zCMover` | `VMover` | Trigger | Moving platform |
| `zCVobSound` | `VSound` | Environment | Sound emitter |
| `zCVobSoundDaytime` | `VSoundDaytime` | Environment | Time-based sound |
| `oCZoneMusic` | `VZoneMusic` | Environment | Music zone |
| `oCZoneMusicDefault` | `VZoneMusicDefault` | Environment | Default music |
| `zCZoneZFog` | `VZoneFog` | Environment | Fog zone |
| `zCZoneZFogDefault` | `VZoneFogDefault` | Environment | Default fog |
| `zCZoneVobFarPlane` | `VZoneFarPlane` | Environment | Far plane zone |
| `zCZoneVobFarPlaneDefault` | `VZoneFarPlaneDefault` | Environment | Default far plane |

Sources: [include/zenkit/vobs/VirtualObject.hh:245-293]()

## VOB Categories

### Base and Marker VOBs

#### VirtualObject
Base class for all VOBs. Contains fundamental spatial properties (`position`, `rotation`, `bbox`), visual attachment (`visual`), physics state (`rigid_body`), and rendering properties (`show_visual`, `cd_static`, `cd_dynamic`).

**Key Properties:**
- `position` (Vec3): Position in world space
- `rotation` (Mat3): Rotation matrix
- `bbox` (AxisAlignedBoundingBox): Bounding box
- `visual` (shared_ptr<Visual>): Attached visual
- `vob_name` (string): VOB name for identification
- `children` (vector): Child VOBs

**Implementation:** [include/zenkit/vobs/VirtualObject.hh:308-487]()

#### VSpot
Simple position and orientation marker. Used in scripts to reference locations without visible representation.

**Implementation:** [include/zenkit/vobs/VirtualObject.hh:495-497]()

#### VStair
Marks staircases for NPC pathfinding. Gothic I only.

**Implementation:** [include/zenkit/vobs/VirtualObject.hh:506-508]()

#### VStartpoint
Defines player spawn location when entering the world.

**Implementation:** [include/zenkit/vobs/VirtualObject.hh:515-517]()

Sources: [include/zenkit/vobs/VirtualObject.hh:308-517]()

### Static and Decorative VOBs

#### VAnimate
Animated decoration using morph mesh or model skeletal animation. Can be started/stopped via `OnTrigger`/`OnUntrigger` events.

**Key Properties:**
- `start_on` (bool): Auto-start animation on level load
- `s_is_running` (bool): Current animation state (save-game)

**Implementation:** [include/zenkit/vobs/Misc.hh:78-99](), [src/vobs/Misc.cc:11-33]()

#### VItem
Represents pickable items in the world. Linked to Daedalus script instances.

**Key Properties:**
- `instance` (string): Script instance name
- `s_amount` (int): Item quantity (save-game)
- `s_flags` (int): Item state flags (save-game)

**Implementation:** [include/zenkit/vobs/Misc.hh:107-131](), [src/vobs/Misc.cc:35-62]()

#### VLensFlare
Visual lens flare effect. References preset from `Lensflare.zen`.

**Key Properties:**
- `fx` (string): Lens flare effect name

**Implementation:** [include/zenkit/vobs/Misc.hh:135-158](), [src/vobs/Misc.cc:64-80]()

#### VParticleEffectController
Particle system controller. Can be activated/deactivated via trigger events.

**Key Properties:**
- `pfx_name` (string): Particle effect name (`.ZEN` file)
- `kill_when_done` (bool): Disable after single run
- `initially_running` (bool): Auto-start on level load

**Implementation:** [include/zenkit/vobs/Misc.hh:165-195](), [src/vobs/Misc.cc:82-98]()

#### VScreenEffect
Post-processing screen effects (FOV changes, black bars, etc.).

**Implementation:** [include/zenkit/vobs/Misc.hh:607-619](), [src/vobs/Misc.cc:601-627]()

Sources: [include/zenkit/vobs/Misc.hh:78-619](), [src/vobs/Misc.cc:11-627]()

### Trigger VOBs

All trigger VOBs inherit from `VTrigger`, which provides event filtering and processing capabilities. See [Triggers and Interactive Objects](#3.2.3) for detailed documentation.

#### VTrigger
Base trigger that filters and processes `OnTrigger`, `OnDamage`, and `OnTouch` events.

**Key Properties:**
- `target` (string): Target VOB name for events
- `start_enabled` (bool): Initial enabled state
- `send_untrigger` (bool): Send `OnUntrigger` events
- `react_to_on_trigger`, `react_to_on_touch`, `react_to_on_damage` (bool): Event filters
- `respond_to_object`, `respond_to_pc`, `respond_to_npc` (bool): Source filters
- `max_activation_count` (int32): Activation limit (-1 = infinite)
- `retrigger_delay_sec` (float): Cooldown between activations
- `fire_delay_sec` (float): Delay before sending event

**Implementation:** [include/zenkit/vobs/Trigger.hh:95-194](), [src/vobs/Trigger.cc:7-71]()

#### VTriggerList
Sends events to multiple targets with individual delays.

**Key Properties:**
- `mode` (TriggerBatchMode): ALL, NEXT, or RANDOM
- `targets` (vector<Target>): List of target names and delays

**Implementation:** [include/zenkit/vobs/Trigger.hh:340-382](), [src/vobs/Trigger.cc:195-237]()

#### VTriggerScript
Calls Daedalus script function when activated.

**Key Properties:**
- `function` (string): Script function name to call

**Implementation:** [include/zenkit/vobs/Trigger.hh:387-407](), [src/vobs/Trigger.cc:239-255]()

#### VTriggerChangeLevel
Triggers level transition.

**Key Properties:**
- `level_name` (string): Target level file (with extension)
- `start_vob` (string): Spawn VOB name in new level

**Implementation:** [include/zenkit/vobs/Trigger.hh:412-437](), [src/vobs/Trigger.cc:257-275]()

#### VCutsceneTrigger
Starts cutscene. Target must be cutscene name (no extension).

**Implementation:** [include/zenkit/vobs/Trigger.hh:202-206](), [src/vobs/Trigger.cc:73-75]()

#### VTriggerWorldStart
Fires `OnTrigger` when world loads.

**Key Properties:**
- `target` (string): Target VOB name
- `fire_once` (bool): Fire only on first world load

**Implementation:** [include/zenkit/vobs/Trigger.hh:441-468](), [src/vobs/Trigger.cc:277-305]()

#### VTriggerUntouch
Fires when objects leave bounding box.

**Key Properties:**
- `target` (string): Target VOB name

**Implementation:** [include/zenkit/vobs/Trigger.hh:473-493](), [src/vobs/Trigger.cc:307-323]()

#### VMover
Moving platform with keyframe animation or visual animation.

**Key Properties:**
- `behavior` (MoverBehavior): TOGGLE, TRIGGER_CONTROL, OPEN_TIME, LOOP, or SINGLE_KEYS
- `keyframes` (vector<AnimationSample>): Position/rotation keyframes
- `speed` (float): Movement speed
- `lerp_mode` (MoverLerpType): LINEAR or CURVE interpolation
- `speed_mode` (MoverSpeedType): Acceleration/deceleration profile
- `sfx_open_start`, `sfx_open_end`, `sfx_transitioning`, etc. (string): Sound effects

**Implementation:** [include/zenkit/vobs/Trigger.hh:230-336](), [src/vobs/Trigger.cc:77-193]()

Sources: [include/zenkit/vobs/Trigger.hh](), [src/vobs/Trigger.cc]()

### Control and Logic VOBs

#### VMessageFilter
Transforms `OnTrigger`/`OnUntrigger` events before forwarding.

**Key Properties:**
- `target` (string): Forwarding target
- `on_trigger` (MessageFilterAction): Transformation for `OnTrigger`
- `on_untrigger` (MessageFilterAction): Transformation for `OnUntrigger`

**Actions:** NONE, TRIGGER, UNTRIGGER, ENABLE, DISABLE, TOGGLE

**Implementation:** [include/zenkit/vobs/Misc.hh:200-233](), [src/vobs/Misc.cc:100-120]()

#### VCodeMaster
Combination lock that tracks slave activation order.

**Key Properties:**
- `target` (string): Target on success
- `ordered` (bool): Order matters
- `first_false_is_failure` (bool): Fail immediately on wrong order
- `failure_target` (string): Target on failure
- `untriggered_cancels` (bool): Allow deactivation
- `slaves` (vector<string>): Slave VOB names

**Implementation:** [include/zenkit/vobs/Misc.hh:242-294](), [src/vobs/Misc.cc:122-170]()

#### VMoverController
Controls `VMover` objects with MoverBehavior::SINGLE_KEYS.

**Key Properties:**
- `target` (string): Mover VOB name
- `message` (MoverMessageType): FIXED_DIRECT, FIXED_ORDER, NEXT, or PREVIOUS
- `key` (int32): Target keyframe index

**Implementation:** [include/zenkit/vobs/Misc.hh:303-332](), [src/vobs/Misc.cc:172-192]()

#### VTouchDamage
Applies damage to colliding objects.

**Key Properties:**
- `damage` (float): Damage amount
- `barrier`, `blunt`, `edge`, `fire`, `fly`, `magic`, `point`, `fall` (bool): Damage types
- `repeat_delay_sec` (float): Continuous damage interval (0 = once)
- `volume_scale` (float): Collision volume scale
- `collision` (TouchCollisionType): NONE, BOX, or POINT

**Implementation:** [include/zenkit/vobs/Misc.hh:336-404](), [src/vobs/Misc.cc:194-232]()

#### VEarthquake
Camera shake effect.

**Key Properties:**
- `radius` (float): Effect radius
- `duration` (float): Duration in seconds
- `amplitude` (Vec3): Shake amplitude

**Implementation:** [include/zenkit/vobs/Misc.hh:411-439](), [src/vobs/Misc.cc:234-254]()

Sources: [include/zenkit/vobs/Misc.hh:200-439](), [src/vobs/Misc.cc:100-254]()

### NPC VOB

#### VNpc
Full NPC with AI, inventory, and script integration. Most complex VOB type.

**Key Subsystems:**
- **Attributes:** Health, mana, strength, dexterity (8 attributes)
- **Inventory:** Items and equipment slots
- **AI State:** Current and next AI states, routines
- **Talents:** Skill levels
- **News System:** NPC reputation and gossip
- **Protection:** Damage resistances (8 types)

**Key Properties:**
- `npc_instance` (string): Script instance name
- `model_scale` (Vec3): Model scaling
- `overlays` (vector<string>): Model overlays (armor, etc.)
- `guild`, `level`, `xp` (int): Character stats
- `talents` (vector<shared_ptr<Talent>>): Skill data
- `items` (vector<shared_ptr<VItem>>): Inventory items
- `slots` (vector<unique_ptr<Slot>>): Equipment slots
- `attributes[8]` (int): Attribute values
- `protection[8]` (int): Damage protection values
- `aivar[100]` (int): Script variables
- `news` (vector<unique_ptr<News>>): News/reputation data
- `current_state_name`, `next_state_name` (string): AI state names
- `carry_vob`, `enemy` (shared_ptr<VirtualObject>): Referenced VOBs

**Implementation:** [include/zenkit/vobs/Misc.hh:441-599](), [src/vobs/Misc.cc:256-599]()

Sources: [include/zenkit/vobs/Misc.hh:441-599](), [src/vobs/Misc.cc:256-599]()

### Environment VOBs

#### VLight
Point or spot light source with optional animation.

**Key Properties:**
- `light_type` (LightType): POINT or SPOT
- `range` (float): Light range
- `color` (Color): Light color (RGBA)
- `cone_angle` (float): Spot cone angle (spots only)
- `is_static` (bool): Baked into lightmaps
- `quality` (LightQuality): HIGH, MEDIUM, or LOW
- `on` (bool): Dynamic light state
- `range_animation_scale` (vector<float>): Range keyframes
- `range_animation_fps` (float): Range animation speed
- `color_animation_list` (vector<Color>): Color keyframes
- `color_animation_fps` (float): Color animation speed

**Implementation:** [include/zenkit/vobs/Light.hh:161-177](), [src/vobs/Light.cc:126-143]()

#### VSound
Audio source.

**Note:** Full sound VOB types not yet documented in provided files. Type exists in ObjectType enum.

**Type:** [include/zenkit/vobs/VirtualObject.hh:283-284]()

#### VZoneMusic
Music zone with priority-based selection.

**Key Properties:**
- `enabled` (bool): Initial enabled state
- `priority` (int32): Zone priority (higher = higher priority)
- `ellipsoid` (bool): Zone shape
- `reverb` (float): Reverb level
- `volume` (float): Volume level
- `loop` (bool): Loop music

**Implementation:** [include/zenkit/vobs/Zone.hh:20-69](), [src/vobs/Zone.cc:6-44]()

#### VZoneMusicDefault
Default music when outside all music zones. Inherits from `VZoneMusic`.

**Implementation:** [include/zenkit/vobs/Zone.hh:73-75]()

#### VZoneFog
Fog zone definition.

**Key Properties:**
- `range_center` (float): Fog range center
- `inner_range_percentage` (float): Inner range percentage
- `color` (Color): Fog color
- `fade_out_sky` (bool): Fade sky
- `override_color` (bool): Override existing fog color

**Implementation:** [include/zenkit/vobs/Zone.hh:100-119](), [src/vobs/Zone.cc:46-66]()

#### VZoneFogDefault
Default fog settings. Inherits from `VZoneFog`.

**Implementation:** [include/zenkit/vobs/Zone.hh:121-123]()

#### VZoneFarPlane
Far plane (draw distance) zone.

**Key Properties:**
- `vob_far_plane_z` (float): Far plane distance
- `inner_range_percentage` (float): Inner range percentage

**Implementation:** [include/zenkit/vobs/Zone.hh:78-93](), [src/vobs/Zone.cc:68-82]()

#### VZoneFarPlaneDefault
Default far plane settings. Inherits from `VZoneFarPlane`.

**Implementation:** [include/zenkit/vobs/Zone.hh:95-97]()

Sources: [include/zenkit/vobs/Light.hh](), [src/vobs/Light.cc](), [include/zenkit/vobs/Zone.hh](), [src/vobs/Zone.cc]()

### Camera VOBs

#### VCutsceneCamera
Defines camera movement during cutscenes using keyframe animation.

**Key Properties:**
- `trajectory_for` (CameraCoordinateReference): WORLD or OBJECT coordinates for camera path
- `target_trajectory_for` (CameraCoordinateReference): Coordinate system for target path
- `loop_mode` (CameraLoop): NONE, RESTART, or PINGPONG
- `lerp_mode` (CameraLerpType): Orientation calculation method
- `total_duration` (float): Animation duration in seconds
- `auto_focus_vob` (string): Auto-focus target VOB name
- `auto_player_movable` (bool): Allow player movement during cutscene
- `trajectory_frames` (vector<shared_ptr<VCameraTrajectoryFrame>>): Camera position keyframes
- `target_frames` (vector<shared_ptr<VCameraTrajectoryFrame>>): Camera target keyframes

**Implementation:** [include/zenkit/vobs/Camera.hh:194-302](), [src/vobs/Camera.cc:60-137]()

#### VCameraTrajectoryFrame
Individual camera keyframe for position or target trajectory.

**Key Properties:**
- `time` (float): Keyframe time
- `roll_angle` (float): Z-axis rotation angle
- `fov_scale` (float): Field of view scaling
- `motion_type` (CameraMotion): Movement interpolation type
- `motion_type_fov`, `motion_type_roll` (CameraMotion): FOV/roll interpolation
- `tension`, `cam_bias`, `continuity` (float): Spline curve parameters
- `time_scale` (float): Time scaling
- `original_pose` (Mat4): Original transformation matrix

**Motion Types:** UNDEFINED, SMOOTH, LINEAR, STEP, SLOW, FAST, CUSTOM

**Implementation:** [include/zenkit/vobs/Camera.hh:120-190](), [src/vobs/Camera.cc:5-58]()

Sources: [include/zenkit/vobs/Camera.hh](), [src/vobs/Camera.cc]()

## VOB Type to File Location Mapping

The following diagram shows which header files define which VOB types:

```mermaid
graph LR
    subgraph "Header Files"
        VirtualObjectHh["include/zenkit/vobs/<br/>VirtualObject.hh"]
        MiscHh["include/zenkit/vobs/<br/>Misc.hh"]
        TriggerHh["include/zenkit/vobs/<br/>Trigger.hh"]
        LightHh["include/zenkit/vobs/<br/>Light.hh"]
        ZoneHh["include/zenkit/vobs/<br/>Zone.hh"]
        CameraHh["include/zenkit/vobs/<br/>Camera.hh"]
        InteractiveHh["include/zenkit/vobs/<br/>MovableObject.hh"]
        SoundHh["include/zenkit/vobs/<br/>Sound.hh"]
    end
    
    subgraph "Base Types"
        VirtualObject["VirtualObject"]
        VSpot["VSpot"]
        VStair["VStair"]
        VStartpoint["VStartpoint"]
    end
    
    subgraph "Static Types"
        VAnimate["VAnimate"]
        VItem["VItem"]
        VLensFlare["VLensFlare"]
        VParticleEffectController["VParticleEffectController"]
        VScreenEffect["VScreenEffect"]
    end
    
    subgraph "Logic Types"
        VMessageFilter["VMessageFilter"]
        VCodeMaster["VCodeMaster"]
        VMoverController["VMoverController"]
        VTouchDamage["VTouchDamage"]
        VEarthquake["VEarthquake"]
        VNpc["VNpc"]
    end
    
    subgraph "Trigger Types"
        VTrigger["VTrigger"]
        VTriggerList["VTriggerList"]
        VTriggerScript["VTriggerScript"]
        VTriggerChangeLevel["VTriggerChangeLevel"]
        VCutsceneTrigger["VCutsceneTrigger"]
        VMover["VMover"]
        VTriggerWorldStart["VTriggerWorldStart"]
        VTriggerUntouch["VTriggerUntouch"]
    end
    
    VirtualObjectHh --> VirtualObject
    VirtualObjectHh --> VSpot
    VirtualObjectHh --> VStair
    VirtualObjectHh --> VStartpoint
    
    MiscHh --> VAnimate
    MiscHh --> VItem
    MiscHh --> VLensFlare
    MiscHh --> VParticleEffectController
    MiscHh --> VScreenEffect
    MiscHh --> VMessageFilter
    MiscHh --> VCodeMaster
    MiscHh --> VMoverController
    MiscHh --> VTouchDamage
    MiscHh --> VEarthquake
    MiscHh --> VNpc
    
    TriggerHh --> VTrigger
    TriggerHh --> VTriggerList
    TriggerHh --> VTriggerScript
    TriggerHh --> VTriggerChangeLevel
    TriggerHh --> VCutsceneTrigger
    TriggerHh --> VMover
    TriggerHh --> VTriggerWorldStart
    TriggerHh --> VTriggerUntouch
    
    LightHh --> VLight["VLight"]
    ZoneHh --> VZones["VZoneMusic<br/>VZoneFog<br/>VZoneFarPlane<br/>and Default variants"]
    CameraHh --> VCamera["VCutsceneCamera<br/>VCameraTrajectoryFrame"]
```

Sources: [include/zenkit/vobs/VirtualObject.hh](), [include/zenkit/vobs/Misc.hh](), [include/zenkit/vobs/Trigger.hh](), [include/zenkit/vobs/Light.hh](), [include/zenkit/vobs/Zone.hh](), [include/zenkit/vobs/Camera.hh]()

## Loading and Saving

All VOB types implement the following methods from the `Object` base class:

- `void load(ReadArchive& r, GameVersion version)` - Loads VOB from archive
- `void save(WriteArchive& w, GameVersion version) const` - Saves VOB to archive
- `uint16_t get_version_identifier(GameVersion game) const` - Returns version identifier for serialization

VOBs are automatically loaded when parsing world files (`.ZEN`). The archive system uses `ObjectType` to determine which class to instantiate.

**Example loading flow:**
1. Archive encounters VOB object with `ObjectType::oCItem`
2. Archive instantiates `VItem` class
3. Calls `VItem::load(archive, version)`
4. `VItem::load()` calls `VirtualObject::load()` for base properties
5. `VItem::load()` reads item-specific properties

Sources: [include/zenkit/Object.hh](), [src/vobs/VirtualObject.cc:61-201]()

## Save-Game Extensions

Many VOB types contain additional properties that are only serialized in save-game archives. These are typically prefixed with `s_` and represent runtime state:

- `VAnimate::s_is_running` - Animation running state
- `VItem::s_amount`, `VItem::s_flags` - Item quantity and flags
- `VTrigger::s_next_time_triggerable` - Next trigger time
- `VTrigger::s_count_can_be_activated` - Remaining activation count
- `VMover::s_act_keyframe` - Current keyframe index
- `VNpc` - Extensive save-game state for AI, inventory, slots

Save-game mode is detected via `ReadArchive::is_save_game()` and `WriteArchive::is_save_game()`.

Sources: [include/zenkit/vobs/Misc.hh](), [include/zenkit/vobs/Trigger.hh](), [src/vobs/VirtualObject.cc:191-200]()

## Version Differences

Some VOB types have properties that only exist in Gothic II:

**Gothic II Only:**
- `VirtualObject::anim_mode`, `anim_strength`, `far_clip_scale` - Wind animation (G2)
- `VirtualObject::bias`, `ambient` - Rendering properties (G2)
- `VMover::auto_rotate` - Auto-rotation (G2)
- `VNpc::hit_chance[4]` - Hit chance values (G2)
- `VNpc::bs_interruptable_override`, `npc_type`, `spell_mana` - Combat/spell data (G2)
- `LightPreset::can_move` - Dynamic light mobility (G2)

**Gothic I Only:**
- `VStair` - Staircase markers for pathfinding

Version-specific code is guarded by `if (version == GameVersion::GOTHIC_1)` or `if (version == GameVersion::GOTHIC_2)` checks.

Sources: [src/vobs/VirtualObject.cc:83-115](), [src/vobs/Misc.cc:310-315](), [src/vobs/Misc.cc:424-428]()

## Visual Attachments

VOBs can have visuals attached via the `VirtualObject::visual` property. Supported visual types:

| VisualType | Class | Description |
|------------|-------|-------------|
| `DECAL` | `VisualDecal` | Texture decal with configuration |
| `MESH` | `VisualMesh` | Static mesh (`.3DS`, `.MSH`) |
| `MULTI_RESOLUTION_MESH` | `VisualMultiResolutionMesh` | LOD mesh (`.MRM`) |
| `PARTICLE_EFFECT` | `VisualParticleEffect` | Particle system |
| `AI_CAMERA` | `VisualCamera` | AI camera |
| `MODEL` | `VisualModel` | Animated model (`.MDL`) |
| `MORPH_MESH` | `VisualMorphMesh` | Morph mesh (`.MMB`) |

Only `VisualDecal` contains additional properties; others are identified by type and name only.

Sources: [include/zenkit/vobs/VirtualObject.hh:88-184](), [src/vobs/VirtualObject.cc:11-59]()

---

