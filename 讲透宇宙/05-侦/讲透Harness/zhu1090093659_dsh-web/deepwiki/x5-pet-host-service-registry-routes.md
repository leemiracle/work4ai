<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · extra page Pet Host Service, Registry & Routes · fetched 2026-11-13 -->

# 4.3.1 Pet Host Service, Registry & Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-pet/assets/whale-refined/pet.json](packages/dsh-pet/assets/whale-refined/pet.json)
- [packages/dsh-pet/assets/whale-refined/spritesheet.webp](packages/dsh-pet/assets/whale-refined/spritesheet.webp)
- [packages/dsh-pet/assets/whale/pet.json](packages/dsh-pet/assets/whale/pet.json)
- [packages/dsh-pet/contracts/pet-manifest-v2.schema.json](packages/dsh-pet/contracts/pet-manifest-v2.schema.json)
- [packages/dsh-pet/contracts/status-decoration-v1.schema.json](packages/dsh-pet/contracts/status-decoration-v1.schema.json)
- [packages/dsh-pet/contracts/voice-pack-v1.schema.json](packages/dsh-pet/contracts/voice-pack-v1.schema.json)
- [packages/dsh-pet/src/chatter.test.ts](packages/dsh-pet/src/chatter.test.ts)
- [packages/dsh-pet/src/chatter.ts](packages/dsh-pet/src/chatter.ts)
- [packages/dsh-pet/src/contracts/status-decoration.ts](packages/dsh-pet/src/contracts/status-decoration.ts)
- [packages/dsh-pet/src/decoration.test.ts](packages/dsh-pet/src/decoration.test.ts)
- [packages/dsh-pet/src/decoration.ts](packages/dsh-pet/src/decoration.ts)
- [packages/dsh-pet/src/event-projection.ts](packages/dsh-pet/src/event-projection.ts)
- [packages/dsh-pet/src/image-dimensions.test.ts](packages/dsh-pet/src/image-dimensions.test.ts)
- [packages/dsh-pet/src/image-dimensions.ts](packages/dsh-pet/src/image-dimensions.ts)
- [packages/dsh-pet/src/index.ts](packages/dsh-pet/src/index.ts)
- [packages/dsh-pet/src/manifest-v2.test.ts](packages/dsh-pet/src/manifest-v2.test.ts)
- [packages/dsh-pet/src/manifest-v2.ts](packages/dsh-pet/src/manifest-v2.ts)
- [packages/dsh-pet/src/registry.test.ts](packages/dsh-pet/src/registry.test.ts)
- [packages/dsh-pet/src/registry.ts](packages/dsh-pet/src/registry.ts)
- [packages/dsh-pet/src/routes.ts](packages/dsh-pet/src/routes.ts)
- [packages/dsh-pet/src/state.test.ts](packages/dsh-pet/src/state.test.ts)
- [packages/dsh-pet/src/state.ts](packages/dsh-pet/src/state.ts)
- [packages/dsh-pet/src/voice-pack.test.ts](packages/dsh-pet/src/voice-pack.test.ts)
- [packages/dsh-pet/src/voice-pack.ts](packages/dsh-pet/src/voice-pack.ts)
- [packages/dsh-pet/tests/asset-security.spec.ts](packages/dsh-pet/tests/asset-security.spec.ts)
- [packages/dsh-pet/tests/live2d-assets.spec.ts](packages/dsh-pet/tests/live2d-assets.spec.ts)
- [packages/dsh-pet/tests/routes.spec.ts](packages/dsh-pet/tests/routes.spec.ts)

</details>



This section documents the core implementation of the **Pet Host Service**, its **registry**, associated **HTTP routes**, asset security considerations, and auxiliary features such as manifest-v2 validation, decorations, event projection, chatter, and voice packs. These components together enable the *dsh-web* desktop pet plugin to manage a flexible companion pet system fully decoupled from client code changes.

---

## Overview

The Pet Host Service plugin manages *pets* that serve as animated desktop companions aiding user sessions with thematic animations, interactive chatter, and subtle feedback based on runtime situational events.

- The **Pet Registry** is a core asset catalog aggregating pets from multiple sources: built-in assets, user directories, and composable manifests.
- The **Pet Service** exposes operational state and handles persistence.
- **Routes** serve pet assets (images, Live2D models), JSON manifests, diagnostics, and service APIs to the browser half securely.
- The system enforces **asset security** to prevent directory traversal or unauthorized access.
- Pet assets follow the **manifest-v2** format, enabling structured validation and supporting multiple renderers (sprite2d, live2d, frames2d).
- Pets support **decorations**, event-driven **voice chatter**, and **voice pack** overrides for dynamic text lines and UI panel modifications.
- **Event projection** maps durable session events into pet-activity states guiding pet animations and inner voice reactions.

This page dives into the detailed implementation and data flow of these interconnected parts.

---

## 1. Pet Registry: Multi-source Pet Manifest Loading and Normalization

### Purpose

The **Pet Registry** acts as the authoritative catalog of all pets known at runtime. It supports transparent aggregation of pets from:

1. Built-in package assets under `assets/` (e.g., `assets/whale`)
2. Hatch-pet directory (`$CODEX_HOME/pets` or `~/.codex/pets`)
3. The host application pet directory (`$DSH_HOME/pets`)
4. Embedded manifest entries via configuration (`PetConfig.pets`)

The registry merges these sources with later sources overriding earlier ones by pet ID.

### Pet Manifest Contract

Each pet is represented as a directory containing a JSON manifest (`pet.json`) plus associated image or model assets:

- Manifest follows **Codex/hatch-pet contract**: usually an 8x9 (columns x rows) atlas of 192x208 px cells.
- Supports **manifest v1** (legacy) and **manifest v2** (structured & validated) formats.
- Renderer kinds: `sprite2d` (atlas-based), `live2d` (Cubism models), or `frames2d` (structured frame sequences).
- Pet attributes include id, displayName, license, description, sprite sheet paths, frame counts, track durations, animation sequences, and remarks (text lines for interactions).
  
### Key Constants and Defaults

- `PET_ROW_ORDER`: fixed row animation states (e.g., idle, running, waving).
- `DEFAULT_PET_CELL`: atlas cell size `{width: 192, height: 208}`.
- `DEFAULT_FRAME_COUNTS`: default per-row frame counts `[6,8,8,4,5,8,6,6,6]`.
- `DEFAULT_TRACK_PATTERNS`: default animation durations and loop settings per animation state.

### Core Functions & Types

- `loadPetRegistry(...)`: scans all source directories, loads and normalizes pet manifests, verifies asset paths, and rejects unsafe or malformed entries.
- `resolvePetManifest(rawManifest, rootDirectory, options?)`: normalizes and validates a raw pet manifest merging defaults and applying manifest-v2 validation.
- Asset URLs are constructed with path-safe encoding for `/pet/<id>/` serving.
- Remarks are normalized into typed pools (e.g., `pet`, `feed`) for interaction text.
- Voice packs (`voice.json`) are merged and normalized separately to overlay custom chatter lines or panel UI text.

### Data Flow

```mermaid
flowchart TD
  A[Pet Sources]
  A1[Package assets: assets/]
  A2[Codex pets: $CODEX_HOME/pets]
  A3[DSH user pets: $DSH_HOME/pets]
  A4[Config manifests: PetConfig.pets]

  subgraph "Sources"
    A1 --> B[pet.json + assets]
    A2 --> B
    A3 --> B
    A4 --> B
  end

  B --> C[resolvePetManifest()]
  C --> D[PetRegistry (normalized entries)]

  style A1 fill:#f9f,stroke:#333,stroke-width:1px
  style A2 fill:#f9f,stroke:#333,stroke-width:1px
  style A3 fill:#f9f,stroke:#333,stroke-width:1px
  style A4 fill:#f9f,stroke:#333,stroke-width:1px
  style B fill:#bfdbff,stroke:#333,stroke-width:1.5px
  style C fill:#f0f0f0,stroke:#333,stroke-width:1px
  style D fill:#bbffbb,stroke:#333,stroke-width:1.5px
```

This layering allows adding pets without runtime code changes by simply dropping valid pet directories or composing manifests.

**Sources:**  
`packages/dsh-pet/src/registry.ts:1-158`  
`packages/dsh-pet/src/registry.test.ts:1-153`  
`packages/dsh-pet/assets/whale/pet.json`  
`packages/dsh-pet/assets/whale-refined/pet.json`

---

## 2. Pet Host Service

### Role

The **PetService** class mediates runtime pet state, persistency, and higher-level user interactions. It:

- Keeps current selected pet
- Manages scene state (phases like idle, thinking)
- Handles ledger entries like affinity scores and treat counts
- Coordinates event-driven updates (e.g., session projections)

The PetService depends on the **PetRegistry** to list available pets and retrieve manifest data.

### Interaction with Registry

- `PetService` constructor receives a `PetRegistry` instance.
- Exposes methods to query the registry, get/set current pet, and access aggregated voice packs and remarks.
- Persistence stores selections and preferences in a dedicated directory (`persistDir`).

### Example (Test Setup)

In tests, PetService is constructed using a runtime registry loading from a temporary directory with asset files:

```ts
const registry = loadPetRegistry({ packageRoot: dir, petsDir: '', dshPetsDir: '' })
const service = new PetService(ctx, { persistDir: join(dir, 'home'), registry })
```

**Sources:**  
`packages/dsh-pet/tests/routes.spec.ts:9-55`

---

## 3. HTTP Routes: Secure Asset & API Serving

### Route Structure

Two principal route prefixes are exposed by PetService:

| Route Prefix                      | Purpose                          |
|----------------------------------|---------------------------------|
| `/api/pet/*`                     | JSON service API endpoints       |
| `/pet/<id>/*`                    | Serve static pet assets          |

- The API returns JSON data about pets, current state, diagnostics.
- Asset routes serve pet manifests, sprite atlases, previews, Live2D models, and decorations.
- Each pet's assets live under `/pet/<id>/`; this includes manifest files (`pet.json`), image atlases, preview images, and for live2d pets, model resources.

### Asset Security

- The routes enforce **realpath containment**: asset requests can only serve files physically inside the pet directory or its allowed closures; symlinks escaping roots are forbidden.
- Path segments are validated to prevent directory traversal (`../`) or absolute paths.
- Maximum size caps are enforced per asset class (manifest, image, model).
- Supported mime types for images and JSON are explicitly recognized.
- Requests failing validation or method checks receive 403, 404, or 405 HTTP errors accordingly.

### Route Creation Helpers

- `makePetRoutes({service, ctx})` generates route tables for the above prefixes.
- `guard(ctx, req, res)` enforces loopback-only or paired-device cookie permissions.
- Routes wrap async service calls and JSON responses with proper error handling and 304 caching support.

### Example Path Handling Logic

- Validate requested `<id>` exists in registry.
- Check requested file path normalized and contained.
- Stream or serve file with appropriate content-type.
- Handle caching headers and size caps.

### Supported Assets & Limits

| Asset Type          | Max Size            |
|---------------------|---------------------|
| Manifest (pet.json) | 64 KB               |
| Image (spritesheets)| 20 MB               |
| Model (Live2D, M3)  | 32 MB               |

**Sources:**  
`packages/dsh-pet/src/routes.ts:1-166`  
`packages/dsh-pet/tests/routes.spec.ts:1-157`

---

## 4. Manifest-v2 Parsing and Validation

The pet registry depends on parsing manifests strictly per **manifest-v2 schema**:

- Fails closed on unknown keys or invalid paths.
- Differentiates renderer kinds: `sprite2d`, `live2d`, `frames2d`.
- Checks required fields (`id`, `displayName`, `license`, and correct renderer block).
- Uses fallback defaults on missing optional fields.
- V1 manifests (no `petManifestVersion` field) are compat-read as `sprite2d` with migration hints.
- Live2D manifests require `.model3.json` files and motions mapping.

Manifest parsing uses the top-level `parsePetManifest(rawManifest, sourceDirectory)` entry point.

**Sources:**  
`packages/dsh-pet/src/manifest-v2.ts:1-159`  
`packages/dsh-pet/src/manifest-v2.test.ts:1-178`  
`packages/dsh-pet/contracts/pet-manifest-v2.schema.json`

---

## 5. Decorations Support

The pet system supports **decorations** which augment pets with simple frame-cell animations representing status effects or mood enhancers:

- Decoration manifests live in subfolders (e.g. `assets/decorations/whale`).
- They define an API version, id, displayName, licenses, atlas images, cell sizes, columns, frame milliseconds, and animation phases.
- Decoration assets and their manifests are served via the same `/pet/<id>/` routes.
- Decorations adhere to similar asset security and size caps.

**Sources:**  
`packages/dsh-pet/src/decoration.ts`  
`packages/dsh-pet/tests/routes.spec.ts:37-51`

---

## 6. Event Projection: Mapping Session Events to Pet Visual Phases

The **event-projection** module maps durable session events (e.g., turn start/end, tool calls/results) into pet visual **activity phases** and inner chatter.

### Key concepts:

- Maintains a per-session `ProjectionRuntime`.
- Tracks active tool calls, test tool invocations.
- Generates pet state inputs `{ phase, line }` reflecting the current session status.
- Wakes inner **whispers** for outcomes (success/failure/test passes).
- Integrates with the chatter system to deliver meaningful and thematic pet status lines.

This projection feeds pet animation state machines and inner voice behaviors, ensuring pets properly react to the user’s workflow.

```mermaid
flowchart LR
  S[Session Event Stream] --> P[ProjectionRuntime]
  P --> PetStateInput[PetStateInput {phase, line}]
  P --> Whisper[Inner Whisper]
  PetStateInput --> PetRenderer
  Whisper --> PetChatterSystem
```

**Sources:**  
`packages/dsh-pet/src/event-projection.ts:1-171`

---

## 7. Chatter and Voice Packs: Dynamic Pet Speech and UI

### Chatter System

The pet chatter module manages:

- **Status voice**: rotating per-scene text pools that provide contextual pet bubble messages.
- **Murmur engine**: inner voice whispers triggered by situations and outcomes.
- Supports multiple **status scenes** (`prepare`, `waiting`, `thinking`, `review`, `done`, `failed`, etc.).
- Categorizes tools into families for friendlier status lines.
- Enforces deterministic round-robin cycling of lines for liveliness without flicker or randomness.

### Voice Packs

- Voice packs allow pets or users to override built-in chat pools and panel UI labels/statistics.
- They are JSON files (`voice.json`) layered on top of built-in lines via normalized merging.
- Voice pack lines are length capped and forbidden from including unapproved placeholders.
- Provide hover panel action button labels and stat formats.
- Attach remarks and affinity rank name overrides.

Voice packs are merged at runtime and their overrides affect both UI and chatter without code changes.

**Sources:**  
`packages/dsh-pet/src/chatter.ts`  
`packages/dsh-pet/src/voice-pack.ts`

---

## Summary Mermaid Diagram: Natural Language to Code Entities Mapping

```mermaid
graph TD
  NL_Pets["Natural Language: Pets"]
  NL_Registry["Pet Registry"]
  NL_Service["PetService"]
  NL_Routes["HTTP Routes (/api/pet/*, /pet/<id>/*)"]
  NL_Manifest["Manifest-v2"]
  NL_Security["Asset Security"]
  NL_Decorations["Decorations"]
  NL_Projection["Event Projection"]
  NL_Chatter["Chatter & Voice Packs"]

  CE_Registry["Code: loadPetRegistry(), resolvePetManifest()"]
  CE_Service["Code: PetService class"]
  CE_Routes["Code: makePetRoutes(), guard(), routes.ts"]
  CE_Manifest["Code: parsePetManifest(), manifest-v2.ts"]
  CE_Security["Code: containedRealpath(), path validation"]
  CE_Decorations["Code: parseDecorationManifest(), decoration.ts"]
  CE_Projection["Code: projectOfficialEvent(), ProjectionRuntime"]
  CE_Chatter["Code: StatusVoice, WhisperEngine, chatter.ts, voice-pack.ts"]

  NL_Pets --> CE_Registry
  NL_Registry --> CE_Service
  NL_Service --> CE_Routes
  NL_Pets --> CE_Manifest
  NL_Pets --> CE_Decorations
  NL_Pets --> CE_Chatter
  CE_Routes --> CE_Security
  CE_Projection --> CE_Chatter
  CE_Projection --> CE_Service
```

**Sources:** Aggregated from all above listed files.

---

# Notes for Developers

- Adding a new pet only requires dropping a directory with a valid `pet.json` and associated assets to one of the scanned pet directories.
- Use `loadPetRegistry()` to load pets programmatically and retrieve `PetEntryView` elements for UI rendering.
- The pet asset routes enforce strict path containment to prevent serving arbitrary files.
- The manifest-v2 format is authoritative; validate new pets accordingly.
- Voice packs enable customization of pet voice lines and UI labeling without recompilation.
- Event projection is critical for meaningful pet reactions; ensure session events conform to DSH session vocabulary.
- Decoration assets add visual flair and are integrated seamlessly by the registry and routes.

---

# References

- `packages/dsh-pet/src/registry.ts`  
- `packages/dsh-pet/src/service.ts` (PetService class referenced indirectly)  
- `packages/dsh-pet/src/routes.ts`  
- `packages/dsh-pet/src/manifest-v2.ts`  
- `packages/dsh-pet/src/decoration.ts`  
- `packages/dsh-pet/src/event-projection.ts`  
- `packages/dsh-pet/src/chatter.ts`  
- `packages/dsh-pet/src/voice-pack.ts`  
- `packages/dsh-pet/tests/routes.spec.ts`  
- `packages/dsh-pet/src/registry.test.ts`  

This completes the detailed technical overview of the Pet Host Service, Registry & Routes subsystem.

---

