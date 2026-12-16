<!-- source: DeepWiki mcp.deepwiki.com · repo cathrynlavery/diagram-design · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md](docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md)
- [scripts/lint-skin.py](scripts/lint-skin.py)
- [scripts/test-lint-a11y.py](scripts/test-lint-a11y.py)
- [scripts/test-verify-semantic-motion.py](scripts/test-verify-semantic-motion.py)
- [scripts/verify-semantic-motion.py](scripts/verify-semantic-motion.py)
- [skills/diagram-design/SKILL.md](skills/diagram-design/SKILL.md)
- [skills/diagram-design/assets/template-motion.html](skills/diagram-design/assets/template-motion.html)
- [skills/diagram-design/references/export.md](skills/diagram-design/references/export.md)
- [skills/diagram-design/references/output-spec.md](skills/diagram-design/references/output-spec.md)
- [skills/diagram-design/references/semantic-patterns.md](skills/diagram-design/references/semantic-patterns.md)
- [skills/diagram-design/references/style-guide.md](skills/diagram-design/references/style-guide.md)

</details>



This page defines the codebase-specific terminology, design-system jargon, and abbreviations used throughout the `diagram-design` system. It serves as a technical reference for engineers onboarding to the codebase or designers customizing the visual skin.

## Core System Terms

### Skill / Claude Code Skill
The `diagram-design` repository is structured as a "skill" for Claude Code. It provides a set of instructions and reference materials that allow the LLM to generate specific, high-quality SVG outputs.
*   **Implementation:** Defined by the `SKILL.md` file which acts as the entry point and router for the LLM [skills/diagram-design/SKILL.md:1-13]().
*   **Registration:** The skill is registered by cloning or symlinking the repo into `~/.claude/skills/` [README.md:93-107]().

### Style Guide Gate
A first-run logic check designed to prevent the generation of default-skinned diagrams in a branded project environment.
*   **Logic:** If the `accent` token in `references/style-guide.md` is the default `#eb6c36` (atomic-tangerine), the system pauses to prompt for onboarding [skills/diagram-design/SKILL.md:25-25]().
*   **Detection:** Assume customization if any semantic-role value or typography family differs from shipped defaults [skills/diagram-design/SKILL.md:30-31]().

### Complexity Budget
A constraint-based rule to ensure diagram legibility.
*   **Target Density:** 4/10 [skills/diagram-design/SKILL.md:46-46]().
*   **Limit:** Above 9 nodes, it's probably two diagrams [skills/diagram-design/SKILL.md:47-47]().

### Taste Gate
A pre-output checklist used by the LLM to verify that the generated diagram adheres to the editorial principles (e.g., focal-node rule, no shadows, correct font usage) [skills/diagram-design/references/import-mermaid.md:71-72]().

Sources: [skills/diagram-design/SKILL.md:1-13](), [README.md:93-107](), [skills/diagram-design/SKILL.md:25-25](), [skills/diagram-design/SKILL.md:30-31](), [skills/diagram-design/SKILL.md:46-47](), [skills/diagram-design/references/import-mermaid.md:71-72]()

---

## Design System & Tokens

The system uses **Semantic Tokens**—names that describe the *role* of a color or style rather than its literal value.

### Semantic Color Roles
Defined in `references/style-guide.md`, these roles allow the entire system to be re-skinned by changing a single table.

| Term | Description | Default (Light) | Code Pointer |
| :--- | :--- | :--- | :--- |
| `paper` | The primary background of the diagram. | `#f5f5f5` | [skills/diagram-design/references/style-guide.md:19-19]() |
| `ink` | Primary text and stroke color. | `#2d3142` | [skills/diagram-design/references/style-guide.md:21-21]() |
| `accent` | The focal color, used for 1–2 nodes max. | `#eb6c36` | [skills/diagram-design/references/style-guide.md:26-26]() |
| `muted` | Secondary text and default arrow strokes. | `#4f5d75` | [skills/diagram-design/references/style-guide.md:23-23]() |
| `rule` | Hairline borders (usually 12% opacity ink). | `rgba(45,49,66,0.12)` | [skills/diagram-design/references/style-guide.md:25-25]() |

### Typography Hierarchy
The system enforces a strict three-family font stack.

| Role | Font Family | Usage |
| :--- | :--- | :--- |
| `title` | **Instrument Serif** | Page H1 titles [skills/diagram-design/references/style-guide.md:77-77]() |
| `node-name` | **Geist (sans)** | Primary human-readable labels [skills/diagram-design/references/style-guide.md:78-78]() |
| `sublabel` | **Geist Mono** | Technical data (ports, URLs, field types) [skills/diagram-design/references/style-guide.md:79-79]()

### The Inversion Rule
The mathematical method for generating Dark Mode variants.
*   **Implementation:** Any `rgba(R,G,B, X)` in light becomes `rgba(255-R,255-G,255-B, X)` in dark. Same opacities, RGB flipped. The accent gets a slight hue-shift brighter to read on dark paper [skills/diagram-design/references/style-guide.md:32-35]().

### Series Palette
A small set of desaturated, editorial-tone colors for chart types that genuinely need to distinguish multiple overlapping entities (e.g., radar charts).
*   **Purpose:** To provide distinguishable colors for multiple series while reserving `accent` for the focal series [skills/diagram-design/references/style-guide.md:39-52]().
*   **Constraint:** Not to be backfilled to non-chart types [skills/diagram-design/references/style-guide.md:51-52]().

### Terminal Skin
An opt-in alternate palette for the terminal-window primitive.
*   **Purpose:** Provides a self-contained palette for CLI-chrome in dev-tool posts and technical social cards [skills/diagram-design/references/style-guide.md:54-55]().
*   **Independence:** Does not replace the default skin and is not affected by onboarding [skills/diagram-design/references/style-guide.md:55-55]().

### Type Ramp
The scaling of font sizes and other visual elements (like node box minimum height and gap between nodes) based on the chosen output `Size` preset.
*   **Purpose:** Ensures readability across different output contexts (e.g., `doc-inline`, `presentation`, `print`) [skills/diagram-design/references/output-spec.md:110-111]().
*   **Implementation:** Defined by a table mapping roles to sizes for `standard`, `presentation`, and `print` contexts [skills/diagram-design/references/output-spec.md:113-122]().

Sources: [skills/diagram-design/references/style-guide.md:19-26](), [skills/diagram-design/references/style-guide.md:77-79](), [skills/diagram-design/references/style-guide.md:32-35](), [skills/diagram-design/references/style-guide.md:39-52](), [skills/diagram-design/references/style-guide.md:54-55](), [skills/diagram-design/references/output-spec.md:110-122]()

---

## Technical Primitives

### Annotation Callout
An editorial "aside" used for marginalia or commentary.
*   **Components:** Italic Instrument Serif text + dashed Bézier leader + 2px landing dot [references/primitive-annotation.md:7-16]().
*   **Constraint:** Max 2 per diagram [references/primitive-annotation.md:22-22]().

### Sketchy Filter
An SVG displacement map that gives shapes a hand-drawn feel.
*   **Mechanism:** Uses `feTurbulence` and `feDisplacementMap` [references/primitive-sketchy.md:7-13]().
*   **Critical Rule:** Filter shapes only; text must remain outside the filter group to preserve legibility [references/primitive-sketchy.md:33-35]().

### Dot-Pattern Background
A universal background texture applied to the `paper` layer.
*   **Specs:** 22x22 grid of circles with ~10% opacity [assets/template.html:63-65](), [references/style-guide.md:104-104]().

Sources: [references/primitive-annotation.md:7-22](), [references/primitive-sketchy.md:7-35](), [assets/template.html:63-65](), [references/style-guide.md:104-104]()

---

## Natural Language to Code Entity Mapping

The following diagrams bridge the gap between high-level design concepts and the specific code entities or files that implement them.

### Mapping: Design Concepts to Implementation Files
Title: Design Concepts to Implementation Files
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Make it look like my brand""]
        B[""Add a hand-drawn feel""]
        C[""Explain a specific detail""]
        D[""Define the colors""]
    end

    subgraph "Code Entity Space"
        A --> E["references/onboarding.md"]
        B --> F["references/primitive-sketchy.md"]
        C --> G["references/primitive-annotation.md"]
        D --> H["references/style-guide.md"]
    end

    E -.-> |"Extracts"| I["paper/ink/accent tokens"]
    F -.-> |"Defines"| J["filter#sketchy"]
    G -.-> |"Defines"| K["italic Instrument Serif + dashed path"]
```
Sources: [references/onboarding.md:1-10](), [references/primitive-sketchy.md:1-5](), [references/primitive-annotation.md:1-6](), [references/style-guide.md:1-10]()

### Mapping: Visual Elements to SVG Attributes
Title: Visual Element to SVG Implementation
```mermaid
graph LR
    subgraph "Visual Element"
        Node["Focal Node"]
        Technical["Port / Protocol"]
        Link["External Connection"]
        Dot["Background Texture"]
    end

    subgraph "Code Entity / Attribute"
        Node --> |"Uses"| V1["fill: var(--color-accent-tint)"]
        Node --> |"Uses"| V2["stroke: var(--color-accent)"]
        Technical --> |"Uses"| V3["font-family: 'Geist Mono'"]
        Link --> |"Uses"| V4["marker-end: url(#arrow-link)"]
        Dot --> |"Uses"| V5["pattern#dots"]
    end
```
Sources: [skills/diagram-design/references/style-guide.md:73-86](), [assets/template.html:63-68](), [assets/template.html:82-82](), [assets/template.html:111-115]()

---

## Onboarding Pipeline Terms

### Headless Fetch
The process of using `agent-browser` to retrieve the HTML and CSS of a target website to extract brand identity [references/onboarding.md:39-46]().

### Confidence Flags
Metadata attached to extracted tokens during onboarding (e.g., "high" or "medium") to alert the user when a color mapping might be incorrect [references/onboarding.md:79-87]().

### AA Contrast Validation
A mandatory check during onboarding to ensure the extracted `ink` and `paper` colors meet WCAG AA standards (4.5:1 ratio) before they are written to the style guide [references/onboarding.md:91-97]().

Sources: [references/onboarding.md:1-135]()

---

## v2.x Additions

### Semantic Patterns
A layer of abstraction that describes system behavior, state, enforcement, or risk independently from visual layout. This allows the system to reuse existing visual types for different behavioral contexts.
*   **Purpose:** To describe "what a system does" rather than "how information is arranged" [skills/diagram-design/references/semantic-patterns.md:3-4]().
*   **Routing Table:** A mapping from behavioral triggers to the most appropriate semantic pattern and nearest visual type [skills/diagram-design/references/semantic-patterns.md:9-17]().
*   **Constraint:** Semantic patterns do not expand the type taxonomy [README.md:15-15](), as enforced by [docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md]().
*   **Examples:** Fan-in queue/bottleneck, Stage framework, Unstructured input → structured artifact, Paired policy-evaluation traces, Secure paved road, Governance/control catalog, Compensating security layers, Traceable block decomposition, Lifecycle phase map [skills/diagram-design/references/semantic-patterns.md:11-19]().

### Visual Type
One of the 42 supported diagram grammars, each with its own layout conventions and editorial principles.
*   **Purpose:** Describes "how information is arranged" [skills/diagram-design/references/semantic-patterns.md:3-4]().
*   **Count:** There are 42 visual types [skills/diagram-design/SKILL.md:13-13](), [scripts/verify-semantic-motion.py:31-31](), as documented in [docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md]().
*   **Selection:** Can be chosen directly or routed from a semantic pattern [skills/diagram-design/SKILL.md:67-67]().

### Four Dials
The four parameters that control the output of an imported diagram: `Format`, `Size`, `Detail level`, and `Audience`.
*   **Purpose:** Decide what an imported diagram becomes, changing deliverable, layout, type ramp, node count, and wording [skills/diagram-design/references/output-spec.md:3-5]().
*   **Defaults:** `html`, `doc-inline`, `balanced`, `mixed` [skills/diagram-design/references/output-spec.md:7-10]().

### Fidelity Ledger
A report generated during import/export that details how the source content was transformed, including merges, collapses, or drops of elements.
*   **Purpose:** To provide transparency on how the original diagram's content was interpreted and potentially simplified or altered during the redraw process [skills/diagram-design/references/import-mermaid.md:74-75]().

### Degrade Ladder
The mechanism by which the `Detail level` dial (one of the Four Dials) simplifies a diagram.
*   **Levels:** `faithful`, `balanced`, `simplified` [skills/diagram-design/references/output-spec.md:9-9]().
*   **Effect:** Changes the deliverable, layout, type ramp, node count, and wording [skills/diagram-design/references/output-spec.md:3-5]().

### Intermediate Representation (IR)
A normalized, structured data format extracted from external diagram sources (like Draw.io or Mermaid) before rendering.
*   **Purpose:** To represent the core content (nodes, edges, fragments, notes) of a diagram in a tool-agnostic way [skills/diagram-design/scripts/mermaid_extract.py:30-30]().
*   **Extraction:** Performed by scripts like `mermaid_extract.py` [skills/diagram-design/scripts/mermaid_extract.py:1-3]().
*   **Trust Boundary:** The IR is parsed from bounded text and never executes external code or fetches resources [skills/diagram-design/scripts/mermaid_extract.py:4-8]().

### Skin
The visual styling of a diagram, determined by the values in `references/style-guide.md`.
*   **Customization:** Can be customized via `onboarding.md` or by loading a saved profile [skills/diagram-design/SKILL.md:29-31]().
*   **Components:** Includes semantic color roles, typography, stroke widths, and radii [skills/diagram-design/references/style-guide.md:10-10]().

### Baseline
A file (`scripts/lint-skin-baseline.txt`) that lists legacy diagram examples that are allowed to fail certain linting checks because they were built against an older visual skin.
*   **Purpose:** To allow new examples to be linted strictly without breaking existing, pre-2.0 examples [scripts/lint-skin.py:4-5]().
*   **Usage:** Use `--all --baseline` to skip these documented legacy files during linting [scripts/lint-skin.py:5-5]().

### Motion Mode / Primitive
Optional animation behaviors that can be applied to diagrams to clarify order, accumulation, evaluation, containment, or propagation.
*   **Modes:** `none` (default static), `reveal` (one deterministic autoplay run), `step` (paused semantic states), `loop` (decorative token repeats) [skills/diagram-design/references/animation.md:10-14](), [scripts/verify-semantic-motion.py:52-52]().
*   **Primitives:** Specific animation effects like "Path draw", "Staggered reveal", "Queue counter", "Typing / field population", "Policy evaluation", "Flow token", "Containment", and "Audit append" [scripts/verify-semantic-motion.py:53-62]().
*   **Constraint:** Motion never supplies missing meaning; it only explains a complete static diagram [skills/diagram-design/references/animation.md:3-4]().
*   **Static-first contract:** Every semantic node, label, connector, status, and outcome is visible in the HTML/SVG before enhancement [skills/diagram-design/references/animation.md:22-23]().

### `data-motion-root`
An HTML attribute (`data-motion-root`) used to mark the root element of an animated diagram.
*   **Purpose:** Acts as the container for all motion-related elements and controls [assets/template-motion.html:36-36]().
*   **Controller:** The JavaScript controller attaches to this element to manage animation states [assets/template-motion.html:200-200]().

### Paint Oracle
The `scripts/lint-render.py` script, which uses a headless Chromium instance to catch rendering issues.
*   **Purpose:** Catches invisible text, clipped shapes, and black-box regressions in shipped examples and templates [skills/diagram-design/references/lint-render.md:3-4]().
*   **Mechanism:** Renders every template at 390px and fails on page overflow, unreachable clipped SVG, missing local scroller, or `min-width` disagreement with the viewBox [skills/diagram-design/references/output-spec.md:100-103]().

### Drift Class
A category of documentation synchronization error detected by `scripts/verify-docs-sync.py`.
*   **Purpose:** Ensures consistency between the codebase and its documentation [docs/adr/0008-shared-plugin-root.md:1-1]().
*   **Examples:** Frontmatter description hooks, gallery reachability, README architecture tree, relative links, style-guide anchors, command routing, manifest description limits, strict skill bundler paths, type-count prohibition, size-preset parity, font parity and serif fallback order, type ramp, and ADR 0004 split routes [docs/adr/0008-shared-plugin-root.md:1-1]().

### Strict Skill Bundler
A component of the packaging toolchain that enforces strict path resolution and other constraints for the skill.
*   **Purpose:** Ensures the integrity and correct packaging of the skill [docs/adr/0008-shared-plugin-root.md:1-1]().
*   **Paths:** Enforces strict skill bundler paths as a drift class [docs/adr/0008-shared-plugin-root.md:1-1]().

### Lexical Hook
A specific string or pattern that the LLM is trained to recognize and use to trigger a particular action or retrieve specific information.
*   **Constraint:** Plugin manifests have description length and lexical-hook limits [skills/diagram-design/plugin.json:1-1]().

### Profile Slug
Short, URL-friendly identifiers for client profiles, used to manage different style guides for various projects.
*   **Format:** Lowercase, at most 64 characters, containing only ASCII letters, digits, and hyphens (e.g., `acme-corp`) [skills/diagram-design/references/profiles.md:19-21]().
*   **Storage:** Profiles are stored in `~/.diagram-design/profiles/<slug>.md` [skills/diagram-design/references/profiles.md:9-10]().
*   **Resolution:** Profiles are resolved using a "marker-first" approach, checking for a `.diagram-design` file in the project root [skills/diagram-design/references/profiles.md:66-66]().

### Block Registry
A metadata contract for hierarchical, ID-addressable decomposition, often used with the "Traceable block decomposition" semantic pattern.
*   **Purpose:** Provides per-block I/O, constraints, and a code link for compliance, audit, or IP-style documentation [docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md:27-27]().
*   **Routing:** Routes to the existing Tree visual type [docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md:27-27]().

### Architecture Delta
A specific visual type that shows structural changes between synchronized Before / After topologies with stable identities and an exact change ledger.
*   **Purpose:** To visualize and track changes in architecture over time [skills/diagram-design/SKILL.md:88-88]().
*   **Grammar:** Constitutes a new layout grammar [docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md:35-35]().

Sources: [skills/diagram-design/references/semantic-patterns.md:3-19](), [README.md:15-15](), [docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md](), [skills/diagram-design/SKILL.md:13-13](), [scripts/verify-semantic-motion.py:31-31](), [skills/diagram-design/SKILL.md:67-67](), [skills/diagram-design/references/output-spec.md:3-10](), [skills/diagram-design/references/import-mermaid.md:74-75](), [skills/diagram-design/references/output-spec.md:9-9](), [skills/diagram-design/scripts/mermaid_extract.py:1-30](), [skills/diagram-design/scripts/mermaid_extract.py:4-8](), [skills/diagram-design/SKILL.md:29-31](), [skills/diagram-design/references/style-guide.md:10-10](), [scripts/lint-skin.py:4-5](), [skills/diagram-design/references/animation.md:3-14](), [scripts/verify-semantic-motion.py:52-62](), [skills/diagram-design/references/animation.md:22-23](), [assets/template-motion.html:36-36](), [assets/template-motion.html:200-200](), [skills/diagram-design/references/lint-render.md:3-4](), [skills/diagram-design/references/output-spec.md:100-103](), [docs/adr/0008-shared-plugin-root.md:1-1](), [skills/diagram-design/plugin.json:1-1](), [skills/diagram-design/references/profiles.md:9-21](), [skills/diagram-design/references/profiles.md:66-66](), [docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md:27-27](), [skills/diagram-design/SKILL.md:88-88](), [docs/adr/0002-semantic-patterns-do-not-expand-the-taxonomy.md:35-35]()