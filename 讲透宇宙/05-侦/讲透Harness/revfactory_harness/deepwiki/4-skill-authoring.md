<!-- source: DeepWiki mcp.deepwiki.com · repo revfactory/harness · page 4 Skill Authoring · fetched 2026-11-13 -->

# Skill Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/harness/SKILL.md](skills/harness/SKILL.md)
- [skills/harness/references/skill-writing-guide.md](skills/harness/references/skill-writing-guide.md)

</details>



Skill authoring is the process of defining "how" an agent performs specific tasks. While Agent Definitions (`.claude/agents/*.md`) define roles and identities, Skills (`.claude/skills/*/skill.md`) contain the procedural knowledge, constraints, and specialized tools required to execute complex workflows. Harness treats skills as the primary mechanism for extending agent capabilities beyond general reasoning.

### Skill-Centric Architecture

In the Harness ecosystem, skills are structured to be context-efficient and highly triggerable. They bridge the gap between high-level natural language instructions and concrete execution logic (scripts, templates, and API calls).

#### Natural Language to Code Entity Mapping
The following diagram illustrates how natural language requirements are transformed into structured code entities within the Harness filesystem during **Phase 4: Skill Generation**.

**Diagram: Skill Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        req["User Requirement: 'Process PDFs'"]
        goal["Goal: Extract tables & OCR"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (Filesystem)"]
        skill_dir["skills/pdf-processor/"]
        skill_md["SKILL.md (Main Logic)"]
        script_py["scripts/extract_tables.py"]
        ref_md["references/ocr-guide.md"]
        
        skill_dir --> skill_md
        skill_dir --> script_py
        skill_dir --> ref_md
    end

    req -->|"Phase 4: Skill Generation"| skill_md
    goal -->|"Phase 4: Skill Generation"| script_py
```
Sources: [skills/harness/SKILL.md:101-116](), [skills/harness/references/skill-writing-guide.md:1-17]()

---

## 4.1 Skill Writing Guide
The quality of an agent's output is directly proportional to the clarity and structure of its skills. Harness enforces specific authoring standards to ensure reliability and minimize hallucinations.

- **Pushy Descriptions**: Since the `description` in the YAML frontmatter is the only trigger mechanism, it must be written aggressively ("pushy") to ensure Claude invokes the skill when relevant [skills/harness/SKILL.md:118-126](), [skills/harness/references/skill-writing-guide.md:20-49]().
- **Why-First Logic**: Instead of just providing commands, skills explain the reasoning behind specific technical choices (e.g., using `pdfplumber` over `PyPDF2` for table structure) [skills/harness/SKILL.md:131-131](), [skills/harness/references/skill-writing-guide.md:59-74]().
- **Generalization Principle**: Skills should describe principles that apply to various inputs (e.g., detecting "amount" keywords) rather than overfitting to specific examples [skills/harness/SKILL.md:133-133](), [skills/harness/references/skill-writing-guide.md:75-89]().
- **Context Economy**: Every sentence must justify its token cost. Content that is not essential for immediate execution is moved to reference files or scripts [skills/harness/SKILL.md:132-132](), [skills/harness/references/skill-writing-guide.md:94-101]().

For details, see [Skill Writing Guide](#4.1).

Sources: [skills/harness/SKILL.md:101-136](), [skills/harness/references/skill-writing-guide.md:20-101]()

---

## 4.2 Progressive Disclosure Pattern
To prevent context window saturation, Harness employs a 3-tier loading system. This ensures that the agent only processes the information it needs for the current step of a task.

| Tier | Component | Loading Trigger | Size Target |
|:---|:---|:---|:---|
| **Tier 1** | Metadata | Always present in `available_skills` | ~100 words |
| **Tier 2** | `SKILL.md` Body | When the skill is triggered | < 500 lines |
| **Tier 3** | `references/` | Explicitly loaded by the agent when needed | Unlimited |

This pattern allows for "Domain-based splitting," where specific technical details (e.g., AWS vs. GCP configurations) are stored in separate reference files and only read if the agent identifies that specific environment [skills/harness/SKILL.md:147-160](), [skills/harness/references/skill-writing-guide.md:141-153]().

For details, see [Progressive Disclosure Pattern](#4.2).

Sources: [skills/harness/SKILL.md:137-160](), [skills/harness/references/skill-writing-guide.md:139-184]()

---

## 4.3 Orchestrator Template
An Orchestrator is a specialized skill that coordinates multiple agents into a unified workflow. It defines the "who, when, and how" of team collaboration.

**Diagram: Orchestrator Execution Flow**
```mermaid
sequenceDiagram
    participant O as "Orchestrator (Skill)"
    participant T as "TeamCreate (Tool)"
    participant A as "Agent A (Member)"
    participant B as "Agent B (Member)"

    O->>T: "TeamCreate(team_name, members)"
    O->>A: "TaskCreate: Phase 1 (Analysis)"
    A->>B: "SendMessage: Request Data"
    B-->>A: "SendMessage: Provide Data"
    A->>O: "Task status update"
    O->>O: "Consolidate Results (_workspace/)"
```
Sources: [skills/harness/SKILL.md:179-186](), [skills/harness/references/orchestrator-template.md:1-50]()

The orchestrator template provides standardized protocols for:
- **Execution Modes**: Selecting between `Agent Teams` (default), `Subagents`, or `Hybrid` modes [skills/harness/SKILL.md:46-61]().
- **Data Passing**: Protocols for `SendMessage` (real-time), `TaskCreate` (tracking), or file-based communication via the `_workspace/` directory [skills/harness/SKILL.md:182-185]().
- **Error Handling**: Strategies for handling conflicts and validation failures during orchestration [skills/harness/SKILL.md:187-192]().

For details, see [Orchestrator Template](#4.3).

Sources: [skills/harness/SKILL.md:169-202](), [skills/harness/references/orchestrator-template.md:1-100]()

---

