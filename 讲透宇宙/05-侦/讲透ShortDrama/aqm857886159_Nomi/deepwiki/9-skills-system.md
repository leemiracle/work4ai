<!-- source: DeepWiki mcp.deepwiki.com · repo aqm857886159/Nomi · page 9 Skills System · fetched 2026-11-12 -->

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-09-18-electron-unowned-state-structural-review.md
- docs/fixes/2026-09-04-workbench-skill-picker.root-cause.json
- docs/fixes/2026-09-09-skill-library-media-projection.root-cause.json
- docs/fixes/2026-09-10-anchor-real.root-cause.json
- docs/fixes/2026-09-11-approval-gates-never-self-decide.root-cause.json
- docs/fixes/2026-09-12-announced-card-never-rendered.root-cause.json
- docs/fixes/2026-09-12-spend-card-model-swap-blocked.root-cause.json
- docs/fixes/2026-09-18-skill-loader-diverges-from-ecosystem.root-cause.json
- docs/fixes/2026-09-18-skill-restates-registry-facts.root-cause.json
- docs/lessons/imported-thing-invisible-to-the-second-reader.md
- docs/plan/2026-09-04-workbench-skill-picker-fix.md
- docs/plan/2026-09-10-anchor-real.md
- docs/plan/2026-09-10-permission-model-rework.md
- docs/plan/2026-09-11-permission-p1-implementation.md
- docs/plan/2026-09-11-triage-board-evidence/p11b-01-price.png
- docs/plan/2026-09-11-triage-board-evidence/p11b-02-repriced.png
- docs/plan/2026-09-18-agent-storyboard-write-path.md
- docs/plan/2026-09-18-portable-skill-tool-binding.md
- docs/plan/2026-09-18-skill-loading-migration.md
- docs/plan/anchor-real-evidence/official-raw-plan.json
- docs/research/2026-09-18-storyboard-single-ledger/prior-art.md
- electron/agentLane/laneSingleShot.mts
- electron/ai/agentIdentity.test.ts
- electron/harness/context/agentContext.test.ts
- electron/harness/context/agentContext.ts
- electron/productionRun/generationRevise.test.ts
- electron/productionRun/productionMultiShotSchema.test.ts
- electron/productionRun/shotPricingWiring.test.ts
- electron/skills/builtinSkills.test.ts
- electron/skills/skillFrontmatter.test.ts
- electron/skills/skillIpc.test.ts
- electron/skills/skillIpc.ts
- electron/skills/skillLibraryBroadcast.ts
- electron/skills/skillManifestSchema.test.ts
- electron/skills/skillManifestSchema.ts
- electron/skills/skillPackage.test.ts
- electron/skills/skillPackage.ts
- electron/skills/skillStore.test.ts
- electron/skills/skillStore.ts
- scripts/announced-card-rendered-baseline.json
- scripts/check-skill-tool-binding.node-test.mjs
- scripts/check-skill-tool-binding.ts
- scripts/skill-tool-binding-lib.mjs
- skills/workbench-storyboard-planner/SKILL.md
- src/workbench/api/skillApi.ts
- src/workbench/capability/productionRevisionCapability.test.ts
- src/workbench/generationCanvas/agent/canvasSystemPrompt.ts
- src/workbench/generationCanvas/agent/runStoryboardPlanner.test.ts
- src/workbench/generationCanvas/agent/runStoryboardPlanner.ts
- src/workbench/generationCanvas/agent/storyboardLauncher.ts
- src/workbench/skillLibrary/SkillCard.tsx
- src/workbench/skillLibrary/SkillLibraryPanel.tsx
- src/workbench/skillLibrary/parseSkillImport.ts
- src/workbench/skillLibrary/skillDropIntake.test.ts
- src/workbench/skillLibrary/skillDropIntake.ts
- src/workbench/skillLibrary/skillGallery.test.ts
- src/workbench/skillLibrary/skillGallery.ts
- src/workbench/skillLibrary/skillLibraryChanged.ts
- src/workbench/skillLibrary/useWorkbenchSkills.ts
- src/workbench/storyboard.test.ts

</details>



The Skills System in Nomi provides a structured framework for extending Agent capabilities using **Skill Packs**. These packs combine natural language methodology (Markdown) with machine-readable manifests (YAML frontmatter) to define specialized workflows like storyboard planning, character fixation, and content generation.

## Skill Pack v2 Format

A Skill Pack is a directory-based bundle that encapsulates an Agent's "soul" and its "toolbox." It resides in either the built-in `skills/` directory or the user-writable `userData/skills` directory [electron/runtimePaths.ts:38-52]().

### Core Components
| File | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `SKILL.md` | **Methodology & Manifest** | Contains the system prompt body, identity, and step-by-step instructions for the Agent. Its YAML frontmatter serves as the machine-readable manifest [electron/skills/skillManifestSchema.ts:4-15](). |
| Resources | **Assets** | Optional `.md`, `.json`, `.txt`, `.yaml`, `.csv`, or executable script files (`.mjs`, `.cjs`, `.js`, `.ts`, `.mts`, `.py`, `.sh`, `.bash`, `.zsh`, `.rb`) containing additional context or reference material [electron/skills/skillPackage.ts:39-51](). |

### `metadata.nomi` in `SKILL.md` Frontmatter
The manifest data is embedded within the `SKILL.md`'s YAML frontmatter under the `metadata.nomi` key. This structure aligns with the Agent Skills open standard's `metadata` extension point [docs/plan/2026-09-18-portable-skill-tool-binding.md:105-105](). The schema for this block is validated using a Zod-based schema [electron/skills/skillManifestSchema.ts:79-108](). Key fields include:
*   `tools`: A whitelist of tool names (e.g., `look_at_canvas`, `draft_shots`, `list_models`) the Agent is permitted to call [skills/workbench-storyboard-planner/SKILL.md:8-11]().
*   `required-providers`: Modalities (text, image, video) needed to run the skill [skills/workbench-storyboard-planner/SKILL.md:13-14]().
*   `selectable-in-workbench`: A boolean indicating if the skill should appear in the Workbench UI for direct selection [skills/workbench-storyboard-planner/SKILL.md:7-7]().
*   `stages`: Defines a **Playbook**—a Directed Acyclic Graph (DAG) of execution steps with specific tool whitelists and pause points for human-in-the-loop confirmation [electron/skills/skillManifestSchema.ts:59-77]().

### Data Flow: Skill to Agent Prompt
```mermaid
graph TD
    subgraph "Skill Storage"
        SKILL_MD["SKILL.md (Frontmatter + Prose)"]
    end

    subgraph "Electron Main Process"
        SS["skillStore.ts"]
        SI["skillIpc.ts"]
        AC["agentContext.ts"]
    end

    subgraph "AI Agent Engine (Lane Runtime)"
        LSC["laneSkillCatalog.mjs"]
        LSP["laneSkillPrompt.mts"]
    end

    SKILL_MD --> SS
    SS --> LSC
    LSC --> LSP
    LSP -- "Injects as Layer 3" --> LLM["LLM System Context"]
    AC -- "NOMI_AGENT_IDENTITY (Layer 1)" --> LLM
    AC -- "buildLanguageRule() (Layer 1)" --> LLM
```
Sources: [electron/skills/skillManifestSchema.ts:4-15](), [electron/skills/skillStore.ts:1-20](), [electron/harness/context/agentContext.ts:22-68](), [electron/harness/context/agentContext.ts:81-99](), [electron/harness/context/agentContext.test.ts:52-55]()

---

## Skill Execution & Capabilities

### `skillStore` & `skillIpc`
The `skillStore` manages the discovery and loading of skills from multiple root directories [electron/runtimePaths.ts:42-52](). It prioritizes built-in skills over user-imported ones to prevent malicious overriding of core system functionality [electron/runtimePaths.ts:33-37](). The `skillIpc` layer exposes these skills to the React renderer via type-safe channels [electron/skills/skillIpc.ts:1-10](). The `readSkillRecords()` function is asynchronous and re-scans the disk on each call, ensuring that newly imported skills are immediately discoverable [electron/skills/skillStore.ts:126-131]().

### Skill-Tool Binding
Nomi uses an indirect binding mechanism between skills and agent tools. Instead of skills directly calling tool names, they declare capabilities, and the system maps these to available tools. This prevents skills from being "hard-bound" to specific tool names, allowing for portability and evolution of the underlying toolset [docs/plan/2026-09-18-portable-skill-tool-binding.md:10-16]().

```mermaid
graph TD
    SKILL_MD["SKILL.md (metadata.nomi.tools)"]
    AC["Agent Context (LLM Prompt)"]
    REG["agentCapabilities/registry.ts (Capability Registry)"]
    TOOL["Tool Implementations (e.g., draft_shots)"]

    SKILL_MD -- "Declares required tools" --> AC
    AC -- "Agent requests tool" --> REG
    REG -- "Resolves alias to contract" --> TOOL
```
Sources: [docs/plan/2026-09-18-portable-skill-tool-binding.md:49-52](), [skills/workbench-storyboard-planner/SKILL.md:8-11]()

### The Playbook Orchestrator
Skills can define a `stages` array to form a **Playbook** [electron/skills/skillManifestSchema.ts:59-62]().
*   **DAG Execution**: Stages are executed in topological order based on `dependsOn` [electron/skills/skillManifestSchema.ts:70-71]().
*   **Tool Gating**: Each stage can have its own `tools` whitelist, allowing the system to restrict the Agent to "Planning Tools" in stage 1 and "Execution Tools" in stage 2 [docs/plan/2026-06-19-skill-playbook-system.md:93-95]().
*   **Pause Points**: The `pause: true` flag forces the Agent to stop and wait for user approval before proceeding to the next stage [electron/skills/skillManifestSchema.ts:72-73]().

## Built-in Skills

Nomi ships with several core skills that define the primary creation workflows. For details, see [Built-in Skill Catalog](#9.2).

### 1. Storyboard Planner (`workbench-storyboard-planner`)
This skill is designed to decompose a narrative into a structured `StoryboardPlan` [skills/workbench-storyboard-planner/SKILL.md:2-3]().
*   **Anchor Identification**: It identifies recurring characters, scenes, and styles as "Anchors" to ensure visual consistency across shots [skills/workbench-storyboard-planner/SKILL.md:109-129]().
*   **Shot Decomposition**: It splits the story into a sequence of shots, each with a specific prompt, duration (for video), and references to anchors [skills/workbench-storyboard-planner/SKILL.md:133-138]().
*   **Human-in-the-Loop**: It uses the `draft_shots` tool to produce a draft plan for user review in the Creation Workspace, rather than directly modifying the canvas [skills/workbench-storyboard-planner/SKILL.md:88-90]().

### 2. Fixation Planner (`workbench-fixation-planner`)
Specialized in extracting character and scene traits from text to create "Fixation Cards" (reference nodes) that lock in visual identities [docs/plan/2026-06-13-character-identity-and-structured-prompt.md:37-38]().

### 3. Creation-Edit (`creation-edit`)
Handles general-purpose text editing and script refinement within the Workbench editor.

## Skill Library Panel

The `SkillLibraryPanel` is the centralized management UI for skills, designed to match the Prompt Library's aesthetic [src/workbench/skillLibrary/SkillLibraryPanel.tsx:1-6]().

### Features
*   **Source Partitioning**: Toggle between "My Skills" (user-imported) and "Nomi Built-in" [src/workbench/skillLibrary/SkillLibraryPanel.tsx:30-35]().
*   **Import/Export**: Skills are shared as `.nomiskill.json` files. The export process serializes the directory contents into a `SkillPackage` [src/workbench/skillLibrary/SkillLibraryPanel.tsx:116-135]().
*   **Safe Deletion**: User skills can be deleted with an "Undo" toast, which re-imports a snapshot of the package [src/workbench/skillLibrary/SkillLibraryPanel.tsx:136-154](). Built-in skills are read-only and locked [src/workbench/skillLibrary/SkillCard.tsx:15]().
*   **AI Skill Generation**: Includes a shortcut to the "AI Skill Author" which helps users write new `SKILL.md` methodology via natural language [src/workbench/skillLibrary/SkillLibraryPanel.tsx:113-113]().

### Skill Import Security Pipeline
To prevent directory traversal or malicious execution, the import pipeline follows strict validation:
1.  **File Path Safety**: Only safe relative paths are allowed, disallowing `..`, absolute paths, drive letters, and null bytes. Path depth is limited [electron/skills/skillPackage.ts:66-79]().
2.  **File Extension Whitelist**: Only specific text-based extensions (`.md`, `.json`, `.txt`, `.yaml`, `.csv`) and script extensions (`.mjs`, `.cjs`, `.js`, `.ts`, `.mts`, `.py`, `.sh`, `.bash`, `.zsh`, `.rb`) are permitted. Binary files are rejected [electron/skills/skillPackage.ts:80-83]().
3.  **Manifest Validation**: The `SKILL.md`'s frontmatter must be valid YAML and conform to the `skillManifestSchema` [electron/skills/skillPackage.ts:131-135]().
4.  **Version Compatibility**: The skill package version must match `nomi-skill-v1` [electron/skills/skillPackage.ts:139-142]().
5.  **Conflict Resolution**: If a directory name conflicts, the system appends a numeric suffix (e.g., `-2`) instead of overwriting [electron/skills/skillPackage.ts:153-159]().

### System Component Map
```mermaid
graph LR
    subgraph "Renderer Process"
        SLP[SkillLibraryPanel.tsx]
        SC[SkillCard.tsx]
        UWS[useWorkbenchSkills.ts]
        PSI[parseSkillImport.ts]
    end

    subgraph "Main Process (IPC)"
        SI[skillIpc.ts]
        SP[skillPackage.ts]
        SM[skillManifestSchema.ts]
        SS[skillStore.ts]
    end

    SLP --> UWS
    UWS --> SI
    SI --> SP
    SP --> SM
    SP --> SS
    PSI --> SI
    SP -- "fs.writeFileSync" --> Disk[("userData/skills/")]
```
Sources: [src/workbench/skillLibrary/SkillLibraryPanel.tsx:1-6](), [src/workbench/skillLibrary/SkillLibraryPanel.tsx:156-162](), [electron/skills/skillPackage.ts:1-12](), [electron/skills/skillIpc.ts:1-10](), [electron/skills/skillStore.ts:1-20]()

---

Sources:
* [electron/skills/skillManifestSchema.ts:1-123]()
* [skills/workbench-storyboard-planner/SKILL.md:1-82]()
* [src/workbench/skillLibrary/SkillLibraryPanel.tsx:1-180]()
* [electron/skills/skillPackage.ts:1-180]()
* [docs/plan/2026-06-19-skill-playbook-system.md:1-110]()
* [electron/runtimePaths.ts:33-52]()
* [electron/harness/context/agentContext.ts:22-68]()
* [electron/harness/context/agentContext.ts:81-99]()
* [electron/harness/context/agentContext.test.ts:52-55]()
* [docs/plan/2026-09-18-portable-skill-tool-binding.md:10-16]()
* [docs/plan/2026-09-18-portable-skill-tool-binding.md:49-52]()
* [skills/workbench-storyboard-planner/SKILL.md:8-11]()
* [skills/workbench-storyboard-planner/SKILL.md:2-3]()
* [skills/workbench-storyboard-planner/SKILL.md:109-129]()
* [skills/workbench-storyboard-planner/SKILL.md:133-138]()
* [skills/workbench-storyboard-planner/SKILL.md:88-90]()
* [docs/plan/2026-06-13-character-identity-and-structured-prompt.md:37-38]()
* [src/workbench/skillLibrary/SkillLibraryPanel.tsx:30-35]()
* [src/workbench/skillLibrary/SkillLibraryPanel.tsx:116-135]()
* [src/workbench/skillLibrary/SkillLibraryPanel.tsx:136-154]()
* [src/workbench/skillLibrary/SkillCard.tsx:15]()
* [src/workbench/skillLibrary/SkillLibraryPanel.tsx:113-113]()
* [electron/skills/skillPackage.ts:39-51]()
* [electron/skills/skillPackage.ts:66-79]()
* [electron/skills/skillPackage.ts:80-83]()
* [electron/skills/skillPackage.ts:131-135]()
* [electron/skills/skillPackage.ts:139-142]()
* [electron/skills/skillPackage.ts:153-159]()
* [electron/skills/skillStore.ts:126-131]()
* [skills/workbench-storyboard-planner/SKILL.md:7-7]()
* [skills/workbench-storyboard-planner/SKILL.md:13-14]()
* [docs/plan/2026-09-18-portable-skill-tool-binding.md:105-105]()

---

