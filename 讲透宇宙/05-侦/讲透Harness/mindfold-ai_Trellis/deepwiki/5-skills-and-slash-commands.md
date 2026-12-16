<!-- source: DeepWiki mcp.deepwiki.com · repo mindfold-ai/Trellis · page 5 Skills and Slash Commands · fetched 2026-11-13 -->

# Skills and Salary Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/trellis-brainstorm/SKILL.md](.agents/skills/trellis-brainstorm/SKILL.md)
- [.agents/skills/trellis-meta/references/platform-files/agents.md](.agents/skills/trellis-meta/references/platform-files/agents.md)
- [.agents/skills/trellis-meta/references/platform-files/platform-map.md](.agents/skills/trellis-meta/references/platform-files/platform-map.md)
- [.claude/skills/trellis-brainstorm/SKILL.md](.claude/skills/trellis-brainstorm/SKILL.md)
- [.claude/skills/trellis-meta/references/platform-files/agents.md](.claude/skills/trellis-meta/references/platform-files/agents.md)
- [.claude/skills/trellis-meta/references/platform-files/platform-map.md](.claude/skills/trellis-meta/references/platform-files/platform-map.md)
- [.cursor/skills/trellis-brainstorm/SKILL.md](.cursor/skills/trellis-brainstorm/SKILL.md)
- [.cursor/skills/trellis-meta/references/platform-files/agents.md](.cursor/skills/trellis-meta/references/platform-files/agents.md)
- [.cursor/skills/trellis-meta/references/platform-files/platform-map.md](.cursor/skills/trellis-meta/references/platform-files/platform-map.md)
- [.opencode/skills/trellis-brainstorm/SKILL.md](.opencode/skills/trellis-brainstorm/SKILL.md)
- [.opencode/skills/trellis-meta/SKILL.md](.opencode/skills/trellis-meta/SKILL.md)
- [.opencode/skills/trellis-meta/references/platform-files/agents.md](.opencode/skills/trellis-meta/references/platform-files/agents.md)
- [.opencode/skills/trellis-meta/references/platform-files/hooks-and-settings.md](.opencode/skills/trellis-meta/references/platform-files/hooks-and-settings.md)
- [.opencode/skills/trellis-meta/references/platform-files/platform-map.md](.opencode/skills/trellis-meta/references/platform-files/platform-map.md)
- [.pi/skills/trellis-brainstorm/SKILL.md](.pi/skills/trellis-brainstorm/SKILL.md)
- [.pi/skills/trellis-meta/references/platform-files/platform-map.md](.pi/skills/trellis-meta/references/platform-files/platform-map.md)
- [packages/cli/src/templates/common/skills/brainstorm.md](packages/cli/src/templates/common/skills/brainstorm.md)
- [packages/cli/src/templates/copilot/prompts/brainstorm.prompt.md](packages/cli/src/templates/copilot/prompts/brainstorm.prompt.md)

</details>



This page provides a high-level overview of the Trellis skill and command system. Trellis uses a dual-layer approach to AI interaction: **Slash Commands** provide a standardized user-facing interface across different AI IDEs and CLIs, while **Skills** represent the underlying logic, prompts, and automation scripts that power these workflows.

As a PARENT page, this section introduces the high-level concepts and relationships. For detailed implementation references, see the child pages:
- [Developer Workflow Commands](#5.1) — Reference for built-in Trellis slash commands and skills.
- [trellis-meta and Bundled Skills](#5.2) — Documents the bundled skill set shipped by the CLI.
- [Marketplace and Template Registry](#5.3) — Documents the marketplace directory and installable skills.

## Skills vs. Slash Commands

In the Trellis architecture, there is a clear separation between the user-facing trigger and the agentic execution logic:

* **Slash Commands**: These are platform-specific configuration files that define how a user invokes a specific workflow. They act as the entry point and often contain a sequence of steps for the AI to follow. Examples include `.md` files in `.claude/commands/` [/.claude/commands/trellis/finish-work.md:1-3]() or `.prompt.md` files for Copilot [packages/cli/src/templates/copilot/prompts/brainstorm.prompt.md:1-5](). These templates use placeholders like `{{PYTHON_CMD}}` which are resolved during CLI execution to the correct local Python binary [packages/cli/src/templates/common/skills/brainstorm.md:31-33](), [packages/cli/src/templates/copilot/prompts/brainstorm.prompt.md:36-36]().
* **Skills**: These are the "brains" of the operation, defined in `.agents/skills/` or platform-specific skill directories. Each skill directory contains a `SKILL.md` file that acts as a system prompt and technical guide for the AI to perform complex, multi-step operations [.agents/skills/trellis-brainstorm/SKILL.md:1-4](). Skills are designed to be portable and often enforce strict planning workflows such as the **Non-Negotiable Planning Contract** which prevents implementation before explicit user approval [.agents/skills/trellis-brainstorm/SKILL.md:8-25]().

### Conceptual Mapping: Natural Language to Code Entities

The following diagram illustrates how a user's natural language intent is routed through platform-specific commands to execute the underlying Trellis skill logic and Python scripts.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserIntent["User types '/trellis:finish-work'"]
    end

    subgraph "Platform_Command_Layer"
        ClaudeCmd[".claude/commands/trellis/finish-work.md"]
        CursorCmd[".cursor/commands/trellis-finish-work.md"]
        OpencodeCmd[".opencode/commands/trellis/finish-work.md"]
        CopilotPrompt["copilot/prompts/finish-work.prompt.md"]
        PiPrompt[".pi/prompts/trellis-finish-work.md"]
    end

    subgraph "Skill_and_Logic_Space"
        FinishSkill[".agents/skills/trellis-finish-work/SKILL.md"]
        TaskScript["python3 ./.trellis/scripts/task.py archive"]
        JournalScript["python3 ./.trellis/scripts/add_session.py"]
    end

    UserIntent --> ClaudeCmd
    UserIntent --> CursorCmd
    UserIntent --> OpencodeCmd
    UserIntent --> CopilotPrompt
    UserIntent --> PiPrompt
    
    ClaudeCmd --> FinishSkill
    CursorCmd --> FinishSkill
    OpencodeCmd --> FinishSkill
    CopilotPrompt --> FinishSkill
    PiPrompt --> FinishSkill
    
    FinishSkill --> TaskScript
    FinishSkill --> JournalScript
```

Sources: [.claude/commands/trellis/finish-work.md:1-66](), [.opencode/commands/trellis/finish-work.md:1-61](), [.cursor/commands/trellis-finish-work.md:1-5](), [packages/cli/src/templates/copilot/prompts/brainstorm.prompt.md:1-136](), [.agents/skills/trellis-brainstorm/SKILL.md:1-140](), [packages/cli/src/templates/common/skills/brainstorm.md:1-165]()

---

## The `.agents/skills/` Directory

The `.agents/skills/` directory is a central repository for AI capabilities shared across platforms. Each subdirectory under this folder represents a discrete "Skill" provided by Trellis. Skills encapsulate complex workflows, system prompts, and usage constraints designed to enforce best practices and structural discipline.

For example, the `trellis-brainstorm` skill enforces rigorous planning before implementation, guiding users to create task directories, seed `prd.md`, ask focused high-value questions, and converge on agreed-upon MVP scope before any code changes [.agents/skills/trellis-brainstorm/SKILL.md:6-130](). Skills rely on common Python scripts, such as `task.py`, for core operations [.agents/skills/trellis-brainstorm/SKILL.md:32-38]().

For detailed coverage of developer workflows, see [Developer Workflow Commands](#5.1).

| Skill Name | Purpose | Key Script Dependencies |
| --- | --- | --- |
| `trellis-brainstorm` | Guides disciplined requirements discovery and planning. | `task.py` [.agents/skills/trellis-brainstorm/SKILL.md:32-38]() |
| `trellis-finish-work` | Archives tasks and records session history. | `task.py`, `add_session.py` [.claude/commands/trellis/finish-work.md:48-61]() |
| `trellis-continue` | Resumes current active tasks by detecting the current phase. | `get_context.py` [.opencode/commands/trellis/continue.md:9-11]() |

### Skill Execution Logic: Trellis Brainstorming

```mermaid
graph TD
    subgraph "Skill_Logic"
        Step1["Capture User Request in prd.md"]
        Step2["Inspect Evidence in Repository"]
        Step3["Ask One High-Value Question"]
        Step4["Run PRD Convergence Pass"]
    end

    subgraph "Trellis_Code_Entities"
        TaskCreate["python3 ./.trellis/scripts/task.py create"]
        PRDFile["prd.md"]
        DesignFile["design.md"]
        ImplementFile["implement.md"]
    end

    Step1 --> TaskCreate
    TaskCreate --> PRDFile
    Step1 --> PRDFile
    Step2 --> PRDFile
    Step4 --> PRDFile
    Step4 --> DesignFile
    Step4 --> ImplementFile
```

Sources: [.agents/skills/trellis-brainstorm/SKILL.md:45-61](), [packages/cli/src/templates/common/skills/brainstorm.md:122-136](), [packages/cli/src/templates/copilot/prompts/brainstorm.prompt.md:128-136]()

---

## Bundled Skills

Trellis ships with a core set of "bundled skills" deployed automatically to each supported platform's skill directory during `trellis init` or `trellis update` [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:3-7](). These skills provide fundamental capabilities powering core workflows.

Bundled skills reside in `packages/cli/src/templates/common/bundled-skills/` and synchronize into platform skill roots [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:38-60](), [.agents/skills/trellis-meta/references/platform-files/platform-map.md:5-30]().

For a complete breakdown of bundled packages and synchronization mechanisms, see [trellis-meta and Bundled Skills](#5.2).

### Bundled Skill Deployment Flow

```mermaid
graph TD
    TrellisCLI["Trellis CLI trellis init / update"]
    BundledSkillsSource["packages/cli/src/templates/common/bundled-skills/"]

    subgraph "Bundled_Skills"
        TrellisMeta["trellis-meta/SKILL.md"]
        TrellisChannel["trellis-channel/SKILL.md"]
        TrellisSessionInsight["trellis-session-insight/SKILL.md"]
        TrellisSpecBootstrap["trellis-spec-bootstrap/SKILL.md"]
    end

    subgraph "Platform_Skill_Roots"
        ClaudeSkills[".claude/skills/"]
        CursorSkills[".cursor/skills/"]
        OpencodeSkills[".opencode/skills/"]
        AgentsSkills[".agents/skills/"]
        CopilotSkills[".github/skills/"]
    end

    TrellisCLI --> BundledSkillsSource
    BundledSkillsSource --> TrellisMeta
    BundledSkillsSource --> TrellisChannel
    BundledSkillsSource --> TrellisSessionInsight
    BundledSkillsSource --> TrellisSpecBootstrap

    TrellisMeta --> ClaudeSkills
    TrellisMeta --> CursorSkills
    TrellisMeta --> OpencodeSkills
    TrellisMeta --> AgentsSkills
    TrellisMeta --> CopilotSkills

    TrellisChannel --> ClaudeSkills
    TrellisChannel --> CursorSkills
    TrellisChannel --> OpencodeSkills
    TrellisChannel --> AgentsSkills
    TrellisChannel --> CopilotSkills

    TrellisSessionInsight --> ClaudeSkills
    TrellisSessionInsight --> CursorSkills
    TrellisSessionInsight --> OpencodeSkills
    TrellisSessionInsight --> AgentsSkills
    TrellisSessionInsight --> CopilotSkills

    TrellisSpecBootstrap --> ClaudeSkills
    TrellisSpecBootstrap --> CursorSkills
    TrellisSpecBootstrap --> OpencodeSkills
    TrellisSpecBootstrap --> AgentsSkills
    TrellisSpecBootstrap --> CopilotSkills
```

Sources: [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:3-7](), [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:38-60](), [.agents/skills/trellis-meta/references/platform-files/platform-map.md:5-30]()

---

## Workflow Commands Across Platforms

Trellis defines a standardized set of workflow commands supported across platforms:

* `/trellis:start` — Initializes session context and restores memory.
* `/trellis:continue` — Resumes an active task based on the current phase [.opencode/commands/trellis/continue.md:18-20]().
* `/trellis:brainstorm` — Initiates requirements discovery and task creation [.agents/skills/trellis-brainstorm/SKILL.md:34-38]().
* `/trellis:finish-work` — Archives the task and logs the session journal [.claude/commands/trellis/finish-work.md:48-61]().

For marketplace configurations, template registries, and installing external skills, see [Marketplace and Template Registry](#5.3).

Sources: [.agents/skills/trellis-brainstorm/SKILL.md:34-38](), [.claude/commands/trellis/finish-work.md:48-61](), [.opencode/commands/trellis/continue.md:18-20]()

---

## Child Pages

- [Developer Workflow Commands](#5.1)
- [trellis-meta and Bundled Skills](#5.2)
- [Marketplace and Template Registry](#5.3)

---

