# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- NOTICE
- README.md
- README_ZH.md

</details>



`screenwriting-skills` is a collection of 26 agent skills distilled from 47 craft books and 23 published scripts, scores, and plays (spanning Chinese, American, British, Japanese, and Korean traditions) [README.md:1-5](). It is packaged as a dual-runtime plugin for **Claude Code** and **OpenAI Codex** adhering to the open `agentskills.io` standard [README.md:5-7](). 

The repository provides a structured, multi-layer framework for dramaturgy, television series production, traditional Chinese opera (banqiang and qupai systems), regional methodologies, and master corpora analysis. Because the core instruction set is shared between platforms, installing the plugin once makes all 26 skills natively available to both agent runtimes without duplication [README.md:7-8]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["User Query / Prompt"]
        Intent["Screenwriting Task Intent"]
    end

    subgraph "CodeEntitySpace"
        PluginDir["plugins/screenwriting/"]
        SkillsDir["plugins/screenwriting/skills/"]
        Workflow["sw-workflow"]
        Layer1["Layer 1: General Dramaturgy\n(sw-story-structure, sw-dialogue, etc.)"]
        Layer2["Layer 2: Medium Layer\n(sw-series-structure, sw-chinese-opera-banqiang, etc.)"]
        Layer3["Layer 3: Tradition & Trade\n(sw-chinese-series-practice, etc.)"]
        Layer4["Layer 4: Master Corpora\n(chekhov-dramaturgy, ozu-screenplay-style)"]
    end

    UserQuery --> Intent
    Intent --> PluginDir
    PluginDir --> SkillsDir
    SkillsDir --> Workflow
    Workflow --> Layer1
    Workflow --> Layer2
    Workflow --> Layer3
    Workflow --> Layer4

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [README.md:1-116](), [README_ZH.md:1-116]()

---

## Four-Layer Architecture

The 26 skills are organized into four distinct architectural layers [README.md:106-116](). Feature film projects utilize layers 1, 3, and 4, while series or stage works incorporate layer 2 to substitute film-specific structural units with medium-specific mechanics [README.md:108-109]().

```mermaid
graph TD
    subgraph "CodeEntitySpace_Layers"
        L1["Layer 1: General Dramaturgy\n(sw-premise-theme, sw-story-structure,\nsw-character-conflict, sw-dialogue,\nsw-scene-craft, sw-format-adaptation,\nsw-truby-anatomy, sw-genre-anatomy)"]
        L2["Layer 2: Medium Layer\n(sw-series-structure, sw-series-engine-bible,\nsw-writers-room, sw-sitcom-comedy,\nsw-chinese-opera-banqiang, sw-chinese-opera-qupai)"]
        L3["Layer 3: Tradition & Trade\n(sw-american-case-studies, sw-japanese-screenwriting,\nsw-korean-french-screenwriting,\nsw-chinese-series-practice, sw-industry-business)"]
        L4["Layer 4: Master Corpora\n(chekhov-dramaturgy, ozu-screenplay-style,\nsuccession-series-writing, sw-series-case-studies)"]
    end

    L1 --> L2
    L2 --> L3
    L3 --> L4

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [README.md:106-116](), [README_ZH.md:106-116]()

- **Layer 1 — General Dramaturgy:** Medium-agnostic craft foundations covering premise, theme, story structure, character development, conflict, dialogue, scene construction, formatting, Truby's organic story anatomy, and genre mechanics [README.md:111]().
- **Layer 2 — Medium Layer:** Medium-specific architectures for television series, half-hour comedies, writers' rooms, and traditional Chinese stage forms (the *Banqiang* and *Qupai* operatic systems, complete with case libraries) [README.md:112-113]().
- **Layer 3 — Tradition and Trade:** Regional writing paradigms (American, Japanese, Korean-French, and Mainland Chinese series production) alongside industry and business frameworks [README.md:114]().
- **Layer 4 — Master Corpora:** Author- and text-specific parsing skills derived from primary sources, including Chekhov, Ozu, *Succession*, and Asian series reference libraries [README.md:115]().

---

## 1.1. Installation and Invocation

For complete details on marketplace distribution, personal/project-level install paths for Claude Code (`~/.claude/skills`) and Codex (`~/.agents/skills`), and execution syntax (`/screenwriting:sw-dialogue`, `$sw-story-structure`), see the child page **Installation and Invocation** (TODO: link to child page).

Sources: [README.md:11-72](), [README_ZH.md:11-72]()

---

## 1.2. Multilingual Design and Terminology Anchoring

For details regarding the single Chinese source tree policy, runtime output-language matching, terminology mapping via `terms.md`, and the localized README family (`EN`, `ZH`, `JA`, `KO`, `FR`), see the child page **Multilingual Design and Terminology Anchoring** (TODO: link to child page).

Sources: [README.md:89-105](), [README_ZH.md:89-105]()

---

# Page: Installation and Invocation

# Installation and Invocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .agents/plugins/marketplace.json
- .claude-plugin/marketplace.json
- README.md
- README_FR.md

</details>



## Purpose and Scope
This page details the installation pathways, marketplace configurations, and invocation mechanics for deploying the 26 screenwriting agent skills across supported agent runtimes: **Claude Code** and **OpenAI Codex**. It covers global/personal directories (`~/.claude/skills`, `~/.agents/skills`), project-local deployments, marketplace registry manifests, and runtime invocation syntaxes (`/screenwriting:<skill>` and `$sw-story-structure`).

Sources: `README.md:1-72`, `.claude-plugin/marketplace.json:1-16`, `.agents/plugins/marketplace.json:1-21`

---

## 1. Marketplace and Manual Installation Pathways

The codebase is packaged to support zero-duplication distribution via open plugin standards (`agentskills.io`). Both runtimes point to the shared `./plugins/screenwriting` core [README.md:5-7]().

### Claude Code Installation Paths
Claude Code supports marketplace registry addition, global personal deployment, and project-local scoping:
- **Marketplace Registry**: Registered via `.claude-plugin/marketplace.json` [README.md:15-20]().
- **Global Personal**: Files are synced to `~/.claude/skills/` [README.md:26-29]().
- **Project-Local**: Files are copied to `.claude/skills/` within a specific repository workspace [README.md:31-36]().

### Codex Installation Paths
Codex relies on `.agents/plugins/marketplace.json` for marketplace integrations and targets `.agents/skills` for filesystem deployments [README.md:42-67]().
- **Global Personal**: Files are synced to `~/.agents/skills/` [README.md:55-60]().
- **Project-Local**: Files are populated under `.agents/skills/` [README.md:62-67]().

Sources: `README.md:11-72`, `.claude-plugin/marketplace.json:1-17`, `.agents/plugins/marketplace.json:1-21`

### Diagram: Natural Language Invocation to Plugin Manifest Resolution
This diagram bridges Natural Language Space requests to the underlying Code Entity Space manifested by `marketplace.json` and skill execution structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User types: 'Break my 12-episode series into acts'"]
        NL2["User queries: '/screenwriting:sw-dialogue'"]
    end

    subgraph "Code Entity Space"
        CP[.claude-plugin/marketplace.json]
        AP[.agents/plugins/marketplace.json]
        SP[plugins/screenwriting/skills]
        SK[SKILL.md]
        
        CP -->|points to| SP
        AP -->|points to| SP
        SP -->|contains directory| SK
    end

    NL1 -->|triggers runtime resolver| SP
    NL2 -->|executes command target| SK
```
Sources: `README.md:11-72`, `.claude-plugin/marketplace.json:1-17`, `.agents/plugins/marketplace.json:1-21`

---

## 2. Agent Runtimes and Skill Invocation Syntax

Once installed, skills are automatically loaded or explicitly invoked using environment-specific prefix patterns.

| Runtime | Marketplace Install Command | Explicit Invocation Syntax | Listing Command |
|---|---|---|---|
| **Claude Code** | `/plugin marketplace add jtydhr88/screenwriting-skills` <br> `/plugin install screenwriting@screenwriting-skills` [README.md:17-20]() | `/screenwriting:sw-dialogue` [README.md:22]() | `/skills` [README.md:40]() |
| **Codex** | `codex plugin marketplace add jtydhr88/screenwriting-skills` [README.md:47]() | `$sw-story-structure` [README.md:71]() | `/skills` [README.md:71]() |

Sources: `README.md:11-72`

### Diagram: Environment Deployment and Skill Directory Mapping
This diagram maps deployment commands from the user environment down to target system directories (`~/.claude/skills` and `~/.agents/skills`).

```mermaid
graph TD
    subgraph "User Environment Space"
        CMD1["git clone https://github.com/jtydhr88/screenwriting-skills.git"]
        CMD2["cp -r plugins/screenwriting/skills/*"]
    end

    subgraph "System Directory Space"
        CC["~/.claude/skills/"]
        PC[".claude/skills/"]
        AC["~/.agents/skills/"]
        PA[".agents/skills/"]
        
        SKL["SKILL.md files"]
        
        CC --> SKL
        PC --> SKL
        AC --> SKL
        PA --> SKL
    end

    CMD1 --> CMD2
    CMD2 -->|Global Target| CC
    CMD2 -->|Project Target| PC
    CMD2 -->|Codex Global| AC
    CMD2 -->|Codex Project| PA
```
Sources: `README.md:11-72`, `.agents/plugins/marketplace.json:1-21`

---

# Page: Multilingual Design and Terminology Anchoring

# Multilingual Design and Terminology Anchoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README_FR.md
- README_JA.md
- README_KO.md
- plugins/screenwriting/skills/sw-workflow/terms.md

</details>



## Purpose and Scope

This page documents the multilingual architecture and vocabulary management strategy of `screenwriting-skills`. It details the single Chinese source tree policy, the mechanics of runtime output-language matching, the role of `plugins/screenwriting/skills/sw-workflow/terms.md` as a cross-lingual terminology anchor, and the structural separation between localized README files (`README.md`, `README_ZH.md`, `README_JA.md`, `README_KO.md`, `README_FR.md`) and centralized execution files.

Sources: `README_FR.md:1-85` [README_FR.md](), `plugins/screenwriting/skills/sw-workflow/terms.md:1-15` [plugins/screenwriting/skills/sw-workflow/terms.md]()

---

## Single Chinese Source Tree Policy

The codebase enforces a single-source policy: all core skill instruction files (`SKILL.md` and `reference.md`) are authored and maintained exclusively in Chinese within `plugins/screenwriting/skills/`. 

Historically, an experimental English parallel plugin (`screenwriting-en`) was proposed, implemented, and merged following GitHub Issue [#3](https://github.com/jtydhr88/screenwriting-skills/issues/3). However, it was subsequently removed. The rationale governs all languages: maintaining parallel source trees across five languages (English, Chinese, Japanese, Korean, French) requires synchronizing over 230 files that inevitably drift apart with no automated mechanism to detect staleness. While translation cost is low, accepting a second language fork destroys the principled boundary against infinite maintenance proliferation.

```mermaid
graph TD
    UserQuery["UserQueryLanguage"] --> AgentRuntime["AgentRuntimeEngine"]
    AgentRuntime --> SingleSource["SingleSourceTree(plugins/screenwriting/skills/)"]
    SingleSource --> TermsAnchor["TerminologyAnchor(sw-workflow/terms.md)"]
    TermsAnchor --> OutputGeneration["LocalizedRuntimeOutput"]

    sub-graph NaturalLanguageSpace
        UserQuery
        OutputGeneration
    end

    sub-graph CodeEntitySpace
        SingleSource
        TermsAnchor
    end
```

Sources: `README_FR.md:65-81` [README_FR.md](), `README_JA.md:65-81` [README_JA.md](), `README_KO.md:65-81` [README_KO.md]()

---

## Runtime Output-Language Matching

Because the skill definitions reside in a single source tree, language translation and adaptation are deferred entirely to agent runtime execution:

1. **Prompt-to-Output Matching**: The agent matches its response language to the language of the user's input prompt (e.g., prompting in French yields French output, prompting in Japanese yields Japanese output) without separate installation profiles or configuration flags.
2. **Domain Script Preservation**: When discussing specific scripts (e.g., analyzing a Chinese television script or an English screenplay), the underlying script text retains its native domain language while the conversational wrapper adapts to the user's query language.

Sources: `README_FR.md:65-77` [README_FR.md](), `README_JA.md:65-77` [README_JA.md](), `README_KO.md:65-77` [README_KO.md]()

---

## Terminology Anchoring via `terms.md`

Screenwriting craft vocabulary originates largely from English terminology (`logline`, `act out`, `beat sheet`, `showrunner`, `staff writer`). Translated Chinese literature often introduces divergent local translations (e.g., 计程绳, 出幕, 节拍表, 剧目管理人, 试用編劇). 

The file `plugins/screenwriting/skills/sw-workflow/terms.md` acts as the cross-lingual infrastructure that maps Chinese source constructs back to their original English terms.

```mermaid
graph TD
    DomainConcept["DomainConcept(e.g. ActOut)"] --> TermsFile["plugins/screenwriting/skills/sw-workflow/terms.md"]
    TermsFile --> EnglishOriginal["OriginalEnglishTerm(act out)"]
    TermsFile --> ChineseUsage["LibraryChineseUsage(出幕)"]
    TermsFile --> LocalizedGloss["NativeGlossWithoutEquivalent(戏眼 / 柱 / ト書き)"]

    sub-graph NaturalLanguageSpace
        DomainConcept
        EnglishOriginal
        ChineseUsage
        LocalizedGloss
    end

    sub-graph CodeEntitySpace
        TermsFile
    end
```

### Execution Rules for Agents

According to `plugins/screenwriting/skills/sw-workflow/terms.md`, agent execution follows strict guidelines:
- **Output Language Binding**: The agent responds in the language requested by the user.
- **Term Re-Anchoring**: When outputting non-Chinese text, concepts must use their original English terms as defined in the first column of `terms.md` rather than literal back-translations.
- **Un-equivalent Native Terms**: Terms without direct English equivalents (such as `戏眼`, `扣子`, Japanese `柱` and `ト書き`, or operatic `板腔体`) are preserved in their original form and appended with a standardized explanatory gloss.

Sources: `plugins/screenwriting/skills/sw-workflow/terms.md:1-182` [plugins/screenwriting/skills/sw-workflow/terms.md]()

---

## The Localized README Family

While core skill execution logic remains centralized in the single Chinese source tree, the user-facing entry points (`README.md`, `README_ZH.md`, `README_JA.md`, `README_KO.md`, `README_FR.md`) are localized.

- **Scope Limitation**: Localized README files (such as `README_FR.md`, `README_JA.md`, and `README_KO.md`) intentionally limit their scope to repository overviews, installation guides for Claude Code and OpenAI Codex, usage examples, and the multilingual philosophy.
- **Centralized Reference**: Detailed skill matrices, technical breakdown tables, and bibliographic reference lists are maintained exclusively in the primary English (`README.md`) and Chinese (`README_ZH.md`) documentation to prevent multi-file documentation drift.

Sources: `README_FR.md:1-81` [README_FR.md](), `README_JA.md:1-81` [README_JA.md](), `README_KO.md:1-81` [README_KO.md]()

---

# Page: Plugin Packaging and Repository Infrastructure

# Plugin Packaging and Repository Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/.claude-plugin/plugin.json
- tools/check-skills.py

</details>



This page provides a high-level overview of how the `screenwriting-skills` repository is structured, packaged for agent runtimes (Claude Code and Codex), and verified through automated tooling. The repository standardizes 26 dramaturgical skills so they can be consumed uniformly across different agent implementations. 

For deep technical specifications, refer to the child pages:
- [Manifests and Marketplace Configuration](#2.1)
- [Skill Authoring Conventions and Validation](#2.2)

## Packaging and Multi-Runtime Architecture

The repository wraps its skill library into a distributable package defined by root-level manifest structures. The primary integration point for Claude Code and Codex environments is located at `[plugins/screenwriting/.claude-plugin/plugin.json:1-29]()`. This file establishes metadata such as the plugin name `screenwriting`, version `2.0.0`, licensing (`MIT`), and a relative pointer to the skill set via `"skills": "./skills"` [plugins/screenwriting/.claude-plugin/plugin.json:28-28]().

The following diagram bridges the conceptual packaging requirements of agent runtimes to the concrete file entities in the repository:

```mermaid
graph TD
    Runtime["AgentRuntimeEnvironment"] -->|Loads| Manifest["plugins/screenwriting/.claude-plugin/plugin.json"]
    Manifest -->|DefinesName| NameProp["name: screenwriting"]
    Manifest -->|DefinesSkillsPointer| SkillsPointer["skills: ./skills"]
    SkillsPointer -->|ResolvesTo| SkillDirectory["plugins/screenwriting/skills/"]

    subgraph "Code Entity Space"
        Manifest
        NameProp
        SkillsPointer
        SkillDirectory
    end
```

Sources: `[plugins/screenwriting/.claude-plugin/plugin.json:1-29]()`

For detailed information regarding schema variants, marketplace definitions, and policy parameters, see [Manifests and Marketplace Configuration](#2.1).

---

## Validation Pipeline and Quality Control

To maintain consistency across all 26 skills and prevent runtime parsing errors in agent clients, the repository utilizes a zero-dependency validation script, `[tools/check-skills.py:1-69]()`. This script enforces structural rules on every `SKILL.md` file and verifies internal documentation references. 

The validation engine reads frontmatter properties, checks description length limits (hard limit of 1024 characters for Codex compatibility) [tools/check-skills.py:10-10](), verifies the presence of required "Use when" clauses [tools/check-skills.py:12-12](), and executes `check_links()` [tools/check-skills.py:26-34]() to ensure no dead markdown links exist within skill documentation [tools/check-skills.py:13-13]().

The following diagram illustrates how conceptual quality assurance rules map to the validation execution code:

```mermaid
graph TD
    ValidationConcept["StructuralQualityRules"] -->|ImplementedBy| CheckerScript["tools/check-skills.py"]
    CheckerScript -->|Scans| GlobScan["glob.glob(SKILL.md)"]
    CheckerScript -->|ValidatesFrontmatter| FrontmatterCheck["re.match(^---\\n...\\n---\\n)"]
    CheckerScript -->|ValidatesLinks| LinkCheckFunction["check_links(md_path)"]

    subgraph "Code Entity Space"
        CheckerScript
        GlobScan
        FrontmatterCheck
        LinkCheckFunction
    end
```

Sources: `[tools/check-skills.py:1-69]()`

For detailed rules on frontmatter formatting, reference file splitting conventions, and repository metadata files (`LICENSE`, `NOTICE`, `.gitattributes`), see [Skill Authoring Conventions and Validation](#2.2).

---

# Page: Manifests and Marketplace Configuration

# Manifests and Publications: Manifests and Marketplace Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .agents/plugins/marketplace.json
- .claude-plugin/marketplace.json
- plugins/screenwriting/.claude-plugin/plugin.json
- plugins/screenwriting/.codex-plugin/plugin.json

</details>



## Purpose and Scope
This section details the manifest configuration files and marketplace registries that bind the `screenwriting-skills` plugin package to dual agent runtimes: Claude Code (`.claude-plugin`) and Codex (`.agents/plugins`). It covers schema variations between platforms, custom metadata elements, policy fields, authentication configurations, and the shared pointer to the root `./skills` corpus.

Sources: [plugins/screenwriting/.claude-plugin/plugin.json:1-29](), [plugins/screenwriting/.codex-plugin/plugin.json:1-32](), [.claude-plugin/marketplace.json:1-16](), [.agents/plugins/marketplace.json:1-21]()

---

## Plugin Manifest Architecture (`plugin.json`)
The plugin definition controls how runtime environments ingest package metadata, author details, licensing, and skill locations. Two runtime-specific manifests exist inside the distribution directories under `plugins/screenwriting/`:

1. **Claude Plugin Manifest**: Located at `plugins/screenwriting/.claude-plugin/plugin.json`. It defines the core plugin metadata (name, description, version, keywords, license) and establishes the relative path reference for discoverable skills via `"skills": "./skills"` [plugins/screenwriting/.claude-plugin/plugin.json:2-28]().
2. **Codex Plugin Manifest**: Located at `plugins/screenwriting/.codex-plugin/plugin.json`. It mirrors the base properties of the Claude manifest while injecting an `interface` block containing a human-friendly `displayName` (`"Screenwriting Skills"`) required by Codex runtime clients [plugins/screenwriting/.codex-plugin/plugin.json:28-30]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ClaudePluginEnvironment"] -->|"ReadsPluginMetadata"| B["plugins/screenwriting/.claude-plugin/plugin.json"]
        C["CodexPluginEnvironment"] -->|"ReadsInterfaceAndMetadata"| D["plugins/screenwriting/.codex-plugin/plugin.json"]
    end
    subgraph "CodeEntitySpace"
        B -->|"PointsToSharedCorpus"| E["plugins/screenwriting/skills"]
        D -->|"PointsToSharedCorpus"| E
    end
    
    classDef default stroke:#000,fill:none;
```
*Figure 2.1.1: Plugin manifest schema mapping across runtime environments.*

Sources: [plugins/screenwriting/.claude-plugin/plugin.json:1-29](), [plugins/screenwriting/.codex-plugin/plugin.json:1-32]()

---

## Marketplace Registries and Schema Differences (`marketplace.json`)
Marketplace configurations aggregate individual plugins into installable registries. The codebase maintains two distinct marketplace schemas to satisfy differing runtime requirements between Claude Code and Codex environments.

### Claude Code Marketplace Manifest
The Claude Code marketplace registry is located at `.claude-plugin/marketplace.json`. It registers the `screenwriting` plugin within a flat configuration structure, defining the root plugin array, local source path (`"./plugins/screenwriting"`), and the plugin-level summary description [.claude-plugin/marketplace.json:9-14]().

### Codex Marketplace Manifest
The Codex marketplace registry is located at `.agents/plugins/marketplace.json`. It introduces richer schema requirements, including:
- An `interface` metadata block specifying a localized or display-friendly name (`"Screenwriting Skills"`) [.agents/plugins/marketplace.json:3-5]().
- An explicit object-form `source` property (`{"source": "local", "path": "./plugins/screenwriting"}`) [.agents/plugins/marketplace.json:10-13]().
- A `policy` object governing runtime installation permissions (`"installation": "AVAILABLE"`) and authentication hooks (`"authentication": "ON_INSTALL"`) [.agents/plugins/marketplace.json:14-17]().
- A top-level `category` tag (`"Productivity"`) for registry organization [.agents/plugins/marketplace.json:18]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ClaudeMarketplaceClient"] -->|"IngestsRegistry"| B[".claude-plugin/marketplace.json"]
        C["CodexAgentRuntime"] -->|"IngestsRegistryAndPolicies"| D[".agents/plugins/marketplace.json"]
    end
    subgraph "CodeEntitySpace"
        B -->|"ReferencesSourcePath"| E["plugins/screenwriting"]
        D -->|"ParsesPolicyBlock"| F["PluginPolicyAndAuth"]
        D -->|"ReferencesSourceObject"| E
    end
    
    classDef default stroke:#000,fill:none;
```
*Figure 2.1.2: Marketplace registry data flow and policy resolution.*

Sources: [.claude-plugin/marketplace.json:1-16](), [.agents/plugins/marketplace.json:1-21]()

---

## Shared `./skills` Pointer
Both `plugin.json` implementations uniformly declare a relative path pointer (`"skills": "./skills"`) [plugins/screenwriting/.claude-plugin/plugin.json:28](), [plugins/screenwriting/.codex-plugin/plugin.json:31](). This decoupled architecture guarantees that both Claude Code and Codex loaders evaluate the exact same underlying directory structure without requiring duplicate skill asset trees.

| Manifest File Path | Runtime Target | Key Schema Additions | Skills Pointer |
| :--- | :--- | :--- | :--- |
| `plugins/screenwriting/.claude-plugin/plugin.json` | Claude Code | Standard metadata & keywords | `"./skills"` |
| `plugins/screenwriting/.codex-plugin/plugin.json` | Codex | `interface.displayName` | `"./skills"` |
| `.claude-plugin/marketplace.json` | Claude Registry | Flat plugin array | N/A |
| `.agents/plugins/marketplace.json` | Codex Registry | `policy`, `category`, object `source` | N/A |

Sources: [plugins/screenwriting/.claude-plugin/plugin.json:1-29](), [plugins/screenwriting/.codex-plugin/plugin.json:1-32](), [.claude-plugin/marketplace.json:1-16](), [.agents/plugins/marketplace.json:1-21]()

---

# Page: Skill Authoring Conventions and Validation

# Skill Authoring Conventions and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- .gitignore
- LICENSE
- NOTICE
- plugins/screenwriting/skills/chekhov-dramaturgy/reference.md
- plugins/screenwriting/skills/ozu-screenplay-style/reference.md
- tools/check-skills.py

</details>



## Purpose and Scope

This page specifies the authoring conventions, frontmatter requirements, file partitioning patterns, and automated validation rules governing every agent skill within the repository. It details the structural constraints enforced by `tools/check-skills.py` [tools/check-skills.py:1-69]() and outlines the legal and repository infrastructure established by `LICENSE` [LICENSE:1-21](), `NOTICE` [NOTICE:1-43](), and `.gitattributes` [.gitattributes:1-1]().

---

## 1. Skill Directory Structure and File Conventions

Every skill in the repository is encapsulated within a dedicated directory located at `plugins/<plugin-name>/skills/<dirname>/`. Within this directory, two primary Markdown files comprise the skill unit:

1. `SKILL.md`: The primary execution manifest containing YAML frontmatter and operational prompts, rules, or instructions executed by the agent runtime.
2. `reference.md`: A supplementary resource document containing dense textual excerpts, classical quotes, act-break maps, and structural breakdown tables (e.g., [plugins/screenwriting/skills/ozu-screenplay-style/reference.md:1-120](), [plugins/screenwriting/skills/chekhov-dramaturgy/reference.md:1-58]()).

Splitting operational prompts (`SKILL.md`) from reference data (`reference.md`) prevents token bloat during runtime invocation while maintaining clean access to deep craft sources.

```mermaid
graph TD
    subgraph "Skill Directory Structure"
        Dir["plugins/<plugin>/skills/<dirname>/"] --> SkillMD["SKILL.md"]
        Dir --> RefMD["reference.md"]
    end
    subgraph "Execution Context"
        SkillMD --> Runtime["Agent Runtime Execution"]
        RefMD --> LazyLoad["On-Demand Reference Access"]
    end
```
*Sources: [tools/check-skills.py:37-63](), [plugins/screenwriting/skills/ozu-screenplay-style/reference.md:1-30]()*, [plugins/screenwriting/skills/chekhov-dramaturgy/reference.md:1-18]()

---

## 2. Frontmatter Constraints and Validation Rules

The YAML frontmatter block at the top of `SKILL.md` must adhere to strict structural constraints to satisfy the `agentskills.io` specification and prevent runtime rejection by agent runtimes like Codex [tools/check-skills.py:7-15]().

The validation engine enforces three fundamental rules on `SKILL.md` frontmatter:
1. **Name Equivalence (`name == dirname`)**: The `name` field declared inside the YAML frontmatter must character-for-character equal the base directory name (`dirname`) of the skill [tools/check-skills.py:9](), [tools/check-skills.py:52-53]().
2. **Description Length Limit (`description <= 1024`)**: The `description` field must not exceed 1024 code points. A soft limit of 1000 code points triggers a warning to preserve headroom for future edits [tools/check-skills.py:10-11](), [tools/check-skills.py:54-58]().
3. **Invocation Routing Clause (`'Use when'`)**: The description string must contain the literal substring `'Use when'` to ensure agent runtimes correctly evaluate skill invocation triggers [tools/check-skills.py:12](), [tools/check-skills.py:59-60]().

```mermaid
graph TD
    subgraph "SKILL.md Frontmatter Validation"
        File["SKILL.md Text"] --> Parse["re.match(^---\n(.*?)\n---\n)"]
        Parse --> CheckName["name == dirname ?"]
        Parse --> CheckLen["len(description) <= 1024 ?"]
        Parse --> CheckUse["'Use when' in description ?"]
        CheckName -->|Fail| ErrName["Error: Name Mismatch"]
        CheckLen -->|Fail| ErrLen["Error: Description Length > 1024"]
        CheckUse -->|Fail| WarnUse["Warning: Missing 'Use when'"]
    end
```
*Sources: [tools/check-skills.py:42-60]()*

---

## 3. Validation Implementation (`tools/check-skills.py`)

All structural checks are automated via a zero-dependency Python script located at `tools/check-skills.py` [tools/check-skills.py:1-69](). Developers must execute this script prior to committing changes.

### Key Functions and Data Flow

* `check_links(md_path)` [tools/check-skills.py:26-34](): Opens any Markdown file (`.md`), extracts relative links using the regular expression `LINK = re.compile(r'\]\(([^)#\s]+)(?:#[^)]*)?\)')` [tools/check-skills.py:24](), ignores absolute or protocol-prefixed URIs (e.g., `http:`, `mailto:`), and verifies disk existence via `os.path.exists()` [tools/check-skills.py:30-32]().
* Main Globbing Loop [tools/check-skills.py:37-69](): Locates all `SKILL.md` files across plugins (`plugins/*/skills/*/SKILL.md`) [tools/check-skills.py:37](), parses their YAML blocks [tools/check-skills.py:42](), evaluates name and description constraints [tools/check-skills.py:45-60](), and iterates over all sibling `.md` files to invoke `check_links()` [tools/check-skills.py:62-63]().
* Exit Status: Returns exit code `1` if any errors occur, or if warnings occur when invoked with the `--strict` flag [tools/check-skills.py:5](), [tools/check-skills.py:69]().

```mermaid
sequenceDiagram
    participant CLI as "python tools/check-skills.py"
    participant Glob as "glob.glob(SKILL.md)"
    participant Parser as "Frontmatter Parser"
    participant LinkChecker as "check_links()"

    CLI->>Glob: Discover all plugins/*/skills/*/SKILL.md
    loop For each skill directory
        Glob->>Parser: Read SKILL.md text
        Parser->>Parser: Validate name == dirname
        Parser->>Parser: Validate length <= 1024 & 'Use when'
        Glob->>LinkChecker: Scan all *.md files for relative links
        LinkChecker->>LinkChecker: Verify target path exists on disk
    end
    LinkChecker-->>CLI: Report errors and warnings
    CLI->>CLI: sys.exit(1) if errors else sys.exit(0)
```
*Sources: [tools/check-skills.py:1-69]()*

---

## 4. Repository Metadata and Licensing Infrastructure

The repository establishes clear legal boundaries and formatting standards through root-level metadata files.

### Licensing (`LICENSE`)
The repository is licensed under the MIT License, covering original contributions including the four-layer architecture, skill partitioning logic, numbering systems, checklists, workflows, entry-path tables, frontmatter conventions, and the validation script in `tools/` [LICENSE:1-21](), [NOTICE:5-10]().

### Legal Notice (`NOTICE`)
The `NOTICE` file explicitly carves out exclusions from the MIT license grant [NOTICE:12-34]():
1. **Quotations**: Passages extracted from source craft books, published scripts, plays, and opera libretti remain under the copyright of their respective authors, translators, and publishers. Excerpts in `reference.md` are protected under fair-use study and commentary doctrines [NOTICE:17-23]().
2. **Translations**: Foreign-language translations hold independent copyrights belonging to their translators and publishers, even when the original text resides in the public domain [NOTICE:24-29]().
3. **Structural Observations**: Act-break positions, page maps, and scene statistics derived from published works represent measured facts rather than copyrightable creations, provided solely to direct readers to primary texts [NOTICE:30-34]().

### Line Ending Normalization (`.gitattributes`)
To ensure cross-platform compatibility across Windows, macOS, and Linux agent execution environments, repository text files enforce Unix line endings (`lf`) via `.gitattributes` [.gitattributes:1-1]():
```
* text=auto eol=lf
```
*Sources: [LICENSE:1-21](), [NOTICE:1-43](), [.gitattributes:1-1]*

---

# Page: Workflow Orchestration Layer

# Workflow Orchestration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-workflow/SKILL.md

</details>



The Workflow Orchestration Layer (`sw-workflow`) acts as the project control center for the screenwriting skill set. It introduces no standalone craft doctrine; instead, it coordinates project sequencing and state persistence. By routing scripts through precise stage tables—ranging from standard feature films and streaming series to specialized Chinese opera tracks—the orchestrator invokes the correct domain-specific `sw-*` skills at the right moment, tracks deliverables, and enforces advisory exit criteria [plugins/screenwriting/skills/sw-workflow/SKILL.md:1-10]().

---

## 1. Stage Tables and Entry Paths

Projects enter the orchestration layer through varied pathways depending on the medium, format, and production point. The workflow manages standard feature films through stages 0 to 7 (encompassing premise, structure, character, scene craft, draft, revision, and submission), television series through an alternative S0 to S7 engine-driven pipeline, and traditional Chinese opera formats via dedicated Banqiang (`X0-X6`) and Qupai (`Q0-Q6`) tracks [plugins/screenwriting/skills/sw-workflow/SKILL.md:39-92](). Entry checks and exit criteria ensure that a project only advances when concrete structural requirements are satisfied.

For full details on feature sequences, television tracks, opera paths, adaptation protocols, and exit checks, see [Stage Tables and Entry Paths](#3.1).

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:39-92`

---

## 2. story-bible.md State Management

To bridge gaps across agent sessions and prevent context loss, the orchestration layer maintains project state inside a designated `story-bible.md` file [plugins/screenwriting/skills/sw-workflow/SKILL.md:16-30](). This document records project metadata, entry paths, current stages, decisions, and an immutable decision log. The session protocol dictates that the agent reads state summaries upon session initialization and updates milestones incrementally. To maintain efficiency, prose outputs and deep drafts are isolated into independent files while the bible retains only structural conclusions, adhering to strict size budgets and parallelization limits.

For details on session protocols, persisted decisions, size management, and client-format precedence, see [story-bible.md State Management](#3.2).

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:16-34`

---

## Workflow Orchestration Architecture

```mermaid
graph TD
    UserQuery["User Input / Request"] --> SwWorkflow["sw-workflow (Meta-Skill)"]
    SwWorkflow --> CheckBible{"story-bible.md Exists?"}
    CheckBible -->|Yes| ReadState["Read Current Stage & Decisions"]
    CheckBible -->|No| InitState["Initialize Entry Path & Bible"]
    
    ReadState --> RouteEngine{Select Track}
    InitState --> RouteEngine
    
    RouteEngine -->|Feature Film| StageFeature["Stages 0-7 (sw-premise-theme, sw-story-structure)"]
    RouteEngine -->|TV / Series| StageSeries["Series S0-S7 (sw-series-engine-bible)"]
    RouteEngine -->|Chinese Opera| StageOpera["Opera X0-X6 / Q0-Q6 (sw-chinese-opera-banqiang)"]
    
    StageFeature --> UpdateBible["Update story-bible.md State"]
    StageSeries --> UpdateBible
    StageOpera --> UpdateBible
```
*Figure 3.1: Orchestration routing flow from user invocation through state resolution to specialized stage execution.*

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:16-92`

---

# Page: Stage Tables and Entry Paths

# Stage Tables and Entry Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-workflow/SKILL.md
- plugins/screenwriting/skills/sw-workflow/reference.md

</details>



## Purpose and Scope

This section details the stage tables, entry paths, and workflow orchestration rules governed by the `sw-workflow` meta-skill. The orchestration layer adds no independent craft rules; instead, it provides deterministic sequencing, stage deliverables, advisory exit checks, and state management via `story-bible.md` across feature films (Stages 0–7), television series (Stages S0–S7), and traditional Chinese opera tracks (Banqiang X0–X6 and Qupai Q0–Q6) [plugins/screenwriting/skills/sw-workflow/SKILL.md:1-12]().

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:1-12`

---

## Feature Film Stage Table (Path 0–7)

For standard feature-length screenplays and multi-act dramas, the pipeline executes sequentially through eight stages. Each stage invokes specific domain skills and commits discrete conclusions to the session's state file.

| Stage | Name | Invoked Skill(s) | Deliverable (Written to `story-bible.md`) | Advisory Exit Check |
|---|---|---|---|---|
| 0 | Launch / Resume | `sw-workflow` | Project Info, Entry Path, Current Stage | Determine format, scale, and target audience [plugins/screenwriting/skills/sw-workflow/SKILL.md:39-41]() |
| 1 | Premise & Theme | `sw-premise-theme` | Flash idea, Core Theme, Hypothesis, Premise (Trait + Action + Resolution), Controlling Idea, Third Track, Logline [plugins/screenwriting/skills/sw-workflow/SKILL.md:42-42]() | Single premise; understandable to a stranger in one sentence; theme defined [plugins/screenwriting/skills/sw-workflow/SKILL.md:43-43]() |
| 2 | Structure | `sw-story-structure` | Ending, Opening, Inciting Incident, Plot Points I/II, Midpoint (False Victory/Defeat), BS2 Page Map, Act Proportions [plugins/screenwriting/skills/sw-workflow/SKILL.md:43-43]() | Four primary structural anchors identified; setup ≤ 25 pages; final act shortest [plugins/screenwriting/skills/sw-workflow/SKILL.md:43-43]() |
| 3 | Character & Conflict | `sw-character-conflict` | Character Dimensions, Attitude to Theme, Unifying Binding Object, Opponent's Blade, Growth Ladder [plugins/screenwriting/skills/sw-workflow/SKILL.md:44-44]() | Protagonist multi-dimensional; antagonist aggregate stronger; distinct archetypes [plugins/screenwriting/skills/sw-workflow/SKILL.md:44-44]() |
| 4 | Scene List / Treatment | `sw-scene-craft` + `sw-format-adaptation` | Step Outline (1-2 lines per scene + value shift + structural position), 40-Card Board, Core Props [plugins/screenwriting/skills/sw-workflow/SKILL.md:45-45]() | Every scene shifts value; Act III contains ≥ 6 cards; zero purely expository scenes [plugins/screenwriting/skills/sw-workflow/reference.md:117-117]() |
| 5 | First Draft | `sw-dialogue` + `sw-format-adaptation` + Ref Skills | Script File (`.fountain`, Chinese scene-number format, or Japanese plain text), Page Count, Daily Progress [plugins/screenwriting/skills/sw-workflow/SKILL.md:46-46]() | Page count within target ±15%; formatting rules met; anonymous dialogue identifiable [plugins/screenwriting/skills/sw-workflow/SKILL.md:46-46]() |
| 6 | Revision | Diagnostic Checklists across Skills | Revision Target List, Itemized Completion Records, Draft Number [plugins/screenwriting/skills/sw-workflow/SKILL.md:47-47]() | All 13-question structure, 14-question character, and format diagnostics passed [plugins/screenwriting/skills/sw-workflow/SKILL.md:47-47]() |
| 7 | Submission / Industry | `sw-industry-business` | Logline, One-Page Synopsis, Pitch Document, Target Buyers/Competitions [plugins/screenwriting/skills/sw-workflow/SKILL.md:48-48]() | PROBLEM framework checklist verified; pitch tested on neutral parties [plugins/screenwriting/skills/sw-workflow/SKILL.md:48-48]() |

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:39-49`, `plugins/screenwriting/skills/sw-workflow/reference.md:117-117`

---

## Series Stage Table (Path S0–S7)

Television and streaming series follow a specialized sequence where the structural engine and bible documents take precedence over drafting the pilot script [plugins/screenwriting/skills/sw-workflow/SKILL.md:78-80]().

| Stage | Name | Invoked Skill(s) | Deliverable (Written to `story-bible.md`) | Advisory Exit Check |
|---|---|---|---|---|
| S0 | Launch / Resume | `sw-workflow` | Platform, Format (Broadcast/Cable/Streaming), Episode Count, Entry Path | Confirm ad-break structure or streaming page constraints [plugins/screenwriting/skills/sw-workflow/SKILL.md:84-84]() |
| S1 | Engine & Premise | `sw-series-engine-bible` + `sw-premise-theme` | Opposition Thesis (X vs Y), Franchise 4 Elements, Core Process Sentence, 5+ Sample Story Areas | Immediate generation of 3 additional episodes post-pilot [plugins/screenwriting/skills/sw-workflow/SKILL.md:85-85]() |
| S2 | Character Network & Season Arc | `sw-series-engine-bible` + `sw-character-conflict` | 3-4 Protagonists, Conflict Web, Family Dynamics, Season Arc Matrix, Season Question, Tentpoles | No "smiling agreement" between leads; distinct stakes for each character [plugins/screenwriting/skills/sw-workflow/SKILL.md:86-86]() |
| S3 | Documents & Bible | `sw-series-engine-bible` (+ `sw-chinese-series-practice`) | Logline, Pitch Document, Series Format Bible, Storyline Documents, Breakdown Documents | Third-party ability to summarize weekly episodic momentum [plugins/screenwriting/skills/sw-workflow/SKILL.md:87-87]() |
| S4 | Pilot & Single Episode Structure | `sw-series-structure` (Sitcom: `sw-sitcom-comedy`) | Pilot Type, Act Count & Page Anchors, Act-Out List, A/B/C Line Entry/Exits | Each act-out introduces a fresh problem; C-line remains unclosed [plugins/screenwriting/skills/sw-workflow/SKILL.md:88-88]() |
| S5 | Breaking Story & Outline | `sw-writers-room` + `sw-scene-craft` | Beat Sheet (6-7 beats per act), Locked Outline, 6-Week Single-Episode Schedule | One beat per scene mapped to structural position [plugins/screenwriting/skills/sw-workflow/SKILL.md:89-89]() |
| S6 | Draft & Revision | `sw-dialogue` + `sw-format-adaptation` + `sw-writers-room` | Script File with Teaser/Act Markers, Page Count, Warm/Cold Read Logs | Length within format bounds (1-hour: 48-63 pages; 30-min single-cam: ~30 pages) [plugins/screenwriting/skills/sw-workflow/SKILL.md:90-90]() |
| S7 | Submission / Industry | `sw-industry-business` (US) / `sw-chinese-series-practice` (Domestic) | 20-Minute Pitch Script, Leave-Behind Page, Regulatory Compliance Checklists | Clearance of content and technical censorship reviews [plugins/screenwriting/skills/sw-workflow/SKILL.md:91-91]() |

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:78-91`

---

## Opera and Traditional Tracks (X0–X6 / Q0–Q6)

Traditional Chinese opera projects bypass standard feature-film and television stage tables, diverging into two distinct stylistic tracks: the Banqiang system (`sw-chinese-opera-banqiang`) and the Qupai system (`sw-chinese-opera-qupai`) [plugins/screenwriting/skills/sw-workflow/SKILL.md:53-53]() [plugins/screenwriting/skills/sw-workflow/SKILL.md:71-72]().

- **Banqiang Track (X0–X6)**: Focuses on metrical variations (banshi), rhyme dictionaries (shisanzhe), percussion patterns (luogu), and role types (hangdang). The system evaluates metrical frameworks before addressing narrative structures [plugins/screenwriting/skills/sw-workflow/SKILL.md:71-71]().
- **Qupai Track (Q0–Q6)**: Applies fixed tune patterns (qupai), suite assemblies (taoshu), and structural rules (tizhi/jinji) for Yuan Zaju, Ming/Qing Chuanqi, and Kunqu scripts [plugins/screenwriting/skills/sw-workflow/SKILL.md:72-72]().

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:53-53`, `plugins/screenwriting/skills/sw-workflow/SKILL.md:71-72`

---

## Entry Paths and Revision/Adaptation Entrypoints

The workflow resolves user entry points to determine the initial operating stage and parsing strategy via `sw-workflow` [plugins/screenwriting/skills/sw-workflow/SKILL.md:63-76]().

```mermaid
graph TD
    UserQuery["User Natural Language Input"] --> Router{"sw-workflow Entry Path Resolver"}
    Router -->|"Zero-to-One Feature"| PathFeature["Stage 0: Standard Feature Path (0-7)"]
    Router -->|"Existing Draft"| PathRevision["Reverse-Fill Bible -> Stage 6 Revision"]
    Router -->|"Adaptation"| PathAdapt["sw-format-adaptation -> Stage 1 Premise"]
    Router -->|"TV / Streaming Series"| PathSeries["Stage S0: Series Series Table (S0-S7)"]
    Router -->|"Traditional Opera"| PathOpera["Opera Tracks X0-X6 / Q0-Q6"]
    Router -->|"Idea Validation"| PathIdea["Stage 1 (Logline) -> PROBLEM Self-Check"]

    subgraph "Code Entity Space"
        PathFeature
        PathRevision
        PathAdapt
        PathSeries
        PathOpera
        PathIdea
    end

    Sources["Sources: plugins/screenwriting/skills/sw-workflow/SKILL.md:63-76"]
```

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:63-76`

### Specific Entry Modalities
1. **Reverse-Fill Revision**: For users with an existing draft, the agent extracts premises, structures, and character profiles from the script into `story-bible.md` before jumping to Stage 6 [plugins/screenwriting/skills/sw-workflow/SKILL.md:68-68]().
2. **Adaptation Entry**: Novels, stage plays, or true stories execute `sw-format-adaptation` adaptation questions prior to Stage 1 [plugins/screenwriting/skills/sw-workflow/SKILL.md:69-69]().
3. **Idea Validation**: Single-concept prompts pass through a truncated Stage 1 logline generation and Stage 7 `PROBLEM` self-check before committing to full development [plugins/screenwriting/skills/sw-workflow/SKILL.md:73-73]().

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:68-73`

---

## Exit Checks and State Management Architecture

The orchestration layer bridges natural language workflow requests to structured file persistence via session protocols and state validation.

```mermaid
graph TD
    SessionStart["Session Start: Read story-bible.md"] --> StateCheck{"Bible Exists?"}
    StateCheck -->|Yes| ParseBible["Read Sections: Current Stage, Decisions, Log"]
    StateCheck -->|No| CreateBible["Initialize story-bible.md Template"]
    ParseBible --> ExecuteStage["Execute Current Stage Skill"]
    CreateBible --> ExecuteStage
    ExecuteStage --> ValidateExit["Advisory Exit Check & Diagnostic Run"]
    ValidateExit --> Pass{"Meets Standard?"}
    Pass -->|No| Refine["Iterate / Back-propagate to Earlier Stage"]
    Pass -->|Yes| UpdateBible["Update story-bible.md & Increment Stage"]
    UpdateBible --> SessionEnd["Session End: Output Next Step"]

    subgraph "Code Entity Space"
        ParseBible
        CreateBible
        UpdateBible
        ValidateExit
    end

    Sources["Sources: plugins/screenwriting/skills/sw-workflow/SKILL.md:16-34", "plugins/screenwriting/skills/sw-workflow/reference.md:1-83"]
```

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:16-34`, `plugins/screenwriting/skills/sw-workflow/reference.md:1-83`

### Back-Propagation and Feedback Loops
Stages are non-linear when structural flaws emerge. For instance, if drafting (`sw-dialogue` in Stage 5) stalls due to weak subtext or unmotivated actions, the workflow permits back-propagation to Stage 3 (Character) or Stage 1 (Premise), recording the rationale in the `story-bible.md` decision log [plugins/screenwriting/skills/sw-workflow/SKILL.md:59-59]().

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:59-59`

---

# Page: story-bible.md State Management

# story-bible.md State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-workflow/SKILL.md
- plugins/screenwriting/skills/sw-workflow/reference.md

</details>



## Purpose and Scope
This page details the state management architecture centered around `story-bible.md` within the `sw-workflow` orchestration meta-skill (`plugins/screenwriting/skills/sw-workflow/SKILL.md:1-4()`). It establishes how project decisions, stage progressions, decision logs, and memory budgets are persisted across independent LLM sessions. By decoupling narrative state from conversational context, `story-bible.md` allows screenwriting agents to resume development pipelines without losing contextual fidelity or re-evaluating established structural premises.

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:1-4()`

---

## 1. Session Protocol Lifecycle

The session protocol dictates how an agent initializes, updates, and finalizes a working session. When `sw-workflow` is invoked, it executes a strict initialization sequence to check for existing state files, parse core decisions, and configure the active workflow stage.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["UserInvocation: ResumeScreenplay"] --> B["AgentCheck: FindStoryBible"]
    end
    subgraph "Code Entity Space"
      B --> C["sw-workflow/SKILL.md: Initialization Protocol"]
      C --> D{"FileExists: story-bible.md?"}
      D -- Yes --> E["ReadSections: CurrentStage, Decisions, Log"]
      D -- No --> F{"OneOffDelivery?"}
      F -- Yes --> G["RunWithoutBible: SingleSessionRun"]
      F -- No --> H["InitializeBible: ParseEntryPath & CreateTemplate"]
    end
    E --> I["ResumeState: Output 3-Sentence Summary"]
    H --> I
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Session Initialization Flow bridging user invocation to the `sw-workflow` state protocol.*

### Initialization Rules
1. **File Discovery**: The runtime searches the working directory for `story-bible.md` (`plugins/screenwriting/skills/sw-workflow/SKILL.md:18-19()`).
2. **Resumption Path**: If found, the agent reads only three designated sections: "Current Stage" (`当前阶段`), "Fixed Decisions" (`已定决策`), and "Decision Log" (`决策日志`). It outputs a concise three-sentence summary and bypasses re-discussion of established premises (`plugins/screenwriting/skills/sw-workflow/SKILL.md:20-21()`).
3. **One-Off Delivery Bypass**: If the user requests an immediate, non-persisted deliverable (e.g., a one-page pitch or a rapid treatment) with no future sessions anticipated, bible creation is skipped to eliminate overhead (`plugins/screenwriting/skills/sw-workflow/SKILL.md:22-23()`).
4. **New Project Generation**: If missing and project continuity is required, the runtime evaluates the entry path, instantiates `story-bible.md` using the reference template, and pre-populates project info and current stage (`plugins/screenwriting/skills/sw-workflow/SKILL.md:23-24()`).

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:16-34()`

---

## 2. Persisted Decisions and State Schema

The `story-bible.md` file acts as a structured key-value and tabular markdown database. It maintains absolute separation between metadata conclusions and raw creative text (e.g., full scripts, treatment documents).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["CreativeConclusion: Premise/Theme/Ending"] --> B["MarkdownState: story-bible.md"]
    end
    subgraph "Code Entity Space"
      B --> C["plugins/screenwriting/skills/sw-workflow/reference.md: ProjectInfo"]
      B --> D["plugins/screenwriting/skills/sw-workflow/reference.md: CurrentStage"]
      B --> E["plugins/screenwriting/skills/sw-workflow/reference.md: FixedDecisions"]
      B --> F["plugins/screenwriting/skills/sw-workflow/reference.md: StageWorksheets"]
      F --> G["BS2Table: reference.md:87-103"]
      F --> H["SceneOutlineRow: reference.md:108-112"]
    end
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Data Schema Mapping from creative decisions to structured sections in `reference.md`.*

### Core Sections of the Schema
* **Project Information** (`项目信息`): Stores format, media type, entry path, budget tier, and tracked reference films (`plugins/screenwriting/skills/sw-workflow/reference.md:12-17()`).
* **Current Stage** (`当前阶段`): Tracks the active stage index (`0–7` for features, `S0–S7` for series, or `X/Q` for opera) and immediate next steps (`plugins/screenwriting/skills/sw-workflow/reference.md:19-21()`).
* **Fixed Decisions** (`已定决策`): Immutable parameters including premise, master theme, ending structure, and protagonist-antagonist binding (`plugins/screenwriting/skills/sw-workflow/reference.md:23-28()`).
* **Stage-Specific Data Blocks**: Structured tables for premise/theme (`plugins/screenwriting/skills/sw-workflow/reference.md:30-43()`), structural beat sheets (`plugins/screenwriting/skills/sw-workflow/reference.md:44-54()`), character dimensions (`plugins/screenwriting/skills/sw-workflow/reference.md:55-63()`), and scene lists (`plugins/screenwriting/skills/sw-workflow/reference.md:64-67()`).

Sources: `plugins/screenwriting/skills/sw-workflow/reference.md:7-83()`

---

## 3. Decision Log and Immutability

To prevent silent regressions or contradictory narrative choices across multiple agent interactions, all structural modifications must be explicitly appended to the decision log.

### Log Format and Protocol
When a core decision (such as altering the climax or switching the protagonist's fatal flaw) is modified during execution, the agent writes a mandatory entry to the decision log section (`plugins/screenwriting/skills/sw-workflow/SKILL.md:27-28()`):

```markdown
## 决策日志
- [日期] 改了什么 ← 为什么
```

For instance, shifting an ending from a reconciliation to an ambiguous conclusion is recorded as (`plugins/screenwriting/skills/sw-workflow/reference.md:168-169()`):
```markdown
- 2026-09-06 结尾从"父女和解"改为"父亲吃完糊饭" ← 原结尾太圆，与悲观主控思想矛盾
```
This log guarantees structural traceability, allowing downstream validation skills to evaluate changes against original thematic constraints.

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:27-28()`, `plugins/screenwriting/skills/sw-workflow/reference.md:81-83()`

---

## 4. Size Budget and Memory Management

To ensure reliable context retention across LLM provider token limits, `story-bible.md` enforces a strict sizing boundary:

* **Token Budget Limit**: The entire `story-bible.md` file must remain under approximately **25,000 tokens** (translating to roughly **15,000 Chinese characters**) (`plugins/screenwriting/skills/sw-workflow/SKILL.md:29()`).
* **Conclusion-Only Storage Policy**: The file stores metadata conclusions, structural parameters, and worksheet matrices rather than raw generative text or extensive derivation steps (`plugins/screenwriting/skills/sw-workflow/SKILL.md:29()`).
* **External File Offloading**: Heavy narrative assets—such as step outlines, treatment files, and full scripts—are maintained in external files (e.g., `大纲.md`, `处理台本.md`, `剧本.txt`). The `story-bible.md` record retains only the filename pointer and a single-sentence status description (`plugins/screenwriting/skills/sw-workflow/SKILL.md:29()`, `plugins/screenwriting/skills/sw-workflow/reference.md:17()`).

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:29()`, `plugins/screenwriting/skills/sw-workflow/reference.md:3()`

---

## 5. Parallelization Restrictions and Agent Synchronization

During the revision stage (Stage 6), multiple diagnostic checklists from different craft skills can be evaluated concurrently. However, parallel agent execution requires strict isolation of state changes.

### Multi-Agent Review Protocol
1. **Read-Only Independence**: Parallel agents evaluating specialized diagnostic lists (e.g., structure 13 questions, character 14 questions, dialogue 14 questions) operate strictly against the current snapshot of `story-bible.md` and associated external script files (`plugins/screenwriting/skills/sw-workflow/reference.md:121-133()`).
2. **Standardized Output Format**: Each parallel agent must format its critique into a strict line-item structure to prevent parsing ambiguity during consolidation (`plugins/screenwriting/skills/sw-workflow/reference.md:134()`):
   ```markdown
   清单编号-问题号 | 位置（场次/页） | 问题一句话 | 建议一句话
   ```
3. **Serial Writeback**: Only the primary orchestrator (`sw-workflow`) is permitted to write modifications back to `story-bible.md` or update the decision log after reviewing parallel diagnostic outputs.

Sources: `plugins/screenwriting/skills/sw-workflow/reference.md:121-135()`

---

## 6. Client-Format Precedence

The state schema adapts its structural sections depending on the media type and entry path declared in the project information block (`plugins/screenwriting/skills/sw-workflow/reference.md:13-14()`):

| Project Medium / Entry Path | State Divergence & Specialized Sections | Referenced Adaptation Module |
| :--- | :--- | :--- |
| **Feature Film (Standard)** | Standard BS2 structural blocks and 3-act ratios | `plugins/screenwriting/skills/sw-workflow/reference.md:44-54()` |
| **Series / Streaming TV** | Replaces sections 2 & 3 with S1–S4 engine, franchise elements, season arcs, and act-out maps | `plugins/screenwriting/skills/sw-workflow/reference.md:178-205()` |
| **Chinese Opera (Banqiang/Qupai)** | Bypasses standard long-form stages for specialized X0–X6 or Q0–Q6 progression tracks | `plugins/screenwriting/skills/sw-workflow/SKILL.md:71-72()` |
| **Adaptations** | Inserts source-material adaptation analysis questions prior to stage 1 | `plugins/screenwriting/skills/sw-workflow/SKILL.md:69()` |

By enforcing client-format precedence at initialization, `story-bible.md` ensures that downstream validation rules check only applicable criteria (e.g., verifying act-out suspense structures for television pilots vs. three-act turning points for feature films).

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:63-76()`, `plugins/screenwriting/skills/sw-workflow/reference.md:174-205()`

---

# Page: Layer 1 — General Dramaturgy Skills

# Layer 1 — General Dramaturgy Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-premise-theme/SKILL.md
- plugins/screenwriting/skills/sw-scene-craft/SKILL.md
- plugins/screenwriting/skills/sw-story-structure/SKILL.md

</details>



Layer 1 serves as the medium-agnostic foundation of the `screenwriting-skills` plugin architecture. These core dramaturgy skills operate independently of specific execution mediums (such as television series or Chinese opera stage plays), establishing the universal narrative mechanics, structural paradigms, character psychological tracking, and scene-level dynamics required for any dramatic work. 

For technical details, reference tables, and comprehensive case breakdowns, see the respective child pages: [Premise, Theme and Story Structure](#4.1), [Character, Conflict, Dialogue and Scene Craft](#4.2), and [Truby Anatomy, Genre Anatomy and Format/Adaptation](#4.3).

### Diagram: Layer 1 Skill Chaining to Code Entities

Title: Layer 1 Dramaturgy Execution Pipeline

```mermaid
graph TD
    A["UserPrompt"] --> B["sw-premise-theme"]
    B --> C["sw-story-structure"]
    C --> D["sw-scene-craft"]
    B -.-> E["plugins/screenwriting/skills/sw-premise-theme/SKILL.md"]
    C -.-> F["plugins/screenwriting/skills/sw-story-structure/SKILL.md"]
    D -.-> G["plugins/screenwriting/skills/sw-scene-craft/SKILL.md"]
```
Sources: `plugins/screenwriting/skills/sw-premise-theme/SKILL.md:1-12`, `plugins/screenwriting/skills/sw-story-structure/SKILL.md:1-15`, `plugins/screenwriting/skills/sw-scene-craft/SKILL.md:1-12`

---

## 4.1 Premise, Theme and Story Structure

The foundational phase of script development translates abstract ideas into rigorous logical frameworks. Covered by `sw-premise-theme` and `sw-story-structure`, this domain establishes the controlling idea, the dialectical premise, the central conflict axis, and macro-structural act boundaries. 

The premise functions as the "tyrant" of the narrative, dictating allowable character choices and necessary turning points [plugins/screenwriting/skills/sw-premise-theme/SKILL.md:16-25]. Story structure merges Syd Field's paradigm, Blake Snyder's Save the Cat beat sheet, Robert McKee's value-based scene-sequence-act hierarchy, and traditional Chinese dramatic structures like *起承转合* [plugins/screenwriting/skills/sw-story-structure/SKILL.md:10-20]. 

For logline formulation, thematic attitude shifts, beat sheet reference tables, and turning point diagnostics, see [Premise, Theme and Story Structure](#4.1).

Sources: `plugins/screenwriting/skills/sw-premise-theme/SKILL.md:1-50`, `plugins/screenwriting/skills/sw-story-structure/SKILL.md:1-60`

---

## 4.2 Character, Conflict, Dialogue and Scene Craft

Once macro-structures are defined, Layer 1 drills into micro-level dramatic execution via `sw-character-conflict`, `sw-dialogue`, and `sw-scene-craft`. This triad governs the internal contradiction between a character's conscious desire and unconscious error-driven misbelief, alongside external opposition webs and subtextual dialogue layers.

Scenes are treated as "micro-stories" where every unit must execute a value turn, advance an objective, and utilize concrete action over static exposition [plugins/screenwriting/skills/sw-scene-craft/SKILL.md:14-22]. Tactical choices, beat sequencing, prop integration, and suspense-delay mechanics ensure that narrative momentum never stalls.

For detailed want/need matrices, conflict typology, dialogue types, and scene-design step-by-step rules, see [Character, Conflict, Dialogue and Scene Craft](#4.2).

Sources: `plugins/screenwriting/skills/sw-scene-craft/SKILL.md:1-50`

---

## 4.3 Truby Anatomy, Genre Anatomy and Format/Adaptation

To handle specialized design and structural variety, Layer 1 incorporates advanced structural models and industrial translation modules. Managed via `sw-truby-anatomy`, `sw-genre-anatomy`, and `sw-format-adaptation`, this tier provides John Truby's 22-step organic story development, genre-specific beat systems, standard script formatting rules, and source-to-script adaptation mechanics.

These skills bridge abstract narrative engineering with format-compliant delivery, ensuring genre conventions (such as thriller, romance, or procedural beats) are systematically satisfied while adapting source material into viable dramatic scripts.

For Truby's 22 steps, genre case libraries, and adaptation guidelines, see [Truby Anatomy, Genre Anatomy and Format/Adaptation](#4.3).

### Diagram: Adaptation and Genre Pipeline Architecture

Title: Structural Adaptation Routing

```mermaid
graph TD
    A["SourceMaterial"] --> B["sw-format-adaptation"]
    C["GenreSpec"] --> D["sw-genre-anatomy"]
    B --> E["ScreenplayOutput"]
    D --> E
    B -.-> F["plugins/screenwriting/skills/sw-format-adaptation/SKILL.md"]
    D -.-> G["plugins/screenwriting/skills/sw-genre-anatomy/SKILL.md"]
```
Sources: `plugins/screenwriting/skills/sw-story-structure/SKILL.md:10-15`, `plugins/screenwriting/skills/sw-scene-craft/SKILL.md:10-15`

---

# Page: Premise, Theme and Story Structure

# Premise, Theme and Story Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-premise-theme/SKILL.md
- plugins/screenwriting/skills/sw-premise-theme/reference.md
- plugins/screenwriting/skills/sw-scene-craft/SKILL.md
- plugins/screenwriting/skills/sw-story-structure/SKILL.md
- plugins/screenwriting/skills/sw-story-structure/reference.md

</details>



## Purpose and Scope

This page provides full technical documentation for Layer 1 General Dramaturgy skills within the `screenwriting-skills` plugin architecture, specifically focusing on `sw-premise-theme` and `sw-story-structure`. These skills formalize narrative foundations—transforming abstract conceptual premises into actionable loglines, controlling ideas, multi-paradigm act structures, and beat sheets. The specifications are distilled from foundational screenwriting theory (Syd Field, Robert McKee, Blake Snyder, Lajos Egri, Lisa Cron, Julian Hoxter, Neill Hicks) and classical/contemporary Chinese dramatic theory (Lu Jun). 

Sources: `plugins/screenwriting/skills/sw-premise-theme/SKILL.md:1-10`, `plugins/screenwriting/skills/sw-story-structure/SKILL.md:1-12`

---

## 1. Premise, Theme, and Controlling Idea Architecture (`sw-premise-theme`)

The `sw-premise-theme` skill governs how an amorphous story spark is codified into an inviolable narrative engine (`plugins/screenwriting/skills/sw-premise-theme/SKILL.md:10`). It merges Lajos Egri's dialectical premise-as-tyrant model, Robert McKee's value-cause controlling idea framework, and Lisa Cron's internal "third rail" (desire vs. misbelief).

### Core Data Structures & Components

- **Egri's Premise Triad**: Comprises character trait, conflict vector, and resolution (`plugins/screenwriting/skills/sw-premise-theme/SKILL.md:19`). A valid premise acts as a tyrant, restricting narrative optionality to a single logical vector (e.g., *Blind trust leads to destruction* -> *King Lear*) (`plugins/screenwriting/skills/sw-premise-theme/SKILL.md:24`).
- **McKee's Controlling Idea**: Expressed as `Value + Cause` (e.g., *Justice prevails because the protagonist is more violent than the criminal* in *Dirty Harry*) (`plugins/screenwriting/skills/sw-premise-theme/SKILL.md:29`). The system balances IDEALISM (upward), PESSIMISM (downward), and IRONY (redemptive or punitive).
- **Cron's Third Rail (Internal Track)**: Maps the protagonist's long-held *Desire* against their defensive *Error Belief* (rooted in an origin "Primary Scene"), forcing external plot events to stress-test psychological blind spots (`plugins/screenwriting/skills/sw-premise-theme/SKILL.md:40-47`).
- **Commercial Loglines & Scale Tests**: Evaluates narrative concepts through Blake Snyder's ironclad tests (ironic hook, visual trigger, target audience, cost profile, title strength) and Hoxter's 10-point logline component checklist (`plugins/screenwriting/skills/sw-premise-theme/SKILL.md:70-73`).

### Natural Language Space to Code Entity Space: Premise & Theme Pipeline

```mermaid
graph TD
  A["NaturalLanguageSpark"] --> B["sw-premise-theme/SKILL.md"]
  B --> C["EgriPremiseTriad"]
  B --> D["McKeeControllingIdea"]
  B --> E["CronThirdRailInternalTrack"]
  C --> F["ValidatedPremiseObject"]
  D --> G["ValuePlusCauseObject"]
  E --> H["DesireVsErrorBeliefObject"]
  F --> I["ReferenceTableMapping"]
  G --> I
  H --> I
  I --> J["plugins/screenwriting/skills/sw-premise-theme/reference.md"]
```
Sources: `plugins/screenwriting/skills/sw-premise-theme/SKILL.md:16-51`, `plugins/screenwriting/skills/sw-premise-theme/reference.md:1-33`

---

## 2. Story Structure Systems and Comparative Frameworks (`sw-story-structure`)

The `sw-story-structure` skill unifies six major structural paradigms into an interoperable processing pipeline (`plugins/screenwriting/skills/sw-story-structure/SKILL.md:10`). It maps Syd Field’s 120-page paradigm, Blake Snyder’s Blake Snyder Beat Sheet (BS2), Robert McKee’s narrative hierarchy and Story Triangle, Julian Hoxter's 9-beat model, Neill Hicks' psychological model, and Lu Jun’s Chinese short-play structures.

### Structural Hierarchy & Narrative Taxonomies

- **McKee's Narrative Hierarchy**: Sequenced from *Beat* (alternation of action/reaction) -> *Scene* (action through conflict in continuous space/time, altering value polarity) -> *Sequence* (2-5 scenes building to a climax) -> *Act* (series of sequences capped by a major reversal climax) -> *Story* (absolute, irreversible change) (`plugins/screenwriting/skills/sw-story-structure/SKILL.md:20`).
- **The Story Triangle**: Categorizes designs into *Archplot* (classical design, active protagonist, linear causality, closed ending), *Miniplot* (minimalist, passive protagonist, open ending), and *Antiplot* (non-linear, coincidence, anti-structure) (`plugins/screenwriting/skills/sw-story-structure/SKILL.md:24-29`).
- **Comparative Act and Turning Point Mapping**:

| Phase | Syd Field (120p) | Blake Snyder (BS2) | Julian Hoxter | Robert McKee | Neill Hicks | Lu Jun (Chinese Craft) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Setup** | Pages 1–30 | 1–10 (Opening/Theme/Setup) | Basic Exposition | Exposition (4-part) | Attraction | 起 (Fengtou / Opening) |
| **Inciting Incident** | — | 12 (Catalyst) | Inciting Incident | Inciting Incident (Act 1) | Stimulus | 矛盾发生 (Conflict Trigger) |
| **Act I Climax** | Plot Point I (25–27p) | 25 (Break into Act Two) | First Commitment | Act I Climax (~25%) | Commitment | 承的开始 (Start of Progression) |
| **Midpoint** | — | 55 (Midpoint: False Peak) | Midpoint (2nd Commitment) | Scene Midpoint | Anticipation (Expectation) | — |
| **Act II Climax** | Plot Point II (85–90p) | 75–85 (All is Lost / Dark Night) | Crisis & Revelation | Penultimate Climax | Confusion & Revelation | 转变 (Turn / Unlocking) |
| **Act III Resolution**| Climax & Resolution (90–120p)| 85–110 (Finale & Final Image)| Confrontation & Resolution | Climax (Master Value) | Satisfaction | 转 / 合 (Thunderous Turn / Closure) |

Sources: `plugins/screenwriting/skills/sw-story-structure/SKILL.md:16-78`, `plugins/screenwriting/skills/sw-story-structure/reference.md:7-21`

### Natural Language Space to Code Entity Space: Structural Processing

```mermaid
graph TD
  A["UserPlotOutline"] --> B["sw-story-structure/SKILL.md"]
  B --> C["SydFieldParadigmParser"]
  B --> D["BlakeSnyderBS2Engine"]
  B --> E["McKeeHierarchyEvaluator"]
  B --> F["LuJunShortPlayEngine"]
  C --> G["NormalizedStructuralBeats"]
  D --> G
  E --> G
  F --> G
  G --> H["plugins/screenwriting/skills/sw-story-structure/reference.md"]
```
Sources: `plugins/screenwriting/skills/sw-story-structure/SKILL.md:1-135`, `plugins/screenwriting/skills/sw-story-structure/reference.md:1-122`

---

## 3. Practical Worksheets, Reference Matrices, and Failure Diagnostics

The reference tables (`sw-premise-theme/reference.md` and `sw-story-structure/reference.md`) provide pre-computed classifications and anti-pattern indexes used during automated or manual script evaluation.

### Structural Failure Index

1. **Saggy Second Act**: Occurs when act two repeats act one's scale without escalation, or when sequences stall in circular dialogue without altering value polarities (`plugins/screenwriting/skills/sw-story-structure/reference.md:128-129`).
2. **Deus ex Machina Coincidence**: Resolving a crisis via external unmotivated forces (hurricanes, sudden wealth, unheralded monsters) instead of protagonist-driven choices (`plugins/screenwriting/skills/sw-story-structure/reference.md:133`).
3. **On-the-Nose Exposition**: Failing to embed exposition within active conflict, leading to explanatory dialogue that violates the cardinal rule: *"Show the controlling idea through action, never state it directly"* (`plugins/screenwriting/skills/sw-premise-theme/SKILL.md:32`).

### Premise & Theme Worksheet Fields

- **Premise Statement Formula**: `[Protagonist Attribute] + [Core Conflict Vector] + [Inevitable Resolution/Theme]` (`plugins/screenwriting/skills/sw-premise-theme/SKILL.md:19`).
- **Controlling Idea Check**: `[Value Polarity achieved at Climax] + BECAUSE + [Primary causal mechanism]` (`plugins/screenwriting/skills/sw-premise-theme/SKILL.md:29`).

Sources: `plugins/screenwriting/skills/sw-premise-theme/reference.md:1-106`, `plugins/screenwriting/skills/sw-story-structure/reference.md:126-137`

---

# Page: Character, Conflict, Dialogue and Scene Craft

# Character, Conflict, Dialogue and Scene Craft

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-character-conflict/SKILL.md
- plugins/screenwriting/skills/sw-character-conflict/reference.md
- plugins/screenwriting/skills/sw-dialogue/SKILL.md
- plugins/screenwriting/skills/sw-dialogue/reference.md
- plugins/screenwriting/skills/sw-scene-craft/reference.md

</details>



This page details the implementation and technical architecture of Layer 1 general dramaturgy skills within `screenwriting-skills`, specifically focusing on `sw-character-conflict`, `sw-dialogue`, and `sw-scene-craft`. These modules formalize medium-agnostic screenwriting theory into structured agent execution instructions, covering three-dimensional character design, conflict webs, subtext generation, dialogue-as-action mechanics, scene objectives, and structural turning points.

---

## 1. Skill Directory Architecture and Plugin Mapping

The skills reside in the plugin's skills directory as isolated markdown-based execution units (`SKILL.md` and auxiliary `reference.md` files). They interpret user prompts and map narrative concepts into concrete writing constraints.

```mermaid
graph TD
    A["UserPrompt"] --> B["AgentRuntime"]
    B --> C["sw-character-conflict/SKILL.md"]
    B --> D["sw-dialogue/SKILL.md"]
    B --> E["sw-scene-craft/reference.md"]
    
    C --> F["EgriThreeDimensionalModel"]
    C --> G["IndickPsychologicalArchetypes"]
    
    D --> H["McKeeThreeLayersOfContent"]
    D --> I["WalterHicksTaboos"]
    
    E --> J["ValueShiftEngine"]
    E --> K["BeatAnalysisMatrix"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
```
Sources: `plugins/screenwriting/skills/sw-character-conflict/SKILL.md:1-10`, `plugins/screenwriting/skills/sw-dialogue/SKILL.md:1-12`, `plugins/screenwriting/skills/sw-scene-craft/reference.md:1-5`

---

## 2. Character Creation and Conflict Webs (`sw-character-conflict`)

The `sw-character-conflict` skill merges Lajos Egri’s structural character framework, William Indick’s psychological archetypes, Robert McKee’s characterization-versus-truth paradigm, and Lu Jun’s eight rules of living characters [plugins/screenwriting/skills/sw-character-conflict/SKILL.md:1-10]().

### Three-Dimensional Character Model
Characters are structured across three mandatory axes defined in `reference.md`:
1. **Physiological**: Sex, age, height, weight, posture, defects, and heredity [plugins/screenwriting/skills/sw-character-conflict/reference.md:9-11]().
2. **Social**: Class, occupation, education, family background, religion, race, and political affiliation [plugins/screenwriting/skills/sw-character-conflict/reference.md:9-12]().
3. **Psychological**: Moral standards, personal premise, frustrations, temperament, complexes, and inner objectives [plugins/screenwriting/skills/sw-character-conflict/reference.md:9-14]().

Character behavior is treated as an emergent property of these dimensions under pressure. The distinction between *characterization* (observable traits) and *true character* (choices made under high pressure) dictates that primary characters must have deep, multi-dimensional conflicts [plugins/screenwriting/skills/sw-character-conflict/SKILL.md:22-26]().

### Conflict Typology and Opposition
The skill enforces the *Unity of Opposites*, requiring that the antagonist possess equal weight, resources, and compelling motivation to challenge the protagonist [plugins/screenwriting/skills/sw-character-conflict/SKILL.md:66-72](). Conflict escalates through four distinct tiers:
- Static vs. Jumping vs. Rising conflict [plugins/screenwriting/skills/sw-character-conflict/SKILL.md:3]().
- Transition ladders moving from disagreement to confrontation and crisis [plugins/screenwriting/skills/sw-character-conflict/reference.md:30-32]().

Sources: `plugins/screenwriting/skills/sw-character-conflict/SKILL.md:1-95`, `plugins/screenwriting/skills/sw-character-conflict/reference.md:1-143`

---

## 3. Dialogue Craft, Subtext, and Voice (`sw-dialogue`)

The `sw-dialogue` skill establishes that dialogue is fundamentally an *action* (dia + legein: action through words), governed by intent, strategy, and subtext [plugins/screenwriting/skills/sw-dialogue/SKILL.md:10]().

### The Three Layers of Content
Dialogue operates across three concentric spheres:
1. **The Said**: Vocabulary, grammar, diction, and emotional cadence [plugins/screenwriting/skills/sw-dialogue/SKILL.md:19]().
2. **The Unsaid**: Conscious concealment; subtext that readers or audiences infer from gaps between words and actions [plugins/screenwriting/skills/sw-dialogue/SKILL.md:19]().
3. **The Unsayable**: Subconscious needs that surface only under extreme pressure or crisis [plugins/screenwriting/skills/sw-dialogue/SKILL.md:19]().

```mermaid
graph TD
    A["DialogueExecution"] --> B["TheSaidLayer"]
    A --> C["TheUnsaidLayer"]
    A --> D["TheUnsayableLayer"]
    
    B --> E["VocabularyAndGrammar"]
    C --> F["SubtextAndConcealment"]
    D --> G["CrisisTriggeredDesires"]
    
    E --> H["CharacterVoice"]
    F --> I["ActionDrivenReaction"]
    G --> H

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
Sources: `plugins/screenwriting/skills/sw-dialogue/SKILL.md:14-25`

### Dialogue Flaws and Constraints
The skill catalogs common dialogue defects and validation rules:
- **On-the-nose writing**: Expressing subtext directly as text [plugins/screenwriting/skills/sw-dialogue/SKILL.md:59]().
- **Exposition abuse**: Using characters to convey information they both already know (violating Walter's principles) [plugins/screenwriting/skills/sw-dialogue/SKILL.md:34]().
- **Character Neutrality**: Enforcing the *Snyder Cover-the-Names Test*, ensuring dialogue can be attributed purely via vocabulary and syntax [plugins/screenwriting/skills/sw-dialogue/SKILL.md:93]().

Sources: `plugins/screenwriting/skills/sw-dialogue/SKILL.md:1-104`, `plugins/screenwriting/skills/sw-dialogue/reference.md:1-60`

---

## 4. Scene Objectives, Turns, and Architecture (`sw-scene-craft`)

Scene construction within the framework depends on establishing a clear character objective, facing antagonist resistance, creating a structural gap between expectation and result, and executing a turning point that alters the scene's value charge [plugins/screenwriting/skills/sw-scene-craft/reference.md:7-24]().

### Value Shifts and Beat Analysis
Scenes are broken down into discrete beats consisting of action-reaction gerund pairs [plugins/screenwriting/skills/sw-dialogue/SKILL.md:3](). Each beat modifies the relational or emotional value of the scene, driving toward a central turning point (the climax of the scene). 

Sources: `plugins/screenwriting/skills/sw-scene-craft/reference.md:7-120`

---

## 5. System-to-Code Execution Mapping

The following diagram bridges natural language craft concepts to the exact code files and execution pathways within the repository structure.

```mermaid
graph TD
    subgraph Natural_Language_Space
        NL1["Character Dimension Design"]
        NL2["Dialogue Subtext & Action"]
        NL3["Scene Objective & Value Shift"]
    end

    subgraph Code_Entity_Space
        CE1["plugins/screenwriting/skills/sw-character-conflict/SKILL.md"]
        CE2["plugins/screenwriting/skills/sw-character-conflict/reference.md"]
        CE3["plugins/screenwriting/skills/sw-dialogue/SKILL.md"]
        CE4["plugins/screenwriting/skills/sw-dialogue/reference.md"]
        CE5["plugins/screenwriting/skills/sw-scene-craft/reference.md"]
    end

    NL1 --> CE1
    NL1 --> CE2
    NL2 --> CE3
    NL2 --> CE4
    NL3 --> CE5

    style Natural_Language_Space fill:none,stroke:#000,stroke-width:1px
    style Code_Entity_Space fill:none,stroke:#000,stroke-width:1px
    style NL1 fill:none,stroke:#000,stroke-width:1px
    style NL2 fill:none,stroke:#000,stroke-width:1px
    style NL3 fill:none,stroke:#000,stroke-width:1px
    style CE1 fill:none,stroke:#000,stroke-width:1px
    style CE2 fill:none,stroke:#000,stroke-width:1px
    style CE3 fill:none,stroke:#000,stroke-width:1px
    style CE4 fill:none,stroke:#000,stroke-width:1px
    style CE5 fill:none,stroke:#000,stroke-width:1px
```
Sources: `plugins/screenwriting/skills/sw-character-conflict/SKILL.md:1-10`, `plugins/screenwriting/skills/sw-dialogue/SKILL.md:1-12`, `plugins/screenwriting/skills/sw-scene-craft/reference.md:1-20`

---

# Page: Truby Anatomy, Genre Anatomy and Format/Adaptation

# Truby Anatomy, Genre Anatomy and Format/Adaptation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-format-adaptation/SKILL.md
- plugins/screenwriting/skills/sw-format-adaptation/reference.md
- plugins/screenwriting/skills/sw-genre-anatomy/SKILL.md
- plugins/screenwriting/skills/sw-genre-anatomy/reference-cases.md
- plugins/screenwriting/skills/sw-genre-anatomy/reference.md
- plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md
- plugins/screenwriting/skills/sw-truby-anatomy/reference.md

</details>



## Purpose and Scope

This page covers section 4.3 of the screenwriting-skills codebase, focusing on medium-agnostic advanced dramaturgy and production preparation. It details three core skills: `sw-truby-anatomy` (John Truby's 22-step organic story anatomy, design principles, and moral argument chains), `sw-genre-anatomy` (genre beat systems, 12 genre topologies, genre mixing, and transcendence rules), and `sw-format-adaptation` (selling script format rules, precise typographic grids, the Fountain output contract, and source-to-script adaptation).

Sources: `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:1-189](), [plugins/screenwriting/skills/sw-genre-anatomy/SKILL.md:1-374](), [plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:1-240]()`

---

## 1. Organic Story Anatomy (`sw-truby-anatomy`)

John Truby's organic anatomy framework diagnoses structural weaknesses in narrative logic by growing the story from the inside out, contrasting with mechanical three-act systems `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:10-18]()`.

### Design Principles and the Organic Spine
* **Designing Principle**: The overarching narrative strategy that expands a premise into deep structure. It combines the story development process with original execution (`designing principle = story process + original execution`) `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:26-27]()`.
* **Seven Key Steps**: The organic spine consisting of Weakness/Need, Desire, Opponent, Plan, Battle, Self-Revelation, and New Equilibrium `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:34-45]()`.
* **Accordion Rule**: Stories may have more or fewer than 22 steps based on type and length, but must never have fewer than 7 key steps `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:48]()`.

### Middle-Act Machinery
The 22-step model introduces critical mid-act machinery absent from basic beat boards:
1. **Fake-Ally Opponent (Step 8)**: An opponent disguised as an ally who exploits the hero's major weakness with double revelations `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:84]()`.
2. **Revelation-and-Decision Pairs (Steps 9/15/17)**: Each revelation must force a decision that alters the hero's desire or motive `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:87]()`.
3. **Ally's Attack (Step 13)**: A narrative device where allies critique the hero's unethical actions, triggering rationalization `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:89-90]()`.
4. **Audience Revelation (Step 16)**: Information revealed to the audience but withheld from the hero, inverting dramatic tension `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:93]()`.
5. **Moral Decision (Step 21)**: A choice between two actions occurring right before the battle, proving the internal self-revelation through conduct `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:95-96]()`.

### Four-Corner Opposition and Moral Arguments
* **Four-Corner Opposition**: Expands beyond simple protagonist-antagonist binaries by placing four characters at structural corners `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:100]()`. Each opponent attacks the hero's weakness using distinct methods, and all four value systems interact dynamically `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:104-106]()`.
* **Moral Argument Chain**: Maps the protagonist's descent or growth from initial moral weakness, first unethical action, ally attacks, and escalating justification to final thematic realization `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:118-130]()`. The hero-opponent power-balance rule ensures that the opponent exerts sufficient pressure to force genuine moral choices `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:131]()`.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    NL1["PremiseAndTheme"] --> NL2["DesigningPrinciple"]
    NL2 --> NL3["SevenKeySteps"]
    NL3 --> NL4["TwentyTwoSteps"]

    sub6["CodeEntitySpace"]
    CE1["sw-premise-theme"] --> CE2["sw-truby-anatomy"]
    CE2 --> CE3["story-bible.md"]
    CE3 --> CE4["terms.md"]

    NL4 -.-> CE2
    NL1 -.-> CE1
```
*Figure 1: Natural Language Space to Code Entity Space mapping for Truby structures and narrative components.*

Sources: `[plugins/screenwriting/skills/sw-truby-anatomy/SKILL.md:1-189](), [plugins/screenwriting/skills/sw-truby-anatomy/reference.md:1-135]()`

---

## 2. Genre Anatomy and Beat Systems (`sw-genre-anatomy`)

Genres are treated as formal beat systems bound to underlying life philosophies rather than mere superficial tropes `[plugins/screenwriting/skills/sw-genre-anatomy/SKILL.md:3-10]()`.

### The Three Rules of Play
1. **Rule 1 (Beat Systems)**: Genres require executing 15 to 25 dedicated plot beats. Tropes are superficial sugar; the beat sequence forms the cake `[plugins/screenwriting/skills/sw-genre-anatomy/SKILL.md:29]()`.
2. **Rule 2 (Genre Mixing)**: Contemporary narratives mix three to four genres (e.g., *Star Wars* combines Fantasy, SF, Western, Myth, and Action) `[plugins/screenwriting/skills/sw-genre-anatomy/SKILL.md:30]()`.
3. **Rule 3 (Transcendence)**: Hitting beats is a necessary but insufficient condition; writers must twist beats, integrate the genre's life philosophy into the theme, or explore its unique story forms `[plugins/screenwriting/skills/sw-genre-anatomy/SKILL.md:31]()`.

### Twelve Genre Families and Topological Structures
The codebase maps twelve major genres across three families (Myth, Crime, and Speculative), each mapped to core flaws, philosophical questions, and plot shapes `[plugins/screenwriting/skills/sw-genre-anatomy/SKILL.md:33-54]`, `[plugins/screenwriting/skills/sw-genre-anatomy/reference.md:7-24]`:
* **Horror**: Focuses on religion/confronting death; protagonist flaw is mental slavery and guilt; linear shape ending in double execution or no self-revelation `[plugins/screenwriting/skills/sw-genre-anatomy/reference.md:9, 47]()`.
* **Action**: Focuses on success and taking action; protagonist flaw is shame culture and the will to violence; fast linear shape driven by a nemesis `[plugins/screenwriting/skills/sw-genre-anatomy/reference.md:12, 97]()`.
* **Crime & Detective**: Focuses on morality, justice, and truth; features spiral or branching structures with ingenious crimes and deep-cover opponents `[plugins/screenwriting/skills/sw-genre-anatomy/reference.md:16, 21]()`.

```mermaid
graph TD
    sub7["NaturalLanguageSpace"]
    NG1["GenreBeatSystem"] --> NG2["TwelveGenres"]
    NG2 --> NG3["GenreMixing"]
    NG3 --> NG4["TranscendencePath"]

    sub8["CodeEntitySpace"]
    CG1["sw-genre-anatomy"] --> CG2["reference.md"]
    CG2 --> CG3["reference-cases.md"]
    CG3 --> CG4["sw-workflow/terms.md"]

    NG4 -.-> CG1
    NG1 -.-> CG2
```
*Figure 2: Natural Language Space to Code Entity Space mapping for Genre metadata and execution.*

Sources: `[plugins/screenwriting/skills/sw-genre-anatomy/SKILL.md:1-374](), [plugins/screenwriting/skills/sw-genre-anatomy/reference.md:1-658](), [plugins/screenwriting/skills/sw-genre-anatomy/reference-cases.md:1-333]()`

---

## 3. Formatting, Page Craft, and Adaptation (`sw-format-adaptation`)

This skill bridges creative output and industry delivery specifications, merging guidelines from Wendy Henson, Richard Walter, Syd Field, Robert McKee, and others `[plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:3-10]()`.

### Selling Scripts vs. Shooting Scripts
Writers produce **selling scripts** (designed to be easily read and to control the reader's cognitive pacing) rather than obsolete shooting scripts cluttered with camera angles, parentheticals, and technical scene numbers `[plugins/screenwriting/skills/sw-genre-anatomy/SKILL.md:14-18]()`, `[plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:14-16]()`.

### Typographic Grid and Element Specifications
Based on US Letter paper and Courier 12 (10 cpi, 6 lines per inch), the standard layout strictly enforces positioning `[plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:47-59]()`:
* **Page Margins**: Left 1.5 inches (for binding), Right 1.0 inch, Top/Bottom 1.0 inch `[plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:51]()`.
* **Scene Headings**: Flush left at 1.5 inches, uppercase (`INT. COFFEE SHOP - DAY`) `[plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:52]()`.
* **Action Paragraphs**: Left-aligned at 1.5 inches, spanning 6.0 inches in width (~60 characters per line) `[plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:53]()`.
* **Character Names**: Indented at 3.7 inches (fixed position, not centered) `[plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:54]()`.
* **Dialogue Blocks**: Indented at 2.5 inches with a 3.5-inch width (~35 characters per line) `[plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:56]()`.

### The Fountain Output Contract
Agent-generated scripts default to **Fountain pure text format (`.fountain`)** for version control and cross-platform compatibility `[plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:86-88]()`. 
* Because Fountain relies on capitalization and English tokens (`INT.` / `EXT.`) to parse elements, **Chinese scripts require forced markers**: period (`.`) for scene headers, at-sign (`@`) for character names, and greater-than (`>`) for transitions `[plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:97-98]()`.

### Asian Industry Formats
* **Chinese Scene-Number System (场号制)**: Standard mainland film/TV format using explicit scene numbers (`1. 日 内 沈越家·客厅`), character lists, action prefix `△`, and name-colon dialogue lines `[plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:104-113]()`.
* **Japanese Format**: Utilizes "Column" (`柱` denoted by `○`), "Toyogaki" (`ト書き` action lines), and "Serifu" (`セリフ` dialogue) `[plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:115-116]()`.

Sources: `[plugins/screenwriting/skills/sw-format-adaptation/SKILL.md:1-240](), [plugins/screenwriting/skills/sw-format-adaptation/reference.md:1-254]()`

---

# Page: Layer 2 — Medium Layer

# Layer 2 — Medium Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-hangdang.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-shisanzhe.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md
- plugins/screenwriting/skills/sw-series-structure/SKILL.md

</details>



Layer 2 establishes medium-specific structural frameworks for television series and Chinese opera forms (Banqiang and Qupai systems). It defines how abstract general dramaturgy from Layer 1 translates into serialized broadcast constraints or formal theatrical mechanics without corrupting the underlying principles.

For details on individual medium modules, see the child pages:
- [Series and Television Skills](#5.1) — covering episode/season structure, series engines, franchise bibles, writers' rooms, and sitcom comedy.
- [Chinese Opera: Banqiang System](#5.2) — covering `banshi` metres, `shisanzhe` rhymes, `luogu` percussion, and `hangdang` role types.
- [Chinese Opera: Qupai System](#5.3) — covering `qupai` tune patterns, `taoshu` suites, and formal rules for `zaju`, `chuanqi`, and `kunqu`.

---

## Overview of Medium Layer Architecture

The Medium Layer bridges high-level narrative intent with distinct production formats. While Layer 1 provides medium-agnostic tools (e.g., premise, theme, core conflict), Layer 2 applies rigid structural boundaries enforced by broadcast windows, commercial breaks, or theatrical vocal systems.

```mermaid
graph TD
    A["Layer1_General_Dramaturgy"] --> B["Layer2_Medium_Layer"]
    B --> C["sw-series-structure"]
    B --> D["sw-series-engine-bible"]
    B --> E["sw-chinese-opera-banqiang"]
    B --> F["sw-chinese-opera-qupai"]
    C --> G["plugins/screenwriting/skills/sw-series-structure/SKILL.md"]
    E --> H["plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md"]
```

Sources: [plugins/screenwriting/skills/sw-series-structure/SKILL.md:1-16](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:1-43]()

---

## The Medium-Boundary Rule

A core function of Layer 2 is defining the **Medium-Boundary Table**, which dictates whether a general dramaturgy rule from Layer 1 applies directly, requires inversion, or is entirely invalid in a specific medium context (such as Chinese opera).

```mermaid
graph TD
    NL["Natural Language Concept"] --> MB["Medium Boundary Rule (sw-chinese-opera-banqiang/SKILL.md)"]
    MB --> ST["Structural Adaptations (zhang-guo p0223)"]
    MB --> LT["Technical Structures (fan p0318)"]
    MB --> RT["Runtime Enforcement"]
    RT --> CodeRef["plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:44-69"]
```

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:44-69]()

---

## 5.1 Series and Television Skills

Television writing requires tighter structural packaging than feature films due to recurring character engines, act-out requirements, and episodic-to-seasonal arcs. 

- **Structure & Pacing**: Handled by `sw-series-structure`, which governs teasers, cold opens, act grids (4-act, 5-act, 6-act), cliffhangers, and A/B/C story weaving [plugins/screenwriting/skills/sw-series-structure/SKILL.md:1-48]().
- **Engines & Bibles**: Handled by `sw-series-engine-bible`, focusing on the core series engine, franchise elements, and bible generation.
- **Collaboration & Formats**: Handled by `sw-writers-room` for room dynamics and `sw-sitcom-comedy` for multi-cam/single-cam joke mechanics and pacing.

For details, see [Series and Television Skills](#5.1).

Sources: [plugins/screenwriting/skills/sw-series-structure/SKILL.md:1-48]()

---

## 5.2 Chinese Opera: Banqiang System

The Banqiang system (`sw-chinese-opera-banqiang`) governs vocal and dramatic construction for genres like Peking opera, Yu opera, and Yue opera, where sung passages rely on paired seven- or ten-character lines varied by metrical structure (`banshi`) rather than fixed tune patterns.

- **Technical Concepts**: Relies on `banshi` metres, `shisanzhe` rhyme dictionaries, `luogu` percussion markers, and `hangdang` role types.
- **Case Studies**: Supported by `sw-chinese-opera-banqiang-cases` for full-script structural breakdowns.

For details, see [Chinese Opera: Banqiang System](#5.2) and [Banqiang Case Library](#5.2.1).

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:1-70](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md:1-30]()

---

## 5.3 Chinese Opera: Qupai System

The Qupai system (`sw-chinese-opera-qupai`) handles forms such as Yuan zaju, southern drama (`chuanqi`), and Kunqu, where lyrics are fitted into pre-existing melodic tune patterns (`qupai`) organized into suites (`taoshu`). 

- **Technical Concepts**: Focuses on `tizhi` (system/institution rules) and `jinji` (prohibitions) across traditional theatrical genres.
- **Case Studies**: Supported by `sw-chinese-opera-qupai-cases` for classical script analyses.

For details, see [Chinese Opera: Qupai System](#5.3) and [Qupai Case Library](#5.3.1).

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:31-42]()

---

# Page: Series and Television Skills

# Series and Television Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-series-engine-bible/SKILL.md
- plugins/screenwriting/skills/sw-series-engine-bible/reference-documents.md
- plugins/screenwriting/skills/sw-series-engine-bible/reference-samples.md
- plugins/screenwriting/skills/sw-series-engine-bible/reference.md
- plugins/screenwriting/skills/sw-series-structure/SKILL.md
- plugins/screenwriting/skills/sw-series-structure/reference.md
- plugins/screenwriting/skills/sw-sitcom-comedy/SKILL.md
- plugins/screenwriting/skills/sw-sitcom-comedy/reference.md
- plugins/screenwriting/skills/sw-writers-room/SKILL.md
- plugins/screenwriting/skills/sw-writers-room/reference.md

</details>



## Purpose and Scope

Section 5.1 covers Layer 2 medium-specific screenwriting skills dedicated to television series and episodic formats [plugins/screenwriting/skills/sw-series-engine-bible/SKILL.md:1-13](), [plugins/screenwriting/skills/sw-series-structure/SKILL.md:1-16](), [plugins/screenwriting/skills/sw-writers-room/SKILL.md:1-16](), [plugins/screenwriting/skills/sw-sitcom-comedy/SKILL.md:1-12](). The scope encompasses franchise and engine design (`sw-series-engine-bible`), episode/season structure and act-outs (`sw-series-structure`), writers' room dynamics and production workflows (`sw-writers-room`), and half-hour sitcom/comedy mechanics (`sw-sitcom-comedy`). 

This layer enforces the **medium-boundary rule**: it leaves Layer 1 general dramaturgy (premise, theme, character, dialogue, scene craft) untouched while providing specialized data models, document specifications, and structural grids for serialized storytelling [plugins/screenwriting/skills/sw-series-engine-bible/SKILL.md:10-12](), [plugins/screenwriting/skills/sw-series-structure/SKILL.md:15-16]().

### Diagram: Natural Language Space to Code Entity Space (Series Skill Mapping)

```mermaid
graph TD
    "UserTelevisionRequest" --> "swWorkflowOrchestrator"
    "swWorkflowOrchestrator" --> "swSeriesEngineBibleSkill"
    "swWorkflowOrchestrator" --> "swSeriesStructureSkill"
    "swWorkflowOrchestrator" --> "swWritersRoomSkill"
    "swWorkflowOrchestrator" --> "swSitcomComedySkill"
    "swSeriesEngineBibleSkill" --> C1["plugins/screenwriting/skills/sw-series-engine-bible/SKILL.md"]
    "swSeriesStructureSkill" --> C2["plugins/screenwriting/skills/sw-series-structure/SKILL.md"]
    "swWritersRoomSkill" --> C3["plugins/screenwriting/skills/sw-writers-room/SKILL.md"]
    "swSitcomComedySkill" --> C4["plugins/screenwriting/skills/sw-sitcom-comedy/SKILL.md"]
```

Sources: [plugins/screenwriting/skills/sw-series-engine-bible/SKILL.md:1-13](), [plugins/screenwriting/skills/sw-series-structure/SKILL.md:1-16](), [plugins/screenwriting/skills/sw-writers-room/SKILL.md:1-16](), [plugins/screenwriting/skills/sw-sitcom-comedy/SKILL.md:1-12]()

---

## 1. Franchise, Engine, and Bible Architecture (`sw-series-engine-bible`)

The `sw-series-engine-bible` skill manages the transition from a raw idea to a sellable series design [plugins/screenwriting/skills/sw-series-engine-bible/SKILL.md:1-10](). 

### Core Components
* **Franchise Definition**: Defined as `concept + conflict + theme + story pattern` [plugins/screenwriting/skills/sw-series-engine-bible/SKILL.md:52](). Concepts are mere containers; conflict must operationalize a debatable theme rather than abstract concepts [plugins/screenwriting/skills/sw-series-engine-bible/SKILL.md:53-56]().
* **Story Pattern**: The recurring structural shape of an episode (e.g., Sons of Anarchy protecting three distinct families) [plugins/screenwriting/skills/sw-series-engine-bible/SKILL.md:69]().
* **Engines and Licenses to Intervene**: An engine requires characters to have agency/license to interfere in others' lives (e.g., arrest, diagnose, defend) [plugins/screenwriting/skills/sw-series-engine-bible/SKILL.md:67]().
* **Testing Sustainability**: Utilizes metrics such as the 6-episode test, 99-stories check, 100-episode broadcast test, and the materialist **engine loss of pressure** metric for serialized long-form dramas [plugins/screenwriting/skills/sw-series-engine-bible/SKILL.md:71-80]().

### Document Hierarchy and Specifications
Series packaging relies on a three-tier document progression defined by Blum and Oberg [plugins/screenwriting/skills/sw-series-engine-bible/reference.md:10](), [plugins/screenwriting/skills/sw-series-engine-bible/reference-samples.md:5-21]():
1. **Concept**: Arena, characters, and conflict blueprint [plugins/screenwriting/skills/sw-series-engine-bible/reference.md:10]().
2. **Series Presentation / Pitch Document**: Combines concept, arena, character profiles, pilot synopsis, and future story samples (e.g., Rabkin's 10-section Mooresville pitch document) [plugins/screenwriting/skills/sw-series-engine-bible/reference.md:10](), [plugins/screenwriting/skills/sw-series-engine-bible/reference-documents.md:5-25]().
3. **Series Bible**: Contains completed pilot script, character arcs, and step-out outlines (Oberg's 12-component spec: title $\le 3$ words, logline $\le 3$ lines, overview, character breakdowns, story world, pilot story, season/series arcs, tone/genre, episode loglines, package, pitch deck) [plugins/screenwriting/skills/sw-series-engine-bible/reference-samples.md:23-41]().

### Diagram: Series Documentation and Pipeline Data Flow

```mermaid
graph TD
    ConceptInput["RawIdeaConcept"] --> PresentationDoc["SeriesPresentationPitchDoc"]
    PresentationDoc --> BibleDoc["PitchBible12Components"]
    BibleDoc --> PilotScript["PilotScriptProductionDraft"]
    PilotScript --> WritersRoomPipeline["WritersRoomBreakStoryPipeline"]
```

Sources: [plugins/screenwriting/skills/sw-series-engine-bible/SKILL.md:1-88](), [plugins/screenwriting/skills/sw-series-engine-bible/reference.md:8-67](), [plugins/screenwriting/skills/sw-series-engine-bible/reference-documents.md:5-25](), [plugins/screenwriting/skills/sw-series-engine-bible/reference-samples.md:5-41]()

---

## 2. Episodic and Seasonal Structure (`sw-series-structure`)

The `sw-series-structure` skill governs act configuration, page anchors, teasers, and information management tools across episodes and seasons [plugins/screenwriting/skills/sw-series-structure/SKILL.md:1-10]().

### Structural Differences and Containers
Television structure requires higher compression than feature films (target: $\sim 2$ pages per scene) [plugins/screenwriting/skills/sw-series-structure/SKILL.md:39](). Acts function primarily as logistical commercial containers (`story format`), while structural act-outs serve as dramatic pacing tools [plugins/screenwriting/skills/sw-series-structure/SKILL.md:44]().

### Broadcast Act Grids and Page Anchors
Traditional one-hour scripts follow four-to-six act configurations with strict page anchors [plugins/screenwriting/skills/sw-series-structure/SKILL.md:56](), [plugins/screenwriting/skills/sw-series-structure/reference.md:41-43]():
* **Act One**: Establishes characters, conflict, and stakes (closes around page 17-18) [plugins/screenwriting/skills/sw-series-structure/reference.md:43]().
* **Act Two**: Pushes the story in an unexpected direction (closes around page 30) [plugins/screenwriting/skills/sw-series-structure/reference.md:43]().
* **Act Three**: False victory/crisis point (closes around page 45) [plugins/screenwriting/skills/sw-series-structure/reference.md:43]().
* **Act Four / Epilogue**: Resolution and hanging question/cliffhanger (closes around page 55-65) [plugins/screenwriting/skills/sw-series-structure/reference.md:43]().

### Streaming Hidden Acts
For premium and SVOD scripts that omit explicit act headings, structure is verified via **three hidden act criteria** [plugins/screenwriting/skills/sw-series-structure/SKILL.md:83-85]():
1. Story day / time-block markers (`day one` / `day two`).
2. Geographic or transportation shifts.
3. Core question/power-transfer turns at the end of blocks, ensuring every act boundary transfers information or authority [plugins/screenwriting/skills/sw-series-structure/SKILL.md:85]().

Sources: [plugins/screenwriting/skills/sw-series-structure/SKILL.md:1-108](), [plugins/screenwriting/skills/sw-series-structure/reference.md:1-94]()

---

## 3. Writers' Room and Production Workflow (`sw-writers-room`)

The `sw-writers-room` skill operationalizes the collaborative environment where scripts are conceived, broken, written, and rewritten under strict schedules [plugins/screenwriting/skills/sw-writers-room/SKILL.md:1-16]().

### Showrunner Authority and Room Culture
The showrunner acts as an empowered writer-producer maintaining creative consistency across writing, filming, and editing [plugins/screenwriting/skills/sw-writers-room/SKILL.md:52](). Rooms operate on collaborative methods such as the 35-beat board with cut-and-paste index cards (David Chase), the 10-chair 6-week seasonal pound-out (John Wells), and the mega-chart "maybe" culture (Jesse Armstrong) [plugins/screenwriting/skills/sw-writers-room/reference.md:7-18]().

### Document Chain and Draft Discipline
1. **Leave-Behind / Story Area**: A concise 1-page summary capturing protagonist conflicts and thematic hooks used for secondary pitching [plugins/screenwriting/skills/sw-writers-room/reference.md:29]().
2. **Beat Sheet / Outline**: Breaks scenes per act (typically 6-7 scenes per act across 4 acts) yielding a 6-20 page production blueprint [plugins/screenwriting/skills/sw-writers-room/reference.md:36]().
3. **The 14-Day Draft**: Following outline approval, scripts are generated at a rate of roughly 2 beats/day over 14 working days [plugins/screenwriting/skills/sw-writers-room/reference.md:47]().
4. **Notes and Revision Discipline**: Managing notes via priority ranking (showrunner $\to$ studio $\to$ network), utilizing colored revision pages (pink, blue, green) and maintaining cut-out files for excised material [plugins/screenwriting/skills/sw-writers-room/reference.md:57-58]().

Sources: [plugins/screenwriting/skills/sw-writers-room/SKILL.md:1-75](), [plugins/screenwriting/skills/sw-writers-room/reference.md:1-67]()

---

## 4. Sitcom and Half-Hour Comedy Mechanics (`sw-sitcom-comedy`)

The `sw-sitcom-comedy` skill handles half-hour television formats, joking mechanics, predicament design, and multi-cam versus single-cam configurations [plugins/screenwriting/skills/sw-sitcom-comedy/SKILL.md:1-12]().

### Premise-Driven Comedy and Three-Layer Architecture
Comedy is built into the premise rather than added via dialogue [plugins/screenwriting/skills/sw-sitcom-comedy/SKILL.md:10](). 
* **Layer 1 (Premise)**: Establishing joke-producing machines via enduring predicaments (The Big Lie, The Big Secret, A Rock and a Hard Place, Trapped in a Space) and character mixes (Role Reversal, Fish Out of Water, Odd Coupling) [plugins/screenwriting/skills/sw-sitcom-comedy/SKILL.md:67](), [plugins/screenwriting/skills/sw-sitcom-comedy/reference.md:24-28]().
* **Layer 2 (Sequence/Scene)**: Compounding story predicaments and stirring up character mixes to escalate tension exponentially [plugins/screenwriting/skills/sw-sitcom-comedy/SKILL.md:80]().
* **Layer 3 (Dialogue/Action)**: Executing setup and punchline mechanics [plugins/screenwriting/skills/sw-sitcom-comedy/SKILL.md:63]().

### Joke Mechanics and Format Constraints
* **Setups**: Require plausible normal statements with a two-stage development and zero premature giveaway of the punch [plugins/screenwriting/skills/sw-sitcom-comedy/SKILL.md:91-95]().
* **Punchlines**: Deliver a sudden twist providing both sense and nonsense, placing punch words at the absolute end of the sentence [plugins/screenwriting/skills/sw-sitcom-comedy/SKILL.md:100-102]().
* **Format Parameters**: Single-camera scripts run 27-30 pages; multi-camera tape scripts run 45-50 pages with double-spaced dialogue cues and capitalized character staging [plugins/screenwriting/skills/sw-sitcom-comedy/reference.md:5-17]().

Sources: [plugins/screenwriting/skills/sw-sitcom-comedy/SKILL.md:1-106](), [plugins/screenwriting/skills/sw-sitcom-comedy/reference.md:1-119]()

---

# Page: Chinese Opera: Banqiang System

# Chinese Opera: Banqiang System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-common.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-hangdang.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-shisanzhe.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-yuju-difang.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md

</details>



## Purpose and Scope

This page provides a high-level overview of the `sw-chinese-opera-banqiang` skill, which governs playwriting for banqiang-system Chinese opera (板腔体：京剧、豫剧、越剧、秦腔、评剧、沪剧、淮剧、川剧弹戏) [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:1-4]. Unlike the fixed tune-pattern system (*qupai*), the banqiang system structures sung passages through variable metres (*banshi*) applied to paired seven- or ten-character lines [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:3, plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:31-38]. 

This is a **PARENT page**. Detailed full-script analyses and regional case studies are covered in the child page:
- For details, see [Banqiang Case Library](#5.2.1) (`sw-chinese-opera-banqiang-cases`) [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:3].

---

## Architecture of Banqiang System

The banqiang skill integrates theoretical frameworks, metre registries, rhyme tables, and actor role type constraints across several modular files within the codebase. 

```mermaid
graph TD
    sub-SKILL["sw-chinese-opera-banqiang/SKILL.md"] --> ref-core["reference.md"]
    sub-SKILL --> ref-rhyme["reference-shisanzhe.md"]
    sub-SKILL --> ref-role["reference-hangdang.md"]
    sub-SKILL --> ref-shared["reference-common.md"]
    sub-SKILL --> ref-local["reference-yuju-difang.md"]
    
    ref-core -->|BanshiDatabases| MetreEngine["Metre & Rhythm Mapping"]
    ref-rhyme -->|ThirteenRhymes| RhymeChecker["Shisanzhe Validation"]
    ref-role -->|FiveFactors| RoleSystem["Hangdang Role Constraints"]
    ref-shared -->|ThreeCharacteristics| DramaturgyLayer["Virtual/Real & Imagery Scales"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Code and data entity structure for the banqiang system methodology.*

Sources: `plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:1-24`, `plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md:1-10`

---

## 1. Technical Structure & Metre Systems (板式)

The banqiang system relies on musical metres (*banshi*) to govern the emotional progression and narrative tempo of sung passages. Rather than filling fixed melodic templates, writers construct paired lines (upper and lower sentences) that expand or contract according to specific metre rules [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:31-38].

The codebase categorizes these through comprehensive metadata tables covering the Erhuang and Xipi systems, as well as regional variants such as Henan Yu opera's 54 sub-metres [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md:10-73, plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-yuju-difang.md:17-105]. Each metre dictates specific rhythmic constraints, line counts, and placement within a scene's emotional arc [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md:75-110].

```mermaid
graph LR
    InputText["LyricDraft"] --> ParseMetre["reference.md banshi selection"]
    ParseMetre --> Erhuang["Erhuang Series: Slow/Original/Sanban"]
    ParseMetre --> Xipi["Xipi Series: Erliu/Kuaiban/Yaoban"]
    ParseMetre --> Local["Regional: Yu Opera 54 Metres"]
    
    Erhuang --> OutputStage["Stage Performance Interface"]
    Xipi --> OutputStage
    Local --> OutputStage

    classDef default stroke:#000,fill:none;
```
*Figure 2: Metre selection and validation pipeline connecting draft text to musical performance structures.*

Sources: `plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md:10-110`, `plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-yuju-difang.md:17-105`

---

## 2. Rhyme Systems & Lyric Craft (唱词与十三辙)

Lyric writing in the banqiang system is bound by strict rhyming conventions known as the Thirteen Rhymes (*Shisanzhe*), paired with precise tone-matching rules for upper and lower lines [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:3]. Upper line endings typically take deflected tones (*ze*) and do not strictly require rhymes, whereas lower line endings must take level tones (*ping*) and adhere strictly to the chosen rhyme category [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md:6].

The `reference-shisanzhe.md` module provides a programmatic mapping of high-frequency vocabulary across the thirteen rhyme groups, handling tonal classifications, entering tone (*rusheng*) exceptions, and dual-pronunciation words [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-shisanzhe.md:1-49].

Sources: `plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:3`, `plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-shisanzhe.md:1-49`

---

## 3. Role Types & Actor Interfaces (行当)

In Chinese opera, characterization is inseparable from the traditional role types (*hangdang*). Defined by Zhang Geng and Guo Hancheng's five-factor framework (natural attributes, social attributes, stylistic decorum, aesthetic evaluation, and technical specialization), the choice of hangdang instantly invokes an entire system of physical and vocal performance conventions [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-hangdang.md:11-30].

Writers must tailor dialogue, vocal ranges, and physical actions to specific role subdivisions—such as the six branches of *xiaosheng* or the diverse categories of *dan* and *jing* [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-hangdang.md:58-105]. The script functions as an interface with the performer, dictating physical markers, prop handling, and emotional staging constraints [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:3, plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-hangdang.md:11-20].

Sources: `plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:3`, `plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-hangdang.md:11-105`

---

## 4. Percussion and Stage Rhythm (锣鼓与共用层)

Percussion (*luogu*) acts as the structural spine of banqiang opera, managing scene transitions, physical combat, and punctuation between sung passages [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:3, plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-common.md:21-32]. 

The shared methodological layer (`reference-common.md`) establishes foundational dramaturgical principles that govern both banqiang and qupai systems:
- **Three Characteristics & Imagery Theory**: Integrating song, speech, dance, and combat into a unified poetic medium where virtual staging replaces physical realism [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-common.md:11-70].
- **Two Artistic Scales**: Balancing virtual/real execution (*xu/shi*) and abstract/concrete writing based on emotional relevance rather than mechanical time [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-common.md:93-134].

Sources: `plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:3`, `plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-common.md:11-134`

---

## 5. Banqiang Case Library Linkage

For complete script breakdowns, structural evaluations, and practical applications of the banqiang methodology across traditional and contemporary repertoires (including *Baishezhuan*, *Chaoyanggou*, *Jingju*, *Panjinlian*, *Yueju*, and local opera cases), consult the dedicated child page:

- [Banqiang Case Library](#5.2.1) (`sw-chinese-opera-banqi-cases`) [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:3]

Sources: `plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:1-4`

---

# Page: Banqiang Case Library

# Banqiang Case Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-baishezhuan.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chaoyanggou.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chuangzuoji.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-difangxi.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-yueju.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-panjinlian.md

</details>



## Purpose and Scope
This page documents the technical implementation and corpus architecture of `sw-chinese-opera-banqiang-cases`, the worked full-length script corpus and creation records for the Banqiang (板腔体) system within the `screenwriting-skills` framework [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:1-4](). It provides empirical reference data, aria statistics, rhyme schemes, and structural breakdowns for classic, modern, and contemporary experimental opera texts. Methodological rules are defined in `sw-chinese-opera-banqiang`, whereas this page governs the canonical text analyses, version diffs, and authorial creation records [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:10]().

---

## 1. Corpus Architecture and Reference File Routing

The skill is structured around a central manifest (`SKILL.md`) that delegates technical analyses to dedicated Markdown reference files based on genre, author, and regional system [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:10-12](). 

```mermaid
graph TD
    A["sw-chinese-opera-banqiang-cases/SKILL.md"] --> B["reference-jingju.md"]
    A --> C["reference-baishezhuan.md"]
    A --> D["reference-chaoyanggou.md"]
    A --> E["reference-panjinlian.md"]
    A --> F["reference-luo-yueju.md"]
    A --> G["reference-luo-difangxi.md"]
    A --> H["reference-chuangzuoji.md"]
    B --> B1["Suolinnang Banshi & Aria Count"]
    B --> B2["Shajiabang Two-Version Diff"]
    C --> C1["Baishezhuan 16-Scene Breakdown"]
    D --> D2["Chaoyanggou 50 Arias & Rhymes"]
    E --> E1["Panjinlian 14 Structural Units"]
    F --> F1["Li Qingzhao Word-Match Framework"]
    G --> G1["Jinlong yu Fuyou Allegory Units"]
    H --> H1["Weng Ouhong & Fan Junhong Index"]

    classDef default stroke:#333,fill:none;
```
*Figure 1: Natural Language Space to Code Entity Space mapping natural opera scripts to structured markdown reference entities (`reference-*.md`).*

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:1-12]()

---

## 2. Jingju Corpora: *Suolinnang* and *Shajiabang*

The Jingju corpus establishes benchmarks for aria distribution in classical aria-heavy plays (*Suolinnang*) and structural modernization (*Shajiabang*) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:31-70]().

### *Suolinnang* (锁麟囊) Structural Layout
- **Version Base**: Revised score edition edited by Wang Yinqiu and transcribed by Gu Yongxiang (Shanghai Wenyi, 1983), representing the post-premiere canonical score rather than the 1940 premiere script [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:33]().
- **Structural Distribution**: 12 scenes, 65 arias spanning ~196 lines [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:35]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md:16-30](). Four scenes contain zero arias (Scenes 1, 4, 6, 8), while Scene 12 concentrates 28 arias (43% of the text) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:35]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md:16-30]().
- **Aria Mechanics**: Only 20 of 65 arias are metred board-songs (上板段), while free-rhythm sanban and yaoban account for 40% (27 arias) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:37]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md:31](). The `[Erliu]` (二六) metre appears exactly twice, symmetrically bracketing the structural arc (Scene 5 and Scene 12), always immediately following `[Liushui]` (流水) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:37]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md:136]().

### *Shajiabang* (沙家浜) Modernization Mechanics
- **Version Base**: 1965 August text (China Theater Publishing House), featuring 10 scenes and 36 arias, distinct from the 1970 Red Flag canonical text [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:53]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md:6]().
- **Aria-Dialogue Functional Split**: Xipi (西皮) is assigned to physical action and direct confrontation, whereas Erhuang (二黄) is restricted to retrospective narration and psychological entrapment (all four Erhuang arias fail to advance plot) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:57]().
- **Rhyme System Constraints**: Exactly 7 rhyme groups are used across 36 arias. The *Jiangyang* (江阳) group dominates with 15 arias; every scene operates under a strict single-rhyme constraint where rhyme switching signals a scene boundary or line transition [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:57]().

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:31-70](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-jingju.md:1-148]()

---

## 3. Traditional Adaptation & Versioning: *Baishezhuan*

Tian Han's 1955 edition of *Baishezhuan* (作家出版社, 16 scenes) serves as the baseline for traditional script revision, contrasting with modified online texts [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:73]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-baishezhuan.md:1-5]().

```mermaid
graph TD
    A["Raw Traditional Material"] --> B["Audit Layer 1: Retention List"]
    A --> C["Audit Layer 2: Relocation & Deletion"]
    A --> D["Audit Layer 3: New Structural Insertion"]
    B --> E["Retain Traditional Paizi & Dingchangshi"]
    C --> D1["Delete 'Jianyao' Scene"]
    C --> D2["Relocate Duet into 'Shiyi'"]
    D --> F1["Add Wind God Escorting Xuxian"]
    D --> F2["Insert Xuxian Fanyipi Aria"]

    classDef default stroke:#333,fill:none;
```
*Figure 2: Three-Column Audit Pipeline for Traditional Opera Adaptation mapped from Tian Han's methodological practice.*

- **Scene Length Proportions**: Spans extreme inequalities. The longest scenes—*Duanqiao* (15 pages), *Jiubian* (11 pages), and *Youhu* (10 pages)—map directly to the three turning points of the Bai-Xu relationship, while functional transit scenes (*Shoushan*, *Shuidou*, *Dujiang*) occupy 2 pages each [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:75]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-baishezhuan.md:9-29]().
- **Wang Yaoqing's Five Rules**:
  1. Lyrics need not be overly rigid to allow melodic room for vocal styling [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:81]().
  2. Cut redundant scenes (e.g., *Jianyao*) but preserve core duets by relocating them into subsequent scenes (*Shiyi*) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:81]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-baishezhuan.md:77]().
  3. Precise lexical edits alter subtext (e.g., changing "ancestor protects him" to "facing toward him") [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:81]().
  4. Integration of non-standard boards (*Gaobaizi*) without genre conflict [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:81]().
  5. Whole-scene acoustic shifts between Xipi and Erhuang [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:81]().

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:71-90](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-baishezhuan.md:1-117]()

---

## 4. Vernacular Integration & Dialect Scaling: *Chaoyanggou*

Yang Lanchun's *Chaoyanggou* (人民文学出版社 1978 rev. ed., 9 scenes, 50 arias) demonstrates how vernacular speech and regional dialects enter operatic lyricism [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:92-98]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chaoyanggou.md:1-24]().

- **Singing-to-Dialogue Ratio**: Ranges from 8:92 in Scene 5 (mass crowd scenes relying on speech) to 73:26 in Scene 8 (intense mother-daughter confrontation relying on arias), proving the structural rule: *ensemble scenes use dialogue, polarized duels use arias* [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:96]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chaoyanggou.md:13-27]().
- **Metrical Distribution**: The `[Erban]` (二八板) family dominates with 11 distinct usages (medium, fast, slow, Eastern/Western Henan styles), while slow boards are strictly sequestered to opening soliloquies and off-stage choruses [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:98]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chaoyanggou.md:90-94]().
- **Rhyme Tolerances**: Lower bounds on vernacular art require 100% rhyme matching on line endings (lower lines) and ~50% on upper lines, accepting wide rhymes (*kuandie*), dialect alignment, and intra-aria rhyme shifts across 50 arias without strict enforcement of classical strictures [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:98]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chaoyanggou.md:35-37]().

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:92-98](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chaoyanggou.md:1-103]()

---

## 5. Absurdity and Trans-Spatial Dramaturgy: *Panjinlian*

Wei Minglun’s *Panjinlian* (北方文艺出版社 1987) establishes an absurd, trans-spatial Sichuan opera model across 14 non-sequential structural units [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-panjinlian.md:1-33]().

- **Trans-Spatial Character Table**: Incorporates non-diegetic commentators (Shi Nai'an, Lu Shasha, Jia Baoyu, Anna Karenina, Wu Zetian, Tang Cheng) who share the physical stage via an elevated cloud-platform (*Yuntai*) without altering the historical storyline [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-panjinlian.md:36-52]().
- **Bangqiang (帮腔) Functions**: Off-stage ensemble backing does not merely maintain rhythm; it functions as an objective moral narrator, subtext translator, and psychological foil that breaks dramatic illusion [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-panjinlian.md:64-102]().
- **Sichuan Rhyme Adjustments**: Operates on Sichuan Mandarin phonology where front/back nasal endings merge (e.g., *Renchen* and *Zhongdong* rhyme together) and entering tones map to oblique categories, requiring distinct evaluation rules compared to standard Mandarin rhyme dictionaries [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-panjinlian.md:57]().

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-panjinlian.md:1-102]()

---

## 6. Contemporary Regional Opera & Yueju Corpora

The corpus includes modern Yueju works by Luo Huaizhen (*Li Qingzhao*, *Zhenjia Fuma*) and regional pieces (*Jinlong yu Fuyou*, *Dianqi*) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:12]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-yueju.md:1-6]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-difangxi.md:1-6]().

### Yueju Word-Match Framework (*Li Qingzhao*)
- **Structure**: 7 scenes corresponding to 7 Ci poems, where each poem frames the dramatic boundaries of the scene [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-yueju.md:11]().
- **Aria-Dialogue Interface**: Every lyric segment begins with an explicit vocative or conversational prefix (e.g., "Mingchang ya—", "Zhao gongzi ya—"), establishing a strict rule for bridging spoken text to sung meter [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-yueju.md:124]().

### Regional Opera Allegory (*Jinlong yu Fuyou*)
- **Structure**: 7 units (Prologue, 5 Acts, Epilogue) set in an unnamed pre-dynastic feudal state using allegorical character names (*Jinlong* as royal power, *Fuyou* as ephemeral life) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-difangxi.md:11-25]().
- **Prop Chain Integration**: A single physical helmet functions as cooking pot, proof of lineage, instrument of mutilation, and the final visual motif of cyclic political corruption [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-difangxi.md:116]().

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-yueju.md:1-127](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-luo-difangxi.md:1-120]()

---

## 7. Authorial Creation Records and Adaptation Logs

The corpus indexes Weng Ouhong's 50+ creation notes (*Bianju Shengyai*) and Fan Junhong's adaptation essays, capturing metadata on commercial viability versus structural purity [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chuangzuoji.md:1-55]().

- **Weng Ouhong’s Structural Rule for Remakes**: When adding book-ends to traditional skeleton plays (*Guzi laoxi*), the success criterion for new material is that *it must be indistinguishable from the original text* [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chuangzuoji.md:31]().
- **Actor-Driven Architecture**: Plays are tailored strictly to actor line-type hierarchies (e.g., balancing supporting Chou roles to carry comedic relief in tragic frameworks, as in *Suolinnang*) [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/SKILL.md:35]() [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chuangzuoji.md:33]().

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang-cases/reference-chuangzuoji.md:1-55]()

---

# Page: Chinese Opera: Qupai System

# Chinese Opera: Qupai System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai/reference-jinji.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai/reference-taoshu.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai/reference-tizhi.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai/reference.md

</details>



## Purpose and Scope

This page documents the **sw-chinese-opera-qupai** methodology, which governs Chinese opera playwriting using the **qupai system (曲牌体)** [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:3-10](). Unlike the banqiang system (which relies on paired lines and metre variations across bands) [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:10](), the qupai system requires sung text to be fitted into fixed tune patterns (*填词*) with strict constraints on structure, suite sequencing (*套数*), and modal systems (*宫调*) [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:3-10](). 

As a parent page, this document provides a high-level overview of the architectural components, structural branches, and compositional rules. For detailed script analyses of masterworks such as *The Peony Pavilion*, *The Peach Blossom Fan*, and *The Palace of Eternal Life*, see [Qupai Case Library](#5.3.1).

```mermaid
graph TD
    A["sw-chinese-opera-qupai"] --> B["reference.md"]
    A --> C["reference-taoshu.md"]
    A --> D["reference-tizhi.md"]
    A --> E["reference-jinji.md"]
    A --> F["sw-chinese-opera-qupai-cases"]
    
    subclass A skill-node
    subclass F child-node
```
*Sources: [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:3-15](), [plugins/screenwriting/skills/sw-chinese-opera-qupai/reference.md:1-5]()*, [plugins/screenwriting/skills/sw-chinese-opera-qupai/reference-taoshu.md:1-5](), [plugins/screenwriting/skills/sw-chinese-opera-qupai/reference-tizhi.md:1-5](), [plugins/screenwriting/skills/sw-chinese-opera-qupai/reference-jinji.md:1-6]()

---

## 1. Architectural Foundations and Dual Perspectives

The qupai methodology balances theatrical execution with literary prosody. It establishes foundational stances across two major critical traditions: the stage-oriented approach of Li Yu (*闲情偶寄*) and the prosodic, text-oriented approach of Wu Mei (*顾曲麈谈*, *曲学通论*) and Wang Jilie (*螾庐曲谈*) [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:12-37](). A critical operational switch separates **theatrical performance (*剧曲*)** from **pure concert singing (*清曲*)**, altering rules regarding modal borrowing, rhyme repetition, and padding words (*衬字*) [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:43-52]().

```mermaid
graph TD
    Root["sw-chinese-opera-qupai/SKILL.md"] --> P1["Stage vs Study: Li Yu vs Wu Mei/Wang Jilie"]
    Root --> P2["Switch: Juqu vs Qingqu"]
    Root --> P3["Modal Base: Seventeen Gongdiao"]
    
    P1 -->|Stage Rules| LiYu["Structure First, Prosody Third"]
    P1 -->|Prosodic Rules| WuMei["Prosody First, Layout Evaluated"]
    
    P2 -->|Performance| JuQu["Borrowing & Rhyme Permitted"]
    P2 -->|Concert| QingQu["Strict Prosody & No Modal Borrowing"]

    P3 -->|Reference| Ref["reference.md §1"]
```
*Sources: [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:33-52](), [plugins/screenwriting/skills/sw-chinese-opera-qupai/reference.md:11-34]()*

---

## 2. The Two Structural Branches: Zaju and Chuanqi

The system bifurcates into two historical formats: the Yuan *zaju* (元杂剧) and the Ming-Qing *chuanqi* (明清传奇). Each branch imposes distinct constraints on act counts, singing allocation, and suite architecture [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:58-85]().

### Yuan Zaju Branch
Grounded in the surviving texts of Guan Hanqing, zaju follows a strict four-act structure with an optional wedge (*楔子*) [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:58-62](). Each act is anchored to a single *gongdiao* mode, maintains a single rhyme throughout, and restricts lead vocal duties to a single designated character (*一人主唱*) [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:63-66](). For complete statistical breakdowns, see `reference-tizhi.md` §9 [plugins/screenwriting/skills/sw-chinese-opera-qupai/reference-tizhi.md:84-128]().

### Chuanqi Branch
Ming and Qing chuanqi scripts extend across roughly forty scenes (*出*), initiated by a prologue delivered by the secondary lead (*副末开场*) [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:76-78](). Chuanqi allows multi-character singing, distributed role allocations across the fifteen Kunqu role types (*行当*), and advanced suite fusions such as Northern-Southern combinations (*南北合套*) [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:79-81](). 

*For detailed comparisons and structural templates, see [Qupai Case Library](#5.3.1).*

---

## 3. Tune-Filling Rules: Tizhi, Taoshu, and Jinji

Writing within the qupai framework requires mastering tune patterns (*曲谱*), suite structures (*套数*), and strict prosodic taboos (*四十禁*) [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:90-102]().

* **Tune Patterns and Padding (*填词与衬字*):** Southern and Northern qupai handle padding words (*衬字*) differently [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:94](). Southern qupai restricts padding to dense rhythmic sections, avoiding them near line terminals, while Northern qupai allows flexible padding [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:94]().
* **Key Passages (*务头*):** Identifying the vocal focal point of a qupai tune is mandatory for ensuring structural integrity, as defined by Li Yu, Wu Mei, and Wang Jilie [plugins/screenwriting/skills/sw-chinese-opera-qupai/SKILL.md:96-102]().
* **Taboos and Violations:** The Forty Taboos (*四十禁*) outlined by Wang Ji-de and annotated by Wu Mei serve as a comprehensive diagnostic checklist covering prosodic errors, rhyme slips, and stylistic lapses [plugins/screenwriting/skills/sw-chinese-opera-qupai/reference-jinji.md:9-64]().

---

## 4. Qupai Case Library

For granular structural breakdowns, scene-by-scene analyses, and code-aligned evaluations of classical and modern qupai scripts, see the child page:

* **[Qupai Case Library](#5.3.1)** (`sw-chinese-opera-qupai-cases`) — Covers *The Peony Pavilion* (*牡丹亭*), *The Palace of Eternal Life* (*长生殿*), *The Peach Blossom Fan* (*桃花扇*), *A Scholar of Bashan* (*巴山秀才*), and Yuan zaju script architectures.

---

# Page: Qupai Case Library

# Qupai Case Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-bashan.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-changshengdian.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-mudanting.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-taohuashan.md
- plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-zaju.md

</details>



### Purpose and Scope
The `sw-chinese-opera-qupai-cases` skill provides empirical, worked structural analyses of major full-length traditional and modern *qupai* (曲牌体) opera scripts [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:1-4](). Operating as a pure corpus rather than a methodology manual, it stores concrete act-by-act data, tune counts, prosodic breakdowns, and staging conventions for Guan Hanqing’s Yuan *zaju* (元杂剧), Tang Xianzu’s *Mudanting* (牡丹亭), Kong Shangren’s *Taohuashan* (桃花扇), Hong Sheng’s *Changshengdian* (长生殿), and Wei Minglun’s *Bashan Xiucai* (巴山秀才) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:6-10](). 

---

## 1. Corpus Architecture and Reference Data Mapping

To maintain token budget efficiency within the core agent runtime, the skill separates directional design conclusions from raw tabular data. The root `SKILL.md` contains strict structural rules and macro-conclusions, while all act-by-act data tables, full tune sequence listings, and primary text instances are offloaded to dedicated reference markdown files (`reference-zaju.md`, `reference-mudanting.md`, `reference-taohuashan.md`, `reference-changshengdian.md`, `reference-bashan.md`) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:10-12]().

```mermaid
graph TD
    A["SKILL.md"] --> B["reference-zaju.md"]
    A --> C["reference-mudanting.md"]
    A --> D["reference-taohuashan.md"]
    A --> E["reference-changshengdian.md"]
    A --> F["reference-bashan.md"]
    
    subgraph "Natural Language Space"
        N1["Yuan Zaju Corpus"]
        N2["Mudanting 55 Scenes"]
        N3["Taohuashan Dual-Line"]
        N4["Changshengdian 50 Scenes"]
        N5["Bashan Xiucai Gaoqiang"]
    end
    
    N1 -.-> B
    N2 -.-> C
    N3 -.-> D
    N4 -.-> E
    N5 -.-> F
```

**Sources:** `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:10-13]()`, `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-zaju.md:1-5]()`

---

## 2. Yuan Zaju Corpus: Twelve Acts of Empirical Evidence

Covering three representative plays by Guan Hanqing (*Dou E Yuan*, *Jiu Fengchen*, and *Jin Xianchi*), this segment establishes the baseline metrics of Northern *zaju* structure across twelve total acts plus wedges [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:34-38]().

### Structural and Prosodic Constants
- **Tune Count & Mode Consistency:** Across 126 total tune instances (41/44/41 per play), the first act strictly utilizes the *Xianlv* (仙吕) mode and the final act utilizes *Shuangdiao* (双调) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:42]().
- **Exclusive Solo Singing (排他唱权):** All four acts of a standard *zaju* are sung exclusively by the designated lead role (typically the *zhengdan*, 正旦) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:42](). Secondary characters possess zero vocal assignments in the acts, creating an uncompromised single-protagonist audio channel.
- **Rhyme Unit Rule:** Each act maintains a single rhyme scheme from start to finish without modulation, while adjacent acts transition to entirely new rhyme sets [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:42]().

```mermaid
graph LR
    W["Wedge / 楔子\nOptional / Mode Varies"] --> A1["Act 1 / 第一折\nXianlv Mode / Single Rhyme"]
    A1 --> A2["Act 2 / 第二折\nNanlv Mode / Single Rhyme"]
    A2 --> A3["Act 3 / 第三折\nZhengong Mode / Highest Density"]
    A3 --> A4["Act 4 / 第四折\nShuangdiao Mode / Resolution"]
    
    subgraph "Code Entity Space: reference-zaju.md §1"
        W
        A1
        A2
        A3
        A4
    end
```

**Sources:** `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:34-47](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-zaju.md:7-47]()`

---

## 3. *Mudanting*: The 55-Scene Southern Drama Benchmark

Tang Xianzu’s *Mudanting* (牡丹亭) represents the zenith of Southern *chuanqi* (传奇) writing, spanning 55 scenes and approximately 420 individual tunes [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:67-75]().

### Core Structural Mechanics
- **Scene-Length Density Curve:** Scene lengths range from 2 to 20 tunes. The density of tune placement directly correlates with the emotional weight of the scene [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:75](). Major emotional outbursts (e.g., Scene 10 *Jingmeng*, Scene 12 *Xunmeng*) are systematically buffered by short, low-tune transitional scenes (e.g., Scene 11 *Cijie*) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-mudanting.md:29-32]().
- **North-South Tune Division of Labor:** Northern suites are reserved for externalized dramatic forces (military incursions, underworld judgment, official court trials) and are restricted to single-character solo delivery, preserving Yuan *zaju* conventions within the Southern framework [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:79](). Southern suites handle internal emotional states, domestic drama, and multi-character lyrical exchanges.
- **Composite Suite Execution:** Advanced structures like the *Yuanjia* (圆驾) suite merge northern and southern tunes into tightly governed musical arcs [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:3]().

**Sources:** `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:67-83](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-mudanting.md:8-36]()`

---

## 4. *Taohuashan*: Dual-Line Intertwining and Authorial Rules

Kong Shangren’s *Taohuashan* (桃花扇) structures 44 scenes (40 numbered plus 4 unnumbered operational frames) around parallel narrative threads: the romantic liaison (离合线) of Hou Fang域 and Li Xiangjun versus the dynastic collapse (兴亡线) of the Ming court [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:101-109]().

### Structural Interlocking Rules
- **Anti-Clumping Rule:** Never sequence more than two consecutive scenes on the exact same narrative line [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-taohuashan.md:60-65](). When the political faction (兴亡线) gains momentum, an immediate counter-scene of suffering or vulnerability must follow on the romance line (离合线) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:109]().
- **Midpoint Division:** The play divides cleanly into upper and lower halves of 20 scenes each, performed across two consecutive nights, with the first half maintaining self-contained structural integrity without premature closure [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:109]().
- **Object Transformation:** The central prop—a folding fan—undergoes seven distinct formal and symbolic transformations, mirroring the moral shifts of the characters and physically anchoring narrative progression [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:3]().

**Sources:** `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:101-109](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-taohuashan.md:1-17]()`

---

## 5. *Changshengdian* and *Bashan Xiucai*: Staging Tables and Modern Adaptations

### Hong Sheng’s *Changshengdian* Staging Metrics
Wang Jilie’s formal analysis of *Changshengdian* supplies a 50-scene structural matrix governed by the "Three Non-Repeats" principle: tunes do not repeat across the entire body, adjacent scenes do not share musical modes, and adjacent scenes do not repeat principal characters [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-changshengdian.md:10-15](). Furthermore, South tunes are categorized into six functional emotional classes (*Joy*, *Travel*, *Grief*, *Melancholy*, *Action*, *Expression*) to guide orchestration [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-changshengdian.md:65-74]().

### Wei Minglun’s *Bashan Xiucai* (1983 Sichuan Gaoqiang)
Demonstrating modern adaptation of the *qupai* system, *Bashan Xiucai* incorporates 43 tunes and 9 *bangqiang* (帮腔 - offstage chorus assistance) passages [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:3](). The *bangqiang* acts as an objective narrative commentator, interjecting to reinforce psychological subtext, bridge temporal gaps, or amplify individual grief into collective historical resonance [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-bashan.md:67-118]().

**Sources:** `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:3](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-changshengdian.md:7-81](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-bashan.md:7-118]()`

---

## 6. Transferable Craft Devices and Structural Error Diagnostics

Writers utilize the case library to diagnose structural flaws and deploy proven classical techniques across new screenplays or traditional librettos [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:1-4]().

| Diagnostic Symptom | Classical Source Case | Corrective Technical Action |
|---|---|---|
| Monologue feels static or purely expository | Guan Hanqing (*reference-zaju.md* §5) | Cut tune length; slice tune into 2–3 segments separated by physical stage business (*kejie*, 科介) [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-zaju.md:54-62]() |
| Ensemble scene lacks focus | Tang Xianzu (*reference-mudanting.md* §2) | Assign a unified theme tune via parallel solo segments (*tongpai fanyong*, 同牌反复) with differing emotional modifiers [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-mudanting.md:79-90]() |
| Act-to-act pacing fatigue | Hong Sheng (*reference-changshengdian.md* §4) | Insert an obligatory short transitional "bridge scene" (*guomai xi*, 过脉戏) utilizing fast-tempo short tunes [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-changshengdian.md:98-110]() |
| Historical adaptation lacks structural friction | Kong Shangren (*reference-taohuashan.md* §8) | Isolate the protagonist by removing supportive kin, criminalize safe actions, and force moral compromise [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-taohuashan.md:1-5]() |

**Sources:** `[plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/SKILL.md:10-12](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-zaju.md:54-62](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-mudanting.md:79-90](), [plugins/screenwriting/skills/sw-chinese-opera-qupai-cases/reference-changshengdian.md:98-110]()`

---

# Page: Layer 3 — Tradition and Trade

# Layer 3 — Tradition and Trade

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-american-case-studies/SKILL.md
- plugins/screenwriting/skills/sw-industry-business/SKILL.md
- plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md
- plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md

</details>



Layer 3 encapsulates regional creative paradigms—spanning American, Japanese, Korean, and French methodologies—alongside the commercial trade mechanics, legal frameworks, and production chains that govern screenwriting execution. While Layers 1 and 2 define universal dramaturgy and medium-specific structures, Layer 3 grounds these principles in cultural context and industry reality.

For full details on regional craft paradigms, see [Regional Methodologies](#6.1). For mainland production pipelines, see [Chinese Series Practice and Production Chain](#6.2). For commercialization, contracts, and market entry, see [Industry and Business](#6.3).

---

## 6.1 Regional Methodologies

Regional methodologies analyze distinct national production environments and craft paradigms. The codebase aggregates these into specialized skills: `sw-american-case-studies`, `sw-japanese-screenwriting`, and `sw-korean-french-screenwriting`. 

The Korean and French practices emphasize rigorous field research, emotional continuity, table reads, and producer-writer-director triads [plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md:10-12](). Japanese methodologies balance structure-first approaches against character- and fragment-driven models [plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md:14-23](). American case studies dissect classical Hollywood genre mechanics, value pairs, and structural blueprints [plugins/screenwriting/skills/sw-american-case-studies/SKILL.md:10-22]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A[""Korean-French Craft Paradigm""] --> B[""Field Research & Dialogue Last""]
      C[""Japanese Craft Paradigm""] --> D[""Structure vs Fragment Priority""]
      E[""American Craft Paradigm""] --> F[""Genre Mechanics & Value Pairs""]
    end
    subgraph "Code Entity Space"
      B --> G[""plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md""]
      D --> H[""plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md""]
      F --> I[""plugins/screenwriting/skills/sw-american-case-studies/SKILL.md""]
    end
```
Sources: `plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md:1-12`, `plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md:14-23`, `plugins/screenwriting/skills/sw-american-case-studies/SKILL.md:10-22`

---

## 6.2 Chinese Series Practice and Production Chain

The Chinese series practice module codifies mainland television workflows, regulatory constraints, approval filing stages, and sample documents. It maps the complex bureaucratic and creative pipeline required to develop serialized content for mainland broadcast and streaming platforms.

This domain handles the transition from initial concept approval and synopsis filing to episode-by-episode script execution under strict censorship and genre guidelines. For deep technical breakdowns, sample documents, and case analyses, refer to the child page [Chinese Series Practice and Production Chain](#6.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
      P1[""Mainland TV Workflow""] --> P2[""Regulatory Filing & Censorship""]
      P2 --> P3[""Series Production Chain""]
    end
    subgraph "Code Entity Space"
      P3 --> P4[""plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md""]
    end
```
Sources: `plugins/screenwriting/skills/sw-workflow/terms.md:1-50`

---

## 6.3 Industry and Business

The industry and business layer governs the economic and professional survival of the screenwriter. It parses buyer perspectives, logline pitches, query letters, WGA minimum agreements, option contracts, and credit arbitration rules [plugins/screenwriting/skills/sw-industry-business/SKILL.md:3-10]().

The skill `sw-industry-business` codifies the transactional interface between creators and gatekeepers. Key operational vectors include the PROBLEM seven-element idea test [plugins/screenwriting/skills/sw-industry-business/SKILL.md:30-41](), query letter protocols [plugins/screenwriting/skills/sw-industry-business/SKILL.md:70-72](), option agreements versus outright sales, and WGA screen credit arbitration workflows [plugins/screenwriting/skills/sw-industry-business/SKILL.md:82-84]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      B1[""Idea Evaluation & PROBLEM Test""] --> B2[""Query Letter & Submission""]
      B2 --> B3[""Contracts Options & WGA Credits""]
    end
    subgraph "Code Entity Space"
      B1 --> B4[""plugins/screenwriting/skills/sw-industry-business/SKILL.md""]
      B2 --> B4
      B3 --> B4
    end
```
Sources: `plugins/screenwriting/skills/sw-industry-business/SKILL.md:3-84`

---

# Page: Regional Methodologies

# Regional Methodologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-american-case-studies/SKILL.md
- plugins/screenwriting/skills/sw-american-case-studies/reference.md
- plugins/screenwriting/skills/sw-industry-business/SKILL.md
- plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md
- plugins/screenwriting/skills/sw-japanese-screenwriting/reference.md
- plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md

</details>



Purpose and Scope: This section covers Layer 3 regional craft methodologies within the `screenwriting-skills` plugin suite, specifically focusing on `sw-american-case-studies`, `sw-japanese-screenwriting`, and `sw-korean-french-screenwriting` [plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md:1-10](), [plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md:1-11](), [plugins/screenwriting/skills/sw-american-case-studies/SKILL.md:1-10](). These skills distill distinct national production paradigms, masterclass analyses, and concrete case studies into structured reference assets and invocation targets for agent runtimes.

---

## 1. American Screenwriting Paradigm and Case Studies (`sw-american-case-studies`)

The `sw-american-case-studies` skill acts as an empirical reference library containing structural breakdowns of classic Hollywood genres, auteur methodologies, and Academy Award-winning screenplays [plugins/screenwriting/skills/sw-american-case-studies/SKILL.md:1-10](). Rather than abstract theory, it indexes applied techniques from Mei Feng, Richard Walter, Syd Field, and Robert McKee.

### Core Mechanics and Reference Data
- **Western Genre Analysis**: Examines cultural norms, value pairs (civilization vs. barbarism), and the standard trajectory of the outsider hero entering a hostile community [plugins/screenwriting/skills/sw-american-case-studies/SKILL.md:14-23]().
- **Screwball Comedy**: Focuses on gender battles, high-status/low-status pairings, the "Jericho Wall", and the structural importance of the father/elder character [plugins/screenwriting/skills/sw-american-case-studies/SKILL.md:26-34]().
- **Billy Wilder's Craft**: Dissects deception/disguise mechanisms, the "Lubitsch Touch" (giving the audience two elements to calculate a fourth), and "meet-cute" engineering [plugins/screenwriting/skills/sw-american-case-studies/SKILL.md:38-46]().
- **Complex Structural Models**: Provides act-ratio breakdowns (e.g., Eternal Sunshine's 1:5:1 structure) and multi-draft evolutions (e.g., *Mildred Pierce* and *Good Will Hunting*) [plugins/screenwriting/skills/sw-american-case-studies/SKILL.md:58-74,94-98,111-115]().

```mermaid
graph TD
    UserQuery["User Prompt / Invocation"] --> SkillLoader["sw-american-case-studies SKILL.md"]
    SkillLoader --> Frontmatter["Frontmatter Description & Triggers"]
    Frontmatter --> CaseIndex["Case Studies Index"]
    CaseIndex --> Western["Western: Value Pairs & Outsider Archetypes"]
    CaseIndex --> Screwball["Screwball: Gender Battle & Motivations"]
    CaseIndex --> Wilder["Wilder: Disguise & Lubitsch Touch"]
    CaseIndex --> Kaufman["Kaufman/Coen: Non-Linear & POV Strategies"]
    CaseIndex --> RefData["sw-american-case-studies/reference.md"]
    RefData --> TabularData["Transition Tables & Box Options Matrix"]

    subgraph NaturalLanguageSpace
        UserQuery
        Western
        Screwball
        Wilder
        Kaufman
    end

    subgraph CodeEntitySpace
        SkillLoader
        Frontmatter
        CaseIndex
        RefData
        TabularData
    end
```
*Sources: [plugins/screenwriting/skills/sw-american-case-studies/SKILL.md:1-115](), [plugins/screenwriting/skills/sw-american-case-studies/reference.md:1-124]()*

---

## 2. Japanese Screenwriting Methodologies (`sw-japanese-screenwriting`)

The `sw-japanese-screenwriting` skill captures non-Hollywood, character-driven, and fragment-based creative paradigms derived from ten Japanese directors and writers (e.g., Ryota Kosawa, Kenji Uchida, Satoshi Miki, Sion Sono) [plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md:1-4]().

### Dual Structural Paradigms
Japanese screenwriting methodology bifurcates into two distinct working paths:
1. **Structure-First (Left-Brain)**: Utilizes traditional *Kishōtenketsu* (起承转合), explicit plot frameworks, and "if + moreover" premises (e.g., Kosawa, Uchida, Kakei) [plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md:14-23]().
2. **Character/Fragment-First (Right-Brain)**: Relies on small-material daily notes, actor-driven flaws, post-hoc theme emergence, and episodic linkage without rigid plotting (e.g., Miki, Sono, Yokohama) [plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md:14-23]().

| Paradigm Dimension | Structure-First (Left-Brain) | Character/Fragment-First (Right-Brain) |
|---|---|---|
| **Primary Authors** | Ryota Kosawa, Kenji Uchida, Masaya Kakei | Satoshi Miki, Sion Sono, Satoko Yokohama |
| **Starting Point** | Genre pointers, "if + moreover", destination/ending | Small material notebooks, actor profiles, diaries |
| **Theme Discovery** | Determined prior to writing or derived from premise | Emerges organically at 70-80% completion |
| **Plot Blueprints** | Strict Act frameworks, A4 full-set structures | Minimal or absent to preserve explosive spontaneity |

*Sources: [plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md:14-25](), [plugins/screenwriting/skills/sw-japanese-screenwriting/reference.md:1-73]()*

---

## 3. Korean and French Screenwriting Practices (`sw-korean-french-screenwriting`)

The `sw-korean-french-screenwriting` skill consolidates masterclass insights from Korean filmmakers (Oh Seung-uk, Choi Seok-hwan) and French auteur/commission frameworks (Frédéric Auburtin) [plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md:1-10]().

### Key Craft Pillars
- **Field Research & Undercover Scouting**: Oh Seung-uk's methodology emphasizes deep field investigation (e.g., dispatching crew members into police squads or mob environments) because imagination alone cannot shape authentic characters [plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md:24-29]().
- **First and Last Act Priority**: Designing the opening and closing scenes before tackling the middle [plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md:31-33]().
- **Genre Contracts & The Producer/Director/Writer Trio**: Choi Seok-hwan's Korean commercial model where the writer, director, and producer live and brainstorm together as an integrated unit [plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md:60-66]().
- **Dialogue Last & Italian Table Reads**: Frédéric Auburtin's French paradigm, prioritizing structural mechanics and emotional geometry over dialogue, utilizing multi-day reading sessions with audio logging before shooting [plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md:100-117]().

```mermaid
graph TD
    Invocation["User Invocation sw-korean-french-screenwriting"] --> SKILL["SKILL.md Frontmatter & Metadata"]
    SKILL --> OhSeungUk["Oh Seung-uk: Undercover Research & Emotional Space"]
    SKILL --> ChoiSeokHwan["Choi Seok-hwan: Genre Contract & Desire/Crisis Spiral"]
    SKILL --> Auburtin["Frédéric Auburtin: Dialogue Last & Italian Readings"]
    OhSeungUk --> OutputDoc["Script Skeleton & Spatial Architecture"]
    ChoiSeokHwan --> OutputDoc
    Auburtin --> OutputDoc

    subgraph NaturalLanguageSpace
        Invocation
        OhSeungUk
        ChoiSeokHwan
        Auburtin
    end

    subgraph CodeEntitySpace
        SKILL
        OutputDoc
    end
```
*Sources: [plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md:1-118]*

---

## 4. Cross-Regional Technical Implementation and Reference Architecture

The regional methodologies are packaged as distinct skill directories under the shared agent plugin architecture. Each skill maintains a standardized `SKILL.md` frontmatter block for runtime parsing by Claude Code and Codex, accompanied by deep-dive reference tables (`reference.md`).

```mermaid
graph TD
    Root["plugins/screenwriting/skills/"] --> Am["sw-american-case-studies/"]
    Root --> Jp["sw-japanese-screenwriting/"]
    Root --> Kf["sw-korean-french-screenwriting/"]
    Am --> AmSkill["SKILL.md & reference.md"]
    Jp --> JpSkill["SKILL.md & reference.md"]
    Kf --> KfSkill["SKILL.md"]
    AmSkill --> Runtime["Agent Runtime Execution Layer"]
    JpSkill --> Runtime
    KfSkill --> Runtime

    subgraph FileSystemArchitecture
        Root
        Am
        Jp
        Kf
        AmSkill
        JpSkill
        KfSkill
    end

    subgraph ExecutionLayer
        Runtime
    end
```
*Sources: [plugins/screenwriting/skills/sw-american-case-studies/SKILL.md:1-15](), [plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md:1-15](), [plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md:1-15]()*

---

# Page: Chinese Series Practice and Production Chain

# Chinese Series Practice and Production Chain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/succession-series-writing/reference.md
- plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md
- plugins/screenwriting/skills/sw-chinese-series-practice/reference-cases.md
- plugins/screenwriting/skills/sw-chinese-series-practice/reference-rules.md
- plugins/screenwriting/skills/sw-chinese-series-practice/reference-samples.md
- plugins/screenwriting/skills/sw-chinese-series-practice/reference.md

</details>



## Purpose and Scope
The `sw-chinese-series-practice` skill manages mainland-Chinese TV-series craft, documentation standards, adaptation workflows, and the production/censorship chain (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:1-4]()`). Distilled from five foundational Chinese screenwriting and producing textbooks—Yao Kougen's *Introduction to TV Series Writing*, Zhang Wei's *TV Series Adaptation Tutorial*, Zhang Mingzhi and Song Peiyi's *TV Producer Tutorial*, Zhao Binbin's *Film and Television Fragment Adaptation Tutorial*, and standard Chinese translations of US television textbooks—this layer governs the production of Chinese teleplays (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:10-16]`). It handles structural scaling, episode-end suspense laws, script format selection, multi-source IP adaptation, and administrative review processes (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:3]`).

Sources: `[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:1-22]()`

---

## 1. System Divergence: Chinese Series vs. US Teleplay Architecture

The Chinese mainland system diverges fundamentally from US network/streaming paradigms across structural units, protagonist agency, and pacing logic (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:44-62]()`).

```mermaid
graph TD
    A["sw-chinese-series-practice"] --> B["SKILL.md"]
    B --> C["System Divergence Table"]
    B --> D["Episode/Segment/Scene Units"]
    B --> E["Closed Serial Engine"]
    C --> F["Natural Language Space: Chinese Serial Mechanics"]
    C --> G["Code Entity Space: sw-chinese-series-practice"]
```
Sources: `[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:44-64]()`

### Structural Units and Ending Law
* **Structural Units:** Chinese teleplays utilize a **Episode / Segment / Scene** hierarchy (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:48]()`). Unlike US structures built on acts and commercial act-outs, Chinese platforms process scripts via scene breakdowns per episode (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:48]()`).
* **Episode Endings (*Shousha*):** Rooted in Li Yu's *Xianqing Ouji* ("temporary capture of circumstances, lowering the gongs to make the audience ponder the outcome"), episode closures require a hook that generates forward momentum without relying on commercial-break structures (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:49]()`).

### Protagonist Agency and Season Shape
* **Passive Protagonists:** Mainland domestic drama permits passive protagonists who maintain underlying desire while enduring systemic pressure (e.g., *Oshin*) (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:51]()`).
* **Closed Serials:** Traditional mainland television relies on **closed serials** where projects are fully produced and broadcasted as a unified, complete narrative block, contrasting with open-ended US streaming engines (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:52]()`).
* **Word Count Conversion:** Chinese scripts are measured in word counts rather than page counts. Dialogue-heavy dramas run at **370–400 characters per minute**, while action/suspense projects operate at **300–330 characters per minute** (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:67-73]()`). Standard 45-minute episodes scale to **1.6–1.8 million characters** for multi-episode series (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:55]()`).

Sources: `[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:44-73]()`

---

## 2. Script Formats and Production Documents

The codebase catalogs four distinct script formats originating from Yao Kougen's curriculum, giving creators flexibility depending on project requirements and downstream consumption (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-samples.md:5-8]()`).

```mermaid
graph TD
    A["sw-chinese-series-practice/reference-samples.md"] --> B["Format 1: Audio/Video Separation"]
    A --> C["Format 2: Stage-Play Format"]
    A --> D["Format 3: Film Script Format"]
    A --> E["Format 4: TV Novel Format"]
    E --> F["Code Entity: 9-Field Scene Breakdown Table"]
```
Sources: `[plugins/screenwriting/skills/sw-chinese-series-practice/reference-samples.md:5-154]()`

### The Four Writing Formats
1. **Audio/Video Separation (影部与声部分离):** Divides visual imagery and sound tracks into parallel left/right columns. Ideal for projects where sound design and musical motifs carry heavy narrative weight (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-samples.md:11-48]()`).
2. **Stage-Play Format (话剧剧本格式):** Composed of dialogue, voiceover, and bracketed stage directions without deep psychological description. Suited for dialogue-heavy interior dramas (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-samples.md:49-85]()`).
3. **Film Script Format (电影剧本格式):** Emphasizes visual shot units and concise descriptive text (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-samples.md:87-120]()`).
4. **TV Novel Format (电视小说格式):** The default mainland standard, combining narrative literary prose with environmental atmosphere and internal monologue. Serves as both production script and simultaneous novelization (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-samples.md:121-134]()`).

### The 9-Field Scene Breakdown Sheet
Post-lock production scheduling relies on the **9-Field Scene Breakdown Table** managed by script supervisors (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference.md:73-76]()`):
* **Fields:** Episode-Scene Number / Page Count (Weight) / Atmosphere (INT/EXT + Time) / Scene Name / Content / Principal Cast / Extras / Wardrobe/Props/Makeup Notes / Remarks (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference.md:74]()`).
* **Function:** Enables batch-shooting (*taopai*) by grouping matching scene conditions and locations to optimize budget and production cycles (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference.md:74-76]()`).

Sources: `[plugins/screenwriting/skills/sw-chinese-series-practice/reference-samples.md:5-154](), [plugins/screenwriting/skills/sw-chinese-series-practice/reference.md:47-76]()`

---

## 3. Adaptation Craft and Case Analyses

Adaptation methodologies bridge source material to long-form series requirements through five source typologies and selling-point migration (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference.md:103-125]()`).

```mermaid
graph TD
    A["sw-chinese-series-practice/reference-cases.md"] --> B["Instance 1: Du Lala Promotion Story"]
    A --> C["Instance 2: Marvin's War"]
    A --> D["Instance 3: Mei Lanfang"]
    A --> E["Instance 4: The Myth"]
    A --> F["Instance 5: Iron Pear Blossom"]
    A --> G["Instance 6: Drawing Swords"]
```
Sources: `[plugins/screenwriting/skills/sw-chinese-series-practice/reference-cases.md:5-17]()`

### Five-Source Typology and Selling-Point Migration
* **Source Types:** Novels, Films, Biographies, Plays, and Foreign Adaptations (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference.md:107-115]()`).
* **Selling-Point Migration (*Sell-Point Translation*):** Translating niche or text-specific value propositions (such as office management tips in a workplace manual) into broadly circulating mass-audience dramatic values (emotional growth trajectories and familial stakes) while retaining core brand keywords (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference.md:117-121]()`).

### Zhang Wei's Adaptation Case Library
The framework analyzes six structural pathways (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-cases.md:7-17]()`):
1. *Du Lala Promotion Story*: Selling-point migration from business guide to growth drama (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-cases.md:11]`).
2. *Marvin's War*: Expanding a 30,000-word novella (5 characters to 11) using housing constraints as a narrative engine (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-cases.md:12, 43-47]()`).
3. *Mei Lanfang*: Character trait inversion (*appreciation of talent*) to neutralize moral friction points (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-cases.md:13, 61]()`).
4. *The Myth*: Segment-by-segment replication combined with genre inversion (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-cases.md:14]()`).
5. *Iron Pear Blossom*: Complete thematic displacement of source material (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-cases.md:15]()`).
6. *Drawing Swords*: Direct structural wholesale (*Guoguantuan*) and timeline compression (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-cases.md:16]()`).

Sources: `[plugins/screenwriting/skills/sw-chinese-series-practice/reference.md:103-125](), [plugins/screenwriting/skills/sw-chinese-series-practice/reference-cases.md:5-17]()`

---

## 4. Fragment Adaptation, Censorship, and Production Chain

To support vocational training and compressed staging, the framework indexes fragment adaptation mechanics alongside administrative review gates (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:14-15](), [plugins/screenwriting/skills/sw-chinese-series-practice/reference-rules.md:5-7]()`).

```mermaid
graph TD
    A["sw-chinese-series-practice/reference-rules.md"] --> B["Zhao Binbin 26 Fragment Index"]
    B --> C["Feature Film Compression to 8-20 Min Stage Units"]
    A --> D["Administrative Two-Stage Censorship Chain"]
    D --> E["Filing / Script Review / Finished Teleplay Review"]
```
Sources: `[plugins/screenwriting/skills/sw-chinese-series-practice/reference-rules.md:5-41]()`

### Fragment Compression Techniques
Zhao Binbin's 26-fragment index details methods for compressing feature-length finished films into 8–20 minute stage units (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-rules.md:5-7]()`):
* **Prop-Driven Action:** Replacing expositional flashbacks with physical on-stage props (e.g., replacing 32 years of memory in *Aftershocks* with a framed photograph and a wooden box) (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-rules.md:15]()`).
* **Triplet Escalation:** Restructuring comedic or dramatic beats into three-step ascending sequences (`[plugins/screenwriting/skills/sw-chinese-series-practice/reference-rules.md:13-18]()`).

### Administrative Chain and Two-Stage Censorship
* **Filing and Registration (*Lixiang / Bei'an*):** Project submission requires detailed concept briefs, character bios, and series outlines (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:3]()`).
* **Two-Stage Censorship:** Consists of preliminary script review and final finished-teleplay administrative review (*Shencha*) managed by regulatory bodies and broadcasting platforms (`[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:14]()`).

Sources: `[plugins/screenwriting/skills/sw-chinese-series-practice/SKILL.md:14](), [plugins/screenwriting/skills/sw-chinese-series-practice/reference-rules.md:5-41]()`

---

# Page: Industry and Business

# Industry and Business

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-industry-business/SKILL.md
- plugins/screenwriting/skills/sw-industry-business/reference.md
- plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md

</details>



The purpose and scope of this page is to document the implementation and domain mechanics of `sw-industry-business`, covering pitching, submission workflows, option and rights contracts, market frameworks, and career strategies as codified in the `screenwriting-skills` plugin ecosystem.

---

## 1. Buyer's-Eye Workflow and Pitch Architecture

The plugin encodes the buyer's perspective—specifically derived from Diamond & Weissman's methodology—treating screenwriting as a commercial product where every link in the supply chain must validate value [plugins/screenwriting/skills/sw-industry-business/SKILL.md:14-27]().

### Data Flow and Evaluation Logic
When evaluating a premise, the system moves from oral pitching to structured one-page documents, avoiding premature script generation [plugins/screenwriting/skills/sw-industry-business/SKILL.md:17-18]().

```mermaid
graph TD
    A["OralPitch"] -->|TestResponse| B{"ReactionType"}
    B -->|MustBuy| C["OpenCareerOpportunity"]
    B -->|Understandable| D["NeedsRefinement"]
    B -->|Unclear| E["ReturnToDraft"]
    C --> F["OnePageNineStepSummary"]
    F --> G["CharacterActionMapping"]
    G --> H["SetPieceAllocation"]

    sub5["Code Entity Space"]
    sub5 --- S1["sw-industry-business/SKILL.md"]
    sub5 --- S2["sw-industry-business/reference.md"]
```
*Diagram 1: Pitch evaluation pipeline mapping oral testing to structured nine-step summaries.*

**Sources:** `plugins/screenwriting/skills/sw-industry-business/SKILL.md`, `plugins/screenwriting/skills/sw-industry-business/reference.md`

---

## 2. The `PROBLEM` Framework and Idea Evaluation

Before drafting, the codebase enforces Eric Bork's `PROBLEM` seven-element idea test combined with the `60/30/10` valuation rule (60% core concept, 30% structure, 10% execution) [plugins/screenwriting/skills/sw-industry-business/SKILL.md:30-43]().

### Element Breakdown Table

| Element | Code Symbol / Variable | Description & Evaluation Rule |
| :--- | :--- | :--- |
| **P** (Punitive) | `PunitiveRisk` | Major problem requiring the whole story; difficult but not impossible goals [plugins/screenwriting/skills/sw-industry-business/SKILL.md:34](). |
| **R** (Relevance) | `RelevanceScore` | Single protagonist present in nearly every scene, active and empathetic [plugins/screenwriting/skills/sw-industry-business/SKILL.md:35](). |
| **O** (Originality) | `OriginalityIndex` | Familiar genre combined with a distinct, disruptive core element [plugins/screenwriting/skills/sw-industry-business/SKILL.md:36](). |
| **B** (Believability) | `BelievabilityRules` | Consistent internal logic established in the first 10–15% of the narrative [plugins/screenwriting/skills/sw-industry-business/SKILL.md:37](). |
| **L** (Life-Changing Stakes) | `StakesMatrix` | External risks prioritized across an eight-tier risk hierarchy [plugins/screenwriting/skills/sw-industry-business/SKILL.md:38](). |
| **E** (Entertaining) | `EntertainmentFactor` | Dual-layer emotional engagement and set-piece frequency [plugins/screenwriting/skills/sw-industry-business/SKILL.md:39](). |
| **M** (Meaningful) | `ThematicResonance` | Values-driven conflict with no simple answers, experienced rather than stated [plugins/screenwriting/skills/sw-industry-business/SKILL.md:40](). |

**Sources:** `plugins/screenwriting/skills/sw-industry-business/SKILL.md`, `plugins/screenwriting/skills/sw-industry-business/reference.md`

---

## 3. Market Entities, Agents, and Query Letters

The skill encodes market entities (production, talent, star vehicles, and public audience) and submission protocols, emphasizing query letters over unsolicited full scripts [plugins/screenwriting/skills/sw-industry-business/SKILL.md:56-77]().

### Query Letter Architecture

```mermaid
graph TD
    A["QueryLetterSubmission"] --> B["Paragraph1:MinimalPremiseHook"]
    A --> C["Paragraph2:PersonalBackgroundOrDomainExpertise"]
    A --> D["Paragraph3:InterestCallAndStampedReturnCard"]
    B --> E["WGAQueryValidation"]
    C --> E
    D --> E
    E --> F["AgentReviewDecision"]

    sub5["Code Entity Space"]
    sub5 --- S3["sw-industry-business/SKILL.md"]
    sub5 --- S4["sw-industry-business/reference.md"]
```
*Diagram 2: Query letter submission pipeline and validation rules.*

**Sources:** `plugins/screenwriting/skills/sw-industry-business/SKILL.md`, `plugins/screenwriting/skills/sw-industry-business/reference.md`

---

## 4. Contracts, Options, Credit Arbitration, and Monetization

The system defines legal and financial frameworks, including WGA minimums, option agreements, and credit arbitration mechanics [plugins/screenwriting/skills/sw-industry-business/SKILL.md:80-92]().

### Contractual Clauses and Rules
- **Option Agreements**: Typically acquired by independent producers for ~10% of the purchase price, guaranteeing exclusive development rights and incorporating the WGA Minimum Basic Agreement (MBA) clause [plugins/screenwriting/skills/sw-industry-business/SKILL.md:82]()].
- **Credit Arbitration**: Managed entirely by WGA rules using formats such as `Written by`, `Story by`, `Screen Story by`, and `Screenplay by`, distinguishing between collaborative teams (`&`) and sequential rewrites (`and`) [plugins/screenwriting/skills/sw-industry-business/SKILL.md:84]().
- **Net Profit Mechanics**: Recognizes "Hollywood accounting" hazards where net profit points (`5% net`) yield zero payouts, prioritizing gross participation or cash-up-front step deals [plugins/screenwriting/skills/sw-industry-business/SKILL.md:85]().

**Sources:** `plugins/screenwriting/skills/sw-industry-business/SKILL.md`, `plugins/screenwriting/skills/sw-industry-business/reference.md`

---

## 5. Notes, Rewrites, and Industry Resilience

The skill codifies protocols for handling executive feedback and managing creative resilience under Richard Walter's 66 principles and Diamond & Weissman's note-filtering workflows [plugins/screenwriting/skills/sw-industry-business/SKILL.md:97-98]().

### Note Filtering Workflow
1. **Consensus Analysis**: If multiple independent readers flag the same structural defect (e.g., "the plane never takes off" indicating a missing Act I-II transition), the note represents a valid diagnostic [plugins/screenwriting/skills/sw-industry-business/SKILL.md:98]().
2. **Diagnostic vs. Solution**: Separate executive solutions (e.g., "give them a vintage car") from core diagnostics ("the characters lack distinct external objectives") [plugins/screenwriting/skills/sw-industry-business/reference.md:57]().
3. **Defense Strategy**: Utilize polite, reasoned pushback (`"Good, but..."`) to protect core creative choices without alienating buyers [plugins/screenwriting/skills/sw-industry-business/SKILL.md:97]().

**Sources:** `plugins/screenwriting/skills/sw-industry-business/SKILL.md`, `plugins/screenwriting/skills/sw-industry-business/reference.md`

---

# Page: Layer 4 — Master Corpora

# Layer 4 — Master Corpora

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md
- plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md

</details>



Layer 4 provides author- and text-specific parsing skills built directly from primary scripts, plays, and master corpuses. While previous layers establish general dramaturgy, medium constraints, and regional traditions, Layer 4 dissects complete works to extract reusable structural patterns, dialogue protocols, and stylistic signatures.

---

## Architecture & Code Entity Mapping

The following diagram bridges natural language concepts of master-corpus parsing to their corresponding code entities and skill directories within the repository.

```mermaid
graph TD
    NL_Ozu[""Ozu Cinematic Style""] --> Code_Ozu[""plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md""]
    NL_Chekhov[""Chekhovian Dramaturgy""] --> Code_Chekhov[""plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md""]
    NL_Succession[""Succession Ensemble Method""] --> Code_Succession[""plugins/screenwriting/skills/succession-series-writing/SKILL.md""]
    NL_Cases[""Series Case Studies""] --> Code_Cases[""plugins/screenwriting/skills/sw-series-case-studies/SKILL.md""]

    Code_Ozu --> Ref_Ozu[""ozu-screenplay-style/reference.md""]
    Code_Chekhov --> Ref_Chekhov[""chekhov-dramaturgy/reference.md""]
    
    sub5[""Master Corpora Engine""] --> NL_Ozu
    sub5 --> NL_Chekhov
    sub5 --> NL_Succession
    sub5 --> NL_Cases
```
*Sources: [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:1-15](), [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:1-15]()*

---

## 7.1. Chekhov and Ozu

The `chekhov-dramaturgy` and `ozu-screenplay-style` skills distill structural approaches from classic dramatic and cinematic masters [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:1-15](), [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:1-15](). They focus on indirect action, mood-driven structures, and minimalist confessions.

Ozu's style relies on six complete screenplays (such as *Late Spring*, *Early Summer*, and *Tokyo Story*), emphasizing the "family member leaves" master plot, off-screen events paired with on-screen reactions, lie-driven push mechanisms, and pillow-shot scene breaks [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:3-14]. Chekhovian dramaturgy utilizes four-act mood-based structures lacking traditional central climaxes, where major events happen off-stage while characters engage in subtext-heavy, half-step-off dialogue [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:3-14].

For detailed breakdowns of structural tables, reference scripts, and execution rules, see [Chekhov and Ozu](#7.1).

*Sources: [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:1-45](), [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:1-45]()*

---

## 7.2. Succession and Series Case Studies

This sub-topic encompasses the `succession-series-writing` ensemble method alongside pilot parsing and Asian series reference libraries (`sw-series-case-studies`). It examines multi-season narrative engines, power dynamics, and family-corporate friction.

The ensemble parsing framework deconstructs modern high-end television writing, analyzing how room workflows, recurring motifs, and character hierarchies drive serialized drama. Case studies unpack pilot architecture, act-out structures, and regional adaptation strategies across Western and Asian broadcasting models.

For detailed breakdowns of pilot analysis, series bibles, and reference libraries, see [Succession and Series Case Studies](#7.2).

*Sources: [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:10-15](), [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:10-15]()*

---

# Page: Chekhov and Ozu

# Chekhov and Ozu

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- .gitignore
- plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md
- plugins/screenwriting/skills/chekhov-dramaturgy/reference.md
- plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md
- plugins/screenwriting/skills/ozu-screenplay-style/reference.md

</details>



## Purpose and Scope
This page details the implementation and architectural design of Layer 4 Master Corpora skills within the `screenwriting-skills` repository: `chekhov-dramaturgy` and `ozu-screenplay-style`. These modules distill structural patterns, subtextual mechanics, and narrative parsing from the complete plays of Anton Chekhov and six screenplays by Yasujiro Ozu and Kogo Noda. This documentation covers medium-boundary rules, structural parse trees, data flows, and entity mapping between natural language prompt spaces and code/file entities.

Sources: 
- `plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md` [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:1-146]()
- `plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md` [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:1-155]()

---

## 1. Ozu Screenplay Style (`ozu-screenplay-style`)

The `ozu-screenplay-style` skill packages parse rules derived from six complete screenplays: *Late Spring*, *Early Summer*, *Tokyo Story*, *Floating Weeds*, *Late Autumn*, and *An Autumn Afternoon* [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:1-10](). 

### Core Tenet and Medium Boundary
The foundational axiom is indirect action: major events occur completely off-screen, and the script focuses entirely on the domestic normalcy before and after the event [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:10-13](). 

When adapting Ozu's framework across mediums, boundaries are enforced via `SKILL.md`:
* **Structural Skeletons & Templates**: Fully transferable as narrative engines [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:20-25]().
* **Fifteen Recurring Writing Rules**: Transferable to film and series, provided capacity preconditions are met (e.g., off-screen events require $\ge 100$ scenes) [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:24-25]().
* **Formatting Rules**: Japanese column formatting (`○地点（时间）`) cannot be directly mapped to Western screenwriting formats; use `sw-format-adaptation` instead [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:26-29]().

```mermaid
graph TD
    A["OzuPromptInput"] --> B["ozu-screenplay-style/SKILL.md"]
    B --> C["OffScreenEventEngine"]
    B --> D["LieDrivenPlotParser"]
    B --> E["MinimalSyllableConfession"]
    C --> F["reference.md Scene Tables"]
    D --> F
    E --> F
```
*Figure 1: Data flow and execution path for Ozu screenplay parsing.*

Sources:
- `plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md` [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:1-62]()
- `plugins/screenwriting/skills/ozu-screenplay-style/reference.md` [plugins/screenwriting/skills/ozu-screenplay-style/reference.md:1-30]()

---

## 2. Chekhov Dramaturgy (`chekhov-dramaturgy`)

The `chekhov-dramaturgy` skill encapsulates playwriting and screenplay adaptation mechanics based on Anton Chekhov’s major multi-act plays, nine one-acts, letters, and the Stanislavsky/Nemirovich-Danchenko rehearsal notes [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:1-11]().

### Evolutionary Line and Structural Architecture
Chekhov's dramaturgy progresses from active melodrama to mood-based ensemble drama. Key structural mechanisms defined in `chekhov-dramaturgy/SKILL.md` include:
* **Four-Act Even-Numbered Structure**: Bypasses traditional odd-numbered dramatic peaks in favor of localized emotional states (e.g., Act I: morning/hope; Act II: inertia/rumination; Act III: isolation; Act IV: collapse/departure) [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:58-61]().
* **Off-Stage Central Events**: Major violence or pivotal plot events occur off-stage (e.g., distant gunshots in *The Seagull* and *The Three Sisters*, auction results in *The Cherry Orchard*) [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:68-74]().
* **The Three-Layer Ending**: Concludes with a hopeful monologue by younger/believing characters, a nihilistic interjection, and mundane household action [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:95-100]().

```mermaid
graph TD
    A["ChekhovPromptInput"] --> B["chekhov-dramaturgy/SKILL.md"]
    B --> C["FourActMoodStructure"]
    B --> D["OffStageEventEngine"]
    B --> E["ThreeLayerEndingHandler"]
    C --> F["chekhov-dramaturgy/reference.md"]
    D --> F
    E --> F
```
*Figure 2: Execution path for Chekhovian dramaturgy skill parsing.*

Sources:
- `plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md` [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:1-100]()
- `plugins/screenwriting/skills/chekhov-dramaturgy/reference.md` [plugins/screenwriting/skills/chekhov-dramaturgy/reference.md:1-50]()

---

## 3. Natural Language to Code Entity Space Mapping

To bridge natural language prompts with the internal code representations of the repository, Layer 4 skills map high-level dramatic requirements to concrete markdown instruction files and reference corpora.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Write a quiet Ozu family drama'"
        NL2["'Create a Chekhovian ensemble play'"]
    end
    subgraph "Code Entity Space"
        CE1["plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md"]
        CE2["plugins/screenwriting/skills/ozu-screenplay-style/reference.md"]
        CE3["plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md"]
        CE4["plugins/screenwriting/skills/chekhov-dramaturgy/reference.md"]
    end
    NL1 --> CE1
    CE1 --> CE2
    NL2 --> CE3
    CE3 --> CE4
```
*Figure 3: Bridging user prompts to skill frontmatter and reference documents.*

Sources:
- `plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md` [plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md:1-15]()
- `plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md` [plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md:1-15]()

---

# Page: Succession and Series Case Studies

# Succession and Series Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/succession-series-writing/SKILL.md
- plugins/screenwriting/skills/sw-series-case-studies/SKILL.md
- plugins/screenwriting/skills/sw-series-case-studies/reference-asia.md
- plugins/screenwriting/skills/sw-series-case-studies/reference-pilots.md
- plugins/screenwriting/skills/sw-series-case-studies/reference.md

</details>



## Purpose and Scope

This leaf page documents Layer 4 master corpora parsing for television series and ensemble methodologies, specifically covering the `succession-series-writing` skill and the `sw-series-case-studies` primary text reference library. It details the structural parsing of Jesse Armstrong's 39 shooting scripts for *Succession*, American broadcast/cable teleplay corpora (*The West Wing*, *The Sopranos*, *Downton Abbey*, *Fleabag*), Calvisi's pilot beat sheet database, and Asian relationship/drama reference libraries (Yuji Sakamoto and Noh Hee-kyung). 

Sources: `plugins/screenwriting/skills/succession-series-writing/SKILL.md:1-15`, `plugins/screenwriting/skills/sw-series-case-studies/SKILL.md:1-12`

---

## 1. Succession Ensemble Methodology (`succession-series-writing`)

The `succession-series-writing` skill distills Jesse Armstrong's four seasons and 39 shooting scripts (Faber 2023), along with editorial notes and writers' room essays by Frank Rich and Lucy Prebble. It establishes mechanisms for handling streaming hours lacking explicit act breaks, container episodes based on ceremonial running orders, and downward-propagating power dynamics.

### Key Structural Patterns and Data Flow

1. **Invisible-Act Test**: For scripts lacking `ACT` markers, acts are inferred via three criteria: chronological day markers, location/transport transitions, and core question shifts [plugins/screenwriting/skills/succession-series-writing/SKILL.md:62-63].
2. **Container Episodes**: Encapsulating an entire episode within a fixed-schedule public event (wedding, funeral, board meeting) where procedural steps replace traditional act breaks [plugins/screenwriting/skills/succession-series-writing/SKILL.md:65-66].
3. **Pressure Chambers**: Constraining characters within physical locations while simultaneously restricting information flow or communication access [plugins/screenwriting/skills/succession-series-writing/SKILL.md:68-69].
4. **Ensemble Dynamics**: Managing concurrent wants via the rule of conflicting character objectives (`want/need` mapping) and the downward cascading of humiliation (`Logan -> Roman -> Tom -> Greg`) [plugins/screenwriting/skills/succession-series-writing/SKILL.md:106-107].

### Diagram 1: Succession Skill Architecture & Parsing Flow
The following diagram maps the Natural Language invocation space for dynastic family drama requests to the underlying codebase entities in `succession-series-writing`.

```mermaid
graph TD
    A["UserPromptDynasticDrama"] --> B["succession-series-writing/SKILL.md"]
    B --> C["reference.md"]
    B --> D["InvisibleActInference"]
    B --> E["ContainerEpisodeMapper"]
    C --> F["SeasonArcsAndGrid"]
    C --> G["SetPieceTemplates"]
    D --> H["DayMarkersAndPowerShifts"]
    E --> I["CeremonialRunningOrder"]
    
    sub5["Code Entity Space"]
    style sub5 stroke:#000,stroke-width:2px
    class B,C,D,E,F,G,H,I sub5
```

Sources: `plugins/screenwriting/skills/succession-series-writing/SKILL.md:1-109`

---

## 2. Television Series Case Studies (`sw-series-case-studies`)

The `sw-series-case-studies` skill provides primary text corpora analyses across four major Western television styles, alongside methodology guides for pilot structure, bottle episodes, and multi-thread ensemble weaving.

### Primary Text Corpora

1. **The West Wing**: Aaron Sorkin's 6 shooting scripts. Establishes network four-act structures plus teasers, walk-and-talk sequencing, and procedural background lines (`sw-series-case-studies/reference.md`) [plugins/screenwriting/skills/sw-series-case-studies/SKILL.md:36-48].
2. **The Sopranos**: David Chase's 5 shooting scripts. Defines the 35-beat episodic template, dual-life irony formulas, and therapeutic framing devices (`sw-series-case-studies/reference.md`) [plugins/screenwriting/skills/sw-series-case-studies/SKILL.md:61-70].
3. **Downton Abbey**: Julian Fellowes's Season 2 shooting scripts with 419 author footnotes. Details 8 to 12 parallel storylines and institutional conflict mechanics (`sw-series-case-studies/reference.md`) [plugins/screenwriting/skills/sw-series-case-studies/SKILL.md:81-91].
4. **Fleabag**: Phoebe Waller-Bridge's 12 shooting scripts. Implements fourth-wall integration as a seasonal arc and half-hour six-episode structural templates [plugins/screenwriting/skills/sw-series-case-studies/SKILL.md:97-102].

### Diagram 2: Series Case Studies Lookup Routing
The diagram below bridges natural language queries for pilot structures and series breakdowns to the corresponding reference files in `sw-series-case-studies`.

```mermaid
graph TD
    A["UserQuerySeriesStructure"] --> B["sw-series-case-studies/SKILL.md"]
    B --> C["sw-series-case-studies/reference.md"]
    B --> D["sw-series-case-studies/reference-pilots.md"]
    B --> E["sw-series-case-studies/reference-asia.md"]
    C --> F["WestWingAndSopranosScripts"]
    D --> G["CalvisiPilotBeatSheets"]
    E --> H["SakamotoDialogueDramaturgy"]

    sub6["Code Entity Space"]
    style sub6 stroke:#000,stroke-width:2px
    class B,C,D,E,F,G,H sub6
```

Sources: `plugins/screenwriting/skills/sw-series-case-studies/SKILL.md:1-102`, `plugins/screenwriting/skills/sw-series-case-studies/reference.md:1-145`

---

## 3. Pilot Beat Sheets and Asian Series Reference Libraries

This section covers quantitative metrics extracted from Calvisi's pilot database and Yuji Sakamoto's dialogue-driven feature/series dramaturgy.

### Calvisi Pilot Metrics and Industry Benchmarks

Extracted from成片 (completed episode) transcriptions across 8 pilots (*Scandal*, *Mr. Robot*, *True Detective*, *The Walking Dead*, *Game of Thrones*, *Breaking Bad*, *House of Cards*, *Mad Men*):
* **Midpoint**: Consistently clusters around minutes 24–30 [plugins/screenwriting/skills/sw-series-case-studies/reference-pilots.md:24].
* **Approach of Plot (AOP)**: Falls between minutes 36–48 (predominantly 37–40) [plugins/screenwriting/skills/sw-series-case-studies/reference-pilots.md:24].
* **Dark Night of the Soul / All Is Lost**: Occurs at approximately 80% episode length (minutes 43–52) [plugins/screenwriting/skills/sw-series-case-studies/reference-pilots.md:24].

### Asian Reference: Yuji Sakamoto's Dialogue Dramaturgy

Analyzed via *We Made a Beautiful Bouquet* (`sw-series-case-studies/reference-asia.md`), featuring 159 scenes and 1,822 functional lines:
* **Scene Length Distribution**: Short scenes dominate (45% of scenes have $\le$ 5 functional lines), anchoring narrative weight onto 4 to 5 core long scenes (meeting, confession, first argument, breakup) [plugins/screenwriting/skills/sw-series-case-studies/reference-asia.md:13, 28].
* **Voice-Over Track Architecture**: Employs 151 explicit voice-over diary entries (`绢（独白）` / `麦（独白）`) sharing unified temporal clocks to construct parallel internal monologues [plugins/screenwriting/skills/sw-series-case-studies/reference-asia.md:86].
* **Object-Driven Subtext**: Replaces exposition with shared cultural artifact inventories (book lists, ticket stubs) that evolve in semantic meaning across multi-year timelines [plugins/screenwriting/skills/sw-series-case-studies/reference-asia.md:139-174].

Sources: `plugins/screenwriting/skills/sw-series-case-studies/reference-pilots.md:1-111`, `plugins/screenwriting/skills/sw-series-case-studies/reference-asia.md:1-100`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-hangdang.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-shisanzhe.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md
- plugins/screenwriting/skills/sw-workflow/SKILL.md
- plugins/screenwriting/skills/sw-workflow/terms.md

</details>



## Purpose and Scope
This page defines the core codebase entities, agent standards, general dramaturgy concepts, television infrastructure terms, and Chinese opera craft vocabulary implemented across the `screenwriting-skills` repository. It serves as a technical reference linking natural-language craft concepts to their exact file paths, schemas, and orchestration contexts.

---

## 1. Codebase Architecture & File Structures

*   **`SKILL.md`**: The primary executable unit for agent runtimes following the open `agentskills.io` specification. Contains YAML frontmatter (`name`, `description`) and Markdown instruction bodies [plugins/screenwriting/skills/sw-workflow/SKILL.md:1-4](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:1-4]().
*   **`reference.md`**: Supplementary markdown files containing tabular data, board card layouts, metric charts, and deep-dive historical/technical rules referenced conditionally by primary skills [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:20-24](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md:1-7]().
*   **`story-bible.md`**: A single-file persisted session state artifact that tracks project phase progress, immutable decisions, and a chronological decision log, eliminating context loss across agent sessions [plugins/screenwriting/skills/sw-workflow/SKILL.md:8-12](), [plugins/screenwriting/skills/sw-workflow/SKILL.md:16-34]().
*   **`terms.md`**: The multilingual terminology anchoring infrastructure. Maps standard English craft vocabulary to Chinese source translations and preserves non-English/traditional terms (e.g., *戏眼*, *扣子*, *ト書き*) with mandatory glosses across runtime outputs [plugins/screenwriting/skills/sw-workflow/terms.md:1-14]().
*   **`agentskills.io`**: The open technical standard governing directory layout, frontmatter constraints (`description` <= 1024 characters, matching directory names), and multi-agent compatibility for Claude Code and OpenAI Codex [README.md:7]().
*   **`marketplace.json` policy fields**: Configuration properties inside plugin marketplace manifests (`.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json`) defining plugin distribution parameters, categories, and safety/policy assertions.

```mermaid
graph TD
    A["NaturalLanguageQuery"] --> B["RuntimeOrchestrator"]
    B --> C["sw-workflow/SKILL.md"]
    C --> D["story-bible.md"]
    C --> E["terms.md"]
    C --> F["sw-chinese-opera-banqiang/reference.md"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: [README.md:7](), [plugins/screenwriting/skills/sw-workflow/SKILL.md:1-34](), [plugins/screenwriting/skills/sw-workflow/terms.md:1-14]() *

---

## 2. Workflow & Structural Orchestration

*   **Stage Table**: Sequential execution maps defined in `sw-workflow`. Features follow stages 0-7 (startup to business/submission), while TV/streaming series follow a dedicated series stage table (S0-S7) [plugins/screenwriting/skills/sw-workflow/SKILL.md:39-49](), [plugins/screenwriting/skills/sw-workflow/SKILL.md:82-91]().
*   **Entry Path**: Initialization routing logic that inspects user intent and establishes the starting stage (e.g., standard feature development, reverse-engineering an existing draft, adaptation, or specialized opera tracks) [plugins/screenwriting/skills/sw-workflow/SKILL.md:63-76]().
*   **Act Out**: Structural segment boundaries in television and series scripts designed around commercial breaks or narrative pressure points that trigger narrative questions [plugins/screenwriting/skills/sw-workflow/terms.md:84]().
*   **Beat Sheet**: A chronological list of narrative turning points, micro-actions, and emotional shifts (such as Blake Snyder's BS2 15-beat map or episodic beat outlines) [plugins/screenwriting/skills/sw-workflow/terms.md:33]().
*   **Logline**: A one-sentence summary encapsulating the protagonist, inciting incident, core conflict, and stakes (referred to in translation traditions as *计程绳*) [plugins/screenwriting/skills/sw-workflow/terms.md:51]().

Sources: [plugins/screenwriting/skills/sw-workflow/SKILL.md:39-91](), [plugins/screenwriting/skills/sw-workflow/terms.md:33-84]()

---

## 3. Series & Television Infrastructure

*   **Series Engine**: The sustainable structural and thematic framework that allows a multi-episode or multi-season series to generate infinite valid story permutations without exhausting its core premise [plugins/screenwriting/skills/sw-workflow/SKILL.md:85]().
*   **Franchise Four Elements**: The foundational setup comprising concept, conflict, theme, and story pattern used in series bibles [plugins/screenwriting/skills/sw-workflow/SKILL.md:85]().
*   **Showrunner**: The total producer and head writer (`剧目管理人`) responsible for overall vision, staffing, and final script cohesion [plugins/screenwriting/skills/sw-workflow/terms.md:72]().
*   **Writers' Room**: The collaborative environment where story breaking, beat sheet mapping, outline locking, and revision notes take place under showrunner oversight [plugins/screenwriting/skills/sw-workflow/SKILL.md:89-90]().

Sources: [plugins/screenwriting/skills/sw-workflow/SKILL.md:85-90](), [plugins/screenwriting/skills/sw-workflow/terms.md:72]()

---

## 4. Chinese Opera & Traditional Craft

*   **Banqiang / 板腔体**: The metric singing system used in Peking opera, Yu opera, Yue opera, and Qinqiang, where sung passages rely on paired seven- or ten-character lines varied by metre (*banshi*) rather than fixed tune patterns [plugins/screenwriting/skills/sw-workflow/terms.md:153](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:3-36]().
*   **Qupai / 曲牌体**: The tune-pattern singing system used in Yuan Zaju, Ming/Qing Chuanqi, and Kunqu, where lyrics are fitted into pre-existing, fixed-melodic-structure musical units (*qupai*) [plugins/screenwriting/skills/sw-workflow/terms.md:154](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:33-37]().
*   **Banshi / 板式**: Metre types within the banqiang system (e.g., *daoban*, *manban*, *yuanban*, *kuaiban*) that dictate tempo, emotional coloring, and syllable constraints [plugins/screenwriting/skills/sw-workflow/terms.md:155](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md:10-70]().
*   **Shisanzhe / 十三辙**: The thirteen rhyming categories governing operatic lyric composition and rhyme scheme enforcement [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-shisanzhe.md:1-13]().
*   **Luogu / 锣鼓**: Percussion accompaniment patterns (*luogubang*) that structure stage movements, entrances, exits, and emotional transitions [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:20-23]().
*   **Hangdang / 行当**: The formalized role-type classification system (*Sheng, Dan, Jing, Chou*) that dictates character execution, physical styling (*qianshi*), and musical range prior to psychological individualization [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-hangdang.md:11-19]().
*   **戏眼 (Xìyǎn)**: The one-line core aesthetic attraction or focal point of an episode or scene [plugins/screenwriting/skills/sw-workflow/terms.md:134]().
*   **扣子 (Kòuzi)**: The suspension or cliffhanger device at the end of a segment or scene (*收煞*) [plugins/screenwriting/skills/sw-workflow/terms.md:135]().
*   **Medium Boundary Table**: A prescriptive matrix mapping which general dramaturgical rules apply to traditional media (such as Chinese opera) and which are explicitly overridden (e.g., replacing 3-act paradigm card structures with flowing field-based scene structures) [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:44-69]().

```mermaid
graph TD
    A["OperaQueryOrInvocation"] --> B["sw-chinese-opera-banqiang/SKILL.md"]
    B --> C["reference.md"]
    B --> D["reference-hangdang.md"]
    B --> E["reference-shisanzhe.md"]
    C --> F["BanshiMetricsTable"]
    D --> G["HangdangFiveFactors"]
    E --> H["ShisanzheRhymeTable"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:3-24](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md:10-70](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-hangdang.md:11-30](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-shisanzhe.md:1-15]()*