<!-- source: DeepWiki mcp.deepwiki.com · repo cathrynlavery/diagram-design · page 8 Architecture Decision Records & Docs Contracts · fetched 2026-11-19 -->

# Architecture Decision Records & Docs Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md](docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md)
- [docs/adr/0007-new-layout-grammars.md](docs/adr/0007-new-layout-grammars.md)
- [scripts/test-verify-semantic-motion.py](scripts/test-verify-semantic-motion.py)
- [scripts/verify-semantic-motion.py](scripts/verify-semantic-motion.py)
- [skills/diagram-design/references/semantic-patterns.md](skills/diagram-design/references/semantic-patterns.md)

</details>



This page provides an index and high-level summaries of the twelve Architecture Decision Records (ADRs) that document key design decisions within the `diagram-design` codebase. These ADRs serve as stable references for understanding the rationale behind the system's current architecture and behavior. Each entry briefly covers the context that led to the decision, the decision itself, and its consequences for the system.

Beyond the ADRs, this page also introduces the concept of "Documentation Contracts," which are automated checks enforced by the CI pipeline to ensure consistency and accuracy across various documentation artifacts and the codebase itself.

For detailed information on each ADR, including specific enforcement mechanisms and code examples, please refer to the child page: [ADR Index & Summaries](#8.1). For a deep dive into the documentation contracts and their enforcement, see [Docs Sync & Documentation Contracts](#8.2).

## Overview of Architecture Decisions

The `diagram-design` project relies on a set of foundational decisions that govern its behavior, maintainability, and extensibility. These decisions are formally documented as ADRs to ensure clarity and provide a historical record of significant architectural choices. They cover aspects ranging from motion control and documentation consistency to geometric validation, client profile management, and the evolution of the visual type taxonomy.

The following diagram illustrates the relationships between the ADRs and the core components they influence:

```mermaid
graph TD
    subgraph "Architecture Decision Records"
        ADR0001["ADR 0001: Static by default; one pinned motion controller"]
        ADR0002["ADR 0002: Semantic patterns do not expand the type taxonomy"]
        ADR0003["ADR 0003: Reveal is the only sanctioned autoplay"]
        ADR0004["ADR 0004: SKILL.md byte cap and trigger-rich description"]
        ADR0005["ADR 0005: Label geometry is verified"]
        ADR0006["ADR 0006: Client profiles use marker-first resolution"]
        ADR0007["ADR 0007: Ten new layout grammars (28 → 38 visual types)"]
        ADR0008["ADR 0008: Shared plugin root"]
        ADR0009["ADR 0009: Versions bumped on main after merge"]
        ADR0010["ADR 0010: Block registry metadata contract"]
        ADR0012["ADR 0012: Architecture delta is a new layout grammar"]
    end

    subgraph "Core Components & Validation"
        MotionControl["Motion Control (template-motion.html)"]
        Taxonomy["Diagram Type Taxonomy (42 types)"]
        SKILLMD["SKILL.md"]
        GeometryValidation["Geometry Validation (verify-geometry.py)"]
        ClientProfiles["Client Profiles (~/.diagram-design/profiles/)"]
        DocsSync["Documentation Sync (verify-docs-sync.py)"]
        SelfCheck["Self-Check (self_check.py)"]
        PluginRoot["Shared Plugin Root"]
        VersionManagement["Version Management (bump-plugin-version.py)"]
        BlockRegistry["Block Registry"]
        ArchitectureDelta["Architecture Delta Type"]
    end

    ADR0001 --> MotionControl
    ADR0003 --> MotionControl
    ADR0001 --> SelfCheck
    ADR0003 --> SelfCheck

    ADR0002 --> Taxonomy
    ADR0007 --> Taxonomy
    ADR0012 --> Taxonomy
    ADR0002 --> DocsSync
    ADR0007 --> DocsSync
    ADR0012 --> DocsSync

    ADR0004 --> SKILLMD
    ADR0004 --> DocsSync

    ADR0005 --> GeometryValidation
    ADR0005 --> SelfCheck

    ADR0006 --> ClientProfiles
    ADR0006 --> DocsSync

    ADR0008 --> PluginRoot
    ADR0008 --> DocsSync

    ADR0009 --> VersionManagement
    ADR0009 --> DocsSync

    ADR0010 --> BlockRegistry
    ADR0010 --> DocsSync

    ADR0012 --> ArchitectureDelta
```
Sources: [docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md](), [docs/adr/0007-new-layout-grammars.md](), [docs/adr/0012-architecture-delta.md]()

## ADR 0001: Static by Default; One Pinned Motion Controller

This ADR establishes that diagrams are static and script-free by default. When motion is desired, a diagram may include exactly one `<script data-diagram-controls>` block, which must byte-match the reviewed controller in `assets/template-motion.html`. This decision minimizes the security surface and review burden associated with inline JavaScript in shareable HTML files. The integrity of the motion controller is enforced by SHA-256 checks in `lint-skin.py` and string equality checks in `verify-motion.py`, with `scripts/self_check.py` repeating the check for installed agents.
For details, see [ADR Index & Summaries](#8.1).

Sources: [docs/adr/0001-static-by-default-single-pinned-controller.md](), [scripts/test-self-check.py:100-103]()

## ADR 0002: Semantic Patterns Do Not Expand the Type Taxonomy

This ADR dictates that semantic patterns, which describe system behavior, do not introduce new visual diagram types. Instead, each of the nine semantic patterns routes to the nearest existing visual type for layout. This approach prevents the diagram taxonomy from ballooning and ensures that new behaviors are modeled using existing layout grammars. The visual type count is a stable, verifiable claim (currently 42) and is verified by `scripts/verify-semantic-motion.py` and `scripts/verify-docs-sync.py`.
For details, see [ADR Index & Summaries](#8.1).

Sources: [docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md](), [scripts/verify-semantic-motion.py:31](), [skills/diagram-design/references/semantic-patterns.md:1-3]()

## ADR 0003: Reveal is the Only Sanctioned Autoplay

This ADR clarifies that only the `reveal` motion mode is permitted to autoplay on initial load, and it does so only once. This decision addresses the potential contradiction between the anti-pattern of "autoplay on load" and the `reveal` mode's behavior. Other motion modes, such as `step` and `loop`, require user initiation or are CSS-scoped. All modes default to a complete static frame under `prefers-reduced-motion: reduce` or without JavaScript.
For details, see [ADR Index & Summaries](#8.1).

Sources: [docs/adr/0003-reveal-is-the-only-sanctioned-autoplay.md]()

## ADR 0004: SKILL.md Byte Cap and Trigger-Rich Description

This ADR establishes two rules for `SKILL.md`: first, its frontmatter `description` must explicitly name every visual type, import format, and major feature to ensure the skill is discoverable by agents. Second, a `MAX_SKILL_BYTES` cap of 40,000 bytes is enforced by `scripts/verify-semantic-motion.py` to keep the file lean. This prioritizes the description's routing surface over body prose, ensuring that the skill is invoked correctly.
For details, see [ADR Index & Summaries](#8.1).

Sources: [docs/adr/0004-skill-md-byte-cap-and-trigger-rich-description.md](), [scripts/verify-semantic-motion.py:30]()

## ADR 0005: Label Geometry is Verified

This ADR introduces an explicit rule and automated verification for label placement to prevent labels from being clipped by nodes. The `scripts/verify-geometry.py` script parses `<rect>` coordinates and reports label masks that overlap nodes declared later in the document. This ensures that labels remain visible and correctly positioned, addressing a defect previously only visible during rendering. The checker uses shape heuristics (e.g., `NODE_MIN_W`, `NODE_MIN_H`, `MASK_MIN_W`, `MASK_MAX_W`, `MASK_MIN_H`, `MASK_MAX_H`) to identify nodes and label masks.
For details, see [ADR Index & Summaries](#8.1).

The `verify-geometry.py` script identifies potential issues by comparing the bounding boxes of `<rect>` elements. It distinguishes between nodes (larger rectangles) and label masks (smaller, specific-dimension rectangles). A finding is reported if a label mask overlaps a node that is painted *after* the mask in the SVG document order, causing the label to be clipped.

```mermaid
graph TD
    A[Start] --> B{Parse HTML for <rect> elements};
    B --> C{Filter Rects into Nodes and Masks};
    C --> D{For each Mask};
    D --> E{For each Node};
    E --> F{Is Node painted AFTER Mask?};
    F -- Yes --> G{Do Mask and Node Overlap?};
    G -- Yes --> H{Is Mask fully contained in Node?};
    H -- No --> I[Report Finding: Label clipped by Node];
    H -- Yes --> J[Continue (Badge chip is legal)];
    G -- No --> K[Continue (No overlap)];
    F -- No --> L[Continue (Node painted before Mask is legal)];
    I --> M[End];
    J --> M;
    K --> M;
    L --> M;

    classDef rectStyle fill:#f9f,stroke:#333,stroke-width:2px;
    class B,C,D,E,F,G,H,I,J,K,L,M rectStyle;
```
Sources: [docs/adr/0005-label-geometry-is-verified.md](), [scripts/verify-geometry.py:111-134](), [scripts/verify-geometry.py:51-56]()

## ADR 0006: Client Profiles Use Marker-First Resolution

This ADR establishes that client profiles are stored as full style-guide snapshots in `~/.diagram-design/profiles/`. An optional project-root `.diagram-design` marker selects an active profile, which is then read directly. This "marker-first resolution" ensures that profiles survive plugin updates, prevents races between parallel projects, and isolates marker projects from shared mutable state. The decision explicitly rejects in-install storage, token-only override merging, and central path-to-profile indexing.
For details, see [ADR Index & Summaries](#8.1).

The `profile` command, implemented in `commands/profile.md` and `prompts/profile.md`, is responsible for managing these client profiles. It routes various sub-commands like `list`, `save`, `load`, `show`, `update`, `reset`, and `delete` to the underlying profile management logic, always deferring to `references/profiles.md` as the source of truth for validation and behavior.

```mermaid
graph TD
    A[User invokes `profile` command] --> B{Check arguments};
    B -- No arguments --> C[List profiles];
    B -- Bare <name> --> D[Load <name>];
    B -- `save [name]` --> E[Save profile];
    B -- `load [name]` --> D;
    B -- `show` --> F[Show active profile];
    B -- `update [name]` --> G[Update profile];
    B -- `reset` --> H[Reset profile];
    B -- `delete [name]` --> I[Delete profile];
    B -- Unknown verb/extra arg --> J[Show accepted forms and stop];

    C --> K[Report active profile];
    D --> L{Resolve current skill directory};
    L --> M{Check for `.diagram-design` project marker};
    M -- Marker present --> N[Read profile directly from marker path];
    M -- No marker --> O[Copy profile into installed working file];
    N --> P[Verify destination];
    O --> P;
    P --> K;
    E --> Q[Confirm overwrite];
    Q -- Yes --> R[Save profile snapshot];
    R --> S[Verify saved profile];
    S --> K;
    F --> K;
    G --> Q;
    H --> Q;
    I --> Q;

    classDef commandStyle fill:#add8e6,stroke:#333,stroke-width:2px;
    class A,C,D,E,F,G,H,I,J commandStyle;
    classDef internalStyle fill:#f0e68c,stroke:#333,stroke-width:2px;
    class B,K,L,M,N,O,P,Q,R,S internalStyle;
```
Sources: [docs/adr/0006-client-profiles-and-marker-first-resolution.md](), [commands/profile.md](), [prompts/profile.md]()

## ADR 0007: Ten New Layout Grammars (28 → 38 Visual Types)

This ADR documents the decision to add ten new visual types, increasing the total from 28 to 38. This expansion was justified by a series of coverage audits that identified genuinely new layout grammars not covered by existing types. Each new type shipped with a full set of supporting artifacts (type reference, examples, gallery tab, routing row, budget row). This decision reinforced the principle from ADR 0002 that new types are added only for new *layout* grammars, not just new *behaviors*.
For details, see [ADR Index & Summaries](#8.1).

Sources: [docs/adr/0007-new-layout-grammars.md:1-27]()

## ADR 0008: Shared Plugin Root

This ADR establishes the use of a single, shared plugin root for all host integrations. This decision simplifies plugin management, ensures consistency across different AI agents (Claude Code, Codex, Factory Droid, Copilot, Pi, Kiro, OpenCode), and streamlines the packaging and versioning process.
For details, see [ADR Index & Summaries](#8.1).

Sources: [docs/adr/0008-shared-plugin-root.md]()

## ADR 0009: Versions Bumped on Main After Merge

This ADR specifies that plugin versions are bumped on the `main` branch *after* a pull request has been merged. This workflow ensures that version bumps are part of the official release history and prevents merge conflicts that could arise from bumping versions in feature branches.
For details, see [ADR Index & Summaries](#8.1).

Sources: [docs/adr/0009-versions-bumped-on-main-after-merge.md]()

## ADR 0010: Block Registry Metadata Contract

This ADR defines a metadata contract for the block registry, particularly for the "Traceable block decomposition" semantic pattern. This pattern routes to the existing Tree type and adds specific SysML-informed vocabulary and requirements for hierarchical, ID-addressable block decomposition. This ensures compliance, auditability, and IP-style documentation without introducing a new layout grammar.
For details, see [ADR Index & Summaries](#8.1).

Sources: [docs/adr/0010-block-registry-metadata-contract.md](), [skills/diagram-design/references/semantic-patterns.md:18]()

## ADR 0012: Architecture Delta is a New Layout Grammar

This ADR documents the addition of "Architecture Delta" as a new visual type, increasing the total count from 41 to 42. This type is justified by its unique layout grammar: synchronized Before · Changes · After topologies with stable identities and an exact change ledger. This represents a genuinely new way of arranging information that was not covered by existing types.
For details, see [ADR Index & Summaries](#8.1).

Sources: [docs/adr/0012-architecture-delta.md](), [docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md:35]()

## Documentation Contracts and CI Enforcement

The integrity of these architectural decisions and the overall quality of the `diagram-design` skill are maintained through a robust Continuous Integration (CI) pipeline that includes various documentation contracts and verification scripts. These contracts ensure consistency, accuracy, and adherence to design principles across the codebase and its documentation.

The primary script enforcing these contracts is `scripts/verify-docs-sync.py`, which checks for sixteen distinct "drift classes." These classes cover a wide range of consistency requirements, including:

*   **Frontmatter Description Hooks:** Ensuring that `SKILL.md`'s description accurately reflects all supported features and types.
*   **Gallery Reachability:** Verifying that all examples in the gallery are correctly linked and accessible.
*   **README Architecture Tree:** Maintaining consistency between the `README.md`'s architecture overview and the actual codebase structure.
*   **Relative Links:** Checking for broken or incorrect relative links within documentation.
*   **Style-Guide Anchors:** Ensuring that internal anchors within the style guide are valid.
*   **Command Routing:** Verifying that commands are correctly routed and documented.
*   **Manifest Description Limits:** Enforcing character limits on plugin manifest descriptions.
*   **Strict Skill Bundler Paths:** Ensuring correct and consistent paths for skill bundling.
*   **Type-Count Prohibition:** Preventing the hardcoding of type counts outside of designated ADRs.
*   **Size-Preset Parity:** Ensuring consistency in size presets across different output formats.
*   **Font Parity and Serif Fallback Order:** Verifying font stack consistency and correct serif fallback.
*   **Type Ramp:** Checking the integrity of the typography ramp.
*   **ADR 0004 Split Routes:** Ensuring that `SKILL.md`'s content is correctly split to adhere to the byte cap.

Additionally, `docs/cookbook.md` provides practical recipes and `docs/superpowers` outlines advanced capabilities, both of which are implicitly covered by the documentation contracts to ensure their accuracy and relevance.

For a detailed breakdown of each drift class and how `scripts/verify-docs-sync.py` enforces these contracts, see [Docs Sync & Documentation Contracts](#8.2).

Sources: [scripts/test-verify-docs-sync.py:35-51](), [scripts/verify-docs-sync.py]()

---

