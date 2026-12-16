<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-claudecode · page 9 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- .zcode-plugin/plugin.json
- CHANGELOG.md
- README.md
- README_EN.md
- marketplace.json
- reasonix-plugin.json
- scripts/check-story-setup-deployment.sh
- skills/story-deslop/SKILL.md
- skills/story-deslop/references/anti-ai-writing.md
- skills/story-deslop/references/banned-words.md
- skills/story-long-analyze/SKILL.md
- skills/story-long-analyze/references/material-decomposition.md
- skills/story-long-analyze/references/output-templates.md
- skills/story-long-write/SKILL.md
- skills/story-long-write/references/anti-ai-writing.md
- skills/story-long-write/references/banned-words.md
- skills/story-review/SKILL.md
- skills/story-review/references/anti-ai-writing.md
- skills/story-review/references/banned-words.md
- skills/story-setup/SKILL.md
- skills/story-setup/UPGRADING.md
- skills/story-setup/references/agent-references/anti-ai-writing.md
- skills/story-setup/references/agent-references/banned-words.md
- skills/story-setup/references/codex/agents/chapter-extractor.toml
- skills/story-setup/references/codex/agents/narrative-writer.toml
- skills/story-setup/references/opencode/agents/chapter-extractor.md
- skills/story-setup/references/opencode/agents/narrative-writer.md
- skills/story-setup/references/templates/agents/chapter-extractor.md
- skills/story-setup/references/templates/agents/narrative-writer.md
- skills/story-setup/references/templates/hooks/session-start.sh
- skills/story-short-analyze/references/anti-ai-writing.md
- skills/story-short-analyze/references/banned-words.md
- skills/story-short-write/SKILL.md
- skills/story-short-write/references/banned-words.md
- skills/story/VERSION

</details>



This glossary defines technical terms, domain-specific concepts for Chinese web novels, and codebase-specific jargon used within the `oh-story-claudecode` system. It serves as a bridge between creative writing terminology and the underlying implementation logic.

## 1. System & Architecture Terms

Concepts related to the skill pack's infrastructure and cross-platform adaptation.

| Term | Definition | Code Pointers |
|:---|:---|:---|
| **Skill Pack** | The collection of 13 specialized capabilities for web novel creation, adaptable across multiple LLM CLI environments. | [README.md:3-7](), [.claude-plugin/marketplace.json:10-141]() |
| **Sentinel File** | The `.story-deployed` file in the project root that tracks the deployment state, versioning, and target CLI. | [skills/story-setup/SKILL.md:21-25](), [scripts/check-story-setup-deployment.sh:66-73]() |
| **Target CLI** | The specific AI environment (Claude Code, OpenCode, Codex, ZCode, OpenClaw, Reasonix) the system is currently adapted to. | [skills/story-setup/SKILL.md:25-65]() |
| **Solo/Direct Fallback** | A degraded execution mode used when specialized agents (e.g., `narrative-writer`) are missing or unsupported by the platform. | [skills/story-long-write/SKILL.md:13-15](), [skills/story-review/SKILL.md:44-49]() |
| **Agents Version** | A hard version gate (currently `25`) ensuring the project's deployed hooks and agents match the installed skill pack. | [README.md:19-23](), [skills/story-setup/SKILL.md:21-24]() |
| **CLI Bridge** | The `story_hook_cli.js` script that allows Bash-based hooks to execute shared Node.js logic for字数 (word count) and path validation. | [scripts/check-story-setup-deployment.sh:137-155]() |

**Sources:** [README.md](), [skills/story-setup/SKILL.md](), [scripts/check-story-setup-deployment.sh]()

---

## 2. Chinese Web Novel Domain Concepts

Specific terminology used in the Chinese web novel industry (网文) as implemented in the writing and analysis pipelines.

### 2.1 Narrative Structure
*   **Golden Three Chapters (黄金三章):** The critical first three chapters of a long-form novel that determine reader retention and platform signing. [skills/story-long-analyze/SKILL.md:118]()
*   **Hook (钩子):** A narrative device at the end of a chapter or scene designed to create suspense and ensure the reader continues to the next section. [skills/story-long-write/SKILL.md:129](), [skills/story-short-write/SKILL.md:24]()
*   **Beat/Plot Point (情节点):** The smallest unit of narrative action. The system enforces a minimum density of 10 beats per chapter. [skills/story-long-analyze/SKILL.md:119]()
*   **Payoff/Cool Point (爽点):** A moment of emotional release or character success, often following a period of suppressed tension (打脸/逆袭). [skills/story-long-write/SKILL.md:23](), [skills/story-short-write/SKILL.md:60]()
*   **Reader Contract (读者契约):** The implicit agreement between author and reader regarding genre expectations and progression speed. [skills/story-long-write/SKILL.md:25]()

### 2.2 Writing Craft
*   **De-Slop (去AI味):** The process of removing formulaic AI writing patterns, "literary" clichés, and overly explanatory prose. [skills/story-deslop/SKILL.md:9-11]()
*   **Show Don't Tell (心理外化):** Converting internal character thoughts into observable actions, physical reactions, or environmental interactions. [skills/story-deslop/SKILL.md:159](), [skills/story-setup/references/templates/agents/narrative-writer.md:99]()
*   **Three-Dimension Integration (三维度揉进):** A technique where "Event" (发生), "Perception" (感知), and "Reaction" (反应) are woven into a single continuous paragraph. [skills/story-setup/references/templates/agents/narrative-writer.md:112-118]()
*   **Depth-Limited Omniscience (深度限知):** A narrative perspective that strictly locks to the current POV character's senses and immediate thoughts. [skills/story-setup/references/templates/agents/narrative-writer.md:108]()

**Sources:** [skills/story-long-write/SKILL.md](), [skills/story-short-write/SKILL.md](), [skills/story-deslop/SKILL.md](), [skills/story-setup/references/templates/agents/narrative-writer.md]()

---

## 3. Data Entities & State Management

The file-based state management system that serves as the "source of truth" for the agents.

### Diagram: Natural Language Space to Code Entity Space (State)
This diagram maps abstract writing concepts to specific file entities managed by the system.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["World Rules"]
        B["Character Backstory"]
        C["Plot History"]
        D["Writing Style"]
    end

    subgraph "Code Entity Space (Files)"
        E["设定/世界观/背景设定.md"]
        F["设定/角色/{Name}.md"]
        G["追踪/_tracking-state.json"]
        H["设定/文风.md"]
        I["追踪/上下文.md"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    G --"Generates"--> I
```
**Sources:** [skills/story-long-write/SKILL.md:110-163](), [skills/story-setup/SKILL.md:79-89]()

### Key Data Structures
*   **`_tracking-state.json`**: The authoritative structured state for a long-form novel, tracking plot progress, character status, and foreshadowing. [skills/story-long-write/SKILL.md:155]()
*   **`上下文.md` (Context Card)**: A condensed, human-readable summary (max 12KB) derived from the tracking state, used to prime the writing agent. [skills/story-long-write/SKILL.md:156]()
*   **`_progress.md`**: Tracks the stages and chapter boundaries during the analysis pipeline (`story-long-analyze`). [skills/story-long-analyze/SKILL.md:103](), [skills/story-long-analyze/SKILL.md:127-135]()
*   **Author Memory (作者记忆)**: A cross-project persistence layer located in `.story/作者记忆/` that stores an author's stylistic preferences. [README.md:131](), [skills/story-long-write/SKILL.md:26]()

---

## 4. Agent Roles & Specialized Logic

The system utilizes seven specialized agents, each with a distinct system prompt and toolset.

### Diagram: Multi-Agent Orchestration
How the primary skills dispatch tasks to specialized sub-agents.

```mermaid
graph LR
    subgraph "Primary Skills (Entry Points)"
        SLW["/story-long-write"]
        SSW["/story-short-write"]
        SLA["/story-long-analyze"]
        SRV["/story-review"]
    end

    subgraph "Specialized Agents (Sub-Agents)"
        NW["narrative-writer"]
        SA["story-architect"]
        CD["character-designer"]
        CE["chapter-extractor"]
        CC["consistency-checker"]
    end

    SLW --"Writes Prose"--> NW
    SLW --"Builds Outline"--> SA
    SSW --"Designs Plot"--> SA
    SSW --"Creates Roles"--> CD
    SLA --"Extracts Data"--> CE
    SRV --"Adversarial Review"--> NW
    SRV --"Logic Check"--> CC
```
**Sources:** [skills/story-long-write/SKILL.md:13-15](), [skills/story-short-write/SKILL.md:15-17](), [skills/story-review/SKILL.md:37-47](), [skills/story-setup/references/templates/agents/narrative-writer.md]()

### Agent Definitions
*   **`narrative-writer`**: Expert in prose generation and de-slopping. Has access to `Bash` for word count validation. [skills/story-setup/references/templates/agents/narrative-writer.md:8-10]()
*   **`story-architect`**: Responsible for high-level structure, volume planning, and volume outlines (卷纲). [skills/story-short-write/SKILL.md:130-132]()
*   **`chapter-extractor`**: A high-throughput agent used in `story-long-analyze` to convert raw text into structured beats and summaries. [skills/story-long-analyze/SKILL.md:119]()
*   **`consistency-checker`**: Used in `story-review` to find contradictions in setting, timeline, and character logic. [skills/story-review/SKILL.md:40]()

---

## 5. The 7-Gate Anti-AI Framework

The `story-deslop` skill and `narrative-writer` agent use a tiered "Gate" system to identify and fix AI patterns.

| Gate | Target | Remediation Strategy |
|:---|:---|:---|
| **Gate A** | Banned Words | Replace high-frequency AI clichés (e.g., "命运的齿轮"). |
| **Gate B** | Formulaic Patterns | Break parallelism, remove "not-is" comparison sentences. |
| **Gate C** | Internalization | Convert abstract emotions into physical "Show Don't Tell" beats. |
| **Gate D** | Rhythm | Vary paragraph and sentence lengths; remove "telegraphic"碎句. |
| **Gate E** | Dialogue | Remove repetitive "said/asked" tags; add subtext. |
| **Gate F** | Ending | Remove "summary/uplifting" chapter endings. |
| **Gate G** | Narrator Intrusion | Remove "God-view" explanations or "little did he know" spoilers. |

**Sources:** [skills/story-deslop/SKILL.md:98-107](), [skills/story-deslop/SKILL.md:159-162](), [skills/story-setup/references/templates/agents/narrative-writer.md:154-165]()

---

## 6. Infrastructure & Automation Hooks

Scripts that enforce constraints during the development and writing lifecycle.

*   **`guard-outline-before-prose.sh`**: Prevents writing prose if the required outline files or tracking state are missing. [skills/story-setup/SKILL.md:82](), [CHANGELOG.md:25]()
*   **`check-prose-after-write.sh`**: Automatically runs quality checks (word count, AI patterns, outline copy detection) after an agent finishes a chapter. [skills/story-setup/SKILL.md:82](), [CHANGELOG.md:19]()
*   **`check-outline-copy.js`**: Detects if the prose has degenerated into simply transcribing the outline text (threshold: 15 consecutive matching characters). [CHANGELOG.md:23](), [CHANGELOG.md:37]()
*   **`check-ai-patterns.js`**: A static analysis tool that flags deterministic AI linguistic markers. [skills/story-deslop/SKILL.md:114-123]()
*   **`author_memory_commit.py`**: The CLI tool for querying and recording persistent author preferences. [skills/story-long-write/SKILL.md:26](), [skills/story-review/SKILL.md:96]()

**Sources:** [skills/story-setup/SKILL.md](), [CHANGELOG.md](), [scripts/check-story-setup-deployment.sh]()