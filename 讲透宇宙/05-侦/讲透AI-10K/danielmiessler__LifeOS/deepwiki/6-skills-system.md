<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/LifeOS · page 6 Skills System · fetched 2026-11-19 -->

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LifeOS/SKILL.md](LifeOS/SKILL.md)
- [LifeOS/Tools/lib/skill-config.ts](LifeOS/Tools/lib/skill-config.ts)

</details>



The Skills System is a modular framework of self-activating, composable domain units that extend the core capabilities of the intent engineering platform [LifeOS/SKILL.md:10-12](). Skills function as the action surface of LifeOS, executing specific domain logic to close the gap between a user's current state and their ideal state. This parent page provides a high-level overview of skill philosophy, architecture, pack layout, and catalog references, directing you to child pages for detailed implementations.

## Skill Philosophy & Naming

Skills are designed to be self-contained and modular, relying on a strict naming convention to distinguish between generic, public-facing components and private, identity-bound domain extensions [LifeOS/SKILL.md:14-16]().

*   **Public Skills (`TitleCase`):** Generic, templated, and safe for public release (e.g., `Agents`, `Research`, `Fabric`) [LifeOS/SKILL.md:51-54](). They contain no personal data and are distributed via the core payload.
*   **Private Skills (`_ALLCAPS`):** Identity-bound, environment-specific, or sensitive skills (e.g., `_FINANCES`, `_CLIENTWORK`). The leading underscore ensures they are ignored by public release tooling.
*   **Self-Activation:** Skills are driven by a canonical `SKILL.md` manifest containing triggers (`USE WHEN`) that the AI monitor reads to dynamically load domain expertise [LifeOS/SKILL.md:4-7]().

Sources: [LifeOS/SKILL.md:4-7](), [LifeOS/SKILL.md:14-16](), [LifeOS/SKILL.md:51-54]()

## Skill Invocation Architecture

When a user issues a natural language instruction, the system router matches the prompt against defined trigger phrases in `LifeOS/SKILL.md` [LifeOS/SKILL.md:28-37](), routing execution to specific workflows and underlying TypeScript tools.

**Diagram: Natural Language to Code Execution Flow**
```mermaid
graph TD
    UserPrompt["User Prompt: 'onboard me'"] --> Classifier["CLAUDE.md / System Prompt"]
    Classifier --> SkillRouter["LifeOS/SKILL.md Router"]
    
    subgraph "LifeOS Skill Pack"
        SkillRouter -- "Trigger: 'onboard me'" --> Workflow_Interview["Intents/Interview.md"]
        Workflow_Interview -- "Executes" --> DoctorTool["Tools/Doctor.ts"]
        Workflow_Interview -- "Seeds" --> PulseDashboard["Pulse Dashboard"]
    end

    DoctorTool -- "Checks Capabilities" --> DetectEnv["Tools/DetectEnv.ts"]
    DetectEnv --> CapabilityOutput["Capability Table"]
```
Sources: [LifeOS/SKILL.md:4-7](), [LifeOS/SKILL.md:28-37](), [LifeOS/SKILL.md:38-40]()

## Skill Pack Components & Pattern Execution

A standard LifeOS Skill Pack is organized into a predictable directory layout to ensure portability and AI-readability [LifeOS/SKILL.md:14-16](). For instance, pattern-based engines like Fabric execute packaged transformations directly against incoming content rather than generating ad-hoc prompts [LifeOS/install/LIFEOS/DOCUMENTATION/Fabric/FabricSystem.md:33-40]().

| Directory / Component | Purpose | Key Code Entities |
| :--- | :--- | :--- |
| `src/` | Core business logic and manifest. | `SKILL.md`, `README.md` [LifeOS/SKILL.md:16]() |
| `Tools/` | TypeScript utilities executed via `bun`. | `Doctor.ts`, `InstallEngine.ts`, `DetectEnv.ts` [LifeOS/SKILL.md:34]() |
| `Intents/` | Multi-step Markdown operational procedures. | `Setup.md`, `Interview.md`, `Update.md`, `Uninstall.md` [LifeOS/SKILL.md:32-36]() |
| `Patterns/` | Reusable transformation templates (e.g., Fabric). | `system.md` [LifeOS/install/LIFEOS/DOCUMENTATION/Fabric/FabricSystem.md:36-39]() |

Sources: [LifeOS/SKILL.md:14-37](), [LifeOS/install/LIFEOS/DOCUMENTATION/Fabric/FabricSystem.md:33-40]()

## Installation & Verification

LifeOS utilizes an AI-native installation pattern where the assistant acts as the installer by following `INSTALL.md` [LifeOS/SKILL.md:18-19](). The installation follows a two-phase lifecycle:
1.  **Setup Phase:** Logistics, conflict scanning, and trust-gated hook installation [LifeOS/SKILL.md:42-47]().
2.  **Interview Phase:** Meaning capture via TELOS and seeding of the Pulse dashboard [LifeOS/SKILL.md:42-47]().

The `Doctor.ts` utility evaluates system health and presents a self-describing capability matrix [LifeOS/SKILL.md:38-40](). Configuration for skill-specific settings, such as the `pulse_templates_dir`, is managed via `USER/CUSTOMIZATIONS/SKILLS/LifeOS/Config.md` [LifeOS/SKILL.md:55-56](), which is parsed by `Tools/lib/skill-config.ts` [LifeOS/Tools/lib/skill-config.ts:47-56]().

For details, see [Pack Structure — INSTALL / VERIFY / src](#6.1).

Sources: [LifeOS/SKILL.md:18-19](), [LifeOS/SKILL.md:38-40](), [LifeOS/SKILL.md:42-47](), [LifeOS/SKILL.md:55-56](), [LifeOS/Tools/lib/skill-config.ts:47-56]()

## Skill Catalog Overview

Public skills are organized into functional categories to support specialized agentic workflows, research, thinking, and development tasks. 

*   **Agents Pack:** Composing custom agents, inline brief composition, and routing rules. For details, see [Agents Pack — Composing Custom Agents](#6.2).
*   **Research & Intelligence Packs:** Academic search, scraping, and investigation bundles. For details, see [Research & Intelligence Packs](#6.3).
*   **Thinking & Analysis Packs:** Structured reasoning frameworks like Council, RedTeam, and SystemsThinking. For details, see [Thinking & Analysis Packs](#6.4).
*   **Content, Media & Creative Packs:** Content creation, media editors, and Fabric pattern execution. For details, see [Content, Media & Creative Packs](#6.5).
*   **Developer & Utility Packs:** CLI generation, skill scaffolding, and evaluation tools. For details, see [Developer & Utility Packs](#6.6).
*   **Life OS Packs:** Telos management, knowledge graphing, and user context migration. For details, see [Life OS Packs — Telos, Knowledge & Personal Context](#6.7).

Sources: [LifeOS/SKILL.md:10-12]()

---

