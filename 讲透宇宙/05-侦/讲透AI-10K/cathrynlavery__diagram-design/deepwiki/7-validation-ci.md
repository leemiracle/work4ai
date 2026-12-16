<!-- source: DeepWiki mcp.deepwiki.com · repo cathrynlavery/diagram-design · page 7 Validation & CI · fetched 2026-11-19 -->

# Validation & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.maintainer-policy.json](.maintainer-policy.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/lint-skin.py](scripts/lint-skin.py)
- [scripts/test-lint-a11y.py](scripts/test-lint-a11y.py)
- [skills/diagram-design/references/style-guide.md](skills/diagram-design/references/style-guide.md)

</details>



This page provides a high-level overview of the automated quality gates that ensure the integrity, accessibility, geometry, and documentation synchronization of the `diagram-design` codebase. These gates are enforced through a Continuous Integration (CI) pipeline, which helps maintain the design system's quality and consistency. For detailed information on each validation step, please refer to the linked child pages.

## Automated Quality Gates

The `diagram-design` project employs a comprehensive set of automated checks to guarantee that all generated diagrams adhere to strict quality standards. These checks cover various aspects, from visual design and accessibility to the structural integrity of the underlying code and documentation. The CI pipeline orchestrates these checks, ensuring that every change to the codebase is thoroughly validated before it is merged.

### Diagram: CI Validation Gates Overview

```mermaid
graph TD
    subgraph "Codebase Changes"
        A[Pull Request / Push to Main]
    end

    subgraph "CI Pipeline (.github/workflows/ci.yml)"
        B("Plugin Package & Version Gate")
        C("Python 3.9 Compatibility")
        D("Lint & Verify (Multi-OS/Python)")
    end

    subgraph "Validation Categories"
        E("Skin Linter & Accessibility")
        F("Geometry & Chart Verifiers")
        G("Motion Verification")
        H("Documentation Sync")
        I("Plugin & Versioning")
        J("Import/Export Verification")
        K("Icon Asset Generation")
        L("Render Paint Oracle")
    end

    subgraph "Reporting"
        M["GitHub Step Summary ($GITHUB_STEP_SUMMARY)"]
    end

    A --> B
    A --> C
    A --> D

    D -- "scripts/lint-skin.py" --> E
    D -- "scripts/test-lint-a11y.py" --> E
    D -- "scripts/verify-geometry.py" --> F
    D -- "scripts/verify-treemap.py" --> F
    D -- "scripts/verify-marimekko.py" --> F
    D -- "scripts/verify-heatmap.py" --> F
    D -- "scripts/verify-sankey.py" --> F
    D -- "scripts/verify-polar.py" --> F
    D -- "scripts/verify-dumbbell.py" --> F
    D -- "scripts/verify-slopegraph.py" --> F
    D -- "scripts/verify-streamgraph.py" --> F
    D -- "scripts/verify-ridgeline.py" --> F
    D -- "scripts/verify-waterfall.py" --> F
    D -- "scripts/verify-bubble.py" --> F
    D -- "scripts/verify-bump.py" --> F
    D -- "scripts/verify-beeswarm.py" --> F
    D -- "scripts/verify-architecture-delta.py" --> F
    D -- "scripts/verify-sequence-oauth.py" --> F
    D -- "scripts/verify-motion.py" --> G
    D -- "scripts/verify-semantic-motion.py" --> G
    D -- "scripts/verify-docs-sync.py" --> H
    B -- "scripts/verify-plugin-package.py" --> I
    B -- "scripts/test-plugin-package.py" --> I
    D -- "scripts/verify-drawio-import.py" --> J
    D -- "scripts/verify-mermaid-import.py" --> J
    D -- "scripts/verify-excalidraw-import.py" --> J
    D -- "scripts/test-export-svg-standalone.py" --> J
    D -- "scripts/build-icons.py" --> K
    D -- "scripts/lint-render.py" --> L

    D --> M
```
Sources: [.github/workflows/ci.yml:1-220](), [CONTRIBUTING.md:26-74](), [.maintainer-policy.json:35-105]()

## Skin Linter & Accessibility Contract

The skin linter (`scripts/lint-skin.py`) and accessibility contract checks (`scripts/test-lint-a11y.py`) are crucial for maintaining the visual and accessible integrity of all generated diagrams. These scripts enforce the accessible SVG contract, ensuring that diagrams are usable by assistive technologies by checking for `role="img"`, `aria-labelledby` references, and slug-derived `title`/`desc` IDs [scripts/test-lint-a11y.py:21-27](). They also validate the visual palette against `references/style-guide.md` [scripts/lint-skin.py:193-194](), check for font-stack allowlist compliance [scripts/lint-skin.py:55-83](), restrict external assets and scripts [scripts/lint-skin.py:40-44](), and verify the integrity of the canonical motion controller digest [scripts/lint-skin.py:92-99](). A baseline exemption mechanism (`scripts/lint-skin-baseline.txt`) exists for documented legacy files [scripts/lint-skin.py:23](), but new contributions must pass all checks.

For a deep dive into the accessible SVG contract, visual palette checks, external asset validation, motion controller integrity, and the security model, see [Skin Linter & Accessibility Contract](#7.1).

Sources: [CONTRIBUTING.md:39](), [CONTRIBUTING.md:42](), [.github/workflows/ci.yml:91-93](), [.github/workflows/ci.yml:120-123](), [.github/workflows/ci.yml:161-164](), [scripts/lint-skin.py:1-194](), [scripts/test-lint-a11y.py:1-188]()

## Geometry, Chart & Motion Verifiers

Specialized scripts are used to verify the geometric properties, chart fidelity, and motion behavior of diagrams. `scripts/verify-geometry.py` checks for issues like label masks, grid adherence, and correct z-order, as outlined in ADR 0005 [CONTRIBUTING.md:63-64](). A suite of chart verifiers, including `scripts/verify-treemap.py`, `scripts/verify-marimekko.py`, `scripts/verify-heatmap.py`, `scripts/verify-sankey.py`, `scripts/verify-polar.py`, `scripts/verify-dumbbell.py`, `scripts/verify-slopegraph.py`, `scripts/verify-streamgraph.py`, `scripts/verify-ridgeline.py`, `scripts/verify-waterfall.py`, `scripts/verify-bubble.py`, `scripts/verify-bump.py`, and `scripts/verify-beeswarm.py`, ensure that quantitative diagrams accurately represent their data and adhere to visual conventions [CONTRIBUTING.md:69-74](), [.maintainer-policy.json:79-100](). `scripts/verify-architecture-delta.py` validates architecture delta snapshots [CONTRIBUTING.md:65-66](), while `scripts/verify-sequence-oauth.py` checks sequence diagram consistency [CONTRIBUTING.md:47](). Motion verification scripts (`scripts/verify-motion.py` and `scripts/verify-semantic-motion.py`) validate the structure of animated examples and ensure compliance with motion contracts [CONTRIBUTING.md:40-41](), [CONTRIBUTING.md:48](), [CONTRIBUTING.md:53](), [CONTRIBUTING.md:56](). Additionally, `scripts/self_check.py` provides a packaged post-generation validator [CONTRIBUTING.md:61](), and `scripts/fix-mojibake.py` handles character encoding repairs [CONTRIBUTING.md:49]().

For detailed information on label mask overlap detection, grid adherence, z-order checks, chart data fidelity, animated example structure, and motion compliance, see [Geometry, Chart & Motion Verifiers](#7.2).

Sources: [CONTRIBUTING.md:40-41](), [CONTRIBUTING.md:44-45](), [CONTRIBUTING.md:47-49](), [CONTRIBUTING.md:53-54](), [CONTRIBUTING.md:56](), [CONTRIBUTING.md:61](), [CONTRIBUTING.md:63-74](), [.github/workflows/ci.yml:125-143](), [.github/workflows/ci.yml:165-195](), [.maintainer-policy.json:42-46](), [.maintainer-policy.json:49](), [.maintainer-policy.json:53-56](), [.maintainer-policy.json:71-76](), [.maintainer-policy.json:79-100]()

## Render Paint Oracle

The render paint oracle, implemented by `scripts/lint-render.py`, is a critical tool for catching visual regressions that static linters might miss. It operates by rendering shipped examples and templates in a headless Chromium environment, then analyzing the paint output for issues such as invisible text, clipped shapes, and black-box regressions. This dynamic verification complements static skin linting by ensuring that the rendered output matches the intended visual design and accessibility standards. It can be run locally to preview changes before committing.

For a detailed explanation of how `scripts/lint-render.py` works, its capabilities in detecting rendering issues, and instructions on running it locally, see [Render Paint Oracle](#7.3).

Sources: [CONTRIBUTING.md:43](), [.maintainer-policy.json:51-52]()

## CI Pipeline & Contributing Workflow

The Continuous Integration (CI) pipeline, defined in `.github/workflows/ci.yml`, orchestrates all validation gates across multiple jobs and environments. It includes jobs for `plugin-package` validation, `python39-compat` checks, and a comprehensive `validate` job that runs across different operating systems and Python versions [.github/workflows/ci.yml:16-102](). The pipeline generates a summary table using `$GITHUB_STEP_SUMMARY` for clear reporting. It also manages the deployment of GitHub Pages (`.github/workflows/pages.yml`) and enforces a version bump policy where plugin versions are automatically bumped on `main` after each merge (ADR 0009), and pull requests are forbidden from changing manifest versions [CONTRIBUTING.md:30](), [.github/workflows/ci.yml:53-69](). The contributing workflow, detailed in `CONTRIBUTING.md`, emphasizes an issue-first, branch-based approach with a focus on single concerns per PR [CONTRIBUTING.md:18-22](). Community files like `CODE_OF_CONDUCT.md`, `SECURITY.md`, and `THIRD_PARTY_LICENSES.md` are also part of the repository's governance [CONTRIBUTING.md:4-5]().

For a comprehensive understanding of the GitHub Actions CI pipeline, the `$GITHUB_STEP_SUMMARY` reporting, the pages deployment workflow, the version bump requirement, and the contributing guidelines, see [CI Pipeline & Contributing](#7.4).

### Diagram: CI Workflow Jobs

```mermaid
graph TD
    A[Push / Pull Request] --> B{GitHub Actions CI}

    subgraph "CI Workflow (.github/workflows/ci.yml)"
        B --> J1("Job: plugin-package")
        B --> J2("Job: python39-compat")
        B --> J3("Job: validate")
    end

    subgraph "J1: Plugin Package & Version Gate"
        J1_S1[Checkout]
        J1_S2[Setup Python 3.12]
        J1_S3[Setup Node.js 22]
        J1_S4("Test plugin package tooling (scripts/test-plugin-package.py)")
        J1_S5("Verify maintainer policy (scripts/test-maintainer-policy.py)")
        J1_S6("Verify OpenAI plugin ZIP (scripts/test-build-openai-plugin-zip.py)")
        J1_S7("Forbid manifest version changes in PRs (scripts/verify-plugin-package.py)")
        J1_S8("Validate Claude marketplace package (npx @anthropic-ai/claude-code)")
    end

    subgraph "J2: Python 3.9 Compatibility"
        J2_S1[Checkout]
        J2_S2[Setup Python 3.9]
        J2_S3("Verify linter compatibility (scripts/test-lint-a11y.py, scripts/lint-skin.py)")
    end

    subgraph "J3: Lint & Verify (Matrix: OS, Python)"
        J3_S1[Checkout]
        J3_S2[Setup Python]
        J3_S3("Verify accessible SVG contract (scripts/test-lint-a11y.py)")
        J3_S4("Verify semantic pattern documentation (scripts/verify-semantic-motion.py --markdown-only)")
        J3_S5("Verify animated example structure (scripts/verify-semantic-motion.py --example-only)")
        J3_S6("Lint animated example skin (scripts/lint-skin.py)")
        J3_S7("Verify every shipped motion file (scripts/verify-motion.py --shipped)")
        J3_S8("Verify URL SVG normalization (scripts/test-build-icons-quoted-attributes.py)")
        J3_S9("Verify Devicon normalization (scripts/test-build-icons-devicon.py)")
        J3_S10("Verify mojibake repair utility (scripts/test-fix-mojibake.py)")
        J3_S11("Run skin linter (scripts/lint-skin.py --all --baseline)")
        J3_S12("Verify quantitative polar chart (scripts/verify-polar.py)")
        J3_S13("Verify heatmap (scripts/verify-heatmap.py)")
        J3_S14("Verify sequence OAuth specs (scripts/verify-sequence-oauth.py)")
        J3_S15("Verify semantic-motion verifier (scripts/test-verify-semantic-motion.py)")
        J3_S16("Verify sequence-oauth verifier (scripts/test-verify-sequence-oauth.py)")
        J3_S17("Verify draw.io import script (scripts/verify-drawio-import.py)")
        J3_S18("Verify Mermaid import script (scripts/verify-mermaid-import.py)")
        J3_S19("Verify Excalidraw import script (scripts/verify-excalidraw-import.py)")
        J3_S20("Verify optional motion contract (scripts/test-verify-motion.py)")
        J3_S21("Verify doctor diagnostics contract (scripts/verify-doctor.py)")
        J3_S22("Verify docs/routing sync (scripts/verify-docs-sync.py)")
        J3_S23("Verify screenshot freshness (scripts/verify-screenshot-freshness.py)")
        J3_S24("Verify README WebP previews (scripts/build-readme-thumbs.py)")
        J3_S25("Verify packaged output self-check (scripts/test-self-check.py)")
        J3_S26("Verify standalone SVG export (scripts/test-export-svg-standalone.py)")
        J3_S27("Verify label geometry (scripts/verify-geometry.py --all)")
        J3_S28("Verify architecture delta (scripts/verify-architecture-delta.py --all)")
        J3_S29("Verify traceable block decomposition (scripts/verify-block-registry.py --all)")
        J3_S30("Verify treemap (scripts/verify-treemap.py --all)")
        J3_S31("Verify marimekko (scripts/verify-marimekko.py --all)")
        J3_S32("Verify dumbbell (scripts/verify-dumbbell.py)")
        J3_S33("Verify slopegraph (scripts/verify-slopegraph.py --all)")
        J3_S34("Verify streamgraph (scripts/verify-streamgraph.py --all)")
        J3_S35("Verify ridgeline (scripts/verify-ridgeline.py --all)")
        J3_S36("Verify sankey (scripts/verify-sankey.py --all)")
        J3_S37("Verify waterfall (scripts/verify-waterfall.py --all)")
        J3_S38("Verify bubble (scripts/verify-bubble.py --all)")
        J3_S39("Verify bump (scripts/verify-bump.py --all)")
        J3_S40("Verify beeswarm (scripts/verify-beeswarm.py --all)")
        J3_S41("Verify skin polarity (scripts/verify-skin-polarity.py --all)")
        J3_S42("Verify icon assets (scripts/build-icons.py)")
    end

    J1_S1 --> J1_S2 --> J1_S3 --> J1_S4 --> J1_S5 --> J1_S6 --> J1_S7 --> J1_S8
    J2_S1 --> J2_S2 --> J2_S3
    J3_S1 --> J3_S2 --> J3_S3 --> J3_S4 --> J3_S5 --> J3_S6 --> J3_S7 --> J3_S8 --> J3_S9 --> J3_S10 --> J3_S11 --> J3_S12 --> J3_S13 --> J3_S14 --> J3_S15 --> J3_S16 --> J3_S17 --> J3_S18 --> J3_S19 --> J3_S20 --> J3_S21 --> J3_S22 --> J3_S23 --> J3_S24 --> J3_S25 --> J3_S26 --> J3_S27 --> J3_S28 --> J3_S29 --> J3_S30 --> J3_S31 --> J3_S32 --> J3_S33 --> J3_S34 --> J3_S35 --> J3_S36 --> J3_S37 --> J3_S38 --> J3_S39 --> J3_S40 --> J3_S41 --> J3_S42
```
Sources: [.github/workflows/ci.yml:16-220](), [CONTRIBUTING.md:33-74](), [.maintainer-policy.json:35-105]()

---

