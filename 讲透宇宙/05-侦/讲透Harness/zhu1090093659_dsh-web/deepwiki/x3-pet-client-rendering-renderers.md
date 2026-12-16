<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · extra page Pet Client Rendering & Renderers · fetched 2026-11-13 -->

# 4.3.2 Pet Client Rendering & Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-10-pet-frames2d-fetch-storm.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-10-pet-frames2d-fetch-storm.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-10-pet-frames2d-fetch-storm.md](.agents/notes/implemented/bug-fix/2026-09-10-pet-frames2d-fetch-storm.md)
- [.agents/notes/implemented/bug-fix/2026-09-10-pet-frames2d-fetch-storm.zh.md](.agents/notes/implemented/bug-fix/2026-09-10-pet-frames2d-fetch-storm.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-11-pet-frame-library-warm-pass.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-11-pet-frame-library-warm-pass.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-11-pet-frame-library-warm-pass.md](.agents/notes/implemented/bug-fix/2026-09-11-pet-frame-library-warm-pass.md)
- [.agents/notes/implemented/bug-fix/2026-09-11-pet-frame-library-warm-pass.zh.md](.agents/notes/implemented/bug-fix/2026-09-11-pet-frame-library-warm-pass.zh.md)
- [packages/dsh-pet/README.i18n.yaml](packages/dsh-pet/README.i18n.yaml)
- [packages/dsh-pet/README.md](packages/dsh-pet/README.md)
- [packages/dsh-pet/README.zh.md](packages/dsh-pet/README.zh.md)
- [packages/dsh-pet/src/client/PetDockEntry.tsx](packages/dsh-pet/src/client/PetDockEntry.tsx)
- [packages/dsh-pet/src/client/PetSprite.test.tsx](packages/dsh-pet/src/client/PetSprite.test.tsx)
- [packages/dsh-pet/src/client/PetSprite.tsx](packages/dsh-pet/src/client/PetSprite.tsx)
- [packages/dsh-pet/src/client/locales.ts](packages/dsh-pet/src/client/locales.ts)
- [packages/dsh-pet/src/client/pet-css.test.ts](packages/dsh-pet/src/client/pet-css.test.ts)
- [packages/dsh-pet/src/client/pet.module.css](packages/dsh-pet/src/client/pet.module.css)
- [packages/dsh-pet/src/client/renderers/Frames2dVisualMount.tsx](packages/dsh-pet/src/client/renderers/Frames2dVisualMount.tsx)
- [packages/dsh-pet/src/client/renderers/PetRendererSwitch.test.tsx](packages/dsh-pet/src/client/renderers/PetRendererSwitch.test.tsx)
- [packages/dsh-pet/src/client/renderers/PetRendererSwitch.tsx](packages/dsh-pet/src/client/renderers/PetRendererSwitch.tsx)
- [packages/dsh-pet/src/client/renderers/frames2d.test.ts](packages/dsh-pet/src/client/renderers/frames2d.test.ts)
- [packages/dsh-pet/src/client/renderers/frames2d.ts](packages/dsh-pet/src/client/renderers/frames2d.ts)
- [packages/dsh-pet/src/client/renderers/live2d.test.ts](packages/dsh-pet/src/client/renderers/live2d.test.ts)
- [packages/dsh-pet/src/client/renderers/live2d.ts](packages/dsh-pet/src/client/renderers/live2d.ts)
- [packages/dsh-pet/src/client/renderers/live2d/Live2dVisualMount.test.tsx](packages/dsh-pet/src/client/renderers/live2d/Live2dVisualMount.test.tsx)
- [packages/dsh-pet/src/client/renderers/live2d/Live2dVisualMount.tsx](packages/dsh-pet/src/client/renderers/live2d/Live2dVisualMount.tsx)
- [packages/dsh-pet/src/client/renderers/live2d/runtime.test.ts](packages/dsh-pet/src/client/renderers/live2d/runtime.test.ts)
- [packages/dsh-pet/src/client/renderers/live2d/runtime.ts](packages/dsh-pet/src/client/renderers/live2d/runtime.ts)
- [packages/dsh-pet/src/service.ts](packages/dsh-pet/src/service.ts)
- [packages/dsh-pet/tests/service-enabled.spec.ts](packages/dsh-pet/tests/service-enabled.spec.ts)

</details>



This page provides an in-depth technical exposition of the client-side rendering architecture and implementation for the Desktop Pet plugin (`dsh-pet`). It focuses on the **PetSprite** animation loop, the global **PetDockEntry**, the different renderers namely **frames2d**, **sprite2d**, and **live2d**, and how the system orchestrates the dynamic switching between renderers.

---

## Purpose and Scope

The pet client rendering subsystem animates and displays companion pets in the DeepSeek Harness desktop UI. It connects the host service animation snapshot to various renderer implementations, enabling different types of visualizations: traditional spritesheets, live 2D models, or free-form frames-based renderers.

Rendering is encapsulated in pluggable renderer modules that receive phase animation events, play corresponding tracks, and expose a unified API for gameplay and interaction integration. The **PetDockEntry** component globally hosts the floating pet UI, managing summon/hide states and driving the selected renderer with up-to-date state and user actions.

---

## 1. PetSprite: The Animation Loop and Interaction Surface

`PetSprite` is the central React component rendering the floating pet sprite UI in the browser. It is a **fixed-position floating portal** mounted to `document.body` or a configurable portal target element, independent of session-scoped UI to remain visible on screens such as new-conversation without sessions.

### Key Roles

- Displays the pet graphics driven by the current host animation snapshot.
- Plays the animation track matching the host's `PetStateView`.
- Handles user input interactions: clicking to pet (affinity gain), feeding, renaming, hiding, dragging (with persisted position).
- Shows ephemeral reaction bubbles with animations.
- Supports compositional injection of custom visuals and gameplay HUD overlays for extensible UI scenarios.
- Reacts to multi-session activity states with a sophisticated bubble stack UI showing session status and inner whispers.

### Props and Data Flow

- `snapshot` (`PetStateView | null`): The current pet's animation and state snapshot from the host service.
- `definition` (`PetDefinition`): Registry metadata about the pet's graphics and animation tracks.
- `display` (`PetDisplayConfig`): Configured display parameters such as visibility, size, position, and bubble scale.
- `feedback` (`PetFeedback | null`): Transient pet reaction feedback for click or feed events.
- Event handlers: callbacks for petting, feeding, hiding, rename, drag ending, session navigation, and feedback lifecycle.

### Animation Handling

- Uses the pet definition's animation tracks and the current animation phase from the snapshot.
- The `PetSprite` applies frame selection via utility functions manipulating atlas coordinates and timing.
- Supports stable looping sequences that only advance after finishing each track.
- Provides the **StatusOrnament** sub-component: animates status decoration bubbles with CSS background-position sequences, respecting user reduced motion preferences.

### UI Composition Notes

- Portal target defaults to `document.body` but can be overridden to bind within specific root elements for layering and skinning consistency.
- Interaction chrome (drag handles, bubbles, panel) is rendered in-band.
- Custom visuals and gameplay HUDs are injected children rendered within the sprite container, enabling alternative renderer visuals.

---

## 2. PetDockEntry: Global Floating Pet Container

`PetDockEntry` is the **entrypoint React component** for rendering the pet at the application level outside any session scope.

### Responsibilities

- Maintains connectivity with the **PetStoreInstance**, a reactive state snapshot store carrying the pet's state, registry, and interaction feedback.
- Ensures initial fetch of pet snapshots and registry data upon mount.
- Observes store snapshot changes with `useSyncExternalStore` and dynamically resolves the pet definition by current snapshot pet ID.
- Renders either:
  - The **visible PetSprite** managed by the `PetRendererSwitch` (which delegates to specific renderer implementations),
  - Or a summon button placed fixed at the last-known pet position if the pet is hidden.
- Tracks and wires gameplay features via the `GameplayHud` component and associated `GameplayBus`.
- Manages a `DragStream` observable to handle pointer drag gestures across gameplay and sprite components.

### Data Flow

The `PetDockEntry` receives props from the plugin Apply that injects action callbacks (`pet`, `feed`, `hide`, `summon`, `dragEnd`, `rename`, `openSession`, `feedbackDone`) and the store instance itself.

```mermaid
flowchart TD
  A[PetStoreInstance (snapshot, registry, feedback)] -->|subscribe| B[PetDockEntry]
  B --> C[PetRendererSwitch]
  B --> D[PetSprite]
  B --> E[GameplayHud]
  B --> F[Summon Button]
  F -->|onClick| G[summon()]
  D -->|onPet| H[pet()]
  D -->|onFeed| I[feed()]
  D -->|onHide| J[hide()]
  D -->|onDragEnd| K[dragEnd()]
  D -->|onRename| L[rename()]
  D -->|onOpenSession| M[openSession()]
  D -->|onFeedbackDone| N[feedbackDone()]
```

---

## 3. Renderers: Frames2d, Sprite2d, and Live2d

The pet client supports pluggable renderers to display pet animations according to various manifest versions and animation techniques. Each renderer implements a common interface (`PetRenderer`) and is dynamically selected by the registry entry's declared `renderer` field.

### 3.1 Frames2d Renderer

- **Overview:** Plays named frame-sequence tracks from a directory-based frames2d pet manifest block (v2).
- **Track Layout:** Each track is a sequence of image frame URLs and corresponding frame durations with looping and fallback semantics.
- **Phases:** Maps `ActivityPhase` events (e.g., `idle`, `waiting`, `thinking`) to a track to play.
- **Skins Support:** Allows multiple selectable skins that override the base idle track and add tap/click action tracks and gameplay-oriented track overrides.
- **Technical Details:**
  - Uses **Canvas with ImageBitmap** rendering where supported for efficient frame drawing.
  - Falls back to classic `<img>` element swapping if APIs are missing (e.g., jsdom test environment).
  - Includes a **stall watchdog** (1.2s) that recycles the playback chain if stuck.
  - Fully validates config fail-closed for robustness.
  - Exposes a `Frames2dRendererHandle` API for:
    - Forcing a track override (gameplay driven).
    - Swapping base idle track (skin switching).
    - Querying current playing track (diagnostics).
  
### 3.2 Sprite2d Renderer

- The legacy renderer interpreting atlas-style sprite sheets organized in fixed grids.
- Plays fixed rows of frame sequences per named track with durations.
- Common for v1 pet manifests and fallback rendering.
- The animation plays by setting CSS background image position on a div.

### 3.3 Live2d Renderer

- A modern renderer using the Live2D Cubism SDK (WebGL + Pixi.js).
- Supports complex face rigs and model dynamics.
- Due to licensing, the Cubism Core runtime is **not bundled**, requiring users to install the official runtime at runtime (`live2dcubismcore.min.js`).
- The live2d renderer loads model files and supports motions, expressions, and hit areas defined in the manifest.
- Falls back with localized errors when the runtime or model loading fails.

---

## 4. Runtime Renderer Switching: `PetRendererSwitch`

The `PetRendererSwitch` component manages the selection of the appropriate renderer at runtime based on the pet's manifest metadata.

### Behavior

- Receives the pet `definition` and current `phase`.
- Dynamically mounts the internal renderer that corresponds to the declared `renderer` value: `'sprite2d'`, `'live2d'`, `'frames2d'`.
- Passes necessary state and callbacks down.
- For unsupported or failed renderers, renders a localized error message explaining the unavailability or missing runtime components.
- Supports injecting the composed `PetSprite` as its child to coordinate the visual display while isolating technical renderer switching.
- Exposes gameplay tap and panel menu event handlers to renderer layers that require them.

### Benefits

- Clean separation of rendering concerns.
- Easily extensible for future renderer types.
- Centralized error handling with user-friendly messages.

---

## 5. Summary Architecture Diagram

```mermaid
flowchart TD
  subgraph HostService
    direction TB
    PetService["PetService (host RPC)"]
    PetService --> PetRegistry["PetRegistry: pet manifests"]
    PetService --> PetStateMachine["PetStateMachine (animation state)"]
  end

  subgraph ClientSide
    direction LR
    PetDockEntry["PetDockEntry (global entry)"]
    PetDockEntry --> PetSprite["PetSprite (portal floating sprite)"]
    PetDockEntry --> PetRendererSwitch["PetRendererSwitch (runtime switch)"]
    PetRendererSwitch --> RendererSprite2d["sprite2d renderer"]
    PetRendererSwitch --> RendererFrames2d["frames2d renderer"]
    PetRendererSwitch --> RendererLive2d["live2d renderer"]
    PetSprite <--> GameplayHud["GameplayHud (optional gameplay UI)"]

    PetDockEntry --> PetStore["PetStoreInstance (snapshot + registry + feedback)"]

    PetStore -->|fetches| HostService.PetService
  end

  PetSprite --> UserInput["User Interaction: pet, feed, drag, rename, hide"]
  UserInput --> PetDockEntry

  classDef host fill:#f9f9f9,stroke:#aaa,stroke-width:1px
  classDef client fill:#efefef,stroke:#aaa,stroke-width:1px

  class HostService host
  class ClientSide client
```

---

## 6. Implementation Notes and Key Source Files

- **PetSprite component**: Core floating sprite with animation loop and interaction handlers. Found in `packages/dsh-pet/src/client/PetSprite.tsx` lines 1-143+.
- **PetDockEntry**: The global entry mounting the `PetSprite` and renderer switch, managing summon/hide states. Implementation at `packages/dsh-pet/src/client/PetDockEntry.tsx` lines 1-164.
- **Frames2d Renderer**: New v2 free-form frame-based playback renderer with Canvas bitmap buffering and image fallback. Source is `packages/dsh-pet/src/client/renderers/frames2d.ts`.
- **Renderer Switch**: Component choosing correct renderer by pet manifest field `renderer`. `packages/dsh-pet/src/client/renderers/PetRendererSwitch.tsx`
- **Live2d Renderer**: WebGL model renderer requiring external Cubism runtime, implemented under `packages/dsh-pet/src/client/renderers/live2d.ts` and dependant runtime surfaces.
- **Sprite2d Renderer**: The legacy spritesheet row-based animation renderer.
- **Locales**: Language dictionary for error and UI labels in `packages/dsh-pet/src/client/locales.ts`.
- **CSS and visual styling**: `packages/dsh-pet/src/client/pet.module.css` defines floating positioning, bubble styles, and animation keyframes.
- **Tests**: Comprehensive unit tests for the PetSprite and frames2d renderer ensure animation correctness and interaction hygiene.

---

## 7. Data Flow Summary

The host periodically pushes updated pet state snapshots representing the current animation phase. The pet client receives this state through the store, which updates the DockEntry. The DockEntry feeds this to the PetRendererSwitch and PetSprite components.

Within the active renderer, the animation track corresponding to the current phase is played, frames advance with timing, and the pet's visible animation progresses smoothly.

User interactions (clicks, drags, hovers) bubble up from the PetSprite to the DockEntry handlers that communicate intentions back to the host (e.g., feeding, renaming, hiding).

The modular gameplay HUD overlays interact bidirectionally with the renderer and DockEntry through a shared bus.

---

## 8. Renderer Selection Logic

- If the pet manifest has `"renderer": "frames2d"`, the frames2dRenderer plays tracks of independent frame URLs with gameplay override support and selectable skins.
- If `"renderer": "live2d"`, the Live2dVisualMount loads the WebGL model and motions.
- Default to `"sprite2d"` for legacy spritesheet-based rendering.

When an unavailable renderer is requested (e.g., Live2D without runtime installed), an error UI with localizable messages is shown.

---

## Summary Table: Renderer Features

| Renderer  | Manifest Version | Animation Model                   | Technology           | Notes                                                     |
|-----------|------------------|---------------------------------|----------------------|-----------------------------------------------------------|
| sprite2d  | v1 or fallback   | Fixed spritesheet grid, row-based tracks | CSS background position | Legacy, simple, minimal dependencies                       |
| frames2d  | v2               | Free-form sequence of frame URLs per track | Canvas + ImageBitmap or `<img>` | Supports skins, gameplay overrides, stamina watchdog       |
| live2d    | v2               | Live2D Cubism WebGL model rig    | Pixi.js + SDK runtime | Requires external runtime; complex model interactions      |

---

# Sources

- `packages/dsh-pet/src/client/PetSprite.tsx:1-143`  
- `packages/dsh-pet/src/client/PetDockEntry.tsx:1-164`  
- `packages/dsh-pet/src/client/renderers/frames2d.ts:1-148`  
- `packages/dsh-pet/src/client/renderers/frames2d.test.ts:1-155`  
- `packages/dsh-pet/src/client/renderers/PetRendererSwitch.tsx` (not fully listed)  
- `packages/dsh-pet/src/client/renderers/live2d.ts` (parts not fully listed)  
- `packages/dsh-pet/src/client/locales.ts:1-161`  
- `packages/dsh-pet/src/client/pet.module.css:1-281`  
- `packages/dsh-pet/README.md:1-62, 63-135`

---

This documentation equips developers with a detailed understanding of how the desktop pet client rendering functions internally, enabling maintenance, enhancement, and troubleshooting of pet animations and visual interactivity.

---

