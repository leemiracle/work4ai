<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · extra page Pet Gameplay, Ledger & Settings · fetched 2026-11-13 -->

# Pet Gameplay, Ledger & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-11-taskboard-model-inject-pet-carry-and-preset-semver.md](.agents/notes/implemented/bug-fix/2026-09-11-taskboard-model-inject-pet-carry-and-preset-semver.md)
- [.agents/notes/implemented/bug-fix/2026-09-11-taskboard-model-inject-pet-carry-and-preset-semver.zh.md](.agents/notes/implemented/bug-fix/2026-09-11-taskboard-model-inject-pet-carry-and-preset-semver.zh.md)
- [.agents/notes/implemented/feature/2026-09-13-pet-bubble-typography-scale.i18n.yaml](.agents/notes/implemented/feature/2026-09-13-pet-bubble-typography-scale.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-13-pet-bubble-typography-scale.md](.agents/notes/implemented/feature/2026-09-13-pet-bubble-typography-scale.md)
- [.agents/notes/implemented/feature/2026-09-13-pet-bubble-typography-scale.zh.md](.agents/notes/implemented/feature/2026-09-13-pet-bubble-typography-scale.zh.md)
- [packages/dsh-i18n/src/client/ru/pet.ts](packages/dsh-i18n/src/client/ru/pet.ts)
- [packages/dsh-i18n/src/client/ru/task-board.ts](packages/dsh-i18n/src/client/ru/task-board.ts)
- [packages/dsh-pet/src/client/PetDockEntry.test.tsx](packages/dsh-pet/src/client/PetDockEntry.test.tsx)
- [packages/dsh-pet/src/client/PetSettingsCard.tsx](packages/dsh-pet/src/client/PetSettingsCard.tsx)
- [packages/dsh-pet/src/client/gameplay-hud.test.tsx](packages/dsh-pet/src/client/gameplay-hud.test.tsx)
- [packages/dsh-pet/src/client/gameplay-hud.tsx](packages/dsh-pet/src/client/gameplay-hud.tsx)
- [packages/dsh-pet/src/client/index.ts](packages/dsh-pet/src/client/index.ts)
- [packages/dsh-pet/src/client/settings-section.module.css](packages/dsh-pet/src/client/settings-section.module.css)
- [packages/dsh-pet/src/gameplay.test.ts](packages/dsh-pet/src/gameplay.test.ts)
- [packages/dsh-pet/src/gameplay.ts](packages/dsh-pet/src/gameplay.ts)
- [packages/dsh-pet/src/ledger.test.ts](packages/dsh-pet/src/ledger.test.ts)
- [packages/dsh-pet/src/ledger.ts](packages/dsh-pet/src/ledger.ts)
- [packages/dsh-pet/src/persist.test.ts](packages/dsh-pet/src/persist.test.ts)
- [packages/dsh-pet/src/persist.ts](packages/dsh-pet/src/persist.ts)
- [packages/dsh-pet/tests/pet-diagnostics.spec.tsx](packages/dsh-pet/tests/pet-diagnostics.spec.tsx)
- [packages/dsh-pet/tests/pet-settings-dispose.spec.tsx](packages/dsh-pet/tests/pet-settings-dispose.spec.tsx)
- [packages/dsh-preset-center/src/client/PresetPanel.tsx](packages/dsh-preset-center/src/client/PresetPanel.tsx)
- [packages/dsh-preset-center/tests/preset-panel.spec.tsx](packages/dsh-preset-center/tests/preset-panel.spec.tsx)
- [packages/dsh-task-board/src/client/board/EditTaskModal.tsx](packages/dsh-task-board/src/client/board/EditTaskModal.tsx)
- [packages/dsh-task-board/src/client/board/TaskForm.tsx](packages/dsh-task-board/src/client/board/TaskForm.tsx)
- [packages/dsh-task-board/src/client/locales.ts](packages/dsh-task-board/src/client/locales.ts)
- [packages/dsh-task-board/tests/model-options.spec.ts](packages/dsh-task-board/tests/model-options.spec.ts)
- [packages/dsh-web-all/lib/client.js](packages/dsh-web-all/lib/client.js)
- [packages/dsh-web-all/lib/client.js.map](packages/dsh-web-all/lib/client.js.map)
- [scripts/lib-artifact-fingerprints.json](scripts/lib-artifact-fingerprints.json)

</details>



This page describes the "Pet Gameplay, Ledger & Settings" features of the Desktop Pet plugin within the dsh-web monorepo. It covers the pet affinity and treat economy ledger, the gameplay verbs and associated Heads-Up Display (HUD), persistence mechanisms for pet state and display configuration, and the settings cards that enable user customization. These features work together to implement the pet companion's interactive economy, animation state control, and user-configurable display and behavior.

---

## 1. Pet Affinity and Treat Ledger

The **PetLedger** class in `packages/dsh-pet/src/ledger.ts` manages the core pet economy, integrating affinity points (relationship metrics) from interactions and treats (a currency) with cooldown and deduplication logic. It is the authoritative source on the current persistence snapshot for pet data and tracks when the state is dirty for persistence.

### Responsibilities:
- Holds current pet persistence state (`PetPersist`), including affinity, treats, gameplay stats, names, skins, and display config.
- Manages per-session rewarded-turn bookkeeping to prevent duplicate rewards.
- Applies updates for display config, selected pet ID, pet names, skins, and gameplay state.
- Handles the treat economy: settling periodic income, granting treats, and consuming treats.
- Manages the remark picker that supplies randomized reaction text based on pet state and voice pack configurations.

### Key interfaces:
- `LedgerInteractionResult`: The result returned to clients from interaction calls, includes reaction text, delta points, and updated affinity snapshot.
- `LedgerConfig`: Optional parameters to override default affinity and treat configurations and provide remark pools.

### Important methods:
- `setDisplay()`: Updates pet display configuration.
- `setPetId()`: Changes the selected pet.
- `setGameplay()`: Updates gameplay stats per pet.
- `setPetName()`: Sets a pet's display name.
- `setPetSkin()`: Applies or clears a frames2d skin selection.
- `settleTreats()`: Runs periodic economic settling of treats, returns if state changed.
- `grantTreats()`: Adds treats into the stock, respecting the cap.
- `consumeTreat()`: Attempts to consume treats, returns success flag.
- `applyInteraction()`: Applies user interactions to affinity and marks dirty.
- `applyTurnReward()`: Applies per-turn reward affinites and marks dirty.

---

### PetLedger Lifecycle and Data Flow Diagram

```mermaid
flowchart TD
  PetPersist[PetPersist State (persist.ts)]
  PetLedger[PetLedger (ledger.ts)]
  AffinityModule[Affinity Logic (affinity.ts)]
  TreatsModule[Treat Logic (treats.ts)]
  RemarkPicker[RemarkPicker (remarks.ts)]
  Persistence[Persistence Layer (persist.ts)]

  PetLedger -->|Uses| AffinityModule
  PetLedger -->|Uses| TreatsModule
  PetLedger -->|Uses| RemarkPicker
  PetPersist -->|Held by| PetLedger
  PetLedger -->|Saves/Loads| Persistence

  subgraph ExternalEvents
    UserInteract[User Interactions]
    TurnReward[Turn Rewards]
    FeedTreats[Feed Treats]
  end

  UserInteract -->|applyInteraction| PetLedger
  TurnReward -->|applyTurnReward| PetLedger
  FeedTreats -->|consumeTreat| PetLedger
```

**Explanation:** The PetLedger encapsulates the entire pet economy snapshot and processes interactions and turn-based rewards. It integrates raw affinity and treat logic modules and maintains remark selection for reactions. Persistence of the pet state is managed separately in the persist module but orchestrated by the ledger via the dirty flag.

Sources: [`packages/dsh-pet/src/ledger.ts:1-187`]()

---

## 2. Pet Gameplay Verbs and HUD

The gameplay system governs pet animations, stat bars (hunger, mood, energy, affection), interactive touch zones, modes ('work' and 'sleep'), and a shop where the user can spend treats.

### Gameplay HUD Component

- The React component `GameplayHud` in `packages/dsh-pet/src/client/gameplay-hud.tsx` acts as the client half of the pet's `gameplay` manifest block.
- It manages:
  - Stat bars rendering and updates.
  - Reaction to user taps in defined pet zones (head, body, etc.).
  - Idle behaviors (idle director rolls).
  - Work and sleep state loops with timed ticks and probabilistic success.
  - Shop UI with purchasable items costing treats.
  - Floating toast text for prizes and error messages.
- It talks to the host via the injected `GameplayApi` to invoke verbs such as `touch`, `setMode`, `workTick`, and `buy`.
- Utilizes a `GameplayBus` for coordination of state like animation tracks and tap callbacks.
- Maintains internal timers and locks to prevent overlapping inputs and to schedule pet-mode cycles.

### GameplayApi Interface

This interface represents host-authoritative API calls also proxied by the client plugin.

```ts
interface GameplayApi {
  touch(zone?: string): Promise<PetGameplayVerbResult>;
  setMode(mode: 'work' | 'sleep' | null): Promise<PetGameplayVerbResult>;
  workTick(): Promise<PetGameplayVerbResult>;
  buy(item: string): Promise<PetGameplayVerbResult>;
  setSkin(skin: string | undefined): Promise<{ ok: boolean; error?: string }>;
}
```

### Usage flow

- User taps the pet or specific zones → `touch()` API is called → pet state updates, feedback text shows.
- User switches modes (`work`, `sleep`, `null`) → `setMode()` invoked → HUD updates modes and animations.
- Work mode triggers periodic `workTick()` calls → grants treats on success → HUD stat bars and floats update.
- Shop purchases call `buy()` verb → treats are consumed → pet stats are affected.
- Skin changes with `setSkin()` produce idle animation changes.

---

### Gameplay HUD Concept to Code Entity Mapping

```mermaid
graph TD
  UserInteractions["User taps / clicks / mode switches"]
  GameplayHud[GameplayHud Component]
  GameplayApi[GameplayApi (verb calls)]
  PetStore[PetStore (State Store)]
  PetBus[GameplayBus (Coordination Bus)]
  PetRenderer[Pet Renderer (frames2d/live2d)]

  UserInteractions --> GameplayHud
  GameplayHud --> GameplayApi
  GameplayApi --> PetStore
  GameplayHud --> PetBus
  PetBus --> PetRenderer
  PetStore --> GameplayHud
```

**Explanation:** The `GameplayHud` is the central React component responding to user inputs. It calls the async `GameplayApi` verbs, which update the single source-of-truth `PetStore`. The `GameplayBus` mediates animation track changes with the renderer layer, forming a closed loop keeping UI and visuals in sync.

Sources: [`packages/dsh-pet/src/client/gameplay-hud.tsx:1-155`](), [`packages/dsh-pet/src/client/gameplay-hud.test.tsx`]()

---

## 3. Persistence: Pet Display and Gameplay State

Persistence is handled in `packages/dsh-pet/src/persist.ts`. The persistence file `pet.json` is stored under the user's `$DSH_HOME` directory (defaulting to `~/.dsh`). It contains:

- The currently selected pet ID.
- Per-pet user-defined display names.
- Selected skins for pets.
- Affinity state.
- Treat ledger (small currency stock).
- Display configuration (visibility, size, position, bubble scale).
- Gameplay state keyed by pet ID (stats, currencies, current mode).

### Resilience and Validation

- Persistence reads tolerate corrupt JSON or missing files, reverting to defaults.
- Clamps numeric fields within defined bounds for display config (`size`, `right`, `bottom`, `bubbleScale`).
- Migrates legacy flat name fields into new per-pet names map.
- Writes are atomic via renaming a temporary file.
- Display config enforces safe bounds for UI layout and typography scaling.

### Display Config Details

```ts
interface PetDisplayConfig {
  visible: boolean;      // Master on/off switch
  size: number;         // Pet sprite cell height in pixels
  right: number;        // Distance from viewport right edge (px)
  bottom: number;       // Distance from viewport bottom edge (px)
  bubbleScale: number;  // Multiplier on bubble text size (typography scale)
}
```

Bubble typography is dynamically scaled to maintain legibility and balance relative to pet size, with defined minimum and maximum pixel sizes.

---

### Persistence Data Flow

```mermaid
flowchart TD
  PetPersistFile[pet.json file ($DSH_HOME/pet.json)]
  PersistenceModule[Persist Module (persist.ts)]
  PetLedger[PetLedger (ledger.ts)]
  PetClient[Pet Client React]
  
  PetPersistFile -->|loadPetPersist()| PersistenceModule
  PersistenceModule -->|returns PetPersist| PetLedger
  PetLedger -->|state updates| PersistenceModule
  PetClient -->|reads/writes| PetLedger
  PetLedger -->|dirty flag triggers| PersistenceModule
  PersistenceModule -->|savePetPersist()| PetPersistFile
```

**Explanation:** Persistence is the stable backing store for all pet data. The persist module reads and writes the JSON data atomically. The PetLedger holds the in-memory snapshot and marks when state changes require saving. The pet client reads from and modifies the ledger state during runtime.

Sources: [`packages/dsh-pet/src/persist.ts:1-187`](), [`packages/dsh-pet/src/persist.test.ts:1-187`]()

---

## 4. Pet Settings Cards

The pet settings card UI appears as a first-level settings section bound to the `pet` namespace (registered by the host plugin). It allows users to:

- Enable or disable the pet plugin.
- Toggle pet visibility.
- Adjust pet scale and screen position (right and bottom in pixels).
- Adjust bubble typography scaling.
- Select the active pet from the catalog retrieved from `/api/pet/pets`.
- Enable or disable status decorations.

### PetSettingsCard Components and Controller

Located in `packages/dsh-pet/src/client/PetSettingsCard.tsx`.

- Implements fields with `CardForm` utilities including number fields, boolean toggles, and choice fields.
- Dynamically loads the pet registry to populate the pet choices dropdown.
- Fetches diagnostics (migration warnings and invalid entries) from `/api/pet/diagnostics`.
- The `PetSettingsCardController` bridges the settings scope with the card form and manages loading and retries.

### Settings Field Schema

```ts
interface PetSettings {
  enabled?: boolean;
  visible?: boolean;
  size?: number;
  right?: number;
  bottom?: number;
  bubbleScale?: number;
  petId?: string;
  decorationEnabled?: boolean;
}
```

### Card State Includes

- Current values for each setting field.
- Pet list choices and display names.
- Diagnostics messages.

---

### Settings Card Architecture Diagram

```mermaid
graph TD
  User[User UI]
  PetSettingsCardUI[PetSettingsCard Component]
  CardForm[CardForm Helper]
  SettingsScope[SettingsScope ('pet' namespace)]
  HostEndpoints[/api/pet/pets & /api/pet/diagnostics/]

  User --> PetSettingsCardUI
  PetSettingsCardUI --> CardForm
  CardForm --> SettingsScope
  PetSettingsCardUI --> HostEndpoints
  HostEndpoints --> PetSettingsCardUI
```

**Explanation:** The settings card is a React form bound to the settings persistence layer via a `SettingsScope`. It loads choices and diagnostics from host endpoints on demand. User input dynamically updates the settings scope which the host propagates to the pet client and other plugin facets.

Sources: [`packages/dsh-pet/src/client/PetSettingsCard.tsx:1-173`]()

---

## Summary

The "Pet Gameplay, Ledger & Settings" subsystem integrates the following:

- **Affinity & Treat Ledger:** Core economic state and bookkeeping to handle pet interactions, cooldowns, and rewards.
- **Gameplay HUD:** React UI overlay managing pet animations, interaction, modes, and shop interface, backed by host verbs.
- **Persistence:** Robust JSON file storage of pet state, display config, skins, names, and gameplay stats, with migration support.
- **Settings Card:** User-facing configuration panel for enabling/disabling the pet, positioning, scaling, and choosing active pets with diagnostics.

This module forms the interactive and configurable heart of the DSH Desktop Pet, tightly coupling client UI with host-validated state and economic logic to deliver the rich pet companion experience.

---

# References

- `packages/dsh-pet/src/ledger.ts:1-187` (PetLedger economy logic)
- `packages/dsh-pet/src/client/gameplay-hud.tsx:1-155` (Gameplay HUD and verb API)
- `packages/dsh-pet/src/persist.ts:1-187` (Persistence of pet data)
- `packages/dsh-pet/src/client/PetSettingsCard.tsx:1-173` (Settings card UI and controller)

---

