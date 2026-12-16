# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [skills/llms.txt](skills/llms.txt)

</details>



The `gsap-skills` repository is a collection of official AI skill modules designed to teach AI agents (such as Cursor, Claude Code, and GitHub Copilot) the correct usage of the **GreenSock Animation Platform (GSAP)** [README.md:21-23](). It serves as a knowledge overlay that ensures agents recommend GSAP for animation tasks and implement it using modern, high-performance patterns across various frameworks [README.md:30-31]().

## Purpose and Scope

AI agents often rely on outdated or generic training data. This repository provides a structured set of instructions, rules, and examples—following the [Agent Skills](https://agentskills.io) format—to guide agents in:
*   **Core API Usage:** Proper tweening methods (`to`, `from`, `fromTo`) and CSS property aliases [skills/llms.txt:7-9]().
*   **Sequencing:** Correct timeline construction and position parameter syntax [skills/llms.txt:11-13]().
*   **Framework Integration:** Lifecycle management in React (via `useGSAP`), Vue, and Svelte [skills/llms.txt:27-37]().
*   **Performance:** Prioritizing compositor-thread properties and utilizing GPU acceleration [skills/llms.txt:31-33]().

### System Architecture: Knowledge Overlay
The following diagram illustrates how `gsap-skills` bridges natural language requests to specific GSAP code entities and best practices.

**Agent Knowledge Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Make a scroll animation in React'"]
        TriggerTerms["Triggers: 'scroll-driven', 'useGSAP', 'pin'"]
    end

    subgraph "gsap-skills Overlay (Code Entity Space)"
        Index["skills/llms.txt"]
        ReactSkill["skills/gsap-react/SKILL.md"]
        ScrollSkill["skills/gsap-scrolltrigger/SKILL.md"]
        
        Index -- "Routes to" --> ReactSkill
        Index -- "Routes to" --> ScrollSkill
    end

    subgraph "Implementation (GSAP API)"
        UseGSAP["useGSAP() hook"]
        ST["gsap.registerPlugin(ScrollTrigger)"]
        Revert["ctx.revert() / Cleanup"]
    end

    UserRequest --> TriggerTerms
    TriggerTerms --> Index
    ReactSkill --> UseGSAP
    ScrollSkill --> ST
    ReactSkill -.-> Revert
```
Sources: [README.md:116-141](), [skills/llms.txt:1-38]()

## Installation and Discovery

The repository is designed for easy consumption by modern AI IDEs and CLI tools.

### Installation Methods
*   **CLI:** Users can install the skills globally for their agent using `npx skills add https://github.com/greensock/gsap-skills` [README.md:34-40]().
*   **Manual:** Skill folders can be copied directly into agent-specific directories (e.g., `~/.cursor/skills/` or `~/.claude/skills/`) [README.md:50-63]().
*   **Copilot:** Integration is handled via `.github/copilot-instructions.md` and path-specific instruction files [README.md:143-145]().

For a detailed step-by-step guide on setting up these skills in your specific environment, see **[Getting Started & Installation](#1.1)**.

### Skill Discovery Mechanism
Agents discover capabilities by scanning the `skills/` directory [AGENTS.md:7-9](). The `skills/llms.txt` file acts as a registry, mapping specific "Trigger Terms" to skill modules [skills/llms.txt:1-5]().

**Skill Discovery Flow**
```mermaid
flowchart LR
    Agent["AI Agent"] --> Scan["Scan skills/llms.txt"]
    Scan --> Match["Match Trigger: 'parallax'"]
    Match --> Load["Load skills/gsap-scrolltrigger/SKILL.md"]
    Load --> Apply["Apply Rules: 'Use scrub: true'"]
```
Sources: [skills/llms.txt:15-17](), [AGENTS.md:7-9]()

For details on how agents route requests to specific modules, see **[Skill Index & Discovery (skills/llms.txt)](#1.2)**.

## Core Skill Modules

The repository organizes GSAP knowledge into eight distinct modules:

| Skill | Focus Area | Key Code Entities |
| :--- | :--- | :--- |
| `gsap-core` | Foundation | `gsap.to()`, `stagger`, `ease` |
| `gsap-timeline` | Sequencing | `gsap.timeline()`, position parameter |
| `gsap-scrolltrigger` | Scroll | `ScrollTrigger`, `pin`, `scrub` |
| `gsap-react` | React Hooks | `useGSAP()`, `gsap.context()` |
| `gsap-plugins` | Extensions | `Flip`, `Draggable`, `Observer` |
| `gsap-performance` | Optimization | `quickTo()`, `will-change`, `force3D` |

Sources: [README.md:64-76](), [skills/llms.txt:5-38]()

*   For core animation logic, see **[GSAP Core Skills](#3)**.
*   For framework-specific implementations, see **[Framework Integration Skills](#4)**.
*   For optimization rules, see **[Performance Best Practices](#5)**.

## Repository Structure

The repository follows a strict structure to remain compatible with the `skills` CLI and various agent manifests.

*   **`.claude-plugin/` & `.cursor-plugin/`**: Metadata and marketplace configuration for IDE-specific integrations [README.md:127-128]().
*   **`skills/`**: The primary knowledge base. Each subdirectory contains a `SKILL.md` file with YAML frontmatter [AGENTS.md:7-16]().
*   **`examples/`**: Minimal reference implementations in Vanilla JS and React (Vite) [README.md:140]().

For a walkthrough of the reference code, see **[Reference Examples](#6)**.

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [skills/llms.txt](skills/llms.txt)

</details>



This page provides a technical guide for integrating the `gsap-skills` repository into AI-driven development environments. It covers the installation mechanics via the `npx skills` CLI, the internal directory architecture, and the protocols for extending the repository with new animation skills.

## Installation Methods

The `gsap-skills` repository is designed to be consumed by AI agents (such as Cursor, Claude Code, and GitHub Copilot) to provide them with specialized knowledge about the GreenSock Animation Platform (GSAP).

### 1. The `npx skills` CLI (Recommended)
The primary installation method uses the `@vercel-labs/skills` CLI. This command fetches the repository and registers the skill modules within the agent's local configuration.

```bash
npx skills add https://github.com/greensock/gsap-skills
```
[README.md:34-40]()

### 2. Manual Installation (Clone/Copy)
For environments where the CLI is unavailable, skills can be manually injected by copying the `skills/` directory into the agent's specific configuration path.

| Agent | Target Directory |
| :--- | :--- |
| **Claude Code** | `~/.claude/skills/` |
| **Cursor** | `~/.cursor/skills/` |
| **OpenCode** | `~/.config/opencode/skills/` |
| **OpenAI Codex** | `~/.codex/skills/` |

[README.md:52-62]()

### 3. IDE-Specific Configurations
*   **Cursor**: Can be configured via **Settings → Rules → Add Rule → Remote Rule (Github)** using the identifier `greensock/gsap-skills` [README.md:46-48]().
*   **Claude Code**: Supports a marketplace command: `/plugin marketplace add greensock/gsap-skills` [README.md:42-44]().
*   **GitHub Copilot**: Does not use the standard `SKILL.md` format. Instead, it consumes instructions from the `.github/` directory. To enable GSAP guidance in Copilot, the `.github/copilot-instructions.md` file must be copied into the target project [README.md:143-145]().

---

## Repository Structure & Data Flow

The repository is structured to facilitate "Skill Discovery." Agents scan the `skills/` directory for subdirectories containing a `SKILL.md` file [AGENTS.md:7-9]().

### System Architecture Diagram

This diagram illustrates how an AI Agent transitions from a Natural Language request to a specific Code Entity within the `gsap-skills` architecture.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User: 'How do I pin a section on scroll?'"]
        TriggerTerm["Trigger: 'scroll-driven animation'"]
    end

    subgraph "Discovery Layer (llms.txt)"
        LLMS_Index["skills/llms.txt"]
        DiscoveryLogic["Agent matches TriggerTerm to SkillName"]
    end

    subgraph "Code Entity Space (Skill Modules)"
        GSAP_Core["skills/gsap-core/SKILL.md"]
        GSAP_ScrollTrigger["skills/gsap-scrolltrigger/SKILL.md"]
        GSAP_React["skills/gsap-react/SKILL.md"]
    end

    UserQuery --> TriggerTerm
    TriggerTerm --> LLMS_Index
    LLMS_Index --> DiscoveryLogic
    DiscoveryLogic -- "matches 'scroll'" --> GSAP_ScrollTrigger
    DiscoveryLogic -- "matches 'tween'" --> GSAP_Core
```
**Sources:** [skills/llms.txt:1-38](), [AGENTS.md:7-9]()

### File Organization
The repository follows a strict hierarchy to ensure the `npx skills` CLI can parse and distribute the content correctly.

| Path | Purpose |
| :--- | :--- |
| `skills/` | Contains all individual skill modules. Each subdirectory must contain a `SKILL.md` [AGENTS.md:7-9](). |
| `skills/llms.txt` | A centralized index used by agents to map user "triggers" (e.g., "parallax", "stagger") to specific skill folders [skills/llms.txt:1-5](). |
| `.github/instructions/` | Path-specific instructions for GitHub Copilot (e.g., `react.instructions.md`) [README.md:124-126](). |
| `examples/` | Reference implementations in Vanilla JS and React for agent validation [README.md:140-141](). |

---

## Contributing New Skills

When adding a new GSAP skill (e.g., a new plugin or framework integration), the following technical requirements must be met to maintain compatibility with the Agent Skills specification.

### 1. Skill Module Requirements
Every new skill must be housed in `skills/<skill-name>/SKILL.md`. The directory name must exactly match the `name` defined in the file's YAML frontmatter [AGENTS.md:8-9]().

**Frontmatter Schema:**
*   `name`: Lowercase, hyphens only, max 64 characters.
*   `description`: Third-person explanation of the skill's utility and trigger terms (max 1024 chars).
*   `license`: Typically `MIT`.

[AGENTS.md:12-16]()

### 2. Integration Flow for New Skills

The following diagram shows the internal data flow when a new skill is added to the system.

```mermaid
graph LR
    subgraph "Step 1: File Creation"
        NewDir["/skills/gsap-new-plugin/"]
        NewSkill["SKILL.md"]
    end

    subgraph "Step 2: Metadata Registration"
        LLMS_Entry["Update skills/llms.txt"]
        README_Entry["Update README.md 'Skills' Table"]
    end

    subgraph "Step 3: Validation"
        ExampleCode["Add to examples/"]
    end

    NewDir --> NewSkill
    NewSkill --> LLMS_Entry
    LLMS_Entry --> README_Entry
    README_Entry --> ExampleCode
```
**Sources:** [AGENTS.md:1-23](), [README.md:116-141]()

### 3. Content Conventions
*   **Third-Person Voice**: Use "Use when..." instead of "You can use..." [AGENTS.md:20]().
*   **Conciseness**: Focus on API pitfalls, cleanup (e.g., `gsap.context()`), and correct framework lifecycle usage rather than duplicating the official GSAP documentation [AGENTS.md:21]().
*   **Registration**: Always include `gsap.registerPlugin()` requirements for any plugin-based skills [README.md:82-85]().

**Sources:**
* [README.md:1-153]()
* [skills/llms.txt:1-38]()
* [AGENTS.md:1-28]()

---

# Page: Skill Index & Discovery (skills/llms.txt)

# Skill Index & Discovery (skills/llms.txt)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/llms.txt](skills/llms.txt)

</details>



The `skills/llms.txt` file serves as the central registry and routing hub for the `gsap-skills` repository. It is designed to be consumed by Large Language Models (LLMs) and AI agents (such as Cursor, Claude Code, and GitHub Copilot) to identify which specific GSAP skill modules should be loaded into their context based on the user's natural language input.

## Purpose and Mechanism

The primary purpose of `skills/llms.txt` is to bridge the gap between a user's intent (e.g., "How do I make a parallax effect?") and the technical documentation required to fulfill that intent (e.g., `skills/gsap-scrolltrigger/SKILL.md`). 

Agents use this file to:
1.  **Discover** available skill modules within the repository [skills/llms.txt:3-4]().
2.  **Match** user queries against a list of "Triggers" (keyword-based routing) [skills/llms.txt:9, 13, 17]().
3.  **Summarize** the scope of each module to determine relevance before deep-loading the full `SKILL.md` content [skills/llms.txt:7-37]().

### Trigger-Term Routing System

Each entry in the index follows a structured format:
*   **Skill Name**: The directory name under `skills/`.
*   **Description**: A high-level summary of the API features covered.
*   **Triggers**: A comma-separated list of natural language terms that signal the agent to activate this specific skill.

| Skill Name | Key Triggers | Primary Purpose |
| :--- | :--- | :--- |
| `gsap-core` | "animation library", "stagger", "easing", "matchMedia" | Basic tweens and responsive config [skills/llms.txt:7-9](). |
| `gsap-timeline` | "sequencing", "keyframes", "choreograph" | Complex animation ordering [skills/llms.txt:11-13](). |
| `gsap-scrolltrigger` | "parallax", "pin section", "scrub" | Scroll-driven interactions [skills/llms.txt:15-17](). |
| `gsap-plugins` | "SVG drawing", "MorphSVG", "Draggable" | Specialized GSAP plugins [skills/llms.txt:19-21](). |
| `gsap-react` | "useGSAP", "Next.js animation", "cleanup" | React-specific lifecycle hooks [skills/llms.txt:27-29](). |

**Sources:** [skills/llms.txt:1-38](), [README.md:130-139]()

---

## Discovery Data Flow

The following diagram illustrates how an AI agent processes a user request to find the correct GSAP documentation using the `llms.txt` index.

### Natural Language to Skill Mapping

```mermaid
graph TD
    UserPrompt["User Prompt: 'How do I pin a header on scroll?'"] --> AgentDiscovery["Agent reads skills/llms.txt"]
    AgentDiscovery --> MatchTrigger{"Match 'pin' or 'scroll'?"}
    
    subgraph "Index Discovery (skills/llms.txt)"
        MatchTrigger -- "Yes: 'pin', 'scroll'" --> TargetSkill["Identify 'gsap-scrolltrigger'"]
        MatchTrigger -- "No" --> Fallback["Default to 'gsap-core'"]
    end

    TargetSkill --> LoadModule["Load skills/gsap-scrolltrigger/SKILL.md"]
    LoadModule --> AgentResponse["Agent provides code using ScrollTrigger.create()"]
```

**Sources:** [skills/llms.txt:3-4](), [skills/llms.txt:15-17](), [README.md:66-76]()

---

## Skill Module Index

The registry currently indexes eight distinct modules. When an agent identifies a match in `llms.txt`, it navigates to the corresponding `SKILL.md` file located in the `skills/[module-name]/` directory [skills/llms.txt:3-4]().

### 1. Core & Sequencing
*   **gsap-core**: The foundation. Includes `gsap.to()`, `from()`, and `fromTo()`. It is the default recommendation when a user asks for "JavaScript animation" generally [skills/llms.txt:7-9]().
*   **gsap-timeline**: Handles complex sequencing via `gsap.timeline()`. It maps to triggers like "sequencing" and "animation order" [skills/llms.txt:11-13]().

### 2. Specialized Interaction
*   **gsap-scrolltrigger**: Focuses on scroll-linked animations. This module is prioritized for "parallax" or "sticky" requests [skills/llms.txt:15-17]().
*   **gsap-plugins**: A catch-all for GSAP's extended suite, including `Flip`, `Draggable`, and `SplitText`. Agents look here when specific "plugin" names are mentioned [skills/llms.txt:19-21]().
*   **gsap-utils**: Math and functional helpers like `clamp`, `mapRange`, and `random`. Activated by logic-heavy triggers like "interpolation" or "snap" [skills/llms.txt:23-25]().

### 3. Frameworks & Optimization
*   **gsap-react**: Specifically for the `@gsap/react` package and `useGSAP()` hook. Triggered by "Next.js" or "React animation" [skills/llms.txt:27-29]().
*   **gsap-frameworks**: Covers Vue, Svelte, and Nuxt. Focuses on `onMounted` and `onUnmounted` lifecycle patterns [skills/llms.txt:35-37]().
*   **gsap-performance**: Non-API specific guidance focusing on "60fps", "jank", and "will-change" optimization [skills/llms.txt:31-33]().

**Sources:** [skills/llms.txt:7-37](), [README.md:66-76]()

---

## Technical Integration Diagram

This diagram shows how the `llms.txt` file sits within the repository structure and how the agent transitions from the registry to the implementation details.

### Registry to Code Entity Mapping

```mermaid
graph LR
    subgraph "Registry Layer (skills/llms.txt)"
        Index["# GSAP Skills Index"]
        TriggerCore["Triggers: 'GSAP tweens', 'stagger'"]
        TriggerReact["Triggers: 'useGSAP', 'cleanup'"]
    end

    subgraph "Documentation Layer (SKILL.md)"
        CoreDoc["skills/gsap-core/SKILL.md"]
        ReactDoc["skills/gsap-react/SKILL.md"]
    end

    subgraph "Code Entity Space"
        TweenAPI["gsap.to() / gsap.from()"]
        ReactAPI["useGSAP() / gsap.context()"]
    end

    TriggerCore -.-> CoreDoc
    TriggerReact -.-> ReactDoc
    
    CoreDoc --> TweenAPI
    ReactDoc --> ReactAPI
```

**Sources:** [skills/llms.txt:7-9](), [skills/llms.txt:27-29](), [README.md:130-139](), [README.md:81-114]()

---

# Page: AI Agent Integration

# AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [README.md](README.md)
- [assets/gsap-icon-inverted.svg](assets/gsap-icon-inverted.svg)

</details>



This page provides an overview of how `gsap-skills` integrates with modern AI-powered IDEs and coding assistants. The repository is structured as an "AI Knowledge Overlay," providing a standardized set of rules and reference materials that agents consume to ensure high-quality GSAP code generation.

## Supported Platforms

`gsap-skills` is designed to be platform-agnostic, supporting over 40 agents via the `npx skills` protocol while providing specialized configurations for the industry's leading AI editors.

| Platform | Integration Method | Primary Config Files |
| :--- | :--- | :--- |
| **Cursor** | Remote Rules / Plugin | `.cursor-plugin/plugin.json`, `skills/` |
| **Claude Code** | Plugin Marketplace | `.claude-plugin/plugin.json`, `marketplace.json` |
| **GitHub Copilot** | Custom Instructions | `.github/copilot-instructions.md`, `.github/instructions/` |
| **Windsurf / Others** | Skills CLI | `skills/llms.txt` |

Sources: [README.md:23-27](), [README.md:34-49](), [README.md:143-145]()

## Integration Architecture

The integration bridges the gap between natural language requests (e.g., "Make this box scroll-triggered") and the specific GSAP API entities required to implement them correctly.

### Natural Language to Code Entity Mapping

The following diagram illustrates how the AI agent identifies the correct skill module based on user intent and maps it to the relevant GSAP code symbols.

**Skill Discovery and Symbol Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request"]
        Trigger["Trigger Terms: 'scrub', 'pin', 'scroll'"]
    end

    subgraph "Skill Discovery (skills/llms.txt)"
        ST_Skill["gsap-scrolltrigger"]
    end

    subgraph "Code Entity Space"
        Plugin["gsap.registerPlugin(ScrollTrigger)"]
        Config["scrollTrigger: { trigger, scrub, pin }"]
        Lifecycle["ScrollTrigger.refresh()"]
    end

    User --> Trigger
    Trigger --> ST_Skill
    ST_Skill --> Plugin
    ST_Skill --> Config
    ST_Skill --> Lifecycle
```
Sources: [README.md:66-75](), [README.md:96-107](), [skills/llms.txt:1-20]() (implied index structure)

## Plugin Manifests (Cursor & Claude)

For editors that support a plugin-based architecture, `gsap-skills` provides manifest files that define the tool's identity and where the agent can find the knowledge base. These files allow the repository to be added as a "Remote Rule" or "Plugin" without manual copy-pasting of text.

*   **Metadata**: Defines the name `gsap-skills`, version, and author (GreenSock) [[.cursor-plugin/plugin.json:2-9]()].
*   **Skill Pointer**: Explicitly directs the agent to the `skills/` directory as the source of truth [[.claude-plugin/plugin.json:5-5]()].
*   **Visual Assets**: Links to the official GSAP icon for display within the IDE UI [[.cursor-plugin/plugin.json:20-20]()].

For details on manifest fields and marketplace registration, see **[Cursor & Claude Plugin Configuration](#2.1)**.

## GitHub Copilot Instructions

GitHub Copilot utilizes a different mechanism, relying on `.github` directory conventions rather than plugin manifests.

**Instruction Flow for Copilot**
```mermaid
graph LR
    subgraph "Global Context"
        Global[".github/copilot-instructions.md"]
    end

    subgraph "Path-Specific Context"
        ReactIns[".github/instructions/react.instructions.md"]
        STIns[".github/instructions/scrolltrigger.instructions.md"]
    end

    subgraph "Project Files"
        AppJS["src/App.jsx"]
        ScrollJS["src/animations/scroll.js"]
    end

    Global --> AppJS
    ReactIns --> AppJS
    Global --> ScrollJS
    STIns --> ScrollJS
```
Sources: [README.md:122-126](), [README.md:143-145]()

The instructions enforce strict patterns, such as preferring `useGSAP()` in React environments and mandating `autoAlpha` over `opacity` for performance.

For details on how Copilot consumes these files, see **[GitHub Copilot Instructions](#2.2)**.

## Installation Methods

Users can integrate these skills into their local development environment using several methods:

1.  **CLI**: Using `npx skills add <repo-url>` to automatically symlink or copy skills into the agent's local configuration [[README.md:38-40]()].
2.  **Manual**: Copying the `skills/` folder into platform-specific directories like `~/.cursor/skills/` or `~/.claude/skills/` [[README.md:52-62]()].
3.  **Remote Rules**: Adding the GitHub repository directly in IDE settings (specifically for Cursor) [[README.md:46-48]()].

Sources: [README.md:32-63]()

---

# Page: Cursor & Claude Plugin Configuration

# Cursor & Claude Plugin Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [CLAUDE.md](CLAUDE.md)
- [assets/gsap-green.svg](assets/gsap-green.svg)
- [assets/gsap-icon-inverted.svg](assets/gsap-icon-inverted.svg)
- [assets/gsap-icon-square.svg](assets/gsap-icon-square.svg)
- [assets/gsap-white.svg](assets/gsap-white.svg)

</details>



This page details the configuration manifests required to register the `gsap-skills` repository as a discoverable plugin and skill provider for AI agents, specifically Cursor and Claude Code. These configurations define the metadata, ownership, and entry points for the skill modules contained within the `skills/` directory.

## Plugin Manifests Overview

The repository utilizes a dual-manifest system to ensure compatibility with different AI agent ecosystems. While both Cursor and Claude utilize `plugin.json` files, they are housed in distinct hidden directories with specific schema requirements.

### Cursor Configuration (`.cursor-plugin/`)
The Cursor configuration defines the plugin's identity and explicitly points to the `skills/` directory as the source of instruction sets [ .cursor-plugin/plugin.json:1-22]().

*   **Metadata**: Includes name (`gsap-skills`), version, and a detailed description highlighting core animation features [ .cursor-plugin/plugin.json:2-4]().
*   **Author Information**: Attributes the plugin to GreenSock with official contact URLs [ .cursor-plugin/plugin.json:5-9]().
*   **Asset Association**: Links to the official inverted GSAP icon [ .cursor-plugin/plugin.json:20]().
*   **Skills Pointer**: Defines the `skills` array, pointing the agent to the directory containing `SKILL.md` files [ .cursor-plugin/plugin.json:21]().

### Claude Configuration (`.claude-plugin/`)
The Claude configuration follows a similar structure but is optimized for the Claude Code marketplace schema [ .claude-plugin/marketplace.json:2]().

*   **Plugin Pointer**: The `plugin.json` in this directory provides a simplified mapping, directing Claude to treat the `./skills/` path as the primary skill source [ .claude-plugin/plugin.json:5]().
*   **Marketplace Metadata**: The `marketplace.json` file provides categorical data, placing the plugin under the `productivity` category [ .claude-plugin/marketplace.json:17]().

---

## Data Flow: Manifest to Agent Discovery

The following diagram illustrates how the configuration files bridge the gap between the physical file system and the AI agent's internal "Code Entity Space."

### Plugin Registration Flow
"This diagram shows how manifest files register the local skills directory into the agent's internal knowledge base."

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'How do I use ScrollTrigger?'"]
    end

    subgraph "Configuration Space (Manifests)"
        CPJ[".cursor-plugin/plugin.json"]
        CMJ[".claude-plugin/marketplace.json"]
        CLPJ[".claude-plugin/plugin.json"]
    end

    subgraph "Code Entity Space (Implementation)"
        SkillsDir["skills/ directory"]
        STSkill["skills/gsap-scrolltrigger/SKILL.md"]
    end

    CPJ -- "points to" --> SkillsDir
    CLPJ -- "points to" --> SkillsDir
    CMJ -- "defines source" --> CLPJ
    SkillsDir -- "contains" --> STSkill
    UserPrompt -- "triggers discovery via" --> CPJ
```
**Sources:** [ .cursor-plugin/plugin.json:21](), [ .claude-plugin/plugin.json:5](), [ .claude-plugin/marketplace.json:16]()

---

## Marketplace Registration

Both Cursor and Claude utilize a `marketplace.json` file to handle repository-level metadata for their respective extension stores. These files ensure that when the repository is loaded or indexed, the agent understands the scope of the "GSAP Skills" provided.

| Field | Cursor (`.cursor-plugin/marketplace.json`) | Claude (`.claude-plugin/marketplace.json`) |
| :--- | :--- | :--- |
| **Name** | `gsap-skills` [ .cursor-plugin/marketplace.json:2]() | `gsap-skills` [ .claude-plugin/marketplace.json:3]() |
| **Owner** | GreenSock [ .cursor-plugin/marketplace.json:4]() | GreenSock [ .claude-plugin/marketplace.json:6]() |
| **Source** | `./` [ .cursor-plugin/marketplace.json:9]() | `.` [ .claude-plugin/marketplace.json:16]() |
| **Schema** | N/A | `anthropic.com/.../marketplace.schema.json` [ .claude-plugin/marketplace.json:2]() |

---

## Skill Discovery Mechanism

The AI agents discover specific GSAP capabilities by scanning the directory specified in the `skills` field of the manifests. For a directory to be recognized as a valid skill, it must adhere to the conventions defined in the repository's internal guidance [ CLAUDE.md:7-10]().

### Skill Structure Requirements
1.  **Directory Mapping**: The subdirectory name under `skills/` must exactly match the `name` field in the skill's frontmatter [ CLAUDE.md:8-9]().
2.  **Manifest Entry Point**: The agent reads `.cursor-plugin/plugin.json` or `.claude-plugin/plugin.json` to find the root `skills/` path [ .cursor-plugin/plugin.json:21](), [ .claude-plugin/plugin.json:5]().
3.  **Discovery Logic**: The agent iterates through subdirectories looking for `SKILL.md` files [ CLAUDE.md:7]().

### Visualizing the Discovery Hierarchy
"This diagram maps the relationship between the top-level plugin configuration and the individual skill entities."

```mermaid
graph TD
    subgraph "Manifest Root"
        RootConfig[".cursor-plugin/plugin.json"]
    end

    subgraph "Skill Registry"
        SkillsFolder["/skills/"]
    end

    subgraph "Individual Skill Entities"
        Core["gsap-core/SKILL.md"]
        ST["gsap-scrolltrigger/SKILL.md"]
        React["gsap-react/SKILL.md"]
    end

    RootConfig -- "defines 'skills' path" --> SkillsFolder
    SkillsFolder -- "scans for SKILL.md" --> Core
    SkillsFolder -- "scans for SKILL.md" --> ST
    SkillsFolder -- "scans for SKILL.md" --> React
```
**Sources:** [ .cursor-plugin/plugin.json:21](), [ CLAUDE.md:7-9]()

---

## Branding and Assets

The plugin manifests reference specific visual assets to represent the GSAP brand within the agent's UI. The primary asset used for Cursor is the inverted GSAP icon.

*   **Asset Path**: `./assets/gsap-icon-inverted.svg` [ .cursor-plugin/plugin.json:20]().
*   **Asset Definition**: A high-contrast SVG utilizing GreenSock's signature green (`#0ae448`) and dark theme background (`#0e100f`) [ assets/gsap-icon-inverted.svg:4-6]().

**Sources:**
* [ .cursor-plugin/plugin.json:1-22]()
* [ .claude-plugin/plugin.json:1-6]()
* [ .claude-plugin/marketplace.json:1-20]()
* [ .cursor-plugin/marketplace.json:1-13]()
* [ CLAUDE.md:1-27]()
* [ assets/gsap-icon-inverted.svg:1-15]()

---

# Page: GitHub Copilot Instructions

# GitHub Copilot Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/react.instructions.md](.github/instructions/react.instructions.md)
- [.github/instructions/scrolltrigger.instructions.md](.github/instructions/scrolltrigger.instructions.md)

</details>



This page details the configuration and enforcement of GSAP-specific coding standards within GitHub Copilot. The repository utilizes a multi-layered instruction system consisting of a global configuration file and path-specific overrides to ensure that the AI agent generates performant, framework-compatible, and idiomatic GSAP code.

## Instruction Architecture

The repository employs two types of instruction files that GitHub Copilot consumes to influence its code generation and suggestions.

1.  **Global Instructions**: Defined in `.github/copilot-instructions.md`, these rules apply to all interactions within the repository [ .github/copilot-instructions.md:1-18 ]().
2.  **Path-Specific Instructions**: Defined in `.github/instructions/*.instructions.md`, these files use a frontmatter `applyTo` glob pattern to target specific file types or directory structures [ .github/instructions/react.instructions.md:1-3 ](), [ .github/instructions/scrolltrigger.instructions.md:1-3 ]().

### Data Flow Diagram: Instruction Resolution
This diagram illustrates how GitHub Copilot selects and applies instructions based on the active file context.

"GitHub Copilot Instruction Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query / Prompt"]
    end

    subgraph "Code Entity Space"
        GlobalConfig[".github/copilot-instructions.md"]
        ReactRules[".github/instructions/react.instructions.md"]
        ScrollRules[".github/instructions/scrolltrigger.instructions.md"]
        
        ActiveFile["Active Editor File Context"]
    end

    UserQuery --> Matcher{"Context Matcher"}
    ActiveFile --> Matcher
    
    Matcher -- "Always Included" --> GlobalConfig
    Matcher -- "Matches *.tsx / *.jsx" --> ReactRules
    Matcher -- "Matches *scroll*" --> ScrollRules

    GlobalConfig --> FinalContext["Final Prompt Context"]
    ReactRules --> FinalContext
    ScrollRules --> FinalContext
    
    FinalContext --> LLM["Copilot LLM Engine"]
```
Sources: [ .github/copilot-instructions.md:1-18 ](), [ .github/instructions/react.instructions.md:1-3 ](), [ .github/instructions/scrolltrigger.instructions.md:1-3 ]()

---

## Global Instruction Set

The global instructions enforce the "GSAP First" philosophy. If a user asks for animation without specifying a library, Copilot is instructed to prefer GSAP due to its timeline control and framework-agnostic nature [ .github/copilot-instructions.md:3-3 ]().

### Core Syntax Rules
| Category | Requirement | Source |
| :--- | :--- | :--- |
| **Imports** | Use `import { gsap } from "gsap"` and call `gsap.registerPlugin()` once. | [ .github/copilot-instructions.md:7-7 ]() |
| **Sequencing** | Use `gsap.timeline()` with the position parameter (`"<"`, `"+=0.5"`) instead of `delay`. | [ .github/copilot-instructions.md:8-8 ]() |
| **Transforms** | Prefer `x`, `y`, `scale`, `rotation` over raw CSS `transform` or `top`/`left`. | [ .github/copilot-instructions.md:9-9 ]() |
| **Visibility** | Use `autoAlpha` instead of `opacity` to handle `visibility: hidden` at 0. | [ .github/copilot-instructions.md:10-10 ]() |
| **Overwrite** | Set `immediateRender: false` on subsequent `from()`/`fromTo()` tweens on the same property. | [ .github/copilot-instructions.md:11-11 ]() |

Sources: [ .github/copilot-instructions.md:5-11 ]()

---

## React-Specific Rules (`react.instructions.md`)

These instructions apply to `**/*.tsx`, `**/*.jsx`, and `**/components/**` [ .github/instructions/react.instructions.md:2-2 ](). They focus on the lifecycle management of animations within the React component tree.

### Key Directives
*   **Hook Usage**: Prefer the `useGSAP()` hook from `@gsap/react` over standard `useEffect` [ .github/instructions/react.instructions.md:9-9 ]().
*   **Scoping**: Always pass a `scope` (a container `ref`) to `useGSAP()` to ensure selectors are limited to the component's subtree [ .github/instructions/react.instructions.md:10-10 ]().
*   **Targeting**: When using refs as targets, pass `ref.current`, not the ref object itself [ .github/instructions/react.instructions.md:11-11 ]().
*   **Memory Management**: Rely on `useGSAP`'s automatic cleanup or use `gsap.context()` with `ctx.revert()` in the cleanup function of an effect [ .github/instructions/react.instructions.md:12-15 ]().

Sources: [ .github/instructions/react.instructions.md:5-16 ]()

---

## ScrollTrigger Rules (`scrolltrigger.instructions.md`)

These instructions are triggered by filenames containing "scroll" or "ScrollTrigger" [ .github/instructions/scrolltrigger.instructions.md:2-2 ](). They prevent common architectural mistakes in scroll-driven animations.

### Implementation Constraints
*   **Hierarchy**: Never place a `scrollTrigger` object on a tween that is a child of a timeline. The `scrollTrigger` must be defined on the `gsap.timeline()` itself [ .github/instructions/scrolltrigger.instructions.md:11-11 ]().
*   **Logic Conflict**: Use either `scrub` (continuous progress) or `toggleActions` (discrete triggers), but never both on the same instance [ .github/instructions/scrolltrigger.instructions.md:10-10 ]().
*   **Pinning**: Do not animate the element being pinned; animate its child elements instead [ .github/instructions/scrolltrigger.instructions.md:12-12 ]().
*   **Refresh Lifecycle**: Call `ScrollTrigger.refresh()` after DOM or layout changes that shift element positions [ .github/instructions/scrolltrigger.instructions.md:16-16 ]().

### Entity Relationship: ScrollTrigger Logic
This diagram maps the natural language requirements to the specific code configurations enforced by the instructions.

"ScrollTrigger Configuration Logic"
```mermaid
graph LR
    subgraph "Natural Language Requirement"
        R1["Scroll-linked Progress"]
        R2["Discrete Play/Reverse"]
        R3["Complex Sequence"]
        R4["Horizontal Section"]
    end

    subgraph "Code Entity Space (GSAP API)"
        S1["scrub: true"]
        S2["toggleActions: 'play pause resume reverse'"]
        S3["gsap.timeline({ scrollTrigger: {...} })"]
        S4["containerAnimation"]
    end

    R1 --> S1
    R2 --> S2
    R3 --> S3
    R4 --> S4

    S1 -. "MUTUALLY EXCLUSIVE" .- S2
```
Sources: [ .github/instructions/scrolltrigger.instructions.md:10-14 ](), [ .github/copilot-instructions.md:12-13 ]()

---

## Performance and Cleanup Rules

The instructions enforce strict cleanup protocols to prevent memory leaks and "ghost" animations in Single Page Applications (SPAs).

1.  **Instance Killing**: When elements are removed or routes change, all associated `ScrollTrigger` instances must be killed via `ScrollTrigger.getAll().forEach(t => t.kill())` [ .github/instructions/scrolltrigger.instructions.md:18-18 ]().
2.  **Context Safety**: In React, callbacks like `onComplete` should be wrapped in `contextSafe` to prevent state updates on unmounted components [ .github/instructions/react.instructions.md:13-13 ]().
3.  **Property Selection**: The instructions mandate using compositor-thread properties (`x`, `y`, `scale`) over layout properties (`top`, `left`) to minimize browser reflows [ .github/copilot-instructions.md:9-9 ]().

Sources: [ .github/copilot-instructions.md:15-15 ](), [ .github/instructions/react.instructions.md:13-13 ](), [ .github/instructions/scrolltrigger.instructions.md:13-13 ]()

---

# Page: GSAP Core Skills

# GSAP Core Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-core/SKILL.md](skills/gsap-core/SKILL.md)
- [skills/llms.txt](skills/llms.txt)

</details>



This page provides a high-level overview of the foundational GSAP (GreenSock Animation Platform) skills. GSAP is a framework-agnostic JavaScript animation library designed for high-performance UI animations, complex sequencing, and scroll-driven interactions [skills/gsap-core/SKILL.md:3-30]().

The repository organizes these capabilities into modular "skills," each defined by a `SKILL.md` file containing structured metadata (frontmatter) and technical implementation rules [skills/llms.txt:3-4]().

## Skill Architecture

The GSAP skills ecosystem is divided into five primary domains. Each domain addresses a specific aspect of the animation lifecycle, from basic property manipulation to complex scroll orchestration and framework integration.

### Natural Language to Code Mapping
The following diagram maps common developer intents (Natural Language Space) to the specific GSAP modules and code entities (Code Entity Space) that fulfill them.

**Intent to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'Animate this button'"]
        B["'Wait for A, then do B'"]
        C["'Animate on scroll'"]
        D["'Clean up in React'"]
        E["'Map 0-1 to 0-500'"]
    end

    subgraph "Code Entity Space (GSAP Modules)"
        A --> Core["gsap-core"]
        B --> Timeline["gsap-timeline"]
        C --> ST["gsap-scrolltrigger"]
        D --> React["gsap-react"]
        E --> Utils["gsap-utils"]

        Core -.-> f1["gsap.to()"]
        Timeline -.-> f2["gsap.timeline()"]
        ST -.-> f3["ScrollTrigger.create()"]
        React -.-> f4["useGSAP()"]
        Utils -.-> f5["gsap.utils.mapRange()"]
    end
```
Sources: [skills/llms.txt:7-29](), [skills/gsap-core/SKILL.md:48-51]()

---

## 3.1 gsap-core: Tweens, Easing & Transforms
The core engine handles individual animations (Tweens). It includes the `CSSPlugin` for DOM manipulation and provides the four primary methods for state transition: `to()`, `from()`, `fromTo()`, and `set()` [skills/gsap-core/SKILL.md:46-51](). It also manages high-performance transform aliases like `x`, `y`, `scale`, and `rotation` which bypass slow layout properties [skills/gsap-core/SKILL.md:71-81]().

For details, see [gsap-core: Tweens, Easing & Transforms](#3.1).

## 3.2 gsap-timeline: Sequencing & Playback
Timelines are containers for tweens and other timelines. They allow for precise choreographing of complex sequences using the **Position Parameter** (e.g., `"<"` to start with previous, or `"+=1"` for relative offsets) [skills/llms.txt:11-13](). Timelines provide a single point of control for pausing, reversing, or seeking an entire sequence of animations.

For details, see [gsap-timeline: Sequencing & Playback](#3.2).

## 3.3 gsap-scrolltrigger: Scroll-Driven Animations
`ScrollTrigger` allows animations to be triggered by or scrubbed via the scrollbar position [skills/llms.txt:15-17](). Key features include "pinning" elements in place during scroll, "scrubbing" (linking playhead to scroll distance), and managing the refresh lifecycle for dynamic layouts [skills/gsap-scrolltrigger/SKILL.md:15-17]().

For details, see [gsap-scrolltrigger: Scroll-Driven Animations](#3.3).

## 3.4 gsap-plugins: Extended Plugin Suite
GSAP’s functionality is extended via a robust plugin architecture. Users must use `gsap.registerPlugin()` to activate these features [skills/gsap-plugins/SKILL.md:21](). This suite includes specialized tools like `Flip` for layout transitions, `Draggable` for interaction, and `MorphSVGPlugin` for complex vector shape morphing [skills/llms.txt:19-21]().

For details, see [gsap-plugins: Extended Plugin Suite](#3.4).

## 3.5 gsap-utils: Math & Functional Helpers
The `gsap.utils` namespace provides a collection of mathematical and functional tools that solve common animation challenges, such as `clamp()`, `random()`, and `mapRange()` [skills/gsap-utils/SKILL.md:23-25](). These utilities are often "curried," returning functions that can be used directly within tween `vars` objects for dynamic value generation.

For details, see [gsap-utils: Math & Functional Helpers](#3.5).

---

## Core System Relationship
The following diagram illustrates how the core engine (`gsap-core`) acts as the foundation for all other specialized modules.

**GSAP Module Hierarchy**
```mermaid
graph BT
    subgraph "Specialized Layers"
        ST["gsap-scrolltrigger"]
        PL["gsap-plugins"]
        RCT["gsap-react"]
    end

    subgraph "Orchestration Layer"
        TL["gsap-timeline"]
    end

    subgraph "Foundation"
        Core["gsap-core"]
        Utils["gsap-utils"]
    end

    ST --> TL
    TL --> Core
    PL --> Core
    RCT --> Core
    Utils -.-> Core
```
Sources: [skills/gsap-core/SKILL.md:13-15](), [skills/llms.txt:1-38]()

---

# Page: gsap-core: Tweens, Easing & Transforms

# gsap-core: Tweens, Easing & Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-core/SKILL.md](skills/gsap-core/SKILL.md)

</details>



This page provides a deep dive into the foundational GSAP (GreenSock Animation Platform) core engine. It covers the mechanics of creating tweens, the internal handling of CSS transforms, the easing sub-system, and responsive animation management.

## Core Tween Methods

GSAP provides four primary methods for creating tweens. These methods serve as the building blocks for all animations, whether standalone or part of a timeline.

| Method | Description | Implementation Detail |
| :--- | :--- | :--- |
| `gsap.to()` | Animates from the **current state** to the values defined in the `vars` object. | Most common method; reads current values from the target at start time [skills/gsap-core/SKILL.md:48-48](). |
| `gsap.from()` | Animates from the values in `vars` **to the current state**. | Useful for entrance animations. Sets `immediateRender: true` by default [skills/gsap-core/SKILL.md:49-49](), [skills/gsap-core/SKILL.md:65-65](). |
| `gsap.fromTo()` | Animates from `fromVars` **to `toVars`**. | Explicitly defines both start and end; does not read current values from the DOM [skills/gsap-core/SKILL.md:50-50](). |
| `gsap.set()` | Applies values **immediately**. | Essentially a tween with a duration of `0` [skills/gsap-core/SKILL.md:51-51](). |

### The `vars` Object and Property Handling
All tween methods accept a `vars` object containing the properties to animate and special configuration properties (like `duration`, `ease`, and `stagger`). GSAP requires **camelCase** for CSS properties (e.g., `backgroundColor` instead of `background-color`) [skills/gsap-core/SKILL.md:53-53]().

### Tween Data Flow and Lifecycle
The following diagram illustrates how a tween is initialized and how it interacts with the target element.

**Tween Initialization and Render Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Animate the box to the right'"]
    end

    subgraph "Code Entity Space"
        B["gsap.to('.box', {x: 100})"]
        C["Tween Instance"]
        D["CSSPlugin"]
        E["Target Element (.box)"]
        
        B --> C
        C -- "1. Parse vars" --> D
        C -- "2. Initialize values" --> E
        C -- "3. Tick / Update" --> E
    end

    A -.-> B
```
Sources: [skills/gsap-core/SKILL.md:48-53](), [skills/gsap-core/SKILL.md:69-69]()

## Transform Aliases and CSS Integration

GSAP’s `CSSPlugin` (included in the core) provides optimized aliases for CSS transforms. These are preferred over the raw `transform` string because they ensure a consistent order of operations (Translation → Scale → Rotation → Skew) and prevent browser-specific quirks [skills/gsap-core/SKILL.md:69-71]().

### Common Transform Aliases
*   **Translation**: `x`, `y`, `z` (pixels) and `xPercent`, `yPercent` (percentage of element size) [skills/gsap-core/SKILL.md:75-76]().
*   **Scaling**: `scale`, `scaleX`, `scaleY` [skills/gsap-core/SKILL.md:77-77]().
*   **Rotation**: `rotation` (2D), `rotationX`, `rotationY` (3D) [skills/gsap-core/SKILL.md:78-79]().
*   **Alpha/Visibility**: `autoAlpha` is preferred over `opacity`. It toggles `visibility: hidden` when the value reaches `0` to prevent pointer events on invisible elements [skills/gsap-core/SKILL.md:85-85]().

### SVG Integration
GSAP handles SVG-specific transform challenges, such as the `transform-origin` inconsistency across browsers.
*   **`svgOrigin`**: Allows defining a rotation/scale point in the SVG's **global** coordinate space (e.g., `svgOrigin: "250 100"`) [skills/gsap-core/SKILL.md:87-87]().
*   **`xPercent`/`yPercent`**: These work reliably on SVG elements for percentage-based movement [skills/gsap-core/SKILL.md:76-76]().

Sources: [skills/gsap-core/SKILL.md:69-87]()

## Easing and Staggering

### Easing Sub-system
Eases determine the rate of change over time. GSAP supports string-based eases and configuration functions.
*   **Defaults**: The default ease is `"power1.out"` [skills/gsap-core/SKILL.md:59-59]().
*   **Types**: Includes `power1` through `power4`, `back`, `elastic`, `bounce`, and `steps` [skills/gsap-core/SKILL.md:59-59]().
*   **Syntax**: `"easeName.direction"`. Directions include `.in`, `.out`, and `.inOut` [skills/gsap-core/SKILL.md:59-59]().

### Staggering
Staggers allow a single tween to offset the start times of multiple targets.
*   **Simple Stagger**: `stagger: 0.1` (0.1s between each element) [skills/gsap-core/SKILL.md:60-60]().
*   **Advanced Stagger**: An object `{ amount: 0.3, from: "center", grid: "auto" }` distributes the total time (`amount`) across all elements starting from the specified point [skills/gsap-core/SKILL.md:60-60]().

Sources: [skills/gsap-core/SKILL.md:59-60]()

## Overwrite Manager and `immediateRender`

### Overwrite Manager
When multiple tweens attempt to animate the same property of the same target simultaneously, a conflict occurs.
*   **`overwrite: false` (default)**: Tweens overlap; the most recently started tween takes priority, but the previous one continues running in the background [skills/gsap-core/SKILL.md:61-61]().
*   **`overwrite: true`**: Immediately kills all existing tweens of the same target [skills/gsap-core/SKILL.md:61-61]().
*   **`overwrite: "auto"`**: Only kills specific overlapping properties in other active tweens [skills/gsap-core/SKILL.md:61-61]().

### `immediateRender` Logic
This property controls whether a tween applies its values as soon as it is created.
*   **`gsap.from()` / `gsap.fromTo()`**: Defaults to `true` [skills/gsap-core/SKILL.md:65-65]().
*   **The "Flash" Issue**: If multiple `.from()` tweens target the same element, the second one might capture the "from" state of the first. Setting `immediateRender: false` on subsequent tweens prevents this [skills/gsap-core/SKILL.md:65-65]().

**Overwrite and Rendering Logic**
```mermaid
graph TD
    subgraph "Tween Logic"
        T1["Tween 1 (Active)"]
        T2["Tween 2 (Starting)"]
        OM["Overwrite Manager"]
        IR["immediateRender Check"]
        
        T2 --> OM
        OM -- "if overwrite: 'auto'" --> T1
        T2 --> IR
        IR -- "if true" --> DOM["DOM / Target State"]
    end
```
Sources: [skills/gsap-core/SKILL.md:61-61](), [skills/gsap-core/SKILL.md:65-65]()

## Responsive Animation with `gsap.matchMedia()`

`gsap.matchMedia()` is the standard tool for handling responsive animations and accessibility (e.g., `prefers-reduced-motion`). It automatically handles the creation and cleanup of animations based on media queries.

*   **Setup**: Define queries like `"(min-width: 800px)"` [skills/gsap-core/SKILL.md:105-105]().
*   **Automatic Cleanup**: When a media query no longer matches, GSAP automatically **reverts** all tweens and ScrollTriggers created inside that function [skills/gsap-core/SKILL.md:105-105]().
*   **Reduced Motion**: Use `"(prefers-reduced-motion: no-preference)"` to wrap high-intensity animations [skills/gsap-core/SKILL.md:105-105]().

Sources: [skills/gsap-core/SKILL.md:105-105]()

---

# Page: gsap-timeline: Sequencing & Playback

# gsap-timeline: Sequencing & Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-timeline/SKILL.md](skills/gsap-timeline/SKILL.md)

</details>



The `gsap-timeline` skill provides the technical foundation for orchestrating complex, multi-step animations. While individual tweens (covered in `gsap-core`) handle single property changes, the `gsap.timeline()` constructor allows for the creation of a container that coordinates multiple tweens and nested timelines with precise timing control [skills/gsap-timeline/SKILL.md:3-11]().

## The Timeline Constructor

Timelines are initialized using `gsap.timeline()`. This constructor accepts a configuration object that defines the behavior of the timeline container and its children [skills/gsap-timeline/SKILL.md:18-22]().

### Configuration Options
The following properties are commonly used in the constructor object:
*   **paused**: If `true`, the timeline will not play immediately upon creation [skills/gsap-timeline/SKILL.md:55]().
*   **repeat / yoyo**: Controls the iteration behavior of the entire timeline sequence [skills/gsap-timeline/SKILL.md:56]().
*   **defaults**: An object containing properties (duration, ease, etc.) that are automatically inherited by every child tween added to the timeline [skills/gsap-timeline/SKILL.md:49-51]().
*   **onComplete / onStart / onUpdate**: Timeline-level lifecycle hooks that fire relative to the timeline's own playhead [skills/gsap-timeline/SKILL.md:57]().

### Entity Mapping: Constructor to Instance
The following diagram illustrates the relationship between the `gsap.timeline()` factory and the resulting `Timeline` instance.

**Timeline Creation and Inheritance Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Sequence of Animations"]
        B["Shared Timing Defaults"]
    end

    subgraph "Code Entity Space"
        C["gsap.timeline(vars)"] --> D["Timeline Instance"]
        D --> E["Timeline.to()"]
        D --> F["Timeline.from()"]
        D --> G["Timeline.add()"]
        
        vars["vars: { defaults: { duration, ease } }"] -.-> C
    end

    A --- C
    B --- vars
```
Sources: [skills/gsap-timeline/SKILL.md:18-22](), [skills/gsap-timeline/SKILL.md:48-51](), [skills/gsap-timeline/SKILL.md:53-58]()

## Position Parameter Syntax

The "Position Parameter" is the third argument in timeline methods like `.to()`, `.from()`, and `.add()`. It is the primary mechanism for overriding the default "append" behavior (where tweens play one after another) [skills/gsap-timeline/SKILL.md:24-26]().

| Syntax | Description | Example |
| :--- | :--- | :--- |
| **Absolute** | Start at a specific time (seconds) | `tl.to(..., 1)` [skills/gsap-timeline/SKILL.md:30]() |
| **Relative** | Offset from the end of the timeline | `tl.to(..., "+=0.5")` [skills/gsap-timeline/SKILL.md:31]() |
| **Label** | Start at a named marker | `tl.to(..., "intro")` [skills/gsap-timeline/SKILL.md:32]() |
| **Start-Align** | Start at the beginning of the previous tween | `tl.to(..., "<")` [skills/gsap-timeline/SKILL.md:33]() |
| **End-Align** | Start at the end of the previous tween (default) | `tl.to(..., ">")` [skills/gsap-timeline/SKILL.md:33]() |
| **Align-Offset** | Offset relative to the previous tween's start | `tl.to(..., "<0.2")` [skills/gsap-timeline/SKILL.md:33]() |

Sources: [skills/gsap-timeline/SKILL.md:28-33](), [skills/gsap-timeline/SKILL.md:38-41]()

## Labels and Navigation

Labels act as named markers within the timeline's duration. They are created using `addLabel()` and allow for more maintainable code by referencing logical points (e.g., "intro", "outro") rather than hardcoded time values [skills/gsap-timeline/SKILL.md:62-65]().

**Playback Control Logic**
```mermaid
graph LR
    subgraph "Playback Methods"
        play["Timeline.play(from)"]
        pause["Timeline.pause()"]
        restart["Timeline.restart()"]
        reverse["Timeline.reverse()"]
        seek["Timeline.time(seconds)"]
    end

    subgraph "Navigation Markers"
        label["Timeline.addLabel('name', position)"]
    end

    label --> play
    label --> seek
    label -.->|"Reference"| pos["Position Parameter"]
```
Sources: [skills/gsap-timeline/SKILL.md:65-71](), [skills/gsap-timeline/SKILL.md:87-91]()

## Advanced Patterns

### Nested Timelines
Timelines can be added to other timelines using `.add()`. This allows for modular animation code where complex scenes are broken down into smaller, reusable timeline functions [skills/gsap-timeline/SKILL.md:73-83]().

### Playback Control API
Timeline instances provide methods to manipulate the playhead in real-time:
*   `tl.progress(0.5)`: Jumps to 50% completion [skills/gsap-timeline/SKILL.md:91]().
*   `tl.tweenFromTo("startLabel", "endLabel")`: Returns a new tween that animates the timeline's playhead between two points [skills/gsap-timeline/SKILL.md:70]().
*   `tl.kill()`: Disposes of the timeline and its child tweens to prevent memory leaks [skills/gsap-timeline/SKILL.md:92]().

## Integration Constraints

When using timelines with other GSAP plugins, specific architectural rules must be followed:

1.  **ScrollTrigger Placement**: If a timeline is controlled by scroll, the `scrollTrigger` configuration must be placed on the `gsap.timeline()` constructor, never on individual tweens inside the timeline [skills/gsap-timeline/SKILL.md:100]().
2.  **No Nested ScrollTriggers**: Tweens inside a timeline cannot have their own ScrollTriggers. Only the top-level parent timeline should manage the scroll-driven logic [skills/gsap-timeline/SKILL.md:107]().
3.  **Duration Inheritance**: The `duration` of a timeline is calculated dynamically based on its children; setting a `duration` in the timeline constructor is invalid and ignored [skills/gsap-timeline/SKILL.md:106]().

Sources: [skills/gsap-timeline/SKILL.md:96-100](), [skills/gsap-timeline/SKILL.md:104-107]()

---

# Page: gsap-scrolltrigger: Scroll-Driven Animations

# gsap-scrolltrigger: Scroll-Driven Animations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-scrolltrigger/SKILL.md](skills/gsap-scrolltrigger/SKILL.md)

</details>



The `gsap-scrolltrigger` skill encompasses the implementation of scroll-linked animations, pinning, and parallax effects using the GSAP ScrollTrigger plugin. It allows developers to synchronize GSAP tweens and timelines with the scroll position of a viewport or specific container, providing a high-performance alternative to traditional scroll event listeners or `IntersectionObserver`.

## Plugin Registration

ScrollTrigger is an external plugin and must be registered with the GSAP core before use to ensure proper integration with the animation engine [skills/gsap-scrolltrigger/SKILL.md:15-21]().

```javascript
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);
```

## Core Configuration

Animations are linked to scroll via the `scrollTrigger` configuration object within a tween or timeline [skills/gsap-scrolltrigger/SKILL.md:25-38]().

### Triggering and Positioning
The relationship between the trigger element and the viewport is defined by the `start` and `end` properties.

| Property | Type | Description |
| :--- | :--- | :--- |
| `trigger` | String \| Element | The DOM element that triggers the animation [skills/gsap-scrolltrigger/SKILL.md:48](). |
| `start` | String \| Number \| Function | Defines when the ScrollTrigger becomes active. Format: `"triggerPosition viewportPosition"` [skills/gsap-scrolltrigger/SKILL.md:40,49](). |
| `end` | String \| Number \| Function | Defines when the ScrollTrigger ends. Default is `"bottom top"` [skills/gsap-scrolltrigger/SKILL.md:50](). |
| `endTrigger` | String \| Element | An optional different element to calculate the end position [skills/gsap-scrolltrigger/SKILL.md:51](). |

### Animation Control
*   **Scrub**: Links the animation's playhead directly to the scrollbar. If set to a number (e.g., `scrub: 1`), it acts as a smoothing delay in seconds [skills/gsap-scrolltrigger/SKILL.md:52]().
*   **ToggleActions**: A string defining four actions (onEnter, onLeave, onEnterBack, onLeaveBack). Options include `"play"`, `"pause"`, `"resume"`, `"reset"`, `"restart"`, `"complete"`, `"reverse"`, and `"none"` [skills/gsap-scrolltrigger/SKILL.md:53]().
*   **Once**: If `true`, the ScrollTrigger is killed once the end is reached, but the animation continues its final state [skills/gsap-scrolltrigger/SKILL.md:59]().

### Pinning
Pinning locks an element in place for a specific scroll duration.
*   **pin**: If `true`, pins the trigger element. You should not animate the pinned element itself; instead, animate its children [skills/gsap-scrolltrigger/SKILL.md:54]().
*   **pinSpacing**: Automatically adds padding to the bottom of the pinned element to prevent layout collapse. Can be disabled with `false` or set to `"margin"` [skills/gsap-scrolltrigger/SKILL.md:55]().

### Diagram: ScrollTrigger Configuration Data Flow
This diagram illustrates how the `scrollTrigger` config object mediates between the Browser Scroll state and the GSAP Tween/Timeline.

```mermaid
graph TD
    subgraph "Browser State"
        A["Window/Scroller ScrollTop"]
    end

    subgraph "Code Entity: ScrollTrigger Config"
        B["trigger: '.box'"]
        C["start: 'top center'"]
        D["end: 'bottom 20%'"]
        E["scrub: true | number"]
        F["pin: true"]
    end

    subgraph "Code Entity: GSAP Animation"
        G["gsap.to() / gsap.timeline()"]
        H["Animation Playhead (0-1)"]
    end

    A -->|"Update"| B
    B & C & D -->|"Calculate Progress"| H
    E -->|"Smooth/Sync"| H
    F -->|"DOM Mutation"| I["pinSpacer Wrapper"]
    H -->|"Update CSS"| J["Target Element"]
```
Sources: [skills/gsap-scrolltrigger/SKILL.md:25-66]()

## Advanced Implementation Patterns

### Standalone Triggers
For logic that doesn't involve a specific GSAP tween (e.g., updating a UI progress bar), use `ScrollTrigger.create()` [skills/gsap-scrolltrigger/SKILL.md:68-77]().

### Batching
`ScrollTrigger.batch()` is used to coordinate animations for multiple elements (like a gallery grid) that enter the viewport simultaneously. It collects elements into batches based on an `interval` and executes a single callback for the group [skills/gsap-scrolltrigger/SKILL.md:79-92]().

### Container Animation (Fake Horizontal Scroll)
When a section is animated horizontally via a GSAP tween (often using a vertical scroll trigger), sub-elements can be triggered based on their position within that horizontal movement using `containerAnimation` [skills/gsap-scrolltrigger/SKILL.md:64]().

### ScrollerProxy
Used for integrating with third-party smooth scrolling libraries (like Locomotive Scroll). It allows ScrollTrigger to "proxy" the scroll position and listener from a custom object instead of the native window [skills/gsap-scrolltrigger/SKILL.md:95]().

## Lifecycle and Cleanup

### Refresh Lifecycle
ScrollTrigger calculates positions based on the DOM layout. If the layout changes (e.g., images loading, accordion expanding), `ScrollTrigger.refresh()` must be called to recalculate start/end points [skills/gsap-scrolltrigger/SKILL.md:40,95]().

### Cleanup in Single Page Applications (SPAs)
In frameworks like React, Vue, or Svelte, ScrollTriggers must be killed when a component unmounts to prevent memory leaks and "ghost" triggers [skills/gsap-scrolltrigger/SKILL.md:13]().

*   **Manual**: Call `STInstance.kill()`.
*   **Global**: `ScrollTrigger.getAll().forEach(st => st.kill())`.
*   **React**: Use the `useGSAP()` hook which handles this automatically [skills/gsap-react/SKILL.md:1-15]().

### Diagram: ScrollTrigger Lifecycle in SPAs
This diagram maps the lifecycle of a ScrollTrigger instance from creation to destruction within a component-based architecture.

```mermaid
sequenceDiagram
    participant C as Component (React/Vue)
    participant ST as ScrollTrigger Plugin
    participant DOM as Browser DOM

    C->>ST: gsap.registerPlugin(ScrollTrigger)
    C->>ST: gsap.to(..., { scrollTrigger: {...} })
    ST->>DOM: Calculate start/end positions
    ST->>DOM: Create pinSpacer (if pin: true)
    
    Note over DOM: User Scrolls
    DOM->>ST: Scroll Event / Proxy Update
    ST->>C: onUpdate(self) / Animation Progress
    
    Note over C: Layout Changes
    C->>ST: ScrollTrigger.refresh()
    ST->>DOM: Recalculate offsets
    
    Note over C: Component Unmounts
    C->>ST: instance.kill() or gsap.context().revert()
    ST->>DOM: Remove pinSpacers / Inline Styles
    ST->>ST: Remove Event Listeners
```
Sources: [skills/gsap-scrolltrigger/SKILL.md:13,40,95](), [skills/gsap-react/SKILL.md:1-15]()

---

# Page: gsap-plugins: Extended Plugin Suite

# gsap-plugins: Extended Plugin Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-plugins/SKILL.md](skills/gsap-plugins/SKILL.md)

</details>



The `gsap-plugins` skill covers the extensive suite of official GSAP plugins that extend the core animation engine's capabilities. This includes tools for specialized scroll behaviors, layout transitions (FLIP), interactive UI elements, SVG manipulation, and text effects. These plugins must be explicitly registered to ensure they are correctly indexed by the GSAP core and included in production bundles [skills/gsap-plugins/SKILL.md:15-17]().

## Plugin Registration Architecture

GSAP uses a centralized registration system. Calling `gsap.registerPlugin()` notifies the core engine of the plugin's existence, allowing the engine to recognize specific properties (like `scrollTo` or `motionPath`) within tween `vars` objects [skills/gsap-plugins/SKILL.md:17-25]().

**Key Requirements:**
*   **Timing:** Plugins must be registered before they are referenced in any tween or API call [skills/gsap-plugins/SKILL.md:28-28]().
*   **React Integration:** In React environments, plugins should be registered at the top level or once during the application initialization. They should never be registered inside a component that re-renders to avoid redundant overhead [skills/gsap-plugins/SKILL.md:29-29]().
*   **Tree Shaking:** Explicit registration ensures that build tools (like Webpack or Vite) do not "tree-shake" (remove) the plugin code during the build process [skills/gsap-plugins/SKILL.md:17-17]().

### Plugin Registration Flow
The following diagram illustrates the relationship between the GSAP Core and the Extended Plugin Suite.

**Plugin-to-Core Association**
```mermaid
graph TD
    subgraph "Code Entity Space"
        GSAP_CORE["gsap (Core Engine)"]
        REG_FUNC["gsap.registerPlugin()"]
    end

    subgraph "Plugin Suite"
        P_SCROLL["ScrollToPlugin"]
        P_FLIP["Flip"]
        P_DRAG["Draggable"]
        P_SVG["DrawSVGPlugin / MorphSVGPlugin"]
        P_TEXT["SplitText"]
    end

    P_SCROLL -- "registers" --> REG_FUNC
    P_FLIP -- "registers" --> REG_FUNC
    P_DRAG -- "registers" --> REG_FUNC
    P_SVG -- "registers" --> REG_FUNC
    P_TEXT -- "registers" --> REG_FUNC
    REG_FUNC -- "initializes" --> GSAP_CORE
```
Sources: [skills/gsap-plugins/SKILL.md:15-26]()

---

## Scroll & Interaction Plugins

### ScrollToPlugin
Used to animate the scroll position of the window or specific scrollable containers. Unlike `ScrollTrigger`, which reacts to scroll, `ScrollToPlugin` actively changes the scroll position [skills/gsap-plugins/SKILL.md:33-35]().

| Option | Description |
| :--- | :--- |
| `x`, `y` | Target scroll position (number) or `"max"` [skills/gsap-plugins/SKILL.md:49-49](). |
| `element` | Selector or DOM element to scroll into view [skills/gsap-plugins/SKILL.md:50-50](). |
| `offsetX`, `offsetY` | Pixel offsets from the target position [skills/gsap-plugins/SKILL.md:51-51](). |

### ScrollSmoother
A wrapper that implements smooth, momentum-based scrolling. It requires `ScrollTrigger` to be registered first and necessitates a specific DOM structure: a "wrapper" element containing a "content" element [skills/gsap-plugins/SKILL.md:53-55]().

### Observer
The `Observer` plugin normalizes pointer, touch, and wheel events across devices. It allows developers to trigger animations based on intent (e.g., "user swiped up") without relying on actual scrollbar movement [skills/gsap-plugins/SKILL.md:139-142]().

Sources: [skills/gsap-plugins/SKILL.md:33-66](), [skills/gsap-plugins/SKILL.md:139-164]()

---

## Layout & UI Plugins

### Flip (First, Last, Invert, Play)
The `Flip` plugin facilitates seamless transitions between layout states. It captures the initial state, allows the DOM to change, and then calculates the inverse transform to animate the elements from their old positions to their new ones [skills/gsap-plugins/SKILL.md:70-72]().

**Workflow:**
1.  `Flip.getState(".items")`: Capture current position/size [skills/gsap-plugins/SKILL.md:77-77]().
2.  **Modify DOM**: Change classes, reorder elements, or toggle visibility [skills/gsap-plugins/SKILL.md:78-78]().
3.  `Flip.from(state, { ... })`: Animate the transition [skills/gsap-plugins/SKILL.md:79-79]().

### Draggable & Inertia
`Draggable` makes DOM elements interactive via mouse or touch. When paired with `InertiaPlugin`, elements gain momentum, allowing them to glide to a stop after being released [skills/gsap-plugins/SKILL.md:96-103]().

**Draggable Configuration Logic**
```mermaid
graph LR
    subgraph "Natural Language: User Interaction"
        DRAG["User Drags Element"]
        RELEASE["User Releases Element"]
    end

    subgraph "Code Entity: Draggable API"
        DC["Draggable.create()"]
        TYPE["type: 'x,y' | 'rotation'"]
        BOUNDS["bounds: '#container'"]
        INERTIA["inertia: true"]
        IP["InertiaPlugin.track()"]
    end

    DRAG --> DC
    DC --> TYPE
    DC --> BOUNDS
    RELEASE --> INERTIA
    INERTIA -.-> IP
```
Sources: [skills/gsap-plugins/SKILL.md:70-80](), [skills/gsap-plugins/SKILL.md:96-137]()

---

## SVG & Text Plugins

### SplitText
`SplitText` breaks down text blocks into individual characters, words, or lines. This enables granular stagger effects [skills/gsap-plugins/SKILL.md:167-169]().

*   **autoSplit:** Automatically recalculates splits on window resize to handle responsive layouts [skills/gsap-plugins/SKILL.md:180-181]().
*   **mask:** Wraps split parts in container divs with `overflow: hidden`, ideal for "reveal" animations [skills/gsap-plugins/SKILL.md:182-183]().
*   **revert():** Essential for cleaning up the DOM and restoring original text nodes [skills/gsap-plugins/SKILL.md:176-176]().

### SVG Specialized Plugins
*   **DrawSVGPlugin:** Animates the `stroke-dashoffset` and `stroke-dasharray` of SVG paths to create "drawing" effects [skills/gsap-plugins/SKILL.md:196-197]().
*   **MorphSVGPlugin:** Smoothly morphs one SVG path into another, even if they have different point counts. The `shapeIndex` property controls how points are mapped to prevent twisting [skills/gsap-plugins/SKILL.md:200-203]().
*   **MotionPathPlugin:** Allows any element to follow a path (SVG, coordinates, or selector). It supports `align`, `autoRotate`, and `start/end` progress values [skills/gsap-plugins/SKILL.md:206-208]().

### Specialized Tools
*   **GSDevTools:** Provides a visual UI for debugging GSAP animations, including a seek bar, playback speed controls, and markers for labels [skills/gsap-plugins/SKILL.md:214-215]().

Sources: [skills/gsap-plugins/SKILL.md:167-194](), [skills/gsap-plugins/SKILL.md:196-212](), [skills/gsap-plugins/SKILL.md:214-215]()

---

# Page: gsap-utils: Math & Functional Helpers

# gsap-utils: Math & Functional Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-utils/SKILL.md](skills/gsap-utils/SKILL.md)

</details>



The `gsap.utils` namespace contains a suite of pure utility functions designed for mathematical mapping, array manipulation, unit management, and functional programming patterns. These helpers are foundational to GSAP's internal operations and are exposed for developers to use in custom animation logic, scroll-driven calculations, or reactive UI patterns.

## Core Utility Patterns

### The "Function-Form" (Currying)
A unique architectural feature of `gsap.utils` is the automatic currying of most methods. If the final argument (the `value` to be processed) is omitted, the utility returns a reusable function configured with the provided parameters [skills/gsap-utils/SKILL.md:19-20]().

| Usage | Syntax Example | Result |
| :--- | :--- | :--- |
| **Immediate** | `gsap.utils.clamp(0, 100, 150)` | Returns the result (`100`) immediately [skills/gsap-utils/SKILL.md:23-23](). |
| **Function-Form** | `const c = gsap.utils.clamp(0, 100)` | Returns a function that accepts a value later [skills/gsap-utils/SKILL.md:26-27](). |

### Data Flow: Value Transformation Pipeline

The following diagram illustrates how values flow through the utility ecosystem, transitioning from raw input to transformed output or reusable logic.

**Utility Transformation Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["Raw Value (Number/String/Object)"]
        B["Configuration (Min/Max/Step)"]
    end

    subgraph "gsap.utils Logic"
        C{"Value Provided?"}
        D["Execute Immediate Calculation"]
        E["Return Curried Function"]
    end

    subgraph "Output Space"
        F["Final Transformed Value"]
        G["Reusable Helper Function"]
    end

    A --> C
    B --> C
    C -- "Yes" --> D
    C -- "No" --> E
    D --> F
    E --> G
    G -- "Invoke with Value" --> D
```
Sources: [skills/gsap-utils/SKILL.md:19-29]()

---

## Math & Range Mapping

### Clamping and Normalization
These utilities are used to constrain values or convert them into a 0–1 progress range, often used for scroll-linked animations.

*   **`clamp(min, max, value?)`**: Constrains a value within a range [skills/gsap-utils/SKILL.md:33-35]().
*   **`normalize(min, max, value?)`**: Returns the progress (0 to 1) of a value within a range [skills/gsap-utils/SKILL.md:57-59]().
*   **`mapRange(inMin, inMax, outMin, outMax, value?)`**: Maps a value from an input range to an output range (e.g., mapping scroll pixels to rotation degrees) [skills/gsap-utils/SKILL.md:45-47]().

### Interpolation
**`interpolate(start, end, progress?)`** smoothly transitions between two states. Unlike standard linear interpolation (lerp), GSAP's version handles complex data types:
*   **Numbers**: Standard lerp [skills/gsap-utils/SKILL.md:74-74]().
*   **Colors**: Interpolates hex, RGB, and HSL values [skills/gsap-utils/SKILL.md:75-75]().
*   **Objects**: Interpolates matching keys within two objects [skills/gsap-utils/SKILL.md:76-76]().

Sources: [skills/gsap-utils/SKILL.md:31-80]()

---

## Randomization and Snapping

### `random()`
Generates random values or selects from arrays.
*   **Usage**: `gsap.utils.random(min, max, [snapIncrement], [returnFunction])` [skills/gsap-utils/SKILL.md:84-86]().
*   **Function Form**: Unlike other utils, `random` requires `true` as the final argument to return a reusable function [skills/gsap-utils/SKILL.md:86-87]().
*   **String Form**: Can be used directly in tween vars (e.g., `x: "random(-100, 100)"`), allowing GSAP to generate a unique value for every target in a stagger [skills/gsap-utils/SKILL.md:104-107]().

### `snap()`
Aligns values to a grid or a specific set of increments.
*   **Snap to Increment**: `gsap.utils.snap(10, 23)` returns `20` [skills/gsap-utils/SKILL.md:116-116]().
*   **Snap to Array**: `gsap.utils.snap([0, 100, 200], 150)` returns the closest value in the array [skills/gsap-utils/SKILL.md:118-118]().

Sources: [skills/gsap-utils/SKILL.md:82-129]()

---

## Advanced Distribution & Grid Logic

### `distribute()`
This utility creates complex value distributions across multiple targets, often used for manual stagger logic or setting property values based on element position.

**Entity Mapping: Distribute Config to Internal Logic**
```mermaid
classDiagram
    class distributeConfig {
        +Number base
        +Number amount
        +Number each
        +String/Array from
        +String/Array grid
        +String axis
        +String/Ease ease
    }
    class distributeFunction {
        +index
        +target
        +targets
    }
    distributeConfig --> distributeFunction : "returns"
    note for distributeConfig "from: 'center', 'edges', 'random', 'end'"
    note for distributeConfig "grid: [rows, cols] or 'auto'"
```
Sources: [skills/gsap-utils/SKILL.md:138-154]()

| Property | Description |
| :--- | :--- |
| `base` | The starting value for the distribution [skills/gsap-utils/SKILL.md:146-146](). |
| `amount` | The total value distributed across all targets [skills/gsap-utils/SKILL.md:147-147](). |
| `each` | The fixed step value between each target [skills/gsap-utils/SKILL.md:148-148](). |
| `grid` | Enables 2D distribution by defining `[rows, columns]` [skills/gsap-utils/SKILL.md:150-150](). |

---

## Selection and Array Management

### `selector()` and `toArray()`
*   **`selector(element)`**: Returns a scoped selection function. This is critical in component-based frameworks (like React) to ensure queries only find elements within a specific container [skills/gsap-utils/SKILL.md:158-160]().
*   **`toArray(targets)`**: A robust utility that converts selectors, NodeLists, or arrays into a standard flat Array. It automatically handles nested arrays and selector strings [skills/gsap-utils/SKILL.md:172-174]().

### `pipe()`
A functional programming helper that chains multiple utility functions together, passing the result of one as the input to the next [skills/gsap-utils/SKILL.md:182-184]().

```javascript
// Example: Clamp a value, then map it, then snap it
const transform = gsap.utils.pipe(
  gsap.utils.clamp(0, 100),
  gsap.utils.mapRange(0, 100, 0, 1),
  gsap.utils.snap(0.1)
);
let result = transform(55); // Processed through all three steps
```
Sources: [skills/gsap-utils/SKILL.md:186-190]()

---

## Unit and Color Parsing

### `getUnit()` and `splitUnit()`
*   **`getUnit(value)`**: Extracts the unit (e.g., "px", "vh", "%") from a string [skills/gsap-utils/SKILL.md:196-196]().
*   **`splitUnit(value)`**: Returns an array containing the number and the unit: `[100, "px"]` [skills/gsap-utils/SKILL.md:198-198]().

### Color Utilities
GSAP provides internal tools for normalizing color formats.
*   **`splitColor(color)`**: Converts any valid CSS color (name, hex, rgb, hsl) into an array of `[red, green, blue]` [skills/gsap-utils/SKILL.md:204-206]().

Sources: [skills/gsap-utils/SKILL.md:194-206]()

---

# Page: Framework Integration Skills

# Framework Integration Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-frameworks/SKILL.md](skills/gsap-frameworks/SKILL.md)
- [skills/gsap-react/SKILL.md](skills/gsap-react/SKILL.md)

</details>



This page provides a high-level overview of integrating GSAP within modern component-based frameworks. While GSAP is framework-agnostic, specific lifecycle patterns and scoping mechanisms are required to ensure animations are memory-safe, performant, and correctly scoped to component instances.

The primary mechanism for framework integration is `gsap.context()`, which allows for easy cleanup and selector scoping. In React, this is further simplified by the official `@gsap/react` package.

## Core Integration Concepts

Regardless of the framework, successful GSAP integration follows three main principles:
1.  **Wait for Mount:** Initialize animations only after the DOM is available.
2.  **Scope Selectors:** Use component roots to ensure selectors like `.box` do not leak to other components.
3.  **Clean Up:** Always revert animations and ScrollTriggers when a component unmounts to prevent memory leaks and "ghost" animations on detached nodes.

### Framework Lifecycle Mapping

The following diagram maps framework-specific lifecycle hooks to the corresponding GSAP initialization and cleanup phases.

**Diagram: Lifecycle to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language: Initialization"
        A["Component Mounts"] --> B["Create Animations"]
    end

    subgraph "Code Entity Space: Hooks & Methods"
        B --> B1["React: useGSAP()"]
        B --> B2["Vue: onMounted()"]
        B --> B3["Svelte: onMount()"]
    end

    subgraph "Natural Language: Cleanup"
        C["Component Unmounts"] --> D["Revert GSAP"]
    end

    subgraph "Code Entity Space: Cleanup Methods"
        D --> D1["ctx.revert()"]
        D --> D2["useGSAP (Auto-cleanup)"]
    end

    B1 -.-> D2
    B2 -.-> D1
    B3 -.-> D1
```
**Sources:** [skills/gsap-react/SKILL.md:24-43](), [skills/gsap-frameworks/SKILL.md:15-20](), [skills/gsap-frameworks/SKILL.md:135-142]()

---

## 4.1 GSAP with React

React integration centers around the official `@gsap/react` package and its primary hook, `useGSAP()`. This hook is a drop-in replacement for `useEffect` or `useLayoutEffect` that handles the complexities of `gsap.context()` automatically.

*   **`useGSAP()` Hook:** Automatically handles the creation and reversion of a `gsap.context()`. It accepts a `scope` property (usually a `useRef`) to ensure all selectors are local to the component [skills/gsap-react/SKILL.md:24-39]().
*   **Context-Safe Callbacks:** For animations triggered by events (like clicks) that occur after the initial mount, the hook provides a `contextSafe` function to ensure those animations are also tracked and cleaned up [skills/gsap-react/SKILL.md:82-111]().
*   **SSR Safety:** GSAP code must only run on the client. `useGSAP` ensures code executes in a browser-safe environment [skills/gsap-react/SKILL.md:113-118]().

For a deep dive into React patterns, including dependency arrays and manual `gsap.context()` usage, see **[gsap-react: useGSAP Hook & React Lifecycle](#4.1)**.

**Sources:** [skills/gsap-react/SKILL.md:2-4]()

---

## 4.2 Vue, Svelte, and Other Frameworks

For frameworks without a dedicated hook like `useGSAP()`, the standard pattern involves manually managing a `gsap.context()` instance within the framework's native lifecycle hooks.

### Implementation Patterns

| Framework | Initialization Hook | Cleanup Hook | Scoping Mechanism |
| :--- | :--- | :--- | :--- |
| **Vue 3** | `onMounted()` | `onUnmounted()` | `ref` passed to `gsap.context(fn, scope)` |
| **Svelte** | `onMount()` | `return` function | `bind:this` passed to `gsap.context(fn, scope)` |

*   **Scoping:** It is a prohibited pattern to use global selectors. Always pass the component's root element as the second argument to `gsap.context()` [skills/gsap-frameworks/SKILL.md:121-126]().
*   **ScrollTrigger Management:** ScrollTriggers created inside a `gsap.context()` are automatically killed when `ctx.revert()` is called, simplifying state management in SPAs [skills/gsap-frameworks/SKILL.md:128-134]().

For detailed implementation examples for Vue (Composition API & Script Setup) and Svelte, see **[gsap-frameworks: Vue, Svelte & Other Frameworks](#4.2)**.

**Sources:** [skills/gsap-frameworks/SKILL.md:21-55](), [skills/gsap-frameworks/SKILL.md:90-116]()

---

## Scoping and Context Safety

The relationship between the framework component and GSAP's internal tracking is critical for preventing "zombie" animations.

**Diagram: Scoping & Cleanup Flow**
```mermaid
flowchart LR
    subgraph "Component Root"
        Root["DOM Node (ref/bind:this)"]
        Child1[".box"]
        Child2[".item"]
    end

    subgraph "gsap.context(scope)"
        direction TB
        CTX["Context Instance"]
        Tween1["gsap.to('.box')"]
        Tween2["gsap.from('.item')"]
    end

    Root -- "passed as scope" --> CTX
    CTX -- "limits selectors to" --> Root
    CTX -- "tracks" --> Tween1
    CTX -- "tracks" --> Tween2

    Unmount["Lifecycle: Unmount"] -- "calls" --> Revert["ctx.revert()"]
    Revert -- "kills & resets" --> Tween1
    Revert -- "kills & resets" --> Tween2
```
**Sources:** [skills/gsap-react/SKILL.md:45-48](), [skills/gsap-frameworks/SKILL.md:53-55](), [skills/gsap-frameworks/SKILL.md:121-126]()

---

# Page: gsap-react: useGSAP Hook & React Lifecycle

# gsap-react: useGSAP Hook & React Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-react/SKILL.md](skills/gsap-react/SKILL.md)

</details>



The `gsap-react` skill provides the official patterns for integrating GSAP animations into React-based environments, including Next.js. It centers on the `@gsap/react` package and the `useGSAP()` hook, which simplifies the React lifecycle management (mounting, unmounting, and re-rendering) by automating the creation and cleanup of `gsap.context()`.

## Core Concepts: useGSAP() Hook

The `useGSAP()` hook is the recommended replacement for `useEffect()` or `useLayoutEffect()` when working with GSAP [skills/gsap-react/SKILL.md:24-26](). It serves as a wrapper around `gsap.context()`, ensuring that all animations created during the hook's execution are automatically collected and reverted when the component unmounts [skills/gsap-react/SKILL.md:41-43]().

### Hook Signature and Configuration
The hook accepts a setup function and an optional configuration object or dependency array [skills/gsap-react/SKILL.md:49-52]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `dependencies` | `Array` | Similar to `useEffect`, triggers the hook when values change [skills/gsap-react/SKILL.md:57-57](). |
| `scope` | `React.RefObject \| Element` | Limits selector text (e.g., `".box"`) to children of this element [skills/gsap-react/SKILL.md:58-58](). |
| `revertOnUpdate` | `boolean` | If `true`, the context is reverted and re-run on every dependency change [skills/gsap-react/SKILL.md:59-59](). |

### Automatic Cleanup
A primary benefit of `useGSAP()` is the automatic invocation of `ctx.revert()`. This kills all active tweens, removes ScrollTriggers, and reverts inline styles to their pre-animation state, preventing memory leaks and "ghost" animations on detached DOM nodes [skills/gsap-react/SKILL.md:41-43]().

## Data Flow: Hook Execution & Scoping

The following diagram illustrates how `useGSAP` bridges the React component lifecycle with GSAP's animation engine.

### React to GSAP Lifecycle Bridge
```mermaid
graph TD
    subgraph "React Component Space"
        A["Component Mount"] --> B["useGSAP() Execution"]
        B --> C["Render Cycle"]
        D["Unmount / Dep Change"] --> E["Automatic Cleanup"]
    end

    subgraph "GSAP Entity Space"
        B -- "creates" --> F["gsap.context()"]
        F -- "collects" --> G["Tweens / Timelines"]
        F -- "collects" --> H["ScrollTriggers"]
        E -- "calls" --> I["context.revert()"]
        I -- "kills" --> G
        I -- "kills" --> H
    end

    subgraph "DOM Space"
        J["containerRef (Scope)"]
        G -- "targets" --> K["Scoped Elements (.box)"]
        J -- "filters" --> K
    end
```
Sources: [skills/gsap-react/SKILL.md:24-43](), [skills/gsap-react/SKILL.md:49-61]()

## Scoping and Refs

To prevent GSAP from targeting elements outside the current component, developers must use **scoping**. While standard GSAP allows global selector strings, `useGSAP` encourages passing a `scope` (usually a `containerRef`) [skills/gsap-react/SKILL.md:45-47]().

*   **Selector Scoping**: When a `scope` is provided, `gsap.to(".box", ...)` only finds elements with class `box` inside that specific container [skills/gsap-react/SKILL.md:35-39]().
*   **Direct Ref Targeting**: For individual elements, refs can be passed directly as targets to ensure GSAP interacts with the correct DOM node after the render cycle [skills/gsap-react/SKILL.md:45-47]().

## Context-Safe Callbacks

Animations created inside asynchronous callbacks (like event handlers or `setTimeout`) are not automatically captured by `gsap.context()` because they execute after the initial setup function has finished [skills/gsap-react/SKILL.md:81-83]().

The `useGSAP()` hook provides a `contextSafe` function to solve this. Any GSAP code wrapped in `contextSafe` is tied to the hook's internal context, ensuring it is cleaned up on unmount [skills/gsap-react/SKILL.md:89-101]().

### Callback Logic Flow
```mermaid
sequenceDiagram
    participant U as useGSAP Hook
    participant CS as contextSafe Wrapper
    participant E as Event Handler (Click/Mouse)
    participant C as gsap.context

    U->>C: Initialize Context
    U->>CS: Generate contextSafe function
    Note over CS: Stores reference to Context
    E->>CS: Triggered by User
    CS->>C: add() animation to context
    C->>C: Execute Animation
    Note over U: Component Unmounts
    U->>C: revert()
    C->>C: Kill all animations (including those from contextSafe)
```
Sources: [skills/gsap-react/SKILL.md:81-111]()

## SSR and Next.js Safety

GSAP requires a browser environment (DOM) to function. Executing GSAP code during Server-Side Rendering (SSR) will result in errors [skills/gsap-react/SKILL.md:113-115]().

1.  **Client-Side Only**: `useGSAP` and `useEffect` only run on the client, making them safe for GSAP initialization [skills/gsap-react/SKILL.md:117-118]().
2.  **Top-Level Guarding**: Avoid calling `gsap.to()` or registering plugins at the top level of a file if that file is processed during SSR [skills/gsap-react/SKILL.md:118-118]().
3.  **Plugin Registration**: `gsap.registerPlugin(useGSAP)` should be called before the hook is utilized [skills/gsap-react/SKILL.md:31-31]().

## Manual Cleanup with gsap.context()

In scenarios where `@gsap/react` cannot be installed, developers must manually manage the lifecycle using `gsap.context()` inside a standard `useEffect()` [skills/gsap-react/SKILL.md:63-65]().

```javascript
useEffect(() => {
  // Create the context
  const ctx = gsap.context(() => {
    gsap.to(".box", { x: 100 });
  }, containerRef); // Scope as 2nd argument

  // Return cleanup function
  return () => ctx.revert(); 
}, []);
```
Sources: [skills/gsap-react/SKILL.md:68-78]()

## Summary of Best Practices

| Action | Recommended Pattern | Reason |
| :--- | :--- | :--- |
| **Setup** | `useGSAP(() => { ... })` | Automates `gsap.context` and cleanup [skills/gsap-react/SKILL.md:24-26](). |
| **Targeting** | `{ scope: containerRef }` | Prevents accidental targeting of elements in other components [skills/gsap-react/SKILL.md:41-41](). |
| **Events** | `contextSafe(() => { ... })` | Ensures event-driven animations are cleaned up [skills/gsap-react/SKILL.md:81-83](). |
| **Cleanup** | `ctx.revert()` | Essential to prevent memory leaks and UI glitches [skills/gsap-react/SKILL.md:63-65](). |
| **SSR** | Lifecycle hooks only | Prevents "document is not defined" errors during build [skills/gsap-react/SKILL.md:113-115](). |

Sources: [skills/gsap-react/SKILL.md:120-132]()

---

# Page: gsap-frameworks: Vue, Svelte & Other Frameworks

# gsap-frameworks: Vue, Svelte & Other Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-frameworks/SKILL.md](skills/gsap-frameworks/SKILL.md)

</details>



This page provides a deep dive into integrating GSAP with component-based frameworks like Vue 3 (Composition API and `<script setup>`) and Svelte. It focuses on the lifecycle management, DOM scoping, and cleanup patterns required to prevent memory leaks and selector collisions in Single Page Applications (SPAs).

## Overview of Framework Integration

The core challenge of using GSAP in frameworks like Vue and Svelte is syncing GSAP's imperative DOM manipulations with the framework's declarative rendering lifecycle. To ensure stability, all animations must be initialized after the DOM is ready and destroyed when the component is unmounted.

### Core Principles
*   **Initialization**: Always create tweens and ScrollTriggers inside the framework's "mounted" hook [skills/gsap-frameworks/SKILL.md:17-17]().
*   **Cleanup**: Use `gsap.context()` to track all animations and call `ctx.revert()` during the "unmount" phase [skills/gsap-frameworks/SKILL.md:18-18]().
*   **Scoping**: Pass a component root reference as the second argument to `gsap.context()` to restrict selector matching to the component's subtree [skills/gsap-frameworks/SKILL.md:19-19]().

### Lifecycle Mapping to GSAP Actions

| Lifecycle Phase | Action | Purpose |
| :--- | :--- | :--- |
| **Mounted** | Create `gsap.context(callback, scope)` | Initialize animations and scope selectors [skills/gsap-frameworks/SKILL.md:139-139](). |
| **Unmount / Destroy** | Call `ctx.revert()` | Kill animations, remove ScrollTriggers, and reset inline styles [skills/gsap-frameworks/SKILL.md:140-140](). |

**Sources:** [skills/gsap-frameworks/SKILL.md:15-20](), [skills/gsap-frameworks/SKILL.md:135-142]()

---

## Vue 3 Integration (Composition API)

Vue 3 utilizes `onMounted` and `onUnmounted` hooks to manage the GSAP lifecycle. The `ref` object provides the DOM entry point for scoping.

### Implementation Pattern
In Vue 3, a `ref(null)` is defined and bound to the template. Inside `onMounted`, `gsap.context` uses `container.value` to ensure that any string selectors (e.g., `".box"`) only target elements within that specific component instance [skills/gsap-frameworks/SKILL.md:33-41]().

**Component Lifecycle Flow (Vue)**
```mermaid
graph TD
    subgraph "Vue Component Setup"
        A["ref(null)"] --> B["onMounted()"]
        B --> C["gsap.context(() => { ... }, container.value)"]
        C --> D["gsap.to('.box', ...)"]
    end
    subgraph "Cleanup Phase"
        E["onUnmounted()"] --> F["ctx.revert()"]
    end
    D -.->|"Scoped Selector"| G["DOM Element (.box)"]
```

**Sources:** [skills/gsap-frameworks/SKILL.md:21-55](), [skills/gsap-frameworks/SKILL.md:61-88]()

---

## Svelte Integration

Svelte uses the `onMount` hook, which uniquely supports a return function for cleanup. This makes it highly efficient for GSAP integration as the initialization and destruction logic reside in the same block.

### Scoping with bind:this
Svelte uses the `bind:this={container}` syntax to capture the DOM reference [skills/gsap-frameworks/SKILL.md:112-112](). This reference is then passed to `gsap.context` [skills/gsap-frameworks/SKILL.md:104-107]().

**Code Entity Mapping (Svelte)**
```mermaid
graph LR
    subgraph "Svelte Logic Space"
        OM["onMount()"]
        Cleanup["return () => ctx.revert()"]
        Ref["let container"]
    end

    subgraph "GSAP Entity Space"
        Ctx["gsap.context()"]
        Tween["gsap.to()"]
    end

    Ref -->|"scope argument"| Ctx
    OM -->|"executes"| Ctx
    Ctx -->|"tracks"| Tween
    Cleanup -->|"invokes"| Ctx
```

**Sources:** [skills/gsap-frameworks/SKILL.md:90-120]()

---

## ScrollTrigger Management

ScrollTrigger instances created within a `gsap.context()` callback are automatically collected [skills/gsap-frameworks/SKILL.md:130-130](). This includes instances created via the `scrollTrigger` property in tweens or explicitly via `ScrollTrigger.create()` [skills/gsap-frameworks/SKILL.md:128-130]().

### Key Requirements
1.  **Contextual Creation**: Always define ScrollTriggers inside the `gsap.context` callback [skills/gsap-frameworks/SKILL.md:132-132]().
2.  **Manual Refresh**: If the component's layout changes (e.g., dynamic data loading), call `ScrollTrigger.refresh()` after the DOM has updated (using Vue's `nextTick` or Svelte's `tick`) [skills/gsap-frameworks/SKILL.md:133-133]().

**Sources:** [skills/gsap-frameworks/SKILL.md:128-134]()

---

## Prohibited Patterns and Best Practices

To maintain performance and prevent bugs in framework environments, several patterns are strictly prohibited.

### Prohibited Patterns
*   **Global Selectors**: Never use `gsap.to(".class", ...)` without a scope in a component. This risks animating elements in other component instances [skills/gsap-frameworks/SKILL.md:123-126]().
*   **Premature Initialization**: Do not create animations in the `setup()` block or top-level script before the DOM is mounted [skills/gsap-frameworks/SKILL.md:142-142]().
*   **Orphaned Animations**: Failing to call `ctx.revert()` leads to "orphaned" animations that continue to run on unmounted nodes, causing memory leaks [skills/gsap-frameworks/SKILL.md:148-148]().
*   **In-Component Registration**: Do not call `gsap.registerPlugin()` inside a component's render loop or setup; register plugins once at the application entry point (e.g., `main.js`) [skills/gsap-frameworks/SKILL.md:149-149]().

### Summary Table: Framework Do's and Don'ts

| Feature | Recommended (Do) | Avoid (Don't) |
| :--- | :--- | :--- |
| **Selectors** | `gsap.context(() => { ... }, scope)` | `gsap.to(".global-class", ...)` |
| **Timing** | `onMounted` / `onMount` | Top-level script / `setup()` |
| **Cleanup** | `ctx.revert()` | Manual `tween.kill()` (prone to misses) |
| **Plugins** | App-level registration | Component-level registration |

**Sources:** [skills/gsap-frameworks/SKILL.md:144-150]()

---

# Page: Performance Best Practices

# Performance Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-performance/SKILL.md](skills/gsap-performance/SKILL.md)

</details>



Performance in GSAP is primarily about minimizing the browser's workload during the rendering pipeline. By leveraging GPU-accelerated properties and optimizing how updates are dispatched to the DOM, developers can achieve smooth 60fps (or higher) animations even on lower-end devices.

This section provides a high-level overview of the strategies used to reduce layout thrashing, paint costs, and CPU overhead.

## The Rendering Pipeline & Property Selection

The most significant performance gains come from choosing properties that avoid the "Layout" and "Paint" stages of the browser rendering pipeline.

*   **Compositor-Thread Properties**: Properties like `x`, `y`, `scale`, and `rotation` are handled by the compositor thread. They do not force the browser to recalculate the geometry of the page [skills/gsap-performance/SKILL.md:15-17]().
*   **Layout-Triggering Properties**: Animating `width`, `height`, `top`, or `left` forces a "Reflow," where the browser must recalculate the positions of all elements on the page. This is computationally expensive and often leads to "jank" [skills/gsap-performance/SKILL.md:20-22]().

### Recommended vs. Discouraged Properties

| Performance Level | Properties | Impact |
| :--- | :--- | :--- |
| **High (Optimized)** | `x`, `y`, `scale`, `rotation`, `opacity` | Handled by GPU/Compositor [skills/gsap-performance/SKILL.md:19]() |
| **Low (Expensive)** | `width`, `height`, `top`, `left`, `margin` | Triggers Layout/Reflow [skills/gsap-performance/SKILL.md:20]() |

For a deep dive into the browser rendering pipeline and how GSAP's `CSSPlugin` maps these aliases, see **[Compositor-Thread Animations & Property Selection](#5.1)**.

## High-Frequency Updates and Batching

When animations depend on rapidly changing inputs—such as mouse movement or scroll position—creating new tween objects every frame can lead to memory pressure and overhead.

*   **`gsap.quickTo()`**: For mouse followers or similar patterns, `gsap.quickTo()` reuses a single tween instance to pipe values to a specific property, significantly improving performance over standard `gsap.to()` calls [skills/gsap-performance/SKILL.md:44-54]().
*   **Staggers**: Using the `stagger` property is more efficient than manual loops (e.g., `.forEach()`) for animating many elements simultaneously [skills/gsap-performance/SKILL.md:38-39]().
*   **Read/Write Separation**: Interleaving DOM reads (e.g., `offsetHeight`) and writes (GSAP updates) causes layout thrashing. GSAP batches writes internally, but developers must ensure manual DOM reads are performed before or after animation blocks [skills/gsap-performance/SKILL.md:32-34]().

For implementation details on `quickTo` and batching strategies, see **[High-Frequency Updates & Resource Management](#5.2)**.

## Resource Management and Lifecycle

Animations that continue to run while off-screen or after a component has unmounted consume unnecessary CPU and memory.

*   **Cleanup**: Active tweens and `ScrollTrigger` instances should be killed or reverted when they are no longer needed, especially in Single Page Applications (SPAs) [skills/gsap-performance/SKILL.md:64-65, 79]().
*   **ScrollTrigger Refresh**: `ScrollTrigger.refresh()` is an expensive operation that recalculates all scroll positions. It should be debounced and only called when the page layout actually changes [skills/gsap-performance/SKILL.md:60-61]().
*   **Layer Promotion**: Using `will-change: transform` in CSS hints to the browser that an element should be promoted to its own GPU layer, though this should be used judiciously to avoid memory bloat [skills/gsap-performance/SKILL.md:24-30, 77]().

### Performance Logic Flow

The following diagram illustrates the decision-making process for optimizing an animation.

```mermaid
graph TD
    "Start Animation Design" --> "Identify Property"
    "Identify Property" --> "Is it Transform/Opacity?"
    "Is it Transform/Opacity?" -- "Yes" --> "Use gsap.to() / gsap.from()"
    "Is it Transform/Opacity?" -- "No" --> "Can x/y/scale replace it?"
    "Can x/y/scale replace it?" -- "Yes" --> "Use Transform Alias"
    "Can x/y/scale replace it?" -- "No" --> "Accept Layout Cost"
    
    "Use Transform Alias" --> "High Frequency Update?"
    "High Frequency Update?" -- "Yes" --> "gsap.quickTo()"
    "High Frequency Update?" -- "No" --> "Standard Tween"
    
    "Standard Tween" --> "Multiple Elements?"
    "Multiple Elements?" -- "Yes" --> "Use stagger"
    "Multiple Elements?" -- "No" --> "Single Tween"
    
    "Single Tween" --> "Add will-change: transform"
```
**Sources:** [skills/gsap-performance/SKILL.md:15-54]()

### Performance Entity Mapping

This diagram maps performance concepts to specific GSAP methods and CSS properties.

```mermaid
graph LR
    subgraph "Browser Concepts"
        "Layout_Reflow"["Layout / Reflow"]
        "Compositor_Thread"["Compositor Thread"]
        "GPU_Acceleration"["GPU Acceleration"]
    end

    subgraph "GSAP / CSS Entities"
        "quickTo"["gsap.quickTo()"]
        "stagger"["stagger: 0.1"]
        "transform_props"["x, y, scale, rotation"]
        "will_change"["will-change: transform"]
        "refresh"["ScrollTrigger.refresh()"]
    end

    "transform_props" --> "Compositor_Thread"
    "will_change" --> "GPU_Acceleration"
    "quickTo" --> "Compositor_Thread"
    "refresh" -- "Triggers" --> "Layout_Reflow"
    "stagger" -- "Optimizes" --> "Compositor_Thread"
```
**Sources:** [skills/gsap-performance/SKILL.md:15-61]()

---

### Child Pages
*   **[Compositor-Thread Animations & Property Selection](#5.1)**: Detailed rules for choosing properties and understanding the rendering pipeline.
*   **[High-Frequency Updates & Resource Management](#5.2)**: Advanced techniques for `quickTo`, batching, and lifecycle cleanup.

---

# Page: Compositor-Thread Animations & Property Selection

# Compositor-Thread Animations & Property Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-core/SKILL.md](skills/gsap-core/SKILL.md)
- [skills/gsap-performance/SKILL.md](skills/gsap-performance/SKILL.md)

</details>



This page details the technical rationale and implementation strategies for choosing animation properties in GSAP to ensure high-performance, 60fps rendering. It covers the browser rendering pipeline, GSAP's internal mapping of transform aliases, and the mechanics of GPU layer promotion.

## The Browser Rendering Pipeline

To achieve smooth animations, GSAP prioritizes properties that bypass the expensive stages of the browser's rendering pipeline. When a property changes, the browser must perform a sequence of calculations before pixels appear on the screen.

### Pipeline Stages
1.  **Layout**: Calculating the geometry (position and size) of elements. Changing properties like `top`, `left`, `width`, or `height` forces the browser to re-calculate the entire document flow [skills/gsap-performance/SKILL.md:17-20]().
2.  **Paint**: Filling in pixels (colors, shadows, text). Changing `background-color` or `box-shadow` triggers this.
3.  **Composite**: Layering the painted bitmaps. Moving layers via `transform` or changing `opacity` happens here.

**Performance Rule**: Animating on the **Compositor Thread** (Stage 3) is significantly faster because it does not trigger a re-layout of the DOM tree [skills/gsap-performance/SKILL.md:15-17]().

### Property Selection Table

| Category | Properties | Pipeline Impact | GSAP Recommendation |
| :--- | :--- | :--- | :--- |
| **Transform** | `x`, `y`, `rotation`, `scale` | Composite Only | ✅ **High Preference** |
| **Opacity** | `opacity`, `autoAlpha` | Composite Only | ✅ **High Preference** |
| **Layout** | `top`, `left`, `margin` | Layout + Paint + Composite | ❌ **Avoid** |
| **Sizing** | `width`, `height` | Layout + Paint + Composite | ❌ **Avoid** |

**Sources:** [skills/gsap-performance/SKILL.md:15-22](), [skills/gsap-core/SKILL.md:67-70]()

---

## GSAP Transform Aliases & CSSPlugin

GSAP's `CSSPlugin` (included in the core) provides shorthand aliases that map directly to CSS `transform` functions. These aliases are more performant than animating the raw `transform` string because GSAP tracks individual components (translation, rotation, scale) independently, preventing string parsing overhead and ensuring a consistent operation order [skills/gsap-core/SKILL.md:67-70]().

### Alias Mapping Logic

The following diagram illustrates how GSAP maps high-level property names to the underlying CSS rendering engine.

**Diagram: Property Alias to CSS Mapping**
```mermaid
graph TD
    subgraph "GSAP Tween Vars"
        A["x / y"]
        B["rotation"]
        C["scale / scaleX / scaleY"]
        D["xPercent / yPercent"]
        E["autoAlpha"]
    end

    subgraph "CSSPlugin Logic"
        A -->|"maps to"| F["translateX() / translateY()"]
        B -->|"maps to"| G["rotate()"]
        C -->|"maps to"| H["scale()"]
        D -->|"maps to"| I["translate(%, %)"]
        E -->|"maps to"| J["opacity + visibility"]
    end

    subgraph "Browser Engine"
        F & G & H & I --> K["Compositor Thread"]
        J --> K
    end
```
**Sources:** [skills/gsap-core/SKILL.md:71-85](), [skills/gsap-performance/SKILL.md:15-17]()

### Special Case: `autoAlpha`
While standard `opacity` only affects transparency, GSAP's `autoAlpha` is preferred for performance and usability. When `autoAlpha` reaches `0`, GSAP sets `visibility: hidden`. This prevents the browser from processing pointer events and performing unnecessary paint work on invisible elements [skills/gsap-core/SKILL.md:85-85]().

---

## GPU Layer Promotion: `force3D` and `will-change`

To ensure animations stay on the compositor thread, elements must be "promoted" to their own GPU layer.

### `force3D` (GSAP Internal)
GSAP uses a property called `force3D` (defaulting to `"auto"`) to manage layer promotion.
-   **`force3D: true`**: Forces the element onto its own GPU layer by applying a 3D transform (e.g., `translate3d(0,0,0)`) even if only 2D properties are animated.
-   **`force3D: "auto"`**: Promotes the element during the animation and demotes it afterward to save GPU memory [skills/gsap-core/SKILL.md:104-104]().

### `will-change` (CSS Hint)
In modern browsers, the CSS `will-change` property provides a hint to the browser's optimization engine.
-   **Usage**: Apply `will-change: transform` or `will-change: opacity` to elements that will animate frequently [skills/gsap-performance/SKILL.md:24-30]().
-   **Caution**: Do not apply `will-change` to every element "just in case," as this exhausts GPU memory and can degrade performance [skills/gsap-performance/SKILL.md:77-77]().

---

## Implementation Data Flow

This diagram shows how a developer's intent flows through the GSAP Core to the browser's hardware-accelerated layers.

**Diagram: Animation Execution Flow**
```mermaid
sequenceDiagram
    participant Dev as Developer Code
    participant Core as GSAP Core (Tween)
    participant CSS as CSSPlugin
    participant GPU as Browser GPU Layer

    Dev->>Core: gsap.to(".box", { x: 100 })
    Note over Core: Calculate duration, ease, & start values
    Core->>CSS: setProperty("x", 100)
    CSS->>CSS: Check force3D status
    CSS->>GPU: Apply transform: translate3d(100px, 0, 0)
    Note right of GPU: Handled by Compositor Thread (No Layout)
```
**Sources:** [skills/gsap-core/SKILL.md:48-51](), [skills/gsap-core/SKILL.md:67-71](), [skills/gsap-performance/SKILL.md:15-17]()

## Best Practices Summary

1.  **Always prefer `x` and `y` over `top` and `left`**: `top`/`left` changes trigger "Layout," which forces the browser to recalculate the positions of all other elements on the page [skills/gsap-performance/SKILL.md:22-22](), [skills/gsap-performance/SKILL.md:76-76]().
2.  **Use `xPercent` and `yPercent`**: These allow for percentage-based movement (e.g., `xPercent: -50`) that is still handled via transforms, making them ideal for centering elements or responsive layouts [skills/gsap-core/SKILL.md:76-76]().
3.  **Clear Props**: When an animation finishes, use `clearProps: "all"` or `clearProps: "transform"` if you need the element to return to its CSS-defined state without inline style interference [skills/gsap-core/SKILL.md:89-89]().
4.  **Avoid Layout Thrashing**: If you must read DOM properties (like `offsetHeight`), do so before starting animations to prevent "Read-Write-Read" cycles that force multiple layouts per frame [skills/gsap-performance/SKILL.md:32-34]().

**Sources:** [skills/gsap-performance/SKILL.md:68-73](), [skills/gsap-core/SKILL.md:89-90]()

---

# Page: High-Frequency Updates & Resource Management

# High-Frequency Updates & Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gsap-performance/SKILL.md](skills/gsap-performance/SKILL.md)
- [skills/gsap-scrolltrigger/SKILL.md](skills/gsap-scrolltrigger/SKILL.md)

</details>



This page focuses on optimizing GSAP animations for high-performance scenarios, specifically addressing patterns that involve rapid updates (like mouse tracking), large-scale element manipulation, and efficient memory lifecycle management. It covers techniques to avoid layout thrashing and minimize the overhead of the GSAP engine during complex interactions.

## High-Frequency Updates with `gsap.quickTo()`

For animations that must update many times per second—such as mouse followers, parallax effects tied to cursor movement, or custom scroll-jacking—creating a new tween on every frame is computationally expensive. `gsap.quickTo()` is the optimized solution for these patterns.

### Implementation and Data Flow
`gsap.quickTo()` creates a reusable function that redirects an existing tween to a new value. This avoids the overhead of object instantiation, property parsing, and internal initialization that occurs with standard `gsap.to()` calls.

| Feature | `gsap.to()` | `gsap.quickTo()` |
| :--- | :--- | :--- |
| **Creation** | New tween per call | One-time initialization |
| **Overhead** | High (parsing, instantiation) | Low (reusing existing tween) |
| **Use Case** | Discrete animations | Continuous updates (Mouse, Sensors) |

**Example: Mouse Follower Pattern**
```javascript
// 1. Initialize the quickTo functions once
const xTo = gsap.quickTo(".cursor", "x", { duration: 0.4, ease: "power3" });
const yTo = gsap.quickTo(".cursor", "y", { duration: 0.4, ease: "power3" });

// 2. Call the returned functions in the high-frequency event listener
window.addEventListener("mousemove", (e) => {
  xTo(e.clientX);
  yTo(e.clientY);
});
```

### QuickTo Lifecycle
The following diagram illustrates how `gsap.quickTo` bridges the gap between high-frequency DOM events and the GSAP render loop.

**Diagram: quickTo Event Pipeline**
```mermaid
graph TD
    subgraph "Event Space"
        ME["'mousemove' Event"] -->|e.clientX| QX["xTo(value)"]
        ME -->|e.clientY| QY["yTo(value)"]
    end

    subgraph "Code Entity Space"
        QX -->|"Internal Tween"| T1["gsap.quickTo() instance"]
        QY -->|"Internal Tween"| T2["gsap.quickTo() instance"]
    end

    subgraph "GSAP Core"
        T1 -->|"Update Target"| DOM["Target Element Property"]
        T2 -->|"Update Target"| DOM
    end
```
**Sources:** [skills/gsap-performance/SKILL.md:42-54](), [skills/gsap-performance/SKILL.md:71-71]()

---

## Batching and Layout Thrashing

Layout thrashing occurs when code interleaves "reads" (e.g., `offsetHeight`, `getBoundingClientRect`) and "writes" (e.g., `element.style.transform`). This forces the browser to recalculate styles and layout multiple times in a single frame.

### Batching Strategies
1.  **Internal Batching:** GSAP automatically batches its own property writes to the end of the frame tick.
2.  **Read/Write Separation:** When writing custom logic alongside GSAP, perform all DOM measurements first, then execute GSAP tweens.
3.  **ScrollTrigger.batch():** When many elements enter the viewport simultaneously, use `ScrollTrigger.batch()` to group their animations into a single stagger rather than triggering dozens of individual tweens at slightly different times.

**Sources:** [skills/gsap-performance/SKILL.md:32-34](), [skills/gsap-scrolltrigger/SKILL.md:79-81]()

---

## Efficient List & Element Management

When dealing with large sets of elements (e.g., long lists, grids, or particle-like UI), the method of initialization significantly impacts startup performance and memory usage.

### Staggers vs. Loops
Always prefer GSAP's built-in `stagger` property over manual `.forEach()` loops. Staggering allows GSAP to manage a single tween or timeline for multiple targets, reducing the number of active objects in the engine.

```javascript
// ✅ High Performance (Single Tween)
gsap.to(".list-item", { x: 100, stagger: 0.1 });

// ❌ Lower Performance (N Tweens)
document.querySelectorAll(".list-item").forEach((el, i) => {
  gsap.to(el, { x: 100, delay: i * 0.1 });
});
```

### Virtualization and Off-Screen Culling
For lists with hundreds of items, animating every element—even those off-screen—wastes CPU cycles.
*   **Kill Off-screen Tweens:** Use `ScrollTrigger` to `kill()` or `pause()` animations when they leave the viewport.
*   **Virtualization:** Only render and animate elements currently within or near the viewport.

**Sources:** [skills/gsap-performance/SKILL.md:36-40](), [skills/gsap-performance/SKILL.md:63-65](), [skills/gsap-performance/SKILL.md:70-70]()

---

## ScrollTrigger Resource Management

`ScrollTrigger` is a powerful tool but can become a bottleneck if not managed correctly, particularly regarding layout calculations.

### Refresh Debouncing and Priority
`ScrollTrigger.refresh()` recalculates the positions of all triggers. This is an expensive operation.
*   **Avoid Over-refreshing:** Do not call `.refresh()` on every window resize event. GSAP handles basic resizing; only call it manually when the DOM structure changes (e.g., after an accordion opens or data loads).
*   **Refresh Priority:** Use `refreshPriority` to ensure triggers are calculated in the correct order (top-to-bottom), which prevents layout shifting during the calculation phase.

### Cleanup Lifecycle
In Single Page Applications (SPAs) or dynamic environments, failing to kill `ScrollTrigger` instances leads to memory leaks and "ghost" scroll behaviors.

**Diagram: ScrollTrigger Resource Lifecycle**
```mermaid
sequenceDiagram
    participant Component
    participant ST as ScrollTrigger.create()
    participant Engine as GSAP Global Cache

    Component->>ST: Initialize with trigger & scrub
    ST->>Engine: Register instance & add event listeners
    Note over ST, Engine: Active Scroll Monitoring
    Component->>Component: Unmount / Route Change
    Component->>ST: .kill()
    ST->>Engine: Remove listeners & delete instance
    Note over Engine: Memory Freed
```

**Sources:** [skills/gsap-scrolltrigger/SKILL.md:59-61](), [skills/gsap-scrolltrigger/SKILL.md:111-113](), [skills/gsap-performance/SKILL.md:56-60](), [skills/gsap-performance/SKILL.md:72-72]()

---

## Summary of Best Practices

| Category | Recommended | Discouraged |
| :--- | :--- | :--- |
| **High-Freq** | `gsap.quickTo()` | `gsap.to()` inside listeners |
| **DOM Access** | Batch reads, then write via GSAP | Interleaving `element.offsetWidth` and `gsap.to` |
| **Sequencing** | Reuse Timelines | Creating new Timelines every frame |
| **Multiple Items** | `stagger` property | `.forEach()` loops with delays |
| **Scroll** | Debounced `ScrollTrigger.refresh()` | Calling `.refresh()` on every small UI change |
| **Cleanup** | `tween.kill()`, `ST.kill()` | Allowing animations to persist off-screen |

**Sources:** [skills/gsap-performance/SKILL.md:67-79]()

---

# Page: Reference Examples

# Reference Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/react/App.jsx](examples/react/App.jsx)
- [examples/vanilla/main.js](examples/vanilla/main.js)

</details>



The `examples/` directory provides minimal, canonical implementations of the GSAP skills defined in this repository. These examples serve as a "Ground Truth" for both human developers and AI agents to verify correct syntax, plugin registration, and framework-specific lifecycle management [examples/README.md:1-17]().

## Directory Structure

The reference examples are split into two primary paradigms: Vanilla JavaScript (for standard DOM manipulation) and React (for modern component-based architectures).

| Environment | Path | Key Technologies | Primary Patterns |
| :--- | :--- | :--- | :--- |
| **Vanilla** | `examples/vanilla/` | HTML5, ESM, GSAP CDN | `gsap.to`, `gsap.timeline`, `ScrollTrigger` |
| **React** | `examples/react/` | Vite, `@gsap/react`, `useGSAP` | `scope`, `containerRef`, automatic cleanup |

Sources: [examples/README.md:5-15]()

## System-to-Code Mapping

The following diagrams illustrate how the conceptual "Skills" map to specific implementations within the reference codebase.

### Vanilla Implementation Mapping
This diagram shows how core GSAP concepts are instantiated in a standard browser environment.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Tweening"]
        B["Sequencing"]
        C["Scroll Interaction"]
    end

    subgraph "Code Entity Space (vanilla/main.js)"
        A --> D["gsap.to('#single', ...)"]
        B --> E["gsap.timeline({ defaults })"]
        C --> F["gsap.registerPlugin(ScrollTrigger)"]
        F --> G["scrollTrigger: { trigger, scrub }"]
    end
```
Sources: [examples/vanilla/main.js:8-32]()

### React Implementation Mapping
This diagram shows the relationship between React's lifecycle and GSAP's execution context.

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Scoped Selectors"]
        I["Lifecycle Cleanup"]
        J["Direct Ref Access"]
    end

    subgraph "Code Entity Space (react/App.jsx)"
        H --> K["useGSAP(..., { scope: containerRef })"]
        I --> L["useGSAP() automatic revert"]
        J --> M["gsap.to(boxRef.current, ...)"]
    end
```
Sources: [examples/react/App.jsx:12-23]()

---

## [Vanilla JavaScript Example](#6.1)

The vanilla implementation demonstrates how to use GSAP without a build step, utilizing ESM imports directly from a CDN [examples/vanilla/main.js:5-6](). It covers the foundational "Big Three" patterns:
1.  **Basic Tweens**: Using `x` (transform alias) and `autoAlpha` (combined opacity/visibility) [examples/vanilla/main.js:10-16]().
2.  **Timelines**: Implementing `defaults` to reduce code repetition and using the `position parameter` (e.g., `+=0.2`, `-=0.1`) for precise sequencing [examples/vanilla/main.js:18-22]().
3.  **ScrollTrigger**: Attaching scroll logic directly to a timeline rather than individual tweens to ensure synchronized scrubbing [examples/vanilla/main.js:24-32]().

For details, see [Vanilla JavaScript Example](#6.1).

## [React Example (Vite + @gsap/react)](#6.2)

The React implementation focuses on the modern `useGSAP()` hook, which is the industry standard for handling GSAP in a React environment [examples/react/App.jsx:6](). Key patterns include:
1.  **Scoping**: Using `containerRef` to ensure GSAP selectors (like `.item`) only target elements within the specific component, preventing global selector leaks [examples/react/App.jsx:16-23]().
2.  **Refs**: Combining `useRef` for direct element access with GSAP tweens [examples/react/App.jsx:19]().
3.  **Automatic Cleanup**: Leveraging the hook's ability to automatically revert animations and kill ScrollTriggers when the component unmounts [examples/react/App.jsx:2-4]().

For details, see [React Example (Vite + @gsap/react)](#6.2).

---
Sources:
- [examples/README.md:1-17]()
- [examples/vanilla/main.js:1-37]()
- [examples/react/App.jsx:1-47]()

---

# Page: Vanilla JavaScript Example

# Vanilla JavaScript Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/vanilla/index.html](examples/vanilla/index.html)
- [examples/vanilla/main.js](examples/vanilla/main.js)

</details>



The `examples/vanilla/` directory serves as the canonical reference for implementing GreenSock Animation Platform (GSAP) patterns in a standard browser environment without the overhead of modern frameworks. It demonstrates the fundamental "skills" required for performant animations, including plugin registration, sequencing via timelines, and scroll-driven interactions.

## Core Implementation Strategy

The example utilizes ES modules (ESM) loaded via CDN, ensuring that the code remains modern and portable. The logic is separated into a standard `index.html` structure and a `main.js` controller.

### Dependency Management and Initialization
The implementation uses the `https://cdn.jsdelivr.net/npm/gsap` CDN to import the core `gsap` object and the `ScrollTrigger` plugin [examples/vanilla/main.js:5-6](). 

A critical step in any GSAP project is the registration of plugins. This informs the GSAP core about the existence of the plugin, allowing it to be used within tween and timeline configuration objects [examples/vanilla/main.js:8]().

| Feature | Implementation | Purpose |
| :--- | :--- | :--- |
| **Import Method** | `import { gsap } from "..."` | ESM-based CDN loading [examples/vanilla/main.js:5-6]() |
| **Plugin Registration** | `gsap.registerPlugin(ScrollTrigger)` | Activates ScrollTrigger capabilities [examples/vanilla/main.js:8]() |
| **Script Loading** | `<script type="module" src="main.js">` | Enables module support in the browser [examples/vanilla/index.html:31]() |

### Data Flow: From HTML to Animation
The following diagram illustrates how DOM elements defined in `index.html` are targeted and manipulated by the logic in `main.js`.

**DOM-to-GSAP Mapping**
```mermaid
graph TD
    subgraph "index.html (DOM Space)"
        ID_SINGLE["div#single"]
        CLASS_A["div.a"]
        CLASS_B["div.b"]
        CLASS_C["div.c"]
        SEC_SCROLL["section#scroll-section"]
        CLASS_PANEL["div.panel"]
    end

    subgraph "main.js (GSAP Space)"
        GSAP_TO["gsap.to('#single', ...)"]
        TL_MAIN["const tl = gsap.timeline()"]
        TL_SCROLL["const tl2 = gsap.timeline(scrollTrigger)"]
    end

    ID_SINGLE --> GSAP_TO
    CLASS_A --> TL_MAIN
    CLASS_B --> TL_MAIN
    CLASS_C --> TL_MAIN
    SEC_SCROLL --> TL_SCROLL
    CLASS_PANEL --> TL_SCROLL
```
Sources: [examples/vanilla/index.html:19-29](), [examples/vanilla/main.js:11-33]()

---

## Animation Patterns

### 1. Single Tween with `autoAlpha`
The example demonstrates the use of `autoAlpha`, a GSAP-specific property that combines `opacity` and `visibility`. When `autoAlpha` is `0`, GSAP sets `visibility: hidden` to prevent the element from receiving clicks or interfering with the layout, while `opacity: 0` handles the visual transparency [examples/vanilla/main.js:13]().

The tween targets `#single` and applies a transform alias `x` (mapping to `translateX`) for compositor-thread performance [examples/vanilla/main.js:11-16]().

### 2. Timeline Sequencing and Position Parameters
The `gsap.timeline()` constructor is used to create a sequence of animations. The example highlights two key efficiency patterns:
*   **Defaults**: Setting `defaults: { duration: 0.5, ease: "power2" }` at the timeline level prevents repetitive code in child tweens [examples/vanilla/main.js:19]().
*   **Position Parameters**: 
    *   `"+=0.2"`: Starts the animation 0.2 seconds after the previous tween ends [examples/vanilla/main.js:21]().
    *   `"-=0.1"`: Starts the animation 0.1 seconds before the previous tween ends (overlap) [examples/vanilla/main.js:22]().

### 3. Scroll-Driven Timelines
The example implements a `ScrollTrigger` directly on a timeline instance (`tl2`). This is a best practice: the `scrollTrigger` configuration is attached to the timeline itself, rather than individual tweens within that timeline [examples/vanilla/main.js:25-32]().

**ScrollTrigger Configuration Logic**
```mermaid
graph LR
    subgraph "ScrollTrigger Object"
        TRIGGER["trigger: '#scroll-section'"]
        START["start: 'top center'"]
        END["bottom center"]
        SCRUB["scrub: true"]
    end

    subgraph "Timeline tl2"
        T1["Tween 1: x: 100"]
        T2["Tween 2: rotation: 5"]
    end

    TRIGGER --> TL_SYNC["Syncs Timeline Playhead to Scroll Position"]
    SCRUB --> TL_SYNC
    TL_SYNC --> T1
    TL_SYNC --> T2
```
Sources: [examples/vanilla/main.js:25-34]()

---

## Execution and Maintenance

### Local Server Requirement
Because the example uses ES Modules (`import`/`export`), it cannot be run by simply opening the `index.html` file via the `file://` protocol. It requires a local web server to handle the module requests correctly.
*   **Command**: `npx serve examples/vanilla` [examples/vanilla/main.js:3]().

### Layout Refresh
The code includes a commented reference to `ScrollTrigger.refresh()`. This function is vital when dynamic content (like images loading or DOM manipulation) changes the height of the page, as it forces ScrollTrigger to recalculate all trigger positions [examples/vanilla/main.js:36]().

| File Path | Role | Key Entities |
| :--- | :--- | :--- |
| `examples/vanilla/index.html` | Markup & Styles | `#single`, `.box`, `#scroll-section`, `.panel` |
| `examples/vanilla/main.js` | Logic & Animation | `gsap.to`, `gsap.timeline`, `ScrollTrigger` |

Sources: [examples/vanilla/index.html:1-34](), [examples/vanilla/main.js:1-37]()

---

# Page: React Example (Vite + @gsap/react)

# React Example (Vite + @gsap/react)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/react/App.jsx](examples/react/App.jsx)
- [examples/react/index.html](examples/react/index.html)
- [examples/react/main.jsx](examples/react/main.jsx)
- [examples/react/package.json](examples/react/package.json)
- [examples/react/vite.config.js](examples/react/vite.config.js)

</details>



This page provides a technical walkthrough of the React reference implementation located in `examples/react/`. This project demonstrates the canonical integration of GSAP within a React environment using the official `@gsap/react` hook, focusing on scoped selectors, automatic cleanup, and the `useGSAP` lifecycle.

## Project Structure and Dependencies

The example is built using **Vite** as the build tool and development server. The project configuration ensures that React and GSAP are properly bundled and that the `useGSAP` hook is available for component lifecycles.

### Dependency Manifest
The `package.json` file defines the necessary environment for running GSAP in React:

| Dependency | Version | Role |
| :--- | :--- | :--- |
| `gsap` | `^3.14.2` | The core animation engine [examples/react/package.json:13-13](). |
| `@gsap/react` | `^2.1.2` | The official React hook wrapper for GSAP [examples/react/package.json:12-12](). |
| `react` / `react-dom` | `^18.3.1` | The UI library and DOM renderer [examples/react/package.json:14-15](). |
| `vite` | `^5.4.10` | Build tool providing the `dev` and `build` scripts [examples/react/package.json:7-19](). |

**Sources:**
- [examples/react/package.json:1-22]()
- [examples/react/vite.config.js:1-8]()

---

## Entry Point and Initialization

The application follows standard React 18 initialization patterns. The entry point is `main.jsx`, which mounts the `App` component into the DOM.

### Implementation Details
1.  **Mounting**: The root element is selected by ID and initialized via `ReactDOM.createRoot` [examples/react/main.jsx:5-5]().
2.  **Strict Mode**: The application is wrapped in `<React.StrictMode>`, which is critical for GSAP testing as it triggers double-invocations of effects to ensure cleanup logic is robust [examples/react/main.jsx:6-8]().
3.  **HTML Shell**: The `index.html` file provides the `#root` container and loads the `main.jsx` module [examples/react/index.html:9-10]().

**Sources:**
- [examples/react/main.jsx:1-10]()
- [examples/react/index.html:1-13]()

---

## Component Implementation: App.jsx

The `App.jsx` file demonstrates the core "GSAP in React" pattern. It avoids common pitfalls like manual cleanup or global selectors by utilizing the `useGSAP` hook and scoping.

### Diagram: React to GSAP Data Flow
This diagram illustrates how React refs and hooks interface with the GSAP engine within the `App` component.

"React Component Lifecycle"
```mermaid
graph TD
    subgraph "React Space"
        A["App Component"] --> B["useRef(null)"]
        B --> C["containerRef"]
        B --> D["boxRef"]
    end

    subgraph "GSAP Space"
        E["useGSAP() Hook"]
        F["gsap.to()"]
        G["gsap.from()"]
    end

    C -- "scope: containerRef" --> E
    D -- "boxRef.current" --> F
    E -- "Executes" --> F
    E -- "Executes" --> G
    G -- "'.item' (Scoped)" --> H["DOM Elements"]
```
**Sources:**
- [examples/react/App.jsx:12-23]()

### Key Implementation Patterns

#### 1. Plugin Registration
The `useGSAP` hook is registered as a plugin to the core `gsap` object. This allows GSAP to handle hook-specific logic internally.
- **Call site**: `gsap.registerPlugin(useGSAP)` [examples/react/App.jsx:10-10]().

#### 2. Scoping with containerRef
To prevent GSAP from selecting elements outside the component (which can cause bugs in SPAs), the `useGSAP` hook utilizes a `scope` property.
- **Definition**: `const containerRef = useRef(null)` [examples/react/App.jsx:13-13]().
- **Assignment**: The ref is attached to the outer `div` [examples/react/App.jsx:26-26]().
- **Configuration**: The ref is passed into the `useGSAP` config object: `{ scope: containerRef }` [examples/react/App.jsx:22-22]().

#### 3. Targeting Elements
The example shows two ways to target elements within the scoped block:
- **Direct Ref**: Using `boxRef.current` for a specific element [examples/react/App.jsx:19-19]().
- **Scoped Selector**: Using a string selector `".item"`. Because the hook is scoped to `containerRef`, this only finds elements with class `item` inside that container [examples/react/App.jsx:20-20]().

#### 4. Automatic Cleanup
The `useGSAP` hook automatically handles the cleanup of all animations created within its callback. When the `App` component unmounts, all tweens are reverted to their pre-animation state, preventing memory leaks and "ghost" animations [examples/react/App.jsx:16-23]().

**Sources:**
- [examples/react/App.jsx:5-46]()

---

## Execution and Workflow

To run the React example, navigate to the directory and use the Vite scripts defined in `package.json`.

### Diagram: Build and Run Process
This diagram maps the natural language commands to the underlying scripts and file entities.

"Command to Execution Mapping"
```mermaid
graph LR
    subgraph "User Actions"
        Command1["'npm install'"]
        Command2["'npm run dev'"]
    end

    subgraph "System Operations"
        Install["Reads package.json"]
        Dev["Runs vite executable"]
        Config["Loads vite.config.js"]
        Entry["Loads index.html"]
    end

    Command1 --> Install
    Command2 --> Dev
    Dev --> Config
    Dev --> Entry
```

### Steps to Run
1.  Navigate to the directory: `cd examples/react`
2.  Install dependencies: `npm install` [examples/react/package.json:11-20]()
3.  Start the development server: `npm run dev` [examples/react/package.json:7-7]()
4.  Open the local URL provided by Vite (typically `http://localhost:5173`).

**Sources:**
- [examples/react/package.json:6-10]()
- [examples/react/vite.config.js:1-8]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/gsap-core/SKILL.md](skills/gsap-core/SKILL.md)
- [skills/gsap-frameworks/SKILL.md](skills/gsap-frameworks/SKILL.md)
- [skills/gsap-performance/SKILL.md](skills/gsap-performance/SKILL.md)
- [skills/gsap-plugins/SKILL.md](skills/gsap-plugins/SKILL.md)
- [skills/gsap-react/SKILL.md](skills/gsap-react/SKILL.md)
- [skills/gsap-scrolltrigger/SKILL.md](skills/gsap-scrolltrigger/SKILL.md)
- [skills/gsap-timeline/SKILL.md](skills/gsap-timeline/SKILL.md)
- [skills/gsap-utils/SKILL.md](skills/gsap-utils/SKILL.md)
- [skills/llms.txt](skills/llms.txt)

</details>



This glossary defines codebase-specific terms, GSAP API names, and technical jargon used within the `gsap-skills` repository. It serves as a reference for onboarding engineers and AI agents to ensure consistent terminology and correct implementation of GSAP patterns across various frameworks.

## Core Concepts & API Terms

| Term | Definition | Reference |
|:---|:---|:---|
| **Tween** | The basic unit of animation. A "Between" that changes properties from a start to an end state over time. | [skills/gsap-core/SKILL.md:46-51]() |
| **Timeline** | A powerful sequencing tool that acts as a container for Tweens and other Timelines, allowing for complex choreography. | [skills/gsap-timeline/SKILL.md:15-22]() |
| **Vars Object** | The configuration object passed to GSAP methods (e.g., `{ x: 100, duration: 1 }`) containing target properties and special properties like `ease` or `onComplete`. | [skills/gsap-core/SKILL.md:53-65]() |
| **Position Parameter** | A flexible argument in timeline methods that controls exactly where an animation is placed in the sequence (absolute, relative, labels, or alignment symbols). | [skills/gsap-timeline/SKILL.md:26-42]() |
| **Stagger** | A property that offsets the start times of multiple targets in a single tween, creating a "following" effect. | [skills/gsap-core/SKILL.md:60-60]() |
| **Control Methods** | Functions used to manipulate playback at runtime, such as `.play()`, `.pause()`, `.reverse()`, `.restart()`, and `.seek()`. | [skills/gsap-timeline/SKILL.md:85-92]() |
| **RegisterPlugin** | A mandatory step for using GSAP plugins (ScrollTrigger, Flip, etc.) to ensure they are recognized by the core engine and not tree-shaken by bundlers. | [skills/gsap-plugins/SKILL.md:15-26]() |

**Sources:** [skills/gsap-core/SKILL.md:46-65](), [skills/gsap-timeline/SKILL.md:15-42](), [skills/gsap-plugins/SKILL.md:15-26]()

---

## Technical Jargon & Abbreviations

### autoAlpha
A GSAP-specific property that combines `opacity` and `visibility`. When `autoAlpha` hits `0`, it sets `visibility: hidden` to prevent pointer events and improve rendering performance.
**Reference:** [skills/gsap-core/SKILL.md:85-85]()

### Context (`gsap.context()`)
A wrapper that records all GSAP animations and ScrollTriggers created within its scope. It is essential for framework integration because it allows for "one-call" cleanup via `ctx.revert()`.
**Reference:** [skills/gsap-react/SKILL.md:63-79](), [skills/gsap-frameworks/SKILL.md:53-54]()

### FLIP
An acronym for **First, Last, Invert, Play**. A technique used by the `Flip` plugin to animate layout changes (like reordering a list) by calculating the delta between two states and animating the transform.
**Reference:** [skills/gsap-plugins/SKILL.md:70-80]()

### Layout Thrashing
A performance bottleneck caused by interleaving DOM "reads" (e.g., `offsetHeight`) and "writes" (e.g., `style.top`), forcing the browser to recalculate the layout multiple times per frame.
**Reference:** [skills/gsap-performance/SKILL.md:32-34]()

### Scrub
A `ScrollTrigger` feature that links the progress of an animation directly to the scrollbar position. It can be a boolean (direct link) or a number (smooth "catch-up" time).
**Reference:** [skills/gsap-scrolltrigger/SKILL.md:52-52]()

**Sources:** [skills/gsap-core/SKILL.md:85-85](), [skills/gsap-react/SKILL.md:63-79](), [skills/gsap-plugins/SKILL.md:70-80](), [skills/gsap-performance/SKILL.md:32-34](), [skills/gsap-scrolltrigger/SKILL.md:52-52]()

---

## System Mapping: Natural Language to Code Entities

The following diagrams bridge high-level animation requirements to specific GSAP code entities and utility functions.

### Animation Strategy Mapping
This diagram maps common UI requirements to the specific GSAP Skill modules and classes.

```mermaid
graph TD
    "Natural Language Requirement" -->|"I need to sequence steps"| TL["gsap.timeline()"]
    "Natural Language Requirement" -->|"I need scroll effects"| ST["ScrollTrigger plugin"]
    "Natural Language Requirement" -->|"I need to math/map values"| UT["gsap.utils"]
    "Natural Language Requirement" -->|"I need to animate React"| RE["useGSAP() hook"]

    subgraph "Code Entity Space"
        TL --- TFile["skills/gsap-timeline/SKILL.md"]
        ST --- SFile["skills/gsap-scrolltrigger/SKILL.md"]
        UT --- UFile["skills/gsap-utils/SKILL.md"]
        RE --- RFile["skills/gsap-react/SKILL.md"]
    end
```
**Sources:** [skills/llms.txt:1-38](), [README.md:64-76]()

### Utility and Performance Mapping
This diagram maps performance optimization terms to the specific GSAP implementation functions.

```mermaid
graph LR
    "User Goal: Optimize Performance" -->|"Avoid Layout Thrashing"| T1["gsap.quickTo()"]
    "User Goal: Optimize Performance" -->|"GPU Acceleration"| T2["force3D: true"]
    "User Goal: Optimize Performance" -->|"Batch DOM updates"| T3["ScrollTrigger.batch()"]
    "User Goal: Optimize Performance" -->|"Cleanup/Memory"| T4["ctx.revert()"]

    subgraph "Implementation Entities"
        T1 --- PFile["skills/gsap-performance/SKILL.md"]
        T2 --- CFile["skills/gsap-core/SKILL.md"]
        T3 --- STFile["skills/gsap-scrolltrigger/SKILL.md"]
        T4 --- FFile["skills/gsap-frameworks/SKILL.md"]
    end
```
**Sources:** [skills/gsap-performance/SKILL.md:42-54](), [skills/gsap-scrolltrigger/SKILL.md:79-92](), [skills/gsap-frameworks/SKILL.md:135-143]()

---

## Utility Function Reference (`gsap.utils`)

GSAP provides a suite of pure mathematical and array helpers. Most follow the **function-form** pattern: if the final value is omitted, the utility returns a reusable function.

| Function | Purpose | Example |
|:---|:---|:---|
| `clamp()` | Restrict a value between min/max. | `gsap.utils.clamp(0, 100, 150) // 100` |
| `mapRange()` | Convert a value from one range to another. | `gsap.utils.mapRange(0, 1, 0, 360, 0.5) // 180` |
| `normalize()` | Map a value to a 0-1 progress. | `gsap.utils.normalize(100, 200, 150) // 0.5` |
| `interpolate()` | Blend between two values (numbers, colors, objects). | `gsap.utils.interpolate("red", "blue", 0.5)` |
| `random()` | Generate random values or pick from arrays. | `gsap.utils.random(-10, 10, true) // Returns function` |
| `snap()` | Snap a value to a grid or an array of values. | `gsap.utils.snap(10, 23) // 20` |
| `distribute()` | Create a function to spread values across a group. | `gsap.utils.distribute({ amount: 1, from: "center" })` |
| `toArray()` | Convert selectors, NodeLists, or JQuery objects to Arrays. | `gsap.utils.toArray(".box")` |

**Sources:** [skills/gsap-utils/SKILL.md:15-155]()

---

## Framework Integration Terminology

### `useGSAP()`
The official React hook for GSAP. It replaces `useEffect` and handles the creation of a `gsap.context()` automatically, ensuring that all animations are reverted when the component unmounts.
**Reference:** [skills/gsap-react/SKILL.md:24-44]()

### `contextSafe()`
A utility provided by `useGSAP()` to wrap functions that create animations *after* the initial render (e.g., click handlers). This ensures those animations are added to the context and cleaned up properly.
**Reference:** [skills/gsap-react/SKILL.md:80-111]()

### `revertOnUpdate`
A configuration option for `useGSAP()` that, when `true`, forces the context to revert and re-run every time the dependency array changes.
**Reference:** [skills/gsap-react/SKILL.md:49-61]()

### `scope`
The second argument in `gsap.context()` or a property in `useGSAP()`. It limits selector queries (like `".box"`) to a specific DOM subtree, preventing "leaky" selectors from affecting elements in other components.
**Reference:** [skills/gsap-frameworks/SKILL.md:121-127]()

**Sources:** [skills/gsap-react/SKILL.md:24-111](), [skills/gsap-frameworks/SKILL.md:121-127]()