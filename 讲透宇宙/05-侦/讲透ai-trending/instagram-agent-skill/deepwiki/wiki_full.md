# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [README.md](README.md)

</details>



The `instagram-agent` pack is a collection of 13 Claude skills paired with local Python utilities designed to run an Instagram account locally [.claude-plugin/plugin.json:2-3, README.md:1-4]. It operates entirely without posting APIs or external server dependencies; content is drafted, linted, scored, and humanized locally before a human user approves it for publishing [README.md:3-4, README.md:18]. 

The system bridges natural language instruction with deterministic Python scripts (`hookscore.py`, `beats.py`, `caption.py`) to enforce constraints like feed truncation windows, pacing limits, and AI-fingerprint decontamination [README.md:73-150].

Sources: [.claude-plugin/plugin.json:1-13](), [README.md:1-18]()

---

## Architecture Overview

```mermaid
graph TD
    User["UserNaturalLanguageInput"] --> Claude["ClaudePluginEnvironment"]
    Claude --> PluginManifest["plugin.json"]
    Claude --> VoiceTpl["voice.md"]
    Claude --> SkillDir["SkillDirectories (ig-reel, ig-caption, etc.)"]
    SkillDir --> PythonUtil["Local Python Utilities (hookscore.py, beats.py, caption.py)"]
    PythonUtil --> Output["Validated Draft / Scorecard"]
    Output --> ApprovalGate["Human Approval Gate (No Auto-Post)"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: High-level execution flow from user prompt through plugin manifests, skill execution, local Python linting utilities, and the human approval gate.*

Sources: [.claude-plugin/plugin.json:1-13](), [README.md:18-54]()

---

## 1.1 Installation and Plugin Manifests

The plugin registers itself within the Claude environment through declarative metadata files [.claude-plugin/plugin.json:1-13]. Versioning, licensing (`MIT`), and author details are governed by `.claude-plugin/plugin.json`, allowing integration via Claude plugin marketplaces or manual local directory symlinks [README.md:37-43]. 

For comprehensive details on manifest configuration schema, repository ignore rules (`.gitignore`), and global versus project-local installation workflows, see [Installation and Plugin Manifests](#1.1).

Sources: [.claude-plugin/plugin.json:1-13](), [README.md:30-48]()

---

## 1.2 Skill Architecture and Conventions

Each skill within the 13-part suite follows a standardized layout consisting of a primary instruction file (`SKILL.md`), supporting JSON configuration data (such as hook formulas or rubrics), and specialized Python execution scripts [README.md:55-72]. Slash-command routing invokes these environments, which uniformly integrate a shared voice template (`templates/voice.md`) to maintain consistent stylistic tone across disparate generation tasks [README.md:49-54].

For detailed documentation on directory topology, slash-command execution pipelines, approval gate mechanics, and voice template configuration, see [Skill Architecture and Conventions](#1.2).

Sources: [README.md:49-72]()

---

# Page: Installation and Plugin Manifests

# Installation and Plugin Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope
This document covers the technical mechanics of how the `instagram-agent-skill` pack is packaged, registered, and maintained for Claude Code environments. It details the structural metadata defined in `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`, version control hygiene policies enforced via `.gitignore`, and the legal parameters governed by the MIT `LICENSE`.

Sources: [.claude-plugin/plugin.json:1-13](), [.claude-plugin/marketplace.json:1-18](), [.gitignore:1-5](), [LICENSE:1-21]()

---

## Plugin Registration and Manifests

The installation architecture relies on two configuration files located in the `.claude-plugin/` directory. These files declare the plugin identity, system requirements, repository pointers, and discovery parameters for Claude Code integration.

The primary configuration resides in `.claude-plugin/plugin.json`, which specifies the package identifier `instagram-agent`, semantic versioning (`1.0.0`), author metadata, repository endpoints, and a categorized keyword array [.claude-plugin/plugin.json:1-13](). 

The marketplace registration is handled by `.claude-plugin/marketplace.json`, which conforms to Anthropic's marketplace schema (`https://anthropic.com/claude-code/marketplace.schema.json`) [.claude-plugin/marketplace.json:1-3](). It registers the root source directory (`./`) under the productivity category, enabling local or remote resolution by the agent host [.claude-plugin/marketplace.json:9-17]().

```mermaid
graph TD
    NL_Discovery[""Claude Code Marketplace""] -->|References| MarketplaceJson["".claude-plugin/marketplace.json""]
    NL_Installer[""Plugin Installer""] -->|Reads Source| LocalDir[""./ (Root Directory)""]
    MarketplaceJson -->|Points To| PluginJson["".claude-plugin/plugin.json""]
    PluginJson -->|Declares Metadata| AgentSkill[""instagram-agent (v1.0.0)""]

    subgraph "Natural Language Space"
        NL_Discovery
        NL_Installer
    end

    subgraph "Code Entity Space"
        MarketplaceJson
        PluginJson
        LocalDir
        AgentSkill
    end
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for plugin discovery and registration schemas.*

Sources: [.claude-plugin/plugin.json:1-13](), [.claude-plugin/marketplace.json:1-18]()

---

## Repository Hygiene and Licensing

To maintain repository cleanliness and protect compiled or temporary artifacts from entering version control, the project utilizes a strict ignore policy defined in `.gitignore`. 

The `.gitignore` configuration targets five distinct classes of ephemeral files [.gitignore:1-5]():
1. Operating system metadata (`.DS_Store`) [.gitignore:1-1]()
2. Python compilation caches (`__pycache__/`, `*.pyc`) [.gitignore:2-3]()
3. Local virtual environments (`.venv/`) [.gitignore:4-4]()
4. General temporary execution files (`*.tmp`) [.gitignore:5-5]()

Legal distribution and usage rights are established by the root `LICENSE` file [LICENSE:1-21](). The repository operates under the MIT License, granting permissive use, modification, distribution, and sublicensing rights under copyright holder Jake Schincariol (2026) [LICENSE:1-4]().

```mermaid
graph TD
    NL_Hygiene[""Version Control Filter""] -->|Excludes Artifacts| GitIgnore[".gitignore"]
    NL_Legal[""Open Source Legal Grant""] -->|Establishes Terms| LicenseFile[""LICENSE""]
    
    GitIgnore -->|Ignores| PyCache[""__pycache__/ & *.pyc""]
    GitIgnore -->|Ignores| Env["".venv/""]
    GitIgnore -->|Ignores| Temp[""*.tmp & .DS_Store""]
    
    LicenseFile -->|Grants| MitTerms[""MIT License Terms (Jake Schincariol, 2026)""]

    subgraph "Natural Language Space"
        NL_Hygiene
        NL_Legal
    end

    subgraph "Code Entity Space"
        GitIgnore
        LicenseFile
        PyCache
        Env
        Temp
        MitTerms
    end
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for repository hygiene and legal licensing.*

Sources: [.gitignore:1-5](), [LICENSE:1-21]()

---

# Page: Skill Architecture and Conventions

# Skill Architecture and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/ig-human/SKILL.md](skills/ig-human/SKILL.md)
- [templates/voice.md](templates/voice.md)

</details>



This page details the architectural design and structural conventions governing the 13 Claude skills within the `instagram-agent-skill` ecosystem [README.md:1-3]. It covers the standard skill directory topology (`SKILL.md`, JSON domain data, and local Python utilities), slash-command routing mechanisms, mandatory human approval gates, and the shared state configuration (`voice.md`).

---

## 1. The Standard Skill Directory Topology

Every skill in the package follows a uniform directory layout residing under the `skills/` namespace. A skill directory combines declarative LLM instruction files with structured data modules and air-gapped, zero-dependency Python scripts. 

The standard components of a skill directory include:
- `SKILL.md`: Contains the frontmatter configuration (`name`, `description`) and operational instructions that dictate how Claude handles the domain [skills/ig-human/SKILL.md:1-10].
- **JSON Data Modules**: Static domain knowledge bases (e.g., `hooks.json`, `slop.json`, `rubric.json`) that parameterize scoring and linting logic [README.md:59-64, skills/ig-human/SKILL.md:23-28].
- **Executable Python Utilities**: Local deterministic scripts (e.g., `humanize.py`, `detect.py`, `hookscore.py`, `beats.py`, `caption.py`) that perform programmatic parsing, scoring, and text decontamination without network dependencies [README.md:73-77, skills/ig-human/SKILL.md:14-21].

Title: Skill Topology Architecture
```mermaid
graph TD
    User["User Input Space"] --> SlashCmd["Slash Command Routing"]
    SlashCmd --> SkillMd["skills/ig-human/SKILL.md"]
    SkillMd --> JsonData["JSON Data Module: slop.json"]
    SkillMd --> PyScript["Python Utility: humanize.py & detect.py"]
    JsonData --> PyScript
    PyScript --> Output["Deterministic Output Report"]
```
*Sources: [README.md:55-76](), [skills/ig-human/SKILL.md:1-28]*

---

## 2. Slash-Command Routing and Execution Model

Slash-commands (such as `/ig-reel`, `/ig-human`, `/ig-caption`, and `/ig-profile`) map directly to their corresponding skill directories in the workspace [README.md:57-71]. When a user invokes a command, Claude loads the instructions defined in the skill's `SKILL.md` file [skills/ig-human/SKILL.md:1-10]. 

Rather than relying purely on LLM probabilistic generation for structural metrics, the architecture delegates deterministic text processing and scoring to local Python execution pipelines. These scripts operate locally via `python3` invocations embedded in the skill workflows [README.md:80-82, skills/ig-human/SKILL.md:17-20].

Title: Command Routing and Script Pipeline
```mermaid
graph LR
    NL["Natural Language Request"] --> Route["Slash Command: /ig-human"]
    Route --> SkillDef["skills/ig-human/SKILL.md"]
    SkillDef --> Invocation["Shell Execution: python3 humanize.py"]
    Invocation --> Script["humanize.py / detect.py"]
    Script --> Report["Scored Decontamination Report"]
```
*Sources: [README.md:37-42](), [skills/ig-human/SKILL.md:1-21]*

---

## 3. Approval Gates and Safety Boundaries

A core architectural invariant of the system is absolute human agency: **"Nothing gets posted until you say yes"** [README.md:18]. 

Because the skill pack contains zero posting APIs, platform credentials, or remote upload integrations, all generated assets (scripts, captions, carousels, and comments) exist strictly as local text artifacts [README.md:3-4, README.md:73-76]. Automated validation scripts (`detect.py`, `caption.py`, `humanize.py`) act as programmatic approval gates that evaluate drafts against strict heuristic panels (e.g., the five-check detection panel or visible-window constraints) before presenting them to the user [README.md:101-148, skills/ig-human/SKILL.md:77-92].

Title: Approval Gate Data Flow
```mermaid
graph TD
    Draft["LLM Generated Draft Text"] --> Lint["Python Linting Utility: caption.py / detect.py"]
    Lint --> ScoreCheck{{"Score Evaluation: PASS / WARN / FAIL"}}
    ScoreCheck -->|Fail / Warn| UserFix["Manual Human Correction"]
    ScoreCheck -->|Pass Threshold| Gate["Approval Gate: User Review"]
    UserFix --> Draft
    Gate -->|"User Confirms Yes"| ManualPost["Manual Copy / Post to Instagram"]
```
*Sources: [README.md:18](), [README.md:101-148](), [skills/ig-human/SKILL.md:77-111]*

---

## 4. The Shared Voice Template (`voice.md`)

To maintain consistent tone across all 13 distinct skills, the architecture relies on a shared configuration file initialized at `~/.claude/instagram/voice.md` [README.md:49-51]. Every skill reads this file to parameterize its tone, formatting rules, and boundaries [README.md:3-51].

The template structure defined in `templates/voice.md` is partitioned into explicit schema sections:
- **Who I am**: Identity parameters, handle, target audience profile, and product offerings [templates/voice.md:16-24].
- **What I sound like**: Reference reels, camera demeanor, lexical inclusions/exclusions, profanity stance, emoji usage, delivery format, and spoken words-per-minute (`wpm`) [templates/voice.md:25-37].
- **My positions**: Core contrarian beliefs that drive hook generation [templates/voice.md:38-46].
- **Off limits**: Restricted topics, compliance boundaries, and unmentionable entities [templates/voice.md:47-52].
- **Proof I can use**: Verified factual data, metrics, and case studies used to ground script generation and prevent placeholder insertion [templates/voice.md:53-61].
- **The ask**: Default keyword CTAs and destination link targets [templates/voice.md:62-68].

Title: Shared Voice Configuration Flow
```mermaid
graph TD
    VoiceConfig["templates/voice.md"] --> TargetPath["Copied to ~/.claude/instagram/voice.md"]
    TargetPath --> SkillRead["All 13 /ig-* Skills"]
    SkillRead --> Generation["Context-Aware Content Generation"]
```
*Sources: [README.md:49-54](), [templates/voice.md:1-68]*

---

# Page: Content Creation Skills

# Content Creation Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-carousel/SKILL.md](skills/ig-carousel/SKILL.md)
- [skills/ig-reel/SKILL.md](skills/ig-reel/SKILL.md)

</details>



## Overview and Scope

The generation-side skills within the `instagram-agent-skill` pack convert raw ideas into structured, platform-optimized publishing assets (reels, carousels, stories, captions, and repurposed derivatives) without executing direct posting APIs. These skills operate as structured prompting and local utility pipelines that govern hook formulation, typographic pacing, slide topology, and formatting constraints. 

For comprehensive technical specifications, child pages provide deep dives into individual skill mechanisms:
- Reel scripting workflows, hook formulas, and beat sheets: [ig-reel: Hooks and Beat Sheets](#2.1)
- Caption structure, linting rules, and visible window mechanics: [ig-caption: Drafting and Linting](#2.2)
- Slide sequence topology, grid cropping, and HTML generation: [ig-carousel and ig-story](#2.3)
- Media repurposing pipelines: [ig-repurpose](#2.4)

```mermaid
graph TD
    UserPrompt[""NaturalLanguage: User Prompt""] --> SlashRoute[""Slash Command Router""]
    SlashRoute --> ReelSkill[""Skill: /ig-reel""]
    SlashRoute --> CarouselSkill[""Skill: /ig-carousel""]
    ReelSkill --> HookScore[""Python Utility: hookscore.py""]
    ReelSkill --> BeatSheet[""Python Utility: beats.py""]
    CarouselSkill --> HtmlPipeline[""HTML Slide Engine: 1080x1350""]
    HookScore --> OutputBlock[""Structured Asset Output""]
    BeatSheet --> OutputBlock
    HtmlPipeline --> OutputBlock

    style UserPrompt fill:none,stroke:#000,stroke-width:1px
    style SlashRoute fill:none,stroke:#000,stroke-width:1px
    style ReelSkill fill:none,stroke:#000,stroke-width:1px
    style CarouselSkill fill:none,stroke:#000,stroke-width:1px
    style HookScore fill:none,stroke:#000,stroke-width:1px
    style BeatSheet fill:none,stroke:#000,stroke-width:1px
    style HtmlPipeline fill:none,stroke:#000,stroke-width:1px
    style OutputBlock fill:none,stroke:#000,stroke-width:1px
```

Sources: `skills/ig-reel/SKILL.md:19-24`, `skills/ig-carousel/SKILL.md:65-76`

---

## 2.1 ig-reel: Hooks and Beat Sheets

The `/ig-reel` skill transforms a raw concept into a validated short-form video script [skills/ig-reel/SKILL.md:14-24] by matching against 26 categorized hook formulas (`hooks.json`) [skills/ig-reel/SKILL.md:32-35] and executing local Python verification utilities [skills/ig-reel/SKILL.md:19-24]. Voice profiles loaded from `~/.claude/instagram/voice.md` ensure script syntax aligns with the speaker's natural cadence [skills/ig-reel/SKILL.md:27-31].

For detailed hook scoring mechanics, 26 formula categories, and beat sheet timecoding rules, see [ig-reel: Hooks and Beat Sheets](#2.1).

Sources: `skills/ig-reel/SKILL.md:12-42`

---

## 2.2 ig-caption: Drafting and Linting

Captions within the creation pipeline follow specific structural templates known as Job A (for reels and direct claims) and Job B (for carousels and supporting contexts) [skills/ig-carousel/SKILL.md:81-83]. Because Instagram truncates text past the 125-character visible window in the feed, hook positioning and line pacing are critical to earning engagement before truncation.

For complete coverage of regex linter checks, verdict states (`PASS`/`WARN`/`FAIL`), and hashtag caps, see [ig-caption: Drafting and Linting](#2.2).

Sources: `skills/ig-carousel/SKILL.md:81-83`, `skills/ig-reel/SKILL.md:90-90`

---

## 2.3 ig-carousel and ig-story

Carousels represent high-dwell interactive assets designed around step-by-step logic, framework breakdowns, or list formats [skills/ig-carousel/SKILL.md:12-23]. The architecture enforces a strict slide topology: a high-impact cover (6 words max), a stake-setting second slide, single-idea body cards, a recap slide optimized for screenshotting, and a terminal call-to-action (CTA) [skills/ig-carousel/SKILL.md:34-43]. 

To prevent clipping from profile grid cropping, files are structured at a `1080x1350` (4:5) aspect ratio [skills/ig-carousel/SKILL.md:49-65]. The build pipeline generates semantic HTML sections with `page-break-after: always` and processes them via headless renderers into exportable JPEGs or PNGs [skills/ig-carousel/SKILL.md:65-76].

```mermaid
graph LR
    CarouselInput[""Raw List/Steps Idea""] --> SlideTopo[""Slide Topology: Cover to CTA""]
    SlideTopo --> GridNorm[""Grid Constraint: 1080x1350 px""]
    GridNorm --> HtmlBuild[""HTML Render Pipeline""]
    HtmlBuild --> HumanGate[""Gate: /ig-human Verification""]
    HumanGate --> FinalFiles[""Exported Slide Deck""]

    style CarouselInput fill:none,stroke:#000,stroke-width:1px
    style SlideTopo fill:none,stroke:#000,stroke-width:1px
    style GridNorm fill:none,stroke:#000,stroke-width:1px
    style HtmlBuild fill:none,stroke:#000,stroke-width:1px
    style HumanGate fill:none,stroke:#000,stroke-width:1px
    style FinalFiles fill:none,stroke:#000,stroke-width:1px
```

For detailed slide topologies, grid safe zones, HTML templates, daily story sequencing, and DM funnel configuration, see [ig-carousel and ig-story](#2.3).

Sources: `skills/ig-carousel/SKILL.md:12-104`

---

## 2.4 ig-repurpose

The `/ig-repurpose` skill ingests long-form assets—such as podcast transcripts, long video files, or written case studies—and extracts standalone short-form building blocks. It isolates high-performing segments that can be reconfigured into standalone Reels or multi-slide carousels without diluting the core narrative.

For workflows governing transcript ingestion, extraction rules, and asset transformation matrices, see [ig-repurpose](#2.4).

Sources: None (Inferred from scoping and TOC definitions)

---

# Page: ig-reel: Hooks and Beat Sheets

# ig-reel: Hooks and Beat Sheets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-reel/SKILL.md](skills/ig-reel/SKILL.md)
- [skills/ig-reel/hooks.json](skills/ig-reel/hooks.json)

</details>



## Purpose and Scope

The `ig-reel` skill turns raw content ideas into high-retention Instagram Reels by enforcing programmatic hook scoring and timed beat sheets [skills/ig-reel/SKILL.md:1-24](). Rather than relying on guesswork, the skill structures the Reel writing process around 26 validated hook formulas, separate on-screen text timelines, and pacing constraints [skills/ig-reel/SKILL.md:25-54](). 

This parent page outlines the high-level Reel scripting workflow, the integration of `hooks.json`, and the division of labor between script creation and automated tooling. Detailed breakdowns of hook scoring algorithms and timecode generation are delegated to child pages [skills/ig-reel/SKILL.md:16-23]().

Sources: `skills/ig-reel/SKILL.md:1-24`, `skills/ig-reel/SKILL.md:25-54`

---

## Reel Scripting Workflow

The end-to-end execution of `ig-reel` follows a strict sequence to prevent creation bottlenecks and un-scored publishing:

```mermaid
graph TD
    Input["Raw Idea Input"] --> LoadVoice["Read voice.md or Transcribe 3 Reels"]
    LoadVoice --> LoadHooks["Parse skills/ig-reel/hooks.json"]
    LoadHooks --> GenHooks["Generate 3 Distinct Hook Options"]
    GenHooks --> ScoreHooks["Run hookscore.py Script"]
    ScoreHooks --> WriteScript["Draft Spoken Script & On-Screen Cards"]
    WriteScript --> TimeBeats["Run beats.py script.txt --target"]
    TimeBeats --> Humanize["Pass to /ig-human Quality Gate"]
    Humanize --> Output["Print REEL READY Block"]

    sub-systems style
    classDef file fill:none,stroke:#000,stroke-width:1px;
    classGenHooks,LoadHooks file
```
*Diagram 1: Natural Language Space to Code Entity Space mapping the `/ig-reel` command lifecycle through core scripts (`hookscore.py`, `beats.py`) and storage configs (`hooks.json`).*

Sources: `skills/ig-reel/SKILL.md:25-97`, `skills/ig-reel/hooks.json:1-12`

---

## The 26 Hook Formulas (`hooks.json`)

The foundation of the hooking mechanism is `skills/ig-reel/hooks.json`, which codifies 26 distinct psychological entry points [skills/ig-reel/hooks.json:1-12](). Each hook entry contains:
- An identifier and descriptive name [skills/ig-reel/hooks.json:13-16]().
- A string template and filled example [skills/ig-reel/hooks.json:16-18]().
- An optimized `on_screen` short-text version [skills/ig-reel/hooks.json:18-19]().
- Metadata on what content type it serves best and common traps [skills/ig-reel/hooks.json:19-21]().
- A regex `match` pattern used for reverse-classifying captured hooks in the wild [skills/ig-reel/hooks.json:21-23]().

| Hook ID | Formula Name | Template Shape | Target Metric |
| :--- | :--- | :--- | :--- |
| `1` | Cost Confession | `{Specific amount} is what {one mistake} cost me.` [skills/ig-reel/hooks.json:13-16]() | Trust & Retention |
| `2` | Negative Command | `Stop {common action}. Do {alternative} instead.` [skills/ig-reel/hooks.json:25-27]() | Saves & Arguments |
| `3` | Nobody Tells You | `Nobody tells you that {uncomfortable truth}.` [skills/ig-reel/hooks.json:34-36]() | New Audiences |
| `4` | The Replacement | `{This thing} replaced {expensive thing} for {price}.` [skills/ig-reel/hooks.json:44-46]() | Demos & Tools |
| `5` | Time Collapse | `This used to take me {long time}. It now takes {short time}.` [skills/ig-reel/hooks.json:54-56]() | Process Speed |

Sources: `skills/ig-reel/hooks.json:1-62`

---

## Script Architecture and On-Screen Rules

A Reel script generated by this skill separates spoken text from visual cues [skills/ig-reel/SKILL.md:99-102](). 

```mermaid
graph TD
    sub-system [Execution Pipeline]
    A["SKILL.md Command Entry"] --> B["hooks.json Selection"]
    B --> C["hookscore.py Evaluation"]
    C --> D["beats.py Timecode Assignment"]
    D --> E["~/.claude/instagram/log.md Append"]
```
*Diagram 2: Code entity routing from skill instruction definitions (`SKILL.md`) to scoring utilities and logging targets.*

Key constraints enforced during drafting:
- **On-Screen Card Limits**: Maximum six words per card, positioned to avoid the UI safe zones (`y=230` to `y=1440` and clear of the right 230 pixels) [skills/ig-reel/SKILL.md:103-111]().
- **Pacing Structure**: The first two seconds hold the hook claim, followed by the stake (0:02-0:07), one-idea-per-beat body frames, and a final loop condition [skills/ig-reel/SKILL.md:45-54]().

Sources: `skills/ig-reel/SKILL.md:43-54`, `skills/ig-reel/SKILL.md:99-113`

---

## Sub-Topic Details

For rigorous technical specifics on algorithmic scoring and timecode calculations, refer to the following child pages:

- **[hookscore.py and the Five-Property Hook Panel](#2.1.1)** — Covers the programmatic validation and scoring panel parameters for hook options.
- **[beats.py: Timecodes and Pacing Warnings](#2.1.2)** — Covers script text conversion to timecodes at target WPM and automated static-frame flagging.

Sources: `skills/ig-reel/SKILL.md:16-23`

---

# Page: hookscore.py and the Five-Property Hook Panel

# hookscore.py and the Five-Property Hook Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-reel/hooks.json](skills/ig-reel/hooks.json)
- [skills/ig-reel/hookscore.py](skills/ig-reel/hookscore.py)

</details>



## Purpose and Scope

`skills/ig-reel/hookscore.py` is a programmatic utility designed to evaluate the first line of an Instagram Reel against five local heuristics [skills/ig-reel/hookscore.py:3-10](). Operating entirely locally via text analysis, it measures properties common to high-retention hooks—such as optimal word count, concrete markers, stakes, front-loaded payloads, and target orientation [skills/ig-reel/hookscore.py:6-10](). It functions as a local linter and ranker for hooks defined in files like `skills/ig-reel/hooks.json` or supplied via standard input/CLI arguments [skills/ig-reel/hookscore.py:26-31, skills/ig-reel/hooks.json:1-4]().

Sources: `[skills/ig-reel/hookscore.py:3-31]()`, `[skills/ig-reel/hooks.json:1-4]()`

---

## The Five-Property Scoring Architecture

The scoring script analyzes raw text strings using regex patterns and lookup sets to assign a score between `0` and `100` across its evaluation panel [skills/ig-reel/hookscore.py:24, 39-89]().

### 1. Length Check (`check_length`)
The `check_length(text)` function evaluates whether a hook can land before a user scrolls away, assuming a spoken speed of approximately 165 words per minute (`2.75` words per second) [skills/ig-reel/hookscore.py:121-135](). 
- **Ideal Word Count**: Between `5` and `12` words yield a maximum score of `100.0` [skills/ig-reel/hookscore.py:127-128]().
- **Penalties**: Word counts below `5` or above `12` incur linear score deductions [skills/ig-reel/hookscore.py:129-132](). Character lengths exceeding `60` characters (impacting two-line on-screen text display) subtract an additional `12` points [skills/ig-reel/hookscore.py:133-134]().

### 2. Specificity Check (`check_specificity`)
The `check_specificity(text)` function counts concrete markers using `NUMBER_RE`, `PROPER_RE`, `SPOKEN_NUMBERS`, and `MONEY_WORDS` [skills/ig-reel/hookscore.py:40-64, 138-148]().
- **Metrics**: Detects digits, currency symbols, percentages, proper nouns, and spelled-out quantities (e.g., "twenty grand", "zero dollars") [skills/ig-reel/hookscore.py:40-64, 140-143]().
- **Scoring**: Zero concrete markers return a base score of `15.0`; each detected marker increases the score via `clamp(45 + hits * 30)` [skills/ig-reel/hookscore.py:145]().

### 3. Stakes Check (`check_stakes`)
The `check_stakes(text)` function evaluates tension, cost, negation, and risk by matching tokens against the `STAKES` set [skills/ig-reel/hookscore.py:67-79, 151-155](). Words like `stop`, `lost`, `mistake`, `nobody`, and `secret` signal a consequence or an unconventional truth that encourages the viewer to keep watching [skills/ig-reel/hookscore.py:67-79]().

Sources: `[skills/ig-reel/hookscore.py:39-89]`, `[skills/ig-reel/hookscore.py:121-155]()`

---

## Data Flow and Evaluation Pipeline

Input hook text enters the script via CLI arguments, file inputs (`hooks.txt`), or stdin, where it is normalized and passed through regex matchers and heuristic scoring functions `[skills/ig-reel/hookscore.py:26-31, 116-120]()`.

```mermaid
graph TD
    A["CLI / Stdin Input"] --> B["words(text) [skills/ig-reel/hookscore.py:116]"]
    B --> C["check_length(text) [skills/ig-reel/hookscore.py:121]"]
    B --> D["check_specificity(text) [skills/ig-reel/hookscore.py:138]"]
    B --> E["check_stakes(text) [skills/ig-reel/hookscore.py:151]"]
    C --> F["clamp(score) [skills/ig-reel/hookscore.py:112]"]
    D --> F
    E --> F
    F --> G["Ranked Hook Panel Output"]

    sub-1["Natural Language Space to Code Entity Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[skills/ig-reel/hookscore.py:26-31]`, `[skills/ig-reel/hookscore.py:112-155]()`

---

## Dealbreakers and Penalties

The scoring pipeline also inspects hooks for fatal anti-patterns using the `DEALBREAKERS` rule list [skills/ig-reel/hookscore.py:98-109](). If a hook contains disallowed constructs, specific penalty messages and score adjustments are triggered.

```mermaid
graph TD
    H["Raw Hook String"] --> I{"DEALBREAKERS Match [skills/ig-reel/hookscore.py:98]"}
    I -->|Match Found| J["Trigger DEALBREAKER Penalty [skills/ig-reel/hookscore.py:99-108]"]
    I -->|No Match| K["Pass to Heuristic Checks [skills/ig-reel/hookscore.py:121]"]
    J --> L["'stop scrolling' / Preambles / Greetings / Hashtags / Emojis [skills/ig-reel/hookscore.py:99-108]"]
    
    sub-2["Dealbreaker Filtering Architecture"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Recognized dealbreakers include:
- Opening with explicit retention demands like `"stop scrolling"` [skills/ig-reel/hookscore.py:99-100]().
- Video preambles such as `"in this video"` or `"I'm going to show you"` [skills/ig-reel/hookscore.py:101-102]().
- Conversational greetings (`"hey"`, `"hi"`, `"welcome"`) [skills/ig-reel/hookscore.py:103-104]() via `HASHTAG_RE` and `EMOJI_RE` [skills/ig-reel/hookscore.py:47-49, 105-108]().

Sources: `[skills/ig-reel/hookscore.py:47-49]`, `[skills/ig-reel/hookscore.py:98-109]()`

---

# Page: beats.py: Timecodes and Pacing Warnings

# beats.py: Timecodes and Pacing Warnings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-reel/beats.py](skills/ig-reel/beats.py)

</details>



## Purpose and Scope
`beats.py` converts raw Instagram Reel script text into a timed beat sheet prior to recording [skills/ig-reel/beats.py:3-4](). It estimates line durations via words-per-minute (WPM) calculations, generates running timecodes, and applies a suite of diagnostic rules to flag edit-killing pacing defects: hooks exceeding the 3-second attention threshold, static frames lacking visual changes, consecutive abstract blocks, duration deltas against a target, and loop potential [skills/ig-reel/beats.py:5-9]().

Sources: [skills/ig-reel/beats.py:1-22]()

---

## Command Line Interface and Usage
The script accepts raw text files or piped standard input, allowing flexible integration into drafting workflows [skills/ig-reel/beats.py:16-22]().

```bash
python3 skills/ig-reel/beats.py script.txt
python3 skills/ig-reel/beats.py script.txt --target 30
python3 skills/ig-reel/beats.py script.txt --wpm 185 --target 45
pbpaste | python3 skills/ig-reel/beats.py -
python3 skills/ig-reel/beats.py script.txt --json
```

Default parameters evaluate scripts at `165` WPM (words per minute), with a `3.0`-second hook window (`HOOK_WINDOW`), a `4.0`-second maximum beat duration before flagging static frames (`MAX_BEAT`), and an abstract run threshold of `3` consecutive beats (`ABSTRACT_RUN`) [skills/ig-reel/beats.py:11-14](), [skills/ig-reel/beats.py:40-42]().

Sources: [skills/ig-reel/beats.py:11-43]()

---

## Core Regex Patterns and Lexical Constants
To parse text into discrete words, sentences, and checkable data points, `beats.py` defines precise regular expressions and a stopword filter [skills/ig-reel/beats.py:29-38]().

*   `WORD_RE`: Matches alphanumeric tokens, dollar signs, percent signs, and apostrophes [skills/ig-reel/beats.py:29-29](). Currency formatting such as `$18,000` is handled by stripping internal commas before word counting so that spoken numbers map correctly to temporal estimates [skills/ig-reel/beats.py:46-47]().
*   `SENT_RE`: Splits text blocks on terminal punctuation (`.`, `!`, `?`) [skills/ig-reel/beats.py:30-30]().
*   `CONCRETE_RE`: Identifies checkable entities: monetary values (`$\s?\d`), numeric strings (`\b\d[\d,.]*\b`), and capitalized proper nouns (`(?<!^)\b[A-Z][a-z]{2,}\b`) [skills/ig-reel/beats.py:31-31]().
*   `STOPWORDS`: A set of common English articles, pronouns, prepositions, and auxiliary verbs excluded during loop detection comparisons [skills/ig-reel/beats.py:32-38]().

Sources: [skills/ig-reel/beats.py:29-38]()

---

## Architectural Data Flow
The analysis pipeline transforms raw input strings into structured beat dictionaries containing start times, durations, word counts, concrete data densities, structural labels, and warning flags [skills/ig-reel/beats.py:85-175]().

```mermaid
graph TD
    A["RawScriptInput"] --> B["split_beats(raw, wps)"]
    B --> C["analyse(raw, wpm, target)"]
    C --> D["WordCounting&DurationAssignment"]
    C --> E["StructuralLabeling(HOOK, MID, CTA)"]
    C --> F["PacingWarningEvaluation"]
    C --> G["LoopDetection"]
    F --> H["BeatSheetOutputDict"]
    G --> H
    
    Sources: [skills/ig-reel/beats.py:60-175]
```

### Script Parsing & Beat Splitting
The function `split_beats(raw, wps)` evaluates raw lines [skills/ig-reel/beats.py:60-82](). If a line's duration exceeds `1.5` times `MAX_BEAT`, it decomposes the paragraph into individual sentences using `SENT_RE`, grouping them into logical beats that respect the `MAX_BEAT` temporal ceiling [skills/ig-reel/beats.py:66-81]().

Sources: [skills/ig-reel/beats.py:60-82]()

---

## Pacing Warning Heuristics and Rules
The `analyse()` function checks four distinct failure modes that degrade viewer retention [skills/ig-reel/beats.py:85-175]().

```mermaid
graph TD
    I["analyse(raw, wpm, target)"] --> J["HookWindowCheck"]
    I --> K["StaticFrameCheck"]
    I --> L["AbstractRunCheck"]
    I --> M["LoopDetectionCheck"]
    
    J --> J1["Flag if Beat 1 > 3.0s or lacks concrete data"]
    K --> K1["Flag if any beat duration > 4.0s"]
    L --> L1["Flag if 3+ consecutive beats have 0 concrete items"]
    M --> M1["Check overlap of non-stopword hook and final beat"]
    
    Sources: [skills/ig-reel/beats.py:118-158]
```

1.  **Hook Window Violation**: If the first beat exceeds `HOOK_WINDOW` (`3.0s`) or contains zero concrete items (`concrete == 0`), the script flags that the hook fires after viewers have scrolled away [skills/ig-reel/beats.py:119-126]().
2.  **Static Frames**: Any individual beat with `dur > MAX_BEAT` (`4.0s`) generates a static frame warning, indicating an extended span on a single visual idea [skills/ig-reel/beats.py:128-135]().
3.  **Abstract Runs**: If `ABSTRACT_RUN` (`3`) consecutive beats pass without containing a number, price, or proper noun (`concrete == 0`), a warning notes the lack of checkable substance [skills/ig-reel/beats.py:137-146]().
4.  **Loop/Replay Detection**: Compares non-stopword tokens in the first beat against the final beat [skills/ig-reel/beats.py:148-157](). Matching terms validate a loop structure, providing seamless replays that drive algorithmic reach [skills/ig-reel/beats.py:152-154]().

Sources: [skills/ig-reel/beats.py:118-175]()

---

# Page: ig-caption: Drafting and Linting

# ig-caption: Drafting and Linting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-caption/SKILL.md](skills/ig-caption/SKILL.md)

</details>



The `ig-caption` skill provides a structured framework and local linter utility for drafting Instagram captions [skills/ig-caption/SKILL.md:1-9](). Operating without posting APIs [1](), it ensures that captions are optimized for the 125-character visible feed window [skills/ig-caption/SKILL.md:20-22](), adhere to platform constraints such as the five-hashtag limit [skills/ig-caption/SKILL.md:58-63](), integrate natural search terms [skills/ig-caption/SKILL.md:71-76](), and pass rigorous validation checks before a user copies and pastes them [skills/ig-caption/SKILL.md:100-119]().

Sources: `skills/ig-caption/SKILL.md:1-120`

---

## Caption Job Structure: Job A vs. Job B

Before drafting any text, the caption must be assigned a structural role to prevent redundancy with visual assets [skills/ig-caption/SKILL.md:24-27]().

```mermaid
graph TD
    UserRequest["User Request: \"Write Caption\""] --> DecideJob{Decide Job Type}
    DecideJob -->|"Reel has strong hook"| JobA["Job A: Context & Ask [skills/ig-caption/SKILL.md:28-32]"]
    DecideJob -->|"Static image / carousel cover"| JobB["Job B: Caption is Content / Hook [skills/ig-caption/SKILL.md:33-35]"]
    
    JobA --> VisibleWindow["First 125 chars: Plain Ask [skills/ig-caption/SKILL.md:43]"]
    JobB --> VisibleWindowB["First 125 chars: Hook Cliff [skills/ig-caption/SKILL.md:34-35]"]
    
    VisibleWindow --> SearchTerms["Integrate Search Terms [skills/ig-caption/SKILL.md:47-48]"]
    VisibleWindowB --> SearchTerms
```
*Diagram 1: Mapping natural language content requests to Job A and Job B code-level execution paths.*

* **Job A (Video Carries Hook):** Used when a Reel already contains a spoken and on-screen hook in the first two seconds [skills/ig-caption/SKILL.md:28-29](). The caption's sole responsibility is delivering the ask, contextual background, and natural search terms without competing with the video [skills/ig-caption/SKILL.md:29-31]().
* **Job B (Caption is Content):** Used for single images, photos, or carousel covers where line one must act as a concrete, short hook cut off at a cliff rather than mid-clause [skills/ig-caption/SKILL.md:33-35]().

Sources: `skills/ig-caption/SKILL.md:24-39`

---

## The 125-Character Visible Window and Shape

Instagram displays roughly 125 characters before truncating the text behind a `"... more"` prompt [skills/ig-caption/SKILL.md:4-4](). The `ig-caption` format mandates that critical value—either the direct ask (Job A) or the hook (Job B)—resides entirely within this boundary [skills/ig-caption/SKILL.md:43-44]().

```mermaid
graph TD
    SubCaption["Caption Draft"] --> WindowCheck["125-Char Visible Window [skills/ig-caption/SKILL.md:20-22]"]
    WindowCheck --> BodyText["Short Paragraphs & Search Terms [skills/ig-caption/SKILL.md:47-48]"]
    BodyText --> SingleAsk["Single Call-To-Action [skills/ig-caption/SKILL.md:49]"]
    SingleAsk --> HashtagLimit["Max 5 Targeted Hashtags [skills/ig-caption/SKILL.md:50]"]
```
*Diagram 2: Structural hierarchy enforced by the caption layout and validation pipeline.*

Key structural components include:
* **Line 1:** 125 visible characters containing no greetings, no initial hashtags, and no emoji as the first character [skills/ig-caption/SKILL.md:43-46]().
* **Body:** Two to six short paragraphs separated by single lines of whitespace, serving as the residence for natural search terms [skills/ig-caption/SKILL.md:47-48]().
* **The Ask:** Exactly one call-to-action (e.g., comment a keyword, save, or DM) [skills/ig-caption/SKILL.md:49]().
* **Hashtags:** Up to five specific topic labels, respecting Instagram's platform cap, avoiding generic tags like `#viral` or `#explorepage` [skills/ig-caption/SKILL.md:50-69]().

Sources: `skills/ig-caption/SKILL.md:40-77`

---

## Linter Pipeline and Execution

To evaluate drafts against structural rules, search terms, and formatting constraints, captions are processed locally via `caption.py` [skills/ig-caption/SKILL.md:13-18](). 

```bash
python3 caption.py caption.txt
python3 caption.py caption.txt --keywords "client proposals,agency pricing"
```[skills/ig-caption/SKILL.md:16-17]()

For detailed documentation on how `caption.py` parses text, executes regex validation patterns, and issues `PASS`, `WARN`, or `FAIL` verdicts, see [caption.py Linter Internals](#2.2.1).

Sources: `skills/ig-caption/SKILL.md:13-22`, `skills/ig-caption/SKILL.md:100-118`

---

# Page: caption.py Linter Internals

# caption.py Linter Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-caption/caption.py](skills/ig-caption/caption.py)

</details>



This page covers the technical internals of `skills/ig-caption/caption.py`, the local Python utility used to lint Instagram captions against feed constraints without relying on posting APIs [skills/ig-caption/caption.py:1-22](). It details the text analysis pipeline, the regex pattern definitions, the visual feed emulator, and the rule-based PASS/WARN/FAIL evaluation logic.

---

## 1. Pipeline Architecture: `analyse()` and `render()`

The linter operates by ingesting raw caption text (either from a file, standard input, or clipboard) and passing it through a dual-phase execution pipeline: text extraction/metric computation (`analyse()`) and visual feed rendering (`render_box()`) [skills/ig-caption/caption.py:61-149]().

```mermaid
graph TD
    Input["Raw Caption Text"] --> Read["Text Ingestion stdin/file"]
    Read --> Strip["Text Stripping & Normalization"]
    Strip --> VisWin["visible_window text, cut"]
    Strip --> Metrics["Extraction Regex Matchers"]
    VisWin --> RenderBox["render_box window, truncated"]
    Metrics --> Analyse["analyse text, cut, keywords"]
    VisWin --> Analyse
    Analyse --> Verdicts["Check Evaluation PASS/WARN/FAIL"]
    
    subgraph NaturalLanguageSpace
        Input
    end

    subgraph CodeEntitySpace
        Read
        Strip
        VisWin
        Metrics
        RenderBox
        Analyse
        Verdicts
    end
```

### Text Extraction and Windowing
- `visible_window(text, cut)`: Extracts the characters visible in the Instagram feed before the `... more` cutoff [skills/ig-caption/caption.py:61-64](). Instagram cuts mid-word; `visible_window` preserves this behavior by slicing strings directly at `cut` (defaulting to `TRUNCATE = 125` characters) [skills/ig-caption/caption.py:31]().
- `render_box(window, truncated, out, width)`: Formats the visible text into an ASCII bounding box (`width=52`) to simulate the mobile feed experience for the reviewer [skills/ig-caption/caption.py:67-76]().

Sources: `[skills/ig-caption/caption.py:30-76]()`

---

## 2. Regex Patterns and Lexical Constants

`caption.py` defines global configuration limits, regular expression matching engines, and regex-based intent structures to parse caption semantics.

```mermaid
graph TD
    Consts["Global Limits LIMIT=2200, TRUNCATE=125, HASHTAG_LIMIT=5"] --> Matchers
    Matchers --> HashRE["HASHTAG_RE r'(?:^|\s)(#[A-Za-z0-9_]+)'"]
    Matchers --> MentionRE["MENTION_RE r'(?:^|\s)(@[A-Za-z0-9_.]+)'"]
    Matchers --> LinkRE["LINK_RE URL & Domain Pattern"]
    Matchers --> EmojiRE["EMOJI_RE Unicode Range Matcher"]
    Matchers --> ConcreteRE["CONCRETE_RE Numbers & Capitalized Words"]
    Matchers --> AskPatterns["ASKS Array of CTA Regex Patterns"]
    Matchers --> FillerTags["FILLER_TAGS Set of Generic Hashtags"]

    subgraph NaturalLanguageSpace
        AskPatterns
        FillerTags
    end

    subgraph CodeEntitySpace
        Consts
        HashRE
        MentionRE
        LinkRE
        EmojiRE
        ConcreteRE
    end
```

### Constant and Pattern Specifications
- **Hard Limits**: `LIMIT = 2200` (Instagram maximum character limit), `TRUNCATE = 125` (feed preview window), and `HASHTAG_LIMIT = 5` (Instagram's cap per post/reel) [skills/ig-caption/caption.py:30-36]().
- **Entity Extractors**:
  - `HASHTAG_RE`: Matches hashtag tokens prefixed with whitespace or start-of-line [skills/ig-caption/caption.py:38]().
  - `MENTION_RE`: Matches account handles (`@username`) [skills/ig-caption/caption.py:39]().
  - `LINK_RE`: Captures HTTP/HTTPS URLs, `www.` links, and common TLD domains (`.com`, `.ai`, `.app`, etc.) [skills/ig-caption/caption.py:40-41]().
  - `EMOJI_RE`: Scans the Unicode emoji block ranges (`[\U0001F300-\U0001FAFF]`) [skills/ig-caption/caption.py:42]().
  - `CONCRETE_RE`: Identifies digits, currency amounts, or capitalized word sequences in the visible window to verify hook concreteness [skills/ig-caption/caption.py:43]().
- **Call-to-Action (CTA) Asks (`ASKS`)**: Tuple list of compiled regex patterns mapped to semantic CTA categories (e.g., comment keyword, DM me, save this, share this, follow, link in bio, swipe/tap, answer a question) [skills/ig-caption/caption.py:45-54]().
- **Filler Tags (`FILLER_TAGS`)**: A lookup set containing generic algorithmic tags (e.g., `#viral`, `#fyp`, `#explore`, `#trending`) that dilute topic relevance [skills/ig-caption/caption.py:56-58]().

Sources: `[skills/ig-caption/caption.py:30-58]()`

---

## 3. Check Panel and Verdict Rules

The `analyse()` function iterates through extracted tokens and evaluates structural compliance, returning an array of check dictionaries containing the check name, status (`PASS`, `WARN`, or `FAIL`), and a diagnostic detail string [skills/ig-caption/caption.py:79-149]().

| Check Name | Status Conditions | Evaluation Criteria |
| :--- | :--- | :--- |
| `LENGTH` | `FAIL` / `PASS` | Evaluates if total character count exceeds `LIMIT = 2200` [skills/ig-caption/caption.py:100-102](). |
| `FIRST LINE` | `FAIL` / `WARN` / `PASS` | Fails if the caption opens blank or on a hashtag/mention. Warns if the first line exceeds the `TRUNCATE` window (mid-thought cut). Passes if it lands whole within the window [skills/ig-caption/caption.py:104-114](). |
| `HOOK IS CONCRETE` | `PASS` / `WARN` | Passes if `CONCRETE_RE` matches numbers, currency, or proper nouns in the `visible_window()`; warns otherwise [skills/ig-caption/caption.py:116-118](). |
| `HASHTAGS` | `FAIL` / `WARN` / `PASS` | Fails if tag count exceeds `HASHTAG_LIMIT` (5). Warns if at the cap with generic tags or if generic filler tags are present. Passes otherwise [skills/ig-caption/caption.py:120-130](). |
| `TAG PLACEMENT` | `PASS` / `WARN` | Warns if any hashtag appears inside the visible window (wasting feed real estate); passes if placed below the fold [skills/ig-caption/caption.py:132-138](). |
| `LINKS` | `WARN` / `PASS` | Warns if any non-clickable URLs or web links are present in the caption body [skills/ig-caption/caption.py:140-142](). |
| `ONE ASK` | `PASS` / `WARN` | Passes if exactly one CTA (`ASKS`) is detected. Warns if zero or multiple CTAs are found [skills/ig-caption/caption.py:144-149](). |

Sources: `[skills/ig-caption/caption.py:79-149]()`

---

# Page: ig-carousel and ig-story

# ig-carousel and ig-story

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-carousel/SKILL.md](skills/ig-carousel/SKILL.md)
- [skills/ig-story/SKILL.md](skills/ig-story/SKILL.md)

</details>



## Purpose and Scope

This section covers the technical architecture and operational workflows of two core content-creation skills within the agent pack: `ig-carousel` and `ig-story`. While Reels optimize for cold, non-follower reach, carousels maximize dwell time and swipe engagement on the grid [skills/ig-carousel/SKILL.md:12-15] via structured multi-slide sequences and HTML-to-image export pipelines. Conversely, Instagram Stories target existing followers to build trust, deepen consideration, and drive conversions directly into Direct Messages (DMs) through frame-by-frame pacing and interactive sticker funnels [skills/ig-story/SKILL.md:13-19].

Sources: `skills/ig-carousel/SKILL.md:1-104`, `skills/ig-story/SKILL.md:1-98`

---

## Carousel Slide Sequence Topology

A high-performing Instagram carousel relies on strict sequential logic. The topology spans 6 to 10 slides, preventing drop-off while providing sufficient depth to break down complex ideas [skills/ig-carousel/SKILL.md:31-32]. 

```
1         COVER     the hook. 6 words or fewer, legible at thumbnail size.
2         THE STAKE why this matters in one sentence (acts as a second cover).
3 to N    ONE IDEA  Per-slide headline (3-7 words) + support text (max 25 words).
N+1       RECAP     The complete list formatted for screenshotting and sharing.
LAST      CTA       Single-action prompt (Save, Comment keyword, or Follow).
```

### Natural Language to Code Entity Space: Carousel Pipeline

The following diagram bridges the natural language concept of a carousel idea with the markdown skill definition and build artifacts specified in the codebase.

```mermaid
graph TD
    NL[""UserCarouselIdea""] -->|"/ig-carousel"| SKILL[""skills/ig-carousel/SKILL.md""]
    SKILL --> TOPOLOGY[""SlideSequenceTopology""]
    TOPOLOGY --> C1[""CoverSlide:Max6Words""]
    TOPOLOGY --> C2[""StakeSlide:SecondCover""]
    TOPOLOGY --> C3[""BodySlides:OneIdeaPerSlide""]
    TOPOLOGY --> C4[""RecapSlide:ScreenshotTarget""]
    TOPOLOGY --> C5[""CtaSlide:SingleAction""]
    C5 --> RENDER[""HTMLBuildPipeline:1080x1350px""]
    RENDER --> OUTPUT[""JPEG/PNGSlideFiles""]
```
*Sources: `skills/ig-carousel/SKILL.md:1-104`*

Sources: `skills/ig-carousel/SKILL.md:1-104`

---

## Grid Crop and HTML Build Pipeline

Carousels are formatted for Instagram's portrait grid layout. Rather than relying on direct platform image editors, the skill compiles decks into precise HTML documents before rendering [skills/ig-carousel/SKILL.md:65-66].

### Technical Specifications for Rendering
- **Dimensions**: Exactly `1080px` width by `1350px` height (4:5 aspect ratio) [skills/ig-carousel/SKILL.md:65, 73].
- **Safe Zones**: Cover text must remain clear of the outer 120 pixels on all sides to survive the profile grid crop [skills/ig-carousel/SKILL.md:51-52].
- **Typography**: Minimum font size of `32px` to ensure legibility on mobile viewports [skills/ig-carousel/SKILL.md:73-74].
- **DOM Structure**: Each slide is encapsulated in a HTML `<section>` element styled with `page-break-after: always` [skills/ig-carousel/SKILL.md:69].
- **Export**: Processed via headless browsers (`chrome headless --print-to-pdf`) or equivalent HTML-to-image utilities [skills/ig-carousel/SKILL.md:70].

Sources: `skills/ig-carousel/SKILL.md:45-77`

---

## Daily Story Sequences and Frame Architecture

Instagram Stories operate on an intimate, chronological model designed for existing followers [skills/ig-story/SKILL.md:13-18]. The daily sequence restricts frame counts to prevent tap-through drop-off while strategically positioning interactive elements [skills/ig-story/SKILL.md:21-25].

### The Daily Shape (3 to 7 Frames)
```
1       THE OPEN     Something happening today, featuring a face or hand.
2-3     THE MIDDLE   Core substance: process, result, or mistake.
4       THE ASK      Single sticker deployment (poll, question box, quiz, or link).
5       THE CLOSE    Resolution, outcome, or setup for tomorrow.
```

### Natural Language to Code Entity Space: Story Funnel

The following diagram bridges user requests regarding daily story planning to the structural rules and execution steps defined in the story skill.

```mermaid
graph TD
    REQ[""UserStoryRequest""] -->|"/ig-story"| SKILL[""skills/ig-story/SKILL.md""]
    SKILL --> DAILY[""DailyShapeSequence:3to7Frames""]
    DAILY --> F1[""Frame1:OpenWithFaceOrHand""]
    DAILY --> F2[""Frames2to3:MiddleContent""]
    DAILY --> F3[""Frame4:InteractiveSticker""]
    DAILY --> F4CLOSE[""Frame5:CloseAndSetup""]
    F3 --> FUNNEL[""DMResponseFunnel""]
    FUNNEL --> ACTION[""UserActsFirst:VoteOrReply""]
    ACTION --> REPLY[""ManualOrApprovedKeywordReply""]
```
*Sources: `skills/ig-story/SKILL.md:1-98`*

Sources: `skills/ig-story/SKILL.md:1-98`

---

## Story Sticker Mapping and The DM Funnel

Stickers serve distinct operational purposes within a story sequence. Deploying them incorrectly degrades viewer retention, while proper usage drives direct audience interaction.

| Sticker | Primary Objective | Operational Scenario |
| :--- | :--- | :--- |
| **Poll** | Maximize response volume [skills/ig-story/SKILL.md:40] | Broad sentiment or binary validation [skills/ig-story/SKILL.md:40] |
| **Question Box** | Harvest verbatim audience vocabulary [skills/ig-story/SKILL.md:41] | Sourcing content objections and hooks [skills/ig-story/SKILL.md:48-50] |
| **Quiz** | Educate through correction [skills/ig-story/SKILL.md:42] | Exposing niche misconceptions [skills/ig-story/SKILL.md:42] |
| **Slider** | Lightweight vibe check [skills/ig-story/SKILL.md:43] | Low-friction engagement [skills/ig-story/SKILL.md:43] |
| **Link** | Direct off-platform navigation [skills/ig-story/SKILL.md:44] | Dedicated destination URLs [skills/ig-story/SKILL.md:44] |
| **Countdown** | Deadline subscription [skills/ig-story/SKILL.md:45] | Launches, live streams, and closing dates [skills/ig-story/SKILL.md:45] |
| **Add Yours** | Expand reach outside follower base [skills/ig-story/SKILL.md:46] | Universal niche prompts [skills/ig-story/SKILL.md:46] |

### The DM Funnel Rules
Automated keyword DM replies are restricted to supported professional tools and approved partners, whereas bulk unsolicited messaging violates platform guidelines [skills/ig-story/SKILL.md:75-77]. The compliant conversion pipeline mandates that the user initiates interaction first via a story poll or question box, allowing the account to respond directly to incoming reactions [skills/ig-story/SKILL.md:71-78].

Sources: `skills/ig-story/SKILL.md:36-79`

---

# Page: ig-repurpose

# ig-repurpose

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-repurpose/SKILL.md](skills/ig-repurpose/SKILL.md)

</details>



## Purpose and Scope

The `ig-repurpose` skill transforms a single long-form asset—such as a YouTube video, podcast, livestream, newsletter, blog post, or client call transcript—into a balanced weekly schedule of standalone short-form assets (Reels, Carousels, and Stories) `[skills/ig-repurpose/SKILL.md:1-8]`. The core design principle is extraction over summarization, ensuring that each generated asset functions entirely on its own without referencing the source material `[skills/ig-repurpose/SKILL.md:13-28, 51-55]`.

Sources: `[skills/ig-repurpose/SKILL.md:1-88]()`

---

## Input Ingestion and Source Assessment

When invoked via prompts such as "repurpose this" or when a long text or URL is supplied, the skill first ingests the complete source material before performing any parsing `[skills/ig-repurpose/SKILL.md:4-20]`. 

If the source material is a video owned by the user, the skill requests the underlying media file (`[skills/ig-repurpose/SKILL.md:21-24]`). Utilizing actual video footage with authentic reactions and environmental audio outperforms re-recorded synthetic deliveries `[skills/ig-repurpose/SKILL.md:21-24]`.

```mermaid
graph TD
    A["UserPrompt"] --> B["InputAcquisition"]
    B --> C{"SourceType"}
    C -->|URL| D["TranscriptToolExtraction"]
    C -->|Paste/Text| E["DirectTextIngestion"]
    C -->|UserVideo| F["MediaFileIngestion"]
    D --> G["CompleteAssetIngestion"]
    E --> G
    F --> G
```
Sources: `[skills/ig-repurpose/SKILL.md:16-24]()`

---

## Extraction Taxonomy

Rather than generating a high-level summary, the skill scans the text for distinct atomic components `[skills/ig-repurpose/SKILL.md:25-28]`. These components are categorized into six distinct structural types `[skills/ig-repurpose/SKILL.md:30-38]`:

| Extraction Type | Description | Target Format |
|-----------------|-------------|---------------|
| **Claims** | Sentences capable of starting an argument `[skills/ig-repurpose/SKILL.md:32]` | Reel `[skills/ig-repurpose/SKILL.md:47]` |
| **Numbers** | Figures, costs, durations, and percentages `[skills/ig-repurpose/SKILL.md:33]` | Carousel / Reel |
| **Stories** | Narratives containing a person, a scene, and a cost `[skills/ig-repurpose/SKILL.md:34]` | Reel `[skills/ig-repurpose/SKILL.md:47]` |
| **Mechanisms** | Explanations of how a process actually works `[skills/ig-repurpose/SKILL.md:35]` | Carousel `[skills/ig-repurpose/SKILL.md:48]` |
| **Mistakes** | Admissions of operational errors or failures `[skills/ig-repurpose/SKILL.md:36]` | Reel `[skills/ig-repurpose/SKILL.md:47]` |
| **Lines** | Quotable, standalone sentences `[skills/ig-repurpose/SKILL.md:37]` | Story Frame `[skills/ig-repurpose/SKILL.md:49]` |

Before drafting, the skill tallies these components `[skills/ig-repurpose/SKILL.md:39-41]`. If an asset yields fewer than four total items, it is marked as thin, and the user is warned that generating four posts will result in low-density content `[skills/ig-repurpose/SKILL.md:39-41]`.

Sources: `[skills/ig-repurpose/SKILL.md:25-42]()`

---

## Format Mapping and Weekly Scheduling

Once extraction counts are established, items are mapped to specific delivery formats based on their native properties:
- **Claims, mistakes, and stories** require a voice and face, routing them to **Reels** `[skills/ig-repurpose/SKILL.md:47]`.
- **Mechanisms and numbered lists** require detailed inspection, routing them to **Carousels** `[skills/ig-repurpose/SKILL.md:48]`.
- **Quotable lines** are placed into **Story frames** rather than feed posts `[skills/ig-repurpose/SKILL.md:49]`.

To prevent content fatigue, hook formulas from `ig-reel/hooks.json` are varied across the week so that identical structural shapes are not repeated `[skills/ig-repurpose/SKILL.md:57-59]`. The weekly sequence is ordered intentionally: the strongest claim leads the week, stories land midweek, and technical mechanisms appear later when engaged viewers are actively tracking the topic `[skills/ig-repurpose/SKILL.md:65-68]`.

```mermaid
graph TD
    A["ExtractedElements"] --> B{"ElementType"}
    B -->|ClaimOrMistakeOrStory| C["ig-reel"]
    B -->|MechanismOrList| D["ig-carousel"]
    B -->|QuotableLine| E["ig-story"]
    C --> F["HookAssignment"]
    F --> G["WeeklySchedulePlacement"]
    D --> G
    E --> G
```
Sources: `[skills/ig-repurpose/SKILL.md:43-68]()`

---

## Output Generation and Skill Chaining

The skill outputs a structured week plan containing asset types, hook formulas, working titles, and timecode references for source video clips (`[skills/ig-repurpose/SKILL.md:71-84]`). 

To maintain quality and avoid batch-generation drift, the system drafts posts strictly one at a time upon user request (`[skills/ig-repurpose/SKILL.md:85-88]`). Each drafted script is routed downstream through `/ig-reel` and `/ig-human` to ensure proper formatting and decontamination `[skills/ig-repurpose/SKILL.md:86-88]`.

Sources: `[skills/ig-repurpose/SKILL.md:69-88]()`

---

# Page: Humanizer Subsystem

# Humanizer Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-human/SKILL.md](skills/ig-human/SKILL.md)

</details>



The Humanizer subsystem (`ig-human`) serves as the mandatory quality gate for the `instagram-agent-skill` codebase. Its primary purpose is to strip machine fingerprints—such as AI slop words, invisible watermark characters, and unnatural typographic choices—from generated text before any caption, script, comment, reply, or DM is presented to the user [skills/ig-human/SKILL.md:2-10](). 

The subsystem coordinates three primary file-based assets: a decontamination script `humanize.py`, a reference lexicon `slop.json`, and a scoring panel `detect.py` [skills/ig-human/SKILL.md:14-29](). 

For full technical details on each component, refer to the child pages:
- [humanize.py Decontamination Pipeline](#3.1)
- [The Slop Lexicon (slop.json)](#3.2)
- [detect.py: Five-Check Panel](#3.3)

---

## Subsystem Architecture and Execution Flow

The humanization process enforces a strict order of operations [skills/ig-human/SKILL.md:103-111](). Raw text passes through automated stripping and lexical replacement in `humanize.py`, followed by manual structural edits for flagged syntax, and finally evaluation via `detect.py`.

```mermaid
graph TD
    A["RawDraftText"] --> B["humanize.py"]
    B --> C["SlopLexiconSlopJson"]
    B --> D["CleanedTextOutput"]
    D --> E["ManualStructuralRewrite"]
    E --> F["detect.py"]
    F --> G["FiveCheckPanel"]
    G --> H{{"PassVerdict70Plus"}}
    
    subgraph "Natural Language Space"
        A
        D
        E
    end

    subgraph "Code Entity Space"
        B
        C
        F
        G
    end
```
*Sources: [skills/ig-human/SKILL.md:1-111]() *

---

## 3.1 humanize.py Decontamination Pipeline

The `humanize.py` utility acts as the automated decontamination engine. It executes deterministic string operations to clean mechanical artifacts that standard editors cannot see. This includes wiping invisible zero-width characters, normalizing typographic punctuation (such as converting em dashes to commas and curly quotes to straight quotes), and swapping stock AI phrases using reference entries from `slop.json` [skills/ig-human/SKILL.md:40-58]().

For deep technical documentation on URL shielding, invisible character stripping, typographic mapping, and restoration passes, see [humanize.py Decontamination Pipeline](#3.1).

*Sources: [skills/ig-human/SKILL.md:39-58]() *

---

## 3.2 The Slop Lexicon (slop.json)

Lexical replacement rules are centralized in `slop.json`. The lexicon codifies 154 stock words and phrases, 18 invisible character classes, 11 typographic substitutions, and 16 structural tells [skills/ig-human/SKILL.md:23-28](). It includes an Instagram-specific vocabulary block targeting platform clichés like "stop scrolling" and "tag someone who needs this" [skills/ig-human/SKILL.md:25-28]().

For detailed breakdowns of phrase families, invisible code points, and structural regexes, see [The Slop Lexicon (slop.json)](#3.2).

*Sources: [skills/ig-human/SKILL.md:23-28]() *

---

## 3.3 detect.py: Five-Check Panel

To verify output quality, `detect.py` runs a five-check heuristic evaluation panel measuring **BURSTINESS**, **SPECIFICITY**, **SLOP DENSITY**, **FINGERPRINT**, and **VOICE** [skills/ig-human/SKILL.md:77-88](). The verdict engine weights the overall mean at 60% and the weakest single check at 40%, requiring a score of 70+ overall with no individual check falling below 55 to achieve a PASS verdict [skills/ig-human/SKILL.md:89-91]().

```mermaid
graph TD
    A["CleanedTextInput"] --> B["detect.py"]
    B --> C["BurstinessCheck"]
    B --> D["SpecificityCheck"]
    B --> E["SlopDensityCheck"]
    B --> F["FingerprintCheck"]
    B --> G["VoiceCheck"]
    C --> H["ScoreAggregation"]
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I{{"FinalVerdictMean60Weakest40"}}

    subgraph "Heuristic Scoring Panel"
        C
        D
        E
        F
        G
    end

    subgraph "Code Entity Space"
        B
        H
        I
    end
```
*Sources: [skills/ig-human/SKILL.md:77-92]() *

For comprehensive documentation on individual check implementations and score calculation formulas, see [detect.py: Five-Check Panel](#3.3).

---

# Page: humanize.py Decontamination Pipeline

# humanize.py Decontamination Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-human/humanize.py](skills/ig-human/humanize.py)

</details>



The `humanize.py` module serves as the core decontamination pipeline for the `ig-human` skill (`skills/ig-human/humanize.py:3-27`). Its primary function is to strip artificial intelligence fingerprints, machine-generated lexical patterns, invisible code points, and mechanical typographic markers from draft content before publication, ensuring outputs match authentic human writing styles without relying on external posting APIs.

---

## Pipeline Architecture and Data Flow

The decontamination engine executes sequential transformation passes over incoming text, protected by a preliminary URL-shielding mechanism and followed by structural scanning `[skills/ig-human/humanize.py:5-19]`. 

```mermaid
graph TD
    A["RawInputText"] --> B["protect_urls"]
    B --> C["pass_invisible"]
    C --> D["pass_typographic"]
    D --> E["pass_lexical"]
    E --> F["scan_structures"]
    F --> G["restore_urls"]
    G --> H["CleanOutputText"]

    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:none
    B -.-> B1["skills/ig-human/humanize.py:protect_urls"]
    C -.-> C1["skills/ig-human/humanize.py:pass_invisible"]
    D -.-> D1["skills/ig-human/humanize.py:pass_typographic"]
    E -.-> E1["skills/ig-human/humanize.py:pass_lexical"]
    F -.-> F1["skills/ig-human/humanize.py:scan_structures"]
    G -.-> G1["skills/ig-human/humanize.py:restore_urls"]
```

Sources: `[skills/ig-human/humanize.py:5-19]`, `[skills/ig-human/humanize.py:56-70]`, `[skills/ig-human/humanize.py:73-93]`, `[skills/ig-human/humanize.py:96-116]`, `[skills/ig-human/humanize.py:129-164]`, `[skills/ig-human/humanize.py:167-176]()`

---

## URL Shielding and Restoration

To prevent automated text replacement passes from mutating URLs, email addresses, or domains inside drafts, `humanize.py` extracts and shields them prior to execution `[skills/ig-human/humanize.py:39-70]`.

* **`URL_RE`**: A regular expression matching HTTP/HTTPS URLs, `www.` prefixes, and standard email formats `[skills/ig-human/humanize.py:39]`.
* **`protect_urls(text)`**: Scans the input text, captures matches, and swaps them with null-byte wrapped index placeholders (`\x00URL{i}\x00`) `[skills/ig-human/humanize.py:56-64]`.
* **`restore_urls(text, found)`**: Iterates through the stored list of protected strings and restores the placeholders back to their original URLs following all transformation passes `[skills/ig-human/humanize.py:67-70]`.

Sources: `[skills/ig-human/humanize.py:39-70]()`

---

## Decontamination Passes

### 1. Invisible Character Pass (`pass_invisible`)

Machine-generated text frequently incorporates non-standard Unicode characters (such as zero-width joiners, soft hyphens, Byte Order Marks, and narrow spaces) that survive copy-paste cycles `[skills/ig-human/humanize.py:7-11]`.

* **`_cp(spec)`**: Parses Unicode codepoint specifications from `slop.json` (such as single points like `'U+200B'` or ranges like `'U+E0000-U+E007F'`) into integer values or tuples `[skills/ig-human/humanize.py:48-53]`.
* **`pass_invisible(text, lex)`**: Evaluates entries under `lex["invisible"]`, stripping or space-normalizing matches according to the defined action (`delete` or space replacement) `[skills/ig-human/humanize.py:73-86]`. Additionally, it detects and deletes any stray Unicode characters falling under category `Cf` (Format) `[skills/ig-human/humanize.py:87-93]`.

Sources: `[skills/ig-human/humanize.py:48-93]()`

### 2. Typographic Normalization Pass (`pass_typographic`)

AI models consistently output specialized typographic glyphs that contrast with standard keyboard inputs `[skills/ig-human/humanize.py:12-13]`.

* **`pass_typographic(text, lex)`**: Replaces characters defined in `lex["typographic"]` `[skills/ig-human/humanize.py:96-98]`. Em dashes (`—`) are converted to commas with spaces, en dashes (`–`) are normalized to hyphens or commas depending on surrounding context, and curly quotes/ellipses are flattened `[skills/ig-human/humanize.py:104-112]`. Post-processing regexes ensure that incorrectly doubled punctuation or space-comma anomalies are cleaned up `[skills/ig-human/humanize.py:113-116]`.

Sources: `[skills/ig-human/humanize.py:96-116]()`

### 3. Lexical Replacement Pass (`pass_lexical`)

The lexical pass identifies and replaces AI "slop" phrases and words using a loaded lexicon (`slop.json`) `[skills/ig-human/humanize.py:14-15, 36-37]`.

```mermaid
graph TD
    A["LoadPhrasesAndWords"] --> B["SortByLengthDescending"]
    B --> C["CompileCaseInsensitiveRegex"]
    C --> D["SubstituteMatchesWith_match_case"]
    D --> E["PostProcessingAndOrphanCleanup"]
    E --> F["LexicalCleanText"]

    sub6["Code Entity Space"]
    style sub6 fill:none,stroke:none
    A -.-> A1["skills/ig-human/humanize.py:load_lexicon"]
    B -.-> B1["skills/ig-human/humanize.py:pass_lexical"]
    C -.-> C1["skills/ig-human/humanize.py:pass_lexical"]
    D -.-> D1["skills/ig-human/humanize.py:_match_case"]
    E -.-> E1["skills/ig-human/humanize.py:pass_lexical"]
```

* **`_match_case(src, repl)`**: Preserves source capitalization rules (ALL-CAPS, Title Case, or lowercase) when substituting replacement strings `[skills/ig-human/humanize.py:119-126]`.
* **`pass_lexical(text, lex)`**: Sorts lexical entries by length in descending order to ensure multi-word phrases take precedence over individual words `[skills/ig-human/humanize.py:129-133]`. It applies regex word boundaries (`\b`) for matching and executes cleanup sequences to remove orphaned punctuation, double spaces, and incorrect clause splices resulting from deletions `[skills/ig-human/humanize.py:134-164]`.

Sources: `[skills/ig-human/humanize.py:119-164]()`

---

## Structural Scanning (`scan_structures`)

Unlike invisible characters, typography, or lexical terms, structural tells (such as rule-of-three listings, "not just X, it's Y" formulations, and hashtag walls) are **reported rather than auto-rewritten** `[skills/ig-human/humanize.py:17-19]`.

* **`scan_structures(text, lex)`**: Iterates over `lex["structures"]`, compiling regular expressions with `re.MULTILINE` to tally structural patterns and log recommended fixes for model-level editorial review `[skills/ig-human/humanize.py:167-176]`.

Sources: `[skills/ig-human/humanize.py:167-176]()`

---

## Summary of Pipeline Functions

| Function Name | Target Pass / Utility | Code Location | Primary Role |
| :--- | :--- | :--- | :--- |
| `load_lexicon` | Initialization | `[skills/ig-human/humanize.py:43-45]()` | Loads configuration rules from `slop.json`. |
| `protect_urls` | Shielding | `[skills/ig-human/humanize.py:56-64]()` | Stashes URLs to prevent mutation during regex passes. |
| `pass_invisible` | Pass 1 | `[skills/ig-human/humanize.py:73-93]()` | Strips or normalizes non-printing Unicode points. |
| `pass_typographic` | Pass 2 | `[skills/ig-human/humanize.py:96-116]()` | Converts smart punctuation and dashes to standard ASCII. |
| `pass_lexical` | Pass 3 | `[skills/ig-human/humanize.py:129-164]()` | Replaces AI slop vocabulary while preserving case rules. |
| `scan_structures` | Reporting | `[skills/ig-human/humanize.py:167-176]()` | Flags structural patterns for manual model rewrite. |

Sources: `[skills/ig-human/humanize.py:43-176]()`

---

# Page: The Slop Lexicon (slop.json)

# The Slop Lexicon (slop.json)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-human/slop.json](skills/ig-human/slop.json)

</details>



## Purpose and Scope
The `slop.json` file located in `skills/ig-human/slop.json` serves as the centralized lexicon and rule configuration for the Humanizer subsystem [skills/ig-human/slop.json:1-3](). It provides the foundational dictionary used by both `humanize.py` (for decontamination and lexical replacement) and `detect.py` (for slop density and fingerprint scoring). The lexicon codifies invisible Unicode artifacts, typographic anomalies, and overused AI vocabulary ("slop") categorized into semantic word families.

---

## 1. Lexicon Schema and Top-Level Structure

The lexicon is formatted as a single JSON object containing metadata (`version` and `note`) alongside three primary mapping arrays: `invisible`, `typographic`, and `words` [skills/ig-human/slop.json:1-153]().

```json
{
  "version": "1.0",
  "note": "Lexicon used by humanize.py and detect.py...",
  "invisible": [ ... ],
  "typographic": [ ... ],
  "words": [ ... ]
}
```

- **`version`**: Specifies the lexicon version (currently `"1.0"`) [skills/ig-human/slop.json:1-2]().
- **`note`**: Documents usage constraints, noting that the final blocks include Instagram-specific caption and voiceover slop [skills/ig-human/slop.json:1-3]().
- **`invisible`**: Defines Unicode code points that must be purged or normalized [skills/ig-human/slop.json:4-95]().
- **`typographic`**: Defines smart quotes, dashes, and special symbols mapped to standard ASCII equivalents [skills/ig-human/slop.json:96-152]().
- **`words`**: Lists target AI-isms paired with plain-English replacements and grammatical family tags [skills/ig-human/slop.json:153-310]().

Sources: `[skills/ig-human/slop.json:1-153]()`

---

## 2. Invisible Code Points and Sanitization (`invisible`)

The `invisible` array targets hidden Unicode characters frequently injected by Large Language Models or rich-text editors. Each entry specifies a code point (`cp`), a descriptive human-readable `name`, and an `action` defining how the sanitation engine handles it (`delete` or `space`) [skills/ig-human/slop.json:4-95]().

### Action Types
1. **`delete`**: Completely strips the character from the text stream. Covers zero-width spaces, joiners, soft hyphens, directional marks, and invisible tag characters (e.g., Unicode range `U+E0000-U+E007F` used for invisible ASCII smuggling) [skills/ig-human/slop.json:4-60]().
2. **`space`**: Replaces spacing anomalies with a standard whitespace character to prevent word-joining rendering errors. Covers non-breaking spaces, narrow no-break spaces, thin spaces, figure spaces, em spaces, and en spaces [skills/ig-human/slop.json:61-94]().

```mermaid
graph TD
    RawInput["RawInputText"] --> ScanInvisible["ScanInvisibleCodePoints"]
    ScanInvisible --> CheckAction{"Action Type?"}
    CheckAction -->|delete| StripChar["StripCharacter"]
    CheckAction -->|space| NormSpace["NormalizeToStandardSpace"]
    StripChar --> CleanStream["SanitizedTokenStream"]
    NormSpace --> CleanStream

    sub: "Code Entity Space"
    ScanInvisible:::code
    StripChar:::code
    NormSpace:::code
    
    classDef code fill:none,stroke:none;
```

Sources: `[skills/ig-human/slop.json:4-95]()`

---

## 3. Typographic Normalization (`typographic`)

The `typographic` array maps styled or "smart" punctuation marks to standard ASCII representations [skills/ig-human/slop.json:96-152](). This prevents platform-specific rendering issues and strips polished formatting traits common in synthetic text generation.

Key mappings include:
- **Dashes**: Em dashes (`—`) are converted to commas (`", "`), and en dashes (`–`) are converted to standard hyphens (`"-"`) [skills/ig-human/slop.json:98-106]().
- **Quotes**: Left/right single quotes (`‘`, `’`) and double quotes (`“`, `”`) are normalized to straight single (`'`) and double (`"`) quotes [skills/ig-human/slop.json:108-126]().
- **Symbols**: Horizontal ellipses (`…`) become standard periods (`"..."`), middle dots (`·`) and bullets (`•`) become hyphens (`"-"`), and rightwards arrows (`→`) become text-based pointers (`"->"`) [skills/ig-human/slop.json:128-151]().

```mermaid
graph TD
    InputText["RawTypographyInput"] --> TypoMap["slop.json:typographic"]
    TypoMap --> MatchChars["MatchFromField"]
    MatchChars --> ReplaceChars["SubstituteToField"]
    ReplaceChars --> NormalOutput["NormalizedTextOutput"]

    sub: "Code Entity Space"
    TypoMap:::code
    MatchChars:::code
    ReplaceChars:::code

    classDef code fill:none,stroke:none;
```

Sources: `[skills/ig-human/slop.json:96-152]()`

---

## 4. Word and Phrase Families (`words`)

The `words` array defines lexical substitutions. Each object specifies a phrase to `find`, its plain-English `replace` equivalent, and a grammatical `family` (e.g., `verbs`, `adjectives`, `nouns`) [skills/ig-human/slop.json:153-310](). 

### Lexical Transformation Patterns
- **Verb Escalations**: Overly formal or synthetic verbs are mapped down to direct, active alternatives. For example, `"delve into"` $\rightarrow$ `"look at"`, `"leverage"` $\rightarrow$ `"use"`, and `"empower"` $\rightarrow$ `"let"` [skills/ig-human/slop.json:155-274]().
- **Adjective Inflation**: Inflated descriptors are scaled back to grounded modifiers. For example, `"transformative"` $\rightarrow$ `"big"`, `"robust"` $\rightarrow$ `"solid"`, and `"seamless"` $\rightarrow$ `"clean"` [skills/ig-human/slop.json:280-297]().

Sources: `[skills/ig-human/slop.json:153-310]()`

---

## 5. System Integration and Data Flow

The lexicon acts as the core reference dataset connecting raw natural language inputs to programmatic quality gates inside `humanize.py` and `detect.py`.

```mermaid
graph TD
    NatLang["NaturalLanguageInput"] --> LoadLexicon["loadSlopLexicon:slop.json"]
    LoadLexicon --> HumanizeEngine["humanize.py:runDecontamination"]
    LoadLexicon --> DetectEngine["detect.py:computeSlopDensity"]
    
    HumanizeEngine --> StripInv["InvisibleSanitizer"]
    HumanizeEngine --> NormTypo["TypographicNormalizer"]
    HumanizeEngine --> ReplaceWords["LexicalSubstitutor"]
    
    StripInv --> FinalOutput["CleanedContent"]
    NormTypo --> FinalOutput
    ReplaceWords --> FinalOutput

    sub: "Code Entity Space"
    LoadLexicon:::code
    HumanizeEngine:::code
    DetectEngine:::code
    StripInv:::code
    NormTypo:::code
    ReplaceWords:::code

    classDef code fill:none,stroke:none;
```

Sources: `[skills/ig-human/slop.json:1-3](), [skills/ig-human/slop.json:4-95](), [skills/ig-human/slop.json:96-152](), [skills/ig-human/slop.json:153-310]()`

---

# Page: detect.py: Five-Check Panel

# detect.py: Five-Check Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-human/detect.py](skills/ig-human/detect.py)
- [templates/voice.md](templates/voice.md)

</details>



## Purpose and Scope

`detect.py` is a local heuristic evaluation panel designed to score how machine-written an Instagram text draft appears. Operating entirely offline without external API calls (such as GPTZero, Originality, or Copyleaks), it models the structural and lexical markers commonly flagged by public AI detectors. Every heuristic computes a score from `0.0` to `100.0` (where higher indicates more human-like writing) based strictly on text input parsed via regular expressions and standard library statistics [skills/ig-human/detect.py:1-22]().

Sources: `skills/ig-human/detect.py:1-22]()`

---

## Core Architecture and Data Flow

The script ingests raw text from file arguments or standard input (`sys.stdin`) [skills/ig-human/detect.py:17-21](). The primary orchestration entry point is `run(text, lex)`, which delegates text processing to five independent check functions and aggregates their outputs alongside loaded vocabulary and structural rules from `slop.json` [skills/ig-human/detect.py:32-34](), [skills/ig-human/detect.py:157-170]().

```mermaid
graph TD
    A["RawInputText"] --> B["run(text, lex)"]
    B --> C1["check_burstiness(text)"]
    B --> C2["check_specificity(text)"]
    B --> C3["check_slop(text, lex)"]
    B --> C4["check_fingerprint(text)"]
    B --> C5["check_voice(text, lex)"]
    C1 --> D["Aggregate Scores"]
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
    D --> E["calculate overall & min(scores)"]
    E --> F["render(results, overall, verdict)"]
    
    subD[ "Lexical & Structural Rules" ]
    subD --> C3
    subD --> C5
    style subD fill:none,stroke:#333,stroke-dasharray: 5 5
```
*Figure 1: Data flow and execution topology mapping natural language text ingestion through individual check routines to final panel rendering.*

Sources: `skills/ig-human/detect.py:17-34](), [skills/ig-human/detect.py:157-186]()`

---

## The Five Heuristics Deep-Dive

Each heuristic evaluates a distinct machine-writing vector and normalizes its measurement using the `scale(value, human, machine)` utility function, which maps raw metrics onto a `0.0` to `100.0` score range [skills/ig-human/detect.py:47-52]().

```mermaid
graph LR
    subD ["Code Entity Space"]
    D1["check_burstiness"] --> S1["Sentence CV"]
    D2["check_specificity"] --> S2["Concrete Density"]
    D3["check_slop"] --> S3["Stock Lexicon Hit Rate"]
    D4["check_fingerprint"] --> S4["Unicode Cf & Typographic Marks"]
    D5["check_voice"] --> S5["Contraction/Pronoun/Tell Density"]
    
    S1 --> SC["scale(value, human, machine)"]
    S2 --> SC
    S3 --> SC
    S4 --> SC
    S5 --> SC
```
*Figure 2: Mapping check functions to their underlying statistical metrics and normalization pipelines.*

### 1. Burstiness (`check_burstiness`)
Human writers naturally vary sentence lengths dramatically, whereas language models produce uniform rhythms [skills/ig-human/detect.py:62-63](). 
* **Implementation**: The function splits text into sentences using `SENT_RE`, filters out sentences shorter than three words, and calculates the coefficient of variation (`cv`) via population standard deviation (`statistics.pstdev`) divided by the mean [skills/ig-human/detect.py:35](), [skills/ig-human/detect.py:54-70]().
* **Scaling**: Scaled against a human target CV of `0.70` (100 points) and a machine target CV of `0.22` (0 points) [skills/ig-human/detect.py:69]().

### 2. Specificity (`check_specificity`)
AI text frequently relies on abstract concepts, while human writing incorporates concrete anchors [skills/ig-human/detect.py:73-74]().
* **Implementation**: Counts numeric tokens (`NUMBERS`) and unique proper nouns (`PROPER`) relative to total word count (`words(text)`) [skills/ig-human/detect.py:39-40](), [skills/ig-human/detect.py:75-80]().
* **Scaling**: Scaled against a human target density of `6.0` markers per 100 words and a machine target of `0.5` [skills/ig-human/detect.py:81]().

### 3. Slop Density (`check_slop`)
Evaluates stock vocabulary frequency against loaded lexicon definitions [skills/ig-human/detect.py:85-86]().
* **Implementation**: Iterates over all entries in `lex["words"]` and `lex["phrases"]`, compiling case-insensitive word-boundary regex patterns to find matches in the text [skills/ig-human/detect.py:91-97]().
* **Scaling**: Density of stock terms per 100 words is scaled assuming a human target of `0.0` terms and a machine target of `4.0` terms per 100 words [skills/ig-human/detect.py:98-99]().

### 4. Fingerprint (`check_fingerprint`)
Detects typographic and formatting artifacts rarely produced naturally on mobile keyboards [skills/ig-human/detect.py:106-107]().
* **Implementation**: Scans for Unicode formatting characters (`unicodedata.category(c) == "Cf"`), em dashes (`—`), curly quotes (`‘’“”`), ellipses (`…`), and non-breaking/hard spaces (`   `) [skills/ig-human/detect.py:108-112](). Weights invisible characters heavily (`x4`), em dashes (`x2`), and sums per 1,000 characters [skills/ig-human/detect.py:113-114]().
* **Scaling**: Scaled against a human target of `0.0` per 1k characters and a machine target of `12.0` [skills/ig-human/detect.py:115]().

### 5. Voice (`check_voice`)
Measures conversational markers, pronoun usage, and structural tells [skills/ig-human/detect.py:121-122]().
* **Implementation**: Evaluates contraction frequency (`CONTRACTIONS`), personal pronoun density (`PRONOUNS`), and matches structural regex patterns defined under `lex["structures"]` [skills/ig-human/detect.py:37-38](), [skills/ig-human/detect.py:127-138](). Also assesses bullet point uniformity [skills/ig-human/detect.py:139-140]().
* **Scoring**: Computes a weighted aggregate combining contractions (35%), personal pronouns (35%), and inverse structural tell penalty (30%), subtracting points for uniform bullet formatting [skills/ig-human/detect.py:141-146]().

Sources: `skills/ig-human/detect.py:35-151]()`

---

## Scoring, Weighting and Verdict Generation

The `run()` function collects individual check results into a dictionary and computes an overall score using a penalty-weighted formula [skills/ig-human/detect.py:157-166](). Because AI detectors can trigger on a single isolated signal, the weakest score is factored directly into the aggregate evaluation [skills/ig-human/detect.py:165]().

| Component | Code Reference | Mathematical Rule / Threshold |
| :--- | :--- | :--- |
| **Overall Score** | `skills/ig-human/detect.py:166` | `overall = statistics.mean(scores) * 0.6 + min(scores) * 0.4` |
| **PASS Verdict** | `skills/ig-human/detect.py:167` | `overall >= 70 and min(scores) >= 55` |
| **REVIEW Verdict** | `skills/ig-human/detect.py:168` | `overall >= 50` (otherwise `FLAGGED`) |

Sources: `skills/ig-human/detect.py:157-170]()`

---

## CLI Rendering and Output Formatting

The rendering subsystem prints a structured ASCII table to `sys.stdout` via `render()` using proportional visual bars generated by `bar(score, width=24)` [skills/ig-human/detect.py:172-186](). Each check prints its name, visual meter, numerical score, and detail strings containing match summaries [skills/ig-human/detect.py:181-184]().

Sources: `skills/ig-human/detect.py:172-186]()`

---

# Page: Research, Analytics and Planning

# Research, Analytics and Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-audit/SKILL.md](skills/ig-audit/SKILL.md)
- [skills/ig-viral/SKILL.md](skills/ig-viral/SKILL.md)

</details>



## Purpose and Scope

The Research, Analytics, and Planning subsystem provides the measurement-side infrastructure for the `instagram-agent-skill` pack. Rather than relying on vanity metrics or platform defaults, these skills evaluate content performance through normalized statistical measures—primarily the **outlier multiple** (views divided by an account's recent median) [skills/ig-viral/SKILL.md:30-34](). 

This parent page outlines the high-level architecture connecting competitive research (`ig-viral`), post-mortem analytics (`ig-audit`), profile scoring (`ig-profile`), and forward-looking scheduling (`ig-plan`). For comprehensive technical details, consult the respective child pages:
- For swipe files and outlier ranking, see [ig-viral and swipe.py](#4.1).
- For post-mortem metrics and hook-vs-profile diagnosis, see [ig-audit: Post-Mortem Metrics](#4.2).
- For the profile rubric and scoring workflow, see [ig-profile and rubric.json](#4.3).
- For weekly scheduling and target generation, see [ig-plan: Weekly Scheduling](#4.4).

Sources: `skills/ig-viral/SKILL.md:1-34](), `skills/ig-audit/SKILL.md:1-47]()

---

## Architecture: Natural Language Space to Code Entity Space

The measurement skills bridge natural language queries (e.g., "what's working right now") with local Python utilities (`swipe.py`, `hookscore.py`) and structured markdown outputs (`swipe.md`). 

```mermaid
graph TD
    UserQuery["User Prompt: 'Find viral videos' / 'Audit my content'"] --> SkillRouting["Skill Invocation: /ig-viral or /ig-audit"]
    SkillRouting --> ScriptExecution["Python Engine: swipe.py / hookscore.py"]
    ScriptExecution --> DataStore["Artifacts: captured.tsv & swipe.md"]
    DataStore --> Downstream["Downstream Action: /ig-reel & /ig-plan"]

    sub-class1["Natural Language Space"]
    sub-class2["Code Entity Space"]
```
*Figure 1: Translation of natural language analytical requests into local execution scripts and structured outputs.*

Sources: `skills/ig-viral/SKILL.md:1-23](), `skills/ig-audit/SKILL.md:1-105]()

---

## 4.1 ig-viral and swipe.py

The `ig-viral` skill handles competitive research by capturing top-performing reels within a niche, normalizing their view counts against account medians, and generating structured swipe files [skills/ig-viral/SKILL.md:13-34](). 

The core computation relies on `swipe.py`, which parses captured TSV data (`captured.tsv`), computes outlier multiples, matches hook formulas using defined patterns, and writes clean markdown summaries to `~/.claude/instagram/swipe.md` [skills/ig-viral/SKILL.md:20-22](), [skills/ig-viral/SKILL.md:107-120](). For detailed workflows, schema definitions, and alternative data ingestion via `yt_dlp`, see [ig-viral and swipe.py](#4.1).

Sources: `skills/ig-viral/SKILL.md:1-174]()

---

## 4.2 ig-audit: Post-Mortem Metrics

The `ig-audit` skill examines an account's recent posting history to determine what content succeeded, why it worked, and what patterns to abandon [skills/ig-audit/SKILL.md:4-15](). It shifts focus from raw view counts to normalized metrics such as outlier multiples, non-follower reach shares, 3-second hold percentages, sends per reach, and follows per reach [skills/ig-audit/SKILL.md:32-44]().

```mermaid
graph LR
    InputData["User Insights / Retention Graph"] --> MetricNorm["Normalize Metrics: Outlier Multiple & Hold@3s"]
    MetricNorm --> Diagnosis{"Diagnose Bottleneck"}
    Diagnosis -->|Low Views / Low Hold| HookProb["Hook Problem: Fix /ig-reel"]
    Diagnosis -->|High Reach / Low Follows| ProfileProb["Profile Problem: Fix /ig-profile"]

    sub-process["ig-audit Diagnostic Pipeline"]
```
*Figure 2: Analytical decision tree separating hook failures from profile conversion roadblocks.*

A critical architectural distinction in `ig-audit` separates hook problems from profile problems: a reel generating views with zero follows indicates a profile breakdown rather than a flawed hook [skills/ig-audit/SKILL.md:67-73](). For a complete breakdown of post-mortem metrics and diagnostic outputs, see [ig-audit: Post-Mortem Metrics](#4.2).

Sources: `skills/ig-audit/SKILL.md:1-105]()

---

## 4.3 ig-profile and rubric.json

When an audit reveals that content successfully attracts non-followers but fails to convert them into profile visits or follows, the system routes the user to `ig-profile` [skills/ig-audit/SKILL.md:67-73](). 

This skill evaluates account architecture using a 12-part rubric defined in `rubric.json`, assessing elements such as the bio value proposition, profile grid crop alignment, and highlight structure. For details on scoring criteria and optimization workflows, see [ig-profile and rubric.json](#4.3).

Sources: `skills/ig-audit/SKILL.md:67-73]()

---

## 4.4 ig-plan: Weekly Scheduling

Insights gathered from `ig-audit` and `ig-viral` feed directly into `ig-plan` [skills/ig-audit/SKILL.md:102-104]() to construct forward-looking weekly posting schedules and engagement quotas. 

By grounding future content in empirical evidence rather than arbitrary defaults, `ig-plan` ensures that the creation subsystem (`ig-reel`, `ig-carousel`, etc.) focuses on verified hook formulas and high-performing content themes. For specifics on schedule generation algorithms and output formats, see [ig-plan: Weekly Scheduling](#4.4).

Sources: `skills/ig-audit/SKILL.md:102-104]()

---

# Page: ig-viral and swipe.py

# ig-viral and swipe.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-viral/SKILL.md](skills/ig-viral/SKILL.md)
- [skills/ig-viral/swipe.py](skills/ig-viral/swipe.py)

</details>



## Purpose and Scope

The `ig-viral` skill and its associated utility script `swipe.py` form the research and measurement subsystem of the `instagram-agent-skill` pack [skills/ig-viral/SKILL.md:1-16](), [skills/ig-viral/swipe.py:1-10](). Unlike generation skills that draft content, `ig-viral` ingests captured performance data from Instagram or YouTube Shorts, filters out noise, normalizes metrics against account baselines, classifies hooks against known formulas, and compiles a structured swipe file (`swipe.md`) used to drive subsequent content creation [skills/ig-viral/SKILL.md:15-22](), [skills/ig-viral/swipe.py:1-11]().

Sources: [skills/ig-viral/SKILL.md:1-22](), [skills/ig-viral/swipe.py:1-11]()

---

## The Outlier Multiple Core Concept

Raw view counts are rejected as a valid metric for research because a large account's baseline distribution differs vastly from a small account's distribution [skills/ig-viral/SKILL.md:24-34](), [skills/ig-viral/swipe.py:6-11](). Instead, `swipe.py` evaluates performance via the **outlier multiple**:

$$\text{Outlier Multiple} = \frac{\text{Views}}{\text{Account Median (or Follower Count Baseline)}}$$

- **$\ge 3.0\times$**: Significant signal; indicates a hook or format that dramatically outperformed the account's typical engagement [skills/ig-viral/SKILL.md:31-33]().
- **$< 1.5\times$**: Account noise; reflects normal daily variance regardless of absolute view numbers [skills/ig-viral/SKILL.md:31-33]().

Sources: [skills/ig-viral/SKILL.md:24-34](), [skills/ig-viral/swipe.py:6-11]()

---

## Account Curation Strategy and Input Data

Data collection is conducted manually at human speed (or via verified public tooling like `yt-dlp`) to comply with platform terms of service [skills/ig-viral/SKILL.md:51-69](). Accounts are selected across three distinct tiers:

1. **Direct (4 accounts)**: Same niche, same offer, slightly ahead [skills/ig-viral/SKILL.md:40-42]().
2. **Adjacent (4 accounts)**: Different niche, same audience (used for early format arbitrage) [skills/ig-viral/SKILL.md:43-44]().
3. **Outsized (2–4 accounts)**: Much larger accounts, used strictly for format analysis rather than tone or cadence [skills/ig-viral/SKILL.md:45-47]().

Captured records are compiled into a tab-separated values (`captured.tsv`) file containing columns for account handle, follower count, median views, current views, and the verbatim hook line [skills/ig-viral/SKILL.md:107-112](), [skills/ig-viral/swipe.py:12-21]().

Sources: [skills/ig-viral/SKILL.md:38-112](), [skills/ig-viral/swipe.py:12-21]()

---

## Technical Architecture of `swipe.py`

The `swipe.py` script parses TSV records, computes baselines, classifies hook structures against `../ig-reel/hooks.json`, optionally scores hooks via `hookscore.py`, and serializes the aggregated output to standard output or markdown files [skills/ig-viral/swipe.py:28-206]().

```mermaid
graph TD
    A["captured.tsv"] --> B["read_rows(path)"]
    B --> C["load_formulas(path)"]
    C --> D["classify(hook, formulas)"]
    D --> E["analyse(rows, formulas)"]
    E --> F{"score_hook available?"}
    F -->|Yes| G["score_hook(r[hook])"]
    F -->|No| H["Skip Hook Score"]
    G --> I["render(a, out) / to_markdown(a)"]
    H --> I
    I --> J["swipe.md"]

    sub-graph Sources
        style A fill:none,stroke:none
        style J fill:none,stroke:none
    end
```
*Figure 1: Data flow and function execution pipeline in `swipe.py`.*

Sources: [skills/ig-viral/swipe.py:28-206]()

### Core Functions

- `load_formulas(path)`: Loads hook regex definitions and classification ordering from `../ig-reel/hooks.json` [skills/ig-viral/swipe.py:46-55]().
- `classify(hook, formulas)`: Iterates through compiled regex patterns to assign a hook ID and name, defaulting to `unclassified` if no pattern matches [skills/ig-viral/swipe.py:57-64]().
- `read_rows(path)`: Parses TSV input, cleans numeric fields (stripping non-digit characters from views, followers, and medians), and validates required columns [skills/ig-viral/swipe.py:66-91]().
- `analyse(rows, formulas)`: Computes baselines, outlier multiples, word counts, and hook scores. Splits ranked rows into top and bottom thirds to compute comparative medians and formula frequency distributions [skills/ig-viral/swipe.py:94-130]().

Sources: [skills/ig-viral/swipe.py:46-130]()

---

## Hook Scoring and Optional Dependencies

`swipe.py` attempts to import `run as score_hook` from the adjacent `../ig-reel/hookscore.py` module [skills/ig-viral/swipe.py:39-44](). If available, each hook string is evaluated during the `analyse()` phase to attach an overall score and verdict [skills/ig-viral/swipe.py:102-106](). If the module is missing (e.g., if `ig-viral` is deployed independently), hook scoring attributes safely default to `None` [skills/ig-viral/swipe.py:42-44](), [skills/ig-viral/swipe.py:105-106]().

Sources: [skills/ig-viral/swipe.py:39-44](), [skills/ig-viral/swipe.py:102-106]()

---

## Output Generation and Reporting

The script supports two rendering targets via `render()` (CLI text format) and `to_markdown()` (file output for `~/.claude/instagram/swipe.md`) [skills/ig-viral/swipe.py:22-26](), [skills/ig-viral/swipe.py:132-206]().

```mermaid
graph TD
    sub-graph NaturalLanguageSpace
        NL1["User Browsing / Saved Collection"]
        NL2["User Prompt: Find Viral Videos"]
    end

    sub-graph CodeEntitySpace
        CE1["read_rows() in swipe.py"]
        CE2["classify() via hooks.json"]
        CE3["analyse() outlier & median calculations"]
        CE4["render() / to_markdown() -> swipe.md"]
    end

    NL1 -->|captured.tsv| CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
    NL2 --> CE1

    style NL1 fill:none,stroke:none
    style NL2 fill:none,stroke:none
    style CE1 fill:none,stroke:none
    style CE2 fill:none,stroke:none
    style CE3 fill:none,stroke:none
    style CE4 fill:none,stroke:none
```
*Figure 2: Bridging natural language research prompts and TSV collection data into structured code entities.*

Sources: [skills/ig-viral/SKILL.md:38-116](), [skills/ig-viral/swipe.py:66-206]()

---

# Page: ig-audit: Post-Mortem Metrics

# ig-audit: Post-Mortem Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-audit/SKILL.md](skills/ig-audit/SKILL.md)

</details>



## Purpose and Scope

The `ig-audit` skill performs post-mortem analyses on past Instagram posts to determine what content succeeded, why it succeeded, and what content to deprecate [skills/ig-audit/SKILL.md:3-8]. Rather than relying on raw view counts—which are biased by an account's existing follower count—`ig-audit` normalizes performance metrics using the account's own historical median and interaction ratios [skills/ig-audit/SKILL.md:13-16, 30-34]. 

Sources: [skills/ig-audit/SKILL.md:1-16]()

---

## Core Normalized Metrics

Raw views are discarded in favor of normalized metrics that evaluate content resonance independently of audience size [skills/ig-audit/SKILL.md:30-34]. The skill calculates and evaluates six core metrics:

1. **Outlier Multiple**: `views / account's own median views`. Measures whether a post is a true hit relative to baseline performance [skills/ig-audit/SKILL.md:38].
2. **Non-Follower Reach**: Percentage of total reach originating from non-followers. Measures content virality and algorithmic distribution [skills/ig-audit/SKILL.md:39].
3. **Hold at 3s**: `viewers still present at 3 seconds / viewers who started`. Functions as the primary grade for hook effectiveness [skills/ig-audit/SKILL.md:40].
4. **Average Watch Time**: Sourced directly from native insights to evaluate pacing in the body of the asset [skills/ig-audit/SKILL.md:41].
5. **Sends per Reach**: `shares / reach`. Acts as the strongest signal of audience intent, representing viewers attaching their identity to the content [skills/ig-audit/SKILL.md:42].
6. **Follows per Reach**: `follows / reach`. Measures the conversion efficiency of attention into audience growth [skills/ig-audit/SKILL.md:43].

Ranking is executed by outlier multiple and sends per reach rather than absolute view counts [skills/ig-audit/SKILL.md:45-46].

```mermaid
graph TD
    InputData[""Insights and Metrics (SKILL.md Input)""] --> ComputeOutlier[""Outlier Multiple Calculation: views / median""]
    InputData --> ComputeHold[""Hold at 3s: 3s viewers / starters""]
    InputData --> ComputeSends[""Sends per Reach: shares / reach""]
    ComputeOutlier --> RankPosts[""Rank Posts by Outlier Multiple & Sends/Reach""]
    ComputeHold --> RankPosts
    ComputeSends --> RankPosts
    RankPosts --> TopBottomAnalysis[""Top 5 vs Bottom 5 Comparison""]
```
*Figure 1: Metric normalization and ranking data flow.*

Sources: [skills/ig-audit/SKILL.md:30-47]()

---

## Top-vs-Bottom Pattern Diagnosis

Once posts are ranked, `ig-audit` compares the top five posts against the bottom five posts to extract patterns across multiple dimensions [skills/ig-audit/SKILL.md:48-52]:

* **Hold at 3 Seconds**: Discrepancies here isolate hook failures from downstream structural issues [skills/ig-audit/SKILL.md:53-54].
* **Hook Formula**: Cross-references identifiers from the hook registry (`ig-reel/hooks.json`) to identify winning formulas [skills/ig-audit/SKILL.md:55].
* **Format**: Evaluates reels, carousels, and single images [skills/ig-audit/SKILL.md:56].
* **Length**: Groups content into duration buckets (<15s, 15–30s, 30–60s, >60s) [skills/ig-audit/SKILL.md:57].
* **Theme & Operational Variables**: Assesses content themes, first-hour comment engagement by the creator, and temporal variables (day/time), with temporal factors evaluated last as secondary noise [skills/ig-audit/SKILL.md:58-61].

Sources: [skills/ig-audit/SKILL.md:48-66]()

---

## Hook Problem vs. Profile Problem Diagnosis

A critical diagnostic distinction separates content delivery failures from funnel conversion failures [skills/ig-audit/SKILL.md:67-73]:

* **Hook Problem**: Characterized by low views and poor initial retention. The content fails to travel beyond the existing audience [skills/ig-audit/SKILL.md:69-70].
* **Profile Problem**: Characterized by high non-follower reach and high views, but negligible follow conversions (`follows / reach`). The content attracts attention but the profile packaging fails to convert it [skills/ig-audit/SKILL.md:69-73].

```mermaid
graph TD
    AuditAnalysis[""ig-audit Post-Mortem Analysis""] --> CheckMetrics{"Evaluate Non-Follower Reach & Follows / Reach"}
    CheckMetrics -->|Low Views & Low 3s Hold| HookProblem[""Hook Problem: Fix Hook Formulas /ig-reel""]
    CheckMetrics -->|High Views & Low Follows/Reach| ProfileProblem[""Profile Problem: Route to /ig-profile""]
    CheckMetrics -->|High Sends & High Outlier| WinningContent[""Extract Pattern for /ig-plan & /ig-viral""]
```
*Figure 2: Diagnostic branching for content performance issues.*

Sources: [skills/ig-audit/SKILL.md:67-73]()

---

## Data Flow and Downstream Integration

The audit consumes user-provided post insights, retention graphs, view counts, and execution logs from `~/.claude/instagram/log.md` to track which hook formulas were deployed [skills/ig-audit/SKILL.md:17-29]. The resulting claims, empirical evidence, and stop/do-more directives are formatted into a structured audit summary and handed off to downstream skills [skills/ig-audit/SKILL.md:63-66, 102-104]:

* **`/ig-plan`**: Consumes audit findings to structure the following week's posting schedule based on empirical evidence rather than defaults [skills/ig-audit/SKILL.md:102-103].
* **`/ig-viral`**: Filters swipe files to emphasize hook formulas proven effective for the specific account [skills/ig-audit/SKILL.md:103-104].

Sources: [skills/ig-audit/SKILL.md:17-29,74-104]()

---

# Page: ig-profile and rubric.json

# ig-profile and rubric.json

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-profile/SKILL.md](skills/ig-profile/SKILL.md)
- [skills/ig-profile/rubric.json](skills/ig-profile/rubric.json)

</details>



The `ig-profile` skill and its underlying `rubric.json` data file implement a deterministic 100-point scoring model and prioritized remediation workflow for Instagram profiles. Rather than treating a profile as a decorative storefront, the subsystem evaluates the profile as a binary decision screen that arriving traffic processes within three seconds to answer whether the content is relevant to them [skills/ig-profile/SKILL.md:13-17]().

---

## 1. The 12-Part Rubric Architecture (`rubric.json`)

The evaluation framework is housed in `skills/ig-profile/rubric.json` [skills/ig-profile/rubric.json:1-79](). It establishes a total scale of 100 points distributed across 12 distinct structural components [skills/ig-profile/rubric.json:2-5](). Weighting is intentionally front-loaded: the name field, first bio line, and pinned posts carry the heaviest point values because they represent the primary visual processing path for a stranger arriving from a single reel [skills/ig-profile/rubric.json:4]().

### Rubric Breakdown Table

| Item ID | Points | Full Marks Criteria | Common Failure Mode |
| :--- | :--- | :--- | :--- |
| `name_field` | 12 | Name + searched keywords in 30 chars (`Dana Ruiz \| Proposal templates`) [skills/ig-profile/rubric.json:7-10]() | Just a name, or a name with an emoji [skills/ig-profile/rubric.json:10]() |
| `bio_first_line` | 12 | Target audience and transformation in their words [skills/ig-profile/rubric.json:13-16]() | `'Entrepreneur \| Coffee lover \| Dog dad'` [skills/ig-profile/rubric.json:16]() |
| `bio_body` | 8 | Proof or specific offer; reads as sentences [skills/ig-profile/rubric.json:19-22]() | Keyword soup, or blank space [skills/ig-profile/rubric.json:22]() |
| `pinned_three` | 10 | Best proof, offer explanation, personal intro [skills/ig-profile/rubric.json:25-28]() | Nothing pinned (defaults to last post) [skills/ig-profile/rubric.json:28]() |
| `link` | 8 | Single destination matching bio promise [skills/ig-profile/rubric.json:31-34]() | Link tree with 11 options, or no link [skills/ig-profile/rubric.json:34]() |
| `highlights` | 8 | 4–6 buyer-intent categories (Pricing, Results, etc.) [skills/ig-profile/rubric.json:37-40]() | `'Random'`, `'Life'`, or 14 unorganized items [skills/ig-profile/rubric.json:40]() |
| `grid_legibility` | 8 | First nine covers readable at thumbnail size [skills/ig-profile/rubric.json:43-46]() | Nine covers of a face mid-word with no text [skills/ig-profile/rubric.json:46]() |
| `photo` | 6 | Face fills ~60% of circle, clear eyes, recent [skills/ig-profile/rubric.json:49-52]() | Full-body shot, logo, or dark arm's length photo [skills/ig-profile/rubric.json:52]() |
| `handle` | 6 | Readable, sayable, cross-platform consistent [skills/ig-profile/rubric.json:55-58]() | Stacked underscores or numbers for letters [skills/ig-profile/rubric.json:58]() |
| `category_contact` | 6 | Professional account with active category/email [skills/ig-profile/rubric.json:61-64]() | Personal account lacking insights/buttons [skills/ig-profile/rubric.json:64]() |
| `recent_activity` | 10 | Posted in last 7 days; comments replied to [skills/ig-profile/rubric.json:67-70]() | Five-week gap or wall of ignored comments [skills/ig-profile/rubric.json:70]() |
| `story_presence` | 6 | Active daily story presence [skills/ig-profile/rubric.json:73-76]() | No active ring ever [skills/ig-profile/rubric.json:76]() |

```mermaid
graph TD
    A["rubric.json"] -->|Total100Points| B["HighWeightItems"]
    A -->|Total100Points| C["MediumWeightItems"]
    A -->|Total100Points| D["BaseWeightItems"]
    
    B --> E["name_field: 12pts"]
    B --> F["bio_first_line: 12pts"]
    B --> G["recent_activity: 10pts"]
    B --> H["pinned_three: 10pts"]
    
    C --> I["bio_body: 8pts"]
    C --> J["link: 8pts"]
    C --> K["highlights: 8pts"]
    C --> L["grid_legibility: 8pts"]
    
    D --> M["photo: 6pts"]
    D --> N["handle: 6pts"]
    D --> O["category_contact: 6pts"]
    D --> P["story_presence: 6pts"]
```

Sources: `skills/ig-profile/rubric.json:1-79`

---

## 2. Profile Scoring Workflow (`SKILL.md`)

The execution model defined in `skills/ig-profile/SKILL.md` requires the user to provide raw profile artifacts (pasted text or screenshots of the name field, handle, bio, link destination, highlight names, pinned items, and first nine grid covers) [skills/ig-profile/SKILL.md:18-23]. The agent explicitly avoids logging into Instagram on the user's behalf [skills/ig-profile/SKILL.md:25].

The agent reads `rubric.json`, evaluates all 12 items honestly, renders a summary table, and computes an aggregate score [skills/ig-profile/SKILL.md:27-32]. Most unoptimized profiles score in the 30–40 range [skills/ig-profile/SKILL.md:31-32].

```mermaid
graph TD
    User["User Profile Input"] -->|PasteOrScreenshot| Skill["ig-profile SKILL.md"]
    Skill -->|Reads| Rubric["rubric.json"]
    Rubric -->|Evaluates12Items| ScoreEngine["Score Calculation"]
    ScoreEngine -->|Outputs| Table["Profile Score Table 38/100"]
    Table -->|Triggers| DescendingFix["Descending Order Remediation"]
```

Sources: `skills/ig-profile/SKILL.md:11-44`, `skills/ig-profile/rubric.json:1-79`

---

## 3. Descending Order Remediation Pipeline

Once scored, fixes are sequenced in strict descending order of points lost rather than presented as a random checklist [skills/ig-profile/SKILL.md:45-48]. This ensures the user tackles high-leverage architectural changes first.

```mermaid
graph TD
    Step1["1. Name Field (30 chars) format: Name | SearchedWords"] --> Step2
    Step2["2. Bio Line One: Audience & Transformation"] --> Step3
    Step3["3. Pinned Three: Proof, Offer, Introduction"] --> Step4
    Step4["4. Highlights: 4-6 Buyer Intent Categories"] --> Step5
    Step5["5. Link: Single Destination Door"] --> Step6
    Step6["6. Grid Covers: 4-Word Thumbnails"]
```

1. **The Name Field (30 characters)**: Targets the bold line under the profile photo (indexed by Instagram search) rather than the `@handle` [skills/ig-profile/SKILL.md:50-51]. Enforces the pattern `{Name} | {what you do, in searched words}` [skills/ig-profile/SKILL.md:52-53].
2. **Bio Line One**: Establishes target audience and transformation criteria, rejecting job titles, adjectives, or pipe-separated identities [skills/ig-profile/SKILL.md:55-57].
3. **The Pinned Three**: Allocates three distinct slots for proof, offer explanation, and personal introduction, replacing random high-view posts [skills/ig-profile/SKILL.md:59-63].
4. **Highlights**: Restructures highlight drawers into 4 to 6 buyer-centric categories (`Pricing`, `Results`, `How it works`, `About`) and purges outdated items [skills/ig-profile/SKILL.md:64-65].
5. **The Link**: Consolidates multi-link trees into a single destination matching the bio promise, preventing decision fatigue [skills/ig-profile/SKILL.md:67-68].
6. **Grid Covers**: Replaces default frame-one reel grabs with legible thumbnail covers containing 4 words of text [skills/ig-profile/SKILL.md:70-72].

Sources: `skills/ig-profile/SKILL.md:45-73`

---

## 4. Humanizer Integration and Re-Scoring

Rewritten assets are output as copy-ready blocks ordered by fix priority [skills/ig-profile/SKILL.md:74-76]. Each rewritten text block is routed through the `/ig-human` decontamination skill to strip AI artifacts before presentation [skills/ig-profile/SKILL.md:76-77]. 

At the conclusion of the workflow, the profile is re-scored against `rubric.json` to demonstrate an honest delta [skills/ig-profile/SKILL.md:77-78]. If structural gaps remain (such as missing grid covers or inactive stories), they are explicitly called out as items requiring manual operational effort rather than text rewrites [skills/ig-profile/SKILL.md:78-80]. No changes are saved directly to Instagram; the user applies each modification manually [skills/ig-profile/SKILL.md:81-82].

Sources: `skills/ig-profile/SKILL.md:74-82`

---

# Page: ig-plan: Weekly Scheduling

# ig-plan: Weekly Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-plan/SKILL.md](skills/ig-plan/SKILL.md)

</details>



## Purpose and Scope

The `ig-plan` skill serves as the central control room of the `instagram-agent-skill` architecture [skills/ig-plan/SKILL.md:10-13](). While other skills in the pack handle tactical execution (such as scripting reels, linting captions, or scoring profiles), `ig-plan` determines what content gets created, which format to use, when it should be posted, and which accounts to engage with [skills/ig-plan/SKILL.md:4-7](). It is designed to be executed once per week on a recurring schedule [skills/ig-plan/SKILL.md:12-13]().

Sources: [skills/ig-plan/SKILL.md:1-13]()

---

## Input Resolution and State Discovery

Before generating a weekly plan, `ig-plan` attempts to read existing contextual state from the local environment directory (`~/.claude/instagram/`) [skills/ig-plan/SKILL.md:15-20](). 

```mermaid
graph TD
    subgraph "Input State Check"
        A["Check ~/.claude/instagram/"] --> B{"Files Exist?"}
        B -- "Yes" --> C["Read voice.md, swipe.md, log.md"]
        B -- "No" --> D["Prompt User for 4 Core Inputs"]
    end
    subgraph "Inputs"
        C --> E["Contextual Alignment"]
        D --> E
        E --> F["Schedule Generation Engine"]
    end
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Input resolution flow in `ig-plan`.*

Sources: [skills/ig-plan/SKILL.md:15-29]()

If the state files (`voice.md`, `swipe.md`, `log.md`) are missing, the skill prompts the user for four foundational items [skills/ig-plan/SKILL.md:22-29]():
1. **Offer and Audience**: What the user sells, and to whom [skills/ig-plan/SKILL.md:24]().
2. **Themes**: Three or four core content themes the account targets [skills/ig-plan/SKILL.md:25]().
3. **Weekly Catalyst**: Concrete events from the current week (e.g., a client call, a specific metric, a mistake, a built artifact, an argument) to ground posts in reality rather than generic topics [skills/ig-plan/SKILL.md:26-27, 49-50]().
4. **Target Accounts**: Ten accounts worth being visible to [skills/ig-plan/SKILL.md:28]().

Sources: [skills/ig-plan/SKILL.md:15-29]()

---

## Content Mix and Scheduling Rules

The skill enforces a structured content rhythm. It plans four to five posts per week, requiring at least three of them to be Reels [skills/ig-plan/SKILL.md:32](). Reels provide non-follower reach, whereas carousels target existing followers [skills/ig-plan/SKILL.md:33-34](). Stories are managed on a daily basis separately [skills/ig-plan/SKILL.md:34-35]().

### Content Type Matrix

| Type | Share | Job & Format |
| --- | --- | --- |
| **Proof** | 1 per week | Something that happened, backed by a number. Reel [skills/ig-plan/SKILL.md:41]. |
| **Teach** | 1 to 2 per week | One actionable item the viewer can execute today. Reel or carousel [skills/ig-plan/SKILL.md:42]. |
| **Opinion** | 1 per week | A polarized position that risks follower churn. Reel [skills/ig-plan/SKILL.md:43]. |
| **Story** | 1 per fortnight | A narrative scene involving a personal or business cost. Reel [skills/ig-plan/SKILL.md:44]. |
| **Offer** | 1 per fortnight | Direct, unapologetic pitch of products/services. Carousel or stories [skills/ig-plan/SKILL.md:45]. |

Consecutive days are constrained to never repeat the same content type back-to-back [skills/ig-plan/SKILL.md:37]. Furthermore, each slot requires an explicit angle derived from the weekly catalyst and a hook formula number mapped from `ig-reel/hooks.json` [skills/ig-plan/SKILL.md:47-48]().

Sources: [skills/ig-plan/SKILL.md:30-51]()

---

## Timing and Prioritization Architecture

Timing rules anchor posts to times when the target audience is awake and away from work (early evening for consumer audiences; early morning for business audiences) [skills/ig-plan/SKILL.md:54-56](). Timezones are resolved to the audience's geography rather than the user's local clock if they differ [skills/ig-plan/SKILL.md:63]().

```mermaid
graph TD
    subgraph "Execution Pipeline"
        G1["ig-plan:SKILL.md"] --> G2["Parse swipe.md and log.md"]
        G2 --> G3["Assign Content Mix Types"]
        G3 --> G4["Map Hook Formula from ig-reel/hooks.json"]
        G4 --> G5["Generate ~/.claude/instagram/plan.md"]
        G5 --> G6["Handoff to ig-comment / Drafting Skills"]
    end

    style G1 fill:none,stroke:#000,stroke-width:1px
    style G2 fill:none,stroke:#000,stroke-width:1px
    style G3 fill:none,stroke:#000,stroke-width:1px
    style G4 fill:none,stroke:#000,stroke-width:1px
    style G5 fill:none,stroke:#000,stroke-width:1px
    style G6 fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Data pipeline mapping code entities and markdown configurations to final scheduling output.*

However, `ig-plan` enforces a strict core philosophy regarding posting hours: **hook quality supersedes timing optimization** [skills/ig-plan/SKILL.md:58-61](). Instagram's recommendation engine sustains high-performing Reels across multiple days regardless of upload hour, while burying poorly-hooked assets regardless of precision timing [skills/ig-plan/SKILL.md:58-60]().

Sources: [skills/ig-plan/SKILL.md:52-64]()

---

## The Engagement Round

The engagement routine is treated as a mandatory daily operation rather than an optional addon [skills/ig-plan/SKILL.md:65](). It mandates **20 minutes per day**, executed *before* publishing new content [skills/ig-plan/SKILL.md:67]().

The 10-account engagement list structure comprises:
- **5 reach accounts**: Profiles holding target audiences where early commenting maximizes visibility before discussion threads saturate [skills/ig-plan/SKILL.md:69-70]().
- **3 peer accounts**: Accounts of equivalent size within the same niche used for reciprocal engagement [skills/ig-plan/SKILL.md:71]().
- **2 buyer accounts**: High-value potential customer accounts requiring weeks of non-pitch engagement prior to direct outreach [skills/ig-plan/SKILL.md:72-73]().

The resulting engagement targets are handed off directly to `/ig-comment` [skills/ig-plan/SKILL.md:75]().

Sources: [skills/ig-plan/SKILL.md:65-76]()

---

## Output Generation and Persistence

The completed schedule is serialized and written to `~/.claude/instagram/plan.md` to ensure downstream accessibility by companion skills [skills/ig-plan/SKILL.md:98-99](). 

An example generated plan structure matches the following template:

```text
WEEK OF SEP 15

MON  engage only  (20 min, list below)
TUE  7:30pm  REEL      PROOF    #5  Time Collapse   - 5hr proposal to 20 min
WED  stories only + engage
THU  7:00pm  CAROUSEL  TEACH    Job B caption       - the 4-slide clause breakdown
FRI  7:30pm  REEL      OPINION  #2  Negative Command - stop doing discovery calls
SAT  -
SUN  6:00pm  REEL      STORY    #21 Mid-Sentence    - the refund email

STORIES  every day, 3 to 5 frames, question box on Thursday.

ENGAGE  (5 reach / 3 peers / 2 buyers)
  ...

Say "write Tuesday" and I will draft it.
```

The system explicitly operates as a planning utility; it does not interface with external posting APIs or auto-schedule content directly [skills/ig-plan/SKILL.md:99-100]().

Sources: [skills/ig-plan/SKILL.md:77-100]()

---

# Page: Engagement Skills

# Engagement Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-comment/SKILL.md](skills/ig-comment/SKILL.md)

</details>



The engagement skills subsystem governs audience interaction on Instagram, providing structured workflows for outbound commentary, inbound thread management, and direct messaging funnels. Designed around the principle that human touch drives conversion while automation triggers algorithm penalties, these skills draft high-leverage responses without utilizing prohibited auto-posting APIs or browser automation tools (`skills/ig-comment/SKILL.md:91-95`).

For detailed implementation and execution mechanics, see the child pages:
- [ig-comment and ig-reply](#5.1)
- [ig-dm: Keyword Delivery and Outreach](#5.2)

```mermaid
graph TD
    A["User Input: Post / Reel / Thread"] --> B["ig-comment SKILL.md"]
    B --> C["Nine Comment Types Table"]
    C --> D["Humanizer Decontamination (/ig-human)"]
    D --> E["Manual Copy-Paste Output"]

    subgraph "Natural Language Space"
    A
    end

    subgraph "Code Entity Space"
    B
    C
    D
    E
    end
```
*Sources: `skills/ig-comment/SKILL.md:1-95`*

---

## 5.1 ig-comment and ig-reply

The `ig-comment` skill targets outbound engagement on other creators' posts and reels, which serves as high-visibility real estate for profile discovery (`skills/ig-comment/SKILL.md:12-15`). Rather than relying on generic platitudes, the skill enforces a taxonomy of nine distinct comment archetypes—such as adding a datum, introducing a missing case, presenting a receipt, or offering a respectful disagreement—to ensure the output reads as an authentic peer rather than a bot (`skills/ig-comment/SKILL.md:27-42`). 

In parallel, inbound thread management is handled via structured analysis to categorize and draft responses to comments on the user's own content. All generated comments pass through the humanization pipeline to strip out AI fingerprints before the user manually publishes them (`skills/ig-comment/SKILL.md:61-66`).

For complete details on comment categorisation, drafting rules, batch mode processing, and reply workflows, see [ig-comment and ig-reply](#5.1).

*Sources: `skills/ig-comment/SKILL.md:10-95`*

---

## 5.2 ig-dm: Keyword Delivery and Outreach

Direct messaging workflows manage automated keyword fulfillment, high-value collaboration pitches, and systematic follow-up sequences. When followers trigger a keyword in comments or DMs, the system structures the delivery sequence to move interactions cleanly from public threads to private conversations without tripping spam flags or violating platform terms.

For details on keyword delivery triggers, pitch structures, and multi-step outreach sequences, see [ig-dm: Keyword Delivery and Outreach](#5.2).

*Sources: `skills/ig-comment/SKILL.md:91-95`*

---

# Page: ig-comment and ig-reply

# ig-comment and ig-reply

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-comment/SKILL.md](skills/ig-comment/SKILL.md)
- [skills/ig-reply/SKILL.md](skills/ig-reply/SKILL.md)

</details>



## Purpose and Scope

This page details the engagement subsystem comprising two skills: `ig-comment` (for strategic commenting on external accounts to drive profile discovery) and `ig-reply` (for triaging and answering threads on your own posts). Both skills operate strictly within non-automated boundaries, taking pasted text or screenshots as input and producing human-vetted, context-aware drafts. They enforce specific typologies—a nine-type comment matrix and a six-bucket triage model—to maximize engagement efficiency without triggering platform anti-bot penalties.

Sources: [skills/ig-comment/SKILL.md:1-94](), [skills/ig-reply/SKILL.md:1-95]()

---

## 1. `ig-comment` Architecture and Nine-Type Taxonomy

The `ig-comment` skill is invoked when a user pastes an external post, reel text, or screenshot alongside an account name, requesting an engagement output [skills/ig-comment/SKILL.md:3-8](). The architecture strictly forbids automated scraping or browser-based API interactions, mandating manual user publishing [skills/ig-comment/SKILL.md:24-25, 91-94]().

### The Nine Comment Types

Comments are categorized into nine distinct structural patterns depending on the post's nature [skills/ig-comment/SKILL.md:27-41](). Defaulting to generic affirmations is strictly prohibited [skills/ig-comment/SKILL.md:29]().

| # | Type | When to Use | Shape / Template |
|---|---|---|---|
| 1 | **Add a datum** | The post makes a claim supported by a metric [skills/ig-comment/SKILL.md:33]() | `"Same for us: 40% of..."` [skills/ig-comment/SKILL.md:33]() |
| 2 | **Add the missing case** | The post is correct but incomplete [skills/ig-comment/SKILL.md:34]() | `"This holds until {condition}."` [skills/ig-comment/SKILL.md:34]() |
| 3 | **Respectful disagree** | You genuinely disagree with the premise [skills/ig-comment/SKILL.md:35]() | State agreement first, then introduce the fork [skills/ig-comment/SKILL.md:35]() |
| 4 | **Extend one line** | A single line in the post carries the value [skills/ig-comment/SKILL.md:36]() | Quote the line, build upon it [skills/ig-comment/SKILL.md:36]() |
| 5 | **Ask the real question** | The post omits the difficult core issue [skills/ig-comment/SKILL.md:37]() | One specific question [skills/ig-comment/SKILL.md:37]() |
| 6 | **The receipt** | You have personally executed the described scenario [skills/ig-comment/SKILL.md:38]() | Describe outcome in two sentences [skills/ig-comment/SKILL.md:38]() |
| 7 | **The correction** | A factual error exists in the post [skills/ig-comment/SKILL.md:39]() | Brief, kind, factual, and verified [skills/ig-comment/SKILL.md:39]() |
| 8 | **The reframe** | Correct facts presented under a flawed frame [skills/ig-comment/SKILL.md:40]() | `"Another way to read this:"` [skills/ig-comment/SKILL.md:40]() |
| 9 | **The one-liner** | Post requires no addition; presence is desired [skills/ig-comment/SKILL.md:41]() | Under 10 words; must be genuinely funny or true [skills/ig-comment/SKILL.md:41]() |

Sources: [skills/ig-comment/SKILL.md:21-42]()

### Diagram: `ig-comment` Natural Language Space to Code Entity Space

```mermaid
graph TD
    UserPasteInput["User Paste / Screenshot Input"] --> SkillRouter["ig-comment SKILL.md"]
    SkillRouter --> TaxonomyEngine["Nine-Type Taxonomy Engine"]
    TaxonomyEngine --> ConstraintValidator["Constraint Validation Rules"]
    ConstraintValidator --> HumanizerPipeline["/ig-human Sanitizer Pass"]
    HumanizerPipeline --> DualOutputGenerator["Dual Option Formatter"]
    DualOutputGenerator --> ManualPosting["User Manual Execution Gate"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Data flow and execution pathway from raw natural language input to human-vetted comment options.*

Sources: [skills/ig-comment/SKILL.md:21-66]()

---

## 2. `ig-comment` Execution Modes & Output Generation

### Output Rules and Constraints
Comments must adhere to strict structural constraints to avoid looking like bot activity or engagement pods:
* **Length:** Restricted to 1 to 3 sentences to prevent truncation behind Instagram's "more" button [skills/ig-comment/SKILL.md:45-46]().
* **Prohibited Openings:** Stock phrases like "Great post", "Love this", "This 👏", or creator name-drops are blocked [skills/ig-comment/SKILL.md:47-49]().
* **Formatting:** No emoji-only comments, no leading emojis, and absolute prohibition of pitching or link-dropping [skills/ig-comment/SKILL.md:50-57]().

### Dual-Option Generation & Humanization
The skill outputs two distinct comment options from different taxonomy types, accompanied by a rationale for which to post [skills/ig-comment/SKILL.md:63-65](). Both options are passed through `/ig-human` to eliminate em dashes or stylistic fingerprints that stand out in short text columns [skills/ig-comment/SKILL.md:64-65]().

### Batch Mode and Logging
For daily engagement rounds, users can supply 5 to 10 posts in a single message [skills/ig-comment/SKILL.md:81-84](). The skill returns a single block of corresponding comments and maintains a historical engagement log at `~/.claude/instagram/log.md` to prevent repetitive commenting on the same accounts [skills/ig-comment/SKILL.md:84-87]().

Sources: [skills/ig-comment/SKILL.md:43-94]()

---

## 3. `ig-reply` Triage and Six-Bucket Classification

The `ig-reply` skill processes comment threads under the user's own posts [skills/ig-reply/SKILL.md:4-7](). Because engagement velocity in the first hour dictates algorithmic reach, comments are systematically triaged prior to drafting responses [skills/ig-reply/SKILL.md:12-18, 25-27]().

### The Six Triage Buckets

Incoming comments are sorted into six operational priority buckets [skills/ig-reply/SKILL.md:27-37]():

| Bucket | Definition / Intent | Action / Output |
|---|---|---|
| **KEYWORD** | User provided the requested trigger word [skills/ig-reply/SKILL.md:31]() | Deliver requested asset manually or via approved tool [skills/ig-reply/SKILL.md:31]() |
| **LEAD** | User describes the exact problem the account solves [skills/ig-reply/SKILL.md:32]() | Public response answering the core issue + open door [skills/ig-reply/SKILL.md:32]() |
| **SUBSTANCE** | Adds data, respectful disagreement, or extension [skills/ig-reply/SKILL.md:33]() | Longest, highest-effort reply on the thread [skills/ig-reply/SKILL.md:33]() |
| **QUESTION** | High-demand question shared by multiple users [skills/ig-reply/SKILL.md:34]() | Convert to Reel via `/ig-reel` formula #16 [skills/ig-reply/SKILL.md:34, 46]() |
| **SUPPORT** | Affirmations, emojis, tags (`🔥`, "great post") [skills/ig-reply/SKILL.md:35]() | Like + brief 3-to-8 word acknowledgement [skills/ig-reply/SKILL.md:35]() |
| **NOISE** | Spam, bad-faith bait, or promotional pitches [skills/ig-reply/SKILL.md:36]() | Skip, hide, or single line exit [skills/ig-reply/SKILL.md:36]() |

Sources: [skills/ig-reply/SKILL.md:25-38]()

### Diagram: `ig-reply` Natural Language Space to Code Entity Space

```mermaid
graph TD
    CommentThreadInput["User Comment Thread Paste"] --> ReplySkillRouter["ig-reply SKILL.md"]
    ReplySkillRouter --> TriageEngine["Six-Bucket Triage Classifier"]
    TriageEngine --> KeywordHandler["KEYWORD Bucket Handler"]
    TriageEngine --> LeadHandler["LEAD Bucket Handler"]
    TriageEngine --> QuestionHandler["QUESTION -> /ig-reel Pipeline"]
    TriageEngine --> NoiseFilter["NOISE Filter / Hider"]
    
    KeywordHandler --> ResponseBlock["Grouped Output Block"]
    LeadHandler --> ResponseBlock
    QuestionHandler --> ResponseBlock
    NoiseFilter --> ResponseBlock
    
    ResponseBlock --> ApprovalGate["User Approval Gate"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Data flow mapping raw comment threads to triage buckets and cross-skill Reel generation.*

Sources: [skills/ig-reply/SKILL.md:20-47,73-95]()

---

## 4. `ig-reply` Strategy and Output Pipeline

### The QUESTION-to-REEL Pipeline
When a comment contains a question of broad interest (e.g., matching the demand of 30+ viewers), `ig-reply` bypasses standard text replies [skills/ig-reply/SKILL.md:42-45](). It flags the comment and routes it to `/ig-reel` as **Formula #16**, leveraging Instagram's native comment-sticker feature to turn audience demand into a ready-made video hook [skills/ig-reply/SKILL.md:45-46]().

### Tactical Reply Rules
* **Direct Answers:** Answer questions directly in public comments rather than deflecting users to DMs [skills/ig-reply/SKILL.md:50-51]().
* **Addressing Critics and Haters:** For critics, concede the valid point first using their terminology before holding the line [skills/ig-reply/SKILL.md:54-55](). For bad-faith haters, apply zero replies or hide the comment to prevent amplifying toxic reach [skills/ig-reply/SKILL.md:57-59]().
* **Lead Conversion:** Answer leads thoroughly in public, concluding with a low-friction offer of help rather than a hard pitch [skills/ig-reply/SKILL.md:60-62]().

### Output and Approval Gate
The skill generates a single structured block grouped by triage bucket, pre-humanized and copy-ready [skills/ig-reply/SKILL.md:73-93](). Execution remains strictly gated: no response is published until the user reviews and confirms the pasted text [skills/ig-reply/SKILL.md:94-95]().

Sources: [skills/ig-reply/SKILL.md:40-95]()

---

# Page: ig-dm: Keyword Delivery and Outreach

# ig-dm: Keyword Delivery and Outreach

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-dm/SKILL.md](skills/ig-dm/SKILL.md)

</details>



The `ig-dm` skill manages Instagram Direct Message (DM) generation, focusing on high-conversion interaction types: keyword fulfillment, warm relationship building, and collaborative pitches [skills/ig-dm/SKILL.md:1-9](). The skill strictly gates out cold messaging in favor of inbound-triggered or relationship-nurtured conversations [skills/ig-dm/SKILL.md:29-33]().

Sources: [skills/ig-dm/SKILL.md:1-9](), [skills/ig-dm/SKILL.md:29-33]()

## DM Taxonomy and Strategy

The skill categorizes valid direct messages into three explicit topologies [skills/ig-dm/SKILL.md:17-27](). All other outreach strategies (such as automated cold messaging) are rejected by design [skills/ig-dm/SKILL.md:29-33]().

```mermaid
graph TD
    A[UserPrompt] --> B["ig-dm Skill Activation"]
    B --> C{Determine DM Type}
    C -->|Keyword / Hand Raised| D["Keyword Delivery Flow\nSKILL.md:49-71"]
    C -->|Warm Approach| E["Warm Relationship Flow\nSKILL.md:72-84"]
    C -->|Collab / Brand Pitch| F["Collab Pitch Flow\nSKILL.md:85-92"]
    
    style B fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
```
*Figure 1: DM Intent Routing and Typology Selection.*

- **The Reply to a Hand Raised (Keyword Delivery):** Accounts for 90% of high-converting DMs. Triggered by comments, poll answers, story replies, or saves [skills/ig-dm/SKILL.md:19-21]().
- **The Warm Approach:** For accounts where the user has actively commented on posts over several weeks, establishing a shared thread [skills/ig-dm/SKILL.md:23-25]().
- **The Collab or Brand Pitch:** A targeted proposal directed at a specific account with a justified rationale [skills/ig-dm/SKILL.md:26-27]().

Sources: [skills/ig-dm/SKILL.md:17-33]()

## Prerequisite Gathering and Input Specifications

Before executing generation, the skill enforces a batched intake questionnaire to establish context [skills/ig-dm/SKILL.md:35-48](). If a trigger cannot be identified, generation is halted [skills/ig-dm/SKILL.md:47]().

```mermaid
sequenceDiagram
    participant User as User
    participant Skill as "ig-dm:SKILL.md"
    
    User->>Skill: Invoke outreach request
    Skill->>User: Request Batched Specifics
    Note over User,Skill: 1. Who (handle, context, action)<br/>2. Trigger (comment, story reply)<br/>3. Intent (sale, call, collab)
    User->>Skill: Provide Target Context
    Skill->>Skill: Validate Trigger Existence
    alt Missing Trigger
        Skill->>User: Halt & Prompt for Valid Trigger
    else Valid Trigger
        Skill->>Skill: Proceed to Message Drafting
    end
```
*Figure 2: Prerequisite Validation Sequence.*

- **Who:** Handle, profile activity, and the specific engagement catalyst [skills/ig-dm/SKILL.md:39-40]().
- **The Trigger:** The explicit reason for messaging today (e.g., keyword comment, story interaction), excluding generic ICP alignment [skills/ig-dm/SKILL.md:41-43]().
- **What the User Wants:** The underlying conversion objective (conversation, sale, collaboration, referral) [skills/ig-dm/SKILL.md:44-45]().

Sources: [skills/ig-dm/SKILL.md:35-48]()

## Message Typologies and Content Generation Rules

The skill enforces strict structural rules for each message type to prevent engagement drop-off [skills/ig-dm/SKILL.md:49-92]().

### Keyword Delivery Format
The asset or link is delivered immediately in message one without gating [skills/ig-dm/SKILL.md:54-65]():
```
{their name}, here it is: {the thing, or the link}.

{one line on how to use it}

{one question they can answer in four words}
```
*Sources: [skills/ig-dm/SKILL.md:49-65]()*

### Warm Approach Rules
- Length constraint: 2 to 4 sentences [skills/ig-dm/SKILL.md:74]().
- Must reference specific wording from the target's post or comment [skills/ig-dm/SKILL.md:75-76]().
- Must provide value (number, template, name, answer) before making an ask [skills/ig-dm/SKILL.md:77]().
- Limited to one small ask (e.g., "Worth a quick call?") [skills/ig-dm/SKILL.md:78-79]().
- Excludes links, calendars, and voice notes in the initial message [skills/ig-dm/SKILL.md:80-83]().
*Sources: [skills/ig-dm/SKILL.md:72-84]()*

### Collab Pitch Structure
Composed of exactly four lines in sequence [skills/ig-dm/SKILL.md:85-91]():
1. Observation of their recent work [skills/ig-dm/SKILL.md:87]().
2. The specific collaborative concept [skills/ig-dm/SKILL.md:87]().
3. The value proposition for them [skills/ig-dm/SKILL.md:88]().
4. The required commitment from them [skills/ig-dm/SKILL.md:88]().
*Sources: [skills/ig-dm/SKILL.md:85-92]()*

Sources: [skills/ig-dm/SKILL.md:49-92]()

## Follow-Up Sequencing and Lifecycle

Outreach limits follow-ups strictly to two iterations to protect relationship equity [skills/ig-dm/SKILL.md:93-103]().

```mermaid
graph LR
    A["Initial Message Sent"] --> B["Day +4: Value-Add Follow-Up\nSKILL.md:97"]
    B --> C["Day +10: Close-the-Loop\nSKILL.md:99"]
    C --> D["Terminate Sequence\nSKILL.md:103"]
    
    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
```
*Figure 3: Follow-Up State Machine.*

- **Day +4:** Must introduce new information or value; strictly forbids "just bumping this" phrasing [skills/ig-dm/SKILL.md:97-98]().
- **Day +10:** The close-the-loop message, explicitly stating that no further follow-ups will occur, which removes pressure and frequently drives high response rates [skills/ig-dm/SKILL.md:99-102]().
- **Termination:** A third follow-up is prohibited [skills/ig-dm/SKILL.md:103]().

Sources: [skills/ig-dm/SKILL.md:93-103]()

## Output Formatting and Humanization Pipeline

Generated messages, alongside character counts and scheduled follow-up timestamps, are routed through the humanization pipeline [skills/ig-dm/SKILL.md:114-118]().

```mermaid
graph TD
    A["ig-dm Message Generation"] --> B["Calculate Character Count"]
    B --> C["Schedule Follow-ups (Day +4, Day +10)"]
    C --> D["/ig-human Decontamination Pipeline"]
    D --> E["Final Output Ready for Manual Send"]
    
    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
```
*Figure 4: Data Flow from ig-dm Generation to /ig-human Execution.*

- All outputs pass through `/ig-human` before delivery [skills/ig-dm/SKILL.md:117]().
- Automated outreach tools are prohibited; messages must be sent manually or via approved platform keyword tools [skills/ig-dm/SKILL.md:105-109, 117-118]().

Sources: [skills/ig-dm/SKILL.md:105-118]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/ig-audit/SKILL.md](skills/ig-audit/SKILL.md)
- [skills/ig-caption/caption.py](skills/ig-caption/caption.py)
- [skills/ig-human/humanize.py](skills/ig-human/humanize.py)

</details>



## Purpose and Scope

This page provides technical definitions of domain-specific jargon, metrics, architectural constructs, and processing terms used across the `instagram-agent-skill` codebase. Every term links directly to its underlying implementation, scoring heuristics, CLI utilities, or configuration manifests within the repository.

---

## Domain and Code Terms

### Outlier Multiple
The primary metric used to evaluate post performance independently of an account's baseline size. Calculated as total views divided by the account's own median view count over a trailing window.
- **Code Pointer**: `[skills/ig-audit/SKILL.md:38-38]()`

### Hold at 3s
A retention-based quality metric measuring the ratio of viewers still active at the 3-second mark relative to total initial viewers. It isolates the effectiveness of the initial hook from downstream content.
- **Code Pointer**: `[skills/ig-audit/SKILL.md:40-40]()`

### Slop Density
A score quantifying the concentration of synthetic vocabulary and LLM fingerprints per thousand words, computed against term lists stored in JSON configuration schemas.
- **Code Pointer**: `[skills/ig-human/humanize.py:14-15]()`

### Burstiness
A statistical measure of sentence length and structural variance across a text draft. Low burstiness (uniform sentence sizing) is a primary heuristic for identifying AI-generated drafts.
- **Code Pointer**: `[README.md:13-16]()`

### Beat Sheet
A timed execution plan mapping script fragments to explicit timecodes based on target words-per-minute (WPM), while flagging static frames and loop configurations.
- **Code Pointer**: `[README.md:101-122]()`

### Swipe File
A curated repository of high-performing external media assets harvested and ranked by outlier multiples and matching structural formulas.
- **Code Pointer**: `[README.md:60-60]()`

### Job A/B
The structural layout strategy for textual content, optimizing the split between metadata immediately exposed in truncation windows versus secondary body copy.
- **Code Pointer**: `[README.md:61-61]()`

### Visible Window
The subset of caption text (approximately the first 125 characters) rendered directly in the feed prior to user interaction with the expansion toggle.
- **Code Pointer**: `[skills/ig-caption/caption.py:31-31]()`, `[skills/ig-caption/caption.py:61-64]()`

### Filler Tags
Generic metadata tags (e.g., `#viral`, `#explore`, `#foryou`) flagged by the linter as having zero semantic value or niche targeting capability.
- **Code Pointer**: `[skills/ig-caption/caption.py:56-58]()`

### Structural Tells
Syntactic patterns (such as rule-of-three parallelisms or "not just X, it's Y" dualisms) flagged during text analysis as automated signatures.
- **Code Pointer**: `[skills/ig-human/humanize.py:17-19]()`, `[skills/ig-human/humanize.py:167-176]()`

### Invisible Characters
Unicode formatting characters, zero-width joiners, BOMs, and soft hyphens that persist across copy-paste actions and act as mechanical digital watermarks.
- **Code Pointer**: `[skills/ig-human/humanize.py:7-11]()`, `[skills/ig-human/humanize.py:73-93]()`

### Approval Gate
The strict architectural boundary ensuring zero automated network egress or posting actions; all generated payloads require explicit human confirmation.
- **Code Pointer**: `[README.md:18-18]()`

### Recap Slide
The terminal slide in a carousel sequence designed to summarize core value propositions and encourage bookmarking or algorithmic saves.
- **Code Pointer**: `[README.md:62-63]()`

### Grid Crop
The exact dimensional geometry (`1080x1350` pixels) enforced for visual assets to maximize screen real estate in vertical feed layouts.
- **Code Pointer**: `[README.md:62-62]()`

### Non-Follower Reach
The percentage of total content distribution driven to accounts that do not currently follow the publisher, serving as an indicator of algorithmic velocity.
- **Code Pointer**: `[skills/ig-audit/SKILL.md:39-39]()`

### Keyword Ask
A specialized call-to-action pattern prompting users to transmit a specific term via comments or direct messages to trigger automated funnels.
- **Code Pointer**: `[skills/ig-caption/caption.py:46-46]()`

### Receipt
The structured textual or JSON output generated by diagnostic scripts (`beats.py`, `caption.py`, `humanize.py`) providing verifiable linter logs.
- **Code Pointer**: `[README.md:106-122]()`, `[skills/ig-caption/caption.py:79-150]()`

### Hook Formula
A categorized template schema (drawn from 26 predefined options) evaluated programmatically for properties like specificity, front-loading, and stakes.
- **Code Pointer**: `[README.md:59-59]()`, `[README.md:81-83]()`

### Rubric
The multi-parameter scoring standard (consisting of 12 distinct assessment vectors) used to grade profile assets on a 100-point scale.
- **Code Pointer**: `[README.md:64-64]()`

### CTA (Call to Action)
The directional prompt embedded within captions or visual assets commanding a single specific user response (comment, save, share, or DM).
- **Code Pointer**: `[skills/ig-caption/caption.py:45-54]()`

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (Decontamination Pipeline)
This diagram maps abstract humanization concepts to the concrete Python functions within `humanize.py` and `slop.json`.

```mermaid
graph TD
    NL_INV[""Invisible Watermarks""] --> Code_Inv[""humanize.py:pass_invisible()""]
    NL_TYPO[""Typographic Artifacts""] --> Code_Typo[""humanize.py:pass_typographic()""]
    NL_SLOP[""Synthetic Lexicon""] --> Code_Lex[""humanize.py:pass_lexical()""]
    NL_STRUCT[""Structural Tells""] --> Code_Struct[""humanize.py:scan_structures()""]
    NL_SLOP_DEF[""Slop Lexicographical Rules""] --> Code_Lex_Data[""slop.json:phrases/words""]

    subgraph "NaturalLanguageSpace"
        NL_INV
        NL_TYPO
        NL_SLOP
        NL_STRUCT
        NL_SLOP_DEF
    end

    subgraph "CodeEntitySpace"
        Code_Inv
        Code_Typo
        Code_Lex
        Code_Struct
        Code_Lex_Data
    end
```
*Sources: `[skills/ig-human/humanize.py:7-19](), [skills/ig-human/humanize.py:73-176]()`*

### Diagram 2: Natural Language Space to Code Entity Space (Caption Linting Pipeline)
This diagram maps caption generation criteria and feed constraints directly to functions inside `caption.py`.

```mermaid
graph TD
    NL_FEED[""Visible Feed Window (125 chars)""] --> Code_Win[""caption.py:visible_window()""]
    NL_RENDER[""Feed Box Visualisation""] --> Code_Box[""caption.py:render_box()""]
    NL_CHECK[""Caption Linter Rules""] --> Code_Analyse[""caption.py:analyse()""]
    NL_TAGS[""Generic Hashtags""] --> Code_Tags[""caption.py:FILLER_TAGS""]

    subgraph "NaturalLanguageSpace"
        NL_FEED
        NL_RENDER
        NL_CHECK
        NL_TAGS
    end

    subgraph "CodeEntitySpace"
        Code_Win
        Code_Box
        Code_Analyse
        Code_Tags
    end
```
*Sources: `[skills/ig-caption/caption.py:31-58](), [skills/ig-caption/caption.py:61-150]()`*