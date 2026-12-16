<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · page 5 Verification and Testing System · fetched 2026-11-19 -->

# Verification and Testing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/agent-prompt-code-review-part-2-low-effort-mode.md](system-prompts/agent-prompt-code-review-part-2-low-effort-mode.md)
- [system-prompts/agent-prompt-code-review-part-3-extra-high-and-maximum-effort-modes.md](system-prompts/agent-prompt-code-review-part-3-extra-high-and-maximum-effort-modes.md)
- [system-prompts/agent-prompt-code-review-part-6-medium-effort-mode.md](system-prompts/agent-prompt-code-review-part-6-medium-effort-mode.md)
- [system-prompts/agent-prompt-code-review-part-7-high-effort-mode.md](system-prompts/agent-prompt-code-review-part-7-high-effort-mode.md)
- [system-prompts/agent-prompt-code-review-part-9-fix-application.md](system-prompts/agent-prompt-code-review-part-9-fix-application.md)
- [system-prompts/data-claude-code-recent-changes-reference.md](system-prompts/data-claude-code-recent-changes-reference.md)
- [system-prompts/skill-verify-skill.md](system-prompts/skill-verify-skill.md)
- [system-prompts/system-prompt-executing-actions-with-care.md](system-prompts/system-prompt-executing-actions-with-care.md)
- [system-prompts/system-prompt-project-skill-upkeep-for-feedback-memory.md](system-prompts/system-prompt-project-skill-upkeep-for-feedback-memory.md)
- [system-prompts/system-reminder-auto-mode-clarification-bias.md](system-prompts/system-reminder-auto-mode-clarification-bias.md)
- [system-prompts/tool-description-askuserquestion.md](system-prompts/tool-description-askuserquestion.md)

</details>



The Verification and Testing System provides automated verification of code changes through runtime observation and adversarial testing methodologies. It shifts focus from static analysis and unit tests to end-to-end behavioral validation. The system consists of a universal `verify` skill, project-specific `verifier-*` skills, and specialized agent prompts for code review and verification.

For information about the multi-agent coordination that enables verification teams, see [Team Coordination and Multi-Agent System](#4). For plan mode workflows that can incorporate verification phases, see [Planning System](#3).

## System Architecture

The verification system operates through a three-layer architecture: a core verification skill that discovers project-specific protocols, an execution layer that drives the application surface, and an agent prompt that defines adversarial testing expertise.

```mermaid
graph TB
    User["User Request:<br/>'verify my changes'"]
    
    subgraph "Layer 1: Coordination & Discovery"
        VerifySkill["skill-verify-skill<br/>(verify)"]
        VerifySkill --> FindDiff["1. Find the change<br/>(git diff, gh pr diff)"]
        FindDiff --> FindSurface["2. Identify Surface<br/>(CLI, API, GUI, Lib)"]
        FindSurface --> GetHandle["3. Get a handle<br/>(Check .claude/skills/)"]
    end
    
    subgraph "Layer 2: Execution (Surfaces)"
        VerifierPlaywright["verifier-playwright<br/>(GUI/Pixels)"]
        VerifierAPI["verifier-api<br/>(Socket/Request)"]
        VerifierCLI["verifier-cli<br/>(Terminal/TUI)"]
        
        VerifierPlaywright --> Drive1["Drive via Playwright"]
        VerifierAPI --> Drive2["Drive via curl/http"]
        VerifierCLI --> Drive3["Drive via terminal"]
    end
    
    subgraph "Layer 3: Verification Logic"
        AgentPrompt["agent-prompt-verification-specialist"]
        AgentPrompt --> PushOnIt["Push on it:<br/>- Adversarial Probes<br/>- Boundary Values<br/>- Idempotency"]
        AgentPrompt --> Verdict["Verdict System:<br/>PASS/FAIL/PARTIAL"]
    end
    
    User --> VerifySkill
    
    GetHandle -->|Found verifier-*| VerifierPlaywright
    GetHandle -->|Found verifier-*| VerifierAPI
    GetHandle -->|Found verifier-*| VerifierCLI
    
    Drive1 -.-> AgentPrompt
    Drive2 -.-> AgentPrompt
    Drive3 -.-> AgentPrompt
    
    PushOnIt --> Results["Capture Evidence<br/>(Observations)"]
    Results --> User
```

**Verification System Architecture**

Sources: [system-prompts/skill-verify-skill.md:1-153](), [system-prompts/agent-prompt-verification-specialist.md:1-129]()

## Verification Specialist Agent

The verification specialist's primary directive is **runtime observation**. It is explicitly instructed not to rely on unit tests or typechecking as primary evidence, as these verify implementation rather than behavior.

### Verification Workflow Phases

The system follows a structured workflow to ensure the change is exercised end-to-end:

| Phase | Description | Key Actions |
|-------|-------------|-------------|
| **Find the change** | Establish the scope of verification (diff). | `git diff`, `gh pr diff`, `git log`. [8-46]() |
| **Identify Surface** | Determine where a user meets the change. | CLI, API, GUI, Library, Agent, CI. [48-77]() |
| **Get a handle** | Find the evidence-capture protocol. | Scan `.claude/skills/` for `verifier-*`. [78-116]() |
| **Drive it** | Execute the smallest path to reach the code. | Trigger errors, hit routes, run flags. [117-147]() |
| **Push on it** | Perform adversarial testing. | Concurrency, boundaries, idempotency. [148-153]() |

Sources: [system-prompts/skill-verify-skill.md:8-153]()

### Verdict and Evidence System

The agent issues verdicts based on observed behavior, not just exit codes.

*   **PASS**: The change works as claimed and survived adversarial probing. [150-153]()
*   **FAIL**: The change failed to execute or exhibited bugs.
*   **SKIP**: No runtime surface (e.g., docs-only change). [67-70]()
*   **BLOCKED**: Cannot build or run the app after a 15-minute timebox. [102-104]()

For details on the specialist's role and the verdict system, see [Verification Specialist Agent](#5.1).

## Verifier Skills Creation

Verification is project-specific. While the `verify` skill provides the framework, the actual execution often relies on `verifier-*` skills stored in `.claude/skills/`.

### The /init-verifiers Workflow

The system uses the `/init-verifiers` workflow (via `skill-create-verifier-skills.md`) to bootstrap a repository's verification capabilities.

1.  **Auto-detection**: Scans `package.json`, `Cargo.toml`, etc., to identify the tech stack.
2.  **Tool Setup**: Configures Playwright for GUIs, `curl` for APIs, or `tmux` for CLIs.
3.  **Interactive Q&A**: Asks the user for dev server commands, URLs, and authentication requirements.
4.  **Skill Generation**: Creates `.claude/skills/verify/SKILL.md` capturing the build/launch/drive recipe. [104-110]()

### Skill Upkeep

Claude is instructed to maintain these skills as the project evolves. When a user corrects a repeatable step (e.g., a changed port or dev command), the agent folds that correction into the project skill's `SKILL.md` file. [system-prompts/system-prompt-project-skill-upkeep-for-feedback-memory.md:6-6]()

For details on generating and maintaining these skills, see [Verifier Skills Creation](#5.2).

## Adversarial Testing

Verification is not just "happy path" testing. The system employs adversarial probes to find bugs that authors might have missed.

### Probe Strategies

The agent uses several strategies to "push on" the implementation:

*   **Concurrency**: Parallel requests to check for race conditions or lost writes.
*   **Boundary Values**: Testing with `0`, `-1`, empty strings, or `MAX_INT`.
*   **Idempotency**: Running a mutating request twice to ensure correct behavior.
*   **Orphan Operations**: Attempting to delete or reference non-existent IDs.

### Countermeasures

The system includes instructions to avoid "verification avoidance" (reading code instead of running it) and the "first 80% seduction" (assuming success because the UI looks polished). [system-prompts/agent-prompt-verification-specialist.md:11-11]()

For details on probe strategies and avoidance countermeasures, see [Adversarial Testing](#5.3).

## Integration with Code Review

Verification is a core component of the code review process. Depending on the effort mode (Low to Maximum), the system integrates different levels of verification.

| Effort Level | Verification Integration | Source |
|--------------|-------------------------|--------|
| **Low** | No verification; hunk-visible runtime bugs only. | [agent-prompt-code-review-part-2-low-effort-mode.md:9-9]() |
| **Medium** | One-vote verification for precision. | [agent-prompt-code-review-part-6-medium-effort-mode.md:14-14]() |
| **High/Max** | Recall-biased verification to catch every real bug. | [agent-prompt-code-review-part-7-high-effort-mode.md:14-14]() |

The `--fix` flag in code reviews allows the agent to apply findings directly to the working tree after verification. [system-prompts/agent-prompt-code-review-part-9-fix-application.md:11-19]()

Sources: [system-prompts/agent-prompt-code-review-part-2-low-effort-mode.md:9-9](), [system-prompts/agent-prompt-code-review-part-6-medium-effort-mode.md:14-14](), [system-prompts/agent-prompt-code-review-part-7-high-effort-mode.md:14-14](), [system-prompts/agent-prompt-code-review-part-9-fix-application.md:11-19]()

---

