<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/skills · page 7 Glossary · fetched 2026-12-14 -->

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