<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 5 Visual Consistency & Character System · fetched 2026-11-12 -->

# Visual Consistency & Character System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- docs/stage21-asset-consistency-plan.md
- lib/cameo-vision.ts
- lib/character-dna.ts
- lib/consistency-policy.ts
- services/cameo-retry.ts
- services/lipsync.service.ts
- tests/cameo-retry-multi.test.ts
- tests/cameo-retry.test.ts
- tests/cameo-storyboard-widgets.test.tsx
- tests/locked-characters-routing.test.ts
- tests/v12-2-1-asset-memory.test.ts
- tests/v12-2-8-cameo-retry-upgrade.test.ts
- tests/v2-21-character-dna.test.ts
- tests/v2-21-lipsync.test.ts
- tests/v2-21-pacing-audit.test.ts

</details>



The **Visual Consistency & Character System** is a multi-layered architectural framework designed to solve the "identity drift" problem inherent in AI video generation. It ensures that characters and styles remain stable across hundreds of shots, multiple episodes, and different projects by combining high-dimensional **Character DNA**, a deterministic **Consistency Policy**, and an automated **Vision-based Quality Loop**.

## System Overview

The system bridges the gap between abstract script descriptions and concrete visual assets using four core pillars:

1.  **Character DNA**: High-dimensional structural descriptions extracted via Vision LLMs.
2.  **Consistency Policy**: A prioritized routing engine that selects the best reference images (`cref`/`sref`) for every shot.
3.  **Cameo IP System**: A persistence layer for "locking" character faces and managing global asset memory.
4.  **Style Bible**: A visual anchor system that enforces genre-specific aesthetics.

### Architecture Diagram: Natural Language to Code Entity Space

This diagram illustrates how a character name in a script is resolved into specific code entities and database records to ensure visual stability.

Character Resolution Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        Script["'Lin Xiaoman' in Script Beat"]
    end

    subgraph "Code Entity Space (lib/consistency-policy.ts)"
        Match["matchLockedCharactersInShot()"]
        Pick["pickConsistencyRefs()"]
        Policy["ConsistencyPolicy Engine"]
    end

    subgraph "Persistence Space (lib/db.ts)"
        DNA_DB[("project_assets (type='character-dna')")]
        Cameo_DB[("global_assets (type='character')")]
        Lock_DB[("project_locked_characters")]
    end

    Script --> Match
    Match -- "Normalized Name" --> Lock_DB
    Lock_DB -- "imageUrl + cw" --> Pick
    DNA_DB -- "promptBlock" --> Pick
    Pick -- "ConsistencyPick Object" --> Generator["Image/Video Provider"]

    style Script stroke-dasharray: 5 5
```
Sources: [lib/consistency-policy.ts:99-143](), [lib/character-dna.ts:191-205](), [docs/stage21-asset-consistency-plan.md:52-57]()

---

## 5.1 Character DNA & Consistency Policy
The **Character DNA** system extracts 8 structural dimensions (eye shape, jawline, hair style, etc.) from a character's reference image using `extractCharacterDna`. These features are injected into every prompt via `injectDnaIntoPrompt` to provide a "natural language anchor" alongside visual references.

The **Consistency Policy** acts as the central router. It uses `pickConsistencyRefs` to determine the optimal `--cref` (character reference) and `--sref` (style reference) based on a strict priority order:
*   **cref**: Matched Locked Character > User-Uploaded Face > Character Sheet > First Appearance.
*   **cw (Character Weight)**: Locked faces are pushed to `125` (max constraint), while supporting characters use `80`.

For details, see [Character DNA & Consistency Policy](#5.1).

Sources: [lib/character-dna.ts:7-16](), [lib/character-dna.ts:84-99](), [lib/consistency-policy.ts:148-183](), [lib/consistency-policy.ts:200-210]()

---

## 5.2 Cameo IP & Character Marketplace
The **Cameo IP** system allows users to "lock" specific faces for recurring characters. This data is stored in the `global_assets` repository, which supports vector embedding search via `findSimilarGlobalAssets`. 

The system implements an automated **Cameo Vision Retry** loop:
1.  **Scoring**: `scoreShotConsistency` evaluates a generated frame against the reference.
2.  **Retry**: If the score is `< 75`, `evaluateAndRetry` triggers a regeneration with boosted `cw` and additional `sref` anchors.
3.  **Drift Detection**: `detectDriftOutliers` uses image embeddings to identify frames where the character's identity has drifted too far from the project average.

For details, see [Cameo IP & Character Marketplace](#5.2).

### Logic Flow: Cameo Quality Loop
```mermaid
graph LR
    subgraph "lib/cameo-vision.ts"
        Score["scoreShotConsistency()"]
    end

    subgraph "services/cameo-retry.ts"
        Retry["evaluateAndRetry()"]
        Boost["Boost CW + Add srefs"]
    end

    subgraph "lib/drift-detect.ts"
        Drift["detectDriftOutliers()"]
    end

    Gen["Generated Shot"] --> Score
    Score -- "Score < 75" --> Retry
    Retry --> Boost --> Gen
    Gen --> Drift
    Drift -- "Identity Drift" --> Mark["Mark for Human Review"]
```
Sources: [services/cameo-retry.ts:4-11](), [services/cameo-retry.ts:117-180](), [lib/cameo-vision.ts:229-245](), [docs/stage21-asset-consistency-plan.md:70-74]()

---

## 5.3 Style Bible & Image Routing
The **Style Bible** serves as the visual "source of truth" for a project's aesthetic. It consists of high-quality anchor frames generated at the start of the pipeline.

The **Image Router** dynamically selects the generation engine based on the complexity of the consistency requirements:
*   **0-2 References**: Routed to Midjourney for high-fidelity single-subject locking.
*   **≥3 References**: Routed to **MiniMax-Multi** or specialized LoRA chains to handle complex multi-character interactions within a single frame.

For details, see [Style Bible & Image Routing](#5.3).

Sources: [docs/stage21-asset-consistency-plan.md:14-15](), [CHANGELOG.md:14-20](), [CHANGELOG.md:58-60]()

---

## Character Consistency Data Schema

| Entity | Code Reference | Key Fields | Purpose |
| :--- | :--- | :--- | :--- |
| **CharacterDna** | `CharacterDna` | `signature`, `promptBlock` | Natural language visual anchors |
| **LockedCharacter** | `LockedCharacter` | `name`, `imageUrl`, `cw` | User-defined identity locking |
| **ConsistencyPick** | `ConsistencyPick` | `cref`, `sref`, `cw` | Final parameters for AI providers |
| **ShotResult** | `ShotConsistencyResult`| `score`, `dimensions` | Quality gate metrics |

Sources: [lib/character-dna.ts:21-39](), [lib/consistency-policy.ts:29-46](), [lib/consistency-policy.ts:76-97](), [lib/cameo-vision.ts:238-250]()

---

