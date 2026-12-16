<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/skills · page 1 MiniMax Skills — Overview · fetched 2026-12-14 -->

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

