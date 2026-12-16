<!-- source: DeepWiki mcp.deepwiki.com · repo chrismaltby/gb-studio · extra page Actor, Camera & Movement Events · fetched 2026-11-12 -->

# Actor, Camera & Movement Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/ActorSelect.tsx
- src/components/forms/PropertySelect.tsx
- src/components/forms/UnitsSelectButtonInputOverlay.tsx
- src/lib/events/eventActorCollisionsDisable.js
- src/lib/events/eventActorCollisionsEnable.js
- src/lib/events/eventActorEmote.js
- src/lib/events/eventActorGetDirection.js
- src/lib/events/eventActorGetPosition.js
- src/lib/events/eventActorHide.js
- src/lib/events/eventActorInvoke.js
- src/lib/events/eventActorMoveRelative.js
- src/lib/events/eventActorMoveTo.js
- src/lib/events/eventActorMoveToVariables.js
- src/lib/events/eventActorSetAnimate.js
- src/lib/events/eventActorSetAnimationSpeed.js
- src/lib/events/eventActorSetDirection.js
- src/lib/events/eventActorSetFrame.js
- src/lib/events/eventActorSetFrameToVariable.js
- src/lib/events/eventActorSetMovementSpeed.js
- src/lib/events/eventActorSetPosition.js
- src/lib/events/eventActorSetPositionRelative.js
- src/lib/events/eventActorSetPositionToVariables.js
- src/lib/events/eventActorSetSprite.js
- src/lib/events/eventActorShow.js
- src/lib/events/eventActorStopUpdateScript.js
- src/lib/events/eventCameraLock.js
- src/lib/events/eventCameraMoveTo.js
- src/lib/events/eventCameraSetLock.js
- src/lib/events/eventCameraShake.js
- src/lib/events/eventIfActorDistanceFromActor.js
- src/lib/events/eventIfActorRelativeToActor.js
- src/lib/events/eventLaunchProjectile.js
- src/lib/events/eventOverlayHide.js
- src/lib/events/eventOverlayMoveTo.js
- src/lib/events/eventOverlayShow.js
- src/lib/events/eventScenePopAllState.js
- src/lib/events/eventScenePopState.js
- src/lib/events/eventScenePushState.js
- src/lib/events/eventSceneResetState.js
- src/lib/events/eventSceneSwitch.js
- src/lib/events/eventTextCloseNonModal.js
- src/lib/events/eventTimerDisable.js
- src/lib/events/eventTimerRestart.js
- src/lib/events/eventTimerScriptSet.js
- src/lib/events/eventWait.js
- src/lib/events/eventWeaponAttack.js
- src/shared/lib/scripts/context.ts
- test/events/eventActorMoveRelative.test.js
- test/events/eventActorMoveTo.test.js
- test/events/eventActorSetDirection.test.js
- test/events/eventActorSetFrame.test.js
- test/events/eventActorSetPosition.test.js
- test/events/eventActorSetPositionRelative.test.js
- test/events/eventCameraLock.test.js
- test/events/eventCameraMoveTo.test.js
- test/events/eventCameraShake.test.js
- test/events/eventIfActorAtPosition.test.js
- test/events/eventIfActorDirection.test.js
- test/events/eventIfActorDistanceFromActor.test.js
- test/events/eventTimerDisable.test.js
- test/events/eventTimerRestart.test.js
- test/events/eventTimerScriptSet.test.js
- test/events/eventVariableSetToValue.test.js
- test/events/eventWait.test.js
- test/scriptEventHandlers/__snapshots__/handler-compare.test.ts.snap
- test/scriptEventHandlers/_files/testEventMoveTo.js

</details>



This page serves as a comprehensive technical reference for actor, camera, projectile, timer, and scene events within the GB Studio scripting system. It covers event definitions, field configurations, UI selection logic, and how these events translate into compiled Game Boy Virtual Machine (GBVM) outputs via compilation helper functions.

---

## 1. Actor Positioning and Movement Events

Actor events control entity placement, relative and absolute movement, navigation speed, animation frames, and orientation facing.

### Absolute and Relative Movement
Movement events allow actors (including the player and NPC instances) to travel to specific coordinates or relative offsets using tiles or pixels.

* **`EVENT_ACTOR_MOVE_TO`**: Moves an actor to an absolute coordinate (`x`, `y`) with configurable collision checking (`collideWith`), movement types (horizontal/vertical priority), and direction locks.
  * Defined in `[src/lib/events/eventActorMoveTo.js:3-218]()`.
  * Delegates compilation to `actorMoveToScriptValues` [src/lib/events/eventActorMoveTo.js:186-197]().
* **`EVENT_ACTOR_MOVE_RELATIVE`**: Shifts an actor by a relative offset from their current position.
  * Defined in `[src/lib/events/eventActorMoveRelative.js:3-206]`.
  * Delegates compilation to `actorMoveRelativeByScriptValues` [src/lib/events/eventActorMoveRelative.js:182-193]().

### Position and State Modification
* **`EVENT_ACTOR_SET_POSITION`**: Instantly teleports an actor to absolute grid coordinates without pathfinding or movement animation.
  * Defined in `[src/lib/events/eventActorSetPosition.js:3-89]()`.
  * Compiles via `actorSetPositionToScriptValues` [src/lib/events/eventActorSetPosition.js:69-72]().
* **`EVENT_ACTOR_SET_DIRECTION`**: Forces an actor to face a specific direction (`up`, `down`, `left`, `right`).
  * Defined in `[src/lib/events/eventActorSetDirection.js:3-49]()`.
  * Compiles via `actorSetDirectionToScriptValue` [src/lib/events/eventActorSetDirection.js:36-39]().
* **`EVENT_ACTOR_SET_FRAME`**: Sets a specific animation frame index for an actor's current sprite sheet.
  * Defined in `[src/lib/events/eventActorSetFrame.js:3-50]()`.
  * Compiles via `actorSetFrameToScriptValue` [src/lib/events/eventActorSetFrame.js:37-40]().

### Actor Selection UI
The editor provides the `ActorSelectComponent` (`[src/components/forms/ActorSelect.tsx:46-231]()`) to populate target dropdown lists based on the active script context (global, entity, prefab, or custom event slots like `$self$` and `player`).

Sources: `[src/lib/events/eventActorMoveTo.js]`, `[src/lib/events/eventActorMoveRelative.js]`, `[src/lib/events/eventActorSetPosition.js]`, `[src/lib/events/eventActorSetDirection.js]`, `[src/lib/events/eventActorSetFrame.js]`, `[src/components/forms/ActorSelect.tsx]`

---

## 2. Camera Operations and Effects

Camera events manipulate the viewport position, tracking behavior, and screen shake effects.

### Camera Movement & Shaking
* **`EVENT_CAMERA_MOVE_TO`**: Pans the viewport to specific target coordinates (`x`, `y`) in tiles or pixels at a given movement speed or instantly.
  * Defined in `[src/lib/events/eventCameraMoveTo.js:3-84]()`.
  * Compiles via `cameraMoveToScriptValues` [src/lib/events/eventCameraMoveTo.js:65-68]().
* **`EVENT_CAMERA_SHAKE`**: Applies a screen shake effect along horizontal, vertical, or diagonal axes for a specified duration (in seconds or frames) and magnitude.
  * Defined in `[src/lib/events/eventCameraShake.js:3-140]()`.
  * Compiles via `cameraShakeScriptValue` [src/lib/events/eventCameraShake.js:96-130]().

Sources: `[src/lib/events/eventCameraMoveTo.js]`, `[src/lib/events/eventCameraShake.js]`

---

## 3. Projectiles, Timers, and Scene Flow

### Projectiles
* **`EVENT_LAUNCH_PROJECTILE`**: Spawns a projectile sprite from a source actor with configurable angle, speed, lifetime, and hit-detection behaviors.
  * Defined in `[src/lib/events/eventLaunchProjectile.js:3-273]()`.

### Timers
* **`EVENT_SET_TIMER_SCRIPT`**: Configures periodic timer ticks (timers 1–4) executing attached sub-scripts at set intervals measured in time or frames.
  * Defined in `[src/lib/events/eventTimerScriptSet.js:3-119]()`.
  * Compiles via `timerScriptSet` [src/lib/events/eventTimerScriptSet.js:97-107]().

### Scene Management
* **`EVENT_SWITCH_SCENE`**: Transitions the game state to a new scene ID at specified coordinates with optional entry direction and fade speeds.
  * Defined in `[src/lib/events/eventSceneSwitch.js:3-91]()`.
  * Compiles via `sceneSwitchUsingScriptValues` [src/lib/events/eventSceneSwitch.js:73-82]().

Sources: `[src/lib/events/eventLaunchProjectile.js]`, `[src/lib/events/eventTimerScriptSet.js]`, `[src/lib/events/eventSceneSwitch.js]`

---

## 4. Compilation and GBVM Data Flow

When the project compilation pipeline processes script events, individual event definitions invoke script builder helper methods to emit corresponding GBVM bytecode operations.

```mermaid
graph TD
  A["EventDefinition"] -->|InputData| B["eventActorMoveTo.compile"]
  A2["EventDefinition"] -->|InputData| C["eventCameraMoveTo.compile"]
  A3["EventDefinition"] -->|InputData| D["eventTimerScriptSet.compile"]
  
  B -->|Calls| E["actorMoveToScriptValues"]
  C -->|Calls| F["cameraMoveToScriptValues"]
  D -->|Calls| G["timerScriptSet"]

  E -->|Emits| H["GBVM Bytecode"]
  F -->|Emits| H
  G -->|Emits| H

  subgraph "Code Entity Space"
    E
    F
    G
    H
  end

  subgraph "Natural Language Space"
    A
    B
    C
    D
  end
```

Sources: `[src/lib/events/eventActorMoveTo.js]`, `[src/lib/events/eventCameraMoveTo.js]`, `[src/lib/events/eventTimerScriptSet.js]`

---

