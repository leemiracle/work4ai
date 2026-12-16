<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-dsh · page 4 Pinned Knowledge Assets · fetched 2026-11-12 -->

# Pinned Knowledge Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- packages/knowledge/drama/LICENSE.upstream
- packages/knowledge/drama/manifest.json

</details>



This page provides a high-level overview of the pinned knowledge assets within the `packages/knowledge` directory. These assets represent the core skill suites that empower the `oh-story-dsh` plugin, enabling it to offer specialized creative workbenches. We will cover the four main upstream skill suites, their manifests, the hash verification process, and the synchronization workflow. For detailed information on each topic, please refer to the linked child pages.

The `packages/knowledge` directory [packages/knowledge/drama/LICENSE.upstream:1-21]() contains four distinct skill suites: `oh-story`, `drama`, `novel-to-game`, and `video-recap`. These are not developed directly within this repository but are "pinned" from upstream sources. This pinning ensures that the plugin operates with a known, stable set of skills, while also providing a mechanism to track and update them.

## Upstream Skill Suites

The `oh-story-dsh` plugin integrates with four primary upstream skill suites, each residing in its own subdirectory within `packages/knowledge`. These suites provide the foundational knowledge and capabilities for the various creative workbenches offered by the plugin.

*   **`oh-story`**: This suite underpins the general "Oh Story" creative workbench.
*   **`drama`**: This suite, located at `packages/knowledge/drama` [packages/knowledge/drama/LICENSE.upstream:1-21](), provides the skills necessary for the short-drama production workbench. An example of its manifest can be seen in `packages/knowledge/drama/manifest.json` [packages/knowledge/drama/manifest.json:1-183]().
*   **`novel-to-game`**: This suite supports the "Novel to Game" adaptation process.
*   **`video-recap`**: This suite enables the video recap and editing functionalities.

Each of these directories contains the skill definitions, agent configurations, and reference documents that the plugin utilizes.

Sources:
- [packages/knowledge/drama/LICENSE.upstream:1-21]()
- [packages/knowledge/drama/manifest.json:1-183]()

## Asset Manifests and Hash Verification

Each pinned knowledge asset suite includes a `manifest.json` file, such as `packages/knowledge/drama/manifest.json` [packages/knowledge/drama/manifest.json:1-183](). This manifest serves as a critical component for managing and verifying the integrity of the pinned assets. It records metadata about the upstream repository, the specific commit hash from which the assets were pulled, and a list of all included files along with their SHA256 hashes and byte sizes.

The `manifest.json` ensures that the local copies of the knowledge assets are exactly what is expected from the upstream source. The `sha256` hashes for each file are used to detect any unauthorized or accidental modifications to the pinned assets. This mechanism is crucial for maintaining the reliability and security of the plugin's knowledge base.

For details on how these manifests are used for integrity checks and synchronization, see [Asset Manifests, Sync and Parity Checks](#4.1).

Sources:
- [packages/knowledge/drama/manifest.json:1-183]()

## Synchronization Workflow and Parity Checks

The process of updating and verifying the pinned knowledge assets involves a specific synchronization workflow. This workflow is designed to pull the latest versions of the assets from their respective upstream repositories and then verify their integrity against the `manifest.json`.

The `CONTRIBUTING.md` [CONTRIBUTING.md:40-47]() outlines the commands used for local synchronization:
*   `pnpm assets:sync:story`
*   `pnpm assets:sync:drama`
*   `pnpm assets:sync:video`
*   `pnpm assets:check`

These commands facilitate pulling from adjacent upstream checkouts and then performing hash integrity checks. It is explicitly stated that "同步提交必须连同 manifest 更新一起评审。不要手工修改固定资产后绕过哈希校验。" (Synchronization commits must be reviewed along with manifest updates. Do not manually modify pinned assets to bypass hash verification.) [CONTRIBUTING.md:48-49](). This emphasizes the importance of maintaining parity with upstream and ensuring that any changes are properly reflected in the manifests.

For a comprehensive understanding of the synchronization process, including how parity checks guard against upstream drift, refer to [Asset Manifests, Sync and Parity Checks](#4.1).

Sources:
- [CONTRIBUTING.md:40-49]()

## Bridging Natural Language Space to Code Entity Space

The following diagram illustrates how the conceptual "Pinned Knowledge Assets" translate into concrete code entities within the `oh-story-dsh` codebase. It highlights the relationship between the high-level skill suites and their physical location and verification mechanisms.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Pinned Knowledge Assets"]
        B["Upstream Skill Suites"]
        C["Manifests & Verification"]
        D["Synchronization Workflow"]
    end

    subgraph "Code Entity Space"
        E["packages/knowledge"]
        F["packages/knowledge/oh-story"]
        G["packages/knowledge/drama"]
        H["packages/knowledge/novel-to-game"]
        I["packages/knowledge/video-recap"]
        J["manifest.json"]
        K["SHA256 Hashes"]
        L["pnpm assets:sync:*"]
        M["pnpm assets:check"]
        N["CONTRIBUTING.md"]
    end

    A --> B
    A --> C
    A --> D

    B --> F
    B --> G
    B --> H
    B --> I

    E --> F
    E --> G
    E --> H
    E --> I

    F --> J
    G --> J
    H --> J
    I --> J

    J --> K
    C --> J
    C --> K

    D --> L
    D --> M
    D --> N

    L --> F
    L --> G
    L --> H
    L --> I

    M --> J
    M --> K
```
Title: "Pinned Knowledge Assets: Natural Language to Code Entity Mapping"
Sources:
- [packages/knowledge/drama/manifest.json:1-183]()
- [CONTRIBUTING.md:40-47]()

## Case Study: `short-drama-assets` Skill Anatomy

To provide a concrete example of a pinned knowledge asset, the `short-drama-assets` skill within the `drama` suite serves as an excellent case study. This skill includes various components that are typical of a well-defined knowledge asset.

The `manifest.json` for `drama` [packages/knowledge/drama/manifest.json:1-183]() lists numerous files under `skills/short-drama-assets/`, including:
*   `SKILL.md`: The primary documentation for the skill [packages/knowledge/drama/manifest.json:28-31]().
*   `agents/openai.yaml`: Agent configurations [packages/knowledge/drama/manifest.json:32-34]().
*   `assets/*.jsonl`: Example JSONL assets like `character-look.example.jsonl` [packages/knowledge/drama/manifest.json:38-40]() and `continuity.example.jsonl` [packages/knowledge/drama/manifest.json:41-43]().
*   `references/*.md`: Reference documents such as `identity-vs-variant.md` [packages/knowledge/drama/manifest.json:98-100]() and `stage-contract.md` [packages/knowledge/drama/manifest.json:118-121]().

These files collectively define the capabilities and knowledge base for the `short-drama-assets` skill. Understanding their structure and purpose is key to working with the drama production workbench.

For an in-depth exploration of the `short-drama-assets` skill, including its `SKILL.md`, agent configurations, example JSONL assets, and the various reference documents (identity vs variant, continuity lock/delta, stage contract, occurrence extraction), please see [short-drama-assets Skill Anatomy](#4.2).

Sources:
- [packages/knowledge/drama/manifest.json:1-183]()

## Workflow Diagram: Syncing and Checking Pinned Assets

The following diagram illustrates the typical workflow for synchronizing and verifying pinned knowledge assets, as described in the `CONTRIBUTING.md` [CONTRIBUTING.md:40-47]().

```mermaid
graph TD
    A["Developer Action: Update Upstream Checkout"] --> B["OH_STORY_UPSTREAM_DIR=/path/to/oh-story-claudecode"]
    B --> C["DRAMA_SKILLS_UPSTREAM_DIR=/path/to/drama-skills"]
    C --> D["VIDEO_RECAP_UPSTREAM_DIR=/path/to/video-recap-skills"]

    D --> E["pnpm assets:sync:story"]
    D --> F["pnpm assets:sync:drama"]
    D --> G["pnpm assets:sync:video"]

    E --> H["Update packages/knowledge/oh-story"]
    F --> I["Update packages/knowledge/drama"]
    G --> J["Update packages/knowledge/video-recap"]

    H --> K["Update manifest.json (oh-story)"]
    I --> L["Update manifest.json (drama)"]
    J --> M["Update manifest.json (video-recap)"]

    K --> N["pnpm assets:check"]
    L --> N
    M --> N

    N --> O{"Manifests & Hashes Match?"}
    O -- "Yes" --> P["Assets are Synchronized and Verified"]
    O -- "No" --> Q["Error: Hash Mismatch / Manual Modification Detected"]

    P --> R["Commit Changes (including manifest updates)"]
    Q --> S["Investigate and Resolve Discrepancy"]
```
Title: "Pinned Knowledge Assets Synchronization and Verification Workflow"
Sources:
- [CONTRIBUTING.md:40-49]()

---

