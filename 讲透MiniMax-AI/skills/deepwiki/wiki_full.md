# Page: MiniMax Skills — Overview

# MiniMax Skills — Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/logo.png](assets/logo.png)

</details>



The `minimax-skills` repository is a collection of production-grade development skills designed for AI coding agents. These skills provide structured guidance, specialized workflows, and deep API integrations to enable AI agents to perform complex tasks across frontend, full-stack, mobile, document processing, and multimodal media generation domains [README.md:7-8]().

By integrating these skills, AI agents transition from general-purpose code generators to specialized experts capable of following industry-standard design patterns, utilizing the MiniMax Generative Media APIs, and managing complex file formats like PDF, DOCX, and XLSX [README.md:11-29]().

## Core Concept: Skill-Per-Directory Architecture

The repository follows a modular "skill-per-directory" architecture. Each skill is encapsulated within its own directory under the `skills/` path, containing its own prompts, reference guides, and utility scripts. This structure allows AI agents to "discover" and "load" only the specific context required for a given task.

### High-Level Skill Mapping

| Skill Category | Code Directory | Key Capabilities |
|:---|:---|:---|
| **Web & App** | `frontend-dev`, `fullstack-dev` | Next.js, Framer Motion, REST APIs, Auth, MiniMax Media APIs [README.md:13-14]() |
| **Mobile** | `android-native-dev`, `ios-application-dev`, `flutter-dev`, `react-native-dev` | Kotlin/Compose, UIKit/SwiftUI, Flutter 3, Expo/Reanimated [README.md:15-18]() |
| **Graphics & Vision** | `shader-dev`, `gif-sticker-maker`, `vision-analysis` | GLSL Ray Marching, AI GIF stickers, OCR/UI Review [README.md:19-20, 25]() |
| **Documents** | `minimax-pdf`, `minimax-xlsx`, `minimax-docx`, `pptx-generator` | Token-based PDF, OpenXML (Word/Excel), PptxGenJS [README.md:21-24]() |
| **Multimodal** | `minimax-multimodal-toolkit`, `minimax-music-gen`, `buddy-sings`, `minimax-music-playlist` | TTS, Music generation, Video, FFmpeg, Personalized playlists [README.md:26-29]() |

**Sources:** [README.md:9-29]()

## Agent Integration Flow

AI agents consume these skills by linking to the repository's `skills/` directory. Depending on the agent (Claude Code, Cursor, Codex, or OpenCode), this is achieved through plugin marketplace installation or manual symlinking.

### From Natural Language to Code Execution

The following diagram illustrates how a user request moves from a natural language prompt into the specific code entities defined within the `minimax-skills` architecture.

**Diagram: Request-to-Skill Routing**
```mermaid
graph TD
    User["User Request (e.g., 'Build a PDF')"] --> Agent["AI Agent (Claude/Cursor/OpenCode)"]
    Agent --> Manifest["Plugin Manifest (.claude-plugin / .cursor-plugin)"]
    Manifest --> SkillDir["skills/ directory"]
    
    SkillDir --> PDF["minimax-pdf/"]
    SkillDir --> DOCX["minimax-docx/"]
    SkillDir --> Music["minimax-music-gen/"]
    
    PDF --> Scripts["Python/JS Pipeline (render_body.py, palette.py)"]
    Music --> MMXCLI["MiniMax CLI (minimax_music.py)"]
```
**Sources:** [README.md:31-69](), [.cursor-plugin/plugin.json:14]()

## Deployment Model

The repository supports a "clone-and-link" deployment model. Users typically clone the repository to a local directory and then point their AI agent's configuration to the `skills/` folder.

*   **Claude Code:** Uses a dedicated plugin marketplace command [README.md:33-38]().
*   **Cursor:** Requires pointing the "skills path" in settings to the local clone [README.md:40-47]().
*   **Codex/OpenCode:** Utilizes symlinks (`ln -s`) to map the repository skills into the agent's internal configuration directories [README.md:49-58](), [README.md:60-69]().

For detailed setup instructions for each agent, see **[Getting Started & Installation](#1.1)**.

## Plugin Manifests & Discovery

Each supported agent identifies the available skills through manifest files. These files (such as `.claude-plugin/plugin.json` or `.cursor-plugin/plugin.json`) register the `minimax-skills` suite, define keywords for discovery, and provide the entry point for the agent's context-loading mechanism.

**Diagram: Code Entity Association**
```mermaid
graph LR
    subgraph "Agent Configuration Space"
        A[".claude-plugin/plugin.json"]
        B[".cursor-plugin/plugin.json"]
        C[".claude-plugin/marketplace.json"]
    end

    subgraph "Codebase Entity Space"
        D["skills/vision-analysis/SKILL.md"]
        E["skills/frontend-dev/scripts/minimax_image.py"]
        F["skills/pptx-generator/compile.js"]
        G[".claude/skills/pr-review/scripts/validate_skills.py"]
    end

    A --> D
    B --> E
    C --> F
    A --> G
```
**Sources:** [.claude-plugin/plugin.json:1-12](), [.cursor-plugin/plugin.json:1-15](), [.claude-plugin/marketplace.json:1-18]()

For details on manifest schemas and how agents register these tools, see **[Plugin Manifests & Agent Integration](#1.2)**.

---

## Further Reading
*   **[Getting Started & Installation](#1.1)**: Step-by-step guide for all supported agents.
*   **[Plugin Manifests & Agent Integration](#1.2)**: Technical details on how agents recognize and load skills.
*   **[Skill Architecture](#2)**: Deep dive into the internal structure of individual skill directories.
*   **[Contributing & Quality Control](#6)**: How to add new skills and run the `validate_skills.py` script [README.md:82-93]().

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/INSTALL.md](.codex/INSTALL.md)
- [.cursor-plugin/INSTALL.md](.cursor-plugin/INSTALL.md)
- [.opencode/INSTALL.md](.opencode/INSTALL.md)
- [.opencode/INSTALL_zh.md](.opencode/INSTALL_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



MiniMax Skills is a collection of high-performance development and document processing skills designed for AI coding agents. This page provides the technical procedures for installing these skills into supported environments: Claude Code, Cursor, Codex, and OpenCode.

## Overview of Deployment Model

The repository utilizes a **Clone-and-Link** deployment model. Instead of traditional package management, skills are discovered by agents through specific filesystem pointers (symlinks or configuration paths) that resolve to the `skills/` directory within the cloned repository [README.md:40-69](). This architecture ensures that a single `git pull` updates all active skills across multiple agents simultaneously [.opencode/INSTALL.md:53-57]().

### Supported Agents & Integration Methods

| Agent | Integration Method | Configuration File / Path |
| :--- | :--- | :--- |
| **Claude Code** | Native Plugin Marketplace | `claude plugin install` |
| **Cursor** | Manual Path Pointer | `.cursor-plugin/INSTALL.md` |
| **Codex** | Global Symlink | `~/.agents/skills/minimax-skills` |
| **OpenCode** | Directory Symlink | `~/.config/opencode/skills/` |

Sources: [README.md:31-69](), [.opencode/INSTALL.md:1-19](), [.cursor-plugin/INSTALL.md:1-23]()

---

## Installation Procedures

### 1. Claude Code
Claude Code supports native plugin management via its internal marketplace. The installation fetches the manifest and registers the skills within the Claude environment.

```bash
claude plugin marketplace add https://github.com/MiniMax-AI/skills
claude plugin install minimax-skills
```
Sources: [README.md:33-38]()

### 2. Cursor
Cursor requires the repository to be cloned locally. The agent then references the `skills/` subdirectory via the IDE's internal settings.

1. **Clone the repository:**
   ```bash
   git clone https://github.com/MiniMax-AI/skills.git ~/.cursor/minimax-skills
   ```
2. **Configure Settings:** Point the Cursor "skills path" to `~/.cursor/minimax-skills/skills/`.

**Verification:**
Confirm the clone contains the necessary `SKILL.md` discovery files:
```bash
find ~/.cursor/minimax-skills/skills -maxdepth 2 -name SKILL.md
```
Sources: [README.md:40-47](), [.cursor-plugin/INSTALL.md:12-49]()

### 3. Codex
Codex uses a global agent directory. Installation involves creating a symbolic link (or Junction on Windows) from the repository to the Codex discovery folder.

**macOS / Linux:**
```bash
git clone https://github.com/MiniMax-AI/skills.git ~/.codex/minimax-skills
mkdir -p ~/.agents/skills
ln -s ~/.codex/minimax-skills/skills ~/.agents/skills/minimax-skills
```

**Windows (PowerShell):**
```powershell
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.agents\skills"
cmd /c mklink /J "$env:USERPROFILE\.agents\skills\minimax-skills" "$env:USERPROFILE\.codex\minimax-skills\skills"
```
Sources: [README.md:49-58](), [.codex/INSTALL.md:9-26]()

### 4. OpenCode
OpenCode discovers skills by scanning a specific config directory. To maintain the `minimax-` namespace prefix, individual skill directories are linked into the OpenCode skills path.

**macOS / Linux:**
```bash
git clone https://github.com/MiniMax-AI/skills.git ~/.minimax-skills
mkdir -p ~/.config/opencode/skills
for skill in ~/.minimax-skills/skills/*/; do
    skill_name=$(basename "$skill")
    ln -s "$skill" ~/.config/opencode/skills/minimax-"$skill_name"
done
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/MiniMax-AI/skills.git "$env:USERPROFILE\.minimax-skills"
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.config\opencode\skills"
Get-ChildItem "$env:USERPROFILE\.minimax-skills\skills" -Directory | ForEach-Object {
    New-Item -ItemType SymbolicLink -Path "$env:USERPROFILE\.config\opencode\skills\minimax-$($_.Name)" -Target $_.FullName
}
```
Sources: [README.md:60-69](), [.opencode/INSTALL.md:9-30]()

---

## Technical Architecture & Data Flow

The following diagrams illustrate how natural language requests from the user are routed through the Agent's installation path to the specific code entities in the repository.

### Installation Discovery Logic
This diagram shows how the Agent identifies the "Code Entity Space" from the "Natural Language Space".

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User Prompt: 'Use frontend-dev skill'"]
    end

    subgraph "Agent_Runtime_Environment"
        B["Agent Discovery Engine"]
        C["Config Path Pointer (Cursor)"]
        D["Symlink Resolver (OpenCode/Codex)"]
    end

    subgraph "Code_Entity_Space (Repository)"
        E["~/.cursor/minimax-skills/skills/"]
        F["skills/frontend-dev/SKILL.md"]
        G["skills/minimax-pdf/SKILL.md"]
        H["~/.config/opencode/skills/minimax-pdf"]
    end

    A --> B
    B --> C
    C -- "points to" --> E
    E -- "contains" --> F
    B --> D
    D -- "resolves link" --> H
    H -- "targets" --> G
```
Sources: [.cursor-plugin/INSTALL.md:18-21](), [.codex/INSTALL.md:16-20](), [.opencode/INSTALL.md:14-18]()

### Skill Invocation Lifecycle
The data flow from installation to execution.

```mermaid
sequenceDiagram
    participant User
    participant Agent as "AI Agent (Claude/Cursor/OpenCode)"
    participant FS as "Local Filesystem (~/.minimax-skills)"
    participant Git as "GitHub Repository"

    User->>Git: git clone / git pull
    Git-->>FS: Updates /skills/ directory
    User->>Agent: "Create a PDF using minimax-pdf"
    Agent->>FS: Scan symlink path for SKILL.md
    FS-->>Agent: Load skills/minimax-pdf/SKILL.md
    Agent->>User: Executes skill-specific workflow (CREATE/FILL/REFORMAT)
```
Sources: [.opencode/INSTALL.md:53-57](), [.codex/INSTALL.md:53-57](), [README.md:21-21]()

---

## Maintenance and Updates

### Update Lifecycle
Because the installation relies on symbolic links or direct path pointers, updating the skills does not require re-installation or re-linking. Performing a `git pull` in the root of the cloned repository immediately makes new logic and prompts available to the agents [.opencode/INSTALL.md:57](), [.codex/INSTALL.md:57]().

```bash
# Update all installed skills
cd ~/.minimax-skills # or your clone path
git pull
```

### Verification
To verify that the installation was successful, restart the agent and use the following prompt:
> "List available skills"

The agent should respond with the list of skills (e.g., `frontend-dev`, `shader-dev`, `minimax-pdf`) found in the `skills/` directory [.opencode/INSTALL.md:36]().

### Troubleshooting
*   **Skills not found:** Verify symlinks exist (e.g., `ls -la ~/.config/opencode/skills/`). Ensure that the `SKILL.md` file exists within each subdirectory of `skills/`. This file acts as the discovery gate for the agent [.opencode/INSTALL.md:77-81]().
*   **Windows Symlinks:** Creating symbolic links on Windows may require administrator privileges or Developer Mode enabled [.opencode/INSTALL.md:32](). Use `cmd /c mklink /J` for directory junctions in Codex installations [.codex/INSTALL.md:25]().

Sources: [.opencode/INSTALL.md:53-81](), [.codex/INSTALL.md:53-62](), [.cursor-plugin/INSTALL.md:59-71]()

---

# Page: Plugin Manifests & Agent Integration

# Plugin Manifests & Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/INSTALL.md](.cursor-plugin/INSTALL.md)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [.opencode/INSTALL.md](.opencode/INSTALL.md)
- [.opencode/INSTALL_zh.md](.opencode/INSTALL_zh.md)
- [assets/logo.png](assets/logo.png)

</details>



This page details the technical implementation of the manifest files that register `minimax-skills` with various AI agents, including Claude Code, Cursor, and OpenCode. It explains the schema requirements and how these manifests act as the entry point for agent-based skill discovery and path resolution.

## Manifest Architecture Overview

MiniMax Skills uses a "pointer-based" integration model. Instead of bundling code directly into the agent's core, the repository provides manifest files in specific hidden directories (`.cursor-plugin`, `.claude-plugin`, `.opencode`). These files define the metadata, keywords, and the file system path where the actual skill logic resides.

### Integration Data Flow

The following diagram illustrates how an AI agent resolves the skills library using the manifest and how natural language triggers map to specific code entities.

**Agent-to-Skill Resolution & Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User: 'Create a shader'"]
        NL2["User: 'Make a PDF'"]
        NL3["User: 'Build Android app'"]
    end

    subgraph "Agent Discovery Engine"
        A["Agent Runtime"] -- "Scans Workspace" --> B["Manifest Discovery"]
        B -- "Reads Metadata" --> C[".cursor-plugin/plugin.json"]
        B -- "Reads Metadata" --> D[".claude-plugin/plugin.json"]
    end

    subgraph "Code Entity Space: Manifests"
        C -- "keywords: ['shader', 'pdf']" --> K1["Keyword Matcher"]
        C -- "skills pointer: ./skills/" --> P1["Path Resolver"]
    end

    subgraph "Code Entity Space: Skill Logic"
        P1 -- "Resolves to" --> S1["skills/shader-dev/SKILL.md"]
        P1 -- "Resolves to" --> S2["skills/minimax-pdf/SKILL.md"]
        P1 -- "Resolves to" --> S3["skills/android-native-dev/SKILL.md"]
    end

    NL1 --> K1
    NL2 --> K1
    NL3 --> K1
    K1 --> S1
    K1 --> S2
    K1 --> S3
```
**Sources:**
- [.cursor-plugin/plugin.json:1-15]()
- [.claude-plugin/plugin.json:1-12]()
- [.opencode/INSTALL.md:79-81]()

---

## The plugin.json Schema

The `plugin.json` file is the primary registration entity for Cursor and Claude Code. It follows a schema that combines standard package metadata with agent-specific pointers.

### Key Fields and Implementation
| Field | Description | Implementation |
| :--- | :--- | :--- |
| `name` | Internal identifier for the skill set. | `"minimax-skills"` [[.cursor-plugin/plugin.json:2](), [.claude-plugin/plugin.json:2]()] |
| `keywords` | Array of strings used by the agent to trigger skill selection. | 23 tags including `music`, `audio`, `video`, `image`. [[.cursor-plugin/plugin.json:12](), [.claude-plugin/plugin.json:11]()] |
| `skills` | Relative path pointer to the directory containing `SKILL.md` files. | `"./skills/"` [[.cursor-plugin/plugin.json:14]()] |
| `logo` | Path to the visual asset for marketplace display. | `"assets/logo.png"` [[.cursor-plugin/plugin.json:13]()] |

### Code Entity Association
The `keywords` array serves as the bridge between the agent's natural language understanding and the code entities. When a user mentions "music" or "audio", the agent maps these to the music-related skill directories (e.g., `minimax-music-gen`) via the `skills` pointer in `[.cursor-plugin/plugin.json:14]()`.

**Sources:**
- [.cursor-plugin/plugin.json:1-15]()
- [.claude-plugin/plugin.json:1-12]()

---

## OpenCode Integration & Symlinking

OpenCode utilizes a directory-scanning approach rather than a single JSON manifest. Integration is achieved through a symbolic link pattern that points OpenCode's internal skill directory to the cloned repository.

### Symlink Implementation
The installation scripts automate the creation of links for every subdirectory within `skills/`. This allows the agent to discover individual `SKILL.md` files as standalone capabilities.

**OpenCode Skill Discovery Flow**
```mermaid
graph LR
    subgraph "Host File System"
        R["~/.minimax-skills/skills/"]
        R1["skills/frontend-dev/"]
        R2["skills/fullstack-dev/"]
    end

    subgraph "OpenCode Configuration Space"
        OC["~/.config/opencode/skills/"]
        L1["minimax-frontend-dev"] -- "Symlink" --> R1
        L2["minimax-fullstack-dev"] -- "Symlink" --> R2
    end

    subgraph "Agent Logic"
        SCAN["OpenCode Runtime"] -- "Reads" --> L1
        SCAN -- "Validates" --> V["Check for SKILL.md"]
    end
```
**Sources:**
- [.opencode/INSTALL.md:14-18]()
- [.opencode/INSTALL.md:79-81]()

---

## Claude Marketplace Manifest

For distribution within the Claude ecosystem, the `marketplace.json` file provides high-level metadata and defines the source of the plugin.

- **Plugin Definition:** The `plugins` array lists `minimax-skills` as a versioned entity `[1.0.0]`. [[.claude-plugin/marketplace.json:9-11]()]
- **Source Pointer:** The `source` field is set to `./`, indicating the root of the repository is the entry point for the plugin logic. [[.claude-plugin/marketplace.json:12]()]

**Sources:**
- [.claude-plugin/marketplace.json:1-19]()

---

## Keywords and Discovery Logic

The `keywords` field in `[.cursor-plugin/plugin.json:12]()` and `[.claude-plugin/plugin.json:11]()` is critical for agent "gatekeeping." The agent uses these tokens to decide whether to load the MiniMax Skills library into its active context. 

The implementation includes:
1. **Domain Keywords:** `frontend`, `fullstack`, `android`, `ios`.
2. **Format Keywords:** `pdf`, `pptx`, `xlsx`, `docx`.
3. **Media Modality Keywords:** `video`, `image`, `audio`, `music`.
4. **Specialized Keywords:** `shader`, `gif`, `sticker`.
5. **Brand Keywords:** `minimax`.

**Sources:**
- [.cursor-plugin/plugin.json:12-12]()
- [.claude-plugin/plugin.json:11-11]()

## Asset Management

Manifests refer to static assets for agent UI rendering. The primary asset is the `logo.png`, which is stored in the root `assets/` directory and referenced by the Cursor manifest.

- **Logo Reference:** Referenced in `[.cursor-plugin/plugin.json:13]()`.
- **File Location:** Physical file at `[assets/logo.png]()`.
- **Asset Metadata:** The logo contains C2PA metadata indicating it was "Made with Google AI". [[assets/logo.png:3-8]()]

**Sources:**
- [.cursor-plugin/plugin.json:13-13]()
- [assets/logo.png:1-58]()

---

# Page: Skill Architecture

# Skill Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/pr-review/SKILL.md](.claude/skills/pr-review/SKILL.md)
- [.claude/skills/pr-review/references/quality-guidelines.md](.claude/skills/pr-review/references/quality-guidelines.md)
- [.claude/skills/pr-review/references/structure-rules.md](.claude/skills/pr-review/references/structure-rules.md)
- [.claude/skills/pr-review/scripts/validate_skills.py](.claude/skills/pr-review/scripts/validate_skills.py)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



This page provides a high-level overview of how individual skills within the `minimax-skills` repository are structured, discovered, and invoked by AI agents. The architecture relies on a standardized directory layout and a manifest-driven discovery mechanism to ensure consistent behavior across different development domains.

## Skill Structure and Directory Layout

Every skill in the repository follows a strict directory convention. This modularity allows AI agents to load only the context necessary for a specific task. A standard skill directory typically contains the following components:

*   **`SKILL.md`**: The mandatory entry point and instruction set for the AI agent [CONTRIBUTING.md:43-43]().
*   **`references/`**: Optional detailed reference documents, often split to manage context window limits [CONTRIBUTING.md:44-45]().
*   **`scripts/`**: Optional executable utilities (Python, Node.js, etc.) that perform the heavy lifting, such as API calls or file transformations [CONTRIBUTING.md:46-47]().
*   **`requirements.txt`**: Required if a `scripts/` directory exists to define dependencies [CONTRIBUTING.md:48-48]().

### Discovery Gate: SKILL.md

The `SKILL.md` file serves as the "discovery gate." Agents identify a valid skill by scanning the configured skills path for this file and parsing its YAML frontmatter [CONTRIBUTING.md:54-70]().

**Natural Language to Code Entity Mapping**

The following diagram illustrates how the system bridges user intent to specific code entities within the repository structure.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent: 'Create a Funko-style GIF'"]
    end

    subgraph "Discovery & Logic Gate"
        SKILL_MD["SKILL.md [YAML Frontmatter]"]
        Trigger["description: '...trigger: GIF, .gif...'"]
    end

    subgraph "Code Entity Space"
        Dir["skills/gif-sticker-maker/"]
        Script["scripts/minimax_video.py"]
        Ref["references/prompt-templates.md"]
    end

    UserIntent --> Trigger
    Trigger --> SKILL_MD
    SKILL_MD -- "Loads" --> Dir
    Dir --> Script
    Dir --> Ref
```

**Sources:** [CONTRIBUTING.md:41-49](), [CONTRIBUTING.md:54-70](), [.claude/skills/pr-review/references/quality-guidelines.md:13-22]()

## Manifest and Validation

The `SKILL.md` file must contain a YAML frontmatter block. This metadata is critical for the agent's routing logic.

| Field | Requirement | Purpose |
| :--- | :--- | :--- |
| `name` | Mandatory | Must match the directory name exactly [CONTRIBUTING.md:58-58](). |
| `description` | Mandatory | Defines the "trigger conditions" used by the agent to activate the skill [CONTRIBUTING.md:59-62](). |
| `metadata` | Recommended | Includes `version`, `category`, and `sources` [CONTRIBUTING.md:64-69](). |

To maintain architectural integrity, the repository uses `validate_skills.py` to enforce these rules, checking for directory naming, frontmatter presence, and the absence of hardcoded secrets [scripts/validate_skills.py:113-161]().

**Sources:** [CONTRIBUTING.md:54-78](), [.claude/skills/pr-review/scripts/validate_skills.py:113-161]()

## Skill Invocation Architecture

The transition from a high-level request to technical implementation is governed by the specialized instructions within each skill's manifest.

```mermaid
graph TD
    User["User Prompt"] --> Agent["AI Agent (Claude Code/Cursor/OpenCode)"]
    Agent --> Registry["Skill Registry (~/.config/opencode/skills/*)"]
    Registry --> Match{"Match SKILL.md description?"}
    
    Match -- "frontend-dev" --> FE["skills/frontend-dev/SKILL.md"]
    Match -- "vision-analysis" --> VS["skills/vision-analysis/SKILL.md"]
    Match -- "minimax-music-gen" --> MG["skills/minimax-music-gen/SKILL.md"]
    
    FE --> FE_Code["React/Next.js Workflow"]
    VS --> VS_Tool["minimax-coding-plan-mcp"]
    MG --> MG_Script["minimax_music.py"]
```

**Sources:** [README.md:11-29](), [CONTRIBUTING.md:72-76](), [.claude/skills/pr-review/references/quality-guidelines.md:13-22]()

## Skill Categories

The repository organizes skills into several specialized categories, each with its own technical stack and workflow.

### Application Development
These skills focus on building user-facing applications across web and mobile platforms.
*   **Frontend Development**: Focuses on React, Next.js, and Tailwind CSS, integrated with MiniMax media APIs. For details, see [Frontend Development Skill](#2.1).
*   **Full-Stack Development**: Manages the bridge between frontend and backend, focusing on REST APIs and auth. For details, see [Full-Stack Development Skill](#2.2).
*   **Mobile Development**: Covers Android (Kotlin), iOS (Swift), Flutter, and React Native. For details, see [Mobile Development Skills](#2.3).

### Creative & Multimedia
These skills leverage specialized rendering engines or MiniMax generative APIs.
*   **Shader Development**: Provides a library of GLSL techniques for visual effects. For details, see [Shader Development Skill](#2.4).
*   **GIF Sticker Maker**: Specialized workflow for generating animated stickers. For details, see [GIF Sticker Maker Skill](#2.5).
*   **Vision Analysis**: Uses MiniMax VL API for image extraction and UI review. For details, see [Vision Analysis Skill](#2.6).

### Document Processing
These skills handle the creation and manipulation of professional document formats via code-driven pipelines.
*   **PDF/Word/Excel/PPTX**: Specialized pipelines (e.g., `minimax-pdf`, `minimax-xlsx`) for generating and editing Office documents. For details, see [Document Processing Skills](#3).

**Sources:** [README.md:11-29](), [README_zh.md:11-29]()

---

# Page: Frontend Development Skill

# Frontend Development Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [skills/frontend-dev/scripts/minimax_image.py](skills/frontend-dev/scripts/minimax_image.py)
- [skills/frontend-dev/scripts/minimax_music.py](skills/frontend-dev/scripts/minimax_music.py)
- [skills/frontend-dev/scripts/minimax_tts.py](skills/frontend-dev/scripts/minimax_tts.py)
- [skills/frontend-dev/scripts/minimax_video.py](skills/frontend-dev/scripts/minimax_video.py)

</details>



The `frontend-dev` skill is a comprehensive development framework designed for AI agents to build high-end, production-quality web applications. It transcends basic UI coding by integrating premium design principles, cinematic animations, AI-driven media generation, and persuasive copywriting frameworks.

## Core Technology Stack

The skill enforces a modern, high-performance stack optimized for rapid iteration and visual excellence.

| Layer | Technology |
| :--- | :--- |
| **Framework** | React / Next.js (App Router preferred) |
| **Styling** | Tailwind CSS |
| **Animation** | Framer Motion (UI transitions), GSAP (complex timelines) |
| **Creative Coding** | p5.js, Three.js, Canvas API |
| **Media Assets** | MiniMax API (Image, Video, TTS, Music) |

Sources: [README.md:13-13](), [README_zh.md:13-13]()

## Technical Architecture & Data Flow

The `frontend-dev` skill operates as an orchestrator between user requirements and various specialized generation engines. It bridges "Natural Language Space" (user prompts) to "Code Entity Space" by mapping intent to specific libraries and API scripts.

### Media Generation Pipeline

When a project requires custom assets, the skill invokes specialized Python scripts to interface with MiniMax services. These scripts handle authentication via `MINIMAX_API_KEY` and routing via `MINIMAX_API_BASE` [skills/frontend-dev/scripts/minimax_image.py:20-25]().

**Media Asset Generation Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Requirements"]
        AIDA["AIDA Copywriting Framework"]
    end

    subgraph "Code Entity Space"
        FE_Skill["frontend-dev Skill"]
        MM_Img["minimax_image.py"]
        MM_Vid["minimax_video.py"]
        MM_TTS["minimax_tts.py"]
        MM_Mus["minimax_music.py"]
    end

    UserPrompt --> FE_Skill
    FE_Skill --> AIDA
    FE_Skill -- "generate_image()" --> MM_Img
    FE_Skill -- "create_task() & poll_task()" --> MM_Vid
    FE_Skill -- "tts()" --> MM_TTS
    FE_Skill -- "generate_music()" --> MM_Mus

    MM_Img --> Assets["/public/assets/"]
    MM_Vid --> Assets
    MM_TTS --> Assets
    MM_Mus --> Assets
```
Sources: [README.md:13-13](), [skills/frontend-dev/scripts/minimax_image.py:39-47](), [skills/frontend-dev/scripts/minimax_video.py:46-78](), [skills/frontend-dev/scripts/minimax_tts.py:29-42](), [skills/frontend-dev/scripts/minimax_music.py:29-40]()

## Key Implementation Pillars

### 1. Cinematic Animations (Framer Motion & GSAP)
The skill prioritizes "cinematic" feel over standard transitions. 
*   **Framer Motion:** Used for declarative, component-level animations such as layout transitions, hover states, and gesture-based interactions.
*   **GSAP (GreenSock):** Reserved for complex, non-linear sequences and high-performance scroll-triggered animations where fine-grained timeline control is required.

### 2. AIDA Copywriting Framework
The skill integrates the **AIDA** (Attention, Interest, Desire, Action) framework to ensure that generated frontend content is not just functional but persuasive:
*   **Attention:** High-impact headers and hero sections.
*   **Interest:** Engaging features and storytelling.
*   **Desire:** Social proof, high-quality AI imagery, and benefit-driven copy.
*   **Action:** Optimized Call-to-Action (CTA) components.

### 3. Generative Art & Canvas
For unique visual identities, the skill utilizes:
*   **p5.js:** Integrated into React components for procedural backgrounds and interactive generative art.
*   **Canvas Fonts:** Dynamic rendering of stylized text and custom typography effects directly on the HTML5 Canvas.

### 4. MiniMax API Integration
The skill leverages the MiniMax ecosystem to generate unique, copyright-free assets on the fly. The implementation is handled by a suite of Python utilities:

| Script | Primary Function | Key Parameters |
| :--- | :--- | :--- |
| `minimax_image.py` | Synchronous image generation [skills/frontend-dev/scripts/minimax_image.py:39-47]() | `prompt`, `aspect_ratio` (1:1, 16:9, etc.), `model` (image-01) |
| `minimax_video.py` | Async video task management [skills/frontend-dev/scripts/minimax_video.py:147-158]() | `prompt`, `duration` (6s, 10s), `resolution` (720P, 1080P) |
| `minimax_tts.py` | Synchronous text-to-speech [skills/frontend-dev/scripts/minimax_tts.py:29-42]() | `text`, `voice_id`, `speed`, `emotion` |
| `minimax_music.py` | Music and song generation [skills/frontend-dev/scripts/minimax_music.py:29-40]() | `prompt`, `lyrics`, `is_instrumental`, `lyrics_optimizer` |

Sources: [skills/frontend-dev/scripts/minimax_image.py:27-27](), [skills/frontend-dev/scripts/minimax_video.py:164-168](), [skills/frontend-dev/scripts/minimax_tts.py:94-99](), [skills/frontend-dev/scripts/minimax_music.py:111-116]()

## Project Structure Conventions

The `frontend-dev` skill follows a strict directory convention to maintain scalability and clarity for AI agents.

**Codebase Mapping: Skills to Implementation**

```mermaid
graph TD
    Root["/ (Project Root)"]
    Src["/src"]
    Components["/src/components"]
    Hooks["/src/hooks"]
    Lib["/src/lib"]
    Scripts["/scripts"]
    Public["/public"]

    Root --> Src
    Root --> Scripts
    Root --> Public
    
    Src --> Components
    Src --> Hooks
    Src --> Lib
    
    Scripts -- "minimax_image.py" --> MM_API_IMG["MiniMax Image API"]
    Scripts -- "minimax_video.py" --> MM_API_VID["MiniMax Video API"]
    Components -- "UI Components" --> Tailwind["Tailwind CSS"]
    Components -- "Animations" --> FM["Framer Motion"]
    Lib -- "Generative" --> P5["p5.js / Three.js"]
```

### Key Directories
*   `src/components/`: Atomic design components styled with Tailwind CSS.
*   `src/lib/`: Utilities for p5.js sketches, GSAP timelines, and MiniMax API wrappers.
*   `scripts/`: Contains the bridge scripts for asset generation, such as `minimax_image.py` [skills/frontend-dev/scripts/minimax_image.py:1-12]() and `minimax_video.py` [skills/frontend-dev/scripts/minimax_video.py:1-12]().
*   `public/assets/`: Target destination for all AI-generated media.

Sources: [README.md:13-13](), [README_zh.md:13-13](), [skills/frontend-dev/scripts/minimax_image.py:97-97](), [skills/frontend-dev/scripts/minimax_video.py:130-131]()

---

# Page: Full-Stack Development Skill

# Full-Stack Development Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



The `fullstack-dev` skill provides a structured, production-grade framework for backend architecture and frontend-backend integration. It enforces a mandatory guided workflow that transitions from requirement gathering to architectural decision-making, followed by implementation and production hardening.

## Guided Development Workflow

The skill mandates a sequential process to ensure system stability and scalability. AI agents consuming this skill are instructed to follow these phases strictly.

### 1. Requirements & Discovery
Before any code is written, the agent must define the scope, user roles, and data requirements. This includes identifying the primary entities and the nature of their relationships.

### 2. Architectural Design
The agent selects the appropriate technology stack and defines the system boundaries. Key decisions at this stage include:
*   **Database Selection**: Choosing between SQL (for relational integrity) or NoSQL (for horizontal scaling).
*   **Communication Patterns**: Defining RESTful endpoints, SSE (Server-Sent Events) for one-way updates, or WebSockets for bi-directional real-time features.

### 3. Implementation & Integration
Development follows the architectural blueprint, focusing on clean code principles and modularity. This involves setting up the server-side logic, database schemas, and frontend API consumers.

### 4. Production Hardening
The final phase focuses on security and reliability. This includes implementing JWT/OAuth authentication, setting up CORS policies, and executing the release checklist.

**Sources:**
* [README.md:14-14]()
* [README_zh.md:14-14]()

## System Architecture and Data Flow

The following diagram illustrates the transition from Natural Language requirements to concrete code entities within a Full-Stack project, mapping the workflow to implementation artifacts.

### Workflow: Requirements to Implementation
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Requirements"] -- "Triggers" --> B["Guided Workflow"]
        B -- "Step 1" --> C["Requirement Analysis"]
        B -- "Step 2" --> D["Architecture Decision"]
    end

    subgraph "Code Entity Space"
        D -- "Generates" --> E["API Design (REST/SSE/WebSocket)"]
        D -- "Generates" --> F["Database Schema (SQL/NoSQL)"]
        E -- "Implemented in" --> G["Controller/Route Handlers"]
        F -- "Defined in" --> H["Models/Migrations"]
        G -- "Uses" --> I["Auth Flow (JWT/OAuth)"]
        I -- "Secured by" --> K["CORS & Security Headers"]
    end

    I -- "Validated by" --> J["Production Hardening Checklist"]
```
**Sources:**
* [README.md:14-14]()
* [README_zh.md:14-14]()

## Technical Reference Guides

The `fullstack-dev` skill provides comprehensive reference material for common full-stack challenges, focusing on standardized protocols and security.

### API Design and Real-time Features
The skill emphasizes standardized communication protocols:
*   **REST API**: Best practices for resource naming, HTTP methods, and status codes.
*   **SSE (Server-Sent Events)**: Used for lightweight, server-to-client streaming (e.g., notification tickers).
*   **WebSockets**: Used for low-latency, bi-directional communication (e.g., chat systems).

### Authentication and Security
Security is integrated into the workflow through standardized patterns:
*   **JWT (JSON Web Tokens)**: For stateless session management.
*   **OAuth**: For third-party integration and delegated authorization.
*   **CORS & Headers**: Mandatory configuration for production hardening to prevent unauthorized cross-origin requests.

### Database Patterns
The skill covers data persistence strategies:
*   **SQL Integration**: Focuses on normalization, indexing, and transaction management (ACID compliance).
*   **NoSQL Integration**: Focuses on document modeling, eventual consistency, and high-throughput availability.

### Component Interaction Diagram
This diagram maps high-level features to specific architectural implementations and service interactions.

```mermaid
sequenceDiagram
    participant Client as "Frontend (React/Next.js)"
    participant Auth as "Auth Service (JWT/OAuth)"
    participant API as "REST/WebSocket API"
    participant DB as "Database (SQL/NoSQL)"

    Note over Client, DB: Guided Workflow: Implementation Phase
    
    Client->>Auth: Request Token (Login)
    Auth-->>Client: Return JWT
    
    Client->>API: Request Data (with JWT)
    API->>API: Validate Token
    API->>DB: Query Entity (SQL/NoSQL)
    DB-->>API: Data Result
    API-->>Client: JSON Response
    
    Note right of API: Real-time via SSE/WebSocket
    API-->>Client: Push Update
```

**Sources:**
* [README.md:13-14]()
* [README_zh.md:13-14]()

## Release Checklist

Before a project is considered complete, it must pass a production hardening review. This ensures the application is ready for deployment in a real-world environment.

| Category | Requirement | Description |
| :--- | :--- | :--- |
| **Security** | Auth Validation | Verify JWT expiration, password hashing (e.g., bcrypt), and robust input validation. |
| **Performance** | Optimization | Check database indexing, API response times, and frontend bundle size. |
| **Reliability** | Error Handling | Ensure comprehensive error handling for network failures and database downtime. |
| **Environment** | Configuration | Validate `.env` configuration, secret management, and environment-specific variables. |
| **Compliance** | CORS | Ensure CORS policies are restricted to trusted domains only. |

**Sources:**
* [README.md:14-14]()
* [README_zh.md:14-14]()

---

# Page: Mobile Development Skills

# Mobile Development Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/android-native-dev/SKILL.md](skills/android-native-dev/SKILL.md)
- [skills/android-native-dev/references/testing.md](skills/android-native-dev/references/testing.md)
- [skills/flutter-dev/SKILL.md](skills/flutter-dev/SKILL.md)
- [skills/flutter-dev/references/animations.md](skills/flutter-dev/references/animations.md)
- [skills/ios-application-dev/SKILL.md](skills/ios-application-dev/SKILL.md)
- [skills/ios-application-dev/references/accessibility.md](skills/ios-application-dev/references/accessibility.md)
- [skills/ios-application-dev/references/graphics-animation.md](skills/ios-application-dev/references/graphics-animation.md)
- [skills/ios-application-dev/references/layout-system.md](skills/ios-application-dev/references/layout-system.md)
- [skills/ios-application-dev/references/metal-shader.md](skills/ios-application-dev/references/metal-shader.md)
- [skills/react-native-dev/SKILL.md](skills/react-native-dev/SKILL.md)
- [skills/react-native-dev/references/animations.md](skills/react-native-dev/references/animations.md)

</details>



The MiniMax skills repository provides four specialized skills for mobile application development: `android-native-dev`, `ios-application-dev`, `flutter-dev`, and `react-native-dev`. These skills enable AI agents to generate high-quality, platform-compliant code by adhering to modern architectural patterns, accessibility standards, and official engineering practices.

## Skill Overview

The mobile development skills are designed to handle everything from native UI implementation to cross-platform frameworks and high-performance GPU tasks.

| Skill | Primary Stack | State Management | Key Libraries |
|-------|---------------|------------------|---------------|
| **Android Native** | Kotlin, Jetpack Compose | ViewModel, StateFlow | Coroutines, Hilt, Material 3 |
| **iOS Application** | Swift, SwiftUI, UIKit | @State, Observable | SnapKit, Metal, Core Animation |
| **Flutter** | Dart, Flutter 3 | Riverpod, Bloc | GoRouter, Hooks, Dio |
| **React Native** | TypeScript, Expo | Zustand, Jotai | Reanimated 3, FlashList, Expo Router |

### Mobile Development Workflow
The following diagram bridges natural language requirements to specific code entities across the supported platforms.

**Requirement to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        req1["'Create a high-performance list'"]
        req2["'Add complex gesture animations'"]
        req3["'Manage async server state'"]
    end

    subgraph "Code Entity Space (Native)"
        and1["LazyColumn (Compose)"]
        ios1["UICollectionView + DiffableDataSource"]
    end

    subgraph "Code Entity Space (Cross-Platform)"
        flut1["ListView.builder"]
        rn1["FlashList (@shopify/flash-list)"]
    end

    subgraph "Animation & State"
        anim1["Reanimated 3 (Worklets)"]
        anim2["AnimationController (Flutter)"]
        state1["Riverpod / Bloc"]
        state2["Zustand / React Query"]
    end

    req1 --> and1
    req1 --> ios1
    req1 --> flut1
    req1 --> rn1
    req2 --> anim1
    req2 --> anim2
    req3 --> state1
    req3 --> state2
```
**Sources:** [skills/android-native-dev/SKILL.md:78-88](), [skills/ios-application-dev/references/layout-system.md:47-101](), [skills/flutter-dev/SKILL.md:22-36](), [skills/react-native-dev/SKILL.md:42-57]()

---

## Android Native Development Skill

The `android-native-dev` skill focuses on modern Android development using Kotlin and Jetpack Compose. It emphasizes Material Design 3 components and standardized project initialization [skills/android-native-dev/SKILL.md:1-13]().

### Core Capabilities
- **Project Configuration**: Mandatory checklists for `gradle.properties`, `settings.gradle.kts`, and root/module `build.gradle.kts` [skills/android-native-dev/SKILL.md:30-51]().
- **UI & Design**: Implementation of Material 3, adaptive screens, and the Android motion system.
- **Testing**: Local unit tests using `JUnit` and `Robolectric`, plus instrumentation via `Espresso` [skills/android-native-dev/references/testing.md:1-12]().
- **Performance**: Stability monitoring, ProGuard/R8 configuration, and memory optimization [skills/android-native-dev/SKILL.md:135-146]().

For detailed implementation guides and checklists, see [Android Native Development Skill](#2.3.1).

---

## iOS Application Development Skill

The `ios-application-dev` skill covers the full spectrum of Apple platform development, supporting both the mature UIKit/SnapKit ecosystem and modern SwiftUI workflows [skills/ios-application-dev/SKILL.md:1-5]().

### Key References
- **Layout & Navigation**: Guidelines for touch targets (min 44pt), safe area constraints, and standard patterns like `UITabBarController` or `NavigationStack` [skills/ios-application-dev/SKILL.md:22-68](), [skills/ios-application-dev/references/layout-system.md:5-19]().
- **Graphics & Metal**: Advanced rendering using `CAShapeLayer`, `CAGradientLayer`, and Metal Shaders for GPU-accelerated tasks [skills/ios-application-dev/references/graphics-animation.md:5-56](), [skills/ios-application-dev/references/metal-shader.md:1-15]().
- **Accessibility**: Support for Dynamic Type, VoiceOver labels, and "Reduce Motion" settings [skills/ios-application-dev/references/accessibility.md:1-20]().

For detailed implementation guides, see [iOS Application Development Skill](#2.3.2).

---

## Flutter Development Skill

The `flutter-dev` skill provides patterns for building cross-platform apps with Flutter 3 and Dart, focusing on widget optimization and performance [skills/flutter-dev/SKILL.md:1-14]().

### Core Patterns
- **State Management**: Standardized use of `Riverpod` for dependency injection and `Bloc` for event-driven workflows [skills/flutter-dev/SKILL.md:56-61]().
- **Navigation**: Typed routing and deep linking using `GoRouter` [skills/flutter-dev/SKILL.md:90-95]().
- **Performance**: Heavy use of `const` constructors, `RepaintBoundary` for animations, and `compute()` for isolates [skills/flutter-dev/SKILL.md:37-47]().
- **Animations**: Implementation of implicit widgets (e.g., `AnimatedContainer`) and explicit controllers for complex transitions [skills/flutter-dev/references/animations.md:5-142]().

For detailed implementation guides, see [Flutter Development Skill](#2.3.3).

---

## React Native & Expo Development Skill

The `react-native-dev` skill covers production-ready development using Expo and modern React Native libraries [skills/react-native-dev/SKILL.md:1-18]().

### Engineering Standards
- **Navigation**: File-based routing using `Expo Router` [skills/react-native-dev/SKILL.md:28-28]().
- **Animations**: High-performance UI thread animations via `Reanimated 3` and `Gesture Handler` [skills/react-native-dev/references/animations.md:5-10]().
- **Component Selection**: Preferring `FlashList` over `FlatList` and `expo-image` over native images for performance [skills/react-native-dev/SKILL.md:42-57]().
- **State & Data**: Lightweight state management with `Zustand` or `Jotai`, paired with `React Query` for server state [skills/react-native-dev/SKILL.md:67-74]().

For detailed implementation guides, see [React Native & Expo Development Skill](#2.3.4).

**Mobile Skill Reference Map**
```mermaid
graph LR
    subgraph "Native Track"
        AND["android-native-dev"]
        IOS["ios-application-dev"]
    end

    subgraph "Cross-Platform Track"
        FLUT["flutter-dev"]
        RN["react-native-dev"]
    end

    subgraph "Shared Principles"
        ACC["Accessibility (WCAG/HIG)"]
        PERF["Performance (Profiling/GPU)"]
        TEST["Testing (Unit/E2E)"]
    end

    AND --> Shared
    IOS --> Shared
    FLUT --> Shared
    RN --> Shared
    Shared --> ACC
    Shared --> PERF
    Shared --> TEST
```
**Sources:** [skills/android-native-dev/SKILL.md:1-13](), [skills/ios-application-dev/SKILL.md:1-14](), [skills/flutter-dev/SKILL.md:1-14](), [skills/react-native-dev/SKILL.md:1-18]()

---

# Page: Android Native Development Skill

# Android Native Development Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/android-native-dev/SKILL.md](skills/android-native-dev/SKILL.md)
- [skills/android-native-dev/references/testing.md](skills/android-native-dev/references/testing.md)

</details>



The `android-native-dev` skill provides a comprehensive framework for building high-quality, modern Android applications. It focuses on the current industry standard stack—Kotlin and Jetpack Compose—while enforcing Material Design 3 principles, accessibility compliance, and robust Gradle project structures.

## Core Technology Stack

The skill is built around a specific set of modern Android technologies designed to ensure performance, maintainability, and a native look and feel.

| Component | Technology |
| :--- | :--- |
| **Language** | Kotlin |
| **UI Framework** | Jetpack Compose |
| **Design System** | Material Design 3 (M3) |
| **Build System** | Gradle (Kotlin DSL) |
| **Architecture** | MVVM / MVI with StateFlow |
| **Testing** | JUnit 4, Robolectric, Espresso, MockK, Turbine |

**Sources:** [skills/android-native-dev/SKILL.md:2-13](), [skills/android-native-dev/SKILL.md:77-88](), [skills/android-native-dev/references/testing.md:15-120]()

## Implementation Architecture

The skill guides developers through a structured implementation flow, from initial project scaffolding to performance tuning. The following diagram maps the conceptual development phases to the technical entities involved in the Android build and runtime lifecycle.

### Development Lifecycle Diagram
"Development Workflow to Code Entities"

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["User Requirements"]
        UI_SPEC["UI/UX Specification"]
    end

    subgraph "Code Entity Space"
        subgraph "Project Scaffolding"
            GP["gradle.properties"]
            B_ROOT["build.gradle.kts (Root)"]
            B_APP["app/build.gradle.kts (Module)"]
            MANIFEST["AndroidManifest.xml"]
        end

        subgraph "UI Layer (Compose)"
            THEME["themes.xml / Theme.kt (M3)"]
            COMP["@Composable Functions"]
            NAV["NavHost / NavGraph"]
            STRINGS["strings.xml"]
        end

        subgraph "Business Logic"
            VM["ViewModel (StateFlow)"]
            REPO["Repository Pattern"]
            DATA["DataStore / Room"]
        end

        subgraph "Testing & Quality"
            UNIT["Local Unit Tests (src/test)"]
            INST["Instrumentation (src/androidTest)"]
            ROBO["Robolectric Runner"]
        end
    end

    REQ --> GP
    REQ --> VM
    UI_SPEC --> THEME
    THEME --> COMP
    COMP --> NAV
    VM --> COMP
    GP --> B_ROOT
    B_ROOT --> B_APP
    B_APP --> MANIFEST
    COMP --> STRINGS
    UNIT --> VM
    INST --> COMP
    ROBO --> UNIT
```
**Sources:** [skills/android-native-dev/SKILL.md:32-51](), [skills/android-native-dev/SKILL.md:57-71](), [skills/android-native-dev/references/testing.md:15-172]()

## Key Features & Reference Guides

### 1. Material Design 3 & Adaptive Layouts
The skill emphasizes the use of **Material Design 3 (M3)**. This includes implementing dynamic color schemes, updated typography, and modern components like `TopAppBar`, `NavigationSuiteScaffold`, and `ModalBottomSheet`. It provides guidance on creating adaptive screens that respond to different form factors (phones, foldables, tablets) using `WindowSizeClass`.

### 2. Gradle Project Setup & Build Variants
A standardized `Gradle` configuration is enforced to ensure build stability.
*   **Initialization**: The skill provides a checklist for required files including `gradlew`, `settings.gradle.kts`, and `gradle.properties` [skills/android-native-dev/SKILL.md:32-51]().
*   **Build Variants**: Detailed patterns for `productFlavors` (e.g., dev, staging, prod) and `buildTypes` (debug, release) allow for environment-specific configurations [skills/android-native-dev/SKILL.md:96-147]().
*   **Optimization**: Configuration for `android.useAndroidX`, `parallel` builds, and JVM memory settings [skills/android-native-dev/SKILL.md:59-71]().

### 3. Comprehensive Testing Strategy
The skill defines a multi-layered testing approach:
*   **Local Unit Tests**: Running on the JVM using `JUnit` and `MockK`. Critical focus on `MainDispatcherRule` for testing Coroutines [skills/android-native-dev/references/testing.md:15-57]().
*   **Robolectric**: For testing logic that depends on Android classes (like `Context` or `SharedPreferences`) without an emulator [skills/android-native-dev/references/testing.md:121-144]().
*   **Instrumentation (Espresso)**: UI testing on real devices using the **find → act → assert** pattern [skills/android-native-dev/references/testing.md:170-212]().
*   **State Testing**: Using `Turbine` to verify `StateFlow` emissions in ViewModels [skills/android-native-dev/references/testing.md:79-94]().

### 4. Accessibility (WCAG)
The skill integrates Web Content Accessibility Guidelines (WCAG) adapted for mobile. This includes:
*   **Touch Targets**: Ensuring minimum 48x48dp dimensions.
*   **Content Descriptions**: Mandatory `contentDescription` for non-text elements in Compose.
*   **Semantic Merging**: Using `Modifier.semantics(mergeDescendants = true)` for complex components to assist Screen Readers (TalkBack).

**Sources:** [skills/android-native-dev/SKILL.md:5-12](), [skills/android-native-dev/references/testing.md:1-12]()

## Data Flow in Jetpack Compose

The skill promotes a Unidirectional Data Flow (UDF) pattern. This ensures that state is predictable and the UI is a pure function of that state.

### State Management Diagram
"Data Flow from Logic to UI"

```mermaid
sequenceDiagram
    participant U as User
    participant C as @Composable (UI)
    participant V as ViewModel
    participant R as Repository (MockK)

    U->>C: Interaction (e.g., click)
    C->>V: Trigger Event (vm.increment())
    V->>R: coEvery { repo.save() }
    R-->>V: Success/Failure
    V->>V: Update _uiState (MutableStateFlow)
    V-->>C: uiState.collectAsState()
    C->>C: Recompose UI with new count
```
**Sources:** [skills/android-native-dev/SKILL.md:84-87](), [skills/android-native-dev/references/testing.md:19-39](), [skills/android-native-dev/references/testing.md:98-110]()

## Performance and Stability
Modern Android apps require fluid transitions and efficient resource usage.
*   **Coroutines**: Managed via `Dispatchers` and tested using `runTest` [skills/android-native-dev/references/testing.md:41-77]().
*   **Build Configuration**: Explicitly enabling `buildConfig` in AGP 8.0+ to access environment variables safely [skills/android-native-dev/SKILL.md:180-197]().
*   **Memory Management**: Adjusting `org.gradle.jvmargs` to prevent `OutOfMemoryError` during heavy builds [skills/android-native-dev/SKILL.md:68-73]().

**Sources:** [skills/android-native-dev/SKILL.md:55-73](), [skills/android-native-dev/references/testing.md:41-77]()

---

# Page: iOS Application Development Skill

# iOS Application Development Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/ios-application-dev/SKILL.md](skills/ios-application-dev/SKILL.md)
- [skills/ios-application-dev/references/accessibility.md](skills/ios-application-dev/references/accessibility.md)
- [skills/ios-application-dev/references/graphics-animation.md](skills/ios-application-dev/references/graphics-animation.md)
- [skills/ios-application-dev/references/layout-system.md](skills/ios-application-dev/references/layout-system.md)
- [skills/ios-application-dev/references/metal-shader.md](skills/ios-application-dev/references/metal-shader.md)
- [skills/ios-application-dev/references/navigation-patterns.md](skills/ios-application-dev/references/navigation-patterns.md)
- [skills/ios-application-dev/references/swift-coding-standards.md](skills/ios-application-dev/references/swift-coding-standards.md)

</details>



The `ios-application-dev` skill provides a comprehensive technical framework for building high-quality iOS applications. It encompasses both modern declarative UI with **SwiftUI** and traditional imperative UI with **UIKit** (enhanced by **SnapKit**). The skill emphasizes adherence to Apple's Human Interface Guidelines (HIG), robust accessibility, efficient system integration, and advanced graphics performance using **Metal**.

## 1. System Architecture & Component Mapping

The iOS development environment bridges high-level user interface definitions with low-level system services. The following diagram maps natural language requirements to specific Swift classes and system frameworks.

### Interface & System Mapping
"Natural Language to Code Entity Space"

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Main App Sections"]
        B["Drill-down Lists"]
        C["Focused Tasks"]
        D["System Permissions"]
        E["Haptic Feedback"]
        F["Graphics/Shaders"]
    end

    subgraph "Code Entity Space (UIKit/System)"
        A --> A1["UITabBarController"]
        B --> B1["UINavigationController"]
        B --> B2["UICollectionView + DiffableDataSource"]
        C --> C1["UISheetPresentationController"]
        D --> D1["AVCaptureDevice.requestAccess"]
        D --> D2["PHPhotoLibrary.requestAuthorization"]
        E --> E1["UIImpactFeedbackGenerator"]
        F --> F1["MTLDevice"]
        F --> F2["MTLRenderPipelineState"]
    end

    subgraph "Code Entity Space (SwiftUI)"
        A --> S1["TabView"]
        B --> S2["NavigationStack"]
        B --> S3["List"]
        C --> S4[".sheet(isPresented:content:)"]
        E --> S5["SensoryFeedback"]
    end
```
**Sources:** [skills/ios-application-dev/SKILL.md:22-68](), [skills/ios-application-dev/references/layout-system.md:47-54]()

## 2. Layout & UI Frameworks

The skill supports a dual-track UI development approach, ensuring flexibility for legacy support and modern feature sets.

### 2.1 UIKit & SnapKit
UIKit development utilizes `UIStackView` for linear layouts and `SnapKit` for complex Auto Layout constraints.

*   **Touch Targets:** Interactive elements must maintain a minimum height of 44 points [skills/ios-application-dev/references/layout-system.md:7-19]().
*   **Safe Area:** Constraints must always target `safeAreaLayoutGuide` to avoid the notch, Dynamic Island, and home indicator [skills/ios-application-dev/references/layout-system.md:23-45]().
*   **Spacing:** Follows an 8-point increment system (8, 16, 24, 32, 40, 48) to maintain visual consistency [skills/ios-application-dev/references/layout-system.md:21-21](), [skills/ios-application-dev/references/layout-system.md:187-196]().
*   **Collection Views:** Modern lists are implemented using `UICollectionView` with `UICollectionViewDiffableDataSource` and `UICollectionViewCompositionalLayout` [skills/ios-application-dev/references/layout-system.md:47-101]().

### 2.2 SwiftUI
SwiftUI is the preferred framework for declarative UI, focusing on state management and semantic styling.

*   **Safe Areas:** SwiftUI respects safe areas by default; `.ignoresSafeArea()` is reserved strictly for background decorative elements [skills/ios-application-dev/SKILL.md:73-73]().
*   **Typography:** Uses semantic text styles such as `.headline`, `.body`, and `.caption` to ensure automatic scaling [skills/ios-application-dev/SKILL.md:80-82]().

**Sources:** [skills/ios-application-dev/references/layout-system.md:1-196](), [skills/ios-application-dev/SKILL.md:16-107]()

## 3. Graphics & Performance

The skill provides deep technical paths for both Core Animation and low-level Metal rendering.

### 3.1 Core Animation & UIBezierPath
For custom UI components like circular progress rings or gradient backgrounds, the skill utilizes `CAShapeLayer`, `CAGradientLayer`, and `UIBezierPath` [skills/ios-application-dev/references/graphics-animation.md:5-198]().
*   **Keyframe Animations:** Complex movements are handled via `CAKeyframeAnimation` [skills/ios-application-dev/references/graphics-animation.md:233-248]().

### 3.2 Metal Shaders
For high-performance rendering, the skill implements Apple's Tile-Based Deferred Rendering (TBDR) architecture, prioritizing `half` precision over `float` to optimize bandwidth [skills/ios-application-dev/references/metal-shader.md:3-44]().

**Metal Integration Flow**
"Code Entity Space: Rendering Pipeline"

```mermaid
sequenceDiagram
    participant SW as "MetalView (UIViewRepresentable)"
    participant RD as "Renderer (MTKViewDelegate)"
    participant DV as "MTLDevice"
    participant CQ as "MTLCommandQueue"
    participant PS as "MTLRenderPipelineState"
    participant BF as "MTLBuffer"
    
    SW->>RD: "setup(device)"
    RD->>DV: "makeCommandQueue()"
    RD->>PS: "makeRenderPipelineState(descriptor)"
    RD->>BF: "makeBuffer(length:options:)"
    loop "Every Frame"
        RD->>CQ: "makeCommandBuffer()"
        RD->>PS: "setRenderPipelineState()"
        RD->>CQ: "commit()"
    end
```
**Sources:** [skills/ios-application-dev/references/metal-shader.md:92-115](), [skills/ios-application-dev/references/graphics-animation.md:209-231]()

## 4. Accessibility & System Integration

Compliance with Apple's HIG and accessibility standards is mandatory for all implementations.

### 4.1 Accessibility (A11y)
*   **Dynamic Type:** Labels must use `.preferredFont(forTextStyle:)` and set `adjustsFontForContentSizeCategory = true` to allow system-wide font scaling [skills/ios-application-dev/references/accessibility.md:9-19]().
*   **VoiceOver:** Interactive elements require `accessibilityLabel` and appropriate `accessibilityTraits`. Custom containers must define `accessibilityElements` to ensure logical reading order [skills/ios-application-dev/references/accessibility.md:120-175]().
*   **Reduce Motion:** Animations must respect `UIAccessibility.isReduceMotionEnabled` by removing decorative transitions [skills/ios-application-dev/references/accessibility.md:189-211]().

### 4.2 System Services
The skill enforces contextual permission requests rather than requesting all permissions at app launch [skills/ios-application-dev/SKILL.md:103-104]().

| Service | Framework | Code Entity / Requirement |
| :--- | :--- | :--- |
| Camera | `AVFoundation` | `AVCaptureDevice` access [skills/ios-application-dev/SKILL.md:44-44] |
| Location | `CoreLocation` | `CLLocationButton` (UIKit) or `LocationButton` (SwiftUI) [skills/ios-application-dev/SKILL.md:36-59] |
| Haptics | `UIKit` | `UIImpactFeedbackGenerator` [skills/ios-application-dev/SKILL.md:37-60] |
| Dark Mode | `UIKit` | Semantic colors (`.systemBackground`, `.label`) [skills/ios-application-dev/references/accessibility.md:74-90] |

**Sources:** [skills/ios-application-dev/references/accessibility.md:1-254](), [skills/ios-application-dev/SKILL.md:150-161]()

## 5. Swift Coding Standards

The codebase follows strict Swift idiomatic patterns to ensure memory safety and performance.

*   **Optionals:** Use `if let` or `guard let` for safe unwrapping. Force unwrapping (`!`) is strictly prohibited [skills/ios-application-dev/references/swift-coding-standards.md:13-68]().
*   **Memory Management:** Automatic Reference Counting (ARC) is managed by breaking retain cycles using `weak` or `unowned` references, particularly in closure capture lists [skills/ios-application-dev/references/swift-coding-standards.md:266-319]().
*   **Design Patterns:** Favor Protocol-Oriented Design to define capabilities and Value Types (`struct`) for data models to ensure independent copies [skills/ios-application-dev/references/swift-coding-standards.md:129-225]().
*   **Naming:** Types use `PascalCase`, while variables and functions use `camelCase`. Booleans should use prefixes like `is`, `has`, or `can` [skills/ios-application-dev/references/swift-coding-standards.md:71-101]().

**Sources:** [skills/ios-application-dev/references/swift-coding-standards.md:1-335]()

---

# Page: Flutter Development Skill

# Flutter Development Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/flutter-dev/SKILL.md](skills/flutter-dev/SKILL.md)
- [skills/flutter-dev/references/animations.md](skills/flutter-dev/references/animations.md)
- [skills/flutter-dev/references/bloc-state.md](skills/flutter-dev/references/bloc-state.md)
- [skills/flutter-dev/references/forms.md](skills/flutter-dev/references/forms.md)
- [skills/flutter-dev/references/gorouter-navigation.md](skills/flutter-dev/references/gorouter-navigation.md)
- [skills/flutter-dev/references/localization.md](skills/flutter-dev/references/localization.md)
- [skills/flutter-dev/references/networking.md](skills/flutter-dev/references/networking.md)
- [skills/flutter-dev/references/performance.md](skills/flutter-dev/references/performance.md)
- [skills/flutter-dev/references/platform-specific.md](skills/flutter-dev/references/platform-specific.md)
- [skills/flutter-dev/references/project-structure.md](skills/flutter-dev/references/project-structure.md)
- [skills/flutter-dev/references/riverpod-state.md](skills/flutter-dev/references/riverpod-state.md)
- [skills/flutter-dev/references/testing.md](skills/flutter-dev/references/testing.md)
- [skills/flutter-dev/references/widget-patterns.md](skills/flutter-dev/references/widget-patterns.md)

</details>



The `flutter-dev` skill provides a comprehensive guide for building high-performance, cross-platform applications using **Flutter 3** and **Dart**. It covers architectural patterns, state management with Riverpod and Bloc, advanced navigation via GoRouter, and deep platform integrations.

## Core Principles & Architecture

The skill emphasizes a feature-based directory structure to ensure scalability and maintainability. This architecture separates concerns into data, domain, and presentation layers [skills/flutter-dev/references/project-structure.md:7-68]().

### Feature-Based Layering
| Layer | Responsibility |
|-------|----------------|
| **data/** | API calls (Dio), local storage (Hive/SharedPreferences), DTOs, and repository implementations [skills/flutter-dev/references/project-structure.md:74-74](). |
| **domain/** | Pure business logic, entities, abstract repository definitions, and use cases [skills/flutter-dev/references/project-structure.md:75-75](). |
| **presentation/** | UI components, screens, and view-specific logic [skills/flutter-dev/references/project-structure.md:76-76](). |
| **providers/blocs** | State management entities (Riverpod Providers or Bloc/Cubit) [skills/flutter-dev/references/project-structure.md:77-77](). |

### Natural Language to Code Entity Mapping: Application Bootstrap
The following diagram maps the conceptual "App Startup" to specific code entities defined in the skill.

**Diagram: Flutter App Initialization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Entry Point"]
        B["Service Initialization"]
        C["App Root"]
    end

    subgraph "Code Entity Space"
        A1["main.dart: main()"]
        B1["WidgetsFlutterBinding.ensureInitialized()"]
        B2["Hive.initFlutter()"]
        C1["ProviderScope"]
        C2["class MyApp extends ConsumerWidget"]
        D1["MaterialApp.router"]
    end

    A --> A1
    B --> B1
    B --> B2
    C --> C1
    C1 --> C2
    C2 --> D1
```
Sources: [skills/flutter-dev/references/project-structure.md:143-183]()

---

## State Management

The skill supports two primary patterns: **Riverpod** for dependency injection and reactive state, and **Bloc/Cubit** for event-driven workflows.

### Riverpod (Reactive Pattern)
Riverpod 2.0 utilizes `Notifier` and `AsyncNotifier` for complex state logic [skills/flutter-dev/references/riverpod-state.md:42-95]().
*   **Selective Rebuilds**: Use `ref.watch(provider.select((s) => s.value))` to minimize widget rebuilds [skills/flutter-dev/references/riverpod-state.md:127-143]().
*   **Async Handling**: The `.when()` method is used to handle `data`, `loading`, and `error` states natively [skills/flutter-dev/references/riverpod-state.md:148-165]().

### Bloc (Event-Driven Pattern)
Bloc is recommended for complex business logic with explicit transitions [skills/flutter-dev/references/bloc-state.md:7-19]().
*   **BlocBuilder**: Rebuilds UI based on state changes [skills/flutter-dev/references/bloc-state.md:125-142]().
*   **BlocListener**: Handles side effects like navigation or snackbars [skills/flutter-dev/references/bloc-state.md:146-161]().

**Diagram: State Management Workflow (Bloc)**
```mermaid
sequenceDiagram
    participant UI as "Widget (CounterScreen)"
    participant B as "CounterBloc"
    participant S as "CounterState"

    UI->>B: add(CounterIncremented())
    Note right of B: _onIncremented(...)
    B->>S: emit(state.copyWith(value: new))
    S-->>UI: BlocBuilder triggers rebuild
```
Sources: [skills/flutter-dev/references/bloc-state.md:80-98](), [skills/flutter-dev/references/bloc-state.md:125-142]()

---

## Navigation & Routing

Navigation is handled by `GoRouter`, supporting declarative routing, deep linking, and sub-routes [skills/flutter-dev/references/gorouter-navigation.md:1-5]().

*   **Guards**: Redirect logic handles authentication at the router level [skills/flutter-dev/references/gorouter-navigation.md:13-24]().
*   **ShellRoute**: Used for persistent UI elements like Bottom Navigation Bars [skills/flutter-dev/references/gorouter-navigation.md:108-131]().
*   **Methods**: Use `context.go()` for stack replacement and `context.push()` to add to the stack [skills/flutter-dev/references/gorouter-navigation.md:71-93]().

---

## Performance Optimization

High performance is achieved through efficient widget builds and offloading heavy tasks.

| Technique | Implementation |
|-----------|----------------|
| **Rebuild Prevention** | Use `const` constructors for all static widgets [skills/flutter-dev/references/performance.md:25-43](). |
| **Repaint Isolation** | Wrap complex animations or frequently updating widgets in a `RepaintBoundary` [skills/flutter-dev/references/performance.md:120-137](). |
| **Lazy Loading** | Use `ListView.builder` for large datasets to only render visible items [skills/flutter-dev/references/performance.md:147-156](). |
| **Heavy Logic** | Offload CPU-intensive tasks to an isolate using the `compute()` function [skills/flutter-dev/references/performance.md:198-202](). |

Sources: [skills/flutter-dev/SKILL.md:37-47](), [skills/flutter-dev/references/performance.md:1-212]()

---

## Animations

Flutter provides two primary animation systems:

1.  **Implicit Animations**: Simple property changes using widgets like `AnimatedContainer` or `AnimatedOpacity` [skills/flutter-dev/references/animations.md:5-55]().
2.  **Explicit Animations**: Controlled transitions using `AnimationController` and `AnimatedBuilder` [skills/flutter-dev/references/animations.md:79-142]().

### Staggered Animations
Animations can be staggered by using `Interval` curves within a single `AnimationController` to trigger sequential effects [skills/flutter-dev/references/animations.md:176-240]().

---

## Platform Integration

The skill provides patterns for detecting platforms and implementing adaptive UI or native communication.

*   **Adaptive Widgets**: Implementation of buttons and dialogs that switch between `Material` (Android) and `Cupertino` (iOS) based on `Platform.isIOS` [skills/flutter-dev/references/platform-specific.md:22-100]().
*   **Method Channels**: Communication with native Swift (iOS) or Kotlin (Android) code via `MethodChannel` [skills/flutter-dev/references/platform-specific.md:141-245]().

---

## Testing Strategies

A multi-tiered testing strategy ensures application stability [skills/flutter-dev/references/testing.md:1-12]().

| Test Type | Tooling | Scope |
|-----------|---------|-------|
| **Unit** | `test` package | Business logic and validators [skills/flutter-dev/references/testing.md:195-229](). |
| **Widget** | `tester.pumpWidget` | Component-level UI testing [skills/flutter-dev/references/testing.md:15-38](). |
| **Bloc** | `bloc_test` | State transition verification [skills/flutter-dev/references/testing.md:146-191](). |
| **Mocking** | `mocktail` | Dependency stubbing for isolated tests [skills/flutter-dev/references/testing.md:233-266](). |

Sources: [skills/flutter-dev/SKILL.md:103-108](), [skills/flutter-dev/references/testing.md:1-272]()

---

# Page: React Native & Expo Development Skill

# React Native & Expo Development Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-native-dev/SKILL.md](skills/react-native-dev/SKILL.md)
- [skills/react-native-dev/references/animations.md](skills/react-native-dev/references/animations.md)
- [skills/react-native-dev/references/components.md](skills/react-native-dev/references/components.md)
- [skills/react-native-dev/references/engineering.md](skills/react-native-dev/references/engineering.md)
- [skills/react-native-dev/references/forms.md](skills/react-native-dev/references/forms.md)
- [skills/react-native-dev/references/native-capabilities.md](skills/react-native-dev/references/native-capabilities.md)
- [skills/react-native-dev/references/navigation.md](skills/react-native-dev/references/navigation.md)
- [skills/react-native-dev/references/networking.md](skills/react-native-dev/references/networking.md)
- [skills/react-native-dev/references/performance.md](skills/react-native-dev/references/performance.md)
- [skills/react-native-dev/references/state-management.md](skills/react-native-dev/references/state-management.md)
- [skills/react-native-dev/references/styling.md](skills/react-native-dev/references/styling.md)
- [skills/react-native-dev/references/testing.md](skills/react-native-dev/references/testing.md)

</details>



The `react-native-dev` skill provides a comprehensive framework for building production-ready mobile applications using React Native and the Expo ecosystem. It emphasizes high-performance UI patterns, file-based navigation via Expo Router, and robust state management while adhering to modern engineering standards like EAS (Expo Application Services) and the New Architecture.

## Core Technology Stack

The skill mandates specific library choices to ensure performance and maintainability:

| Category | Recommended Tool | Rationale |
| :--- | :--- | :--- |
| **Navigation** | `Expo Router` | File-based routing, deep linking, and native stack integration [skills/react-native-dev/references/navigation.md:1-5]() |
| **Animations** | `Reanimated 3` | GPU-composited animations via UI-thread worklets [skills/react-native-dev/references/animations.md:7-10]() |
| **Lists** | `FlashList` | View recycling for high-performance long lists [skills/react-native-dev/SKILL.md:46-46]() |
| **Images** | `expo-image` | Advanced caching, WebP support, and BlurHash placeholders [skills/react-native-dev/references/components.md:10-18]() |
| **State** | `Zustand` / `React Query` | Minimal boilerplate and powerful server-state synchronization [skills/react-native-dev/references/state-management.md:7-13]() |

**Sources:** [skills/react-native-dev/SKILL.md:42-56](), [skills/react-native-dev/references/navigation.md:1-5](), [skills/react-native-dev/references/animations.md:1-10]()

## Navigation & Project Structure

The codebase follows a strict directory convention centered around the `app/` directory for routing and `components/` for UI primitives.

### Directory Layout & Routing
Expo Router maps the filesystem to app routes. Groups (folders in parentheses) allow organizing code without affecting the URL/route structure.

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Home Screen"]
    B["User Profile"]
    C["Authentication"]
    D["API Endpoints"]
  end

  subgraph "Code Entity Space (app/)"
    A --> E["app/(tabs)/home.tsx"]
    B --> F["app/user/[id].tsx"]
    C --> G["app/(auth)/login.tsx"]
    D --> H["app/api/users+api.ts"]
    I["app/_layout.tsx"] -- "Provides" --> J["Root Stack"]
    K["app/(tabs)/_layout.tsx"] -- "Provides" --> L["Tab Navigator"]
  end
```

**Sources:** [skills/react-native-dev/references/engineering.md:9-45](), [skills/react-native-dev/references/navigation.md:7-27]()

## Animation System (Reanimated 3)

The animation system relies on **Shared Values** and **Worklets** to execute animations on the UI thread, bypassing the asynchronous JS bridge for 60fps performance.

### Implementation Patterns
- **Rule of Thumb**: Only animate `transform` and `opacity` to avoid layout recalculation [skills/react-native-dev/references/animations.md:7-7]().
- **Worklets**: Use the `"worklet"` directive for functions running on the UI thread [skills/react-native-dev/references/performance.md:193-196]().

### Animation Data Flow
The following diagram illustrates how a gesture interacts with a shared value to drive UI updates.

```mermaid
sequenceDiagram
    participant U as User (Touch)
    participant G as GestureDetector
    participant W as UI Worklet (onUpdate)
    participant S as SharedValue (offsetX)
    participant V as Animated.View (Style)

    U->>G: "Pan Gesture"
    G->>W: "Execute Worklet"
    W->>S: "Update .value" [skills/react-native-dev/references/animations.md:148-151]()
    S-->>V: "Re-composite (GPU)" [skills/react-native-dev/references/animations.md:157-159]()
```

**Sources:** [skills/react-native-dev/references/animations.md:71-107](), [skills/react-native-dev/references/animations.md:137-164]()

## State Management & Networking

The skill differentiates between **Client State** (UI toggles, navigation) and **Server State** (API data).

### Server State Pattern (React Query)
`React Query` is used for fetching, caching, and optimistic updates.
- **Provider Setup**: The `QueryClientProvider` wraps the root layout [skills/react-native-dev/references/networking.md:39-52]().
- **Optimistic Updates**: On mutation, the cache is manually updated via `qc.setQueryData` before the server responds [skills/react-native-dev/references/networking.md:95-108]().

### Client State Pattern (Zustand)
`Zustand` provides a store-based approach for shared app state like authentication or settings.
- **Persistence**: Integration with `AsyncStorage` via the `persist` middleware [skills/react-native-dev/references/state-management.md:57-70]().
- **Selectors**: Components should use selectors (e.g., `useStore(s => s.user)`) to prevent unnecessary re-renders [skills/react-native-dev/references/state-management.md:174-176]().

**Sources:** [skills/react-native-dev/references/networking.md:34-108](), [skills/react-native-dev/references/state-management.md:38-98]()

## Performance & Engineering Standards

### FlashList Implementation
For lists exceeding 20 items, `FlashList` must be used with a `memo`ized item component to ensure smooth scrolling [skills/react-native-dev/SKILL.md:134-134]().

```tsx
// components/shared/PostCard.tsx
const Item = memo(({ title }) => (
  <View><Text>{title}</Text></View>
));

// app/(tabs)/home.tsx
<FlashList
  data={items}
  renderItem={({ item }) => <Item title={item.title} />}
  estimatedItemSize={80} // Critical for performance
/>
```
**Sources:** [skills/react-native-dev/references/components.md:22-36](), [skills/react-native-dev/references/performance.md:15-41]()

### Engineering Checklist
- **Path Aliases**: Use `@/components/*` instead of relative paths via `tsconfig.json` [skills/react-native-dev/references/engineering.md:69-95]().
- **Environment Variables**: Prefix client-side variables with `EXPO_PUBLIC_` [skills/react-native-dev/references/networking.md:181-184]().
- **Native Capabilities**: Use `useCameraPermissions` and other Expo hooks for permission handling [skills/react-native-dev/references/native-capabilities.md:5-21]().
- **EAS Build**: Use `eas.json` to manage build profiles (development, preview, production) [skills/react-native-dev/references/engineering.md:40-40]().

**Sources:** [skills/react-native-dev/SKILL.md:127-142](), [skills/react-native-dev/references/engineering.md:1-45](), [skills/react-native-dev/references/native-capabilities.md:1-32]()

---

# Page: Shader Development Skill

# Shader Development Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



The `shader-dev` skill provides a comprehensive toolkit for developing high-performance GLSL shaders compatible with environments like ShaderToy and WebGL2. It encompasses 37 distinct techniques ranging from geometry modeling with Signed Distance Fields (SDFs) to complex physical simulations and post-processing effects [README.md:19]().

## Skill Overview and Architecture

The skill is organized into two primary layers: implementation-ready guides and deep-dive mathematical references. It uses a routing table to map natural language requests to specific technical implementations [README_zh.md:19]().

### Directory Structure
- `techniques/`: Contains 37 implementation guides with core principles and code templates.
- `reference/`: Contains 37 detailed files covering mathematical derivations and advanced patterns.

### Technical Mapping: Natural Language to Code Entities
The following diagram illustrates how user intent is routed to specific implementation files and the underlying GLSL entities they manipulate.

**Intent Routing to Implementation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Create a 3D scene with soft shadows'"]
    end

    subgraph "Skill Routing (SKILL.md)"
        Router["Technique Routing Table"]
        RayMarch["ray-marching.md"]
        SDF3D["sdf-3d.md"]
        Shadows["shadow-techniques.md"]
    end

    subgraph "Code Entity Space (GLSL)"
        MapFunc["float map(vec3 p)"]
        MarchLoop["for(int i=0; i<128; i++)"]
        SoftShadow["float softshadow(vec3 ro, vec3 rd)"]
    end

    UserRequest --> Router
    Router -->|Primary| RayMarch
    Router -->|Geometry| SDF3D
    Router -->|Lighting| Shadows

    RayMarch -.-> MarchLoop
    SDF3D -.-> MapFunc
    Shadows -.-> SoftShadow
```
Sources: [README.md:19](), [README_zh.md:19]()

## Core Techniques

### 1. Geometry and SDF Modeling
The system relies heavily on Signed Distance Fields (SDFs) for geometry representation. Unlike polygonal meshes, SDFs define a scene using mathematical functions where `map(p)` returns the distance to the nearest surface.

| Technique | Purpose | Key Code Entity |
|-----------|---------|-----------------|
| `sdf-3d` | 3D implicit surface modeling | `map(vec3 p)` |
| `csg-boolean-operations` | Union, subtraction, and smooth blending | `opSmoothUnion(d1, d2, k)` |
| `domain-repetition` | Infinite space tiling and folding | `mod(p, period)` |
| `normal-estimation` | Computing surface normals via gradients | `calcNormal(vec3 p)` |

**CSG Operation Logic**
```mermaid
graph LR
    subgraph "Input Distances"
        D1["d1 (Shape A)"]
        D2["d2 (Shape B)"]
    end

    subgraph "Boolean Operations"
        Union["min(d1, d2)"]
        Intersect["max(d1, d2)"]
        Subtract["max(d1, -d2)"]
    end

    subgraph "Smooth Blending (Polynomial)"
        SUnion["mix(d2, d1, h) - k*h*(1-h)"]
    end

    D1 --> Union & Intersect & Subtract & SUnion
    D2 --> Union & Intersect & Subtract & SUnion
```
Sources: [README.md:19](), [README_zh.md:19]()

### 2. Ray Marching and Rendering
For 3D scenes, the skill uses "Sphere Tracing," an iterative algorithm that marches along a ray by the distance returned by the SDF until it hits a surface.

**Ray Marching Data Flow**
```mermaid
sequenceDiagram
    participant C as Camera (ro, rd)
    participant L as Loop (128 steps)
    participant S as SDF (map)
    participant N as Normal (calcNormal)
    participant Sh as Shading (Lighting/AO)

    C->>L: Initialize ray at ro
    loop Distance Stepping
        L->>S: Query map(p)
        S-->>L: Return distance 'd'
        L->>L: p += rd * d
        Note over L: Break if d < 0.001 (Hit)
    end
    L->>N: Request Normal at p
    N-->>Sh: Return vec3 normal
    Sh->>Sh: Calculate AO & Lighting
```
Sources: [README.md:19](), [README_zh.md:19]()

### 3. Advanced Lighting and Effects
The skill includes high-fidelity lighting models, including Physically Based Rendering (PBR) and Screen-Space approximations for global illumination.

#### Ambient Occlusion (AO)
SDF-based AO is calculated by sampling the distance field at multiple points along the surface normal. Occlusion is estimated by comparing the "expected" distance (sampling step) with the "actual" SDF value.
- **Formula**: `AO = 1 - k * Σ(weight_i * max(0, h_i - map(P + N * h_i)))`

#### Atmospheric Scattering
Simulates Rayleigh (molecular) and Mie (aerosol) scattering using the Beer-Lambert Law for light attenuation.
- **Rayleigh**: `β_R(λ) ∝ 1/λ⁴` (Blue sky/Red sunsets)
- **Mie**: Forward scattering halo around the sun using the Henyey-Greenstein phase function.

## Simulation and Multi-Pass Systems

The skill supports complex simulations like Fluid Dynamics and Cellular Automata using ShaderToy's multi-buffer feedback architecture.

### Fluid Simulation (Navier-Stokes)
Fluids are simulated on an Eulerian grid where RGBA channels encode physical properties:
- **RG**: Velocity field (`.xy`)
- **B**: Pressure/Density (`.z`)
- **A**: Passive scalar/Ink (`.w`)

**Simulation Pipeline**
1. **Advection**: Semi-Lagrangian backward tracing.
2. **Diffusion**: Laplacian operator application.
3. **Pressure Projection**: Enforcing incompressibility via Helmholtz-Hodge decomposition.

Sources: [README.md:19](), [README_zh.md:19]()

## WebGL2 Adaptation Rules

When deploying shaders as standalone HTML/WebGL2 pages, specific adaptation rules must be followed:

1. **Header**: Use `#version 300 es` and set `precision highp float;`.
2. **Uniforms**: Map ShaderToy uniforms to WebGL2 standard names (e.g., `iTime` → `u_time`, `iResolution` → `u_resolution`).
3. **Output**: Replace `mainImage(out vec4 fragColor, in vec2 fragCoord)` with a standard `void main()` that writes to an `out vec4 color` variable.
4. **Coordinate Normalization**: Explicitly calculate `uv = gl_FragCoord.xy / u_resolution.xy`.

Sources: [README.md:19](), [README_zh.md:19]()

---

# Page: GIF Sticker Maker Skill

# GIF Sticker Maker Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gif-sticker-maker/SKILL.md](skills/gif-sticker-maker/SKILL.md)
- [skills/gif-sticker-maker/assets/image-prompt-template.txt](skills/gif-sticker-maker/assets/image-prompt-template.txt)
- [skills/gif-sticker-maker/assets/video-prompt-template.txt](skills/gif-sticker-maker/assets/video-prompt-template.txt)
- [skills/gif-sticker-maker/references/captions.md](skills/gif-sticker-maker/references/captions.md)
- [skills/gif-sticker-maker/references/requirements.txt](skills/gif-sticker-maker/references/requirements.txt)
- [skills/gif-sticker-maker/scripts/convert_mp4_to_gif.py](skills/gif-sticker-maker/scripts/convert_mp4_to_gif.py)
- [skills/gif-sticker-maker/scripts/minimax_image.py](skills/gif-sticker-maker/scripts/minimax_image.py)
- [skills/gif-sticker-maker/scripts/minimax_video.py](skills/gif-sticker-maker/scripts/minimax_video.py)

</details>



The `gif-sticker-maker` skill is a creative workflow designed to convert user-provided photos (people, pets, objects, or logos) into a set of four animated GIF stickers. The skill leverages a specific visual aesthetic—**Funko Pop / Pop Mart** style 3D figurines—and utilizes MiniMax's Image and Video generation APIs to produce high-quality, captioned animations [skills/gif-sticker-maker/SKILL.md:1-22]().

## Prerequisites

Before executing the generation pipeline, the following environment must be prepared:
*   **Python Environment**: A virtual environment with dependencies from `requirements.txt` (notably `requests>=2.28`) [skills/gif-sticker-maker/references/requirements.txt:1-2]().
*   **API Credentials**: Both `MINIMAX_API_KEY` and `MINIMAX_API_BASE` must be exported as environment variables [skills/gif-sticker-maker/scripts/minimax_image.py:21-26]().
*   **System Tools**: `ffmpeg` must be installed and available on the system `PATH` for the final MP4-to-GIF conversion [skills/gif-sticker-maker/scripts/convert_mp4_to_gif.py:21-23]().

**Sources:** [skills/gif-sticker-maker/SKILL.md:31-39](), [skills/gif-sticker-maker/references/requirements.txt:1-6](), [skills/gif-sticker-maker/scripts/minimax_image.py:21-26](), [skills/gif-sticker-maker/scripts/convert_mp4_to_gif.py:21-23]()

## System Architecture & Data Flow

The skill operates as a multi-stage pipeline, transitioning from static image generation to temporal animation and finally to format conversion.

### Natural Language to Code Entity Mapping
This table illustrates how user intent and localized assets map to specific Python scripts and API parameters.

| Natural Language Concept | Code Entity / Script | Parameter / Asset |
|:---|:---|:---|
| "Make a sticker of me" | `minimax_image.py` [skills/gif-sticker-maker/scripts/minimax_image.py:1]() | `--subject-ref <photo>` |
| "Add a 'Hi' caption" | `captions.md` [skills/gif-sticker-maker/references/captions.md:1]() | `Waving` row, localized column |
| "Make it move" | `minimax_video.py` [skills/gif-sticker-maker/scripts/minimax_video.py:1]() | `--image <path>` (I2V mode) |
| "Give me a GIF" | `convert_mp4_to_gif.py` [skills/gif-sticker-maker/scripts/convert_mp4_to_gif.py:1]() | `mp4_to_gif()` function |

### Pipeline Workflow
The following diagram shows the data flow from the initial photo input to the final delivered assets.

"Pipeline Data Flow"
```mermaid
graph TD
    UserPhoto["User Photo"] -->|Step 1: T2I| ImageScript["minimax_image.py"]
    PromptTemplate["image-prompt-template.txt"] --> ImageScript
    Captions["captions.md"] --> ImageScript
    
    ImageScript -->|sticker_hi.png| VideoScript["minimax_video.py"]
    VideoTemplate["video-prompt-template.txt"] --> VideoScript
    
    VideoScript -->|Step 2: I2V| Poll["poll_task()"]
    Poll -->|sticker_hi.mp4| GIFScript["convert_mp4_to_gif.py"]
    
    GIFScript -->|Step 3: ffmpeg| FinalGIF["sticker_hi.gif"]
    FinalGIF -->|Step 4| Deliver["deliver_assets block"]
```

**Sources:** [skills/gif-sticker-maker/SKILL.md:41-109](), [skills/gif-sticker-maker/scripts/minimax_image.py:125-152](), [skills/gif-sticker-maker/scripts/minimax_video.py:185-198]()

## Implementation Details

### 1. Static Sticker Generation (`minimax_image.py`)
The skill generates four independent images based on predefined actions: `hi`, `laugh`, `cry`, and `love` [skills/gif-sticker-maker/SKILL.md:111-120](). 
*   **Likeness Preservation**: If the subject is a person, the script uses the `--subject-ref` flag, which encodes the image to base64 and sets the `subject_reference` payload with `type: character` for the MiniMax API [skills/gif-sticker-maker/scripts/minimax_image.py:117-133]().
*   **Visual Style**: The `image-prompt-template.txt` enforces a "C4D/Octane" 3D render style with specific caption rendering rules: black bold text with a white outline at the absolute bottom [skills/gif-sticker-maker/assets/image-prompt-template.txt:1-24]().

### 2. Animation (`minimax_video.py`)
The generated images are animated using Image-to-Video (I2V) technology.
*   **Task Management**: The script calls `create_task` [skills/gif-sticker-maker/scripts/minimax_video.py:78-111]() to submit the request and then enters a `poll_task` loop [skills/gif-sticker-maker/scripts/minimax_video.py:114-143](), checking the status every 10 seconds until `Success` is returned.
*   **Model Selection**: It defaults to `MiniMax-Hailuo-2.3` but supports several I2V models including `I2V-01-Director` and `I2V-01-live` [skills/gif-sticker-maker/scripts/minimax_video.py:32-39]().
*   **Stability**: The `video-prompt-template.txt` includes critical instructions to keep the white background static and ensure the caption text does not warp or distort during movement [skills/gif-sticker-maker/assets/video-prompt-template.txt:1-15]().

### 3. Format Conversion (`convert_mp4_to_gif.py`)
Since the Video API outputs MP4 files, a conversion step is required for sticker compatibility.
*   **Two-Pass Encoding**: The `mp4_to_gif` function uses `ffmpeg` with a two-pass approach. The first pass generates a high-quality color palette (`palettegen`), and the second pass applies it (`paletteuse`) with `bayer` dithering to minimize artifacts [skills/gif-sticker-maker/scripts/convert_mp4_to_gif.py:26-57]().

**Sources:** [skills/gif-sticker-maker/scripts/minimax_image.py:50-87](), [skills/gif-sticker-maker/scripts/minimax_video.py:78-111](), [skills/gif-sticker-maker/scripts/convert_mp4_to_gif.py:32-47](), [skills/gif-sticker-maker/assets/image-prompt-template.txt:17-24]()

## Caption & Action Reference

The skill uses a localized lookup table to ensure captions match the user's conversational language [skills/gif-sticker-maker/references/captions.md:1-10]().

| Action | Filename ID | Animation Description | English Default |
|:---|:---|:---|:---|
| Happy waving | `hi` | Wave hand, slight head tilt | Hi~ |
| Laughing hard | `laugh` | Shake with laughter, eyes squint | LOL |
| Crying tears | `cry` | Tears stream, body trembles | Boo-hoo |
| Heart gesture | `love` | Heart hands, eyes sparkle | Love ya |

**Sources:** [skills/gif-sticker-maker/references/captions.md:5-20](), [skills/gif-sticker-maker/SKILL.md:111-120]()

## Delivery Requirements

The final output to the user must strictly end with a `<deliver_assets>` XML block containing the paths to the four generated GIF files [skills/gif-sticker-maker/SKILL.md:95-109]().
*   **Localisation**: All prompts sent to the API are in English, but the text rendered *inside* the image must match the user's language column in `captions.md` [skills/gif-sticker-maker/SKILL.md:122-128]().
*   **Ordering**: The asset block must be the final element in the response; no text is permitted after it [skills/gif-sticker-maker/SKILL.md:100-101]().

**Sources:** [skills/gif-sticker-maker/SKILL.md:95-128]()

---

# Page: Vision Analysis Skill

# Vision Analysis Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/vision-analysis/SKILL.md](skills/vision-analysis/SKILL.md)

</details>



The Vision Analysis skill provides deep integration with the MiniMax Vision-Language (VL) capabilities via the Model Context Protocol (MCP). It allows AI agents to "see" and interpret visual data, ranging from simple image descriptions to complex UI audits and data extraction from charts [skills/vision-analysis/SKILL.md:1-12]().

## Core Integration: MiniMax VL API

The skill is built around the `MiniMax_understand_image` tool, which is part of the `minimax-coding-plan-mcp` package [skills/vision-analysis/SKILL.md:26-26,174-174](). This tool interfaces directly with the MiniMax VL API to process image data and return structured or natural language analysis.

### Prerequisites & Authentication
To utilize this skill, the environment must meet the following requirements:
*   **Subscription:** A MiniMax Token Plan is required (free tier keys are not supported for `understand_image`) [skills/vision-analysis/SKILL.md:30-30,80-80]().
*   **Environment Variables:** `MINIMAX_API_KEY` and `MINIMAX_API_HOST` (typically `https://api.minimaxi.com`) must be configured [skills/vision-analysis/SKILL.md:47-50]().
*   **File Support:** Supports JPEG, PNG, GIF, and WebP formats up to 20MB [skills/vision-analysis/SKILL.md:172-172]().

**Sources:** [skills/vision-analysis/SKILL.md:26-80,172-174]()

---

## Analysis Modes

The skill operates in five distinct modes, each triggered by specific intent detection or explicit user requests [skills/vision-analysis/SKILL.md:82-90]().

| Mode | Purpose | Implementation Strategy |
| :--- | :--- | :--- |
| `describe` | General understanding | Requests comprehensive details on subjects, backgrounds, and composition [skills/vision-analysis/SKILL.md:105-109](). |
| `ocr` | Text extraction | Verbatim extraction preserving structure (headers, lists, columns) [skills/vision-analysis/SKILL.md:111-115](). |
| `ui-review` | Design audit | Acts as a UI/UX reviewer, identifying strengths, issues, and actionable improvements [skills/vision-analysis/SKILL.md:117-122](). |
| `chart-data` | Data extraction | Extracts titles, axis labels, data points, and trend summaries from visualizations [skills/vision-analysis/SKILL.md:124-128](). |
| `object-detect` | Element mapping | Lists distinct objects/people and their approximate locations within the frame [skills/vision-analysis/SKILL.md:130-134](). |

**Sources:** [skills/vision-analysis/SKILL.md:82-134]()

---

## Intent Detection & Workflow

The skill uses a multi-layered trigger system to bridge user natural language into the `MiniMax_understand_image` tool execution.

### Trigger Logic
1.  **File Extension Detection:** Automatically triggers if a message contains paths or URLs ending in `.jpg`, `.jpeg`, `.png`, `.gif`, `.webp`, `.bmp`, or `.svg` [skills/vision-analysis/SKILL.md:13-15,96-97]().
2.  **Keyword Heuristics:** Triggers when words like "analyze", "OCR", "read this image", or "design critique" are used in proximity to an image reference [skills/vision-analysis/SKILL.md:5-12]().

### Data Flow Diagram
This diagram illustrates the transition from the **Natural Language Space** (User Intent) to the **Code Entity Space** (MCP Tool Execution).

"Vision Analysis Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Request (e.g., 'Analyze this screenshot')"]
        ImageRef["Image Reference (.png, .jpg, etc.)"]
    end

    subgraph "Skill Logic (skills/vision-analysis/SKILL.md)"
        TriggerGate["Auto-detect Trigger [94-99]"]
        ModeSelector["Mode Selection Logic [101-102]"]
        PromptGenerator["Prompt Template Generator [105-134]"]
    end

    subgraph "Code Entity Space (MCP)"
        MCP_Package["minimax-coding-plan-mcp [174]"]
        UnderstandTool["MiniMax_understand_image [26]"]
    end

    UserIntent --> TriggerGate
    ImageRef --> TriggerGate
    TriggerGate --> ModeSelector
    ModeSelector --> PromptGenerator
    PromptGenerator --> UnderstandTool
    UnderstandTool --> MCP_Package
```

**Sources:** [skills/vision-analysis/SKILL.md:5-26,94-134,174-174]()

---

## Environment Configuration

The Vision Analysis skill requires the MCP server to be registered within the specific AI agent's configuration.

### Agent Setup Matrix

| Agent | Configuration Method | Command / Entry |
| :--- | :--- | :--- |
| **OpenCode** | `opencode.json` | `{"command": ["uvx", "minimax-coding-plan-mcp", "-y"]}` [skills/vision-analysis/SKILL.md:40-55]() |
| **Claude Code** | CLI Command | `claude mcp add -s user MiniMax --env ... -- uvx minimax-coding-plan-mcp -y` [skills/vision-analysis/SKILL.md:57-60]() |
| **Cursor** | Settings UI | `command: uvx`, `args: ["minimax-coding-plan-mcp"]` [skills/vision-analysis/SKILL.md:62-76]() |

### System Integration Diagram
This diagram shows how the `minimax-coding-plan-mcp` entity bridges the local agent environment to the remote MiniMax VL API.

"MCP Integration Architecture"
```mermaid
graph LR
    subgraph "Local Environment"
        Agent["AI Agent (OpenCode/Claude/Cursor)"]
        Config["Configuration (opencode.json / MCP Settings)"]
        MCP_Runtime["uvx minimax-coding-plan-mcp"]
    end

    subgraph "External Entities"
        LocalFiles["Local Image Files (up to 20MB)"]
        MiniMaxAPI["MiniMax VL API (api.minimaxi.com)"]
    end

    Agent --> Config
    Agent -- "Invokes" --> MCP_Runtime
    MCP_Runtime -- "Reads" --> LocalFiles
    MCP_Runtime -- "HTTPS/JSON (MINIMAX_API_KEY)" --> MiniMaxAPI
```

**Sources:** [skills/vision-analysis/SKILL.md:40-76,172-174]()

---

# Page: Document Processing Skills

# Document Processing Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [skills/minimax-pdf/README.md](skills/minimax-pdf/README.md)
- [skills/minimax-pdf/SKILL.md](skills/minimax-pdf/SKILL.md)
- [skills/minimax-xlsx/SKILL.md](skills/minimax-xlsx/SKILL.md)

</details>



The Document Processing Skills suite provides a comprehensive set of tools for programmatic creation, manipulation, and validation of professional-grade documents. These skills cover the four primary office formats: PDF, Excel (XLSX), Word (DOCX), and PowerPoint (PPTX). 

Each skill is designed to handle complex formatting requirements while maintaining high fidelity, often employing "zero-format-loss" workflows or token-based design systems to ensure production-quality output.

### Architectural Overview

While each format requires specific underlying technologies (e.g., OpenXML SDK for Word, PptxGenJS for PowerPoint, or Python-based XML manipulation for Excel), they share a common operational philosophy:

1.  **Creation**: Generating structured documents from scratch using predefined templates or code-driven layouts.
2.  **Transformation**: Editing existing documents (filling forms, inserting rows, or updating styles) without destroying original metadata.
3.  **Validation**: Ensuring documents meet technical standards (XSD validation) or design constraints (Style Audits).

#### Document Skill-to-Code Mapping
This diagram maps the high-level document skills to their primary technical entry points and implementation directories.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User wants to process a document"]
    end

    subgraph "Code Entity Space"
        UserIntent --> PDF["minimax-pdf"]
        UserIntent --> XLSX["minimax-xlsx"]
        UserIntent --> DOCX["minimax-docx"]
        UserIntent --> PPTX["pptx-generator"]

        PDF --> PDF_Logic["skills/minimax-pdf/scripts/"]
        XLSX --> XLSX_Logic["skills/minimax-xlsx/scripts/"]
        DOCX --> DOCX_Logic["skills/minimax-docx/MiniMaxAIDocx.Cli/"]
        PPTX --> PPTX_Logic["skills/pptx-generator/compile.js"]
    end
```
Sources: [README.md:21-24](), [README_zh.md:21-24]()

---

## PDF Generation Skill (minimax-pdf)

The `minimax-pdf` skill utilizes a token-based design system to generate print-ready documents. It operates in three primary modes: `CREATE` (from scratch with 15 cover styles), `FILL` (populating existing PDF form fields), and `REFORMAT` (applying new design tokens to existing content).

The pipeline relies on a sequence of Python and JavaScript scripts to handle different document components, such as `cover.py` for visual identity and `render_body.py` for content flow. Design tokens flow from `palette.py` to every renderer to ensure visual consistency.

For details, see [PDF Generation Skill (minimax-pdf)](#3.1).

Sources: [skills/minimax-pdf/SKILL.md:29-35](), [skills/minimax-pdf/README.md:114-131]()

---

## Excel Skill (minimax-xlsx)

The `minimax-xlsx` skill is optimized for data integrity and professional financial formatting. It employs a unique "unpack-edit-pack" workflow that manipulates the underlying OOXML (Open XML) structure directly. This allows for "zero-format-loss" editing, ensuring that macros, pivot tables, and complex styles remain intact even after the AI modifies the data.

The skill includes a suite of utility scripts for tasks such as `xlsx_insert_row.py`, `xlsx_add_column.py`, and `formula_check.py`. It enforces strict task routing between `READ`, `CREATE`, `EDIT`, `FIX`, and `VALIDATE`.

For details, see [Excel Skill (minimax-xlsx)](#3.2).

Sources: [skills/minimax-xlsx/SKILL.md:17-25](), [skills/minimax-xlsx/SKILL.md:41-47]()

---

## Word Document Skill (minimax-docx)

The `minimax-docx` skill leverages the .NET OpenXML SDK to handle professional document creation and editing. It is structured around three specific pipelines:
*   **Pipeline A**: Creating documents from scratch.
*   **Pipeline B**: Editing content within existing documents.
*   **Pipeline C**: Applying template formatting to raw content.

A critical feature of this skill is the **XSD Validation Gate**, which ensures that any generated XML adheres strictly to the WordprocessingML schema before the file is finalized.

For details, see [Word Document Skill (minimax-docx)](#3.3).

Sources: [README.md:24](), [README_zh.md:24]()

---

## PowerPoint Skill (pptx-generator)

The `pptx-generator` skill uses a modular architecture where each slide type (Cover, TOC, Content, Section Divider, Summary) is defined in its own JavaScript file. It utilizes `PptxGenJS` for generation and a specialized XML editing workflow for modifying existing presentations.

The skill features a "Theme Object Contract" that enforces visual consistency across all slides by controlling color palettes and typography through a centralized `compile.js` aggregator.

For details, see [PowerPoint Skill (pptx-generator)](#3.4).

Sources: [README.md:22](), [README_zh.md:22]()

---

### Core Pipeline Patterns

The following diagram illustrates the shared architectural pattern used across these skills to bridge the gap between user requests and the final file output.

```mermaid
graph LR
    subgraph "Request Processing"
        Intent["User Intent"] --> Router["Task Router"]
    end

    subgraph "Execution Pipeline"
        Router --> ModeA["CREATE (Template/Code)"]
        Router --> ModeB["EDIT (Unpack/XML Edit)"]
        Router --> ModeC["VALIDATE (XSD/Audit)"]
    end

    subgraph "Output Generation"
        ModeA --> Pack["Pack/Merge"]
        ModeB --> Pack
        Pack --> FinalDoc["Final .pdf / .xlsx / .docx / .pptx"]
    end
```
Sources: [skills/minimax-pdf/SKILL.md:29-35](), [skills/minimax-xlsx/SKILL.md:17-25]()

---

# Page: PDF Generation Skill (minimax-pdf)

# PDF Generation Skill (minimax-pdf)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/minimax-pdf/README.md](skills/minimax-pdf/README.md)
- [skills/minimax-pdf/SKILL.md](skills/minimax-pdf/SKILL.md)
- [skills/minimax-pdf/design/design.md](skills/minimax-pdf/design/design.md)
- [skills/minimax-pdf/scripts/cover.py](skills/minimax-pdf/scripts/cover.py)
- [skills/minimax-pdf/scripts/fill_inspect.py](skills/minimax-pdf/scripts/fill_inspect.py)
- [skills/minimax-pdf/scripts/fill_write.py](skills/minimax-pdf/scripts/fill_write.py)
- [skills/minimax-pdf/scripts/make.sh](skills/minimax-pdf/scripts/make.sh)
- [skills/minimax-pdf/scripts/merge.py](skills/minimax-pdf/scripts/merge.py)
- [skills/minimax-pdf/scripts/palette.py](skills/minimax-pdf/scripts/palette.py)
- [skills/minimax-pdf/scripts/reformat_parse.py](skills/minimax-pdf/scripts/reformat_parse.py)
- [skills/minimax-pdf/scripts/render_body.py](skills/minimax-pdf/scripts/render_body.py)
- [skills/minimax-pdf/scripts/render_cover.js](skills/minimax-pdf/scripts/render_cover.js)

</details>



The `minimax-pdf` skill is a high-fidelity document generation engine designed to create, fill, and reformat PDF documents with a focus on professional aesthetic quality `[skills/minimax-pdf/SKILL.md:4-13]()`. Unlike standard PDF generators, it uses a token-based design system where visual identity (typography, color palettes, and spacing) is derived from document metadata and applied consistently across all pages `[skills/minimax-pdf/README.md:3-4]()`.

## Operation Modes

The skill operates via three distinct routes, managed by the `scripts/make.sh` unified CLI `[skills/minimax-pdf/README.md:120]()`.

| Mode | Purpose | Primary Workflow |
|---|---|---|
| **CREATE** | Generate a new PDF from structured JSON content. | `palette.py` → `cover.py` → `render_cover.js` → `render_body.py` → `merge.py` |
| **FILL** | Complete interactive form fields in an existing PDF. | `fill_inspect.py` → `fill_write.py` |
| **REFORMAT** | Apply a new design system to an existing `.md`, `.txt`, or `.pdf`. | `reformat_parse.py` → Full **CREATE** pipeline |

**Sources:** `[skills/minimax-pdf/SKILL.md:29-35]()`, `[skills/minimax-pdf/README.md:116-129]()`

---

## Technical Architecture & Data Flow

The architecture separates the **Design Layer** (tokens) from the **Content Layer** (JSON/Markdown) and the **Rendering Layer** (HTML/ReportLab).

### Design Token System
The system relies on `tokens.json`, generated by `palette.py`. This file acts as the "Single Source of Truth" for every downstream script `[skills/minimax-pdf/README.md:131]()`.
*   **Mood-based Palettes:** The script maps document types (e.g., `academic`, `terminal`, `magazine`, `darkroom`, `poster`) to specific hex codes and font pairings `[skills/minimax-pdf/scripts/palette.py:22-206]()`.
*   **Typography:** Cover pages use Google Fonts loaded dynamically via Playwright (`render_cover.js`), while body pages use standard system fonts (Times/Helvetica) via ReportLab for offline reliability `[skills/minimax-pdf/README.md:163-164]()`.

### The CREATE/REFORMAT Pipeline
Title: "PDF Generation Pipeline Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent: 'Create a professional report'"]
        DocType["Document Type: 'report', 'proposal', etc."]
    end

    subgraph "Code Entity Space"
        CLI["scripts/make.sh"]
        Palette["scripts/palette.py"]
        CoverGen["scripts/cover.py"]
        CoverRender["scripts/render_cover.js (Playwright)"]
        BodyRender["scripts/render_body.py (ReportLab)"]
        Merge["scripts/merge.py (pypdf)"]
    end

    UserIntent --> CLI
    DocType --> Palette
    Palette -- "tokens.json" --> CoverGen
    Palette -- "tokens.json" --> BodyRender
    CoverGen -- "cover.html" --> CoverRender
    CoverRender -- "cover.pdf" --> Merge
    BodyRender -- "body.pdf" --> Merge
    Merge -- "final.pdf" --> Output[(".pdf Output")]
```
**Sources:** `[skills/minimax-pdf/README.md:116-125]()`, `[skills/minimax-pdf/scripts/make.sh:170-220]()`

---

## Form Field Processing (FILL Route)

The FILL route uses `pypdf` to manipulate the `AcroForm` dictionary of a PDF without altering the underlying page content `[skills/minimax-pdf/scripts/fill_write.py:156-165]()`.

### Inspection and Writing
1.  **`fill_inspect.py`**: Walks the PDF object tree to identify `/FT` (Field Type) keys. It resolves text fields (`/Tx`), checkboxes/radio buttons (`/Btn`), and dropdowns (`/Ch`) `[skills/minimax-pdf/scripts/fill_inspect.py:38-53]()`.
2.  **`fill_write.py`**: Maps user-provided JSON values to the PDF fields. It specifically handles `/NeedAppearances` to ensure that PDF viewers regenerate the visual appearance of the filled data `[skills/minimax-pdf/scripts/fill_write.py:165]()`.

Title: "PDF Form Field Interaction"
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserValues["'Set FirstName to Jane'"]
    end

    subgraph "Code Entity Space"
        Inspector["scripts/fill_inspect.py"]
        Writer["scripts/fill_write.py"]
        PDF["pypdf.PdfReader"]
        AcroForm["PDF /AcroForm Dictionary"]
    end

    UserValues --> Writer
    Inspector --> PDF
    PDF --> AcroForm
    Writer --> AcroForm
    AcroForm -- "Update /V (Value)" --> Result["Filled PDF"]
```
**Sources:** `[skills/minimax-pdf/scripts/fill_inspect.py:130-159]()`, `[skills/minimax-pdf/scripts/fill_write.py:87-145]()`

---

## Content Schema & Rendering

The `render_body.py` script utilizes the **ReportLab** library to convert a `content.json` array into a sequence of `Flowable` objects `[skills/minimax-pdf/scripts/render_body.py:52-57]()`.

### Supported Content Blocks
The system supports complex layouts including:
*   **Headings (`h1`, `h2`, `h3`)**: `h1` triggers a full-width accent rule `[skills/minimax-pdf/scripts/render_body.py:9]()`.
*   **Data Tables**: Features auto-calculated column widths and alternating row tints `[skills/minimax-pdf/scripts/render_body.py:14]()`.
*   **Visual Assets**: Supports images, LaTeX math (via `matplotlib`), and charts/flowcharts `[skills/minimax-pdf/SKILL.md:109-115]()`.
*   **Callouts**: Custom `CalloutBox` class renders a rounded rectangle with a 4px left accent bar `[skills/minimax-pdf/scripts/render_body.py:81-103]()`.
*   **Bibliography**: Custom `BibliographyItem` class handles hanging indents for citations `[skills/minimax-pdf/scripts/render_body.py:105-131]()`.

### Design Tokens in `design.md`
The `design/design.md` file defines the aesthetic logic that `palette.py` implements:
*   **Spacing**: Standardizes `margin_outer` at 2.8cm and `para_gap` at 8pt `[skills/minimax-pdf/design/design.md:104-111]()`.
*   **Typography Scale**: Sets specific sizes from `display` (54pt) down to `meta` (8pt) `[skills/minimax-pdf/design/design.md:90-98]()`.
*   **Cover Patterns**: Defines thirteen distinct visual layouts (e.g., `fullbleed`, `split`, `typographic`, `diagonal`, `terminal`) implemented in `cover.py` `[skills/minimax-pdf/design/design.md:121-185]()`.

**Sources:** `[skills/minimax-pdf/README.md:166-188]()`, `[skills/minimax-pdf/design/design.md:1-185]()`, `[skills/minimax-pdf/scripts/render_body.py:186-205]()`

---

## Implementation Details

### Pipeline Integration (`make.sh`)
The `make.sh` script coordinates the multi-language environment:
1.  **Dependency Management**: `cmd_check` and `cmd_fix` handle Python (`reportlab`, `pypdf`, `matplotlib`) and Node.js (`playwright`) requirements `[skills/minimax-pdf/scripts/make.sh:41-130]()`.
2.  **Temporary Workspace**: Each run creates a unique `mktemp -d` directory to store intermediate `tokens.json`, `cover.html`, and `body.pdf` files before merging `[skills/minimax-pdf/scripts/make.sh:145-179]()`.
3.  **QA Reporting**: `merge.py` performs final sanity checks, reporting page counts and file size warnings (e.g., warning if the PDF is < 20KB, indicating potential blank pages) `[skills/minimax-pdf/scripts/merge.py:52-77]()`.

### Reformatting Logic
The `reformat_parse.py` script handles the conversion of external documents:
*   **Markdown/Text**: Uses regex to map standard Markdown (headings, tables, lists, code blocks) to `content.json` blocks `[skills/minimax-pdf/scripts/reformat_parse.py:51-191]()`.
*   **Existing PDFs**: Extracts text from existing PDFs using `pypdf` to re-style them using the MiniMax design system `[skills/minimax-pdf/scripts/reformat_parse.py:210-230]()`.

**Sources:** `[skills/minimax-pdf/scripts/make.sh:1-220]()`, `[skills/minimax-pdf/scripts/merge.py:1-112]()`, `[skills/minimax-pdf/scripts/reformat_parse.py:1-230]()`

---

# Page: Excel Skill (minimax-xlsx)

# Excel Skill (minimax-xlsx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/minimax-xlsx/SKILL.md](skills/minimax-xlsx/SKILL.md)
- [skills/minimax-xlsx/references/ooxml-cheatsheet.md](skills/minimax-xlsx/references/ooxml-cheatsheet.md)
- [skills/minimax-xlsx/scripts/formula_check.py](skills/minimax-xlsx/scripts/formula_check.py)
- [skills/minimax-xlsx/scripts/libreoffice_recalc.py](skills/minimax-xlsx/scripts/libreoffice_recalc.py)
- [skills/minimax-xlsx/scripts/shared_strings_builder.py](skills/minimax-xlsx/scripts/shared_strings_builder.py)
- [skills/minimax-xlsx/scripts/style_audit.py](skills/minimax-xlsx/scripts/style_audit.py)
- [skills/minimax-xlsx/scripts/xlsx_add_column.py](skills/minimax-xlsx/scripts/xlsx_add_column.py)
- [skills/minimax-xlsx/scripts/xlsx_insert_row.py](skills/minimax-xlsx/scripts/xlsx_insert_row.py)
- [skills/minimax-xlsx/scripts/xlsx_pack.py](skills/minimax-xlsx/scripts/xlsx_pack.py)
- [skills/minimax-xlsx/scripts/xlsx_reader.py](skills/minimax-xlsx/scripts/xlsx_reader.py)
- [skills/minimax-xlsx/scripts/xlsx_shift_rows.py](skills/minimax-xlsx/scripts/xlsx_shift_rows.py)
- [skills/minimax-xlsx/scripts/xlsx_unpack.py](skills/minimax-xlsx/scripts/xlsx_unpack.py)
- [skills/minimax-xlsx/templates/minimal_xlsx/[Content_Types].xml](skills/minimax-xlsx/templates/minimal_xlsx/[Content_Types].xml)

</details>



The `minimax-xlsx` skill provides a high-integrity framework for creating, reading, editing, and validating Excel spreadsheets. Unlike standard libraries that often strip advanced metadata (macros, pivot tables, sparklines), this skill uses a **zero-format-loss XML unpack/edit/pack workflow** to ensure structural integrity. It is specifically optimized for professional financial modeling standards and surgical data manipulation. [skills/minimax-xlsx/SKILL.md:41-47]()

## Task Routing & Workflow

The skill routes requests into five distinct operational modes based on the user's intent. [skills/minimax-xlsx/SKILL.md:17-25]()

| Task | Primary Method | Core Logic |
| :--- | :--- | :--- |
| **READ** | `xlsx_reader.py` | Structure discovery and pandas-based data analysis. [skills/minimax-xlsx/SKILL.md:21-21]() |
| **CREATE** | XML Template | Copy `minimal_xlsx` template and edit XML directly. [skills/minimax-xlsx/SKILL.md:22-22]() |
| **EDIT** | Unpack → Edit → Pack | Surgical XML modification of existing files to preserve metadata. [skills/minimax-xlsx/SKILL.md:23-23]() |
| **FIX** | Formula Repair | Target `<f>` nodes in worksheet XML to repair broken calculations. [skills/minimax-xlsx/SKILL.md:24-24]() |
| **VALIDATE** | `formula_check.py` | Static and dynamic (LibreOffice) verification of formula integrity. [skills/minimax-xlsx/SKILL.md:25-25]() |

**Sources:** [skills/minimax-xlsx/SKILL.md:17-25]()

### Natural Language to Code Entity Mapping

This diagram illustrates how user requests are mapped to specific Python scripts and XML templates within the codebase.

**Task Routing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_READ["'Analyze this spreadsheet'"]
        NL_CREATE["'Create a new financial model'"]
        NL_EDIT["'Add a row for Utilities'"]
        NL_FIX["'Fix the #REF! errors'"]
    end

    subgraph "Code Entity Space (minimax-xlsx)"
        direction TB
        R_PY["xlsx_reader.py"]
        T_MIN["templates/minimal_xlsx/"]
        S_UNP["xlsx_unpack.py"]
        S_PCK["xlsx_pack.py"]
        S_INS["xlsx_insert_row.py"]
        S_ADC["xlsx_add_column.py"]
        S_FCH["formula_check.py"]
    end

    NL_READ --> R_PY
    NL_CREATE --> T_MIN
    NL_EDIT --> S_UNP
    S_UNP --> S_INS
    S_UNP --> S_ADC
    S_INS --> S_PCK
    S_ADC --> S_PCK
    NL_FIX --> S_FCH
```
**Sources:** [skills/minimax-xlsx/SKILL.md:19-25](), [skills/minimax-xlsx/scripts/xlsx_reader.py:4-10](), [skills/minimax-xlsx/scripts/xlsx_insert_row.py:4-13]()

---

## Zero-Format-Loss Workflow (EDIT Path)

The skill strictly prohibits the use of libraries like `openpyxl` for saving existing files because they often corrupt VBA macros, pivot tables, and sparklines. [skills/minimax-xlsx/SKILL.md:47-47]() Instead, it uses a surgical XML approach:

1.  **Unpack**: `xlsx_unpack.py` extracts the `.xlsx` (ZIP) into a directory and pretty-prints XML files for readability. [skills/minimax-xlsx/scripts/xlsx_unpack.py:4-13]()
2.  **Edit**:
    *   **Manual**: Use the `Edit` tool to modify `<v>` (values), `<f>` (formulas), or `<c>` (cells) in the worksheet XML. [skills/minimax-xlsx/SKILL.md:52-56]()
    *   **Automated**: Use `xlsx_insert_row.py` or `xlsx_add_column.py` to handle complex row/column shifts and formula range updates. [skills/minimax-xlsx/SKILL.md:61-83]()
3.  **Pack**: `xlsx_pack.py` recompiles the directory into a valid OpenXML archive, validating XML well-formedness before compression. [skills/minimax-xlsx/scripts/xlsx_pack.py:4-14]()

**Surgical Edit Workflow**
```mermaid
sequenceDiagram
    participant A as Agent
    participant U as xlsx_unpack.py
    participant H as Helper Scripts
    participant P as xlsx_pack.py
    participant V as formula_check.py

    A->>U: Unpack input.xlsx to /tmp/xlsx_work/
    Note over A,H: Locate Sheet via xl/workbook.xml
    A->>H: xlsx_insert_row.py --at 5 --values B=3000
    H->>H: xlsx_shift_rows.py (Updates all XML refs)
    A->>P: Pack /tmp/xlsx_work/ to output.xlsx
    A->>V: formula_check.py output.xlsx
```
**Sources:** [skills/minimax-xlsx/SKILL.md:47-83](), [skills/minimax-xlsx/scripts/xlsx_insert_row.py:15-27](), [skills/minimax-xlsx/scripts/xlsx_shift_rows.py:4-34]()

---

## Python Utility Scripts

The skill provides a suite of specialized scripts located in `scripts/` to handle the complexities of OOXML manipulation.

| Script | Purpose | Key Logic |
| :--- | :--- | :--- |
| `xlsx_reader.py` | Data Discovery | Detects encoding (UTF-8, GBK) and audits data quality (nulls, duplicates). [skills/minimax-xlsx/scripts/xlsx_reader.py:30-114]() |
| `xlsx_insert_row.py` | Row Injection | Shifts rows down, updates `SUM` ranges, and copies styles from a reference row. [skills/minimax-xlsx/scripts/xlsx_insert_row.py:15-27]() |
| `xlsx_add_column.py` | Column Injection | Adds headers, formulas, and can apply row-wide borders for totals. [skills/minimax-xlsx/scripts/xlsx_add_column.py:15-25]() |
| `shared_strings_builder.py` | Text Management | Generates `xl/sharedStrings.xml` with XML-escaping and de-duplication. [skills/minimax-xlsx/scripts/shared_strings_builder.py:4-27]() |
| `style_audit.py` | Compliance | Checks for financial color-role violations (e.g., blue font for formulas). [skills/minimax-xlsx/scripts/style_audit.py:4-12]() |
| `libreoffice_recalc.py` | Dynamic Recalc | Uses headless LibreOffice to populate `<v>` cache elements via the Calc engine. [skills/minimax-xlsx/scripts/libreoffice_recalc.py:4-11]() |

**Sources:** [skills/minimax-xlsx/scripts/xlsx_reader.py:4-10](), [skills/minimax-xlsx/scripts/libreoffice_recalc.py:1-22](), [skills/minimax-xlsx/scripts/style_audit.py:1-23]()

---

## Financial Formatting Standards

A core requirement of the skill is adherence to the **Color = Role** semantic system used in professional financial modeling. [skills/minimax-xlsx/SKILL.md:111-118]()

### Color-Role System
*   **Blue (`0000FF`)**: Hard-coded inputs or assumptions. [skills/minimax-xlsx/SKILL.md:115-115]()
*   **Black (`000000`)**: Formulas or calculated results. [skills/minimax-xlsx/SKILL.md:116-116]()
*   **Green (`00B050`)**: Cross-sheet reference formulas. [skills/minimax-xlsx/SKILL.md:117-117]()

### Style Reference Chain
In `xl/styles.xml`, formatting is applied via an indirect reference chain where cells point to an index in `cellXfs`, which then points to font, fill, and number format IDs. [skills/minimax-xlsx/references/ooxml-cheatsheet.md:93-102]()

**Sources:** [skills/minimax-xlsx/SKILL.md:111-118](), [skills/minimax-xlsx/references/ooxml-cheatsheet.md:93-110]()

---

## Validation Pipeline

The skill employs a two-tier validation architecture to ensure formula correctness and data integrity. [skills/minimax-xlsx/scripts/formula_check.py:21-23]()

### Tier 1: Static Validation (`formula_check.py`)
This script parses the XML directly without an Excel engine. It detects:
*   **Error Values**: All 7 standard Excel error types (e.g., `#REF!`, `#DIV/0!`). [skills/minimax-xlsx/scripts/formula_check.py:15-15]()
*   **Broken Refs**: Formulas pointing to non-existent sheets or undefined named ranges. [skills/minimax-xlsx/scripts/formula_check.py:16-17]()
*   **Shared Formula Integrity**: Ensures primary cells for shared formulas exist. [skills/minimax-xlsx/scripts/formula_check.py:18-18]()

### Tier 2: Dynamic Validation (`libreoffice_recalc.py`)
Since static edits only write formula strings, the `<v>` (value) cache is often empty or stale. Tier 2 uses LibreOffice to:
1.  Open the file in the Calc engine and execute all formulas. [skills/minimax-xlsx/scripts/libreoffice_recalc.py:6-7]()
2.  Populate `<v>` elements with actual results. [skills/minimax-xlsx/scripts/libreoffice_recalc.py:7-7]()
3.  Surface runtime errors that only appear after actual computation. [skills/minimax-xlsx/scripts/libreoffice_recalc.py:10-11]()

**Sources:** [skills/minimax-xlsx/scripts/formula_check.py:1-28](), [skills/minimax-xlsx/scripts/libreoffice_recalc.py:1-22]()

---

## Minimal Template Structure

The `templates/minimal_xlsx/` directory provides a skeleton for the `CREATE` path, ensuring all mandatory OOXML components are present. [skills/minimax-xlsx/references/ooxml-cheatsheet.md:7-28]()

*   **`[Content_Types].xml`**: Declares MIME types for all files in the package. [skills/minimax-xlsx/references/ooxml-cheatsheet.md:11-11]()
*   **`_rels/.rels`**: The root relationship file pointing to `xl/workbook.xml`. [skills/minimax-xlsx/references/ooxml-cheatsheet.md:13-13]()
*   **`xl/workbook.xml`**: Lists sheets and global settings. [skills/minimax-xlsx/references/ooxml-cheatsheet.md:15-15]()
*   **`xl/styles.xml`**: Contains all font, fill, border, and number format definitions. [skills/minimax-xlsx/references/ooxml-cheatsheet.md:16-16]()
*   **`xl/sharedStrings.xml`**: A central repository for all text strings to reduce file size. [skills/minimax-xlsx/references/ooxml-cheatsheet.md:17-17]()

**Sources:** [skills/minimax-xlsx/references/ooxml-cheatsheet.md:7-28](), [skills/minimax-xlsx/SKILL.md:37-37]()

---

# Page: Word Document Skill (minimax-docx)

# Word Document Skill (minimax-docx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [skills/minimax-docx/.gitignore](skills/minimax-docx/.gitignore)
- [skills/minimax-docx/LICENSE](skills/minimax-docx/LICENSE)

</details>



The `minimax-docx` skill provides a professional-grade framework for creating, editing, and formatting Microsoft Word documents (.docx) using the OpenXML SDK on .NET. It is designed to handle complex document structures with high fidelity, ensuring CJK typography compliance and structural integrity through XSD validation.

Sources: [README.md:24-24](), [README_zh.md:24-24]()

## Architecture & Pipelines

The skill is organized into three distinct operational pipelines that govern how documents are processed. These pipelines bridge the gap between high-level user intent and the underlying OpenXML manipulation logic.

### Pipeline A: CREATE (From Scratch)
Generates a new document by assembling OpenXML elements (paragraphs, tables, sections) into a valid package. It relies on the `ElementOrder` utility to ensure that the resulting XML adheres to the strict schema requirements of WordprocessingML.

### Pipeline B: EDIT CONTENT (In-Place)
Modifies existing documents while preserving original formatting. This pipeline utilizes the `TrackChangesHelper` to manage revisions and the `StyleAnalyzer` to ensure that new content inherits the correct document-level styles.

### Pipeline C: APPLY TEMPLATE (Transformation)
Maps raw data or unformatted text onto a predefined `.dotx` or `.docx` template. This pipeline uses an **XSD Validation Gate** to verify that the final output matches the expected structural constraints before saving.

### Data Flow: Natural Language to OpenXML
The following diagram illustrates how natural language commands are translated into .NET execution through the `MiniMaxAIDocx.Cli`.

**Document Processing Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_REQ["User Request (e.g., 'Add a table with 3 rows')"]
    end

    subgraph "CLILayer (MiniMaxAIDocx.Cli)"
        CLI_EXEC["Program.cs (Main)"]
        CMD_PARSER["Command Parser"]
    end

    subgraph "CoreEngine (OpenXML SDK)"
        PIPELINE_ROUTER["Pipeline Router"]
        
        subgraph "Utilities"
            EO["ElementOrder.cs"]
            SA["StyleAnalyzer.cs"]
            UC["UnitConverter.cs"]
            TCH["TrackChangesHelper.cs"]
        end
        
        VAL_GATE["XSD Validation Gate"]
    end

    NL_REQ --> CLI_EXEC
    CLI_EXEC --> CMD_PARSER
    CMD_PARSER --> PIPELINE_ROUTER
    
    PIPELINE_ROUTER --> EO
    PIPELINE_ROUTER --> SA
    PIPELINE_ROUTER --> TCH
    
    EO --> VAL_GATE
    SA --> VAL_GATE
    VAL_GATE --> OUT[".docx Output"]
```
Sources: [README.md:24-24](), [README_zh.md:24-24]()

## Core Components

### OpenXML Utility Classes
The skill provides a suite of C# utility classes located in the core engine to simplify low-level OpenXML operations:

| Class | Responsibility |
| :--- | :--- |
| `ElementOrder` | Enforces the correct sequence of XML children (e.g., ensuring `pPr` comes before `r` in a paragraph). |
| `StyleAnalyzer` | Extracts and compares styles from the `styles.xml` part to maintain visual consistency. |
| `TrackChangesHelper` | Programmatically accepts or rejects `w:ins` and `w:del` elements. |
| `UnitConverter` | Converts between standard units (inches, cm, points) and OpenXML internal units (Twips, EMUs). |

### C# Sample Library
The `Samples/*.cs` directory contains reference implementations for common document patterns. These serve as the "Code Entity Space" templates that the AI agent uses to generate valid C# code for document manipulation.

**Entity Mapping: Intent to Sample Code**
```mermaid
graph LR
    subgraph "IntentSpace"
        INTENT_TAB["Create Complex Table"]
        INTENT_SEC["Manage Sections/Headers"]
        INTENT_IMG["Insert/Anchor Images"]
    end

    subgraph "CodeEntitySpace (Samples/*.cs)"
        SAMP_TAB["TableSample.cs"]
        SAMP_SEC["SectionHeaderSample.cs"]
        SAMP_IMG["ImageAnchorSample.cs"]
    end

    subgraph "SDKImplementation"
        SDK_TABLE["DocumentFormat.OpenXml.Wordprocessing.Table"]
        SDK_SEC["DocumentFormat.OpenXml.Wordprocessing.SectionProperties"]
    end

    INTENT_TAB --> SAMP_TAB
    INTENT_SEC --> SAMP_SEC
    INTENT_IMG --> SAMP_IMG

    SAMP_TAB --> SDK_TABLE
    SAMP_SEC --> SDK_SEC
```

## Technical Features

### CJK Typography Support
The skill includes specific logic for handling Chinese, Japanese, and Korean (CJK) characters, which require specific font settings in OpenXML:
*   **Hinting**: Setting `w:hint="eastAsia"` in the `w:rFonts` element.
*   **Line Breaking**: Configuring `w:kinsoku` (line-breaking rules) and `w:overflowPunct` (hanging punctuation).

### XSD Validation Gate
Before a document is finalized, it passes through a validation gate. This uses the `OpenXmlValidator` class to check the document against the Office Open XML schemas. This prevents the generation of "corrupt" files that Word cannot open.

### CLI Usage
The skill is primarily invoked via `MiniMaxAIDocx.Cli`. Key commands include:
*   `create`: Initializes a new document from a JSON specification.
*   `edit`: Applies a set of `ChangeInstructions` to an existing file.
*   `apply-template`: Merges data into a `.dotx` file.

## Reference Guides
The skill directory includes several markdown files that serve as the knowledge base for the AI:
*   `openxml_encyclopedia`: A deep dive into the WordprocessingML tag hierarchy.
*   `design_principles`: Best practices for document layout, white space, and hierarchy.
*   `troubleshooting`: Solutions for common OpenXML SDK errors (e.g., "Part already exists" or "Namespace prefix not defined").

Sources: [README.md:24-24](), [README_zh.md:24-24]()

---

# Page: PowerPoint Skill (pptx-generator)

# PowerPoint Skill (pptx-generator)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/pptx-generator/SKILL.md](skills/pptx-generator/SKILL.md)
- [skills/pptx-generator/references/design-system.md](skills/pptx-generator/references/design-system.md)
- [skills/pptx-generator/references/editing.md](skills/pptx-generator/references/editing.md)
- [skills/pptx-generator/references/pitfalls.md](skills/pptx-generator/references/pitfalls.md)
- [skills/pptx-generator/references/pptxgenjs.md](skills/pptx-generator/references/pptxgenjs.md)
- [skills/pptx-generator/references/slide-types.md](skills/pptx-generator/references/slide-types.md)

</details>



The `pptx-generator` skill provides a comprehensive toolkit for programmatically creating, editing, and analyzing PowerPoint presentations. It leverages a modular architecture for generating new decks from scratch using **PptxGenJS**, while also supporting XML-based workflows for modifying existing templates and **MarkItDown** for content extraction.

## Modular Slide Architecture

The skill employs a "one file per slide" pattern to ensure maintainability and enable parallel generation by AI subagents.

### Implementation Flow
1.  **Slide Modules**: Each slide is defined in a standalone JavaScript file (e.g., `slides/slide-01.js`) [skills/pptx-generator/SKILL.md:81-84]().
2.  **Interface**: Every module must export a synchronous `createSlide(pres, theme)` function [skills/pptx-generator/SKILL.md:154-155]().
3.  **Aggregation**: A `compile.js` script imports these modules and executes them in sequence to build the final `.pptx` file [skills/pptx-generator/SKILL.md:95-118]().
4.  **Preview Mode**: Each slide file includes a `require.main === module` block, allowing developers to generate a single-slide preview for rapid iteration [skills/pptx-generator/SKILL.md:169-181]().

### System Entity Map: Generation Workflow
This diagram maps the natural language requirements to the specific code entities used in the generation pipeline.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A["User Request: 'Create a 5-slide deck'"]
        B["Design Requirements: 'Professional, Blue theme'"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (pptx-generator)"]
        C["compile.js (Aggregator)"]
        D["theme Object (Contract)"]
        E["slides/slide-XX.js (Modules)"]
        F["createSlide(pres, theme) (Interface)"]
        G["PptxGenJS (Engine)"]
    end

    A --> C
    B --> D
    D --> F
    C --> E
    E --> F
    F --> G
    G --> H[".pptx Output"]
```
Sources: [skills/pptx-generator/SKILL.md:79-118](), [skills/pptx-generator/SKILL.md:144-184]()

---

## Design System & Theme Contract

To ensure visual consistency across modularly generated slides, the skill enforces a **Theme Object Contract**.

### Theme Object Contract
The `theme` object passed to `createSlide` must contain exactly five keys [skills/pptx-generator/SKILL.md:188-200]():

| Key | Purpose | Example |
| :--- | :--- | :--- |
| `theme.primary` | Darkest color, used for titles and primary branding | `"22223b"` |
| `theme.secondary` | Dark accent, used for body text or subheaders | `"4a4e69"` |
| `theme.accent` | Mid-tone accent for highlights | `"9a8c98"` |
| `theme.light` | Light accent for borders or secondary shapes | `"c9ada7"` |
| `theme.bg` | Background color | `"f2e9e4"` |

### Style Recipes
The design system defines "Style Recipes" (Sharp, Soft, Rounded, Pill) that dictate the `rectRadius` and shape choices to match the presentation's tone [skills/pptx-generator/SKILL.md:71-73]().

### Typography Standards
- **English Font**: Arial (default) [skills/pptx-generator/SKILL.md:31]().
- **Chinese Font**: Microsoft YaHei [skills/pptx-generator/SKILL.md:32]().
- **Page Badge**: Every slide except the Cover must include a page number at `x: 9.3", y: 5.1"` [skills/pptx-generator/SKILL.md:204-208]().

Sources: [skills/pptx-generator/SKILL.md:27-37](), [skills/pptx-generator/SKILL.md:188-200](), [skills/pptx-generator/references/design-system.md:3-25]()

---

## Slide Type Classification

Every slide must be classified into one of five standard types to ensure structural variety [skills/pptx-generator/references/slide-types.md:3-4]().

| Type | Purpose | Key Elements |
| :--- | :--- | :--- |
| **Cover Page** | Opening & Tone | Large Title (72-120px), Subtitle, Background Motif [skills/pptx-generator/references/slide-types.md:5-38]() |
| **Table of Contents** | Navigation | Section list, prominent numbering, scannable structure [skills/pptx-generator/references/slide-types.md:68-123]() |
| **Section Divider** | Transitions | Large section number, high contrast, minimal text [skills/pptx-generator/references/slide-types.md:152-200]() |
| **Content Page** | Information | Varied layouts (Grid, 2-Column, Callout), visual anchors [skills/pptx-generator/SKILL.md:77]() |
| **Summary** | Closing | Key takeaways, Contact Info, "Thank You" [skills/pptx-generator/SKILL.md:3]() |

Sources: [skills/pptx-generator/SKILL.md:77](), [skills/pptx-generator/references/slide-types.md:1-200]()

---

## XML Editing Workflow

For existing presentations, the skill uses a zero-format-loss XML manipulation workflow.

### Process Pipeline
1.  **Extraction**: Use `markitdown` to analyze the existing content [skills/pptx-generator/references/editing.md:7-12]().
2.  **Unpack**: Extract the `.pptx` (which is a ZIP) into an XML tree using Python's `zipfile` [skills/pptx-generator/references/editing.md:29]().
3.  **Structural Edit**: Modify `ppt/presentation.xml` and `<p:sldIdLst>` to reorder, delete, or duplicate slides [skills/pptx-generator/references/editing.md:31-35]().
4.  **Content Injection**: Update text within `slide{N}.xml` files.
5.  **Pack**: Repack the XML tree into a valid `.pptx` file [skills/pptx-generator/references/editing.md:42]().

### XML Entity Mapping: Template Editing
This diagram maps the logical operations of editing a template to the underlying OpenXML file structure.

```mermaid
graph LR
    subgraph "LogicalOperation" ["Logical Operation"]
        OP1["Change Text"]
        OP2["Reorder Slides"]
        OP3["Add New Slide"]
    end

    subgraph "XMLEntity" ["XML Entity (OpenXML)"]
        XML1["ppt/slides/slideN.xml"]
        XML2["ppt/presentation.xml"]
        XML3["[Content_Types].xml"]
        XML4["ppt/slides/_rels/slideN.xml.rels"]
    end

    OP1 --> XML1
    OP2 --> XML2
    OP3 --> XML1
    OP3 --> XML3
    OP3 --> XML4
```
Sources: [skills/pptx-generator/references/editing.md:64-81]()

---

## Common Pitfalls & QA

### Critical Technical Constraints (PptxGenJS)
- **No Async**: `createSlide()` must be synchronous; `compile.js` does not await modules [skills/pptx-generator/references/pitfalls.md:66-74]().
- **Hex Colors**: Never use the `#` prefix (e.g., use `"FF0000"`, not `"#FF0000"`) as it corrupts the file [skills/pptx-generator/references/pitfalls.md:76-81]().
- **Object Mutation**: PptxGenJS mutates option objects in-place. Always use factory functions to create new option objects for each call [skills/pptx-generator/references/pitfalls.md:100-112]().
- **Opacity**: Never encode opacity in hex strings (e.g., `RRGGBBAA`). Use the explicit `opacity` or `transparency` property [skills/pptx-generator/references/pitfalls.md:83-88]().

### QA Workflow
Developers must perform a verification loop using `markitdown` to ensure no placeholder text (e.g., "Lorem Ipsum", "XXXX") remains in the final output [skills/pptx-generator/references/pitfalls.md:17-23]().

Sources: [skills/pptx-generator/references/pitfalls.md:1-112]()

---

# Page: PPTX Plugin (plugins/pptx-plugin)

# PPTX Plugin (plugins/pptx-plugin)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/pptx-plugin/.claude-plugin/marketplace.json](plugins/pptx-plugin/.claude-plugin/marketplace.json)
- [plugins/pptx-plugin/.claude-plugin/plugin.json](plugins/pptx-plugin/.claude-plugin/plugin.json)
- [plugins/pptx-plugin/README.md](plugins/pptx-plugin/README.md)

</details>



The `pptx-plugin` is a standalone, multi-agent orchestration system designed for professional PowerPoint generation and editing. Unlike the standard `pptx-generator` skill, this plugin is optimized for integration with AI agents (like Claude) using a specialized manifest and a distributed sub-agent architecture. It supports two primary workflows: **Generation from Scratch** using `PptxGenJS` code modules and **Template-based Editing** via XML manipulation [plugins/pptx-plugin/README.md:1-9]().

## Relationship to pptx-generator

While the `pptx-generator` skill provides the core logic for slide types and design recipes, the `pptx-plugin` serves as the deployment-ready package for external agents. It encapsulates the skills within a plugin manifest structure and introduces a high-level orchestration layer that coordinates multiple specialized agents to handle complex presentation structures [plugins/pptx-plugin/.claude-plugin/plugin.json:1-5]().

## Plugin Manifests

The plugin is registered via standard manifest files that define its capabilities and metadata for agent discovery.

| File | Purpose |
|:---|:---|
| `.claude-plugin/plugin.json` | Defines the plugin name, version, and the text-only QA capability [plugins/pptx-plugin/.claude-plugin/plugin.json:1-5](). |
| `.claude-plugin/marketplace.json` | Contains ownership information, versioning, and the internal skill path pointers [plugins/pptx-plugin/.claude-plugin/marketplace.json:1-22](). |

Sources: [plugins/pptx-plugin/.claude-plugin/plugin.json:1-5](), [plugins/pptx-plugin/.claude-plugin/marketplace.json:1-22]()

## Multi-Agent Orchestration Architecture

The `pptx-plugin` operates through a hierarchical orchestration model. Instead of a single agent attempting to generate an entire deck, the system delegates specific slide types to specialized sub-agents. This allows for concurrent generation (up to 5 agents) and ensures higher quality through focused prompts [plugins/pptx-plugin/README.md:38-48]().

### High-Level Workflow (Creation from Scratch)

Presentation generation follows a structured pipeline from requirement analysis to final compilation:

1.  **Requirements Analysis**: Search and understand user needs [plugins/pptx-plugin/README.md:35-35]().
2.  **Design Selection**: Use `color-font-skill` to define the visual identity [plugins/pptx-plugin/README.md:36-36]().
3.  **Outline Design**: Use `ppt-orchestra-skill` to create the PPT structure [plugins/pptx-plugin/README.md:37-37]().
4.  **Agent Spawning**: Trigger up to 5 concurrent sub-agents to write individual JavaScript slide modules [plugins/pptx-plugin/README.md:38-38]().
5.  **Compilation**: Aggregate all generated `.js` modules into a final `.pptx` file [plugins/pptx-plugin/README.md:39-39]().

### Code-to-Natural-Language Mapping

The following diagram bridges the agent prompt files (Natural Language Space) to the generated code artifacts and directory structure (Code Entity Space).

**Diagram: Multi-Agent to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace (Agent Prompts)"
        A1["cover-page-generator"]
        A2["table-of-contents-generator"]
        A3["section-divider-generator"]
        A4["content-page-generator"]
        A5["summary-page-generator"]
    end

    subgraph "CodeEntitySpace (File System)"
        D1["slides/slide-01.js"]
        D2["slides/slide-02.js"]
        D3["slides/imgs/"]
        D4["slides/output/presentation.pptx"]
    end

    A1 -- "Generates" --> D1
    A2 -- "Generates" --> D2
    A4 -- "Generates" --> D2
    D1 -- "ImportsImagesFrom" --> D3
    D2 -- "CompiledInto" --> D4
```
Sources: [plugins/pptx-plugin/README.md:41-65]()

## Specialized Slide Agents

The plugin utilizes five distinct agent types, each mapped to a specific slide role. These agents are responsible for generating `PptxGenJS` code that adheres to specific layout and branding rules, such as using `Microsoft YaHei` for Chinese and `Arial` for English [plugins/pptx-plugin/README.md:67-68]().

For details on the prompt engineering and context passing for these agents, see **[PPTX Plugin — Slide Agent Definitions](#4.1)**.

## Core Sub-Skills

The plugin's functionality is powered by five internal sub-skills that manage everything from the XML editing of existing files to the QA of generated content.

**Diagram: Sub-Skill Interaction Flow**
```mermaid
graph LR
    subgraph "OrchestrationAndLogic"
        SK1["ppt-orchestra-skill"]
        SK2["ppt-editing-skill"]
    end

    subgraph "DesignAndAssets"
        SK3["color-font-skill"]
        SK4["design-style-skill"]
    end

    subgraph "Execution"
        SK5["slide-making-skill"]
    end

    SK1 -- "Coordinates" --> SK5
    SK2 -- "Uses" --> SK4
    SK3 -- "ProvidesThemeTo" --> SK5
    SK4 -- "ProvidesLayoutTo" --> SK5
```
Sources: [plugins/pptx-plugin/README.md:24-39]()

### Creation vs. Editing
- **Creation**: Heavily relies on `slide-making-skill` and `ppt-orchestra-skill` to generate new JS-based slides [plugins/pptx-plugin/README.md:31-39]().
- **Editing**: Uses `python -m markitdown` for extraction and `ppt-editing-skill` for direct XML manipulation of templates [plugins/pptx-plugin/README.md:13-28]().

For details on how these skills interlock and the technical requirements for each, see **[PPTX Plugin — Sub-Skills](#4.2)**.

---

# Page: PPTX Plugin — Slide Agent Definitions

# PPTX Plugin — Slide Agent Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/pptx-plugin/agents/content-page-generator.md](plugins/pptx-plugin/agents/content-page-generator.md)
- [plugins/pptx-plugin/agents/cover-page-generator.md](plugins/pptx-plugin/agents/cover-page-generator.md)
- [plugins/pptx-plugin/agents/section-divider-generator.md](plugins/pptx-plugin/agents/section-divider-generator.md)
- [plugins/pptx-plugin/agents/summary-page-generator.md](plugins/pptx-plugin/agents/summary-page-generator.md)
- [plugins/pptx-plugin/agents/table-of-contents-generator.md](plugins/pptx-plugin/agents/table-of-contents-generator.md)

</details>



The PPTX Plugin employs a multi-agent orchestration strategy to generate professional presentations. Rather than using a single monolithic prompt, the system divides the labor among five specialized sub-agents. Each agent is defined by a markdown prompt file that encodes specific design principles, layout logic, and font hierarchies for a particular slide category.

## Orchestration and Concurrency

The orchestrator manages the lifecycle of a presentation by spawning up to 5 concurrent agents to handle different slide types simultaneously. This parallel execution significantly reduces the latency of generating large decks.

### Data Flow and Context Passing
When the orchestrator invokes a sub-agent, it passes a specific context package containing:
1.  **Global Theme**: Font family and color palette selections.
2.  **Slide Metadata**: Slide index (for the mandatory page badge) and total slide count.
3.  **Content**: The specific text, data, or section headers intended for that slide.
4.  **Sub-Skills**: Access to `slide-making-skill` (for PptxGenJS code generation) and `design-style-skill` (for visual recipes).

### Agent-to-Code Mapping
The following diagram illustrates how the natural language definitions in the `agents/` directory map to the generation of executable code via the `slide-making-skill`.

**Diagram: Slide Agent Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Prompt Definitions)"
        A["cover-page-generator.md"]
        B["table-of-contents-generator.md"]
        C["section-divider-generator.md"]
        D["content-page-generator.md"]
        E["summary-page-generator.md"]
    end

    subgraph "Code Entity Space (Execution)"
        Orch["ppt-orchestra-skill"]
        SMS["slide-making-skill"]
        DSS["design-style-skill"]
        PptxGen["PptxGenJS Engine"]
    end

    Orch -->|"Spawns 1-5 Concurrent Tasks"| A
    Orch --> B
    Orch --> C
    Orch --> D
    Orch --> E

    A & B & C & D & E -->|"Consults Recipes"| DSS
    A & B & C & D & E -->|"Calls createSlide()"| SMS
    SMS -->|"Outputs .js"| PptxGen
```
**Sources:** [plugins/pptx-plugin/agents/cover-page-generator.md:1-9](), [plugins/pptx-plugin/agents/content-page-generator.md:1-9](), [plugins/pptx-plugin/agents/table-of-contents-generator.md:1-10]().

---

## 1. Cover Page Generator
The `cover-page-generator` is responsible for the first impression of the deck. It focuses on dramatic font contrast and visual anchoring.

*   **Layouts**: Supports **Asymmetric Left-Right** (Corporate/Reports) and **Center-Aligned** (Inspirational/Pitches) [plugins/pptx-plugin/agents/cover-page-generator.md:13-38]().
*   **Hierarchy**: Enforces a strict 3x-5x ratio for the Main Title (72-120px) relative to supporting text [plugins/pptx-plugin/agents/cover-page-generator.md:44-49]().
*   **Workflow**: Analyzes tone (Corporate vs. Creative) before selecting visual assets [plugins/pptx-plugin/agents/cover-page-generator.md:77-83]().

**Sources:** [plugins/pptx-plugin/agents/cover-page-generator.md:1-90]()

---

## 2. Table of Contents Generator
The `table-of-contents-generator` focuses on navigation and information architecture.

*   **Layout Logic**:
    *   3-5 sections: **Vertical List** or **Sidebar Navigation** [plugins/pptx-plugin/agents/table-of-contents-generator.md:15-28](), [plugins/pptx-plugin/agents/table-of-contents-generator.md:44-55]().
    *   4-6 sections: **Two-Column Grid** [plugins/pptx-plugin/agents/table-of-contents-generator.md:30-42]().
    *   Creative decks: **Card-Based Layout** [plugins/pptx-plugin/agents/table-of-contents-generator.md:57-70]().
*   **Requirements**: Must include a **Page Number Badge (角标)** in the bottom-right corner and use consistent numbering (e.g., 01, 02...) [plugins/pptx-plugin/agents/table-of-contents-generator.md:103-108]().

**Sources:** [plugins/pptx-plugin/agents/table-of-contents-generator.md:1-126]()

---

## 3. Section Divider Generator
Section dividers act as "pause moments" and use bold, minimal designs to signal transitions.

*   **Visual Anchors**: Uses oversized section numbers (72-120px) as the primary focal point [plugins/pptx-plugin/agents/section-divider-generator.md:69-73]().
*   **Layouts**: Includes **Bold Center**, **Left-Aligned with Accent Block**, **Split Background**, and **Full-Bleed Background with Overlay** [plugins/pptx-plugin/agents/section-divider-generator.md:15-63]().
*   **Consistency**: The prompt mandates that all dividers within a single deck maintain the same style for structural coherence [plugins/pptx-plugin/agents/section-divider-generator.md:100-101]().

**Sources:** [plugins/pptx-plugin/agents/section-divider-generator.md:1-108]()

---

## 4. Content Page Generator
This is the most complex agent, handling six distinct content subtypes. It is strictly forbidden from using plain text; every slide must have a visual element (icon, SVG shape, chart, or image) [plugins/pptx-plugin/agents/content-page-generator.md:102-102](), [plugins/pptx-plugin/agents/content-page-generator.md:109-109]().

### Content Subtypes and Layouts
| Subtype | Visual Requirement | Layout Pattern |
| :--- | :--- | :--- |
| **Text** | Icons/SVG shapes | Bullets with visual interest [plugins/pptx-plugin/agents/content-page-generator.md:15-25]() |
| **Mixed Media** | Half-bleed image | Two-column (Text + Image) [plugins/pptx-plugin/agents/content-page-generator.md:27-37]() |
| **Data Viz** | SVG Chart (bar/ring) | Chart + 1-3 key takeaways [plugins/pptx-plugin/agents/content-page-generator.md:39-50]() |
| **Comparison** | Distinct side-by-side cards | Option A vs. Option B [plugins/pptx-plugin/agents/content-page-generator.md:52-63]() |
| **Timeline** | Connectors/Arrows | Numbered phases/journey [plugins/pptx-plugin/agents/content-page-generator.md:65-74]() |
| **Image Showcase** | Hero image | Visual-first with supporting caption [plugins/pptx-plugin/agents/content-page-generator.md:76-87]() |

**Sources:** [plugins/pptx-plugin/agents/content-page-generator.md:11-87]()

### Design Constraints
*   **Alignment**: Body text must be left-aligned; centered paragraphs or bullet lists are prohibited [plugins/pptx-plugin/agents/content-page-generator.md:100-100]().
*   **Margins**: Minimum 0.5" margins and 0.3-0.5" spacing between blocks [plugins/pptx-plugin/agents/content-page-generator.md:103-103]().
*   **Page Badge**: Mandatory inclusion for every content slide [plugins/pptx-plugin/agents/content-page-generator.md:111-111]().

---

## 5. Summary Page Generator
The `summary-page-generator` creates the closing impact and provides next steps.

*   **Functional Layouts**:
    *   **Key Takeaways**: 3-5 scannable points with icons [plugins/pptx-plugin/agents/summary-page-generator.md:15-26]().
    *   **CTA / Next Steps**: Focuses on action items and contact info [plugins/pptx-plugin/agents/summary-page-generator.md:28-41]().
    *   **Thank You / Contact**: Centered message for conference/keynote endings [plugins/pptx-plugin/agents/summary-page-generator.md:43-54]().
    *   **Split Recap**: Combined takeaways and next steps [plugins/pptx-plugin/agents/summary-page-generator.md:56-67]().
*   **Hierarchy**: The closing title ("Thank You" or "Summary") is commanded to be 48-72px [plugins/pptx-plugin/agents/summary-page-generator.md:71-73]().

**Sources:** [plugins/pptx-plugin/agents/summary-page-generator.md:1-106]()

---

## Verification Pipeline
Every agent follows a standard `Workflow` that includes a self-correction loop using the `markitdown` utility.

**Diagram: Agent Verification Loop**
```mermaid
graph LR
    subgraph "Generation Phase"
        Plan["1. Analyze Content"] --> Choose["2. Select Layout"]
        Choose --> Write["3. slide-making-skill (JS)"]
    end

    subgraph "Verification Phase"
        Write --> Preview["4. Generate slide-XX-preview.pptx"]
        Preview --> Extract["5. python -m markitdown"]
        Extract --> Check{"Content Present?"}
        Check -- "No/Placeholder" --> Write
        Check -- "Yes" --> Final["Final Slide Output"]
    end
```

### Key Verification Steps:
1.  **Preview Generation**: Creates a slide-specific file (e.g., `slide-XX-preview.pptx`) [plugins/pptx-plugin/agents/content-page-generator.md:126-126]().
2.  **Text Extraction**: Uses `markitdown` to read the generated file and ensure no placeholder text (like "Lorem Ipsum") remains [plugins/pptx-plugin/agents/cover-page-generator.md:90-90]().
3.  **Badge Check**: Specifically verifies the presence of the **Page Number Badge (角标)** [plugins/pptx-plugin/agents/section-divider-generator.md:108-108]().

**Sources:** [plugins/pptx-plugin/agents/content-page-generator.md:121-126](), [plugins/pptx-plugin/agents/table-of-contents-generator.md:120-126](), [plugins/pptx-plugin/agents/section-divider-generator.md:103-108]()

---

# Page: PPTX Plugin — Sub-Skills

# PPTX Plugin — Sub-Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/pptx-plugin/skills/color-font-skill/SKILL.md](plugins/pptx-plugin/skills/color-font-skill/SKILL.md)
- [plugins/pptx-plugin/skills/design-style-skill/SKILL.md](plugins/pptx-plugin/skills/design-style-skill/SKILL.md)
- [plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md](plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md)
- [plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md](plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md)
- [plugins/pptx-plugin/skills/slide-making-skill/SKILL.md](plugins/pptx-plugin/skills/slide-making-skill/SKILL.md)
- [plugins/pptx-plugin/skills/slide-making-skill/pptxgenjs.md](plugins/pptx-plugin/skills/slide-making-skill/pptxgenjs.md)

</details>



This page documents the five specialized sub-skills located within `plugins/pptx-plugin/skills/`. These skills provide the granular logic for orchestration, code-based slide generation, XML-based template editing, and visual design systems. They interlock to support both "Create from Scratch" (via PptxGenJS) and "Edit Existing" (via OpenXML/XML) workflows.

## 1. Orchestration & QA (`ppt-orchestra-skill`)

The `ppt-orchestra-skill` serves as the high-level planning layer. It defines the structural taxonomy of a presentation and enforces quality standards through a mandatory verification loop.

### Slide Classification
To prevent "layout drift," every slide generated from scratch must be classified into one of five standard types [plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md:7-9]():
1.  **Cover Page**: Opening tone and branding [plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md:11-13]().
2.  **Table of Contents**: Navigation for 3–5 sections [plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md:14-16]().
3.  **Section Divider**: Transitions between major parts [plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md:17-19]().
4.  **Content Page**: Sub-classified into Text, Mixed Media, Data Viz, Comparison, Timeline, or Image Showcase [plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md:20-26]().
5.  **Summary / Closing**: Key takeaways and Call to Action (CTA) [plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md:27-29]().

### The QA Verification Loop
The orchestrator uses `markitdown` to extract text from generated `.pptx` files to verify content accuracy [plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md:126-130]().
*   **Placeholder Detection**: Greps for "xxxx", "lorem", or "ipsum" to ensure no template artifacts remain [plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md:132-138]().
*   **Iterative Fixes**: At least one "fix-and-verify" cycle is required before declaring success [plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md:140-148]().

**Sources:** [plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md:1-156]()

---

## 2. Slide Making (`slide-making-skill`)

This skill implements the "Create from Scratch" workflow using the **PptxGenJS** library. It focuses on generating individual JavaScript files (one per slide) that are later aggregated.

### Technical Constraints
*   **Synchronous Execution**: The `createSlide(pres, theme)` function must be synchronous [plugins/pptx-plugin/skills/slide-making-skill/SKILL.md:167-171]().
*   **Hex Formatting**: Hex colors must NOT include the `#` prefix (e.g., `"FF0000"`), or the resulting file will be corrupted [plugins/pptx-plugin/skills/slide-making-skill/SKILL.md:214-219]().
*   **No Async/Await**: PptxGenJS calls within the slide module must not be awaited [plugins/pptx-plugin/skills/slide-making-skill/SKILL.md:204-212]().

### Page Badge System
Every slide except the Cover Page must include a page number badge at `x: 9.3", y: 5.1"` [plugins/pptx-plugin/skills/slide-making-skill/SKILL.md:96-103]().

### Natural Language to Code Entity Mapping (Creation)

| Concept | Code Entity / Property | File Reference |
| :--- | :--- | :--- |
| **Canvas Size** | `pres.layout = 'LAYOUT_16x9'` | [plugins/pptx-plugin/skills/slide-making-skill/pptxgenjs.md:9]() |
| **Slide Unit** | Inches (e.g., `x: 0.5, y: 0.5`) | [plugins/pptx-plugin/skills/slide-making-skill/pptxgenjs.md:21]() |
| **Color Key** | `theme.primary`, `theme.accent`, etc. | [plugins/pptx-plugin/skills/slide-making-skill/SKILL.md:137-151]() |
| **Aggregation** | `node compile.js` | [plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md:89-114]() |

**Sources:** [plugins/pptx-plugin/skills/slide-making-skill/SKILL.md:1-260](), [plugins/pptx-plugin/skills/slide-making-skill/pptxgenjs.md:1-150]()

---

## 3. PPT Editing (`ppt-editing-skill`)

The `ppt-editing-skill` manages the modification of existing `.pptx` files by manipulating the underlying OpenXML structure.

### Workflow Pipeline
1.  **Unpack**: `python unpack.py` extracts the ZIP-based `.pptx` into a directory of XML files [plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md:74]().
2.  **Analyze**: `markitdown` converts the template to Markdown to identify placeholder strings [plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md:13-18]().
3.  **Structural Edit**: `add_slide.py` duplicates or removes slides by updating the `<p:sldIdLst>` in `ppt/presentation.xml` [plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md:91-98]().
4.  **Content Edit**: Parallel subagents update text in `slide{N}.xml` using specific XML entities for smart quotes (e.g., `&#x201C;`) [plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md:101-106](), [plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md:183-188]().
5.  **Pack**: `python pack.py` validates and repacks the tree [plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md:77]().

### Natural Language to Code Entity Mapping (Editing)

| Concept | Code Entity / File | File Reference |
| :--- | :--- | :--- |
| **Slide Order** | `ppt/presentation.xml` -> `<p:sldIdLst>` | [plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md:91]() |
| **Bold Text** | `<a:rPr b="1">` | [plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md:117]() |
| **Line Spacing** | `<a:pPr>` | [plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md:171]() |
| **XML Parser** | `defusedxml.minidom` | [plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md:193]() |

**Sources:** [plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md:1-194]()

---

## 4. Visual Systems (`color-font-skill` & `design-style-skill`)

These skills provide the "Design System" tokens used by the orchestrator and slide-making agents.

### Color & Typography (`color-font-skill`)
It provides 18 predefined palettes (e.g., "Modern & Healthy", "Tech & Night") [plugins/pptx-plugin/skills/color-font-skill/SKILL.md:8-27](). 
*   **Core Fonts**: "Microsoft YaHei" for Chinese, "Arial" for English [plugins/pptx-plugin/skills/color-font-skill/SKILL.md:149-152]().
*   **Theme Contract**: All palettes must map to the 5-key theme object (`primary`, `secondary`, `accent`, `light`, `bg`) [plugins/pptx-plugin/skills/slide-making-skill/SKILL.md:137-151]().

### Style Recipes (`design-style-skill`)
Defines four distinct visual "recipes" based on `rectRadius` and spacing [plugins/pptx-plugin/skills/design-style-skill/SKILL.md:18-23]():
1.  **Sharp & Compact**: 0" - 0.05" radius. For data-heavy reports [plugins/pptx-plugin/skills/design-style-skill/SKILL.md:27-41]().
2.  **Soft & Balanced**: 0.08" - 0.12" radius. Standard corporate style [plugins/pptx-plugin/skills/design-style-skill/SKILL.md:45-59]().
3.  **Rounded & Spacious**: 0.15" - 0.25" radius. Modern product marketing [plugins/pptx-plugin/skills/design-style-skill/SKILL.md:63-77]().
4.  **Pill & Airy**: 0.3" - 0.5" radius. High-end brand showcases [plugins/pptx-plugin/skills/design-style-skill/SKILL.md:81-95]().

**Sources:** [plugins/pptx-plugin/skills/color-font-skill/SKILL.md:1-157](), [plugins/pptx-plugin/skills/design-style-skill/SKILL.md:1-210]()

---

## Data Flow: Creation vs. Editing

The following diagram illustrates how the sub-skills interlock depending on the user's starting point.

### Creation vs Editing Workflow
```mermaid
graph TD
    subgraph "Planning Phase"
        ORCH["ppt-orchestra-skill"]
        CF["color-font-skill"]
        DS["design-style-skill"]
    end

    subgraph "Creation Workflow (PptxGenJS)"
        SMS["slide-making-skill"]
        COMP["compile.js"]
    end

    subgraph "Editing Workflow (OpenXML)"
        PES["ppt-editing-skill"]
        UNPACK["unpack.py"]
        ADD["add_slide.py"]
        PACK["pack.py"]
    end

    USER((User Request)) --> ORCH
    ORCH --> CF
    ORCH --> DS

    ORCH -- "If New" --> SMS
    SMS -- "Generate slide-XX.js" --> COMP
    COMP -- "Export" --> FINAL[".pptx Output"]

    ORCH -- "If Template" --> PES
    PES --> UNPACK
    UNPACK --> ADD
    ADD -- "Edit XML" --> PACK
    PACK -- "Export" --> FINAL

    FINAL -- "QA Loop" --> ORCH
```

### Design System Token Application
This diagram bridges the "Natural Language Space" of design requests to the "Code Entity Space" of PptxGenJS properties.

```mermaid
graph LR
    subgraph "Natural Language Space"
        REQ_STYLE["'Rounded Style'"]
        REQ_COLOR["'Business Blue'"]
    end

    subgraph "Code Entity Space"
        SKILL_STYLE["design-style-skill"]
        SKILL_COLOR["color-font-skill"]
        
        PROP_RADIUS["rectRadius: 0.2"]
        PROP_PRIMARY["theme.primary: '22223b'"]
        
        PP_API["PptxGenJS API"]
    end

    REQ_STYLE --> SKILL_STYLE
    REQ_COLOR --> SKILL_COLOR
    
    SKILL_STYLE --> PROP_RADIUS
    SKILL_COLOR --> PROP_PRIMARY
    
    PROP_RADIUS --> PP_API
    PROP_PRIMARY --> PP_API
```

**Sources:** [plugins/pptx-plugin/skills/ppt-orchestra-skill/SKILL.md:89-112](), [plugins/pptx-plugin/skills/ppt-editing-skill/SKILL.md:9-50](), [plugins/pptx-plugin/skills/slide-making-skill/SKILL.md:155-198](), [plugins/pptx-plugin/skills/design-style-skill/SKILL.md:101-108](), [plugins/pptx-plugin/skills/color-font-skill/SKILL.md:8-27]()

---

# Page: MiniMax API Integration

# MiniMax API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/frontend-dev/scripts/minimax_image.py](skills/frontend-dev/scripts/minimax_image.py)
- [skills/frontend-dev/scripts/minimax_music.py](skills/frontend-dev/scripts/minimax_music.py)
- [skills/frontend-dev/scripts/minimax_tts.py](skills/frontend-dev/scripts/minimax_tts.py)
- [skills/frontend-dev/scripts/minimax_video.py](skills/frontend-dev/scripts/minimax_video.py)
- [skills/minimax-multimodal-toolkit/SKILL.md](skills/minimax-multimodal-toolkit/SKILL.md)

</details>



The MiniMax API Integration provides a unified set of tools and scripts for generating high-fidelity media assets across various skills in the repository. These integrations allow AI agents to programmatically create text, images, videos, speech, and music to enhance frontend projects, create marketing materials, or generate social media content.

## Overview of Media Services

The repository integrates with the MiniMax generative platform via a set of Python scripts located in `skills/frontend-dev/scripts/` and the standalone `mmx-cli` tool [skills/minimax-multimodal-toolkit/SKILL.md:1-8](). These tools handle authentication, payload construction, and asynchronous task management for long-running generations like video and music.

### System Architecture: Media Generation Pipeline

The following diagrams illustrate how the codebase bridges the gap between natural language requests and the MiniMax API entities.

**Media API Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (e.g., 'A cat in space')"]
        Lyrics["Lyrics with Structure Tags [verse]"]
    end

    subgraph "Code Entity Space (Scripts & CLI)"
        MMX_CLI["mmx-cli (Node.js)"]
        ImageGen["minimax_image.py"]
        VideoGen["minimax_video.py"]
        TTSGen["minimax_tts.py"]
        MusicGen["minimax_music.py"]
    end

    subgraph "MiniMax API Space"
        API_Img["/image_generation"]
        API_Vid["/video_generation"]
        API_T2A["/t2a_v2 (TTS)"]
        API_Music["/music_generation"]
    end

    UserPrompt --> MMX_CLI
    UserPrompt --> ImageGen
    Lyrics --> MusicGen
    ImageGen -- "POST" --> API_Img
    VideoGen -- "POST" --> API_Vid
    TTSGen -- "POST" --> API_T2A
    MusicGen -- "POST" --> API_Music
```
**Sources:** [skills/frontend-dev/scripts/minimax_image.py:39-65](), [skills/frontend-dev/scripts/minimax_video.py:46-75](), [skills/frontend-dev/scripts/minimax_tts.py:29-76](), [skills/frontend-dev/scripts/minimax_music.py:29-74]()

**Task Management & Polling**
```mermaid
graph LR
    subgraph "Code Entity Space"
        create_task["create_task()"]
        poll_task["poll_task()"]
        download_video["download_video()"]
    end

    subgraph "MiniMax API Space"
        POST_Vid["/video_generation"]
        QUERY_Vid["/query/video_generation"]
        GET_File["/files/retrieve"]
    end

    create_task -- "Submit" --> POST_Vid
    POST_Vid -- "task_id" --> poll_task
    poll_task -- "Status Check" --> QUERY_Vid
    QUERY_Vid -- "file_id (Success)" --> download_video
    download_video -- "Get URL" --> GET_File
```
**Sources:** [skills/frontend-dev/scripts/minimax_video.py:46-135]()

## Global Configuration

All MiniMax API interactions require an API key and follow a consistent environment setup across Python scripts. The `mmx-cli` tool stores credentials locally.

| Variable | Description | Requirement |
| :--- | :--- | :--- |
| `MINIMAX_API_KEY` | Your MiniMax platform secret key | Required for Python scripts [skills/frontend-dev/scripts/minimax_image.py:20-20]() |
| `MINIMAX_API_BASE` | API Endpoint (Global or CN) | Required for Python scripts [skills/frontend-dev/scripts/minimax_image.py:23-25]() |
| `~/.mmx/credentials.json` | Local credential storage | Used by `mmx-cli` [skills/minimax-multimodal-toolkit/SKILL.md:16-17]() |

Scripts verify the presence of the `MINIMAX_API_KEY` before attempting network requests, raising a `SystemExit` if missing [skills/frontend-dev/scripts/minimax_image.py:31-32]().

## Image & Video Generation

The image and video pipelines support high-resolution media creation with advanced controls.

*   **Image Generation**: Uses the `image-01` model. It supports specific aspect ratios (e.g., `1:1`, `16:9`, `21:9`) and a `prompt_optimizer` to enhance descriptive quality [skills/frontend-dev/scripts/minimax_image.py:27-55]().
*   **Video Generation**: Primarily utilizes `MiniMax-Hailuo-2.3`. It handles the asynchronous lifecycle (Submit → Poll → Download) and supports camera control commands embedded in prompts [skills/frontend-dev/scripts/minimax_video.py:140-162]().

For detailed implementation patterns, aspect ratio lists, and camera control commands, see **[Image & Video Generation](#5.1)**.

**Sources:** [skills/frontend-dev/scripts/minimax_image.py:1-137](), [skills/frontend-dev/scripts/minimax_video.py:1-187]()

## Audio: TTS & Music Generation

The repository provides specialized tools for generating vocal and musical assets, utilized in `frontend-dev` and music-specific skills.

*   **Text-to-Speech (TTS)**: The `minimax_tts.py` script uses the `speech-2.8-hd` model by default. It allows control over `voice_id`, `speed`, `pitch`, and `emotion` tags [skills/frontend-dev/scripts/minimax_tts.py:29-41]().
*   **Music Generation**: The `minimax_music.py` script and `mmx music` command support complex song creation. Features include `lyrics_optimizer`, instrumental toggles, and specific audio settings for bitrate and sample rate [skills/frontend-dev/scripts/minimax_music.py:29-62]().

For the voice catalog reference, music prompt syntax, and CLI flag details, see **[Audio: TTS & Music Generation](#5.2)**.

**Sources:** [skills/frontend-dev/scripts/minimax_tts.py:1-127](), [skills/frontend-dev/scripts/minimax_music.py:1-157]()

## Integration Patterns

The MiniMax APIs are consumed by skills in three primary ways:

1.  **Direct CLI Usage**: Agents use `mmx-cli` for quick media generation and resource management in non-interactive modes using `--quiet` and `--output json` flags [skills/minimax-multimodal-toolkit/SKILL.md:27-38]().
2.  **Asset Pipelines**: The `gif-sticker-maker` uses `minimax_image.py` and `minimax_video.py` to create and animate characters [skills/frontend-dev/scripts/minimax_image.py:7-9]().
3.  **Music Specialization**: Skills like `buddy-sings` and `minimax-music-playlist` use the music generation API to create context-aware songs and personalized playlists.

For details on the specialized music skills and their orchestration, see **[Music Generation Skills (minimax-music-gen, buddy-sings, minimax-music-playlist)](#5.3)**.

### Common Script Arguments
Across the Python utility scripts, several standard arguments are maintained:
*   `-o`, `--output`: Destination file path [skills/frontend-dev/scripts/minimax_image.py:88]().
*   `--model`: Overrides the default generative model [skills/frontend-dev/scripts/minimax_tts.py:95]().
*   `--prompt_optimizer` / `--optimize`: Allows the engine to refine prompts for better results [skills/frontend-dev/scripts/minimax_image.py:93]().

**Sources:** [skills/frontend-dev/scripts/minimax_image.py:86-95](), [skills/frontend-dev/scripts/minimax_video.py:161-172](), [skills/minimax-multimodal-toolkit/SKILL.md:31-39]()

---

# Page: Image & Video Generation

# Image & Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/frontend-dev/scripts/minimax_image.py](skills/frontend-dev/scripts/minimax_image.py)
- [skills/frontend-dev/scripts/minimax_music.py](skills/frontend-dev/scripts/minimax_music.py)
- [skills/frontend-dev/scripts/minimax_tts.py](skills/frontend-dev/scripts/minimax_tts.py)
- [skills/frontend-dev/scripts/minimax_video.py](skills/frontend-dev/scripts/minimax_video.py)
- [skills/gif-sticker-maker/scripts/minimax_image.py](skills/gif-sticker-maker/scripts/minimax_image.py)
- [skills/gif-sticker-maker/scripts/minimax_video.py](skills/gif-sticker-maker/scripts/minimax_video.py)
- [skills/minimax-multimodal-toolkit/SKILL.md](skills/minimax-multimodal-toolkit/SKILL.md)

</details>



This page details the technical implementation and usage patterns for the MiniMax Generative Media APIs within the `minimax-skills` repository. The integration is primarily handled through specialized Python scripts and the `mmx` CLI, providing interfaces for generating high-quality visual assets used across skills like `frontend-dev`, `gif-sticker-maker`, and `minimax-multimodal-toolkit`.

## Image Generation (minimax_image.py)

The image generation system uses a synchronous request-response pattern to generate static images from text prompts, with support for character reference images to maintain visual consistency.

### Implementation Details
The core logic resides in `minimax_image.py`. It interfaces with the `/image_generation` endpoint [skills/gif-sticker-maker/scripts/minimax_image.py:75]().

**Key Functions:**
*   `generate_image()`: Constructs the JSON payload including `model`, `prompt`, `aspect_ratio`, and `subject_reference` [skills/gif-sticker-maker/scripts/minimax_image.py:50-87]().
*   `_encode_image()`: Converts local files (JPG, PNG, WebP) into base64 data URIs for API transmission [skills/gif-sticker-maker/scripts/minimax_image.py:40-47]().
*   `download_and_save()`: Handles the binary download of the generated image if the `response_format` is set to `url` [skills/gif-sticker-maker/scripts/minimax_image.py:90-96]().

### Configuration & Constraints
*   **Model Selection**: Defaults to `image-01` [skills/gif-sticker-maker/scripts/minimax_image.py:52]().
*   **Aspect Ratios**: Supports standard ratios: `1:1`, `16:9`, `4:3`, `3:2`, `2:3`, `3:4`, `9:16`, `21:9` [skills/gif-sticker-maker/scripts/minimax_image.py:28]().
*   **Batch Generation**: The `-n` or `--count` flag allows generating up to 9 images in a single request [skills/gif-sticker-maker/scripts/minimax_image.py:105]().
*   **Subject Reference**: Allows passing a local path via `--subject-ref` to maintain character likeness [skills/gif-sticker-maker/scripts/minimax_image.py:109-110]().

### Image Generation Data Flow
The following diagram illustrates the flow from a CLI command to a saved file.

**Title: Image Generation Workflow**
```mermaid
graph TD
    subgraph "CLI Space"
        A["main()"] --> B["argparse.ArgumentParser"]
    end

    subgraph "Code Entity Space"
        B --> C["_encode_image()"]
        C --> D["generate_image()"]
        D --> E["requests.post(/image_generation)"]
    end

    subgraph "External API"
        E --> F["MiniMax API Server"]
        F --> G["JSON Response (URL/Base64)"]
    end

    subgraph "Persistence"
        G --> H{"Format?"}
        H -- "url" --> I["download_and_save()"]
        H -- "base64" --> J["base64.b64decode()"]
        I --> K["Local File System"]
        J --> K
    end
```
Sources: [skills/gif-sticker-maker/scripts/minimax_image.py:50-162](), [skills/frontend-dev/scripts/minimax_image.py:39-137]()

## Video Generation (minimax_video.py)

The video generation system supports both Text-to-Video (T2V) and Image-to-Video (I2V) workflows. Unlike the image API, video generation is asynchronous, requiring a polling pattern to retrieve the final asset.

### Async Polling Pattern
Video generation follows a three-step lifecycle:
1.  **Task Creation**: Submit prompt and optional first-frame image to `/video_generation`. Returns a `task_id` [skills/gif-sticker-maker/scripts/minimax_video.py:78-111]().
2.  **Polling**: Query `/query/video_generation` using the `task_id` until the status reaches `Success` [skills/gif-sticker-maker/scripts/minimax_video.py:114-143]().
3.  **Download**: Use the resulting `file_id` to fetch a download URL via `/files/retrieve` [skills/gif-sticker-maker/scripts/minimax_video.py:146-171]().

### Model Categories
The script maintains distinct model lists based on the input type:
*   **T2V Models**: `MiniMax-Hailuo-2.3`, `MiniMax-Hailuo-02`, `T2V-01-Director`, `T2V-01` [skills/gif-sticker-maker/scripts/minimax_video.py:41-46]().
*   **I2V Models**: Adds `MiniMax-Hailuo-2.3-Fast`, `I2V-01-Director`, `I2V-01-live`, and `I2V-01` [skills/gif-sticker-maker/scripts/minimax_video.py:32-39]().

### Video Generation Lifecycle
This diagram bridges the natural language concepts of video generation to the specific functions in `minimax_video.py`.

**Title: Video Generation Async Pipeline**
```mermaid
sequenceDiagram
    participant CLI as "main()"
    participant Pipe as "generate()"
    participant API as "MiniMax API"
    
    CLI->>Pipe: "prompt, image_path, model"
    Note over Pipe: "Determines mode (T2V vs I2V)"
    Pipe->>API: "create_task(payload)"
    API-->>Pipe: "task_id"
    
    loop "poll_task() every 10s"
        Pipe->>API: "GET /query/video_generation?task_id"
        API-->>Pipe: "status: Processing/Success"
    end
    
    Pipe->>API: "download_video(file_id)"
    API->>API: "GET /files/retrieve"
    API-->>Pipe: "download_url"
    Pipe->>Pipe: "requests.get(download_url)"
    Pipe->>CLI: "Save .mp4 to disk"
```
Sources: [skills/gif-sticker-maker/scripts/minimax_video.py:78-199](), [skills/frontend-dev/scripts/minimax_video.py:46-158]()

## MiniMax CLI (mmx) Integration

The `mmx-cli` provides a unified interface for media generation, optimized for agent and CI environments using specific flags.

### Agent-Specific Flags
When calling the CLI from an AI agent, the following flags are recommended to ensure non-interactive execution:
| Flag | Purpose |
|---|---|
| `--non-interactive` | Fails fast on missing arguments [skills/minimax-multimodal-toolkit/SKILL.md:33](). |
| `--quiet` | Suppresses progress spinners for clean stdout [skills/minimax-multimodal-toolkit/SKILL.md:34](). |
| `--output json` | Returns machine-readable JSON [skills/minimax-multimodal-toolkit/SKILL.md:35](). |
| `--async` | Returns a `taskId` immediately for video tasks [skills/minimax-multimodal-toolkit/SKILL.md:36](). |

### CLI Commands
*   **Image**: `mmx image generate --prompt <text> [--aspect-ratio <ratio>]` [skills/minimax-multimodal-toolkit/SKILL.md:82-98]().
*   **Video**: `mmx video generate --prompt <text> [--model <model>] [--async]` [skills/minimax-multimodal-toolkit/SKILL.md:109-127]().

Sources: [skills/minimax-multimodal-toolkit/SKILL.md:27-154]()

## CLI Usage Reference

### Image Generation Script
```bash
python3 minimax_image.py "A prompt" -o output.png --ratio 16:9 --subject-ref ref.jpg
```
*   `--ratio`: Choices include `1:1`, `16:9`, etc. [skills/gif-sticker-maker/scripts/minimax_image.py:104]().
*   `--optimize`: Enables the `prompt_optimizer` flag in the API [skills/gif-sticker-maker/scripts/minimax_image.py:107]().

### Video Generation Script
```bash
python3 minimax_video.py "Action description" --image source.png -o final.mp4 --duration 6
```
*   `--image`: Triggers I2V mode if provided [skills/gif-sticker-maker/scripts/minimax_video.py:206]().
*   `--duration`: Supports `6` or `10` seconds [skills/gif-sticker-maker/scripts/minimax_video.py:209]().
*   `--resolution`: Choices include `720P`, `768P`, `1080P` [skills/gif-sticker-maker/scripts/minimax_video.py:210]().

Sources: [skills/gif-sticker-maker/scripts/minimax_image.py:99-113](), [skills/gif-sticker-maker/scripts/minimax_video.py:201-213]()

---

# Page: Audio: TTS & Music Generation

# Audio: TTS & Music Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/frontend-dev/scripts/minimax_image.py](skills/frontend-dev/scripts/minimax_image.py)
- [skills/frontend-dev/scripts/minimax_music.py](skills/frontend-dev/scripts/minimax_music.py)
- [skills/frontend-dev/scripts/minimax_tts.py](skills/frontend-dev/scripts/minimax_tts.py)
- [skills/frontend-dev/scripts/minimax_video.py](skills/frontend-dev/scripts/minimax_video.py)
- [skills/minimax-multimodal-toolkit/SKILL.md](skills/minimax-multimodal-toolkit/SKILL.md)

</details>



The MiniMax Skills library provides robust integration for high-fidelity audio synthesis and musical composition via the MiniMax generative APIs. These capabilities are primarily implemented through specialized Python scripts in `skills/frontend-dev/scripts/` and the global `mmx` CLI tool.

## Architecture Overview

Audio generation is handled by two primary scripts that manage authentication, payload construction, and API interaction. While `minimax_tts.py` operates synchronously for rapid speech generation, `minimax_music.py` supports both synchronous hex-stream returns and URL-based downloads.

### System Entity Mapping
The following diagram maps the high-level audio requirements to the specific code entities and API endpoints responsible for execution.

**Audio Generation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "UserPrompt"["User Audio Request"]
        "Lyrics"["Song Lyrics with [Tags]"]
        "VoiceSelection"["Voice ID / Character Profile"]
    end

    subgraph "Code Entity Space: frontend-dev/scripts/"
        "TTS_Script"["minimax_tts.py"]
        "Music_Script"["minimax_music.py"]
        "MMX_CLI"["mmx-cli (Global)"]
    end

    subgraph "External API: MiniMax"
        "T2A_V2"["/v1/t2a_v2"]
        "Music_Gen"["/v1/music_generation"]
    end

    "UserPrompt" --> "TTS_Script"
    "VoiceSelection" --> "TTS_Script"
    "Lyrics" --> "Music_Script"
    
    "TTS_Script" -- "POST tts()" --> "T2A_V2"
    "Music_Script" -- "POST generate_music()" --> "Music_Gen"
    "MMX_CLI" -- "mmx speech synthesize" --> "T2A_V2"
    "MMX_CLI" -- "mmx music generate" --> "Music_Gen"
```
Sources: [skills/frontend-dev/scripts/minimax_tts.py:29-42](), [skills/frontend-dev/scripts/minimax_music.py:29-40](), [skills/minimax-multimodal-toolkit/SKILL.md:156-162]()

---

## Text-to-Speech (TTS) Integration

The TTS implementation utilizes the MiniMax `speech-2.8-hd` model by default, supporting emotional tags and high-definition audio output.

### Core Script: `minimax_tts.py`
This script [skills/frontend-dev/scripts/minimax_tts.py:1-13]() serves as a self-contained utility for generating speech. It maps CLI arguments to the `tts()` function [skills/frontend-dev/scripts/minimax_tts.py:29-42]().

**Key Implementation Details:**
- **Authentication**: Requires `MINIMAX_API_KEY` and `MINIMAX_API_BASE` environment variables [skills/frontend-dev/scripts/minimax_tts.py:20-25]().
- **Output Format**: Uses `hex` output format from the API, converted to raw bytes for file writing [skills/frontend-dev/scripts/minimax_tts.py:63-87]().
- **Parameters**: Supports `speed` (0.5-2.0), `volume` (0.1-10), `pitch` (-12 to 12), and `emotion` tags [skills/frontend-dev/scripts/minimax_tts.py:96-99]().

### Voice Catalog Reference
While the API supports custom voices, the following standard IDs are frequently used:

| Voice ID | Description | Default In |
| :--- | :--- | :--- |
| `male-qn-qingse` | Default Male Voice | `minimax_tts.py` [skills/frontend-dev/scripts/minimax_tts.py:31]() |
| `English_expressive_narrator` | Default English Narrator | `mmx-cli` [skills/minimax-multimodal-toolkit/SKILL.md:169]() |
| `female-shaonv` | Young Female | Examples [skills/frontend-dev/scripts/minimax_tts.py:9]() |
| `male-qn-jingying` | Elite/Professional Male | Examples [skills/frontend-dev/scripts/minimax_tts.py:10]() |

Sources: [skills/frontend-dev/scripts/minimax_tts.py:29-42](), [skills/minimax-multimodal-toolkit/SKILL.md:156-182]()

---

## Music Generation

The Music Generation system leverages the `music-2.5+` model. It is capable of generating tracks up to 300 seconds (5 minutes) in length.

### Core Script: `minimax_music.py`
The `generate_music()` function [skills/frontend-dev/scripts/minimax_music.py:29-40]() handles the request. Unlike TTS, music generation often involves a `lyrics_optimizer` [skills/frontend-dev/scripts/minimax_music.py:61-62]() which can automatically expand or refine prompts into song structures.

### Music Prompt & Lyrics Format
- **Style Prompt**: Detailed descriptions including genre, mood, and instruments [skills/frontend-dev/scripts/minimax_music.py:111-112]().
- **Lyrics Structure**: Lyrics use section markers like `[verse]`, `[chorus]`, and `[bridge]` [skills/frontend-dev/scripts/minimax_music.py:8]().
- **Instrumental Mode**: Enabled via the `--instrumental` flag or by passing the specific unicode string `\u65e0\u6b4c\u8bcd` (No Lyrics) [skills/minimax-multimodal-toolkit/SKILL.md:204]().

**Music Generation Sequence**
```mermaid
sequenceDiagram
    participant CLI as minimax_music.py
    participant API as MiniMax API (/music_generation)
    
    CLI->>API: POST payload (model, prompt, lyrics, audio_setting)
    Note over API: Processing (Synchronous wait up to 600s)
    API-->>CLI: JSON Response (status_code, data.audio)
    alt output_format == "hex"
        CLI->>CLI: bytes.fromhex(data.audio)
    else output_format == "url"
        CLI->>API: GET audio_url
    end
    CLI->>CLI: Write to disk (--output)
```
Sources: [skills/frontend-dev/scripts/minimax_music.py:45-105](), [skills/frontend-dev/scripts/minimax_music.py:140-150]()

---

## CLI Reference (mmx-cli)

The `mmx` tool provides a standardized interface for audio tasks in the `minimax-multimodal-toolkit`.

### Speech Synthesis Flags
| Flag | Type | Description |
| :--- | :--- | :--- |
| `--text` | string | Text to synthesize [skills/minimax-multimodal-toolkit/SKILL.md:166]() |
| `--voice` | string | Voice ID (default: `English_expressive_narrator`) [skills/minimax-multimodal-toolkit/SKILL.md:169]() |
| `--subtitles` | boolean | Include subtitle timing data [skills/minimax-multimodal-toolkit/SKILL.md:178]() |
| `--stream` | boolean | Stream raw audio to stdout [skills/minimax-multimodal-toolkit/SKILL.md:182]() |

### Music Generation Flags
| Flag | Type | Description |
| :--- | :--- | :--- |
| `--prompt` | string | Music style description [skills/minimax-multimodal-toolkit/SKILL.md:203]() |
| `--lyrics` | string | Lyrics with structure tags [skills/minimax-multimodal-toolkit/SKILL.md:204]() |
| `--vocals` | string | Vocal style (e.g., "warm male baritone") [skills/minimax-multimodal-toolkit/SKILL.md:206]() |
| `--bpm` | number | Exact tempo in beats per minute [skills/minimax-multimodal-toolkit/SKILL.md:211]() |

Sources: [skills/minimax-multimodal-toolkit/SKILL.md:156-211]()

---

# Page: Music Generation Skills (minimax-music-gen, buddy-sings, minimax-music-playlist)

# Music Generation Skills (minimax-music-gen, buddy-sings, minimax-music-playlist)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/buddy-sings/SKILL.md](skills/buddy-sings/SKILL.md)
- [skills/minimax-music-gen/SKILL.md](skills/minimax-music-gen/SKILL.md)
- [skills/minimax-music-gen/references/prompt_guide.md](skills/minimax-music-gen/references/prompt_guide.md)
- [skills/minimax-music-playlist/SKILL.md](skills/minimax-music-playlist/SKILL.md)
- [skills/minimax-music-playlist/data/artist_genre_map.json](skills/minimax-music-playlist/data/artist_genre_map.json)

</details>



This section covers the three specialized music skills within the MiniMax Skills library. These skills provide a comprehensive suite for high-fidelity music generation, personalized pet personas, and automated playlist curation using the MiniMax Music and Image APIs.

## Skill Overview

The music ecosystem consists of three distinct entry points, all leveraging the `mmx` CLI for core generation tasks.

| Skill | Primary Purpose | Key Features |
| :--- | :--- | :--- |
| `minimax-music-gen` | General-purpose music creation | Vocal/Instrumental modes, Covers, Lyrics optimization. |
| `buddy-sings` | Claude Code pet persona | Cached vocal identities, context-aware lyrics from Git/Memory. |
| `minimax-music-playlist` | Personalized curation | Taste profiling (Apple/Spotify), automated cover art, playback. |

Sources: [skills/minimax-music-gen/SKILL.md:2-10](), [skills/buddy-sings/SKILL.md:2-10](), [skills/minimax-music-playlist/SKILL.md:2-10]()

---

## Technical Architecture: The `mmx` CLI Foundation

All music skills depend on the `mmx` command-line tool. This tool abstracts the MiniMax Music V2 and Music-Cover APIs.

### System Entity Mapping: CLI to API
The following diagram maps the `mmx` commands used within the skills to their respective backend models and logic flows.

**Music Generation Command Flow**
```mermaid
graph TD
    subgraph "Agent / User Space"
        "GenIntent"["minimax-music-gen"]
        "BuddyIntent"["buddy-sings"]
        "PlaylistIntent"["minimax-music-playlist"]
    end

    subgraph "mmx CLI Logic"
        "MMX_Music"["mmx music generate"]
        "MMX_Cover"["mmx music cover"]
        "MMX_Image"["mmx image generate"]
    end

    subgraph "MiniMax Models"
        "M26"["music-2.6-free"]
        "MCover"["music-cover-free"]
        "T2I"["image-01"]
    end

    "GenIntent" -- "executes" --> "MMX_Music"
    "GenIntent" -- "executes" --> "MMX_Cover"
    "BuddyIntent" -- "executes" --> "MMX_Music"
    "PlaylistIntent" -- "executes" --> "MMX_Music"
    "PlaylistIntent" -- "executes" --> "MMX_Image"
    
    "MMX_Music" -- "model" --> "M26"
    "MMX_Cover" -- "model" --> "MCover"
    "MMX_Image" -- "model" --> "T2I"
```
Sources: [skills/minimax-music-gen/SKILL.md:53-65](), [skills/minimax-music-playlist/SKILL.md:23-25](), [skills/buddy-sings/SKILL.md:21-33]()

---

## 1. MiniMax Music Generation (`minimax-music-gen`)

This skill provides a flexible interface for creating songs. It supports two operational modes: **Basic** (one-sentence description) and **Advanced** (manual lyrics/prompt control).

### Key Functions and Parameters
- **Lyrics Optimizer**: Enabled via `--lyrics-optimizer`, this flag allows the model to expand a simple theme into full lyrics [skills/minimax-music-gen/SKILL.md:55-56]().
- **Section Markers**: For manual lyrics, the skill recognizes structural tags like `[Verse]`, `[Chorus]`, and `[Bridge]` to guide melodic progression [skills/minimax-music-gen/SKILL.md:176-180]().
- **Prompt Engineering**: The skill follows a specific "vivid sentence" pattern for prompts rather than comma-separated tags [skills/minimax-music-gen/references/prompt_guide.md:7-10]().

### Prompt Structure Pattern
A high-quality prompt is constructed using the following template:
`A [mood] [BPM] [genre] song, featuring [vocal description], about [theme], [atmosphere], [instruments].`
Sources: [skills/minimax-music-gen/references/prompt_guide.md:14-22](), [skills/minimax-music-gen/SKILL.md:147-152]()

---

## 2. Buddy Sings (`buddy-sings`)

The `buddy-sings` skill integrates with the Claude Code `/buddy` system to give a pet a persistent vocal identity.

### Vocal Identity Caching
To ensure consistency, the skill generates a `prompt_fragment` based on the pet's `personality` and caches it.
- **Cache Location**: `~/.claude/skills/buddy-sings/voices/<name>.json` [skills/buddy-sings/SKILL.md:129-130]().
- **Logic**: If the `personality` in `~/.claude.json` changes, the cache is invalidated and a new voice is generated [skills/buddy-sings/SKILL.md:145-147]().

### Context-Aware Lyrics
The skill scans local environment data to write personalized lyrics:
1. **Conversation History**: Current session context [skills/buddy-sings/SKILL.md:186-189]().
2. **Memory Files**: `~/.claude/projects/*/memory/*.md` [skills/buddy-sings/SKILL.md:190-194]().
3. **Git History**: Recent commits via `git log --oneline --since="today"` [skills/buddy-sings/SKILL.md:197-200]().

Sources: [skills/buddy-sings/SKILL.md:99-115](), [skills/buddy-sings/SKILL.md:170-182]()

---

## 3. Music Playlist (`minimax-music-playlist`)

This skill automates the creation of a multi-song playlist based on the user's existing listening habits.

### Taste Profiling Data Flow
The skill aggregates data from local and external sources to build a `taste_profile.json`.

**Playlist Generation Data Pipeline**
```mermaid
graph LR
    subgraph "Data Sources"
        "AppleMusic"["Apple Music: osascript"]
        "Spotify"["Spotify: Streaming_History_Audio_*.json"]
        "Manual"["User Description"]
    end

    subgraph "Enrichment"
        "GenreMap"["artist_genre_map.json"]
        "MusicBrainz"["MusicBrainz API"]
    end

    subgraph "Output"
        "Profile"["taste_profile.json"]
        "Playlist"["mmx music generate x5"]
    end

    "AppleMusic" --> "Profile"
    "Spotify" --> "Profile"
    "Manual" --> "Profile"
    "Profile" -- "lookup" --> "GenreMap"
    "Profile" -- "fallback" --> "MusicBrainz"
    "Profile" -- "triggers" --> "Playlist"
```
Sources: [skills/minimax-music-playlist/SKILL.md:53-59](), [skills/minimax-music-playlist/SKILL.md:100-110](), [skills/minimax-music-playlist/SKILL.md:111-120]()

### Key Implementation Details
- **Artist Mapping**: A local database at `<SKILL_DIR>/data/artist_genre_map.json` contains metadata for ~20,000 artists to avoid API calls [skills/minimax-music-playlist/SKILL.md:113-114]().
- **Parallel Generation**: The skill generates songs and the album cover (via `mmx image`) in parallel to reduce latency [skills/minimax-music-playlist/SKILL.md:175-180]().
- **Playback**: Supports `mpv`, `ffplay`, or `afplay`. `mpv` is preferred for interactive controls [skills/minimax-music-playlist/SKILL.md:25-26]().

Sources: [skills/minimax-music-playlist/SKILL.md:42-45](), [skills/minimax-music-playlist/data/artist_genre_map.json:1-50]()

---

# Page: Contributing & Quality Control

# Contributing & Quality Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/pr-review/SKILL.md](.claude/skills/pr-review/SKILL.md)
- [.claude/skills/pr-review/references/quality-guidelines.md](.claude/skills/pr-review/references/quality-guidelines.md)
- [.claude/skills/pr-review/references/structure-rules.md](.claude/skills/pr-review/references/structure-rules.md)
- [.claude/skills/pr-review/scripts/validate_skills.py](.claude/skills/pr-review/scripts/validate_skills.py)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This section outlines the standards and procedures for contributing to the MiniMax Skills repository. To maintain a high-quality ecosystem of AI-ready tools, all submissions must undergo a two-tier validation process: automated structural checks and manual content review.

## Contribution Workflow

The repository follows a standard open-source contribution model. Contributors are expected to use **Conventional Commits** for pull request titles (e.g., `feat(<skill-name>): ...` or `fix(<skill-name>): ...`) and ensure each PR has a singular purpose: adding one skill, fixing one bug, or improving one existing feature [`CONTRIBUTING.md:7-28`]().

### Two-Tier Validation Pipeline

The review process is split into "Hard Rules" (enforced by scripts) and "Soft Guidelines" (enforced by maintainers).

| Phase | Type | Tool/Process | Focus |
| :--- | :--- | :--- | :--- |
| **Phase 1** | Automated | `validate_skills.py` | Directory structure, YAML integrity, Secret scanning |
| **Phase 2** | Manual | `pr-review` skill | Scope overlap, file size, trigger quality, README sync |

**Sources:** [`.claude/skills/pr-review/SKILL.md:18-49`](), [`CONTRIBUTING.md:132-146`]()

---

## Skill Structure Requirements

Every skill must follow a mandatory directory layout to be recognized by the validation scripts and AI agents. The core of every skill is the `SKILL.md` file, which contains the YAML frontmatter used for skill discovery.

### Mandatory Layout
- **`skills/<skill-name>/`**: Root directory in lowercase `kebab-case` [`CONTRIBUTING.md:51-51`]().
- **`SKILL.md`**: The entry point containing the skill manifest [`CONTRIBUTING.md:43-43`]().
- **`scripts/`**: Optional helper scripts. If this exists, a `requirements.txt` is mandatory [`CONTRIBUTING.md:46-49`]().

For a detailed breakdown of mandatory fields, kebab-case naming, and file size limits, see **[Skill Structure Requirements](#6.1)**.

**Sources:** [`CONTRIBUTING.md:39-51`](), [`.claude/skills/pr-review/references/structure-rules.md:5-21`]()

---

## Automated Validation

The repository includes a Python-based validation tool, `validate_skills.py`, which requires no external dependencies [`.claude/skills/pr-review/scripts/validate_skills.py:4-4`](). This script is the primary gatekeeper for PR acceptance.

### Key Validation Functions
- **Secret Scanning**: The `scan_secrets()` function checks for high-confidence patterns like OpenAI keys (`sk-`), AWS keys (`AKIA`), and Bearer tokens [`.claude/skills/pr-review/scripts/validate_skills.py:76-80`]().
- **Integrity Checks**: The `validate_skill()` function ensures the `name` field in the YAML frontmatter matches the directory name and that a non-empty `description` is provided [`.claude/skills/pr-review/scripts/validate_skills.py:134-143`]().

For details on CLI usage, exit codes, and regex patterns, see **[Automated Validation (validate_skills.py)](#6.2)**.

**Sources:** [`.claude/skills/pr-review/scripts/validate_skills.py:1-161`](), [`.claude/skills/pr-review/references/structure-rules.md:40-49`]()

---

## Quality Guidelines (Soft Review)

Beyond automated checks, maintainers review submissions against qualitative standards to ensure skills are useful and context-efficient.

### Core Guidelines
1.  **Scope & Overlap**: New skills should not duplicate existing functionality. If a skill's capability is a subset of an existing one, it should be merged into the existing skill [`CONTRIBUTING.md:101-106`]().
2.  **Trigger Quality**: The `description` must include clear trigger conditions so agents know exactly when to activate the skill [`.claude/skills/pr-review/references/quality-guidelines.md:13-22`]().
3.  **Context Window Efficiency**: Individual `.md` files should be concise (ideally < 500 lines). Large datasets should be linked externally rather than inlined [`.claude/skills/pr-review/references/quality-guidelines.md:24-32`]().
4.  **Credential Safety**: Beyond automated scanning, reviewers check for hardcoded API keys assigned to variables or passed as plain strings in code [`.claude/skills/pr-review/references/quality-guidelines.md:33-40`]().

### Quality Control Workflow
The following diagram illustrates how the `pr-review` skill orchestrates the validation of a new submission.

**PR Review Workflow Logic**
```mermaid
graph TD
    "Start_PR_Review" --> "Run_validate_skills.py"
    "Run_validate_skills.py" -- "ERROR_Detected" --> "Block_Merge"
    "Run_validate_skills.py" -- "Exit_Code_0" --> "Manual_Content_Review"
    
    subgraph "Phase 2: Soft Guidelines"
        "Manual_Content_Review" --> "Check_Scope_Overlap"
        "Check_Scope_Overlap" --> "Check_File_Sizes"
        "Check_File_Sizes" --> "Check_Trigger_Descriptions"
        "Check_Trigger_Descriptions" --> "Verify_README_Sync"
    end
    
    "Verify_README_Sync" --> "Approve_PR"
    "Block_Merge" --> "Request_Changes"
```
**Sources:** [`.claude/skills/pr-review/SKILL.md:16-51`](), [`.claude/skills/pr-review/references/quality-guidelines.md:1-60`]()

---

## Technical Validation Mapping

This diagram bridges the natural language requirements to the specific code entities in the validation suite.

**Validation Logic to Code Mapping**
```mermaid
graph LR
    subgraph "Requirement_Space"
        "No_Secrets"
        "Matching_Names"
        "YAML_Integrity"
        "Structure_Check"
    end

    subgraph "Code_Entity_Space"
        "scan_secrets"["scan_secrets()"]
        "validate_skill"["validate_skill()"]
        "extract_frontmatter"["extract_frontmatter()"]
        "find_skill_dirs"["find_skill_dirs()"]
    end

    "No_Secrets" --> "scan_secrets"
    "Matching_Names" --> "validate_skill"
    "YAML_Integrity" --> "extract_frontmatter"
    "Structure_Check" --> "find_skill_dirs"

    "scan_secrets" -.-> "SECRET_PATTERNS"
    "validate_skill" -.-> "parse_frontmatter_fields"
```
**Sources:** [`.claude/skills/pr-review/scripts/validate_skills.py:22-161`]()

---

# Page: Skill Structure Requirements

# Skill Structure Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/pr-review/SKILL.md](.claude/skills/pr-review/SKILL.md)
- [.claude/skills/pr-review/references/quality-guidelines.md](.claude/skills/pr-review/references/quality-guidelines.md)
- [.claude/skills/pr-review/references/structure-rules.md](.claude/skills/pr-review/references/structure-rules.md)
- [.claude/skills/pr-review/scripts/validate_skills.py](.claude/skills/pr-review/scripts/validate_skills.py)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page documents the mandatory directory layout, file specifications, and naming conventions for contributing to the MiniMax Skills repository. Adherence to these standards ensures that skills are correctly discovered by AI agents and pass automated validation checks.

## Mandatory Directory Layout

Each skill must reside in its own directory under the `skills/` path. The directory name serves as the unique identifier for the skill and must follow strict naming conventions [CONTRIBUTING.md:42-52]().

### File System Structure

| File/Directory | Requirement | Description |
| :--- | :--- | :--- |
| `SKILL.md` | **Required** | The entry point containing YAML frontmatter and the skill's primary instructions [CONTRIBUTING.md:43](). |
| `references/` | Optional | Directory for detailed documentation, specifications, or deep-dive guides [CONTRIBUTING.md:44](). |
| `scripts/` | Optional | Directory for helper scripts (Python, JS, etc.) that the agent can execute [CONTRIBUTING.md:46](). |
| `requirements.txt` | **Conditional** | Mandatory if a `scripts/` directory exists to define dependencies [CONTRIBUTING.md:48](). |

### Naming Conventions
- **Case**: All directory and file names must be lowercase `kebab-case` [CONTRIBUTING.md:51]().
- **Character Set**: Use ASCII characters only [CONTRIBUTING.md:127]().
- **Matching**: The `name` field in the `SKILL.md` frontmatter must exactly match the directory name [.claude/skills/pr-review/references/structure-rules.md:30]().

**Sources:** [CONTRIBUTING.md:41-52](), [.claude/skills/pr-review/references/structure-rules.md:7-17]().

---

## SKILL.md Specification

The `SKILL.md` file is the manifest that AI agents (like Claude Code or OpenCode) use to understand when and how to activate a skill.

### YAML Frontmatter
The file must begin with a valid YAML frontmatter block delimited by `---` markers [.claude/skills/pr-review/references/structure-rules.md:24]().

| Field | Type | Requirement | Description |
| :--- | :--- | :--- | :--- |
| `name` | String | **Required** | The skill identifier; must match the folder name [.claude/skills/pr-review/references/structure-rules.md:30](). |
| `description` | String | **Required** | A clear explanation of what the skill does and its **trigger conditions** [CONTRIBUTING.md:59-62](). |
| `license` | String | Recommended | The license type (defaults to `MIT`) [CONTRIBUTING.md:63](). |
| `metadata` | Map | Recommended | Includes `version`, `category`, and `sources` [CONTRIBUTING.md:64-69](). |

### Trigger Conditions
The `description` field is critical for agent discovery. It must include specific keywords or scenarios that should trigger the skill (e.g., "Use when the user asks to create, edit, or format Excel files") [.claude/skills/pr-review/references/quality-guidelines.md:15-22]().

**Sources:** [CONTRIBUTING.md:54-77](), [.claude/skills/pr-review/references/structure-rules.md:22-39]().

---

## Technical Constraints and Security

### File Size Limits
To prevent exhausting the agent's context window, documentation must be concise:
- **Line Limit**: Individual `.md` files should not exceed ~500 lines [.claude/skills/pr-review/references/quality-guidelines.md:29]().
- **Splitting**: Large reference documents must be split into logical parts (e.g., `part1.md`, `part2.md`) [CONTRIBUTING.md:112]().
- **Data Blobs**: Embedding large base64 images or massive API response dumps in Markdown is prohibited [CONTRIBUTING.md:113]().

### Secret Prohibition
Hardcoded secrets are strictly forbidden. The `validate_skills.py` script performs high-confidence scanning for the following patterns [.claude/skills/pr-review/scripts/validate_skills.py:76-80]():
- **OpenAI Keys**: `sk-` followed by 20+ alphanumeric characters.
- **AWS Keys**: `AKIA` followed by 16 uppercase alphanumeric characters.
- **Bearer Tokens**: `Bearer` followed by 50+ characters.

**Implementation Note**: Skills must read credentials from environment variables using `os.getenv()` and provide clear error messages if they are missing [CONTRIBUTING.md:85-89]().

**Sources:** [CONTRIBUTING.md:79-91](), [CONTRIBUTING.md:107-115](), [.claude/skills/pr-review/scripts/validate_skills.py:76-82]().

---

## Validation Architecture

The repository employs a two-tier validation process: automated hard checks and manual soft guidelines.

### Automated Validation Logic
The `validate_skills.py` script implements the following logic to ensure structural integrity:

**Logic Flow: Skill Directory Validation**
```mermaid
graph TD
    A["find_skill_dirs()"] --> B["Iterate Directories"]
    B --> C{"SKILL.md exists?"}
    C -- "No" --> D["Error: SKILL.md not found"]
    C -- "Yes" --> E["extract_frontmatter()"]
    E --> F{"Valid markers?"}
    F -- "No" --> G["Error: Missing --- markers"]
    F -- "Yes" --> H["parse_frontmatter_fields()"]
    H --> I{"name == dir_name?"}
    I -- "No" --> J["Error: Mismatch"]
    I -- "Yes" --> K["scan_secrets()"]
    K --> L["Check SCAN_EXTENSIONS"]
    L --> M{"Secret Found?"}
    M -- "Yes" --> N["Error: Potential Secret"]
    M -- "No" --> O["PASS"]
```
**Sources:** [.claude/skills/pr-review/scripts/validate_skills.py:103-161]()

### Skill Discovery and Implementation Bridge
The following diagram illustrates how the natural language triggers defined in the skill structure bridge into the code entities used by the agents.

**Bridge: Natural Language Space to Code Entity Space**
```mermaid
graph LR
    subgraph "Natural Language Space (SKILL.md)"
        T1["Trigger: 'create PDF'"]
        T2["Trigger: 'edit Excel'"]
        D1["'description' field"]
    end

    subgraph "Code Entity Space (System Logic)"
        S1["find_skill_dirs()"]
        S2["extract_frontmatter()"]
        S3["parse_frontmatter_fields()"]
        S4["scan_secrets()"]
    end

    D1 -- "Parsed by" --> S2
    S2 -- "Populates" --> S3
    S1 -- "Discovers Path" --> D1
    S3 -- "Validates triggers against" --> T1
    S3 -- "Validates triggers against" --> T2
```
**Sources:** [.claude/skills/pr-review/scripts/validate_skills.py:22-40](), [.claude/skills/pr-review/scripts/validate_skills.py:103-110]()

### Summary of Severity Levels
| Level | Consequence | Examples |
| :--- | :--- | :--- |
| **ERROR** | PR Blocked | Missing `name`, directory mismatch, hardcoded secrets [.claude/skills/pr-review/references/structure-rules.md:52](). |
| **WARN** | Flagged in Review | Missing `license`, missing `metadata`, large file sizes [.claude/skills/pr-review/references/structure-rules.md:53](). |

**Sources:** [.claude/skills/pr-review/references/structure-rules.md:26-53]().

---

# Page: Automated Validation (validate_skills.py)

# Automated Validation (validate_skills.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/pr-review/SKILL.md](.claude/skills/pr-review/SKILL.md)
- [.claude/skills/pr-review/references/quality-guidelines.md](.claude/skills/pr-review/references/quality-guidelines.md)
- [.claude/skills/pr-review/references/structure-rules.md](.claude/skills/pr-review/references/structure-rules.md)
- [.claude/skills/pr-review/scripts/validate_skills.py](.claude/skills/pr-review/scripts/validate_skills.py)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



The `validate_skills.py` script is the primary automated quality gate for the MiniMax Skills repository. It enforces structural requirements, YAML integrity, and security policies to ensure that all skills are parseable by AI agents and free of sensitive information [SKILL.md:18-24](). It is designed with zero external dependencies, utilizing only the Python standard library for maximum portability across different environments [.claude/skills/pr-review/scripts/validate_skills.py:4-5]().

## System Architecture and Data Flow

The validation process follows a hierarchical discovery and inspection pattern. The script identifies skill directories, parses their entry-point manifests, and performs recursive file scanning for security violations.

### Validation Logic Flow

The following diagram illustrates the transition from the high-level "Natural Language Space" (user requirements and PR guidelines) to the "Code Entity Space" (functions and logic in `validate_skills.py`).

**Validation Pipeline: Concept to Code**
```mermaid
graph TD
    subgraph "Natural Language Space (Requirements)"
        REQ1["'Skills must have SKILL.md'"]
        REQ2["'YAML must be valid'"]
        REQ3["'No hardcoded keys'"]
        REQ4["'Name must match directory'"]
    end

    subgraph "Code Entity Space (validate_skills.py)"
        MAIN["main()"]
        FIND["find_skill_dirs()"]
        VAL["validate_skill()"]
        EXTRACT["extract_frontmatter()"]
        PARSE["parse_frontmatter_fields()"]
        SCAN["scan_secrets()"]
        
        MAIN --> FIND
        FIND --> VAL
        VAL --> EXTRACT
        EXTRACT --> PARSE
        VAL --> SCAN
    end

    REQ1 -.-> FIND
    REQ2 -.-> EXTRACT
    REQ2 -.-> PARSE
    REQ3 -.-> SCAN
    REQ4 -.-> VAL
```
Sources: [.claude/skills/pr-review/scripts/validate_skills.py:22-161](), [.claude/skills/pr-review/references/structure-rules.md:1-50]()

## Key Functions and Implementation

### Skill Discovery
The `find_skill_dirs(base_path)` function performs an `os.walk` starting from the provided base path. It identifies a directory as a "skill" if it contains a `SKILL.md` file [.claude/skills/pr-review/scripts/validate_skills.py:103-110](). It explicitly ignores hidden directories (starting with `.`) during the walk [.claude/skills/pr-review/scripts/validate_skills.py:107-107]().

### YAML Parsing
Because the script avoids external dependencies like `PyYAML`, it implements a custom "minimal" parser:
*   **`extract_frontmatter(text)`**: Locates the string between the first two `---` markers at the start of the file [.claude/skills/pr-review/scripts/validate_skills.py:22-30]().
*   **`parse_frontmatter_fields(fm_text)`**: Uses regex to extract top-level scalar fields. It supports YAML block scalars (`|` or `>`) by detecting indentation shifts after a key definition [.claude/skills/pr-review/scripts/validate_skills.py:33-70]().

### Security: `scan_secrets()`
The script performs a high-confidence regex scan across all files within a skill directory that match the `SCAN_EXTENSIONS` list [.claude/skills/pr-review/scripts/validate_skills.py:82-82]().

| Pattern Name | Regex Pattern | Description |
| :--- | :--- | :--- |
| OpenAI-style | `sk-[a-zA-Z0-9]{20,}` | Matches keys starting with `sk-` followed by 20+ alphanumeric chars [.claude/skills/pr-review/scripts/validate_skills.py:77-77]() |
| AWS Access Key | `AKIA[0-9A-Z]{16}` | Matches 16-character uppercase alphanumeric strings starting with `AKIA` [.claude/skills/pr-review/scripts/validate_skills.py:78-78]() |
| Bearer Token | `Bearer\s+[a-zA-Z0-9_\-\.]{50,}` | Matches standard JWT-length tokens following a Bearer prefix [.claude/skills/pr-review/scripts/validate_skills.py:79-79]() |

**File Scanning Logic**
```mermaid
graph TD
    subgraph "Secret Detection Engine"
        FPATH["File Path"] --> EXT["Check Extension"]
        EXT -- "In SCAN_EXTENSIONS?" --> READ["Read Content (UTF-8)"]
        READ --> LOOP["Line-by-Line Loop"]
        LOOP --> REGEX["Apply SECRET_PATTERNS"]
        REGEX -- "Match Found" --> FINDING["Add to Findings"]
    end

    subgraph "SCAN_EXTENSIONS"
        direction LR
        E1[".md"]
        E2[".py"]
        E3[".js"]
        E4[".json"]
        E5["..."]
    end
```
Sources: [.claude/skills/pr-review/scripts/validate_skills.py:76-97](), [.claude/skills/pr-review/references/structure-rules.md:40-49]()

## Validation Rules and Exit Codes

The `validate_skill(skill_dir)` function aggregates results into two categories: **Errors** (Blockers) and **Warnings** (Non-blockers) [.claude/skills/pr-review/scripts/validate_skills.py:113-161]().

### Severity Levels

| Severity | Condition | Result |
| :--- | :--- | :--- |
| **ERROR** | Missing `SKILL.md` [.claude/skills/pr-review/scripts/validate_skills.py:121-121]() | Fails validation (Exit Code 1) |
| **ERROR** | Invalid YAML/Missing `---` markers [.claude/skills/pr-review/scripts/validate_skills.py:129-129]() | Fails validation (Exit Code 1) |
| **ERROR** | `name` field missing or $\neq$ directory name [.claude/skills/pr-review/scripts/validate_skills.py:135-138]() | Fails validation (Exit Code 1) |
| **ERROR** | `description` field missing [.claude/skills/pr-review/scripts/validate_skills.py:141-142]() | Fails validation (Exit Code 1) |
| **ERROR** | Hardcoded secret detected [.claude/skills/pr-review/scripts/validate_skills.py:159-159]() | Fails validation (Exit Code 1) |
| **WARN** | Missing `license` field [.claude/skills/pr-review/scripts/validate_skills.py:145-145]() | Passes validation (Exit Code 0) |
| **WARN** | Missing `metadata` field [.claude/skills/pr-review/scripts/validate_skills.py:148-148]() | Passes validation (Exit Code 0) |

Sources: [.claude/skills/pr-review/scripts/validate_skills.py:113-161](), [.claude/skills/pr-review/references/structure-rules.md:50-54]()

## CLI Usage

The script is intended for use in local development and CI/CD pipelines.

### Execution
Users can run the script against the default `skills/` directory or specify a custom path using the `--path` flag [.claude/skills/pr-review/scripts/validate_skills.py:165-167]().

```bash
# Scan default skills directory
python .claude/skills/pr-review/scripts/validate_skills.py

# Scan a specific directory
python .claude/skills/pr-review/scripts/validate_skills.py --path ./my-new-skill
```

### Exit Codes
*   **0**: All checks passed, or only warnings were found [.claude/skills/pr-review/scripts/validate_skills.py:5-5]().
*   **1**: At least one `ERROR` was detected [.claude/skills/pr-review/scripts/validate_skills.py:6-6]().

Sources: [.claude/skills/pr-review/scripts/validate_skills.py:1-17](), [SKILL.md:22-24]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/pr-review/SKILL.md](.claude/skills/pr-review/SKILL.md)
- [.claude/skills/pr-review/references/quality-guidelines.md](.claude/skills/pr-review/references/quality-guidelines.md)
- [.claude/skills/pr-review/references/structure-rules.md](.claude/skills/pr-review/references/structure-rules.md)
- [.claude/skills/pr-review/scripts/validate_skills.py](.claude/skills/pr-review/scripts/validate_skills.py)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [skills/buddy-sings/SKILL.md](skills/buddy-sings/SKILL.md)
- [skills/flutter-dev/SKILL.md](skills/flutter-dev/SKILL.md)
- [skills/flutter-dev/references/animations.md](skills/flutter-dev/references/animations.md)
- [skills/minimax-multimodal-toolkit/SKILL.md](skills/minimax-multimodal-toolkit/SKILL.md)
- [skills/minimax-music-gen/SKILL.md](skills/minimax-music-gen/SKILL.md)
- [skills/minimax-music-playlist/SKILL.md](skills/minimax-music-playlist/SKILL.md)
- [skills/minimax-music-playlist/data/artist_genre_map.json](skills/minimax-music-playlist/data/artist_genre_map.json)
- [skills/react-native-dev/SKILL.md](skills/react-native-dev/SKILL.md)
- [skills/react-native-dev/references/animations.md](skills/react-native-dev/references/animations.md)
- [skills/vision-analysis/SKILL.md](skills/vision-analysis/SKILL.md)

</details>



This page provides a comprehensive reference for technical terms, architectural patterns, and domain-specific jargon used within the `minimax-skills` repository. It serves as a bridge between high-level functional requirements and the underlying implementation details found in the codebase.

## 1. Core Architecture Terms

### Skill
A "Skill" is a self-contained directory within the `skills/` folder that provides a specific capability to an AI agent. Each skill is defined by a mandatory `SKILL.md` file which acts as a discovery gate and instruction set for the agent [README.md:9-29]().

### SKILL.md
The manifest and primary prompt file for a skill. It contains YAML frontmatter (`name`, `description`, `triggers`) and Markdown instructions that guide the AI agent on how to execute tasks, which scripts to call, and which reference files to consult [CONTRIBUTING.md:54-72]().

### Discovery Gate
A mechanism used by agents like **OpenCode** and **Codex** to identify available capabilities. The presence of a `SKILL.md` file within a symlinked directory informs the agent that the directory constitutes a valid skill [README.md:49-69]().

### Symlink Deployment
The primary installation method for `minimax-skills`. Instead of copying files, users clone the repository and create symbolic links (or junctions on Windows) from the agent's internal skill directory to the repository's `skills/` subdirectories [README.md:33-69](). This allows for "instant updates" via `git pull`.

**Diagram: Skill Discovery and Linking**
```mermaid
graph TD
    subgraph "Local_Filesystem_Git_Repo" ["Local Filesystem (Git Repo)"]
        R["minimax-skills/"]
        S["skills/"]
        S1["frontend-dev/"]
        S2["flutter-dev/"]
        M["SKILL.md"]
    end

    subgraph "Agent_Workspace" ["Agent Workspace"]
        C1["~/.cursor/minimax-skills/"]
        C2["~/.agents/skills/"]
        O1["~/.config/opencode/skills/"]
    end

    R --> S
    S --> S1
    S --> S2
    S2 --> M

    S1 -. "Symlink/Junction" .-> C1
    S2 -. "Symlink/Junction" .-> C2
    S2 -. "Symlink/Junction" .-> O1

    style M stroke-width:4px
```
Sources: [README.md:31-69](), [CONTRIBUTING.md:39-52]()

---

## 2. Media & API Integration Terms

### mmx CLI
The unified command-line interface used across multiple skills (`minimax-music-gen`, `buddy-sings`, `minimax-multimodal-toolkit`) to interact with MiniMax APIs for text, image, video, speech, and music generation [skills/minimax-multimodal-toolkit/SKILL.md:1-10]().

### Vocal Identity Caching
A pattern used in `buddy-sings` where a pet's personality is interpreted into a specific vocal description and saved to `~/.claude/skills/buddy-sings/voices/<name>.json`. This ensures the AI character maintains a consistent voice across different songs [skills/buddy-sings/SKILL.md:125-146]().

### Lyrics Optimizer
An `mmx` flag (`--lyrics-optimizer`) that instructs the MiniMax Music API to automatically generate song lyrics based on a provided style or mood description [skills/minimax-music-gen/SKILL.md:55-56]().

### Vision Analysis Modes
Specific operational intents for the `MiniMax_understand_image` tool:
*   **describe**: General image understanding [skills/vision-analysis/SKILL.md:105-109]().
*   **ocr**: Verbatim text extraction [skills/vision-analysis/SKILL.md:111-115]().
*   **ui-review**: UX/UI design critique [skills/vision-analysis/SKILL.md:117-122]().
*   **chart-data**: Data point extraction from graphs [skills/vision-analysis/SKILL.md:124-129]().
*   **object-detect**: Locating distinct elements [skills/vision-analysis/SKILL.md:130-134]().

---

## 3. Mobile & Frontend Development Concepts

### Worklets (Reanimated 3)
JavaScript functions that are picked up by the `react-native-reanimated` Babel plugin and run on the UI thread. They are used for high-performance animations and cannot use `async/await` [skills/react-native-dev/references/animations.md:5-10]().

### Shared Values
Primitive values (created via `useSharedValue`) that drive animations in React Native. They exist on the UI thread and allow for smooth transitions without bridge-crossing overhead [skills/react-native-dev/references/animations.md:71-90]().

### RepaintBoundary
A Flutter widget used to isolate a part of the widget tree to prevent unnecessary repainting of complex UI elements, improving performance [README.md:17]().

---

## 4. Code Entity Mapping

This section maps Natural Language concepts used by the user to specific Code Entities (scripts, tools, or files) within the repository.

**Diagram: Natural Language to Code Entity Space**
```mermaid
graph LR
    subgraph "Natural_Language_Space" ["Natural Language Space"]
        N1["'Make my pet sing'"]
        N2["'Analyze this screenshot'"]
        N3["'Generate a playlist'"]
        N4["'Animate this button'"]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space (Scripts & Tools)"]
        E1["buddy-sings/SKILL.md"]
        E2["MiniMax_understand_image"]
        E3["mmx_music_generate"]
        E4["artist_genre_map.json"]
        E5["useAnimatedStyle"]
    end

    N1 --> E1
    E1 --> E3
    N2 --> E2
    N3 --> E4
    E4 --> E3
    N4 --> E5
```
Sources: [skills/buddy-sings/SKILL.md:41-45](), [skills/vision-analysis/SKILL.md:24-27](), [skills/minimax-music-playlist/SKILL.md:111-114](), [skills/react-native-dev/references/animations.md:71-82]()

### Key Script & Tool Reference

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **Validation Script** | `validate_skills.py` | Automated checker for SKILL.md integrity and secret scanning [.claude/skills/pr-review/SKILL.md:20-31](). |
| **Vision Tool** | `MiniMax_understand_image` | MCP tool for multimodal image analysis [skills/vision-analysis/SKILL.md:24-27](). |
| **Music CLI** | `mmx music` | Subcommand for generating vocal, instrumental, or cover tracks [skills/minimax-music-gen/SKILL.md:53-64](). |
| **Artist Mapper** | `artist_genre_map.json` | Local database of 20,000+ artists used to build music taste profiles [skills/minimax-music-playlist/SKILL.md:111-114](). |
| **Speech Engine** | `speech-2.8-hd` | The default high-definition TTS model used by the toolkit [skills/minimax-multimodal-toolkit/SKILL.md:156-158](). |

---

## 5. Technical Jargon & Abbreviations

*   **MCP (Model Context Protocol)**: The standard used to connect AI agents to external tools like the MiniMax vision analyzer [skills/vision-analysis/SKILL.md:33-55]().
*   **SDF (Signed Distance Function)**: Mathematical representation of shapes used in `shader-dev` for ray marching [README.md:19]().
*   **AIDA Framework**: Attention, Interest, Desire, Action; used for persuasive copywriting in `frontend-dev` [README.md:13]().
*   **WCAG**: Web Content Accessibility Guidelines, used as a standard in `android-native-dev` [README.md:15]().
*   **Conventional Commits**: A specification for adding human and machine readable meaning to commit messages (e.g., `feat:`, `fix:`) [CONTRIBUTING.md:7-18]().

**Diagram: PR Validation Workflow**
```mermaid
sequenceDiagram
    participant Contributor
    participant Agent
    participant V as "validate_skills.py"
    participant R as "SKILL.md"

    Contributor->>Agent: "Submit new skill"
    Agent->>V: python3 validate_skills.py
    V->>R: Check YAML frontmatter
    Note over V: Scan for secrets (sk-, AKIA)
    V-->>Agent: Exit Code 0 (Success)
    Agent->>Contributor: "Validation passed. Reviewing content..."
```
Sources: [.claude/skills/pr-review/SKILL.md:18-35](), [CONTRIBUTING.md:132-140]()