# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



**Taste Skill** (`design-taste-frontend`, version `tasteskill 2.5.0`) is an anti-slop frontend Agent Skill that directs coding agents (such as Claude Code and Codex) to build professional company websites at the standard of `figma.com` and `x.ai` [README.md:61](), [skills/taste-skill/SKILL.md:2-4](). Rather than generating generic UI templates or low-contrast gradients, the skill enforces a disciplined one-page system (`starter.html`, `system.css`, `system.js`), strict business-kind routing, curated real photographs, real product UI fragments, and a real-browser consistency checker [README.md:61](), [CHANGELOG.md:7-18]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["BuildProfessionalCompanySite"]
        KindRouting["ClassifyBusinessKind"]
        BrowserCheck["AuditInRealBrowser"]
    end

    subgraph "CodeEntitySpace"
        SkillFrontmatter["skills/taste-skill/SKILL.md"]
        StartScript["skills/taste-skill/scripts/start.mjs"]
        ConsistencyScript["skills/taste-skill/scripts/consistency.mjs"]
    end

    UserIntent --> SkillFrontmatter
    KindRouting --> StartScript
    BrowserCheck --> ConsistencyScript

    style SkillFrontmatter stroke-width:2px
    style StartScript stroke-width:2px
    style ConsistencyScript stroke-width:2px
```
Sources: [README.md:61](), [CHANGELOG.md:7-18](), [skills/taste-skill/SKILL.md:1-12]()

---

## 1.1. Getting Started & Installation

The skill can be installed using the `npx skills` CLI or added directly to agent plugin marketplaces [README.md:78-112](). It requires **Node 22+** and an installed instance of **Chrome, Edge, or Chromium**, with optional `ffmpeg` support for advanced media processing [README.md:86](). Local development uses `install.sh` to symlink the skill directly into agent directories [README.md:115-119]().

For complete installation steps, environment variables (`CHROME_PATH`), and agent marketplace commands, see [Getting Started & Installation](#1.1).

Sources: [README.md:78-122](), [CHANGELOG.md:26-27]()

---

## 1.2. Repository Structure

The repository is organized around the skill directory `skills/taste-skill/`, which contains core execution scripts in `scripts/`, foundational style and token libraries in `library/`, guiding documentation in `references/`, and an extensive asset collection under `assets/` comprising components, UI fragments, shader effects, and backgrounds [README.md:123](), [skills/taste-skill/SKILL.md:20-21]().

For a complete breakdown of directories, file maps, and asset sub-libraries, see [Repository Structure](#1.2).

Sources: [README.md:123](), [skills/taste-skill/SKILL.md:20-21]()

---

## 1.3. Plugin Manifests & Distribution

Taste Skill is packaged and distributed across multiple agent ecosystems via dedicated plugin configuration files, including `.claude-plugin/plugin.json`, marketplace registries, and `.codex-plugin/plugin.json` [README.md:89-112](). These manifests handle namespace isolation (`taste-skill:`) and version tracking.

For details on plugin publication schemas, install names, versioning, and sponsorship assets, see [Plugin Manifests & Distribution](#1.3).

Sources: [README.md:89-112](), [CHANGELOG.md:1-27]()

---

## 1.4. Release History & Version Evolution

The evolution of the repository is documented in `CHANGELOG.md` [CHANGELOG.md:1-27](). Version `2.5.0` marks a complete rebuild around the one-page system, replacing legacy inspection scripts (`inspect.mjs`, `lint.mjs`) with `consistency.mjs`, introducing strict business-kind routing, and standardizing real-browser verification [CHANGELOG.md:7-18]().

For a chronological walkthrough of version changes, deprecated pipelines, and architectural shifts, see [Release History & Version Evolution](#1.4).

Sources: [CHANGELOG.md:1-27]()

---

## Additional Major Sections

This repository is documented across several major topic areas:
- **Core Design Doctrine** — The nine house rules, anti-slop principles, and business-kind routing.
- **The One Page System** — Shared HTML/CSS/JS foundation (`starter.html`, `system.css`, `system.js`), hero layouts, and rhythm checks.
- **Asset Libraries** — ~1600 files under `assets/` covering `fx-*` components, UI fragments, shader effects, scroll scenes, and photos.
- **Scripts & CLI Pipeline** — Token dealers, media sourcing tools, and `consistency.mjs`.
- **Repository Tooling & CI** — Frontmatter validations, syntax checks, and test suites.
- **Examples, Branding & Credits** — Built examples, galleries, and sponsor assets.
- **Glossary** — Terminology and codebase jargon definitions.

Sources: [README.md:61-127](), [CHANGELOG.md:7-27]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [README.md](README.md)
- [install.sh](install.sh)

</details>



## Purpose & Scope
This page covers the technical integration of the `design-taste-frontend` skill (part of `tasteskill 2.5.0`) into AI-assisted development environments [README.md:61](). It details installation via the `npx skills` CLI [README.md:80-84](), marketplace plugins for Claude Code [README.md:89-100]() and Codex [README.md:102-112](), symlink deployment via `install.sh` [install.sh:1-122](), runtime prerequisites [README.md:86](), plugin manifests [/.codex-plugin/plugin.json:1-35](), and project asset initialization [README.md:125]().

Sources:
- [README.md:61-126]()
- [.codex-plugin/plugin.json:1-35]()
- [install.sh:1-122]()

---

## Installation Methods

The repository supports multiple installation strategies depending on your agent environment and workflow requirements.

### Quick Start via CLI
To install the skill into your project using the Vercel Labs `agent-skills` CLI standard, run [README.md:80-82]():

```bash
npx skills add https://github.com/Leonxlnx/taste-skill --skill "design-taste-frontend"
```

### Claude Code Plugin Marketplace
If you operate inside Claude Code, you can add the plugin repository and install namespaced skills [README.md:89-100]():

```
/plugin marketplace add Leonxlnx/taste-skill
/plugin install taste-skill@taste-skill
```

Updates are managed via `/plugin update` [README.md:98](). Every skill is namespaced under `taste-skill:` to prevent collision with other skills [README.md:91]().

### Codex Plugin Marketplace
For Codex environments, use the corresponding plugin marketplace commands [README.md:102-112]():

```bash
codex plugin marketplace add Leonxlnx/taste-skill
codex plugin add taste-skill@taste-skill
```

Start a new Codex session afterwards to ensure the skill is loaded [README.md:110](). Plugin definitions are governed by `.codex-plugin/plugin.json` [/.codex-plugin/plugin.json:1-35]().

Sources:
- [README.md:78-122]()
- [.codex-plugin/plugin.json:1-35]()

---

## Local Symlinking (`install.sh`)

For local development and continuous synchronization via `git pull`, the repository provides a shell utility script: `install.sh` [install.sh:1-15]().

Rather than copying files, `install.sh` creates symbolic links into your agent skill directories (`$HOME/.claude/skills` or `$HOME/.codex/skills`) [install.sh:8-40](). On Windows (Git Bash/MSYS2), it handles symlinks or falls back to directory junctions (`mklink //J`) to avoid silent file copying [install.sh:19-27]().

Key implementation functions in `install.sh`:
- `resolve_link()`: Resolves absolute and relative symlinks against the link's directory to verify their origin [install.sh:54-61]().
- `owned_by_repo()`: Validates that an existing symlink resolves directly inside `$SKILLS_DIR` [install.sh:63-68]().
- `install_name()`: Parses frontmatter `name:` fields from `SKILL.md`, falling back to the directory name [install.sh:70-77]().
- `make_link()`: Creates symlinks or Windows junctions, failing safely rather than leaving a copy behind [install.sh:85-94]().
- `remove_link()`: Safely removes symlinks or Windows junctions without deleting target contents [install.sh:96-102]().

Usage flags:
```bash
./install.sh                          # link all skills into Claude Code
./install.sh --codex                  # link into Codex instead
./install.sh --all-agents             # link into both
./install.sh design-taste-frontend    # link specific install name by name
./install.sh --list                   # show install name -> folder mapping
./install.sh --uninstall              # remove links pointing at this repo
```

Sources:
- [install.sh:1-122]()

---

## Runtime Prerequisites

The `design-taste-frontend` skill executes local scripts (such as `scripts/start.mjs` and `scripts/consistency.mjs`) during its build and validation pipeline [README.md:125-126]().

- **Node.js**: Requires **Node 22+** to support native ESM modules and modern JavaScript features utilized in the scripts [README.md:86]().
- **Browser Runtime**: Requires an installed instance of **Chrome, Edge, or Chromium** for CDP-driven headless browser validation and measurement (set `CHROME_PATH` if it is in a non-standard location) [README.md:86]().
- **Media Transcoding (Optional)**: `ffmpeg` on the `PATH` for WebP output and phone cropping of hero photographs [README.md:86]().
- **Network Access**: Bundled Wikimedia Commons photographs work offline; fetching additional photographs or icons requires network access [README.md:86](). No API keys are required [README.md:86]().

Sources:
- [README.md:78-87]()

---

## Asset Integration & Project Setup

When an agent executes a build brief, it initializes the project by copying `<skill>/assets` into the target project workspace, beginning from `assets/starter.html` [README.md:125](). 

The build pipeline then proceeds by:
1. Classifying the client's business kind (`software`, `gaming`, `tech`, `product`, `service`, or `place`) [README.md:125]().
2. Dealing layout tokens and hero templates via `scripts/start.mjs` and `assets/layout/deal.mjs` [README.md:126]().
3. Running the consistency auditor before handing off the completed page [README.md:125]().

Sources:
- [README.md:123-126]()

---

## Data Flow & Architecture

The following diagrams illustrate how installation mechanisms and natural language inputs translate into runtime agent behavior and code structures.

### Diagram 1: Installation Data Flow and Agent Binding
This diagram maps remote distribution channels, local symlink resolution via `install.sh`, and plugin manifests to agent execution environments.

Title: "Installation Data Flow and Agent Binding"
```mermaid
graph TD
  subgraph "Remote_Repository"
    RemoteRepo["Leonxlnx/taste-skill"]
    PluginJson[".codex-plugin/plugin.json"]
  end

  subgraph "Local_Workspace_Scripts"
    CLIInvoke["npx skills add"]
    SymlinkScript["install.sh"]
  end

  subgraph "Target_Directories"
    ClaudeSkills["$HOME/.claude/skills"]
    CodexSkills["$HOME/.codex/skills"]
  end

  subgraph "Agent_Execution"
    ClaudeCode["Claude Code Plugin Runtime"]
    CodexEngine["Codex Plugin Runtime"]
  end

  RemoteRepo -- "Fetch Archive" --> CLIInvoke
  RemoteRepo -- "Clone / Pull" --> SymlinkScript
  PluginJson -- "Metadata Read" --> CodexEngine
  SymlinkScript -- "make_link() / ln -s" --> ClaudeSkills
  SymlinkScript -- "make_link() / junction" --> CodexSkills
  ClaudeSkills -- "Load Context" --> ClaudeCode
  CodexSkills -- "Load Context" --> CodexEngine
```

Sources:
- [README.md:78-120]()
- [.codex-plugin/plugin.json:1-35]()
- [install.sh:85-94]()

### Diagram 2: Natural Language Brief to Code Entity Space
This diagram links high-level agent design inputs and configuration parameters to concrete codebase entities and runtime validation logic.

Title: "Natural Language Brief to Code Entity Space"
```mermaid
graph LR
  subgraph "Natural_Language_Space"
    DesignBrief["Agent Design Brief"]
    AppPrompt["Product Screen Prompt"]
  end

  subgraph "Code_Entity_Space"
    StartScript["scripts/start.mjs"]
    PluginManifest[".codex-plugin/plugin.json"]
    StarterHTML["assets/starter.html"]
    ConsistencyScript["scripts/consistency.mjs"]
  end

  DesignBrief -- "Classifies Kind & Deals Tokens" --> StartScript
  AppPrompt -- "Defines Capabilities" --> PluginManifest
  StartScript -- "Initializes Base Markup" --> StarterHTML
  StarterHTML -- "Audits via CDP" --> ConsistencyScript
```

Sources:
- [README.md:123-126]()
- [.codex-plugin/plugin.json:20-34]()
- [install.sh:1-122]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



This page provides a technical map of the `taste-skill` repository (`https://github.com/Leonxlnx/taste-skill`), detailing the organizational layout of the v2.5 agent skill `design-taste-frontend` (`tasteskill 2.5.0`). It covers the directory structure of `skills/taste-skill/` (including `SKILL.md`, execution scripts, analytical references, and the 15-library asset subtree), plugin distribution manifests, visual examples, root branding assets, and automated test suites.

Sources: [README.md:1-127](), [skills/taste-skill/SKILL.md:1-12](), [skills/taste-skill/SKILL.md:14-22]()

## 1. Top-Level Repository Layout

The repository root houses distribution manifests for agent marketplaces, core skill source code, testing suites, visual examples, and branding assets.

| Directory / File | Technical Purpose |
| :--- | :--- |
| `skills/taste-skill/` | Canonical container for the `design-taste-frontend` skill implementation, source scripts, and libraries |
| `examples/` | Visual output demonstrations (`coffee-storefront.webp`, `night-dates.webp`) and media provenance records (`CREDITS.md`) [README.md:67-76]() |
| `assets/` | Repository branding assets, wordmarks, README screenshots, Vercel OSS badge, and sponsor logos (`interfaces-dev-icon.webp`, etc.) [README.md:1-57]() |
| `tests/` | Automated test suites for SKILL.md frontmatter validation, text encoding, and plugin manifest checks |
| `.claude-plugin/`, `.codex-plugin/`, `.agents/` | Agent plugin distribution manifests and marketplace configurations |
| `install.sh` | Local development script for symlinking the skill into Claude Code and Codex runtimes (`--codex`, `--all-agents`) [README.md:117-118]() |

Sources: [README.md:1-127](), [skills/taste-skill/SKILL.md:1-22]()

## 2. The `skills/taste-skill/` Subtree Anatomy

The v2.5 skill implementation resides within `skills/taste-skill/`, bundling deterministic initialization scripts, design data libraries, analytical references, and an extensive asset subtree comprising fifteen specialized sub-libraries.

```
skills/taste-skill/
├── SKILL.md                 # Run protocol, 9 house rules, business-kind routing, and page plans
├── references/              # Analytical references: copy, type, colour, layout, imagery, motion, sections, effects
├── scripts/                 # CLI execution pipeline: start.mjs, consistency.mjs, photos.mjs, icons.mjs, perf.mjs, shoot.mjs
├── library/                 # Design token stores: palettes.json, type.json, directions.json
├── assets/                  # One Page System foundation (starter.html, system.css, system.js) and 15 asset sub-libraries
└── evals/                   # Test briefs for baseline comparison
```

Sources: [README.md:61-126](), [skills/taste-skill/SKILL.md:1-103]()

## 3. Pipeline Scripts and Data Flow Architecture

The skill enforces deterministic generation through Node.js execution scripts (`scripts/*.mjs`) that bridge natural language requirements with strict automated compliance gates.

**Diagram: Natural Language Space to Code Entity Space (Pipeline Execution)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A["ClientBriefAndBusinessKind"]
    end

    subgraph "ExecutionPipeline" ["Execution Pipeline"]
        B["startMjsDealTokensAndLayout"]
        C["photosAndIconsResolvers"]
        D["effectsAndMomentsDealing"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        E["starterHtmlSystemCssSystemJs"]
        F["consistencyMjsAuditor"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```
Sources: [README.md:123-127](), [skills/taste-skill/SKILL.md:48-54]()

### Key Script Modules & Data Handlers
*   **`scripts/start.mjs`**: Deals palettes from `library/palettes.json` and Google Fonts from `library/type.json`, emitting `:root` tokens and handing off to hero layout deals [README.md:126-126]().
*   **`scripts/consistency.mjs`**: The 100+ check real-browser consistency auditor running headless Chrome over local HTTP to audit viewports, layout grids, edge constraints, and WebGL contexts.
*   **`scripts/photos.mjs` & `scripts/icons.mjs`**: Zero-dependency media sourcing clients fetching Unsplash/Wikimedia photographs into `assets/photos/` and resolving local SVGs into `assets/icons/`.

Sources: [README.md:123-127](), [skills/taste-skill/SKILL.md:48-54]()

## 4. Asset Sub-Libraries & The One Page System

The `assets/` directory houses the shared One Page System foundation (`starter.html`, `system.css`, `system.js`) and fifteen specialized sub-libraries providing modular components, UI fragments, diagrams, backgrounds, shaders, scroll scenes, creative moments, and object renders.

**Diagram: Asset Architecture & System Translation**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        G["AestheticAndDesignDoctrines"]
    end

    subgraph "AssetSubLibraries" ["Asset Sub-Libraries"]
        H["assetsComponentsAndUi"]
        I["assetsEffectsAndScenes"]
        J["assetsObjectsAndPhotos"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        K["starterHtmlAndSystemCss"]
        L["consistencyMjsChecker"]
    end

    G --> H
    G --> I
    I --> J
    H --> K
    J --> K
    K --> L
```
Sources: [README.md:61-76](), [skills/taste-skill/SKILL.md:1-47]()

### Sub-Library Breakdown under `assets/`
1.  **`assets/layout/`**: Eleven tested hero layouts (`split`, `centred`, `product`, `photo`, `place`, `collage`, `editorial`, `word`, `film`, `statement`, `triptych`) with `deal.mjs` [README.md:126-126]().
2.  **`assets/components/` (`fx-*`)**: Twenty modular UI components (`avatar`, `band`, `bars`, `button`, `chart`, `feature-card`, `globe`, `headline`, `pricing`, `stat`, etc.) with `_lab.html` galleries.
3.  **`assets/ui/` & `assets/diagrams/`**: Real UI fragments staged in lit feature cards (`cards.css`) and hub-and-branch node-and-line diagram visuals.
4.  **`assets/backgrounds/` & `assets/effects/`**: Flat grounds, grid patterns, and ~25 WebGL/CSS shader effects (`ascii-shade`, `aurora-curtains`, `bayer-dither`, etc.) gated to tech/gaming/software pages.
5.  **`assets/scenes/` & `assets/moments/`**: Scroll-triggered GSAP scenes and creative moments (`counter-rolls`, `cursor-spotlight`, `liquid-type`, etc.).
6.  **`assets/objects/`, `assets/photos/`, `assets/icons/`**: Product render stills, turntables, print visual fallbacks (`_print-core`), curated photographs, and local brand icon SVGs.

Sources: [README.md:61-127](), [skills/taste-skill/SKILL.md:1-103]()

## 5. Verification & Testing Infrastructure

The repository employs automated validation tooling in `tests/` and script verification checks to guarantee compliance with frontmatter standards, text encoding purity, and syntax correctness.

*   **`tests/frontmatter.mjs`**: Validates `SKILL.md` frontmatter formatting and plugin manifest structure.
*   **`tests/text-encoding.mjs`**: Ensures clean UTF-8 encoding across all skill files and references.
*   **`scripts/consistency.mjs`**: Performs headless browser checks across viewports (1440px, 1024px, 820px, 768px, 390px) to audit copy constraints, layout grids, edge rules, and WebGL context limits.

Sources: [README.md:123-127](), [skills/taste-skill/SKILL.md:1-103]()

---

# Page: Plugin Manifests & Distribution

# Plugin Manifests & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope
This page details the multi-distribution architecture of the `taste-skill` repository. It covers how canonical skill definitions are packaged, registered, and published for AI coding assistants and CLI runners using agent-specific plugin manifests (`.claude-plugin/marketplace.json`, `.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json`), version synchronization (`2.5.0`), licensing, and sponsorship configurations.

---

## 1. Claude Code and Codex Plugin Manifests
The repository provides dedicated manifest files for different agent ecosystems. These files declare plugin metadata, versioning (synchronized at `2.5.0`), author attribution, keywords, and exposed skill directories so that platforms like Claude Code and Codex can automatically discover and ingest the skill modules.

- **Claude Marketplace Index**: Declared in `.claude-plugin/marketplace.json` [.claude-plugin/marketplace.json:1-25](), mapping the root source `./` and exposing skills under `./skills/taste-skill`.
- **Codex Plugin**: Declared in `.codex-plugin/plugin.json` [.codex-plugin/plugin.json:1-35](), providing detailed interface configurations, display names, capabilities, and default prompt suggestions for the Codex environment.

Title: Plugin Manifests Discovery Flow
```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace"] -->|"DiscoverPlugin"| PluginManifests["PluginManifests"]
    PluginManifests -->|"ParseMarketplaceIndex"| cm[".claude-plugin/marketplace.json"]
    PluginManifests -->|"ParseCodexManifest"| cx[".codex-plugin/plugin.json"]
    cm -->|"SourceDirectory"| root["Root Source ./"]
    cm -->|"ExposeSkills"| skDir["./skills/taste-skill"]
    cx -->|"ReadVersion"| ver["Version 2.5.0"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [.claude-plugin/marketplace.json:1-25](), [.codex-plugin/plugin.json:1-35]()*

---

## 2. Remote Agent Marketplaces and Registries
For distributed agent orchestrators that pull packages directly via Git URLs, the `.agents/plugins/marketplace.json` manifest acts as the remote registry descriptor. It defines the source repository URL, git reference (`main`), installation policy (`AVAILABLE`), and authentication hooks.

- **Registry File**: `.agents/plugins/marketplace.json` [.agents/plugins/marketplace.json:1-21]()
- **Remote Source**: Pointed at `https://github.com/Leonxlnx/taste-skill.git` with authentication policy set to `ON_INSTALL`.

Title: Remote Registry Installation Flow
```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace"] -->|"RemoteAgentInstall"| AgentMarketplace["AgentMarketplace"]
    AgentMarketplace -->|"FetchMarketplaceJSON"| am[".agents/plugins/marketplace.json"]
    am -->|"CloneRepository"| repo["https://github.com/Leonxlnx/taste-skill.git"]
    repo -->|"CheckoutRef"| gitRef["main Branch"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [.agents/plugins/marketplace.json:1-21]()*

---

## 3. Licensing, Sponsorship and Versioning Assets
The repository maintains open-source compliance and sponsorship funding configurations at the root level:

- **License**: Distributed under the MIT License, defined in `LICENSE` [LICENSE:1-21]().
- **Funding & Sponsorship**: Configured via `.github/FUNDING.yml` [.github/FUNDING.yml:1](), designating sponsorship attribution to `Leonxlnx`.
- **Version Tracking**: Releases across `.claude-plugin/marketplace.json` and `.codex-plugin/plugin.json` are synchronized to version `2.5.0`.

Title: Distribution Compliance and Funding Verification
```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace"] -->|"VerifyCompliance"| DistributionAssets["DistributionAssets"]
    DistributionAssets -->|"ReadLicense"| lic["LICENSE"]
    DistributionAssets -->|"ParseFunding"| fund[".github/FUNDING.yml"]
    DistributionAssets -->|"ReadMarketplaceVersion"| ver["Version 2.5.0"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [LICENSE:1-21](), [.github/FUNDING.yml:1](), [.claude-plugin/marketplace.json:1-25](), [.codex-plugin/plugin.json:1-35]() *

---

# Page: Release History & Version Evolution

# Release History & Version Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



## Purpose & Scope

This page provides a technical walkthrough of `CHANGELOG.md`, tracing the evolution of the `taste-skill` repository from experimental v1 setups to the deterministic v2 pipeline and the major v2.5.0 rebuild. It covers architectural shifts such as the transition from manual styling dials to deterministic composition generation, the replacement of legacy inspection scripts with `consistency.mjs`, the establishment of the one-page system, scroll-scene engines, business-kind gating, and robust browser management.

Sources: `CHANGELOG.md:1-27`

---

## 1. The Evolutionary Arc: From v1 Dials to v2 Deterministic Draw & Gate

The evolution of `taste-skill` reflects a steady progression from subjective, heuristic-based prompt execution to strict, deterministic engineering controls:
- **v1 Dials & Heuristics**: Initial implementations relied on open-ended creative direction and agent discretion, frequently leading to design "slop," inconsistent typographic scales, and unpredictable visual layouts.
- **v2 Deterministic Draw & Gate**: Version 2 introduced programmatic composition via `draw.mjs` and locked reference libraries (`library/directions.json`, `library/palettes.json`, `library/type.json`), coupled with automated static linting and real-browser inspection (`inspect.mjs`, `lint.mjs`) to enforce baseline quality gates before completion [CHANGELOG.md:9-10].

Sources: `CHANGELOG.md:1-10`

---

## 2. Version 2.5.0: The One-Page System and Architecture Rebuild

Version 2.5.0 (`tasteskill 2.5.0`) represents a complete rebuild targeting the professional standard of `figma.com` and `x.ai`, superseding the 2.1.x direction-sheet and app-screen pipeline (`draw.mjs`, `assets.mjs`, `lint.mjs`, `inspect.mjs`, `scenes.mjs`) [CHANGELOG.md:7-10].

### Key Architectural Shifts in v2.5.0
- **One Page System**: Every build initiates from a shared foundation (`starter.html`, `system.css`, `system.js`) managed by `assets/layout/deal.mjs` [CHANGELOG.md:13]. Eleven tested hero layouts (`split`, `centred`, `product`, `photo`, `place`, `collage`, `editorial`, `word`, `film`, `statement`, `triptych`) are verified by `assets/layout/check.mjs` [CHANGELOG.md:13].
- **Business-Kind Gating**: Shader grounds (`scripts/effects.mjs`), scroll moments (`scripts/moments.mjs`), scroll-held scenes (`assets/scenes/`), and WebGL object prints (`assets/objects/`) are strictly restricted to `software`, `tech`, and `gaming` pages, capped at four live WebGL contexts with mandatory static fallbacks for mobile and reduced-motion environments [CHANGELOG.md:14].
- **Product UI & Assets**: Integration of 19 product UI fragments (`assets/ui/`) staged in lit feature cards (`assets/ui/cards.css`, `assets/ui/ui.js`), alongside automated curation of photographs via `scripts/photos.mjs` and brand/interface icon resolution via `scripts/icons.mjs` [CHANGELOG.md:15-16].

### Diagram: Natural Language Space to Code Entity Space — v2.5 Build Pipeline

```mermaid
graph TD
    A["UserBriefOrNaturalLanguage"] --> B["scripts/start.mjs"]
    B --> C["library/palettes.json"]
    B --> D["library/type.json"]
    B --> E["starter.html"]
    E --> F["assets/layout/deal.mjs"]
    F --> G["assets/layout/check.mjs"]
    G --> H["system.css"]
    G --> I["system.js"]
    H & I --> J["FinalDeterministicBuild"]
```

Sources: `CHANGELOG.md:7-17`

---

## 3. Pipeline Evolution: Inspection, Consistency Checks, and Browser Concurrency

The verification pipeline underwent a major consolidation in v2.5.0, replacing scattered inspection tools with a unified consistency suite and refining operating system compatibility [CHANGELOG.md:9-27].

### Replacement of Legacy Inspectors
- **`consistency.mjs`**: Supersedes `inspect.mjs` and `lint.mjs`, executing over 100 browser checks across viewports `1440`, `1024`, `768`, and `390` [CHANGELOG.md:18]. It audits rendered visual emptiness, GLSL ES reserved words, WCAG contrast ratios, layout alignment, grid staggers, placeholder detection, and reduced-motion compliance [CHANGELOG.md:18].
- **Ancillary Validators**: Paired with `scripts/perf.mjs` for weight and speed limits and `scripts/shoot.mjs` for screenshot capture [CHANGELOG.md:18].

### Windows & Environment Hardening
- **Robust Symlinking (`install.sh`)**: On Windows and POSIX systems, `install.sh` establishes verified directory junctions or symbolic links rather than silent folder copies, aborting runs if link creation fails [CHANGELOG.md:27].
- **Browser Profile Ownership**: To prevent race conditions where concurrent inspector runs prune active Chrome profiles, throwaway profiles write an ownership manifest (`taste-skill-owner.json`) mapping process IDs to browser instances, ensuring safe cleanup [CHANGELOG.md:26].

### Diagram: Natural Language Space to Code Entity Space — Verification & Consistency Audit

```mermaid
graph TD
    A["GeneratedPageBuild"] --> B["scripts/consistency.mjs"]
    B --> C["HeadlessChromeServer"]
    C --> D["ViewportEvaluator1440And390"]
    D --> E["WCAContrastAndGLSLLinter"]
    E --> F["scripts/perf.mjs"]
    E --> G["scripts/shoot.mjs"]
    F & G --> H["ConsistencyReportFailWarnPass"]
```

Sources: `CHANGELOG.md:7-27`

---

# Page: Core Design Doctrine

# Core Design Doctrine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



Overview of the 'Taste Standard' — the shared engineering and aesthetic framework behind every skill in the `taste-skill` repository. The Taste Standard provides a rigorous framework designed to override statistical biases inherent in Large Language Models (LLMs), moving away from generic templates ("slop") toward curated, agency-tier web design at the level of `figma.com` and `x.ai` [skills/taste-skill/SKILL.md:4-18]().

This parent page summarizes the core pillars of the design doctrine and links to its detailed child pages:
- [House Rules & Anti-Patterns](#2.1) — The nine house rules in `SKILL.md` and banned generic-AI patterns enforced by the consistency auditor [skills/taste-skill/SKILL.md:23-47]().
- [Business Kinds & Page Plans](#2.2) — The kind-of-business routing table and per-kind section orders from `references/sections.md` [skills/taste-skill/SKILL.md:48-73]().
- [Typography, Colour & Copy Standards](#2.3) — Google Fonts pairings, palettes from `library/type.json` and `library/palettes.json`, `:root` tokens in `system.css`, and copy constraints [skills/taste-skill/CHANGELOG.md:1-20]().
- [Motion & Micro-Interaction System](#2.4) — The motion layer in `assets/motion/` (`motion.css`, `motion.js`, `meta.json`) and `references/motion.md` [skills/taste-skill/assets/motion/meta.json:1-15]().

Sources: [skills/taste-skill/SKILL.md:4-22](), [skills/taste-skill/CHANGELOG.md:1-25]()

---

## House Rules & Anti-Patterns

The Taste Standard is anchored by nine inviolable house rules defined in `SKILL.md` that dictate structural, visual, and operational constraints [skills/taste-skill/SKILL.md:23-47](). These rules prevent common AI generation defects—such as image captions, empty grounds, multi-section screens, misaligned edges, excessive tilt, and missing brand markers. Banned generic-AI patterns (or "tells") are actively checked by validation scripts [skills/taste-skill/scripts/consistency.mjs:1-50]().

For detailed rules, banned device categories, and proper alternatives, see [House Rules & Anti-Patterns](#2.1).

**Diagram: Natural Language Rules to Code Verification**
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1[""Taste Standard Doctrine""]
        N2[""Nine House Rules""]
    end

    subgraph "Code Entity Space"
        C1[""SKILL.md""] -->|Encodes| R1[""House Rules 1-9""]
        C2[""consistency.mjs""] -->|AuditsVia| R2[""Real-Browser Validation""]
    end

    N1 -->|MandatedBy| C1
    N2 -->|VerifiedBy| C2
```
Sources: [skills/taste-skill/SKILL.md:23-47](), [skills/taste-skill/scripts/consistency.mjs:1-60]()

---

## Business Kinds & Page Plans

Every build starts by classifying the client's business into one of six core kinds: `software`, `gaming`, `tech`, `product`, `service`, or `place` [skills/taste-skill/SKILL.md:48-64](). This classification dictates page routing, metadata declaration (`<html data-type>`, `<meta name="site-kind">`), and the deterministic section order defined in `references/sections.md` [skills/taste-skill/SKILL.md:50-55]().

For detailed breakdowns of routing tables, metadata requirements, and per-kind page plans, see [Business Kinds & Page Plans](#2.2).

Sources: [skills/taste-skill/SKILL.md:48-74]()

---

## Typography, Colour & Copy Standards

Design-system laws combine curated Google Fonts pairings and color palettes dealt via `scripts/start.mjs` from `library/type.json` and `library/palettes.json` [skills/taste-skill/README.md:123-127](). Tokens are injected into the system stylesheet (`system.css`), establishing consistent fluid scales, tonal surface steps, and low-chroma styling. Copy constraints limit word counts per screen to ensure clarity and professional tone (`references/copy.md`) [skills/taste-skill/SKILL.md:100-102]().

For concrete type scales, palette proportions, contrast rules, and copy limits, see [Typography, Colour & Copy Standards](#2.3).

Sources: [skills/taste-skill/README.md:123-127](), [skills/taste-skill/SKILL.md:100-102]()

---

## Motion & Micro-Interaction System

Motion is handled by a dedicated layer located in `assets/motion/` (`motion.css`, `motion.js`, `meta.json`) adhering to rules in `references/motion.md`. It provides subtle, purposeful feedback—such as hover lifts, photo zooms, button press states, underline draws, and card loops—while strictly forbidding disruptive or flashy patterns like 3D tile rotations, carousels, or timed tabs [skills/taste-skill/SKILL.md:33-36]().

For detailed timing curves, motion budgets, and reduced-motion fallbacks, see [Motion & Micro-Interaction System](#2.4).

**Diagram: Motion Philosophy to Code Implementation**
```mermaid
graph LR
    subgraph "Natural Language Space"
        M1[""Motion Discipline""]
        M2[""Hover Micro-Interactions""]
    end

    subgraph "Code Entity Space"
        E1[""assets/motion/motion.css""] -->|Implements| T1[""Transform & Opacity Rules""]
        E2[""assets/motion/motion.js""] -->|Controls| T2[""Card Loops & Press States""]
    end

    M1 -->|EnforcedVia| E1
    M2 -->|ExecutedBy| E2
```
Sources: [skills/taste-skill/SKILL.md:33-36](), [skills/taste-skill/assets/motion/meta.json:1-15]()

---

### Related Child Pages
* [House Rules & Anti-Patterns](#2.1)
* [Business Kinds & Page Plans](#2.2)
* [Typography, Colour & Copy Standards](#2.3)
* [Motion & Micro-Interaction System](#2.4)

---

# Page: House Rules & Anti-Patterns

# House Rules & Anti-Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



This page serves as a comprehensive technical reference for the nine non-negotiable house rules defined in `SKILL.md` [skills/taste-skill/SKILL.md:23-47](), paired with the forbidden UI patterns ("AI Tells") and anti-slop rules enforced by the automated checker (`consistency.mjs` and `scripts/lib/rules.mjs`). Together, these doctrines dictate how coding agents transition from generic statistical template generation to professional, high-agency frontend engineering.

---

## 1. The Nine House Rules

The nine house rules override all other instructions in the agent skill. They ensure structural discipline, typographic clarity, and absolute visual integrity across viewports [skills/taste-skill/SKILL.md:23-25]().

1. **No Image Captions:** No caption or description may sit under any image, render, or visual. Licence credits belong exclusively in a single footer line [skills/taste-skill/SKILL.md:27-28]().
2. **Never an Empty Ground:** Every visual must render reliably across viewports (1440, 1024, 768, and 390px) without collapsing or leaving dead layout space [skills/taste-skill/SKILL.md:29-29]().
3. **One Section per Screen:** The hero stands alone on the first screen. Every subsequent section is exactly one or two screens tall at 1440x900px, preventing adjacent section headings from peeking into view [skills/taste-skill/SKILL.md:30-32]().
4. **Equal Edges:** Strict enforcement of equal left and right content margins across all screen compositions [skills/taste-skill/SKILL.md:32-32]().
5. **Hover Micro-Animations:** Linked cards lift 2px; photos zoom 1.02–1.03x inside their frames; buttons step on hover and press on click; underlines draw smoothly; card loops cycle in 2.5–4 seconds, repeating and restarting on hover. The motion layer manages this natively; stripping or overriding it is prohibited. Tilt, carousels, and timed tabs are banned [skills/taste-skill/SKILL.md:33-36]().
6. **Real Photographs & Grounds:** Prioritize high-quality real photographs, refined backgrounds, superior heroes, structured layouts, and robust typography [skills/taste-skill/SKILL.md:37-38]().
7. **Real Icons & Diagram Visuals:** Use real, full-colour product icons (never drawn ones) and compact diagram visuals in cards (such as hub-and-branch nodes, single-input multi-lane processors, and animated signal pulses) [skills/taste-skill/SKILL.md:39-41]().
8. **Technical Trade Gating:** Major award-site scenes and creative moments are core features, but shader effects are restricted strictly to technical trades (tech, AI, developer tools, gaming, fintech, hardware). Local businesses (cafes, bakeries, guesthouses, shops) rely purely on real photographs [skills/taste-skill/SKILL.md:42-44]().
9. **Address & Contact Rules:** Addresses must use street and district only (or just the district if no street is specified), omitting house numbers, postcodes, coordinates, register numbers, VAT numbers, and real phone formats. Contacts must use `.example` domains [skills/taste-skill/SKILL.md:45-47]().

### System Mapping: House Rules to Code Enforcement

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Agent_Build_Request"] --> B["House_Rules_Validation"]
        B1["No_Image_Captions"]
        B2["One_Section_Per_Screen"]
        B3["Equal_Edges"]
        B4["Tech_Only_Effects"]
    end

    subgraph "CodeEntitySpace"
        C["consistency.mjs"]
        D["rules.mjs"]
        E["layout.css"]
        F["motion.css"]
    end

    B1 -.->|"audit"| C
    B2 -.->|"check"| E
    B3 -.->|"enforce"| E
    B4 -.->|"validate"| D

    C --> G["Pass_Fail_Exit_Code"]
    D --> G
    E --> G
    F --> G
```
Sources: [skills/taste-skill/SKILL.md:23-47](), [skills/taste-skill/scripts/lib/rules.mjs:1-78]()

---

## 2. First & Second Wave Tells (2023–2025)

Automated validators scan markup and DOM structures to eradicate predictable visual signatures and statistical biases common in default LLM outputs.

### First Wave (2023–2024)
* **Violet / Indigo Gradients:** Hero sections, buttons, and background glows utilizing violet/indigo fades are **banned** and replaced with the dealt palette or flat color.
* **Gradient-Filled Headline Text:** Text filled with linear gradients is **banned** in favor of solid ink.
* **Glass Panels:** Backdrop blur and translucent cards are **warned** when multiple instances appear (`s.blurred > 1`); opaque surfaces one tone step from the ground are preferred.
* **Generic Soft Shadows:** Soft grey drop shadows under every card are **banned** (`s.shadowStatic`) and replaced with tone steps or unboxed structures.
* **Three Identical Feature Cards:** Symmetrical grids of three identical feature cards with icons in rounded squares are **banned**.
* **Emoji Icons/Bullets:** Using emoji as interface icons or list bullet points is **banned** (`m.page.emoji`).

### Second Wave (2025)
* **Eyebrows & Kickers:** Tiny tracked uppercase labels positioned above main headings (`m.eyebrows.length`) are **banned**.
* **Pill Badges:** Hero status badges ("New", "Beta", "Introducing") floating above headlines are **banned**.
* **Bento Grid Overuse:** Bento grid tile layouts used indiscriminately as default feature sections are restricted to dense-tile constraints with strict sizing rules.
* **Decorative Status Dots:** Pulsing "live" indicators and "Available for work" status dots are stripped by validation checks.

Sources: [skills/taste-skill/references/tells.md:23-50](), [skills/taste-skill/scripts/lib/rules.mjs:50-77]()

---

## 3. Third Wave & Gallery Fashion Tells

The third wave covers stylistic "fixes" that devolved into overused tropes, alongside award-site gallery fashions that carry zero informational value.

### The Third Wave (2025–2026): The "Fix" That Became the Look
* **Cream Ground & Terracotta:** Yellow-cream grounds combined with terracotta/rust/clay accents are **banned** together via `colourFamily()` checks.
* **Broadsheet Cosplay:** Hairline grid rules everywhere combined with zero border radius and dense columns are **banned** via hairline inspection rules (`s.hairlines`).
* **Performative Labels:** Pseudo-journalistic metadata strings like "Field notes", "Quietly trusted by", or "On our desks" are flagged by copy linters.

### Gallery Fashion Banned as House Style
Enforced rigorously by `skills/taste-skill/scripts/lib/rules.mjs` [skills/taste-skill/scripts/lib/rules.mjs:1-78](), these tropes are prohibited:
* **Monospace Micro-Labels:** Monospace type outside literal `<pre>/`<code>` blocks is **banned** (`m.type.monoProseShare`).
* **Index Numbering:** Decorative sequence markers like `01 / 02 / 03`, `(001)`, or `Step 02` (`m.numbered.length`) are **banned**.
* **Thin Rules & Hairlines:** Hairline dividers, ruled grid lines, and 1px outlined boxes (`s.hairlines`, `s.outlinedBoxes`) are **banned** when exceeding thresholds.
* **Design-Tool Chrome:** Crosshairs, crop marks, selection handles, dashed alignment guides, and screen rulers are **banned**.
* **Agency Micro-Meta:** Local timestamps, geographic coordinates, weather badges, version stamps, and middle-dot strings are flagged by micro-label linters.

### Validator Inspection Flow for Banned Elements

```mermaid
graph LR
    subgraph "DOM_Element_Scan"
        E1["Eyebrows_Kickers"]
        E2["Monospace_Prose"]
        E3["Index_Numbers"]
        E4["Hairline_Dividers"]
    end

    subgraph "Validation_Rules"
        V1["m_eyebrows_length"]
        V2["m_type_monoProseShare"]
        V3["m_numbered_length"]
        V4["s_hairlines"]
    end

    subgraph "Inspection_Outcome"
        O1["FAIL_eyebrow"]
        O2["FAIL_mono"]
        O3["FAIL_numbering"]
        O4["FAIL_WARN_hairline"]
    end

    E1 --> V1 --> O1
    E2 --> V2 --> O2
    E3 --> V3 --> O3
    E4 --> V4 --> O4
```
Sources: [skills/taste-skill/references/tells.md:51-83](), [skills/taste-skill/scripts/lib/rules.mjs:50-75]()

---

## 4. Structural, Copy & Motion Tells

Beyond superficial visuals, structural layouts, copywriting patterns, and animation behaviors are strictly regulated.

### Structural Tells
* **Over-length Headlines:** Headlines running past two lines (`h.lines > 2`) at display size are **banned**.
* **Center Alignment Overuse:** Centering content across more than 72% of page sections triggers a warning.
* **Uniform Border Radius:** Applying a single medium radius (12-16px) universally is prohibited in favor of explicit architectural styling.
* **Invented Social Proof:** Fabricated client logos, fake customer testimonials, and generic star rating rows are **banned**.

### Copy & Motion Tells
* **Buzzwords & Genre Verbs:** Terms like *unlock*, *supercharge*, *seamless*, *elevate*, *effortless*, *cutting-edge*, and *all-in-one* are flagged.
* **Structural Cliques:** "Not just X, it's Y" formations, tricolon headlines, and excessive em-dashes.
* **Generic Call-to-Actions:** Buttons labeled "Get started" or "Learn more" without explicit action context.
* **Motion Violations:** Identical fade-up animations on every block, excessive staggered hero entrances, bounce easing functions, and broken infinite loops are strictly prohibited, aligning with the motion budget principles defined in `assets/base.css` [skills/taste-skill/assets/base.css:94-103]().

Sources: [skills/taste-skill/references/tells.md:84-108](), [skills/taste-skill/scripts/lib/rules.mjs:36-40](), [skills/taste-skill/assets/base.css:94-103]()

---

## 5. Why Removal Is Not Enough

Simply removing every detected tell without substituting intentional design yields an empty page with good manners—an "avoidance aesthetic" that functions as its own recognizable tell [skills/taste-skill/references/tells.md:109-112](). 

The system mandates that eliminating slop must be paired with positive composition: drawing from the direction library, utilizing verified open-collection imagery, establishing a rigorous typographic hierarchy, and enforcing strict layout variation through the validation engine.

Sources: [skills/taste-skill/references/tells.md:109-115](), [skills/taste-skill/scripts/lib/rules.mjs:1-137]()

---

# Page: Business Kinds & Page Plans

# Business Kinds & Page Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



## Purpose and Scope

This page details the business-kind routing system in the `taste-skill` codebase (`design-taste-frontend`). The system uses the declared kind of business (`software`, `gaming`, `tech`, `product`, `service`, or `place`) to govern visual constraints, layout composition, script execution, and feature gating (such as restricting WebGL shaders and scroll scenes exclusively to technical trades). It covers HTML markup declarations, meta tags, script dealer parameters, and per-kind page plans defined in the reference documents.

Sources: [SKILL.md:1-12](), [SKILL.md:48-55]()

---

## 1. Business Kinds & Metadata Declarations

Every build begins by declaring the business kind. This declaration is embedded directly into the DOM via `<html data-type>` and mirrored in document metadata so that scripts (`start.mjs`, `moments.mjs`) and the consistency checker (`consistency.mjs`) can adapt validation rules accordingly.

The routing table maps business briefs to specific internal page types, site kinds, and kinds:

| Brief | Page Type (`page-type`) | Site Kind (`site-kind`) | Kind |
|---|---|---|---|
| App, SaaS, AI, developer tool, fintech/banking app, or software studio | `software` | `software` | `software` |
| A game or game studio launch | `software` | `gaming` | `gaming` |
| Hardware or tech device (drone, robot arm, keyboard) | `product` | `tech` | `tech` |
| Physical product or brand (chair, bike, coffee beans online) | `product` | `other` | `product` |
| Professional services (clinic, law firm, agency, creative studio) | `service` | `other` | `service` |
| Physical venues/retail (cafe, bar, bakery, restaurant, hotel, shop, gym) | `place` | `other` | `place` |

*Note: A maker with a physical store or workshop (e.g., ceramics studio, bakery with a web shop) is classified as a **place**, with its web shop treated as a goods section. It is classified as a product only when no physical visitor interaction occurs.*

Sources: [SKILL.md:48-67](), [CHANGELOG.md:14]()

```mermaid
graph TD
    HTML["HTMLDocument"] -->|data-type| PageType["page-type meta"]
    HTML -->|meta name| SiteKind["site-kind meta"]
    HTML -->|meta name| PageKind["page-kind place meta"]
    
    PageType -->|Read by| StartMJS["scripts/start.mjs"]
    SiteKind -->|Read by| MomentsMJS["scripts/moments.mjs"]
    PageKind -->|Read by| ConsistencyMJS["scripts/consistency.mjs"]
    
    StartMJS -->|Deals Tokens| Tokens["Token & Layout Deals"]
    MomentsMJS -->|Gates Effects| EffectGating["WebGL & Motion Gating"]
```
*Figure 1: Metadata Declaration to Script Entity Mapping*

Sources: [SKILL.md:48-55](), [CHANGELOG.md:14]()

---

## 2. Per-Kind Page Plans & Section Orders

Page composition, visual density, and asset requirements are driven entirely by the declared business kind. The reference specifications in `references/sections.md` and `sections-library.md` enforce distinct structural blueprints for each kind.

### Place
- **Lead Assets:** Photographs lead the page (12 to 20 on full-length pages, 8 to 12 compact, under 8 for short 3-screen pages). If client photographs are missing, the draft path rules apply.
- **Hero:** A photograph whenever an appropriate frame fits (e.g., a remote location's landscape).
- **Structure:** The visit block sits on screen two, followed by the offer, the place details, and orders/booking.
- **Variety Rules:** Flat grounds, square photographs, a single button style, and a phone bar. Zero shader effects, grounds, moments, loops, UI fragments, diagrams, or tabs. List text is set strictly at `16px`.

### Product & Service (Site-Kind: Other)
- **Lead Assets:** Photographs lead (product, personnel, rooms, work — two or more per screen on product pages). Real icons represent studio tools; a maximum of one still diagram is allowed.
- **Restrictions:** Flat grounds and a single brand band. No shader effects, print treatments, grain, gradients, moments, scenes, or loops. WebGL is strictly reserved for the interactive product render object.
- **Physical Product Requirements:** Rendered via `assets/objects/product-render` stills if photographs are absent. The product must be shown large and whole in the hero (filling most of its frame or anchored to the ground), avoiding mid-size presentations inside grey rounded panels on grey backgrounds. Every section features a unique view (no duplicate camera angles), and every headline claim must be visually supported.

### Tech (Software, Gaming, Hardware)
- **Lead Assets:** The client's core subject leads at true scale.
- **Software:** Features a primary UI in a single full-width `app-frame` showing real functional states (e.g., code review diffs with actionable buttons), avoiding generic dashboards or fragmented small panels. Cards use lit feature panels, pulsing node-and-line diagrams, and real brand/interface icons.
- **Hardware:** Relies on product photographs or high-fidelity studio renders, never split heroes consisting solely of order forms or drawn vector SVGs.
- **Gaming:** Features the title in the `h1`, a launch summary line, and the game world rendered as full-bleed key art. Shader effects are restricted to specific, non-intrusive contexts.
- **Copy & Effects Constraints:** Constrained to 60–80 words per screen outside UI mocks. Effects are limited to a single shader ground in the hero or designated visual frame, with static fallbacks enforced for mobile viewports and reduced-motion user preferences.

Sources: [SKILL.md:72-103](), [CHANGELOG.md:14-20]()

```mermaid
graph TD
    KindInput[Business Kind Input] --> CheckSoftware{Software / Gaming / Tech?}
    
    CheckSoftware -->|Yes| TechPlan["Tech Plan: App Frames, Shaders, UI Fragments"]
    CheckSoftware -->|No| CheckPlace{Place?}
    
    CheckPlace -->|Yes| PlacePlan["Place Plan: 12-20 Photos, Flat Grounds, No GLSL"]
    CheckPlace -->|No| ProductPlan["Product/Service Plan: Large Renders, Flat UI, No Shaders"]
    
    TechPlan --> ScriptEffects["scripts/effects.mjs & scripts/moments.mjs"]
    PlacePlan --> StaticRender["Pure HTML/CSS & Photo Assets"]
    ProductPlan --> StaticRender
```
*Figure 2: Business Kind Resolution and Asset Strategy*

Sources: [SKILL.md:48-103](), [CHANGELOG.md:14]()

---

## 3. Effect and Feature Gating by Business Kind

To maintain the professional aesthetic standard, the codebase strictly partitions advanced visual effects based on the business kind.

- **Tech-Only Enforcement:** Shader grounds (`assets/effects/`), creative pointer/scroll moments (`assets/moments/`), scroll-held big scenes (`assets/scenes/`), and WebGL object prints (`assets/objects/`) are compiled and executed **only** on `software`, `tech`, and `gaming` pages.
- **Strict Prohibition for Venues and Services:** Cafes, hotels, shops, studios, services, and non-technical physical products receive zero WebGL, shader effects, or scroll-driven animation loops. They rely entirely on high-grade photography, typographical hierarchy, and clean flat color palettes.
- **WebGL Context Cap:** Technical pages share a strict budget cap of **4 live WebGL contexts** maximum across the DOM, and every shader effect must implement verified static phone and reduced-motion fallback rendering states.

Sources: [SKILL.md:68-71](), [CHANGELOG.md:14](), [SKILL.md:43-44]()

---
Sources: [SKILL.md:1-12](), [SKILL.md:48-103](), [CHANGELOG.md:1-27]()

---

# Page: Typography, Colour & Copy Standards

# Typography, Colour & Copy Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



## Purpose & Scope
This page details the design-system laws implemented in the taste-skill codebase. It covers Google Fonts pairings and palettes sourced from `library/type.json` and `library/palettes.json` and dealt by `scripts/start.mjs`, the `:root` design token architecture in `assets/system.css`, layout constraints from `references/layout.md`, and plain-language copy constraints from `references/copy.md`.

---

## 1. Typographic Architecture & Font Loading Rules

Typography distinguishes designed interfaces from generated stubs `[skills/taste-skill/references/type.md:1-4]`. Font pairings are defined centrally in `library/type.json` and mapped into CSS custom properties by `scripts/start.mjs` `[skills/taste-skill/library/type.json:1-49]`.

### Type Scale and Step Tokens
The design system enforces a strict 5-step typographic hierarchy using viewport-scaling `clamp()` functions `[skills/taste-skill/references/type.md:39-55]`:
* `--step-small`: 13–14px (`clamp(0.8125rem, 0.79rem + 0.1vw, 0.875rem)`) for captions and legal text `[skills/taste-skill/references/type.md:49]`.
* `--step-body`: 17–19px (`clamp(1.0625rem, 1rem + 0.25vw, 1.1875rem)`) for body paragraphs `[skills/taste-skill/references/type.md:50]`.
* `--step-lead`: 20–26px (`clamp(1.25rem, 1.1rem + 0.7vw, 1.625rem)`) for supporting lines `[skills/taste-skill/references/type.md:51]`.
* `--step-head`: 32–64px (`clamp(2rem, 1.3rem + 3.2vw, 4rem)`) for section headings `[skills/taste-skill/references/type.md:52]`.
* `--step-display`: Set by the hero blueprint (`clamp(3rem, 1rem + 9vw, 9rem)`) `[skills/taste-skill/references/type.md:53]`.

Sources: `[skills/taste-skill/references/type.md:39-64]`, `[skills/taste-skill/library/type.json:1-49]`

### Display vs. Body Formatting
Display type (>40px) requires strict tracking and leading adjustments to compensate for optical spacing anomalies `[skills/taste-skill/references/type.md:65-73]`:
* **Tracking:** Scales inversely with size (`-0.035em`) `[skills/taste-skill/references/type.md:73]`.
* **Leading:** Set tightly between `0.85` and `1.05` for display type `[skills/taste-skill/references/type.md:72,83-84]`.
* **Optical Alignment:** Glyphs with diagonal or round edges (`O`, `C`, `A`, `T`, `W`) apply manual negative offsets (`margin-left: -0.05em`) `[skills/taste-skill/references/type.md:87-89]`.
* **Measure:** Body paragraphs restrict line length to `max-width: 62ch` `[skills/taste-skill/references/type.md:99,105]`.

Sources: `[skills/taste-skill/references/type.md:65-113]`

Diagram: Natural Language Space to Code Entity Space: Typography Dealing
```mermaid
graph TD
    "NaturalLangSpace:FontPairingSelection" -->|"scripts/start.mjs"| ParseType["start.mjs:parseTypeConfig"]
    ParseType -->|"library/type.json"| TypeJSON["library/type.json:GoogleFontsMap"]
    TypeJSON -->|"emit CSS"| RootCSS["assets/system.css:--font-display"]
    RootCSS --> DOMNode["DOMElement:HeadingStyleApplication"]
```
Sources: `[skills/taste-skill/scripts/start.mjs:1-80]`, `[skills/taste-skill/library/type.json:1-49]`, `[skills/taste-skill/assets/system.css:1-50]`

---

## 2. Colour Systems, Palettes & `:root` Tokens

Palettes are loaded from `library/palettes.json` and injected into the `:root` scope of `assets/system.css` by `scripts/start.mjs` `[skills/taste-skill/library/palettes.json:1-30]`, `[skills/taste-skill/assets/system.css:1-40]`.

### Palette Roles & Tokenization
Every build enforces a named role architecture `[skills/taste-skill/references/colour.md:36-46]`:
```css
:root {
  --bg: …;          /* Ground surface */
  --surface: …;     /* Filled panels, form fields */
  --ink: …;         /* Primary text */
  --muted: …;       /* Secondary text */
  --accent: …;      /* Single accent hue */
  --accent-ink: …;  /* Text on accent */
}
```
1px borders and generic box-shadows are strictly prohibited; depth and separation are achieved through tonal steps between `--bg` and `--surface` (2–6 lightness points) `[skills/taste-skill/references/colour.md:67-84]`.

Sources: `[skills/taste-skill/references/colour.md:34-51]`, `[skills/taste-skill/library/palettes.json:1-30]`, `[skills/taste-skill/assets/system.css:1-45]`

Diagram: Natural Language Space to Code Entity Space: Palette Dealing Pipeline
```mermaid
graph TD
    "NaturalLangSpace:BrandVibeRequest" -->|"scripts/start.mjs"| DealPalette["start.mjs:dealPalette"]
    DealPalette -->|"library/palettes.json"| PalettesJSON["library/palettes.json:PaletteCollection"]
    PalettesJSON -->|"inject root"| SystemCSS["assets/system.css::root"]
    SystemCSS -->|"render"| BrowserEngine["ConsistencyChecker:consistency.mjs"]
```
Sources: `[skills/taste-skill/scripts/start.mjs:1-90]`, `[skills/taste-skill/library/palettes.json:1-30]`, `[skills/taste-skill/assets/system.css:1-40]`

---

## 3. Grid, Margins & Section Rhythm

Layout structure enforces tight, edge-to-edge flow and strict rhythm controls `[skills/taste-skill/references/layout.md:1-24]`.

### Margins and the 12-Column Grid
```css
:root {
  --margin: clamp(1rem, 2.2vw, 2rem);   /* 16–32px outer bounds */
  --gutter: clamp(0.75rem, 1.4vw, 1.5rem);
}
.wrap { padding-inline: var(---margin); }
.grid { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); column-gap: var(--gutter); }
```
Visible grid lines, guide lines, or crosshairs are banned `[skills/taste-skill/references/layout.md:51-60]`. Adjacent sections are forbidden from sharing identical structural layouts to enforce visual variety `[skills/taste-skill/references/layout.md:102-104]`.

Sources: `[skills/taste-skill/references/layout.md:40-61]`, `[skills/taste-skill/references/layout.md:94-112]`

---

## 4. Copy Constraints & Headline Budgets

Copy is treated as a structural design constraint. Arguments must be concrete and plain-spoken `[skills/taste-skill/references/copy.md:1-16]`.

### Headline Arithmetic & Word Limits
* **Hero Headlines:** Budgeted to **32 characters or fewer** (4–6 words) to guarantee fitting within two lines at standard desktop viewports `[skills/taste-skill/references/copy.md:39-64]`.
* **Screen Word Budget:** Tech pages must maintain **60 to 80 words per screen** outside UI mocks to prevent cognitive overload `[skills/taste-skill/references/copy.md:65-80]` (` SKILL.md [skills/taste-skill/SKILL.md:102-102]()`).
* **Banned Patterns:** Mad-libs formulas ("The AI-powered platform for..."), tricolons ("Fast. Simple. Secure."), and unprompted marketing filler are flagged and rejected `[skills/taste-skill/references/copy.md:101-110]`.

Sources: `[skills/taste-skill/references/copy.md:39-110]`, `[skills/taste-skill/SKILL.md:100-103]`

---

# Page: Motion & Micro-Interaction System

# Motion & Micro-Interaction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



## 1. Purpose & Scope

The motion and micro-interaction layer located in `assets/motion/` (`motion.css`, `motion.js`, `meta.json`) and defined by `references/motion.md` governs kinetic responses, tactile feedback, and structural transitions across the taste-skill system [CHANGELOG.md:23-24](), [SKILL.md:33-36](). Motion is treated as a final, considered layer that enhances readability and interface agency rather than acting as a crutch for weak layouts [references/motion.md:1-16]().

Sources: [assets/motion/meta.json:1-15](), [references/motion.md:1-25]()

## 2. Core Micro-Interactions

Micro-interactions provide immediate, restrained tactile feedback under the user's hand, strictly bound to performance-safe properties [CHANGELOG.md:23-24](), [references/motion.md:39-40]():
*   **Button Step & Press:** Buttons step `1px` on hover and press downward on click.
*   **Card Lifts:** Linked cards lift `2px` via GPU-accelerated transforms.
*   **Photo Zooms:** Photographs scale subtly (`1.02` to `1.03`) inside their overflow-hidden frame on hover.
*   **Underline Draws:** Text links and structural anchors feature expanding underline draws driven by CSS scaling or `clip-path`.
*   **Card Loops:** Automated card loops cycle within `2.5` to `4` seconds, cleanly repeating and restarting on hover.

Sources: [CHANGELOG.md:23-24](), [SKILL.md:33-36](), [references/motion.md:39-42]()

## 3. Forbidden Motion Anti-Patterns

To maintain enterprise-grade visual discipline and prevent AI-generation tells, specific kinetic patterns are strictly forbidden:
*   **Tilt Effects:** 3D perspective tilts on cards or containers are banned.
*   **Carousels:** Automated or manual sliding carousels are forbidden in favor of direct stacked layouts or grid flows.
*   **Timed Tabs:** Auto-advancing or timed tab widgets are prohibited.
*   **Layout Thrashing Properties:** Animating non-composite properties such as `height`, `width`, `margin`, `top`, or `left` is strictly forbidden.
*   **Elastic Easings:** Bounce or elastic easing curves are banned in favor of precise cubic-bezier tokens.

Sources: [SKILL.md:35-36](), [references/motion.md:44-47]()

## 4. Timing Tokens, Easing Curves & Performance

To eliminate weak CSS keywords and inconsistent speeds, the system defines explicit cubic-bezier tokens and duration variables in `assets/motion/motion.css` [references/motion.md:103-125]().

```css
:root {
  --ease-out: cubic-bezier(0.22, 1, 0.36, 1);        /* entrances, moving hovers, UI under 600ms */
  --ease-expo: cubic-bezier(0.16, 1, 0.3, 1);        /* reveals of 800ms and longer, line rises, openings */
  --ease-in-out: cubic-bezier(0.76, 0, 0.24, 1);     /* wipes, panels, things that travel while visible */
}
```

*   **GPU Safety:** Only composite-safe properties (`transform`, `opacity`, `clip-path`) are permitted for animation to guarantee 60fps rendering without layout reflows [references/motion.md:70-72]().

Sources: [references/motion.md:70-72](), [references/motion.md:96-125]()

## 5. Reduced-Motion & Fallback Enforcement

Animations must never compromise accessibility or usability [references/motion.md:83-86](). Under the `prefers-reduced-motion: reduce` media query, automated loops, scroll scrubbing, and complex staging collapse instantly to static end-states where only colour changes occur [CHANGELOG.md:23-24](), [references/motion.md:83-86]().

Sources: [CHANGELOG.md:23-24](), [references/motion.md:83-86]()

## 6. Architecture & Data Flow Diagrams

### Diagram 1: Motion Natural Language to Code Entity Space
This diagram maps abstract motion requirements to their concrete files and DOM runtime handlers in `assets/motion/`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL1[""Hover Lift & Photo Zoom""]
        NL2[""Button Step & Press""]
        NL3[""Card Loop Cycle""]
    end

    subgraph "Code_Entity_Space"
        CE1["assets/motion/motion.css"] --> MC1["transform: translateY(-2px) scale(1.02)"]
        CE2["assets/motion/motion.js"] --> MC2["EventListener click / mousedown states"]
        CE3["assets/motion/meta.json"] --> MC3["Loop timing config (2.5s - 4s)"]
    end

    subgraph "DOM_Execution_And_Fallbacks"
        MC1 & MC2 & MC3 --> DOM["DOM Class toggling & GPU composite layers"]
        DOM --> FB["prefers-reduced-motion: reduce (static colour-only fallback)"]
    end

    style FB stroke-width:4px
```
Sources: [assets/motion/motion.css]() , [assets/motion/motion.js]() , [assets/motion/meta.json]() , [references/motion.md:39-86]()

### Diagram 2: Motion State Machine & Interaction Lifecycle
This diagram outlines how `assets/motion/motion.js` handles interactive triggers and resets.

```mermaid
graph LR
    subgraph "Trigger_Detection"
        A["Pointer Enter / Focus"] --> B["Apply --ease-out transform"]
    end

    subgraph "Active_State"
        B --> C["Hover Lift: 2px / Photo Zoom: 1.03"]
        C --> D["Click / Press Event"]
        D --> E["Step 1px down"]
    end

    subgraph "Restoration"
        E --> F["Pointer Leave / Blur"]
        F --> G["Reset to baseline transform"]
    end

    style C stroke-width:4px
```
Sources: [assets/motion/motion.js]() , [references/motion.md:39-42]()

---

# Page: The One Page System

# The One Page System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This page provides an overview of the shared HTML, CSS, and JavaScript foundation that every `taste-skill` build starts from. The One Page System enforces a strict architectural contract: one section per screen, equal left and right content edges, a fixed navigation header, and a consistent closing footer (`footer.closing`). Every build initializes from a uniform baseline (`starter.html`, `system.css`, and `system.js`) before layering dealt tokens, typography, palettes, and components on top.

For detailed technical breakdowns, see the following child pages:
- [starter.html, system.css & system.js](#3.1)
- [Layout & Hero Dealing](#3.2)
- [Section Library & Page Rhythm](#3.3)

---

## 3.1 starter.html, system.css & system.js

The base template and system stylesheet/script provide the uniform document skeleton required for every generated page. This includes mandatory `<head>` link structures, CSS custom property token roots, a standard section container hierarchy, fixed navigation elements, and the standard closing footer (`footer.closing`). 

Builds layer dealt design tokens, palettes, and layout components on top of this foundation as specified in `references/system.md`. For a thorough exploration of document initialization, CSS variable bindings, and script execution flow, see [starter.html, system.css & system.js](#3.1).

```mermaid
graph TD
    A["Natural Language Brief"] --> B["scripts/start.mjs"]
    B --> C["starter.html"]
    C --> D["system.css"]
    C --> E["system.js"]
    subgraph "Code Entity Space"
        C
        D
        E
    end
```
**Diagram: Initialization Flow from Brief to System Foundation**

Sources:
- `CHANGELOG.md:13-17`()
- `README.md:123-126`()

---

## 3.2 Layout & Hero Dealing

Located under `assets/layout/`, the hero dealing system manages eleven tested hero layouts (`split`, `centred`, `product`, `photo`, `place`, `collage`, `editorial`, `word`, `film`, `statement`, and `triptych`) defined in `heroes.json` and associated `hero-*.html` templates. 

The dealing script `deal.mjs` assigns appropriate hero compositions based on the page kind, while `check.mjs` and `layout-check.js` execute automated stress-testing against edge cases such as excessively long headlines. For complete details on layout contracts, CSS structures, and validation rules, see [Layout & Hero Dealing](#3.2).

```mermaid
graph TD
    A["Page Kind & Brief"] --> B["assets/layout/deal.mjs"]
    B --> C["heroes.json"]
    C --> D["hero-*.html Templates"]
    D --> E["assets/layout/check.mjs"]
    subgraph "Code Entity Space"
        B
        C
        D
        E
    end
```
**Diagram: Hero Layout Dealing and Verification Pipeline**

Sources:
- `CHANGELOG.md:13-13`()
- `README.md:126-126`()

---

## 3.3 Section Library & Page Rhythm

Page composition and section pacing are governed by `references/sections.md` and `sections-library.md`. This library establishes the catalogue of valid section compositions, strict per-kind section ordering rules, variety constraints preventing duplicate structural patterns on a single page, and rhythm checks ensuring the one-section-per-screen layout contract is maintained across viewports.

For comprehensive documentation on section patterns, layout variety rules, and rhythm validation routines, see [Section Library & Page Rhythm](#3.3).

Sources:
- `CHANGELOG.md:13-25`()
- `README.md:125-126`()

---

# Page: starter.html, system.css & system.js

# starter.html, system.css & system.js

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



## Purpose and Scope

This page documents the foundational runtime architecture of the `taste-skill` framework, focusing on `assets/starter.html`, `assets/system.css`, and `assets/system.js` as defined in `references/system.md`. Every build executed by an agent instantiates this exact layout contract: a strict one-section-per-screen rhythm, equal left and right content edges, fixed navigation, and a standardized footer (`footer.closing`). We examine how design tokens dealt by `scripts/start.mjs` and components from library assets are layered on top of this static skeleton.

---

## 1. Base Template Architecture (`starter.html`)

The base template `starter.html` acts as the universal entry point for all generated company websites [README.md:123-125](). It establishes the mandatory document head metadata, semantic root attributes for business-kind routing (`<html data-type>`, `<meta name="page-type">`, and `<meta name="site-kind">`) [skills/taste-skill/SKILL.md:48-55](), and the immutable section skeleton.

```mermaid
graph TD
    sub-natural-language["Natural Language Space"]
    NL_Brief["Client Business Brief"] --> NL_Kind["Business Kind Classification"]

    sub-code-entity["Code Entity Space"]
    NL_Kind --> HTML_Root["html[data-type] & meta[name='page-type']" ]
    HTML_Root --> Starter["assets/starter.html"]
    Starter --> HeadLinks["System Head Links"]
    Starter --> TokenRoot["CSS :root Token Injection"]
    Starter --> BodySkeleton["Section Skeleton & fixed nav"]
    
    style HTML_Root fill:none,stroke:#000,stroke-width:1px
    style Starter fill:none,stroke:#000,stroke-width:1px
    style HeadLinks fill:none,stroke:#000,stroke-width:1px
    style TokenRoot fill:none,stroke:#000,stroke-width:1px
    style BodySkeleton fill:none,stroke:#000,stroke-width:1px
```

*Figure 1: Bootstrapping flow from business brief classification to `assets/starter.html` initialization.*

Sources: `README.md:123-125]`, `skills/taste-skill/SKILL.md:48-55`

---

## 2. The System Stylesheet (`system.css`)

`assets/system.css` enforces the global design constraints required to meet the `figma.com` and `x.ai` quality bar [skills/taste-skill/SKILL.md:14-18](). It establishes the base CSS variable `:root` token set dealt by `scripts/start.mjs` [README.md:126-127](), layout grids, and typography scaling.

Key layout rules enforced in the stylesheet include:
- **Equal Edges:** Strict left and right padding symmetry across viewports [skills/taste-skill/SKILL.md:32]().
- **Screen Rhythm:** Each section is bounded to exactly one or two screens tall at 1440x900 resolution, preventing nested scroll containers or overlapping section headers [skills/taste-skill/SKILL.md:30-31]().
- **Micro-animations:** Hover lifts (2px elevation), photo zooms (`1.02-1.03` scale inside frames), and button states [skills/taste-skill/SKILL.md:33-36]().

Sources: `README.md:123-127]`, `skills/taste-skill/SKILL.md:30-36`

---

## 3. System Scripting & Interaction (`system.js`)

`assets/system.js` handles runtime behaviors, including fixed navigation scroll states, intersection observers for section visibility tracking, and micro-interaction hooks. It ensures that interactive elements such as card loops, button press events, and motion fallbacks execute without layout thrashing.

```mermaid
graph TD
    sub-code-entity["Code Entity Space"]
    Init["assets/system.js DOMContentLoaded"] --> NavObserver["IntersectionObserver Fixed Nav"]
    Init --> MicroInteractions["Hover & Press Event Listeners"]
    Init --> MotionFallback["Reduced-Motion & Viewport Check"]
    
    style Init fill:none,stroke:#000,stroke-width:1px
    style NavObserver fill:none,stroke:#000,stroke-width:1px
    style MicroInteractions fill:none,stroke:#000,stroke-width:1px
    style MotionFallback fill:none,stroke:#000,stroke-width:1px
```

*Figure 2: Runtime initialization and event binding architecture within `assets/system.js`.*

Sources: `README.md:123-127]`, `skills/taste-skill/SKILL.md:33-36`

---

## 4. Footer and Closing (`footer.closing`)

The terminal section of `starter.html` incorporates the standard `footer.closing` block. In accordance with the project's house rules, no image captions or descriptions are permitted under visuals; instead, all licensing credits and metadata are consolidated into a single clean footer line [skills/taste-skill/SKILL.md:27-28](). Street-level addresses, district data, and sanitized `.example` contact details are anchored here without violating privacy or realism constraints [skills/taste-skill/SKILL.md:45-46]().

Sources: `skills/taste-skill/SKILL.md:27-28]`, `skills/taste-skill/SKILL.md:45-46`

---

## 5. Layering Dealt Tokens and Components

When an agent initiates a build, CLI scripts and layout dealers modify the base `starter.html` structure by injecting computed assets from library directories.

```mermaid
graph TD
    sub-code-entity["Code Entity Space"]
    StartScript["scripts/start.mjs"] --> TokenDeal["Deal Palettes & Typography"]
    LayoutDealer["assets/layout/deal.mjs"] --> LayoutInject["Inject Hero & Sections"]
    TokenDeal --> StarterHTML["assets/starter.html"]
    LayoutInject --> StarterHTML
    StarterHTML --> ConsistencyChecker["scripts/consistency.mjs"]

    style StartScript fill:none,stroke:#000,stroke-width:1px
    style TokenDeal fill:none,stroke:#000,stroke-width:1px
    style LayoutDealer fill:none,stroke:#000,stroke-width:1px
    style LayoutInject fill:none,stroke:#000,stroke-width:1px
    style StarterHTML fill:none,stroke:#000,stroke-width:1px
    style ConsistencyChecker fill:none,stroke:#000,stroke-width:1px
```

*Figure 3: Token dealing, layout injection, and validation pipeline layering over `starter.html`.*

Sources: `README.md:123-127]`, `skills/taste-skill/SKILL.md:48-55`

---

# Page: Layout & Hero Dealing

# Layout & Hero Dealing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This page covers the technical architecture of `assets/layout/`, which houses the eleven tested hero layouts, the dealing logic (`deal.mjs`), headline stress-testing scripts (`check.mjs` / `layout-check.js`), runtime styling and behavior (`layout.css` / `layout.js`), and the foundational layout specification (`references/layout-v4.md`).

---

## Purpose and Scope

The layout sub-system ensures that every company website built with the agent skill starts from a rigorous, mathematically sound spatial structure rather than ad-hoc positioning. Every build enforces that the hero fills the first screen alone, body sections occupy exact screen heights at `1440x900`, and left/right content edges match perfectly across the page [CHANGELOG.md:13-14]().

Sources: `[CHANGELOG.md:13-14]()`, `[README.md:125-127]()`

---

## The Eleven Tested Hero Layouts & `heroes.json`

The system defines eleven distinct, tested hero configurations stored within `heroes.json` and individual `hero-*.html` templates. These layouts cater to different business kinds and storytelling angles while maintaining strict grid discipline.

The eleven supported layouts are:
1. `split` — Two-column arrangement dividing headline typography and primary product visuals.
2. `centred` — Symmetrical focus featuring stacked headline, subcopy, and centered asset.
3. `product` — Hardware or software product render dominating the canvas.
4. `photo` — Immersive full-bleed photographic backdrop with overlaid typography.
5. `place` — Architectural or location-focused framing for physical spaces and venues.
6. `collage` — Asymmetrical multi-image or multi-fragment composition.
7. `editorial` — Magazine-style typesetting with heavy typographic contrast and restrained whitespace.
8. `word` — Typography-first hero driven by bold headline statements and minimal imagery.
9. `film` — Cinematic video frame or poster slot with integrated play indicators.
10. `statement` — Bold declarative lead designed for high-impact enterprise positioning.
11. `triptych` — Three-panel parallel feature presentation.

```mermaid
graph TD
    A["MainDealEngine"] --> B["heroes.json"]
    B --> C1["hero-split.html"]
    B --> C2["hero-centred.html"]
    B --> C3["hero-product.html"]
    B --> C4["hero-photo.html"]
    B --> C5["hero-place.html"]
    B --> C6["hero-collage.html"]
    B --> C7["hero-editorial.html"]
    B --> C8["hero-word.html"]
    B --> C9["hero-film.html"]
    B --> C10["hero-statement.html"]
    B --> C11["hero-triptych.html"]
```
Sources: `[CHANGELOG.md:13-14](), [README.md:125-127]()`

---

## Layout Selection and Dealing (`deal.mjs`)

When a build initializes, `assets/layout/deal.mjs` selects and instantiates the appropriate hero layout based on the declared business kind (`software`, `gaming`, `tech`, `product`, `service`, or `place`) and page configuration parameters.

```mermaid
sequenceDiagram
    participant Agent as "AgentSkill"
    participant Script as "start.mjs"
    participant Dealer as "deal.mjs"
    participant Config as "heroes.json"

    Agent->>Script: "node scripts/start.mjs deal --page kind"
    Script->>Dealer: "Invoke layout dealer"
    Dealer->>Config: "Read heroes.json metadata"
    Config--s Dealer: "Return candidate list for kind"
    Dealer->>Dealer: "Select and inject hero-*.html"
    Dealer--s Script: "Emit structured markup"
```
Sources: `[CHANGELOG.md:13-14](), [README.md:125-127]()`

---

## Headline Stress-Testing & Verification (`check.mjs` & `layout-check.js`)

To prevent layout breaking under extreme text loads, `assets/layout/check.mjs` and `layout-check.js` execute automated stress tests against rendered DOM nodes.

Key audit metrics include:
- Maximum headline length overflow detection.
- Line-wrap calculation across viewports (`1440`, `1024`, `768`, `390`).
- Equal edge verification ensuring no content overflows the container bounds.
- Vertical rhythm checks confirming section height constraints.

Sources: `[CHANGELOG.md:18-19]()`, `[README.md:61-62]()`

---

## Layout Styling, Behaviour & Specifications (`layout.css`, `layout.js`, `references/layout-v4.md`)

The structural behavior and aesthetic baseline of layouts are governed by:
- `layout.css`: Enforces CSS Grid templates, flexbox alignment rules, equal edge padding, and screen-height bounding.
- `layout.js`: Manages viewport observer hooks, dynamic scaling adjustments, and responsive reflow handlers.
- `references/layout-v4.md`: Serves as the canonical design specification document outlining architectural rules for v4 layout compliance.

Sources: `[CHANGELOG.md:13-14](), [README.md:125-127]()`

---

# Page: Section Library & Page Rhythm

# Section Library & Page Rhythm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



## Purpose and Scope
This page details the section compositions, per-kind section orders, variety rules, and rhythm enforcement mechanisms defined in `references/sections.md` and `sections-library.md`. The section library ensures that every built page follows a predictable, high-impact cadence (one section per screen, equal edges, no structure repeated twice) while adapting dynamically to business kinds (`software`, `gaming`, `tech`, `product`, `service`, `place`).

Sources: `[skills/taste-skill/SKILL.md:48-103]`, `[CHANGELOG.md:13-25]()`

---

## Catalogue of Section Compositions
The section library catalogs standard architectural blocks that can be dealt per page kind. Each section composition is designed to occupy exactly one or two full screens at `1440x900` resolution, ensuring no neighbour section or heading peeks into the active viewport tile.

```
+-------------------------------------------------------+
|                   Section Composition                 |
|                                                       |
|  +-------------------+  +--------------------------+  |
|  |  Hero Section     |  |  Body Sections           |  |
|  |  (1 Screen Tall)  |->|  (1-2 Screens Tall)      |  |
|  +-------------------+  +--------------------------+  |
|                                |                      |
|                                v                      |
|                         +--------------------------+  |
|                         |  footer.closing          |  |
|                         +--------------------------+  |
+-------------------------------------------------------+
```
> Diagram 1: Section Layout Hierarchy from Hero to Footer Closing
> Sources: `[skills/taste-skill/SKILL.md:29-31]`, `[CHANGELOG.md:13-13]()`

---

## Per-Kind Section Orders
Section ordering is strictly governed by the business kind declared on `<html data-type>` and meta tags (`site-kind`, `page-type`, `page-kind`). 

| Business Kind | Lead Visual / Hero | Intermediate Sections | Closing / Footer |
|---|---|---|---|
| **Place** (Cafe, Hotel, Shop) | Landscape photograph or place hero | Visit block, offer, place details, booking/orders | `footer.closing` with district address |
| **Product & Service** | Product render or hero photo | Features, work examples, real icons, tool stack | `footer.closing` |
| **Tech / Software / Gaming** | App-frame UI, live code/diff, key art | Lit feature cards, pulsing diagrams, app window | `footer.closing` with version/status |

Sources: `[skills/taste-skill/SKILL.md:48-67]`, `[CHANGELOG.md:14-22]()`

---

## Variety Rules & Structural Non-Repetition
To prevent templated or repetitive "AI-slop" layouts, the skill enforces strict variety rules across consecutive sections:
- **No structure twice:** Consecutive sections must never reuse the same visual-to-text layout or composition structure.
- **Object repetition limits:** A primary product or hero object is shown whole in the hero and at most two other sections (`[CHANGELOG.md:19-20]()`). Other sections must feature alternate view angles (e.g., side, three-quarter, exploded view, or detail close-ups).
- **Ground variation:** Sections alternate backgrounds using contrast-verified CSS grounds (`assets/backgrounds/`).

```
+-------------------------------------------------------------+
|               Natural Language Space                        |
|   "Plan section orders and variety per business kind"       |
+------------------------------+------------------------------+
                               |
                               v
+------------------------------+------------------------------+
|               Code Entity Space                             |
|   - html[data-type] & meta tags                             |
|   - references/sections.md & sections-library.md            |
|   - scripts/consistency.mjs (Rhythm & Structure Audits)     |
+-------------------------------------------------------------+
```
> Diagram 2: Natural Language Space to Code Entity Space for Page Rhythm
> Sources: `[skills/taste-skill/SKILL.md:48-55]`, `[CHANGELOG.md:18-20]()`

---

## One-Section-Per-Screen Rhythm Checks
The rhythm engine guarantees that viewports conform to vertical spatial budgets:
1. **Viewport Height Constraints:** Every body section and `footer.closing` targets exactly one or two full screens at `1440x900`.
2. **Automated Auditing:** `scripts/consistency.mjs` executes headless browser checks across viewports `1440`, `1024`, `768`, and `390` to detect rhythm violations, empty grounds, and overlapping section boundaries.

```
+-------------------------------------------------------------+
|                  Natural Language Space                     |
|   "Enforce one section per screen and equal edges"          |
+------------------------------+------------------------------+
                               |
                               v
+------------------------------+------------------------------+
|               Code Entity Space                             |
|   - assets/starter.html & system.css                        |
|   - scripts/consistency.mjs (Viewport Audits 1440/1024/390) |
|   - assets/layout/check.mjs                                 |
+-------------------------------------------------------------+
```
> Diagram 3: Rhythm Enforcement Mapping to Automated Verification Scripts
> Sources: `[skills/taste-skill/SKILL.md:29-32]`, `[CHANGELOG.md:13-18]()`

---

Sources:
- `[skills/taste-skill/SKILL.md:23-103]()`
- `[CHANGELOG.md:7-27]()`

---

# Page: Asset Libraries

# Asset Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)
- [skills/taste-skill/assets/backgrounds/index.json](skills/taste-skill/assets/backgrounds/index.json)
- [skills/taste-skill/assets/components/base.css](skills/taste-skill/assets/components/base.css)

</details>



The `skills/taste-skill/assets/` directory houses approximately 1,600 files [skills/taste-skill/SKILL.md:20-21]() that provide the visual building blocks for the anti-slop frontend Agent Skill. These assets encompass modular components, interactive UI fragments, diagrammatic presets, background grounds, WebGL shader effects, scroll-driven scenes, creative micro-moments, product renders, print visuals, vetted photographs, and real icons. 

Together, these sub-libraries ensure that generated company websites maintain the visual standard of top-tier platforms like `figma.com` and `x.ai` [skills/taste-skill/SKILL.md:16-18] without resorting to generic AI aesthetics or template artifacts.

Sources: `skills/taste-skill/SKILL.md:16-21`

---

```mermaid
graph TD
  UserRequest[""NaturalLanguageBrief"" --> DealLayer
  subgraph CodeEntitySpace ["Code Entity Space"]
    DealLayer[""scripts/start.mjs""] --> CompLib[""assets/components/""]
    DealLayer --> UILib[""assets/ui/ & assets/diagrams/""]
    DealLayer --> BgLib[""assets/backgrounds/""]
    DealLayer --> FxLib[""assets/effects/""]
    DealLayer --> SceneLib[""assets/scenes/""]
    DealLayer --> MomentLib[""assets/moments/""]
    DealLayer --> ObjectLib[""assets/objects/""]
    DealLayer --> MediaLib[""assets/photos/ & assets/icons/""]
  end
  CompLib --> Auditor[""scripts/consistency.mjs""]
  UILib --> Auditor
  BgLib --> Auditor
  FxLib --> Auditor
  SceneLib --> Auditor
  MomentLib --> Auditor
  ObjectLib --> Auditor
  MediaLib --> Auditor
```
*Figure 4.1: Natural language briefs map through dealer scripts into code-backed asset directories, which are then audited by the consistency checker.*

Sources: `skills/taste-skill/SKILL.md:48-71`, `skills/taste-skill/assets/backgrounds/index.json:1-38`

---

## 4.1 fx-* Component Library

The `assets/components/` directory contains modular UI elements prefixed with `cx-` (such as avatar, band, bars, button, chart, dither-object, feature-card, globe, headline, icon-tiles, logos, map, photo, pricing, progress, prompt, search, spotlight, stat, and tabs) [skills/taste-skill/assets/components/base.css:1-23](). Each component is defined by isolated markup (`component.html`), styling (`component.css`), logic (`component.js`), and metadata (`meta.json`). 

These components inherit global design tokens from system stylesheets and are unified via base styles [skills/taste-skill/assets/components/base.css:1-23]() and shared runtime logic (`shared.js`). Developers and agents can browse and test these elements interactively using `index.html` and the lab gallery (`_lab.html`). For complete implementation details, see [fx-* Component Library](#4.1).

Sources: `skills/taste-skill/assets/components/base.css:1-23`

---

## 4.2 Real UI Fragments & Diagrams

To demonstrate software applications, developer tools, and technical concepts convincingly, `assets/ui/` provides high-fidelity interface fragments (including chat interfaces, code diff reviews, pipeline boards, terminal runs, calendars, file trees, search panels, stats, and application windows) staged inside lit feature cards via `cards.css` and `ui.js`. 

Complementing the UI fragments, `assets/diagrams/` (`diagram.css`, `diagram.js`, `mount.js`, `presets.json`) provides hub-and-branch node-and-line visuals with animated pulses to represent workflows and architectures. For guidelines and specs, consult references `cards.md` and `diagrams.md`, or see [Real UI Fragments & Diagrams](#4.2).

Sources: `skills/taste-skill/assets/components/base.css:1-47`

---

## 4.3 Backgrounds & Grounds

The `assets/backgrounds/` directory manages section and page grounds via `backgrounds.css`, `backgrounds.js`, `index.json` [skills/taste-skill/assets/backgrounds/index.json:1-38](), and `pick.mjs`. These grounds ensure that pages never ship with an empty background, adhering to the core rule that every visual must render correctly across viewports [skills/taste-skill/SKILL.md:29-30]. 

The system provides soft color washes, hard bands, grid textures, and photo scrims while maintaining strict contrast ratios (7:1 for ink, 4.5:1 for muted text) as verified by `check.mjs` and `check.html`. For deep-dive rules on ground assignment and lighting, see [Backgrounds & Grounds](#4.3).

Sources: `skills/taste-skill/assets/backgrounds/index.json:1-38`

---

## 4.4 Shader Effects Library

`assets/effects/` hosts approximately 25 WebGL and CSS visual shaders—including ascii-shade, aurora-curtains, bayer-dither, caustics, contour-lines, god-rays, halftone-screen, prism-dispersion, and silk-folds. Managed via `fx.js`, `pick.js`, and `index.json`, these effects are strictly gated by business kind: shader effects are reserved exclusively for technical, AI, developer, fintech, and gaming pages, while physical or local service pages rely purely on photography [skills/taste-skill/SKILL.md:43-44]. 

Furthermore, performance is guarded by a strict four-context WebGL cap and static fallbacks for reduced-motion users. For integration rules, see [Shader Effects Library](#4.4).

Sources: `skills/taste-skill/SKILL.md:43-44`, `skills/taste-skill/assets/backgrounds/index.json:1-3`

---

## 4.5 Scroll Scenes Engine

The scroll scenes engine in `assets/scenes/` (`scenes.js`, `scenes.css`, `lib.js`, `print.js`) drives immersive narrative sequences such as `descend-through-weather`, `fly-into-the-shape`, `powers-of-ten-pullback`, and `letter-physics`. Built around a pinned GSAP ScrollTrigger stage with optional Lenis smooth scrolling, these scenes are cataloged in `index.json` and adhere to strict hold-state photography rules across desktop, mobile, and reduced-motion environments. For architectural details, see [Scroll Scenes Engine](#4.5).

Sources: `skills/taste-skill/SKILL.md:42-44`

---

## 4.6 Creative Moments

`assets/moments/` provides micro-interaction modules (`moments.js`, `lib.js`) including `headline-arrives`, `counter-rolls`, `cursor-spotlight`, `liquid-type`, `marquee-row`, `pinned-chapters`, and `word-rotate`. 

Registered in `index.json` and previewed via `gallery.html`, these moments are automatically dealt by `scripts/moments.mjs` based on the active page type and business kind, injecting dynamic polish without compromising legibility. For usage limits and patterns, see [Creative Moments](#4.6).

Sources: `skills/taste-skill/SKILL.md:42-44`

---

## 4.7 Objects, Product Renders & Print Visuals

When a physical product lacks real photographs, `assets/objects/` supplies studio stills, product-render and product-turntable visuals, dither/halftone/engraving photo treatments, exploded-layers, and split-reveals. 

It also includes `_print-core` fallback print visuals (`print-cup`, `print-lamp`, `print-wheel`, `print-globe`, `print-cards`) to guarantee high-end presentation for hardware and manufactured goods [skills/taste-skill/SKILL.md:89-90]. For specifications on object staging, see [Objects, Product Renders & Print Visuals](#4.7).

Sources: `skills/taste-skill/SKILL.md:89-90`

---

## 4.8 Photos & Icons

`assets/photos/` and `assets/icons/` manage the repository's media assets, backed by reference guides (`photos.md`, `icons.md`). Vetted Unsplash and Wikimedia photographs are subject to strict image weight budgets and aggregated footer credit lines [skills/taste-skill/SKILL.md:27-28]. 

Interface elements leverage localized SVGs resolving real brand marks, file types, and Lucide icons rather than generic drawn placeholders [skills/taste-skill/SKILL.md:39-40]. For sourcing scripts and guidelines, see [Photos & Icons](#4.8).

Sources: `skills/taste-skill/SKILL.md:27-28`, `skills/taste-skill/SKILL.md:39-40`

---

# Page: fx-* Component Library

# fx-* Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/taste-skill/assets/components/_lab.html](skills/taste-skill/assets/components/_lab.html)
- [skills/taste-skill/assets/components/base.css](skills/taste-skill/assets/components/base.css)
- [skills/taste-skill/assets/components/fx-chart/component.css](skills/taste-skill/assets/components/fx-chart/component.css)
- [skills/taste-skill/assets/components/fx-chart/component.js](skills/taste-skill/assets/components/fx-chart/component.js)
- [skills/taste-skill/assets/components/fx-feature-card/component.html](skills/taste-skill/assets/components/fx-feature-card/component.html)
- [skills/taste-skill/assets/components/fx-feature-card/component.js](skills/taste-skill/assets/components/fx-feature-card/component.js)
- [skills/taste-skill/assets/components/fx-feature-card/meta.json](skills/taste-skill/assets/components/fx-feature-card/meta.json)
- [skills/taste-skill/assets/components/fx-map/bake.mjs](skills/taste-skill/assets/components/fx-map/bake.mjs)
- [skills/taste-skill/assets/components/fx-map/component.html](skills/taste-skill/assets/components/fx-map/component.html)
- [skills/taste-skill/assets/components/fx-map/sample-map.json](skills/taste-skill/assets/components/fx-map/sample-map.json)

</details>



The `fx-*` component library located under `skills/taste-skill/assets/components/` [skills/taste-skill/assets/components/_lab.html:1-32]() provides the reusable structural and interactive UI building blocks for the taste-skill anti-slop frontend agent. Every component consists of a standardized directory containing four mandatory assets: `component.html`, `component.css`, `component.js`, and `meta.json` [skills/taste-skill/assets/components/_lab.html:54](). The library also includes the global styling base `base.css` [skills/taste-skill/assets/components/base.css:1-5](), the gallery harness `_lab.html` [skills/taste-skill/assets/components/_lab.html:1-96](), and shared JavaScript utilities (`shared.js`).

---

## 1. Component Architecture & System Integration

Every component in the `fx-*` library is encapsulated under the `.cx` CSS namespace [skills/taste-skill/assets/components/base.css:6-23](). Components inherit design tokens from the parent page ecosystem defined in `system.css`, including CSS variables for background (`--bg`), surface (`--surface`), text ink (`--ink`), muted text (`--muted`), accent colors (`--accent`, `--accent-ink`), actions (`--action`), and structural lines (`--line`) [skills/taste-skill/assets/components/base.css:2-5]().

The base stylesheet `base.css` defines the structural primitive classes utilized across all components:
* `.cx-card`: Surface styling featuring an inset highlight border to prevent flat rendering [skills/taste-skill/assets/components/base.css:27-33]().
* `.cx-eyebrow`, `.cx-title`, `.cx-text`: Standardized typography tiers [skills/taste-skill/assets/components/base.css:34-39]().
* `.cx-glyph`: Monochromatic icon mask rendered via CSS variables (`--src`) [skills/taste-skill/assets/components/base.css:48-53]().
* `.cx-fill`: Blend-mode overlays (`.cx-fill--screen`, `.cx-fill--multiply`) used in conjunction with `.cx-knock` for knockout typography and shader masking [skills/taste-skill/assets/components/base.css:57-97]().
* `.cx-ring` and `.cx-glow`: Computed borders and blurred lighting layers [skills/taste-skill/assets/components/base.css:105-117]().
* `.cx-pause`: Standardized interactive pause button for looping visuals [skills/taste-skill/assets/components/base.css:121-132]().

```mermaid
graph TD
    subgraph "System Initialization"
        A["system.css"] --> B["base.css"]
        B --> C["fx-* Component HTML"]
    end
    subgraph "Component Module Structure"
        C --> D["component.html"]
        C --> E["component.css"]
        C --> F["component.js: init(root)"]
        C --> G["meta.json"]
    end
    F --> H["Return cleanup bag()"]

    Sources: skills/taste-skill/assets/components/base.css:1-5, skills/taste-skill/assets/components/_lab.html:53-82
```

---

## 2. The Component Lab & Interactive Gallery (`_lab.html`)

The interactive harness `_lab.html` serves as a live inspection environment for testing individual components across palettes and effect variations [skills/taste-skill/assets/components/_lab.html:1-21](). 

### Parameter Handling
`_lab.html` parses URL search parameters to configure the runtime stage:
* `c`: The component directory name (e.g., `fx-chart`, `fx-feature-card`, `fx-map`) [skills/taste-skill/assets/components/_lab.html:41]()
* `fx`: The shader effect or object rendering parameter [skills/taste-skill/assets/components/_lab.html:58-59]()
* `palette`: The active color scheme key (`blue-black-cornflower`, `graphite-safety-orange`, `white-link-blue`, `moss-sand`, `cobalt-field`) [skills/taste-skill/assets/components/_lab.html:33-42]()
* `w`: Optional maximum width constraint on the stage element [skills/taste-skill/assets/components/_lab.html:51]()

```mermaid
graph TD
    subgraph "Natural_Language_Space: URL Parameters"
        URL["window.location.search"] -->|"?c=fx-chart&fx=ruled-grounds&palette=..."| LAB["_lab.html"]
    end
    subgraph "Code_Entity_Space: Runtime Resolution"
        LAB --> PARAMS["URLSearchParams parsing"]
        PARAMS -->|Lookup| PARTS["PARTS Array"]
        PARAMS -->|Lookup| PALETTES["PALETTES Object"]
        PARTS --> FETCH["fetch(base + 'component.html')"]
        FETCH --> IMPORT["import(base + 'component.js')"]
        IMPORT --> INIT["mod.default(root)"]
    end

    Sources: skills/taste-skill/assets/components/_lab.html:30-94
```

---

## 3. Selected Component Implementations

### `fx-chart`: Area Charts & Data Inspection
The `fx-chart` component renders an interactive area chart with an accent gradient or a still dot ruling (`ruled-grounds`) [skills/taste-skill/assets/components/fx-chart/component.css:1-20](), accompanied by a custom SVG line and mouse/keyboard inspection handlers [skills/taste-skill/assets/components/fx-chart/component.js:1-95]().

* **Data Flow & Rendering**: `init(root)` computes cubic monotone path strings across a normalized `0..1000` coordinate space [skills/taste-skill/assets/components/fx-chart/component.js:33-41](). An SVG mask dynamically clips the gradient area fill to match the curve [skills/taste-skill/assets/components/fx-chart/component.js:42-49]().
* **Accessibility & Interaction**: The plot element supports pointer movement and arrow key navigation (`ArrowRight`, `ArrowLeft`, `Home`, `End`), updating screen-reader text and positioning coordinate tooltips (`.cx-chart__tip`) [skills/taste-skill/assets/components/fx-chart/component.js:68-92]().

```mermaid
graph TD
    subgraph "fx-chart Runtime Execution"
        INIT_CHART["init(root)"] --> PARSE_DATA["DATA array mapping"]
        PARSE_DATA --> GENERATE_PATH["Cubic SVG path d string calculation"]
        GENERATE_PATH --> APPLY_MASK["Dynamic maskImage & webkitMaskImage assignment"]
        APPLY_MASK --> ATTACH_LISTENERS["Pointer & Keyboard Event Listeners"]
        ATTACH_LISTENERS -->|PointerMove / ArrowKeys| SHOW_TIP["Position .cx-chart__cursor & .cx-chart__tip"]
    end

    Sources: skills/taste-skill/assets/components/fx-chart/component.js:12-95
```

### `fx-feature-card`: Inset Panels & Pointer Demos
The `fx-feature-card` component manages a 2x2 grid of feature cards featuring inset panels with specialized grounds and UI illustrations [skills/taste-skill/assets/components/fx-feature-card/component.html:1-32](), [skills/taste-skill/assets/components/fx-feature-card/meta.json:1-11]().

* **Ground Generation**: Inset panels specify grounds via `data-cx-effect` (`painterly-landscape`, `grain-gradient`, `ruled-grounds`) and scene lighting via `data-cx-scene` (`day`, `dusk`, `meadow`) [skills/taste-skill/assets/components/fx-feature-card/component.html:13](), [skills/taste-skill/assets/components/fx-feature-card/component.js:11-15](). These grounds render once as a still picture via WebGL and are subsequently freed to conserve resources [skills/taste-skill/assets/components/fx-feature-card/component.js:1-7]().
* **Pointer Animation Loops**: Panels marked with `data-cx-loop` execute short pointer glide and click animations when in view, complete with a corner pause button (`.cx-pause`) [skills/taste-skill/assets/components/fx-feature-card/component.html:13](), [skills/taste-skill/assets/components/fx-feature-card/component.js:4-7](). Reduced-motion media queries suppress these animations entirely [skills/taste-skill/assets/components/fx-feature-card/component.js:7]().

```mermaid
graph TD
    subgraph "Feature Card Pipeline"
        FC_INIT["init(root)"] --> READ_ATTR["Read data-cx-effect, data-cx-scene, data-cx-seed"]
        READ_ATTR --> LIGHT_CALC["read(page) & SCENES resolution"]
        LIGHT_CALC --> STILL_GEN["Render WebGL ground once"]
        STILL_GEN --> FREE_GL["Free WebGL context"]
        READ_ATTR --> LOOP_CHECK{data-cx-loop present?}
        LOOP_CHECK -->|Yes & Not Reduced Motion| RUN_DEMO["Execute pointer glide/click demo loop"]
        LOOP_CHECK -->|No| RENDER_STILL["Display settled illustration"]
    end

    Sources: skills/taste-skill/assets/components/fx-feature-card/component.js:1-108, skills/taste-skill/assets/components/fx-feature-card/meta.json:1-24
```

### `fx-map`: Baked OpenStreetMap Visualizations
The `fx-map` component renders static, zero-runtime-network maps derived from OpenStreetMap data [skills/taste-skill/assets/components/fx-map/component.html:1-21](), [skills/taste-skill/assets/components/fx-map/bake.mjs:1-14]().

* **Baking Process**: The `bake.mjs` script queries an Overpass API endpoint at build time for highway, railway, water, and landuse geometries around given coordinates (`--lat`, `--lon`), simplifying polygons using Ramer-Douglas-Peucker and clipping them via Liang-Barsky algorithms [skills/taste-skill/assets/components/fx-map/bake.mjs:1-140]().
* **Client Rendering**: The component reads the pre-baked JSON payload (`data-cx-map`), rendering vector paths into an inline SVG element using the page's color tokens, while supplying interactive copy-address and external direction links [skills/taste-skill/assets/components/fx-map/component.html:1-20]().

---

## 4. Shared Infrastructure (`base.css` & `shared.js`)

The interaction between components, global styling variables, and shader rendering is coordinated through `base.css` and `shared.js`.

```mermaid
graph TD
    subgraph "Natural_Language_Space: UI Component Layer"
        UI_ELEM["fx-* Component Markup"] --> BASE_CSS["base.css: .cx namespace"]
    end
    subgraph "Code_Entity_Space: Shared Primitives"
        BASE_CSS --> CX_CARD[".cx-card: Surface & Hairline Highlight"]
        BASE_CSS --> CX_FILL[".cx-fill & .cx-knock: Blend Mode Masking"]
        BASE_CSS --> CX_PAUSE[".cx-pause: Loop Control Disc"]
        SHARED_JS["shared.js"] --> STILL_FN["still(): One-shot WebGL Frame Capture"]
        SHARED_JS --> PALETTE_FN["palette(): DOM Token Extraction"]
    end

    Sources: skills/taste-skill/assets/components/base.css:6-132, skills/taste-skill/assets/components/_lab.html:31
```

---

## Sources
- `skills/taste-skill/assets/components/_lab.html` (1-96)
- `skills/taste-skill/assets/components/base.css` (1-132)
- `skills/taste-skill/assets/components/fx-chart/component.css` (1-48)
- `skills/taste-skill/assets/components/fx-chart/component.js` (1-95)
- `skills/taste-skill/assets/components/fx-feature-card/component.html` (1-85)
- `skills/taste-skill/assets/components/fx-feature-card/component.js` (1-120)
- `skills/taste-skill/assets/components/fx-feature-card/meta.json` (1-24)
- `skills/taste-skill/assets/components/fx-map/bake.mjs` (1-140)
- `skills/taste-skill/assets/components/fx-map/component.html` (1-21)
- `skills/taste-skill/assets/components/fx-map/sample-map.json` (1-1)

---

# Page: Real UI Fragments & Diagrams

# Real UI Fragments & Diagrams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [skills/taste-skill/assets/components/fx-chart/component.html](skills/taste-skill/assets/components/fx-chart/component.html)
- [skills/taste-skill/assets/components/fx-feature-card/component.css](skills/taste-skill/assets/components/fx-feature-card/component.css)

</details>



## Purpose and Scope

This page documents the implementation and data flow for real UI fragments (`assets/ui/`) and node-and-line diagrams (`assets/diagrams/`) within the `taste-skill` codebase. These assets bridge abstract technical descriptions with concrete, interactive product representations—staging UI fragments inside lit feature cards (`[skills/taste-skill/assets/components/fx-feature-card/component.css:15-30]()`) and rendering hub-and-branch system topologies via script-driven DOM mounting (`assets/diagrams/mount.js`).

---

## 1. UI Fragments & Feature Card Staging (`assets/ui/`)

The `assets/ui/` library provides 19 modular product fragments (`chat`, `diff-review`, `pipeline-board`, `terminal-run`, `calendar`, `code`, `files`, `search`, `stat`, `window`, `apps`, etc.). Rather than floating abstractly, these fragments are anchored inside feature cards (`[skills/taste-skill/assets/components/fx-feature-card/component.css:33-43]`) using precise clipping and bleeding boundaries (`--cx-feat-h`, `cx-feat__win--bleed`, `cx-feat__win--narrow`).

```
+-------------------------------------------------------+
|                 fx-feature-card                       |
|  +-------------------------------------------------+  |
|  |                cx-feat__copy                    |  |
|  |            Title & Descriptive Text             |  |
|  +-------------------------------------------------+  |
|  |                 cx-feat__panel                  |  |
|  |   +-----------------------------------------+   |  |
|  |   |             cx-feat__win                |   |  |
|  |   |  [UI Fragment: Chat / Diff / Pipeline]  |   |  |
|  |   +-----------------------------------------+   |  |
|  +-------------------------------------------------+  |
+-------------------------------------------------------+
```

Components like `fx-chart` (`[skills/taste-skill/assets/components/fx-chart/component.html:1-25]`) integrate structured accessibility features, semantic tables (`<table class="cx-sr">`), and interactive cursor plotting (`<div class="cx-chart__cursor">`) to ensure UI fragments remain fully accessible and responsive.

Sources:
- `[skills/taste-skill/assets/components/fx-feature-card/component.css:1-43]()`
- `[skills/taste-skill/assets/components/fx-chart/component.html:1-25]()`

---

## 2. Node-and-Line Diagrams Engine (`assets/diagrams/`)

The `assets/diagrams/` subsystem generates hub-and-branch node-and-line visuals without heavy external graph libraries. It consists of:
- `presets.json`: Declarative JSON schemas defining nodes, edges, hub positions, and labels.
- `mount.js`: DOM binding script that reads presets and initializes container nodes.
- `diagram.js`: Layout engine calculating connector coordinates and SVG line rendering.
- `diagram.css`: Styling rules ensuring crisp anti-aliased lines and card node nodes.

```
+-------------------+      +-------------------+      +-------------------+
|   presets.json    | ---> |     mount.js      | ---> |    diagram.js     |
| (Hub & Node Spec) |      | (DOM Integration) |      | (SVG Line Engine) |
+-------------------+      +-------------------+      +-------------------+
                                                                |
                                                                v
                                                      +-------------------+
                                                      |   diagram.css     |
                                                      | (Visual Styling)  |
                                                      +-------------------+
```

Sources:
- `CHANGELOG.md:15-16`

---

## 3. Bridge Diagrams: Natural Language to Code Entity Space

### UI Fragment Staging Pipeline

The following diagram maps high-level feature descriptions to the concrete UI components and CSS staging rules implemented in the codebase.

```mermaid
graph TD
    A["NaturalLanguageSpec"] --> B["scripts/start.mjs"]
    B --> C["assets/ui/ (UI Fragments)"]
    C --> D["cx-feat__win (Window Frame)"]
    D --> E["skills/taste-skill/assets/components/fx-feature-card/component.css"]
    E --> F["Rendered Feature Card"]
```

Sources:
- `CHANGELOG.md:13-15`
- `[skills/taste-skill/assets/components/fx-feature-card/component.css:33-43]()`

---

### Diagram Preset Mounting Pipeline

The following diagram maps the logical preset definitions to their execution flow in the diagram mounting engine.

```mermaid
graph TD
    A["presetData: presets.json"] --> B["mount.js"]
    B --> C["diagram.js"]
    C --> D["diagram.css"]
    D --> E["InteractiveSVGDiagramNode"]
```

Sources:
- `CHANGELOG.md:15`

---

# Page: Backgrounds & Grounds

# Backgrounds & Grounds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/taste-skill/assets/backgrounds/backgrounds.css](skills/taste-skill/assets/backgrounds/backgrounds.css)
- [skills/taste-skill/assets/backgrounds/backgrounds.js](skills/taste-skill/assets/backgrounds/backgrounds.js)
- [skills/taste-skill/assets/backgrounds/check.html](skills/taste-skill/assets/backgrounds/check.html)
- [skills/taste-skill/assets/backgrounds/check.mjs](skills/taste-skill/assets/backgrounds/check.mjs)
- [skills/taste-skill/assets/backgrounds/demo.html](skills/taste-skill/assets/backgrounds/demo.html)
- [skills/taste-skill/assets/backgrounds/index.json](skills/taste-skill/assets/backgrounds/index.json)
- [skills/taste-skill/assets/backgrounds/pick.mjs](skills/taste-skill/assets/backgrounds/pick.mjs)

</details>



## Purpose and Scope

Section 4.3 covers the asset library located at `skills/taste-skill/assets/backgrounds/`, which provides section and page grounds (visual backdrops) drawn purely via CSS and lightweight JavaScript. Ground architecture enforces the core design doctrine: **never ship an empty ground** (as specified in `references/backgrounds.md`). 

The subsystem consists of stylesheet rules (`backgrounds.css`), runtime layout and contrast calculation (`backgrounds.js`), ground configuration metadata (`index.json`), a pseudorandom rhythmic dealer (`pick.mjs`), headless WCAG contrast verification (`check.mjs` and `check.html`), and a live inspection interface (`demo.html`).

Sources: `skills/taste-skill/assets/backgrounds/backgrounds.css:1-26](), [skills/taste-skill/assets/backgrounds/index.json:1-4]()`

---

## Ground Architecture & Token Pipeline

Grounds do not rely on WebGL or external image files (with the exception of photographic grounds). Instead, they use modern CSS features (`oklch()`, `oklab()`, CSS custom properties) to compute dynamic tints that maintain WCAG compliance against the underlying page palette (`--p-*`).

### CSS Token Framework (`backgrounds.css`)
`backgrounds.css` defines token derivations on `:root` and applies them per section. It calculates hue guards to prevent accent colors in the violet or lavender ranges (262–338 degrees) from producing muddy or clashing ground washes:
- `--g-hue-src`: Sources from `--p-accent` [skills/taste-skill/assets/backgrounds/backgrounds.css:32-32]().
- `--g-hue`: Clamps and shifts hues into azure or pink bands to avoid undesirable tints [skills/taste-skill/assets/backgrounds/backgrounds.css:36-38]().
- `--g-k`, `--g-kl`, `--g-kd`: Contrast headroom coefficients controlled by `backgrounds.js` [skills/taste-skill/assets/backgrounds/backgrounds.css:58-58]().

### Runtime Computation (`backgrounds.js`)
`backgrounds.js` executes immediately in the `<head>` to prevent flash-of-unrendered-content (FOUC) issues. It reads palette tokens, computes OKLab color values, and assigns data attributes and headroom properties to `<html>`:
- `detect(force)`: Parses `--p-bg`, `--p-ink`, and `--p-muted`, computes relative luminance via `Y()`, and sets `root.dataset.mode` (`light` or `dark`) [skills/taste-skill/assets/backgrounds/backgrounds.js:53-57]().
- Headroom calculation (`room()`): Measures how deeply a ground tint can be drawn while preserving 7:1 contrast for normal text and 4.5:1 for muted text [skills/taste-skill/assets/backgrounds/backgrounds.js:40-50]().
- Animation observers: Pauses `.bg-liquid` blob animations when scrolled out of view using an `IntersectionObserver` and injects accessibility pause controls (`.loop-pause`) [skills/taste-skill/assets/backgrounds/backgrounds.js:77-96]().

```mermaid
graph TD
    A["HTML Root Tag <html data-ground>"] --> B["backgrounds.css"]
    C["DOM Parsing"] --> D["backgrounds.js detect()"]
    D --> E["OKLab Color Extraction oklab()"]
    E --> F["Headroom Calculation room()"]
    F --> G["Set CSS Custom Properties --g-k, --g-kl"]
    G --> H["Apply Data Attributes data-mode, data-tint"]
    H --> I["DOM Render: Section Backgrounds"]
    
    subD["Code Entities"]
    D -.->|Calls| D_Func["detect()"]
    E -.->|Calls| E_Func["oklab()"]
    F -.->|Calls| F_Func["room()"]
    G -.->|Updates| G_Prop["root.style.setProperty()"]
```
*Sources: [skills/taste-skill/assets/backgrounds/backgrounds.css:28-76](), [skills/taste-skill/assets/backgrounds/backgrounds.js:22-75]()*

---

## Ground Registry & Classification (`index.json`)

`index.json` serves as the schema definition for all 16 supported section and page grounds. Grounds are categorized by kind, visual weight, and allowed business types.

### Categories and Weights
- **Soft Grounds** (`kind: soft`): Transparent washes that fade into the page at top and bottom (e.g., `mist`, `halo`) [skills/taste-skill/assets/backgrounds/index.json:10-10]().
- **Hard Grounds** (`kind: hard`): Distinct color bands with defined edges (e.g., `grain`, `dusk`, `band`) [skills/taste-skill/assets/backgrounds/index.json:11-11]().
- **Page Grounds** (`kind: page`): Applied globally to `<body>` or wrappers (e.g., `paper`) [skills/taste-skill/assets/backgrounds/index.json:12-12]().
- **Panel Grounds** (`kind: panel`): Rendered behind isolated visual containers (`bg-stage`) [skills/taste-skill/assets/backgrounds/index.json:13-13]().

| Ground ID | CSS Class | Kind | Weight | Mood / Characteristics |
| :--- | :--- | :--- | :--- | :--- |
| `mist` | `.bg-mist` | soft | 1 | Airy two-tone color wash [skills/taste-skill/assets/backgrounds/index.json:41-47]() |
| `halo` | `.bg-halo` | soft | 1 | Centered ambient light behind key headings [skills/taste-skill/assets/backgrounds/index.json:78-84]() |
| `grain` | `.bg-grain` | hard | 2 | Tactile tinted field with fine film grain [skills/taste-skill/assets/backgrounds/index.json:116-122]() |
| `paper` | `.bg-paper` | page | 1 | Subtle non-flat page-level background texture [skills/taste-skill/assets/backgrounds/index.json:153-159]() |
| `dusk` | `.bg-dusk` | hard | 1 | Gradient transition melting into page edges [skills/taste-skill/assets/backgrounds/index.json:188-193]() |
| `horizon` | `.bg-horizon` | hard | 2 | Dark thematic band for technical showcases [skills/taste-skill/assets/backgrounds/index.json:200-210]() |
| `photo` | `.bg-photo` | hard | 2 | Photographic backing with dynamic dark/light scrims [skills/taste-skill/assets/backgrounds/index.json:250-260]() |
| `liquid` | `.bg-liquid` | hard | 3 | Animated blob mesh for high-impact hero screens [skills/taste-skill/assets/backgrounds/index.json:300-310]() |

Sources: [skills/taste-skill/assets/backgrounds/index.json:1-350]()

---

## Algorithmic Ground Selection & Rhythm (`pick.mjs`)

`pick.mjs` deals grounds across a page's sections based on business-kind routing rules and rhythm constraints [skills/taste-skill/assets/backgrounds/pick.mjs:1-32]().

### Business-Kind Rules
- Software, tech, and gaming pages (`TECH_KINDS`) are eligible for ground dealing.
- Product, service, and place pages (`FLAT_TYPES`) remain flat; `pick.mjs` assigns `null` (plain) to every section to preserve business domain accuracy [skills/taste-skill/assets/backgrounds/pick.mjs:38-41]().

### Rhythm Constraints
Enforced via random attempts until conditions pass:
1. Maximum of 2 CSS grounds per page beyond flat tokens [skills/taste-skill/assets/backgrounds/pick.mjs:24-24]().
2. No two adjacent strong grounds (`weight >= 2` or `kind === 'hard'`) [skills/taste-skill/assets/backgrounds/pick.mjs:25-25]().
3. Mutual exclusion rules defined in `avoids` arrays within `index.json` [skills/taste-skill/assets/backgrounds/pick.mjs:23-24]().
4. Mandatory inclusion of at least one strong ground and one colored ground for pages with 5+ sections [skills/taste-skill/assets/backgrounds/pick.mjs:27-28]().

```mermaid
graph TD
    A["CLI Command node pick.mjs"] --> B["deal index, opts"]
    B --> C{"Check Business Kind TYPE"}
    C -->|Product/Service/Place| D["Return Flat Array null grounds"]
    C -->|Software/Tech/Gaming| E["Parse Sections & Roles roleOf"]
    E --> F["Filter Eligible Pool index.grounds"]
    F --> G["Initialize Seed random seed"]
    G --> H["Iterate Random Deal Attempts"]
    H --> I{"Validate Rhythm Rules"}
    I -->|Fails| H
    I -->|Passes| J["Emit Final Picks JSON Array"]

    subPick["Code Entities"]
    B -.->|Function| B_Func["deal()"]
    E -.->|Function| E_Func["roleOf()"]
    G -.->|Function| G_Func["random()"]
    I -.->|Checks| I_Checks["avoids & maxLoud limits"]
```
*Sources: [skills/taste-skill/assets/backgrounds/pick.mjs:38-110]()*

---

## Verification Engine & Compliance (`check.mjs` & `check.html`)

To ensure that dynamic CSS grounds never violate contrast guidelines, the test script `check.mjs` runs an automated visual and mathematical audit [skills/taste-skill/assets/backgrounds/check.mjs:1-13]().

### Audit Workflow
1. **Server Boot**: Spins up an HTTP server (`http.createServer`) on port `5967` to serve the skill locally [skills/taste-skill/assets/backgrounds/check.mjs:82-92]().
2. **Headless Chrome Spawn**: Launches Chrome with SwiftShader WebGL flags and `--headless=new` [skills/taste-skill/assets/backgrounds/check.mjs:79-80]().
3. **Palette Iteration**: Loops through all registered color palettes in `library/palettes.json` [skills/taste-skill/assets/backgrounds/check.mjs:45-46]().
4. **Rendering & Measurement**: Loads `check.html`, captures PNG screenshots of each ground element [skills/taste-skill/assets/backgrounds/check.html:20-42](), decodes pixels, and computes contrast ratios against text zone coordinates [skills/taste-skill/assets/backgrounds/check.mjs:49-74]().
5. **Threshold Validation**: Verifies that normal text meets or exceeds `7:1` (`MIN_INK`) and muted text meets or exceeds `4.5:1` (`MIN_MUTED`) [skills/taste-skill/assets/backgrounds/check.mjs:29-29](). Exits with code `1` upon failure [skills/taste-skill/assets/backgrounds/check.mjs:12-13]().

Sources: [skills/taste-skill/assets/backgrounds/check.mjs:1-178](), [skills/taste-skill/assets/backgrounds/check.html:1-45]()

---

## Interactive Demo Suite (`demo.html`)

`demo.html` provides a browser-based preview canvas for all 16 grounds [skills/taste-skill/assets/backgrounds/demo.html:1-64](). It includes:
- A floating toolbar (`.demo-bar`) allowing real-time palette switching and filter adjustments [skills/taste-skill/assets/backgrounds/demo.html:15-18]().
- Micro-UI preview blocks (`.mini`, `.sw`, `.week`, `.bubble`) utilizing the resolved ground tokens (`--card`, `--ink`, `--muted`, `--line`, `--action`) to verify component readability across different backdrops [skills/taste-skill/assets/backgrounds/demo.html:23-56]().

Sources: [skills/taste-skill/assets/backgrounds/demo.html:1-376]()

---

# Page: Shader Effects Library

# 4.4. Shader Effects Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [skills/taste-skill/assets/components/fx-dither-object/component.css](skills/taste-skill/assets/components/fx-dither-object/component.css)
- [skills/taste-skill/assets/components/fx-dither-object/component.js](skills/taste-skill/assets/components/fx-dither-object/component.js)

</details>



The `assets/effects/` directory houses a collection of approximately 25 WebGL and CSS shader effects. These effects, such as `ascii-shade`, `aurora-curtains`, `bayer-dither`, `caustics`, `contour-lines`, `god-rays`, `halftone-screen`, `prism-dispersion`, and `silk-folds`, are designed to add dynamic visual flair to web pages. The library includes `fx.js` for effect management, `pick.js` for selection logic, `index.json` for metadata, `gallery.html` for showcasing effects, and `lab.html` for individual effect testing.

A key aspect of this library is its controlled usage: effects are gated based on the page's business kind and are limited to a maximum of four live WebGL contexts to ensure performance. This gating strategy is detailed in `references/effects-usage.md`, `references/effects-creative.md`, and `references/effects-objects.md`. Effects are primarily reserved for `software`, `tech`, and `gaming` pages, with static fallbacks provided for mobile devices and users with reduced motion preferences [CHANGELOG.md:14-14]().

## Effect Structure and Implementation

Each effect within `assets/effects/` typically consists of a directory containing its specific shader code (often GLSL), CSS for styling, and JavaScript for initialization and interaction. The `fx.js` module provides a common interface for managing these effects.

For example, the `fx-dither-object` component, which uses shaders to render 3D objects with an ordered dither effect, demonstrates the integration of shader-based visuals. This component is designed to display product renders when no photographs are available [skills/taste-skill/assets/components/fx-dither-object/component.js:1-3]().

### `fx-dither-object` Example

The `fx-dither-object` component renders a 3D object using an 8x8 ordered dither pattern, utilizing the page's color palette. It includes interactive elements such as slow swaying when idle and pointer-following movement with light source changes on hover [skills/taste-skill/assets/components/fx-dither-object/component.js:4-8](). Performance is optimized by rendering the shader once per dither cell rather than per screen pixel, resulting in a low-resolution canvas scaled up with pixelated sampling [skills/taste-skill/assets/components/fx-dither-object/component.js:9-15]().

The core shader logic is defined in GLSL within `COMMON` and `OBJECTS` constants [skills/taste-skill/assets/components/fx-dither-object/component.js:20-37](). The `OBJECTS` constant holds definitions for various 3D models like `headphones` and `chair`, each with its camera settings, bounding box, and GLSL code for `setup()`, `map()`, and `extra()` functions [skills/taste-skill/assets/components/fx-dither-object/component.js:44-105]().

-   `setup()`: Initializes moving parts of the object based on pointer interaction (`g_hov`, `g_m`) and time (`g_t`) [skills/taste-skill/assets/components/fx-dither-object/component.js:116-116]().
-   `map(p)`: Defines the distance field of the object, returning a distance and material ID for a given point `p` [skills/taste-skill/assets/components/fx-dither-object/component.js:69-69]().
-   `extra(uv)`: Renders additional layers over the object, such as sound waves for headphones or spinning rotors for a drone [skills/taste-skill/assets/components/fx-dither-object/component.js:102-102]().

#### `fx-dither-object` Shader Data Flow

```mermaid
graph TD
    A[User Interaction: Pointer Position, Hover State] --> B{JavaScript: component.js}
    B -- "g_m (mouse UV), g_hov (hover strength)" --> C[GLSL Shader: setup()]
    C -- "Object-specific transformations" --> D[GLSL Shader: map(vec3 p)]
    D -- "Distance, Material ID" --> E[Ray Marching Loop]
    E -- "Hit Point, Normal, Material" --> F[Lighting Calculation]
    F -- "Dithered Pixel Color" --> G[WebGL Canvas]
    G --> H[CSS: Scaled and Pixelated Display]
    B -- "g_t (time)" --> C
    B -- "Reduced Motion State" --> I[Still Image Fallback]
    I --> H
    F -- "Object-specific effects" --> J[GLSL Shader: extra(vec2 uv)]
    J -- "Overlay effect strength" --> G
```
Sources: [skills/taste-skill/assets/components/fx-dither-object/component.js:4-15](), [skills/taste-skill/assets/components/fx-dither-object/component.js:20-37](), [skills/taste-skill/assets/components/fx-dither-object/component.js:44-105]()

## Effect Management and Gating

The `scripts/effects.mjs` script is responsible for dealing and gating shader grounds. It ensures that effects are applied according to the page's business kind and adheres to the WebGL context cap [CHANGELOG.md:14-14]().

### Effect Dealing and Gating Process

```mermaid
graph TD
    A[Page Request] --> B{scripts/effects.mjs: dealEffect()}
    B -- "Read Page Kind (e.g., 'software', 'gaming', 'product')" --> C{references/effects-usage.md}
    C -- "Effect Usage Rules" --> B
    B{scripts/effects.mjs: dealEffect()} -- "Check WebGL Context Count" --> D{Global WebGL Context Cap (4)}
    D -- "Contexts Available?" --> B
    B -- "Select Effect from assets/effects/index.json" --> E[Selected Effect (e.g., 'aurora-curtains')]
    E -- "Inject Effect HTML/CSS/JS" --> F[Rendered Page]
    B -- "If not 'software', 'tech', 'gaming' OR WebGL cap exceeded OR reduced motion" --> G[Static Fallback]
    G --> F
    F -- "User Interaction" --> H[assets/effects/fx.js: Effect Lifecycle Management]
```
Sources: [CHANGELOG.md:14-14]()

### Key Files and Their Roles

*   **`assets/effects/`**: The root directory for all shader effects. Each subdirectory represents a single effect.
*   **`assets/effects/fx.js`**: Provides a common API for initializing, updating, and cleaning up shader effects. It handles pausing effects when off-screen or in inactive tabs [skills/taste-skill/assets/components/fx-dither-object/component.js:14-14]().
*   **`assets/effects/pick.js`**: Contains logic for selecting an appropriate effect based on various criteria, likely used by `scripts/effects.mjs`.
*   **`assets/effects/index.json`**: A manifest file listing all available effects and their metadata, such as compatibility, performance characteristics, and suitable page kinds.
*   **`assets/effects/gallery.html`**: A demonstration page showcasing all available shader effects, allowing developers to preview them.
*   **`assets/effects/lab.html`**: A testing ground for individual effects, providing controls to tweak parameters and observe behavior.
*   **`references/effects-usage.md`**: Documents the rules for when and where shader effects can be used, including the business kind gating.
*   **`references/effects-creative.md`**: Provides guidelines for the creative application of effects, ensuring they align with the overall design taste.
*   **`references/effects-objects.md`**: Details how effects interact with 3D objects and product renders, especially in contexts like `fx-dither-object`.

Sources: [CHANGELOG.md:14-14](), [skills/taste-skill/assets/components/fx-dither-object/component.js:14-14]()

---

# Page: Scroll Scenes Engine

# Scroll Scenes Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



This page details the implementation of the scroll scenes engine (`assets/scenes/`), a core component for creating rich, scroll-driven animations and pinned stages in the `taste-skill` codebase. It covers the underlying architecture, key files (`scenes.js`, `scenes.css`, `lib.js`, `print.js`, `index.json`), named scenes (`descend-through-weather`, `fly-into-the-shape`, `powers-of-ten-pullback`, `letter-physics`), the pinned GSAP ScrollTrigger stage with optional Lenis smoothing, and hold-state photography across desktop, phone, and reduced-motion environments via `references/scenes.md` and `scripts/scenes.mjs`.

## Purpose and Scope

The Scroll Scenes Engine transforms a standard columnar web page into an interactive, full-screen experience where visual elements animate synchronously with scroll progress. The system relies on a sticky stage that holds its position in the viewport while scrolling drives a GSAP timeline from 0% to 100% completion. This guarantees that the scrollbar always reflects the true scroll position, maintaining expected user navigation and accessibility.

Sources: [skills/taste-skill/references/scenes.md:26-33](), [skills/taste-skill/CHANGELOG.md:14]()

## Architecture and Data Flow

The scroll scenes engine is organized around several modular assets within `assets/scenes/` and validation scripts:

*   **`references/scenes.md`**: Authoritative guide outlining design rules, content requirements, and scene styling principles.
*   **`assets/scenes/scenes.css` (or `stage.css`)**: Provides foundational CSS for sticky positioning, layout containment, and scroll-progress variable binding (`--p`).
*   **`assets/scenes/scenes.js` / `lib.js`**: Core JavaScript libraries orchestrating scene initialization, GSAP ScrollTrigger setup, and optional Lenis smoothing.
*   **`assets/scenes/print.js`**: Manages static print fallbacks and non-interactive layout renderings.
*   **`assets/scenes/index.json`**: Registry mapping named scenes to their respective assets and configuration manifests.
*   **`assets/scenes/<id>.css` / `<id>.js`**: Scene-specific definitions (e.g., `descend-through-weather`, `fly-into-the-shape`, `powers-of-ten-pullback`, `letter-physics`).
*   **`scripts/scenes.mjs`**: CLI automation tool for photographing scene progress across viewports and validating runtime states.

### Scroll Scenes Architecture Diagram

```mermaid
graph TD
    A["HTMLPage"] --> B["HTMLSectionScene"];
    B --> C["assets/scenes/scenes.css"];
    B --> D["assets/scenes/scenes.js"];
    B --> E["assets/scenes/lib.js"];
    B --> F["assets/scenes/index.json"];
    
    D -- "Initializes scenes & ScrollTrigger" --> G["GSAPScrollTrigger"];
    D -- "Optional smooth scrolling" --> H["LenisSmoothScroll"];
    E -- "Provides timeline helpers & split utilities" --> G;
    F -- "Registry of named scenes" --> D;
    
    G -- "Controls timeline via scroll progress" --> B;
    H -- "Smooths scroll input" --> G;
    
    I["scripts/scenes.mjs"] -- "Automated CDP testing" --> B;
    I -- "Generates contact sheets" --> J["DotTasteSkillScenes"];

    subgraph "Runtime Environment"
        G
        H
    end

    subgraph "Validation & Testing"
        I
        J
    end
```

Sources: [skills/taste-skill/references/scenes.md:46-66](), [skills/taste-skill/scripts/scenes.mjs:1-99]()

## Implementation Details

### HTML Structure and Data Attributes

Scroll scenes are declared in markup using semantic section tags equipped with structural attributes:

```html
<section class="scene" data-scene="descend-through-weather" data-options='{"hold": 3}' aria-label="Scene visualization">
  <div class="scene-stage">
    <!-- Scene-specific markup -->
  </div>
</section>
```

Sources: [skills/taste-skill/references/scenes.md:54-58]()

### Core Scripts and Styling

*   **`scenes.css`**: Configures `.scene` containers (`position: relative`) and live state heights (`(var(--hold, 2) + 1) * 100svh`). When active, `.scene-stage` elements convert to `position: sticky`, `top: 0`, and `height: 100svh` with `overflow: clip` to prevent inner scrolling.
*   **`scenes.js` & `lib.js`**: Implement feature detection for GSAP, ScrollTrigger, and Lenis. They expose global controllers (`window.Stage`) to manage smooth scrolling via `Stage.smooth()`, initialize timelines via `Stage.scene()`, and handle text splitting via `Stage.split()`.
*   **`print.js`**: Forces scenes into static presentation modes for print media or unstyled headless environments, suppressing sticky behavior and displaying finished compositions (`.is-rest`).

Sources: [skills/taste-skill/references/scenes.md:107-116](), [skills/taste-skill/CHANGELOG.md:14]()

## Scene Photography, Viewports & Reduced Motion

Automated validation across viewports is managed by `scripts/scenes.mjs`. The script launches a headless browser via Chrome DevTools Protocol (`lib/cdp.mjs`), navigates to target pages, simulates scrolling through scroll-held scenes, and takes screenshots at regular progress intervals.

*   **Desktop vs. Phone Viewports**: Captures desktop states at `1440x900` with full GSAP scrubbing, and phone states at `390x844` enforcing simplified phone plans (`'rest'` or reduced step configurations).
*   **Reduced Motion**: Respects `@media (prefers-reduced-motion: reduce)`, bypassing GSAP timelines entirely to render the static finished composition (`.is-rest`).

Sources: [skills/taste-skill/references/scenes.md:118-126](), [skills/taste-skill/scripts/scenes.mjs:1-99]()

## Code Entity to System Name Mapping

The relationship between natural language architectural concepts and codebase entities is structured as follows:

```mermaid
classDiagram
    direction TB
    class SceneConfig {
        +number hold
        +boolean scrub
        +function build(tl, ctx)
        +string phone
        +function rest(ctx)
    }
    class SceneRegistry {
        +string indexJson
        +object ScenesMap
    }
    class StageEngine {
        +boolean live
        +boolean reduced
        +boolean phone
        +smooth()
        +scene(root, opts)
        +split(el, type)
        +ready()
        +init()
    }
    class ScrollTriggerController {
        +registerPlugin()
        +timeline()
        +ScrollTrigger.create()
        +ScrollTrigger.refresh()
    }
    class PrintFallback {
        +print.js
        +renderStatic()
    }

    SceneRegistry --> SceneConfig : "resolves"
    StageEngine --> ScrollTriggerController : "drives"
    StageEngine --> PrintFallback : "falls back"
```

Sources: [skills/taste-skill/references/scenes.md:26-33](), [skills/taste-skill/CHANGELOG.md:14]()

## Scene Failure Codes

The consistency and scene validation pipelines inspect execution states and report specific diagnostic failure codes:

| Failure Code / Condition | Description | Source |
| :----------------------- | :---------- | :----- |
| `never_started`          | A `<section class="scene">` element is present, but initialization via `scenes.js` or `Stage.init()` failed or threw an exception, leaving the element without `.is-live` or `.is-rest` classes. | [skills/taste-skill/scripts/scenes.mjs:76]() |
| `shows_finished_composition_instead_of_running` | On desktop viewports, the scene defaults to its rest state (`.is-rest`) instead of executing live timelines, indicating missing GSAP dependencies or build errors. | [skills/taste-skill/scripts/scenes.mjs:77]() |
| `scene_not_live`         | A non-reduced-motion, script-enabled environment encounters a pinned scene stuck in its static rest state. | [skills/taste-skill/references/scenes.md:115]() |

Sources: [skills/taste-skill/scripts/scenes.mjs:76-77](), [skills/taste-skill/references/scenes.md:115]()

---

# Page: Creative Moments

# Creative Moments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



## Purpose and Scope
This page details the **Creative Moments** subsystem (`assets/moments/`) within `tasteskill 2.5.0`. Creative moments provide lightweight, high-performance scroll and pointer micro-interactions—such as headline arrivals, counter rolls, cursor spotlights, liquid typography, marquee rows, pinned chapters, and word rotations—designed to elevate technical company websites without violating design constraints. 

Creative moments are strictly gated: they are dealt exclusively on technical trades (`software`, `tech`, `gaming`) and are entirely disabled on non-technical pages (cafes, hotels, services, and flat product shops), which rely solely on typography, flat colour, and real photographs [CHANGELOG.md:11-14](), [SKILL.md:68-70]().

Sources: [CHANGELOG.md:11-14](), [SKILL.md:68-70]()

---

## Module Architecture & Directory Structure
The creative moments subsystem is organized under `assets/moments/` and driven by the dealer script `scripts/moments.mjs` using specification rules defined in `references/moments.md`. 

The directory contains:
- `moments.js`: The central runtime coordinator that mounts and manages active moment modules.
- `lib.js`: Shared utility library providing DOM observers, easing functions, and coordinate mapping.
- Individual moment modules (e.g., `headline-arrives`, `counter-rolls`, `cursor-spotlight`, `liquid-type`, `marquee-row`, `pinned-chapters`, `word-rotate`).
- `index.json`: Registry mapping available moment identifiers and their configurations.
- `gallery.html`: Interactive browser lab used to preview and test moment components.

Sources: [CHANGELOG.md:11-14](), [SKILL.md:42-44]()

---

## Dealing Pipeline & Business-Kind Gating
The CLI script `scripts/moments.mjs` inspects the page metadata (`<html data-type>` and `<meta name="page-kind">`) to determine whether creative moments are permitted.

```mermaid
graph TD
    A["CLI: scripts/moments.mjs"] --> B{"Page Kind Check"}
    B -->|"software / tech / gaming"| C["Deal 1-2 Moments from index.json"]
    B -->|"service / place / other"| D["Zero Moments (Flat / Photo Only)"]
    C --> E["Mount via assets/moments/moments.js"]
    E --> F["Enforce Reduced-Motion Fallback"]
```
*Figure 4.6.1: Natural Language Space to Code Entity Space bridge for the moment dealing pipeline.*

Sources: [SKILL.md:48-70](), [CHANGELOG.md:11-14]()

---

## Moment Modules & Runtime Mechanics
Each moment module encapsulates a specific interactive animation behavior. They are structured to operate within strict boundary boxes, ensuring elements never shift mid-move or break content layout edges.

| Moment Identifier | Description | Runtime Trigger |
|---|---|---|
| `headline-arrives` | Reveals headline blocks line-by-line with opacity and vertical translation. | Intersection Observer |
| `counter-rolls` | Increments metric numbers smoothly from `0` to target values. | Intersection Observer |
| `cursor-spotlight` | Renders a subtle radial gradient tracking pointer coordinates over cards. | Mousemove Event |
| `liquid-type` | Applies SVG displacement filter waves to display typography on hover. | Mouseenter / Leave |
| `marquee-row` | Seamlessly loops scrolling text or badges across the screen width. | RequestAnimationFrame |
| `pinned-chapters` | Locks a section in place while internal content scrolls horizontally or vertically. | GSAP ScrollTrigger |
| `word-rotate` | Cycles through arrayed emphasis words with vertical slide transitions. | setInterval / CSS Transition |

Sources: [CHANGELOG.md:11-24](), [SKILL.md:33-36]()

---

## Runtime Execution & DOM Integration
When a page loads, `assets/moments/moments.js` initializes by parsing DOM elements annotated with `[data-moment]`. It imports dependencies from `lib.js` and attaches appropriate event listeners or intersection observers.

```mermaid
graph TD
    subgraph "Code Entity Space"
      M["assets/moments/moments.js"] --> L["assets/moments/lib.js"]
      M --> H["headline-arrives.js"]
      M --> C["counter-rolls.js"]
      M --> S["cursor-spotlight.js"]
      H --> IO["IntersectionObserver API"]
      C --> IO
      S --> ME["PointerEvents / Mousemove"]
    end
```
*Figure 4.6.2: Code entity architecture of the moments runtime engine.*

Sources: [CHANGELOG.md:11-14](), [SKILL.md:33-36]()

---

## Fallback & Reduced-Motion Enforcement
In accordance with House Rule 5 and consistency auditing standards, all creative moments must register checks for reduced-motion preferences (`prefers-reduced-motion: reduce`). When active, animated transforms, marquee loops, and liquid distortions are disabled, falling back to static visual presentation with instant state switches.

Sources: [CHANGELOG.md:23-23](), [SKILL.md:33-36]()

---

# Page: Objects, Product Renders & Print Visuals

# Objects, Product Renders & Print Visuals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [skills/taste-skill/assets/components/fx-dither-object/component.css](skills/taste-skill/assets/components/fx-dither-object/component.css)

</details>



## Purpose and Scope

Section 4.7 covers the `assets/objects/` sub-library and associated rendering pipelines within the `taste-skill` codebase. When building company websites for hardware, physical products, or technical apparatuses where real photography is unavailable or inadequate, the system relies on structured JSON specifications, programmatic studio renders (`product-render` and `product-turntable`), photo treatments (dither, halftone, and engraving), structural breakdowns (exploded-layers, split-reveal), and the `_print-core` print visuals (`print-cup`, `print-lamp`, `print-wheel`, `print-globe`, `print-cards`). 

This sub-library ensures physical products are always shown large, whole, and in realistic studio materials without hiding behind abstract shaders or placeholder forms [CHANGELOG.md:19]().

---

## 1. Product Render Specification & JSON-Driven Studio Stills

Instead of generating unstructured images, the system models physical products from a JSON specification defining parts, materials, and geometry. 

* **`product-render` & `product-turntable`**: These assets provide studio still compositions and turntable rotation sequences. The hero product stands directly on the page ground without bounding boxes, filling a minimum of 60% of the content width.
* **`make-posters.mjs`**: This build script compiles product specifications into static studio poster stills (`.webp`/`.png`), which are embedded into pages by default. Live WebGL turns are initialized only when explicitly requested via `data-product-mode="live"` [CHANGELOG.md:19]().
* **Swatch Interactivity**: Color and material variations are handled natively via `data-product-swatch` attributes or the `product:set` DOM event, swapping texture assets without requiring custom page-level JavaScript controllers [CHANGELOG.md:19]().
* **Repetition Guards**: The checker enforces that a single physical object is never over-utilized as the main hero visual across more than three sections (`same-object` rule), ensuring visual variety through alternate angles (side, three-quarter, front, close-up) [CHANGELOG.md:20]().

```
Sources: CHANGELOG.md:19-20, skills/taste-skill/assets/components/fx-dither-object/component.css:1-8
```

---

## 2. Photo Treatments: Dither, Halftone, and Engraving

To match the high-contrast aesthetic required by technical and hardware trades, photographs and renders can be passed through deterministic pixel-manipulation shaders and CSS filters:

* **Ordered Dither**: Implemented via structures such as `.cx-obj` and `.cx-obj__stage`, rendering high-contrast bitmap patterns (e.g., `fx-dither-object`) directly on an isolated container background (`var(--cx-card)`) with crisp borders (`var(--cx-line)`) [skills/taste-skill/assets/components/fx-dither-object/component.css:3-7]().
* **Halftone & Engraving**: Screen treatments map grayscale luminance values to dot matrices or line-engraving vectors, avoiding generic AI blur and soft gradients. Captions underneath these treatments are strictly banned across all page kinds [CHANGELOG.md:16]().

```
Sources: CHANGELOG.md:16, skills/taste-skill/assets/components/fx-dither-object/component.css:1-8
```

---

## 3. Structural Reveal Systems: Exploded-Layers and Split-Reveal

For technical hardware and engineering products, static images are insufficient for communicating internal architecture. The `assets/objects/` library provides componentized structural reveals:

* **Exploded-Layers**: Disassembles a product spec along an isometric or orthographic axis, isolating individual physical parts (chassis, fastener, circuit board, lens) with leader lines.
* **Split-Reveal**: Divides the viewport or container to compare exterior housing against internal components, controlled via pointer interaction or scroll offsets.

```
Sources: CHANGELOG.md:14, CHANGELOG.md:19
```

---

## 4. The `_print-core` Print Visuals Fallback

When a physical product brief lacks both photographs and CAD render specifications, the system falls back to `_print-core` templates. These provide vector-based physical representations designed to mimic custom merchandise or collateral without inventing fake product photography:

* **`print-cup`**: Cylindrical ceramic or paper vessel geometry mapped with brand logos and typography.
* **`print-lamp`**: Architectural desk or pendant lighting silhouette rendered in flat vectors and shadows.
* **`print-wheel`**: Mechanical or industrial wheel geometry emphasizing assembly and form.
* **`print-globe`**: Spherical mapping template for geospatial, logistics, or global enterprise products.
* **`print-cards`**: Stacked business or playing card mockups displaying typography, tokens, and colorways.

```
Sources: CHANGELOG.md:19
```

---

## 5. System Architecture: Product Render Pipeline

The following diagram maps the natural language intent for a physical product or render down to the specific execution scripts and asset classes within the codebase.

```mermaid
graph TD
    A["NaturalLanguageSpec"] -->| "DefinePartsAndMaterials" | B[makePostersMjs]
    B -->| "CompileToStills" | C["assets/objects/product-render"]
    C -->| "EmbedAsHeroOrSection" | D[StarterHtmlLayout]
    D -->| "ToggleSwatch" | E["data-product-swatch"]
    E -->| "DispatchEvent" | F["product:set"]
    
    subgraph CodeEntitySpace
        B
        C
        E
        F
    end

    classDef default stroke:#333,fill:#fff;
```

> **Sources:** `CHANGELOG.md:19`, `skills/taste-skill/assets/components/fx-dither-object/component.css:1-8`

---

## 6. Fallback Architecture: The `_print-core` Mechanism

When physical assets are completely missing from the client brief, the consistency checker and fallback resolver direct the build toward structured print visuals.

```mermaid
graph TD
    A["MissingPhysicalPhotos"] -->| "TriggerFallback" | B["_print-core"]
    B --> C["print-cup"]
    B --> D["print-lamp"]
    B --> E["print-wheel"]
    B --> F["print-globe"]
    B --> G["print-cards"]
    
    C --> H["DOMRenderNode"]
    D --> H
    E --> H
    F --> H
    G --> H

    subgraph CodeEntitySpace
        B
        C
        D
        E
        F
        G
        H
    end

    classDef default stroke:#333,fill:#fff;
```

> **Sources:** `CHANGELOG.md:14`, `CHANGELOG.md:19`

---

# Page: Photos & Icons

# 4.8. Photos & Icons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/v2/CREDITS.md](examples/v2/CREDITS.md)

</details>


This page details the management and sourcing of photographic and icon assets within the `taste-skill` repository. It covers the use of vetted images from Unsplash and Wikimedia Commons, adherence to image weight budgets, the generation of footer credit lines, and the resolution of brand marks, file-type, and Lucide interface icons into local SVG formats. The primary scripts involved are `photos.mjs` and `icons.mjs`.

## Photographic Assets
The `assets/photos/` directory stores photographic assets. These images are sourced from open archives like Unsplash and Wikimedia Commons, ensuring they are vetted for quality and licensing. The skill automatically generates credit lines for these images, which are displayed in the footer of generated websites.

### Sourcing and Processing Photographs
The `scripts/photos.mjs` script is responsible for fetching and processing photographs. It ensures that images adhere to specified weight budgets and are optimized for web use. When a hero photograph is used, `photos.mjs` can also generate a phone-specific crop, especially if `ffmpeg` is available on the system.

#### Data Flow for Photographs
The process for handling photographs involves several steps:
1. **Selection**: The skill determines which photographs are suitable for a given page based on the business kind and page plan.
2. **Fetching**: `photos.mjs` fetches images from configured sources (e.g., Wikimedia Commons).
3. **Optimization**: Images are processed to meet weight budgets and may be converted to WebP format if `ffmpeg` is present.
4. **Cropping**: For hero sections, `photos.mjs` can generate specific crops for different viewports, such as a phone crop.
5. **Credit Generation**: The script extracts licensing and attribution information to generate credit lines, which are then included in the `examples/v2/CREDITS.md` file and the generated website's footer.

```mermaid
graph TD
    A[Page Kind & Plan] --> B{Select Photographs};
    B --> C[scripts/photos.mjs];
    C --> D{Fetch from Unsplash/Wikimedia};
    D --> E{Optimize & Convert to WebP};
    E --> F{Generate Phone Crop (if ffmpeg)};
    F --> G[assets/photos/];
    G --> H[Generated Website];
    H --> I[Footer Credit Line];
    C --> J[examples/v2/CREDITS.md];
```
**Diagram: Photograph Sourcing and Processing**
Sources: [README.md:76](), [examples/v2/CREDITS.md:1-69]()

### Image Weight Budgets and Credits
The skill enforces image weight budgets to ensure fast loading times. All photographs used are credited in the generated output, fulfilling licensing requirements. For instance, the `examples/v2/CREDITS.md` file lists all photographs and films used in the example pages, along with their sources and licenses.
Sources: [README.md:76](), [examples/v2/CREDITS.md:1-69]()

## Icon Assets
The `assets/icons/` directory contains icon assets. These include real brand marks, file-type icons, and Lucide interface icons, all resolved into local SVG format.

### Resolving and Storing Icons
The `scripts/icons.mjs` script is responsible for resolving various icon types into a consistent SVG format. This ensures that all icons are vector-based, scalable, and maintain high quality across different resolutions.

#### Data Flow for Icons
The icon resolution process involves:
1. **Identification**: The skill identifies required icons based on the content and design. This could be brand logos, file type indicators, or general UI elements.
2. **Sourcing**: Icons are sourced from various places:
    *   **Brand Marks**: Real brand logos are resolved.
    *   **File Types**: Icons representing different file types are sourced.
    *   **Lucide Icons**: Interface icons from the Lucide library are used.
3. **Conversion/Resolution**: `icons.mjs` converts or resolves these icons into local SVG files. This might involve fetching from external libraries or using pre-defined assets.
4. **Storage**: The resulting SVG files are stored in `assets/icons/`.

```mermaid
graph TD
    A[Page Content & Design] --> B{Identify Required Icons};
    B --> C{scripts/icons.mjs};
    C --> D{Source Brand Marks};
    C --> E{Source File Type Icons};
    C --> F{Source Lucide Icons};
    D --> G[Resolve to SVG];
    E --> G;
    F --> G;
    G --> H[assets/icons/];
    H --> I[Generated Website];
```
**Diagram: Icon Resolution and Storage**
Sources: [skills/taste-skill/assets/icons/]()

### Types of Icons
The skill supports several categories of icons:
*   **Real Brand Marks**: For displaying company logos or product branding.
*   **File-Type Icons**: To visually represent different file formats (e.g., PDF, DOC, JPG).
*   **Lucide Interface Icons**: A set of consistent, high-quality interface icons for general UI elements.
Sources: [skills/taste-skill/assets/icons/]()

---

# Page: Scripts & CLI Pipeline

# Scripts & CLI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



The `skills/taste-skill/scripts/` directory houses the command-line interface pipeline for `tasteskill 2.5.0` [CHANGELOG.md:1-10](). These scripts automate the end-to-end build workflow: dealing design tokens and hero layouts, sourcing vetted photographs and brand icons, conditional dealing of shader grounds and creative moments for technical and gaming trades, and driving a real-browser consistency auditor to enforce house rules before handoff [CHANGELOG.md:11-26]().

**Diagram: CLI Pipeline Execution Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Brief["Client Business Brief & Trade Classification"]
        AestheticReq["Art Direction & Tone Selection"]
    end

    subgraph "Code Entity Space"
        Start["scripts/start.mjs"]
        Photos["scripts/photos.mjs"]
        Icons["scripts/icons.mjs"]
        Effects["scripts/effects.mjs"]
        Moments["scripts/moments.mjs"]
        Consistency["scripts/consistency.mjs"]
        Shoot["scripts/shoot.mjs"]
    end

    Brief --> Start
    AestheticReq --> Start
    Start --> Photos
    Start --> Icons
    Brief --> Effects
    Brief --> Moments
    Photos --> Consistency
    Icons --> Consistency
    Effects --> Consistency
    Moments --> Consistency
    Consistency --> Shoot
```
*Sources: `[CHANGELOG.md:11-26](), [README.md:123-130]()`*

---

## 5.1. start.mjs: Dealing Tokens & Layouts

`node scripts/start.mjs deal --page <kind>` initiates a build by dealing a cohesive palette from `library/palettes.json` and a Google Fonts pairing from `library/type.json` [CHANGELOG.md:17](). It emits the exact `<head>` links and `:root` CSS custom properties, and passes control to `assets/layout/deal.mjs` to establish the hero structure.

For details, see [start.mjs: Dealing Tokens & Layouts](#5.1).

*Sources: `[CHANGELOG.md:13-17]()`*

---

## 5.2. photos.mjs & icons.mjs: Media Sourcing

Zero-dependency media sourcing scripts populate project assets without external API requirements. `scripts/photos.mjs` fetches vetted Unsplash and Wikimedia Commons photographs into `assets/photos/`, applying strict weight budgets, detail slot limits, and credit tracking [CHANGELOG.md:16](). Concurrently, `scripts/icons.mjs` resolves brand marks, file types, and Lucide interface icons into local SVGs under `assets/icons/` [CHANGELOG.md:16]().

For details, see [photos.mjs & icons.mjs: Media Sourcing](#5.2).

*Sources: `[CHANGELOG.md:16]()`*

---

## 5.3. effects.mjs & moments.mjs: Effect Dealing

Shader grounds and creative scroll moments are governed by strict business-kind routing via `scripts/effects.mjs` and `scripts/moments.mjs` [CHANGELOG.md:14](). Technical, software, and gaming pages receive specialized WebGL effects and pointer moments—capped at four simultaneous live WebGL contexts with static fallbacks for mobile viewports and reduced-motion preferences—while non-technical trades receive zero WebGL assets [CHANGELOG.md:14]().

For details, see [effects.mjs & moments.mjs: Effect Dealing](#5.3).

*Sources: `[CHANGELOG.md:14]()`*

---

## 5.4. consistency.mjs: The Real-Browser Checker

`scripts/consistency.mjs` replaces legacy linters with an exhaustive real-browser consistency auditor [CHANGELOG.md:18](). Driving headless Chrome over a local HTTP server across viewports (`1440`, `1024`, `820`, `768`, `390`), it executes over 100 checks covering layout grid alignment, edge constraints, empty grounds, GLSL syntax, WCAG contrast ratios, motion hooks, and reduced-motion compliance [CHANGELOG.md:18]().

For details, see [consistency.mjs: The Real-Browser Checker](#5.4).

*Sources: `[CHANGELOG.md:18]()`*

---

## 5.5. perf.mjs & shoot.mjs

Complementing the validation suite, `scripts/perf.mjs` enforces page weight and speed boundaries as defined in `references/perf.md`, while `scripts/shoot.mjs` captures full-page and per-section screenshot strips for review and documentation galleries [CHANGELOG.md:18]().

For details, see [perf.mjs & shoot.mjs](#5.5).

*Sources: `[CHANGELOG.md:18]()`*

---

# Page: start.mjs: Dealing Tokens & Layouts

# start.mjs: Dealing Tokens & Layouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This page details the implementation, execution mechanics, and data flow of `scripts/start.mjs` and its integration with `assets/layout/deal.mjs` in the `taste-skill` 2.5.0 architecture [CHANGELOG.md:7-17](). The script automates the deterministic dealing of color palettes, Google Fonts typography pairings, and layout blueprints based on the classified business kind of the target website [CHANGELOG.md:13-17]().

---

## 1. CLI Interface & Execution Mechanics

The `start.mjs` script acts as the primary initialization entry point for building a page under the v2.5 one-page system. It accepts command-line arguments to specify the business kind, output destination, and override parameters [CHANGELOG.md:13-17]().

### Core CLI Arguments and Flags
- `--page <kind>`: Specifies the business classification of the target site. Valid kinds include `software`, `gaming`, `tech`, `product`, `service`, and `place` [CHANGELOG.md:14]().
- `--out <DIR>`: Specifies the target build directory where generated HTML heads and token injections are applied.
- `--seed <N>`: Provides an optional numeric seed for deterministic pseudo-random selection of palettes and typography pairings.

The script parses these inputs to query underlying JSON libraries, establishing the stylistic foundation before any markup is written [CHANGELOG.md:17]().

Sources: [CHANGELOG.md:7-17]()

---

## 2. Business Kinds & Token Libraries

Once invoked with a specific business kind, `start.mjs` loads structured design datasets from `library/palettes.json` and `library/type.json` [CHANGELOG.md:17]().

### Palette and Typography Resolution
- **`library/palettes.json`**: Contains curated color systems specifying background (`bg`), surface (`surface`), primary text (`ink`), muted text (`muted`), and accent colors [CHANGELOG.md:17]().
- **`library/type.json`**: Defines Google Fonts family pairs, weight arrays, and fluid CSS scale definitions [CHANGELOG.md:17]().

The selection is filtered according to the constraints of the requested page kind, ensuring that technical verticals receive appropriate high-contrast or dark-mode capable palettes, while service and place categories receive calm, neutral typography and grounds [CHANGELOG.md:14-17]().

Sources: [CHANGELOG.md:13-17]()

---

## 3. Emitting Head Links & `:root` CSS Tokens

After selecting a palette and typography pairing, `scripts/start.mjs` outputs the required HTML `<head>` tags and injects the corresponding CSS custom properties into the stylesheet's `:root` scope [CHANGELOG.md:17]().

### Injected Asset Components
- **Font CDN Links**: Emits preconnected Google Fonts stylesheet links corresponding to the dealt `library/type.json` entry [CHANGELOG.md:17]().
- **CSS Custom Properties**: Emits exact `:root` token bindings covering surface backgrounds, ink hierarchies, and accent tones for consumption by `system.css` [CHANGELOG.md:17]().

Sources: [CHANGELOG.md:7-17]()

---

## 4. Handoff to Layout Dealing (`assets/layout/deal.mjs`)

Upon successfully generating and emitting the token set, `start.mjs` delegates structural hero and section planning to `assets/layout/deal.mjs` [CHANGELOG.md:13]().

### Layout Selection
`assets/layout/deal.mjs` selects one of eleven tested hero layouts from `heroes.json` (`split`, `centred`, `product`, `photo`, `place`, `collage`, `editorial`, `word`, `film`, `statement`, `triptych`) [CHANGELOG.md:13](). This handoff ensures that the visual tokens dealt by `start.mjs` are immediately mapped onto a validated viewport blueprint [CHANGELOG.md:13]().

Sources: [CHANGELOG.md:7-17]()

---

## 5. Architectural Data Flow & System Integration

The following diagrams illustrate the transition from natural language or CLI inputs through `start.mjs` to generated code entities and layout handoffs.

### Diagram: Natural Language Space to Code Entity Space (Token Dealing)
This diagram maps how business classifications and brief inputs resolve through `start.mjs` into concrete CSS variables and HTML head nodes.

```mermaid
graph TD
    A["CLIArgPageKindAndBrief"] --> B["StartScriptParserinstartmjs"]
    B --> C{{"QueryLibraries"}}
    C --> D["library/palettes.json"]
    C --> E["library/type.json"]
    D --> F["DealtPaletteHexTokens"]
    E --> F2["DealtGoogleFontsPairing"]
    F & F2 --> G["EmitHeadLinksAndRootTokens"]
    G --> H["GeneratedCSSCustomProperties"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
        F2
        G
        H
    end

    subgraph "Natural Language Space"
        A
    end
```
Sources: [CHANGELOG.md:7-17]()

### Diagram: Layout Handoff Workflow
This diagram details the sequence from `start.mjs` token emission to structural hero assignment via `assets/layout/deal.mjs`.

```mermaid
graph TD
    I["StartScriptExecution"] --> J["EmitRootTokens"]
    J --> K["CallAssetsLayoutDealMjs"]
    K --> L["ReadHeroesJson"]
    L --> M["SelectHeroLayoutBlueprint"]
    M --> N["OutputTestedHeroStructure"]

    subgraph "Code Entity Space"
        I
        J
        K
        L
        M
        N
    end
```
Sources: [CHANGELOG.md:7-17]()

---

## Sources
- [CHANGELOG.md:7-17]()
- [README.md:123-127]()

---

# Page: photos.mjs & icons.mjs: Media Sourcing

# photos.mjs & icons.mjs: Media Sourcing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/v2/CREDITS.md](examples/v2/CREDITS.md)

</details>



## Purpose and Scope
This page documents the zero-dependency media sourcing architecture within the `taste-skill` codebase, specifically focusing on photograph acquisition through `photos.mjs` (targeting Unsplash and Wikimedia Commons into `assets/photos/` with strict weight budgets and credit tracking) and icon resolution through `icons.mjs` (resolving brand marks, file types, and Lucide interface icons into local SVGs under `assets/icons/`). It details programmatic query execution, licensing filters, offline caching capabilities, and attribution logging [README.md:86-87], [examples/v2/CREDITS.md:1-20].

Sources: [README.md:86-87](), [examples/v2/CREDITS.md:1-20]()

---

## 1. Media Sourcing Pipeline Architecture (`photos.mjs` & `icons.mjs`)

The media sourcing pipeline operates with zero external npm dependencies, leveraging built-in Node.js modules (`node:fs`, `node:path`, `node:url`) and the global `fetch` API [README.md:86-87]. It is split into distinct functional scripts for photographs and local icon assets, ensuring builds remain lightweight, self-contained, and functional offline when bundled assets are present [README.md:86-87].

Diagram: Natural Language Space to Code Entity Space — Media Sourcing Pipeline
```mermaid
graph TD
    UserPrompt["Agent Brief / CLI Command"] --> ArgParser["process.argv Parser"]
    ArgParser --> PhotoResolver["photos.mjs Photograph Dispatcher"]
    ArgParser --> IconResolver["icons.mjs SVG Resolver"]
    PhotoResolver --> UnsplashAPI["Unsplash API Endpoint"]
    PhotoResolver --> CommonsAPI["Wikimedia Commons API"]
    UnsplashAPI --> AssetPhotos["assets/photos/ Directory"]
    CommonsAPI --> AssetPhotos
    IconResolver --> LocalSVG["assets/icons/ Local SVGs"]
    AssetPhotos --> CreditLogger["examples/v2/CREDITS.md"]
```
Sources: [README.md:86-87](), [examples/v2/CREDITS.md:1-20]()

### Core Responsibilities
* **`photos.mjs`**: Handles searching, filtering, downloading, and cropping archival and stock photography into `assets/photos/`, enforcing maximum payload size constraints and generating mandatory attribution metadata.
* **`icons.mjs`**: Resolves requested brand identifiers, system interface vectors, and file-type icons into clean, inlineable local SVG files stored inside `assets/icons/`.

Sources: [README.md:86-87](), [examples/v2/CREDITS.md:1-20]()

---

## 2. Unsplash and Wikimedia Commons Photograph Fetching (`assets/photos/`)

When building company websites or design artifacts, the skill populates hero and section backgrounds using vetted open-collection and archival photographs [README.md:61-76]. 

Diagram: Photograph Download and Credit Pipeline
```mermaid
graph TD
    NodeCLI["node photos.mjs --query <term>"] --> QueryDispatch["API Query Handler"]
    QueryDispatch --> VerifyURL["HEAD Request URL Validation"]
    VerifyURL --> StreamDownload["Binary Stream Download"]
    StreamDownload --> FfmpegCrop["Optional ffmpeg Processing & WebP Conversion"]
    FfmpegCrop --> WritePhotos["Save to assets/photos/"]
    WritePhotos --> AppendCredits["Record Entry in CREDITS.md"]
```
Sources: [README.md:86-87](), [examples/v2/CREDITS.md:1-20]()

### Key Operational Rules
* **Offline Bundling:** Bundled Wikimedia Commons photographs work entirely offline, requiring no external network calls during standard build executions [README.md:86-87].
* **Network Sourcing:** Fetching additional photographs dynamically uses network access with strict licensing enforcement (permitting commercial-safe tiers like CC0, public domain, and permissive CC-BY variants) [README.md:86-87], [examples/v2/CREDITS.md:5-53].
* **Video/Image Tooling Integration:** Optional `ffmpeg` binaries present on the system `PATH` are invoked automatically for advanced WebP compression and automated hero photograph cropping [README.md:86-87].

Sources: [README.md:86-87](), [examples/v2/CREDITS.md:5-53]()

---

## 3. Icon Resolution Pipeline (`assets/icons/`)

To prevent broken external asset links and maintain visual consistency, the icon resolution utility (`icons.mjs`) translates interface requirements into local vector graphics.

### Resolution Mechanics
* **Vector Normalization:** Icons are normalized, stripped of non-standard attributes, and saved directly into `assets/icons/` as self-contained local SVG files.
* **Brand & Interface Categories:** Covers brand marks, common file-type indicators, and functional interface glyphs (derived from standard design sets like Lucide).
* **Zero External Dependencies:** Relies solely on native Node.js filesystem operations and standard network fetch utilities.

Sources: [README.md:86-87]()

---

## 4. Weight Budgets, Optimization, and Attribution Credits

To maintain high performance scores and adhere to strict design standards, media assets are subject to strict weight budgets and automated attribution tracking [README.md:61-87].

### Attribution Tracking
* Every external or archival asset brought into a build is documented to ensure compliance with open-collection licensing obligations [README.md:76], [examples/v2/CREDITS.md:1-20].
* Attribution records capture the creator, explicit license terms, and canonical source links within project logs such as `examples/v2/CREDITS.md` [examples/v2/CREDITS.md:1-20].

Sources: [README.md:76-87](), [examples/v2/CREDITS.md:1-20]()

---

## 5. Imagery Sourcing Hierarchy and Rules

When assembling pages, the underlying system follows a strict preference hierarchy to determine how visual elements are sourced and integrated into layouts:

1. **The project's own images:** Real product shots, actual team members, and verified location photography [examples/v2/CREDITS.md:5-53].
2. **Open collection real pictures:** Archival photographs, historical documents, and museum objects sourced via sourcing pipelines [examples/v2/CREDITS.md:5-53].
3. **Local icon and SVG assets:** Clean vector marks resolved via `icons.mjs` into `assets/icons/` [README.md:86-87].
4. **Code-drawn subjects and product renders:** Programmatically styled UI fragments or studio stills used when physical photography is unavailable [README.md:61-62].

Sources: [README.md:61-87](), [examples/v2/CREDITS.md:5-53]()

---

# Page: effects.mjs & moments.mjs: Effect Dealing

# effects.mjs & moments.mjs: Effect Dealing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



## Purpose and Scope

This page documents the technical implementation and runtime mechanics of `scripts/effects.mjs` and `scripts/moments.mjs`. These scripts are responsible for gating, selecting, and injecting WebGL shader grounds, CSS backgrounds, and creative pointer or scroll moments into professional frontends. In accordance with the design doctrine, these visual embellishments are strictly restricted to technical, gaming, and software pages (`software`, `gaming`, `tech`), capped at a maximum of four concurrent WebGL contexts, and equipped with robust static fallbacks for mobile viewports and reduced-motion user preferences.

Sources: [CHANGELOG.md:14-14](), [skills/taste-skill/SKILL.md:43-44]()

---

## Architectural Gating & Business-Kind Routing

The effect pipeline intercepts page initialization to enforce strict domain boundaries. Non-technical sites (such as local businesses, cafes, guesthouses, and service firms categorised under `place` or `other`) receive zero shader effects, scroll moments, or WebGL contexts. 

The routing layer reads the page kind declared on the document root and meta tags (`<html data-type>`, `<meta name="page-kind">`) to determine whether dynamic asset injection is permitted.

```mermaid
graph TD
    A["HTMLDataRoot"] --> B{"PageKindCheck"}
    B -->| "software | gaming | tech" | C["scripts/effects.mjs"]
    B -->| "software | gaming | tech" | D["scripts/moments.mjs"]
    B -->| "place | service | product" | E["StaticFallbackZeroEffects"]
    C --> F["assets/effects/index.json"]
    D --> G["assets/moments/index.json"]
    F --> H["WebGLContextAllocation"]
    H --> I["CapAtFourContextsMax"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for effect and moment gating.*

Sources: [CHANGELOG.md:14-14](), [skills/taste-skill/SKILL.md:48-70]()

---

## Effect Dealing (`scripts/effects.mjs`)

The `scripts/effects.mjs` script queries `assets/effects/index.json` to deal shader grounds or CSS backgrounds into designated container elements. 

### Key Responsibilities
* **Context Budgeting**: Enforces a strict upper limit of four live WebGL contexts per page to prevent GPU exhaustion and thread locking.
* **Fallback Injection**: Automatically detects mobile devices (via viewport width checks matching mobile breakpoints) or `prefers-reduced-motion: reduce` media queries, substituting dynamic shaders with pre-rendered static poster images or flat CSS grounds from `assets/backgrounds/`.
* **GLSL Validation**: Coordinates with `scripts/consistency.mjs` to lint shader sources against GLSL ES reserved words and force fallback states if compilation warnings occur.

```mermaid
sequenceDiagram
    participant CLI as "scripts/effects.mjs"
    participant IDX as "assets/effects/index.json"
    participant DOM as "DocumentDOM"
    participant GL as "WebGLRenderer"

    CLI->>IDX: ReadEffectManifest()
    IDX-->>CLI: ReturnEffectMetadata()
    CLI->>DOM: CheckDeviceAndMotionFlags()
    alt Reduced Motion or Mobile Viewport
        DOM->>DOM: ApplyStaticCSSFallback()
    else Desktop and Full Motion
        CLI->>GL: InitializeContext()
        GL->-CLI: ValidateActiveContextCount()
        alt Context Count <= 4
            CLI->>DOM: MountShaderCanvas()
        else Count > 4
            CLI->>DOM: FallbackToStaticGround()
        end
    end
```
*Diagram 2: Effect dealing and context allocation data flow.*

Sources: [CHANGELOG.md:14-18](), [skills/taste-skill/SKILL.md:43-44]()

---

## Moment Dealing (`scripts/moments.mjs`)

The `scripts/moments.mjs` utility deals one or two creative scroll or pointer moments per technical, gaming, or software page from the module collection in `assets/moments/`.

### Implementation Mechanics
* **Section Isolation**: Moments are constrained to their respective section containers, ensuring scroll-driven transforms (such as `headline-arrives` or `counter-rolls`) do not overflow or disrupt the strict one-section-per-screen layout rhythm.
* **Module Resolution**: Dynamically imports moment controller modules from `assets/moments/` based on section composition requirements defined in `references/moments.md`.
* **Motion Suppression**: Under reduced motion settings, moment scripts are bypassed entirely, leaving content fully rendered in its final resting state without transitional animation loops.

Sources: [CHANGELOG.md:14-24](), [skills/taste-skill/SKILL.md:42-44]()

---

## Summary of Constraints and Fallbacks

| Feature | Technical / Gaming / Software Pages | Place / Service / Other Pages |
| :--- | :--- | :--- |
| **Shader Grounds** | Dealt via `scripts/effects.mjs` (Max 4 GL contexts) | Banned (Flat CSS grounds only) |
| **Creative Moments** | 1–2 dealt via `scripts/moments.mjs` | Banned |
| **Mobile Fallback** | Static image or CSS ground substitution | Static image or CSS ground substitution |
| **Reduced Motion** | Disabled; static layout states enforced | Disabled; static layout states enforced |

Sources: [CHANGELOG.md:14-14](), [skills/taste-skill/SKILL.md:68-71]()

---

# Page: consistency.mjs: The Real-Browser Checker

# consistency.mjs: The Real-Browser Checker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



`consistency.mjs` is the automated real-browser consistency auditor for `taste-skill` (`tasteskill 2.5.0`) [CHANGELOG.md:18](). It serves as the primary enforcement gate, replacing legacy inspection and source linting scripts (`inspect.mjs` and `lint.mjs`) with a unified audit pipeline [CHANGELOG.md:9,18](). By spinning up a local HTTP server and driving headless Chrome across standard responsive viewports (`1440`, `1024`, `820`, `768`, and `390`), it executes over 100 distinct checks covering structural rhythm, grid alignment, edge matching, typography, WCAG contrast, empty-ground detection, GLSL ES shader syntax, motion hooks, reduced-motion compliance, and hidden-element audits [CHANGELOG.md:18]().

---

## 1. Execution Architecture & Local Server Pipeline

The checker initializes by spawning a throwaway HTTP server to serve the target HTML file or directory locally, preventing `file://` CORS restrictions during real-browser evaluation [CHANGELOG.md:18](). It uses Chrome DevTools Protocol (CDP) bindings to connect to an available Chrome, Edge, or Chromium instance [README.md:86]().

```mermaid
graph TD
    A["CLI: consistency.mjs <target>"] --> B["Start Local HTTP Server"]
    B --> C["Launch Headless Chrome via CDP"]
    C --> D["Iterate Viewports: 1440, 1024, 820, 768, 390"]
    D --> E["Inject Probes & Measure DOM"]
    E --> F["Execute 100+ Rules & Auditors"]
    F --> G["Generate PASS/WARN/FAIL Report & Crops"]
    G --> H{"Exit Code Decision"}
    H -- "Any FAIL" --> I["Exit 1: Block Build"]
    H -- "All Pass/Warn" --> J["Exit 0: Success"]

    subgraph "Code Entity Space"
        style A fill:#fff,stroke:#333,stroke-width:2px
        style C fill:#fff,stroke:#333,stroke-width:2px
        style F fill:#fff,stroke:#333,stroke-width:2px
        style H fill:#fff,stroke:#333,stroke-width:2px
    end
```
*Sources: [CHANGELOG.md:18](), [README.md:86]()*

Sources: [CHANGELOG.md:18](), [README.md:86]()

---

## 2. Business-Kind Routing & Meta Detection

Before running layout and visual validation, `consistency.mjs` parses page metadata to determine the classification and governing rules for the build [SKILL.md:53](). It reads `<html data-type>`, `<meta name="page-type">`, and `<meta name="site-kind">` to establish whether a page belongs to `software`, `gaming`, `tech`, `product`, `service`, or `place` [SKILL.md:48-64]().

```mermaid
graph TD
    A["DOM Parse Metadata"] --> B{"Read <html data-type>"}
    A --> C{"Read <meta name='page-type'>"}
    A --> D{"Read <meta name='site-kind'>"}
    B & C & D --> E["Classify Business Kind"]
    E --> F["Enforce Kind-Specific Rules"]
    F --> G["Apply Shader/WebGL Context Caps (Tech/Gaming/Software)"]
    F --> H["Enforce Flat Ground & Photo Rules (Place/Service/Other)"]

    subgraph "Code Entity Space"
        style A fill:#fff,stroke:#333,stroke-width:2px
        style E fill:#fff,stroke:#333,stroke-width:2px
        style F fill:#fff,stroke:#333,stroke-width:2px
    end
```
*Sources: [SKILL.md:48-71]()*

Sources: [SKILL.md:48-71]()

---

## 3. The 100+ Audit Suite

The core validation engine executes over 100 checks across multiple categories once the page is fully loaded and rendered in the browser viewport:

*   **Layout & Grid Integrity:** Verifies that left and right content edges match across sections [CHANGELOG.md:13](), that hero sections fill the first screen alone [CHANGELOG.md:13](), and that body sections adhere to a strict one-section-per-screen rhythm [SKILL.md:31]().
*   **Empty Ground & GLSL Checks:** Detects rendered visual emptiness (unpainted DOM containers or missing background fills) and parses WebGL fragment/vertex shaders for GLSL ES reserved-word violations and fallback correctness [CHANGELOG.md:18]().
*   **Accessibility & Contrast:** Performs automated WCAG text and button contrast evaluations against background color tokens [CHANGELOG.md:18]().
*   **Motion & Micro-Interactions:** Audits hover hooks, card loop intervals, and verifies that animation styles properly yield to `prefers-reduced-motion` queries by stripping active states [CHANGELOG.md:18]().
*   **Hidden-Element & Copy Audits:** Flags hidden overflow bugs, overlapping text nodes, missing image alts, placeholder text violations, and invented street addresses [CHANGELOG.md:18]().

Sources: [CHANGELOG.md:13-18](), [SKILL.md:31-47]()

---

## 4. Reporting, Crops, and Exit Codes

Upon completing the inspection suite across all target viewports (`1440`, `1024`, `820`, `768`, and `390`), `consistency.mjs` compiles a structured JSON report alongside visual proof artifacts (full-page screenshots and regional crops) stored in local temporary directories [CHANGELOG.md:18](). 

- **PASS:** All checks satisfy the Taste Standard criteria.
- **WARN:** Non-critical stylistic anomalies or suboptimal margins that require review but do not block execution.
- **FAIL:** Severe violations (e.g., broken layout grids, contrast failure, empty grounds, or unhandled shader errors) trigger a non-zero exit code (`Exit 1`), immediately blocking the build pipeline [CHANGELOG.md:18]().

Sources: [CHANGELOG.md:18]()

---

# Page: perf.mjs & shoot.mjs

# perf.mjs & shoot.mjs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



## Purpose and Scope
This page documents the technical implementation and operational flow of `scripts/perf.mjs` and `scripts/shoot.mjs`, alongside `references/perf.md` and the interactive template environments (`fx-gallery` and `fx-lab`). These tools provide automated page weight budgets, execution speed checks, and programmatic full-page/per-section screenshot capture for build review [CHANGELOG.md:18]().

---

## Architecture & Data Flow

The following diagram bridges the natural language intent of build verification with the concrete script execution entities in the codebase.

```mermaid
graph TD
    UserIntent[""VerifyBuildPerformanceAndCapture""] -->|RunsCLI| ConsistencyScript[""scripts/consistency.mjs""]
    ConsistencyScript -->|InvokesWeightAndSpeed| PerfScript[""scripts/perf.mjs""]
    ConsistencyScript -->|InvokesScreenshotCapture| ShootScript[""scripts/shoot.mjs""]
    PerfScript -->|ReadsBudgets| PerfRef[""references/perf.md""]
    ShootScript -->|CapturesDOM| HeadlessChrome[""HeadlessChromeInstance""]
    HeadlessChrome -->|OutputsArtifacts| ReviewArtifacts[""ScreenshotsAndReports""]

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: [CHANGELOG.md:18](), [README.md:123-127]()*

---

## Performance Auditing (`perf.mjs` & `references/perf.md`)

`scripts/perf.mjs` operates in tandem with `scripts/consistency.mjs` to evaluate asset sizes, network payload weights, and rendering efficiency against the constraints defined in `references/perf.md` [CHANGELOG.md:18]().

### Key Checks and Mechanisms
- **Asset Weight Budgets:** Enforces strict limits on bundled WebP images, local SVG icons, and CSS/JS payload sizes.
- **WebGL Resource Caps:** Validates that multi-context WebGL shader grounds do not exceed the shared maximum of four active contexts across tech, gaming, and software pages [CHANGELOG.md:14]().
- **Network Simulation:** Evaluates DOMContentLoaded and full load performance under simulated throttled network conditions.

```mermaid
graph TD
    LoadPage[""LoadHTMLDocument""] --> CheckPayload[""scripts/perf.mjs:AnalyzePayloadSize""]
    CheckPayload --> ValidateBudgets[""CompareAgainstReferencesPerfMd""]
    ValidateBudgets -->|Pass| SuccessState[""PassPerformanceCheck""]
    ValidateBudgets -->|Fail| FailureState[""EmitPerformanceWarningOrError""]
```
*Sources: [CHANGELOG.md:14](), [CHANGELOG.md:18]()*

---

## Screenshot Capture Pipeline (`shoot.mjs`)

`scripts/shoot.mjs` handles programmatic image capture of built pages for review workflows [CHANGELOG.md:18](). It uses a headless browser instance to photograph full pages, individual sections, and responsive viewports (`1440px`, `1024px`, `768px`, and `390px`).

### Execution Pipeline
1. **Server Initialization:** Spins up a local HTTP server pointing to the build output directory.
2. **Viewport Resizing:** Iterates through target viewports to ensure accurate layout photography across desktop, tablet, and mobile dimensions.
3. **DOM Slicing & Capture:** Captures both full-page stitches and isolated per-section image assets, storing them for visual review and inclusion in release artifacts.

```mermaid
graph TD
    StartShoot[""scripts/shoot.mjs:Init""] --> StartServer[""LaunchLocalHTTPServer""]
    StartServer --> SetViewport[""ConfigureViewportDimensions""]
    SetViewport --> RenderPage[""LoadPageInHeadlessBrowser""]
    RenderPage --> CaptureFull[""CaptureFullPageScreenshot""]
    RenderPage --> CaptureSections[""CapturePerSectionSlices""]
    CaptureFull --> SaveArtifacts[""WriteImageArtifactsToDisk""]
    CaptureSections --> SaveArtifacts
```
*Sources: [CHANGELOG.md:18]()*

---

## Interactive Templates: `fx-gallery` & `fx-lab`

To facilitate visual debugging and component design validation without manual code assembly, the skill provides interactive HTML templates:
- **`fx-gallery`:** Visual exploration grids for components (`assets/components/_lab.html`), shaders (`assets/effects/gallery.html`), and moments (`assets/moments/gallery.html`).
- **`fx-lab`:** Experimental testbeds where isolated UI fragments, typography scales, and shader grounds can be tuned and inspected interactively.

*Sources: [CHANGELOG.md:15](), [CHANGELOG.md:17]()*

---

# Page: Repository Tooling & CI

# Repository Tooling & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-skills.yml](.github/workflows/check-skills.yml)
- [install.sh](install.sh)

</details>



This page provides a high-level overview of the development and release tooling used within the `taste-skill` repository. It covers the automated verification checks that maintain skill integrity in CI, as well as the local installation scripts used to bridge code checkouts into agent environments. Detailed explanations for each topic are provided in dedicated child pages.

## Tests & CI Workflow

The repository relies on a Continuous Integration workflow defined in `.github/workflows/check-skills.yml` to enforce frontmatter validity, clean text encodings, and syntax correctness [.github/workflows/check-skills.yml:1-33](). This workflow runs automatically on every push and pull request against the main branch [.github/workflows/check-skills.yml:3-6]().

Key validation steps include executing `tests/frontmatter.mjs` to parse and validate `SKILL.md` frontmatter [.github/workflows/check-skills.yml:16-19](), running `tests/text-encoding.mjs` to ensure files maintain clean UTF-8 formatting without double encoding [.github/workflows/check-skills.yml:20-21](), and performing recursive Node `--check` syntax verification across all scripts and assets under `skills/taste-skill/scripts/` and `skills/taste-skill/assets/` [.github/workflows/check-skills.yml:22-33]().

For details, see [Tests & CI Workflow](#6.1).

### CI Workflow Architecture

```mermaid
graph TD
    A["Push to main / PR"] --> B["check-skills.yml"];
    B --> C["Setup Node.js 22"];
    C --> D["tests/frontmatter.mjs"];
    C --> E["tests/text-encoding.mjs"];
    C --> F["Node --check recursive scan"];
    D --> G{"SKILL.md Valid?"};
    E --> H{"UTF-8 Clean?"};
    F --> I{"Syntax OK?"};
    G -- "Yes" --> J["Workflow Success"];
    H -- "Yes" --> J;
    I -- "Yes" --> J;
    G -- "No" --> K["Workflow Failure"];
    H -- "No" --> K;
    I -- "No" --> K;

    subgraph "CI Pipeline"
        B
        C
        D
        E
        F
        G
        H
        I
    end
```
Sources:
- [.github/workflows/check-skills.yml:1-33]()

## install.sh & Local Development

Local development and environment setup are managed via `install.sh`, which symlinks the skill into supported agent skill directories such as Claude Code and Codex [install.sh:1-12](). Instead of copying files, the script establishes symbolic links so that modifications made in the local repository are immediately active [install.sh:4-6]().

The script detects platform specifics—such as Windows environments requiring directory junctions via `mklink //J`—and extracts install names dynamically via `install_name()` from the `SKILL.md` frontmatter [install.sh:19-27,70-77,90-92](). It supports flags like `--claude`, `--codex`, `--all-agents`, `--list`, and `--uninstall` to manage target links cleanly [install.sh:8-13,36-48]().

For details, see [install.sh & Local Development](#6.2).

### Local Symlinking Workflow

```mermaid
graph TD
    A["Developer Checkout"] --> B["install.sh"];
    B --> C["install_name() parses SKILL.md"];
    B --> D["make_link() / Windows Junction"];
    D --> E["~/.claude/skills/taste-skill"];
    D --> F["~/.codex/skills/taste-skill"];
    E --> G["Live symlink to skills/taste-skill/"];
    F --> G;

    subgraph "Local Workspace"
        A
        B
        C
        D
    end

    subgraph "Agent Integration"
        E
        F
        G
    end
```
Sources:
- [install.sh:1-181]()

---

# Page: Tests & CI Workflow

# Tests & CI Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-skills.yml](.github/workflows/check-skills.yml)

</details>



This page details the testing and Continuous Integration (CI) workflow for the `taste-skill` repository. The primary purpose of these checks is to ensure the quality, correct syntax, and UTF-8 encoding of the skill's components, frontmatter configurations, and runtime scripts. These tests are automatically executed on every push to the `main` branch and on every pull request, as defined in the GitHub Actions workflow [`.github/workflows/check-skills.yml:1-7`]().

## SKILL.md Frontmatter and Plugin Manifest Validation

The `tests/frontmatter.mjs` script validates the `SKILL.md` frontmatter and plugin manifests [.github/workflows/check-skills.yml:16-19](). This is crucial because coding agents like Claude Code and Codex parse `SKILL.md` frontmatter with a strict YAML parser, silently dropping skills that fail validation.

### Implementation Details

`tests/frontmatter.mjs` ensures:
1. **YAML Parsing**: Frontmatter blocks in `SKILL.md` are parsed successfully using a strict YAML parser (`yaml` package) [`.github/workflows/check-skills.yml:18-19`]().
2. **Field Validation**: Verifies required fields (such as `name` and `description`) and formatting constraints.
3. **Plugin Manifests**: Validates marketplace and plugin definitions (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, etc.) to ensure all referenced skill paths exist.

### Data Flow

```mermaid
graph TD
    A["Start CI Workflow"] --> B["Push or Pull Request"];
    B --> C["Checkout Repository"];
    C --> D["Setup Node.js 22"];
    D --> E["Install yaml@2.6.1"];
    E --> F["Run tests/frontmatter.mjs"];
    F --> G["Parse SKILL.md Frontmatter"];
    G --> H["Validate Plugin Manifests"];
    H --> I{"Validation Successful?"};
    I -- Yes --> J["Pass Frontmatter Check"];
    I -- No --> K["Fail CI Pipeline"];
```
**Diagram: Frontmatter and Manifest Validation Flow**

Sources:
* [.github/workflows/check-skills.yml:1-19]()

---

## Clean UTF-8 Text Encoding Validation

The `tests/text-encoding.mjs` script guarantees that all text files across the repository maintain clean UTF-8 encoding without double-encoding artifacts or invalid byte sequences [`.github/workflows/check-skills.yml:20-21]()`.

### Implementation Details

* Recursively scans tracked repository files.
* Checks byte sequences for valid UTF-8 compliance.
* Detects common editor artifacts or double-encoded UTF-8 characters, failing the check if non-compliant files are introduced.

Sources:
* [.github/workflows/check-skills.yml:20-21]()

---

## Recursive Node Syntax Validation

As part of the CI pipeline, a recursive JavaScript syntax check is performed across all script and asset directories [.github/workflows/check-skills.yml:22-33]().

### Implementation Details

The CI workflow executes an inline Node script that:
1. Recursively walks `skills/taste-skill/scripts` and `skills/taste-skill/assets` [.github/workflows/check-skills.yml:26-29]().
2. Identifies all JavaScript and module files matching `/\.(mjs|js)$/i` [.github/workflows/check-skills.yml:28]().
3. Invokes `node --check` via `execFileSync` on each discovered file to perform static syntax analysis without execution [.github/workflows/check-skills.yml:30-32]().

```mermaid
graph TD
    A["Start Script Syntax Check"] --> B["Walk skills/taste-skill/scripts and assets"];
    B --> C["Filter *.mjs and *.js files"];
    C --> D["Execute node --check on file"];
    D --> E{"Syntax Error Detected?"};
    E -- Yes --> F["Fail CI Pipeline with STDERR"];
    E -- No --> G["Pass Syntax Validation"];
```
**Diagram: Recursive Node Syntax Check Flow**

Sources:
* [.github/workflows/check-skills.yml:22-33]()

---

## CI Workflow (`.github/workflows/check-skills.yml`)

The complete Continuous Integration workflow is defined in `.github/workflows/check-skills.yml` and runs on `ubuntu-latest` utilizing Node.js version 22 [.github/workflows/check-skills.yml:8-15]().

```mermaid
graph TD
    A["Trigger: push or pull_request"] --> B["Job: check (ubuntu-latest)"];
    B --> C["actions/checkout@v4"];
    C --> D["actions/setup-node@v4 (Node 22)"];
    D --> E["Run tests/frontmatter.mjs"];
    E --> F["Run tests/text-encoding.mjs"];
    F --> G["Run Recursive node --check on scripts/ and assets/"];
    G --> H{"All Checks Pass?"};
    H -- Yes --> I["CI Workflow Success"];
    H -- No --> J["CI Workflow Failure"];
```
**Diagram: GitHub Actions CI Workflow**

Sources:
* [.github/workflows/check-skills.yml:1-33]()

---

# Page: install.sh & Local Development

# install.sh & Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [install.sh](install.sh)

</details>



This page details the local development workflow for the `taste-skill` repository, focusing on how `install.sh` facilitates iterating on agent skills without repeated installations, along with repository conventions like `.gitignore` and `.gitattributes`.

Sources: [install.sh:1-16](), [.gitignore:1-5](), [.gitattributes:1]()

## Symlinking Skills with `install.sh`

The `install.sh` script creates symbolic links from the local `taste-skill` repository into the skill directories of Claude Code, Codex, or other agent environments [install.sh:2-13](). Unlike copying packages via package managers, symlinking ensures that `git pull` or local code edits update the installed skills instantly in place.

### Usage

The script provides flags for target agents, filtering, listing, and unlinking:

* **Default Installation**: Links all repository skills into Claude Code's skill directory (`$HOME/.claude/skills`) [install.sh:8](), [install.sh:50]().
* **Targeting Agents**:
  * Codex: `./install.sh --codex` [install.sh:9]()
  * Both Claude Code and Codex: `./install.sh --all-agents` [install.sh:10]()
* **Targeting Specific Skills**: Pass install names (resolved from `SKILL.md` frontmatter) as arguments [install.sh:11](), [install.sh:70-77]():
  ```bash
  ./install.sh design-taste-frontend
  ```
* **Listing Skills**: Prints the mapping of install names to repository folders [install.sh:12](), [install.sh:138-141]():
  ```bash
  ./install.sh --list
  ```
* **Uninstallation**: Removes all symlinks pointing to the local repository from target directories [install.sh:13](), [install.sh:106-121]():
  ```bash
  ./install.sh --uninstall
  ```

Sources: [install.sh:1-48]()

### Implementation Details

The `install.sh` script executes the following operations:

1. **Platform & Argument Parsing**: Detects Windows environments (Git Bash, MSYS2, Cygwin) to handle symlinks via directory junctions (`cmd //c mklink //J`) if native symlinks are restricted, and parses target flags (`--claude`, `--codex`, `--all-agents`), operation modes (`--list`, `--uninstall`), and requested skill filters (`wanted`) [install.sh:19-48]().
2. **Skill Discovery**: Iterates through subdirectories under `skills/`, locating valid `SKILL.md` files [install.sh:126-129]().
3. **Install Name Resolution**: The `install_name` function extracts the `name:` field from the `SKILL.md` frontmatter, falling back to the directory name if absent [install.sh:70-77](), [install.sh:131-132]().
4. **Symlink and Junction Management**:
   * **`resolve_link`**: Resolves symlinks to absolute paths, correctly handling relative paths [install.sh:54-61]().
   * **`owned_by_repo`**: Verifies whether a target symlink resolves to a path inside `$SKILLS_DIR` [install.sh:63-68]().
   * **`make_link` / `remove_link`**: Handles creation and cleanup of Unix symlinks and Windows directory junctions robustly [install.sh:87-102]().

### Diagram: `install.sh` Workflow

```mermaid
graph TD
  Start["Start install.sh"] --> Parse["Parse Arguments"]
  Parse --> ModeCheck{"Check Mode"}
  
  ModeCheck -->|--uninstall| Uninstall["Uninstall Mode"]
  ModeCheck -->|--list| List["List Mode"]
  ModeCheck -->|Default / Install| Install["Install Mode"]

  Uninstall --> UnTarget["Iterate targets: ~/.claude/skills, ~/.codex/skills"]
  UnTarget --> UnLinks["Check symlinks in target dir"]
  UnLinks --> UnOwned{"owned_by_repo()?"}
  UnOwned -->|Yes| UnRemove["remove_link() & report"]
  UnOwned -->|No| UnSkip["Skip link"]

  List --> ListDisc["Discover SKILL.md in skills/"]
  ListDisc --> ListName["install_name() resolution"]
  ListName --> ListPrint["Print name -> folder mapping"]

  Install --> InstDisc["Discover SKILL.md in skills/"]
  InstDisc --> InstName["install_name() resolution"]
  InstName --> InstWants{"wants() matched?"}
  InstWants -->|No| InstDisc
  InstWants -->|Yes| InstTarget["Iterate target directories"]
  InstTarget --> InstCheck{"Existing link/file check"}
  InstCheck -->|Repo Symlink| InstRem["remove_link()"]
  InstCheck -->|External Symlink| InstErr1["Skip & Warn"]
  InstCheck -->|Real File/Dir| InstErr2["Skip & Warn"]
  InstRem --> InstMake["make_link() / Junction"]
  InstMake --> InstReport["Report linked success"]

  subgraph Helpers ["Core Helper Functions"]
      RL["resolve_link()"]
      OBR["owned_by_repo()"]
      IN["install_name()"]
      ML["make_link()"]
  end

  InstCheck -.-> OBR
  UnOwned -.-> OBR
  ListName -.-> IN
  InstName -.-> IN
  InstMake -.-> ML
```
Sources: [install.sh:1-181]()

## Local Development Workflow

The local developer workflow for iterating on the `taste-skill` codebase relies on direct repository checkout and symlinking:

1. **Clone Repository**:
   ```bash
   git clone https://github.com/Leonxlnx/taste-skill.git
   cd taste-skill
   ```
2. **Setup Symlinks**: Run `install.sh` to link skills into your target agent environment:
   ```bash
   ./install.sh --all-agents
   ```
3. **Iterate**: Edit skill documentation, scripts, assets, or libraries directly within `skills/taste-skill/`.
4. **Test**: Invoke the agent skill locally. Changes take effect immediately without requiring re-installation or copying.
5. **Sync**: Run `git pull` to receive upstream changes, which propagate automatically through the active symlinks.

Sources: [install.sh:4-13]()

## `.gitignore` and `.gitattributes` Conventions

### `.gitignore`

The repository excludes local execution outputs, build artifacts, and environment clutter:
* `.taste-skill/`: Local skill execution artifacts, history, and temporary check outputs [.gitignore:1]()
* `.taste-pro/`: Pro version workspace artifacts [.gitignore:2]()
* `node_modules/`: Installed npm dependencies [.gitignore:3]()
* `.DS_Store` and `Thumbs.db`: Operating system metadata files [.gitignore:4-5]()

Sources: [.gitignore:1-5]()

### `.gitattributes`

Enforces consistent line endings across collaborative environments:
* `*.sh text eol=lf`: Ensures all shell scripts maintain Unix LF line endings, avoiding execution failures on POSIX systems [.gitattributes:1]().

Sources: [.gitattributes:1]()

---

# Page: Examples, Branding & Credits

# Examples, Branding & Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/taste-skill-wordmark.png](assets/taste-skill-wordmark.png)
- [examples/v2/coffee-storefront.webp](examples/v2/coffee-storefront.webp)

</details>



This section provides an overview of the practical applications, reference outputs, repository branding, and asset attribution frameworks associated with the `taste-skill` codebase. These resources demonstrate the practical execution of the design system and manage visual and licensing provenance.

For deep-dive documentation on each topic, see the child pages:
- [Example Gallery](#7.1)
- [Asset Credits, Branding & Sponsors](#7.2)

---

## 7.1. Example Gallery

The repository maintains a set of high-fidelity reference implementations and interactive galleries under `examples/v2/` and various asset sub-directories. These files serve as the target quality standard and provide visual testbeds for components, shader effects, and creative moments. 

For details on specific implementations, screenshots, and interactive test benches, see [Example Gallery](#7.1).

**System Mapping: Natural Language to Example Artifacts**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_STORE[""Modern Coffee Storefront Concept""]
        NL_LAB[""Interactive Component Lab""]
    end

    subgraph "Code Entity Space"
        EX_SF["examples/v2/coffee-storefront.webp"]
        LAB_COMP["assets/components/_lab.html"]
        LAB_FX["assets/effects/gallery.html"]
    end

    NL_STORE --> EX_SF
    NL_LAB --> LAB_COMP
    NL_LAB --> LAB_FX
```
Sources: [examples/v2/coffee-storefront.webp:1](), [assets/taste-skill-wordmark.png:1]()

---

## 7.2. Asset Credits, Branding & Sponsors

The repository records media provenance, licensing metadata, and visual branding assets to maintain transparency and compliance for open-collection assets. Attribution records are tracked alongside project identity assets such as wordmarks and sponsor badging.

For details on licensing compliance, provenance files, and branding elements, see [Asset Credits, Branding & Sponsors](#7.2).

**System Mapping: Branding & Credits to Repository Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_CREDIT[""Media Provenance & Credits""]
        NL_BRAND[""Repository Branding & Wordmark""]
    end

    subgraph "Code Entity Space"
        CREDITS_MD["examples/v2/CREDITS.md"]
        WORDMARK_PNG["assets/taste-skill-wordmark.png"]
    end

    NL_CREDIT --> CREDITS_MD
    NL_BRAND --> WORDMARK_PNG
```
Sources: [assets/taste-skill-wordmark.png:1]()

---

# Page: Example Gallery

# Example Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/v2/coffee-questions.webp](examples/v2/coffee-questions.webp)
- [examples/v2/coffee-roast.webp](examples/v2/coffee-roast.webp)
- [examples/v2/coffee-storefront.webp](examples/v2/coffee-storefront.webp)
- [examples/v2/night-dates.webp](examples/v2/night-dates.webp)
- [skills/taste-skill/assets/components/_lab.html](skills/taste-skill/assets/components/_lab.html)

</details>



## Purpose and Scope

This section documents the visual benchmarks stored under `examples/v2/` and the interactive in-skill galleries and inspection labs (`components/_lab.html`, `effects/gallery.html`, `moments/gallery.html`, `ui/index.html`) provided in `skills/taste-skill/assets/`. These facilities enable developers and coding agents to inspect component behaviors, evaluate visual styles across multiple palettes, and browse shader effects, UI fragments, and creative moments.

Sources: `skills/taste-skill/assets/components/_lab.html` [1-96]()

---

## v2 Example Screenshots

The `examples/v2/` directory contains verified `.webp` captures demonstrating end-to-end design outputs generated by the skill pipeline. These files serve as regression and quality benchmarks for professional company website layouts.

### Coffee Storefront

**File:** `examples/v2/coffee-storefront.webp`

Demonstrates an e-commerce storefront pattern incorporating product imagery, structured grid cards, and clear typography hierarchy.

**Screenshot:**
![Coffee Storefront Example](examples/v2/coffee-storefront.webp)

Sources: `examples/v2/coffee-storefront.webp` [1-39]()

### Coffee Roast

**File:** `examples/v2/coffee-roast.webp`

Illustrates an editorial product-narrative layout emphasizing large-scale photography, clear spacing rules, and typographic contrast.

**Screenshot:**
![Coffee Roast Example](examples/v2/coffee-roast.webp)

Sources: `examples/v2/coffee-roast.webp` [1-51]()

### Coffee Questions

**File:** `examples/v2/coffee-questions.webp`

Shows a high-density documentation or FAQ layout, verifying the pipeline's handling of structured lists, typography scaling, and clean gutters.

**Screenshot:**
![Coffee Questions Example](examples/v2/coffee-questions.webp)

Sources: `examples/v2/coffee-questions.webp` [1-36]()

### Night Dates

**File:** `examples/v2/night-dates.webp`

Represents an atmospheric, immersive experiential service landing page, validating mood-based color palettes and layered imagery handling.

**Screenshot:**
![Night Dates Example](examples/v2/night-dates.webp)

Sources: `examples/v2/night-dates.webp` [1-39]()

---

## Component Lab Implementation (`_lab.html`)

The interactive test lab located at `skills/taste-skill/assets/components/_lab.html` permits isolated rendering of any `fx-*` component paired with arbitrary WebGL shader effects, studio render states, and colour palettes.

```mermaid
graph TD
    A["UserURLQuery (?c=&fx=&palette=&w=)"] --> B["_lab.html: URLSearchParams Parsing"]
    B --> C["PALETTES & PARTS Array Lookup"]
    C --> D["Dynamic CSS Variable Binding (--p-bg, --p-accent)"]
    D --> E["Dynamic DOM Injection (fetch component.html & component.js)"]
    E --> F["WebGL Concurrency Enforcement (fx.config.maxLive = 4 or 16)"]
    F --> G["Module Mount (mod.default(root))"]
```
Sources: `skills/taste-skill/assets/components/_lab.html` [1-96]()

### Lab Parameter Architecture

The lab reads URL search parameters to configure its runtime environment:

| Parameter | Code Entity / Target | Description |
| :--- | :--- | :--- |
| `c` | `PARTS` array `[skills/taste-skill/assets/components/_lab.html:32-32]()` | Selects the active component folder (e.g. `fx-chart`, `fx-feature-card`, `fx-globe`) |
| `fx` | `meta.effects` / `meta.objects` [skills/taste-skill/assets/components/_lab.html:58-59]() | Applies a specific background shader or 3D object render |
| `palette` | `PALETTES` dictionary [skills/taste-skill/assets/components/_lab.html:33-39]() | Injects CSS custom properties for background, ink, and accent colors |
| `w` | `#stage` element width [skills/taste-skill/assets/components/_lab.html:51-51]() | Constrains maximum stage width in pixels |
| `fallback` | `fx.config.forceFallback` [skills/taste-skill/assets/components/_lab.html:48-48]() | Forces static CSS fallback grounds instead of live WebGL contexts |

Sources: `skills/taste-skill/assets/components/_lab.html` [32-51]()

---

## Natural Language Space to Code Entity Mapping

The following diagram bridges user-facing inspection concepts to their exact underlying code files, module exports, and runtime parameters.

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        L1["Component Inspection Lab"]
        L2["Shader Effects Gallery"]
        L3["Creative Moments Library"]
        L4["UI Fragments Catalogue"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C1["skills/taste-skill/assets/components/_lab.html"]
        C2["skills/taste-skill/assets/effects/gallery.html"]
        C3["skills/taste-skill/assets/moments/gallery.html"]
        C4["skills/taste-skill/assets/ui/index.html"]
    end

    L1 --> C1
    L2 --> C2
    L3 --> C3
    L4 --> C4
```
Sources: `skills/taste-skill/assets/components/_lab.html` [1-96]()

---

## In-Skill Galleries & Libraries

In addition to `_lab.html`, the asset sub-libraries provide browser-based galleries to review component variants, fragment collections, shader variations, and moment triggers:

*   **Effects Gallery (`assets/effects/gallery.html`)**: Interactive showcase of all WebGL shaders (`ascii-shade`, `aurora-curtains`, `bayer-dither`, `caustics`, etc.) with real-time parameter tweaking.
*   **Moments Gallery (`assets/moments/gallery.html`)**: Demonstrates scroll-driven and entrance animations (`counter-rolls`, `liquid-type`, `pinned-chapters`, `word-rotate`).
*   **UI Index (`assets/ui/index.html`)**: Catalogues lit feature cards, terminal runs, diff reviews, and pipeline boards.

Sources: `skills/taste-skill/assets/components/_lab.html` [1-4]()

---

# Page: Asset Credits, Branding & Sponsors

# Asset Credits, Branding & Sponsors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/readme-tastecode.webp](assets/readme-tastecode.webp)
- [assets/sponsors/imgly-logo.svg](assets/sponsors/imgly-logo.svg)
- [assets/sponsors/kimi-icon.png](assets/sponsors/kimi-icon.png)
- [assets/sponsors/reactbits-icon-dark.svg](assets/sponsors/reactbits-icon-dark.svg)
- [assets/sponsors/vercel-logo.svg](assets/sponsors/vercel-logo.svg)
- [assets/taste-skill-wordmark-dark.png](assets/taste-skill-wordmark-dark.png)
- [assets/taste-skill-wordmark.png](assets/taste-skill-wordmark.png)
- [assets/vercel-oss-program-badge.svg](assets/vercel-oss-program-badge.svg)
- [examples/v2/CREDITS.md](examples/v2/CREDITS.md)

</details>



This page details how the `taste-skill` codebase manages media provenance for its example outputs via `examples/v2/CREDITS.md`, enforces licensing obligations for open-collection assets, and structures its visual identity through repository wordmarks, README screenshots, the Vercel OSS badge, and partner/sponsor logos under `assets/`.

---

## 1. Media Provenance in Example Outputs

The `taste-skill` repository generates fully realized example web pages incorporating archival and real-world media. To maintain compliance and transparency, media provenance is explicitly recorded for each example project [examples/v2/CREDITS.md:1-4]().

When example pages such as *Nachtschicht*, *Bohne & Söhne*, or *Atelier Nord* are rendered, their visual assets are cataloged in `examples/v2/CREDITS.md` [examples/v2/CREDITS.md:7-40](). Each entry documents:
* The asset title or description (e.g., `"2020-01-20-Helios-Leuchtturm-"`) [examples/v2/CREDITS.md:9]()
* The original creator [examples/v2/CREDITS.md:9]()
* The applicable license (e.g., `CC BY-SA 4.0`, `public domain`) [examples/v2/CREDITS.md:9-11]()
* The source platform (`via Wikimedia Commons`, `Flickr`) [examples/v2/CREDITS.md:9-47]()
* The direct target URL and asset classification (`[photograph]`, `[film]`) [examples/v2/CREDITS.md:9-18]()

Sources:
* [examples/v2/CREDITS.md:1-53]()

---

## 2. Open-Collection Sourcing & Licensing Obligations

Assets utilized across the repository and generated outputs are derived from verified open collections (such as Wikimedia Commons, Openverse, and public-domain museum archives). 

### Licensing Constraints
* **Attribution-Required Licenses**: Licenses like `CC BY 4.0` and `CC BY-SA 4.0` mandate clear creator attribution and link-back references, handled programmatically or documented statically in `CREDITS.md` [examples/v2/CREDITS.md:9-16]().
* **Public Domain / CC0**: Assets marked as public domain or `CC0` do not legally require attribution, though provenance is still preserved for editorial completeness and auditability [examples/v2/CREDITS.md:11-13]().

```mermaid
graph TD
    "NaturalLanguageQuery" -->|"--source commons --license cc-by-sa"| "scripts_assets_mjs"
    "scripts_assets_mjs" -->|"--get <ref>"| "ExternalArchiveAPI"
    ExternalArchiveAPI -->|"RawAssetMetadata"| "AssetPipelineFilter"
    AssetPipelineFilter -->|"ValidatedAsset"| "examples_v2_CREDITS_md"
    examples_v2_CREDITS_md -->|"HumanReadableAttribution"| "ExampleOutputPage"
```
*Diagram: Natural Language Space to Code Entity Space — Asset Provenance Pipeline*  
Sources:
* [examples/v2/CREDITS.md:1-53]()

Sources:
* [examples/v2/CREDITS.md:1-53]()

---

## 3. Repository Branding & Readme Visuals

The root `assets/` directory houses the core visual identity and branding markers for the `taste-skill` repository:

* **Wordmarks**: `assets/taste-skill-wordmark.png` and `assets/taste-skill-wordmark-dark.png` provide high-resolution branding headers tailored for light and dark contexts.
* **Documentation Previews**: `assets/readme-tastecode.webp` serves as the primary WebP-compressed screenshot asset embedded within the main `README.md` to demonstrate the skill's code generation aesthetics.

Sources:
* [assets/readme-tastecode.webp:1-35]()
* [assets/taste-skill-wordmark-dark.png:1-68]()
* [assets/taste-skill-wordmark.png:1-28]()

---

## 4. Sponsors & Program Badges

The repository incorporates official partner logos, open-source program acknowledgments, and sponsor badges under `assets/sponsors/` and the project root. These visual elements are integrated into documentation and promotional materials.

### Key Sponsor & Program Assets
* **Vercel OSS Program**: `assets/vercel-oss-program-badge.svg` [assets/vercel-oss-program-badge.svg:1-26]()
* **Vercel Logo**: `assets/sponsors/vercel-logo.svg` [assets/sponsors/vercel-logo.svg:1-4]()
* **IMG.LY Logo**: `assets/sponsors/imgly-logo.svg` [assets/sponsors/imgly-logo.svg:1-7]()
* **Kimi Icon**: `assets/sponsors/kimi-icon.png` [assets/sponsors/kimi-icon.png:1-4]()
* **ReactBits Icon**: `assets/sponsors/reactbits-icon-dark.svg` [assets/sponsors/reactbits-icon-dark.svg:1-5]()

```mermaid
graph TD
    "ProjectBrandingSpace" -->|"RootWordmarks"| RootAssets["assets_taste_skill_wordmark_png"]
    "ProjectBrandingSpace" -->|"DocumentationVisuals"| ReadmeAsset["assets_readme_tastecode_webp"]
    "EcosystemBadges" -->|"OpenSourceGrant"| VercelBadge["assets_vercel_oss_program_badge_svg"]
    "SponsorIntegrations" -->|"PartnerLogos"| ImglyLogo["assets_sponsors_imgly_logo_svg"]
    "SponsorIntegrations" -->|"PartnerLogos"| VercelLogo["assets_sponsors_vercel_logo_svg"]
    "SponsorIntegrations" -->|"PartnerLogos"| ReactbitsIcon["assets_sponsors_reactbits_icon_dark_svg"]
```
*Diagram: Natural Language Space to Code Entity Space — Branding and Sponsor Asset Hierarchy*  
Sources:
* [assets/readme-tastecode.webp:1-35]()
* [assets/sponsors/imgly-logo.svg:1-7]()
* [assets/sponsors/reactbits-icon-dark.svg:1-5]()
* [assets/sponsors/vercel-logo.svg:1-4]()
* [assets/taste-skill-wordmark.png:1-28]()
* [assets/vercel-oss-program-badge.svg:1-26]()

Sources:
* [assets/sponsors/imgly-logo.svg:1-7]()
* [assets/sponsors/reactbits-icon-dark.svg:1-5]()
* [assets/sponsors/vercel-logo.svg:1-4]()
* [assets/taste-skill-wordmark.png:1-28]()
* [assets/vercel-oss-program-badge.svg:1-26]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



This glossary defines the codebase-specific terms, architectural patterns, design standards, and domain-specific jargon used across the `taste-skill` repository. It serves as a comprehensive technical reference for developers and AI agents implementing the "Taste Standard" in `tasteskill 2.5.0`.

Sources: [CHANGELOG.md:1-27](), [skills/taste-skill/SKILL.md:1-12]()

---

## 1. Core Concepts & Directives

### Slop & Tells
*   **slop**: Generic, uninspired, predictable, or AI-generated UI patterns that lack human-authored design nuance. `taste-skill` is explicitly built to eliminate slop by enforcing strict layout, typography, and content constraints [README.md:61-62]().
*   **tells**: Specific design patterns or visual clichés that betray AI generation (e.g., em-dashes `—` in copy, pure black backgrounds, generic section numbering eyebrows like `01 / FEATURES`, monospace labels, or unmotivated gradients). The consistency checker flags these automatically [CHANGELOG.md:18](), [skills/taste-skill/SKILL.md:1-12]().

### Architectural Standards
*   **house rules**: The nine non-negotiable architectural mandates defined in `SKILL.md` (e.g., no image captions, never an empty ground, one section per screen, equal edges, hover micro-animations, real photographs, real full-colour icons, effect restrictions, and sanitized address/contact rules) [skills/taste-skill/SKILL.md:23-47]().
*   **one page system**: The shared foundational architecture (`starter.html`, `system.css`, `system.js`, and `assets/layout/`) that every build originates from, ensuring structural consistency instead of open-ended layout generation [CHANGELOG.md:13](), [README.md:123-126]().
*   **one section per screen**: The layout contract requiring the hero to fill the first screen alone, and every subsequent body section and `footer.closing` to occupy exactly one or two full screens at `1440x900` without neighbour tiles peeking in [CHANGELOG.md:13](), [skills/taste-skill/SKILL.md:29-31]().
*   **equal edges**: The strict constraint ensuring left and right content margins align uniformly across every section on the page [CHANGELOG.md:13](), [skills/taste-skill/SKILL.md:32-32]().

### Classification Taxonomy
*   **business kind**: The core classification of the client's commercial domain (`software`, `gaming`, `tech`, `product`, `service`, or `place`) which drives the routing, layout plans, and feature availability [skills/taste-skill/SKILL.md:48-64]().
*   **page type**: The semantic classification declared on `<html data-type>` and `<meta name="page-type">` (e.g., `software`, `product`, `service`, `place`) used by dealer scripts and validators [skills/taste-skill/SKILL.md:50-54]().
*   **site-kind**: The broader technical site category declared via `<meta name="site-kind">` (either `software`, `gaming`, `tech`, or `other`), which dictates whether shader grounds, advanced WebGL effects, and scroll scenes are permitted [CHANGELOG.md:14](), [skills/taste-skill/SKILL.md:50-54]().

### Diagram: Natural Language Space to Code Entity Space (Business Kind & Routing)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Prompt["User Prompt: 'Build a boutique coffee shop website'"]
        Inference["Inference: Business is local, physical store"]
    end

    subgraph "CodeEntitySpace"
        BK["business-kind: place"]
        MetaDecl["HTML Meta: data-type='place', site-kind='other'"]
        Dealer["Dealer Execution: scripts/start.mjs --page place"]
        Rules["Constraint Enforcement: Zero WebGL, Zero Shaders, Photographs Lead"]

        BK --> MetaDecl
        MetaDecl --> Dealer
        Dealer --> Rules
    end

    Prompt --> Inference
    Inference --> BK
```
Sources: [CHANGELOG.md:13-14](), [skills/taste-skill/SKILL.md:48-71]()

---

## 2. Engine & Mechanics

### Generation & Dealing
*   **dealing**: The automated programmatic selection and assignment of design tokens, palettes, typography pairings, hero layouts, grounds, and moments by CLI scripts (such as `scripts/start.mjs` and `assets/layout/deal.mjs`) [CHANGELOG.md:13](), [CHANGELOG.md:17]().
*   **hero layout**: One of the eleven tested hero configurations (`split`, `centred`, `product`, `photo`, `place`, `collage`, `editorial`, `word`, `film`, `statement`, `triptych`) dealt into the hero section and verified against max-headline stress tests [CHANGELOG.md:13]().

### Visual Assets & Grounds
*   **ground**: The background surface or canvas styling beneath content. `assets/backgrounds/` provides contrast-verified CSS grounds, governed by the rule that an empty ground is never shipped [CHANGELOG.md:17](), [skills/taste-skill/SKILL.md:29-29]().
*   **effect**: A WebGL or advanced CSS shader background (e.g., `ascii-shade`, `aurora-curtains`, `caustics`) sourced from `assets/effects/`. Restricted strictly to tech, gaming, and software pages under a strict WebGL context cap [CHANGELOG.md:14]().
*   **moment**: A micro-interaction or scroll-driven animation module (e.g., `headline-arrives`, `counter-rolls`, `cursor-spotlight`) managed by `assets/moments/` and dealt per page kind [CHANGELOG.md:14](), [CHANGELOG.md:17]().
*   **scene**: A complex, pinned GSAP ScrollTrigger stage (e.g., `descend-through-weather`, `fly-into-the-shape`, `powers-of-ten-pullback`) housed under `assets/scenes/` for award-site visual narratives [CHANGELOG.md:14]().
*   **object/product render**: A studio still or 3D render generated from a JSON parts spec (`assets/objects/product-render`) used as a primary visual when a physical hardware product lacks photographs [CHANGELOG.md:19]().
*   **app-frame**: A full-width software interface container (`assets/ui/`) featuring an app window with a list pane and active view (e.g., diff reviews, inbox threads) used on software pages [CHANGELOG.md:22]().

Sources: [CHANGELOG.md:13-22](), [skills/taste-skill/SKILL.md:48-71]()

---

## 3. Components & UI Elements

### Component Architecture
*   **fx component**: An interactive modular widget (`assets/components/`) such as an avatar, band, bars, chart, feature card, globe, headline, icon tiles, logos, map, pricing, or tabs, each containing its own component markup, styling, and metadata [CHANGELOG.md:15]().
*   **UI fragment**: A real product interface mockup (`assets/ui/`) representing functional software widgets (chat streams, diff reviews, pipeline boards, terminal runs, calendars) [CHANGELOG.md:15]().
*   **lit feature card**: A structured container panel (`assets/ui/cards.css`, `assets/ui/ui.js`) used to stage UI fragments with clean borders, headers, and micro-interactions [CHANGELOG.md:15]().

Sources: [CHANGELOG.md:15]()

---

## 4. Verification & Runtime Configuration

### Quality Assurance & Auditing
*   **consistency check FAIL/WARN/PASS**: The binary and graded outcomes produced by `scripts/consistency.mjs`, which runs over 100 headless Chrome checks across viewports `1440`, `1024`, `820`, `768`, and `390` to audit visual emptiness, GLSL syntax, WCAG contrast, grid alignment, and rule compliance [CHANGELOG.md:18]().
*   **WebGL context cap**: The hard architectural limit capping active WebGL contexts at a maximum of four simultaneously across a page to prevent browser context exhaustion [CHANGELOG.md:14]().
*   **reduced motion**: The accessibility fallback state where complex animations, scroll scenes, and shader loops are disabled or degraded to simple colour transitions in compliance with `prefers-reduced-motion` [CHANGELOG.md:14](), [CHANGELOG.md:23]().

### Distribution & Metadata
*   **install name**: The unique identifier (`design-taste-frontend`) used by agent package managers (`npx skills add`, Claude Code, and Codex plugin marketplaces) to reference and install the skill [README.md:81](), [README.md:95]().
*   **skill frontmatter**: The YAML block at the top of `SKILL.md` defining the skill name, description, and operational boundaries for coding agents [skills/taste-skill/SKILL.md:1-12]().

### Diagram: Verification Pipeline (`consistency.mjs`)
```mermaid
graph TD
    subgraph "ExecutionSpace"
    LocalServer["Local HTTP Server"]
    HeadlessChrome["Headless Chrome (CDP)"]
    Auditor["scripts/consistency.mjs"]
    end

    subgraph "EvaluationSpace"
    Viewports["Viewports: 1440, 1024, 820, 768, 390"]
    Checks["100+ Audits: Emptiness, GLSL, Contrast, Grid, Edges"]
    Result{{"Outcome"}}
    end

    subgraph "ReportSpace"
    PASS["PASS: Zero Violations"]
    WARN["WARN: Non-Critical Flag"]
    FAIL["FAIL: Build Rejected / Exit 1"]
    end

    LocalServer --> HeadlessChrome
    HeadlessChrome --> Auditor
    Auditor --> Viewports
    Viewports --> Checks
    Checks --> Result
    Result --> PASS
    Result --> WARN
    Result --> FAIL
```
Sources: [CHANGELOG.md:18]()

---

## Summary Glossary Table

| Term | Category | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **slop** | Core Concept | Generic, predictable AI-generated UI patterns. | [README.md:61-62]() |
| **tells** | Core Concept | Visual markers betraying AI generation (em-dashes, pure black, `01` eyebrows). | [skills/taste-skill/SKILL.md:1-12]() |
| **house rules** | Core Concept | The nine non-negotiable architectural mandates in `SKILL.md`. | [skills/taste-skill/SKILL.md:23-47]() |
| **business kind** | Taxonomy | Commercial domain classification (`software`, `gaming`, `tech`, `product`, `service`, `place`). | [skills/taste-skill/SKILL.md:48-64]() |
| **page type** | Taxonomy | Semantic classification declared on `<html data-type>` and meta tags. | [skills/taste-skill/SKILL.md:50-54]() |
| **site-kind** | Taxonomy | Technical site category determining effect eligibility (`software`, `gaming`, `tech`, `other`). | [skills/taste-skill/SKILL.md:50-54]() |
| **one page system** | Architecture | Shared foundation (`starter.html`, `system.css`, `system.js`) for all builds. | [CHANGELOG.md:13]() |
| **one section per screen** | Layout Contract | Hero on first screen; sections exactly 1–2 screens tall at `1440x900`. | [skills/taste-skill/SKILL.md:29-31]() |
| **equal edges** | Layout Contract | Uniform left and right content margins across all page sections. | [skills/taste-skill/SKILL.md:32-32]() |
| **dealing** | Engine | Programmatic assignment of tokens, palettes, fonts, and layouts by CLI scripts. | [CHANGELOG.md:13](), [CHANGELOG.md:17]() |
| **hero layout** | Engine | One of eleven tested hero configurations (`split`, `centred`, `product`, etc.). | [CHANGELOG.md:13]() |
| **ground** | Visual Asset | Contrast-verified background surface beneath content (`assets/backgrounds/`). | [CHANGELOG.md:17]() |
| **effect** | Engine | WebGL/CSS shader background restricted to tech/gaming/software pages. | [CHANGELOG.md:14]() |
| **moment** | Engine | Micro-interaction or scroll-driven animation module (`assets/moments/`). | [CHANGELOG.md:14]() |
| **scene** | Engine | Pinned GSAP ScrollTrigger stage for award-site visual narratives (`assets/scenes/`). | [CHANGELOG.md:14]() |
| **object/product render** | Visual Asset | Studio still or 3D render generated from JSON parts spec (`assets/objects/`). | [CHANGELOG.md:19]() |
| **app-frame** | Architecture | Full-width software interface container with list pane and active view. | [CHANGELOG.md:22]() |
| **fx component** | Component | Modular interactive widget (`assets/components/`) with markup, CSS, and JS. | [CHANGELOG.md:15]() |
| **UI fragment** | Component | Real product interface mockup (`assets/ui/`) representing functional software widgets. | [CHANGELOG.md:15]() |
| **lit feature card** | Component | Structured container panel (`assets/ui/cards.css`) staging UI fragments. | [CHANGELOG.md:15]() |
| **consistency check** | Verification | Automated headless browser audit (`scripts/consistency.mjs`) enforcing 100+ rules. | [CHANGELOG.md:18]() |
| **WebGL context cap** | Runtime | Hard architectural limit capping active WebGL contexts at four simultaneously. | [CHANGELOG.md:14]() |
| **reduced motion** | Accessibility | Fallback state degrading complex animations and shaders under `prefers-reduced-motion`. | [CHANGELOG.md:14](), [CHANGELOG.md:23]() |
| **install name** | Distribution | Unique identifier (`design-taste-frontend`) for agent package manager installations. | [README.md:81]() |
| **skill frontmatter** | Distribution | YAML configuration block at the top of `SKILL.md` defining agent instructions. | [skills/taste-skill/SKILL.md:1-12]() |

Sources: [README.md:61-81](), [CHANGELOG.md:13-23](), [skills/taste-skill/SKILL.md:1-64]()