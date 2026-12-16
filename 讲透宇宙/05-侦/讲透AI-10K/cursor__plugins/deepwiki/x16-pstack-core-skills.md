<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page pstack Core Skills · fetched 2026-11-19 -->

# pstack Core Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/pstack/claude-code/skills/sharpen/SKILL.md](harness/pstack/claude-code/skills/sharpen/SKILL.md)
- [harness/pstack/claude-code/skills/swarm/SKILL.md](harness/pstack/claude-code/skills/swarm/SKILL.md)
- [harness/pstack/claude-code/skills/typescript-best-practices/SKILL.md](harness/pstack/claude-code/skills/typescript-best-practices/SKILL.md)
- [harness/pstack/claude-code/skills/typescript-best-practices/references/patterns.md](harness/pstack/claude-code/skills/typescript-best-practices/references/patterns.md)
- [pstack/agents/comment-sicko.md](pstack/agents/comment-sicko.md)
- [pstack/agents/poteto-agent.md](pstack/agents/poteto-agent.md)
- [pstack/skills/architect/SKILL.md](pstack/skills/architect/SKILL.md)
- [pstack/skills/architect/references/rationale-template.md](pstack/skills/architect/references/rationale-template.md)
- [pstack/skills/architect/references/runner-prompt.md](pstack/skills/architect/references/runner-prompt.md)
- [pstack/skills/arena/SKILL.md](pstack/skills/arena/SKILL.md)
- [pstack/skills/blast-radius/SKILL.md](pstack/skills/blast-radius/SKILL.md)
- [pstack/skills/figure-it-out/SKILL.md](pstack/skills/figure-it-out/SKILL.md)
- [pstack/skills/how/SKILL.md](pstack/skills/how/SKILL.md)
- [pstack/skills/how/references/explainer-prompt.md](pstack/skills/how/references/explainer-prompt.md)
- [pstack/skills/in-your-own-words/SKILL.md](pstack/skills/in-your-own-words/SKILL.md)
- [pstack/skills/interrogate/SKILL.md](pstack/skills/interrogate/SKILL.md)
- [pstack/skills/no-comments/SKILL.md](pstack/skills/no-comments/SKILL.md)
- [pstack/skills/poteto-mode/SKILL.md](pstack/skills/poteto-mode/SKILL.md)
- [pstack/skills/principle-boundary-discipline/SKILL.md](pstack/skills/principle-boundary-discipline/SKILL.md)
- [pstack/skills/principle-foundational-thinking/SKILL.md](pstack/skills/principle-foundational-thinking/SKILL.md)
- [pstack/skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md](pstack/skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md)
- [pstack/skills/principle-minimize-reader-load/SKILL.md](pstack/skills/principle-minimize-reader-load/SKILL.md)
- [pstack/skills/principle-model-the-domain/SKILL.md](pstack/skills/principle-model-the-domain/SKILL.md)
- [pstack/skills/principle-prove-it-works/SKILL.md](pstack/skills/principle-prove-it-works/SKILL.md)
- [pstack/skills/principle-subtract-before-you-add/SKILL.md](pstack/skills/principle-subtract-before-you-add/SKILL.md)
- [pstack/skills/principle-type-system-discipline/SKILL.md](pstack/skills/principle-type-system-discipline/SKILL.md)
- [pstack/skills/recall/SKILL.md](pstack/skills/recall/SKILL.md)
- [pstack/skills/reflect/SKILL.md](pstack/skills/reflect/SKILL.md)
- [pstack/skills/setup-pstack/SKILL.md](pstack/skills/setup-pstack/SKILL.md)
- [pstack/skills/sharpen/SKILL.md](pstack/skills/sharpen/SKILL.md)
- [pstack/skills/show-me-your-work/SKILL.md](pstack/skills/show-me-your-work/SKILL.md)
- [pstack/skills/show-me-your-work/references/decision-log-template.tsv](pstack/skills/show-me-your-work/references/decision-log-template.tsv)
- [pstack/skills/show-me-your-work/scripts/log.sh](pstack/skills/show-me-your-work/scripts/log.sh)
- [pstack/skills/swarm/SKILL.md](pstack/skills/swarm/SKILL.md)
- [pstack/skills/tdd/SKILL.md](pstack/skills/tdd/SKILL.md)
- [pstack/skills/typescript-best-practices/SKILL.md](pstack/skills/typescript-best-practices/SKILL.md)
- [pstack/skills/typescript-best-practices/references/patterns.md](pstack/skills/typescript-best-practices/references/patterns.md)
- [pstack/skills/why/SKILL.md](pstack/skills/why/SKILL.md)

</details>



This page documents the core analytical, design, and utility skills of the **pstack** plugin. pstack is a high-rigor agentic workflow system that prioritizes architectural integrity, adversarial verification, and auditable decision-making. These skills form the engine that powers `poteto-mode` and its various playbooks [pstack/skills/poteto-mode/SKILL.md:1-38]().

---

## Architect and Design Workflow

The `architect` skill enforces a "design before implementation" workflow. It is used to sketch types, signatures, and module structures to ensure the system shape is correct before code is locked in [pstack/skills/architect/SKILL.md:1-10]().

### Five-Phase Design Workflow
The skill follows a strict sequence to prevent jumping to code too early:
1.  **Ground**: Build a real mental model of touched systems using the `how` skill [pstack/skills/architect/SKILL.md:21-26](). If the design redefines ownership, run `why` to understand the existing rationale as a constraint [pstack/skills/architect/SKILL.md:21-26]().
2.  **Sketch**: Run the `arena` skill with the design-sketch task [pstack/skills/architect/SKILL.md:27-39](). Each candidate produces a package including usage, type sketches, and rationale. At least two structurally distinct candidates are required to exhaust the design space [pstack/skills/architect/SKILL.md:27-39]().
3.  **Agree**: Optional human checkpoint for sign-off if the user explicitly asks for a pause [pstack/skills/architect/SKILL.md:41-49](). For adversarial pressure, `interrogate` can be run on the sketch here [pstack/skills/architect/SKILL.md:41-49]().
4.  **Implement**: Replace `not implemented` bodies with code against the stable sketch [pstack/skills/architect/SKILL.md:51-54](). Deviations are surfaced as signals rather than silently absorbed [pstack/skills/architect/SKILL.md:51-54]().
5.  **Scrap**: If implementation produces repeated friction (e.g., same workaround appearing repeatedly, or types needing escape hatches like `any`), throw out the sketch and redesign from first principles [pstack/skills/architect/SKILL.md:55-76]().

### Design Red Flags and Rationale Templates
Before candidate synthesis, designs are screened against anti-patterns. The resulting output is structured using the standard rationale template covering the problem, usage (caller's view), shape, synthesis decisions, accepted tradeoffs, alternatives considered, open questions, and next implementation steps [pstack/skills/architect/SKILL.md:77-79]().

| Component | Role | Reference / Path |
| :--- | :--- | :--- |
| **Runners** | Generate independent design candidates across multiple models | [pstack/skills/architect/references/runner-prompt.md:1-20]() |
| **Rationale Template** | Standardized output format for problem, usage, shape, tradeoffs | [pstack/skills/architect/references/rationale-template.md:1-35]() |
| **Design Red Flags** | Evaluates structural anti-patterns before code synthesis | [pstack/skills/architect/references/design-red-flags.md:1-57]() |

Sources: [pstack/skills/architect/SKILL.md:1-79](), [pstack/skills/architect/references/runner-prompt.md:1-20](), [pstack/skills/architect/references/rationale-template.md:1-35](), [pstack/skills/architect/references/design-red-flags.md:1-57]()

---

## Investigative and Critical Analysis Skills

These skills provide the primary investigative and critical capabilities for pstack (`how`, `why`, `interrogate`, and `in-your-own-words`).

### How (Explain & Critique)
The `how` skill answers "how does X work?" by producing architectural explanations [pstack/skills/how/SKILL.md:7-11](). It assesses complexity: simple questions spawn a single explainer, while complex questions decompose the problem into 2 to 4 parallel explorer subagents, followed by an explainer agent to synthesize findings [pstack/skills/how/SKILL.md:13-36]().

### Why (Motivation Investigation)
The `why` skill investigates the intent behind code by querying available evidence categories in parallel (Source Control, Issues, Docs, Chat, Observability, Errors, Analytics) [pstack/skills/why/SKILL.md:7-67](). It anchors the investigation in code via `git blame` and `git log` before spawning investigators [pstack/skills/why/SKILL.md:25-28]().

### Interrogate (Adversarial Review)
`interrogate` is a multi-model adversarial review process. It spawns independent reviewers to break a change or design, requiring every finding to be proven by an execution run [pstack/skills/interrogate/SKILL.md:7-12]().

### System Architecture: Natural Language Space to Code Entity Space (Analysis & Review)
The following diagram bridges natural language analytical queries to concrete subagent files and prompts.

```mermaid
graph TD
    UserPrompt[""UserNaturalLanguagePrompt""] --> LeadAgent[""LeadAgentOrchestrator""]
    
    subgraph NaturalLanguageSpace[""NaturalLanguageSpace""]
        UserPrompt
        ComplexQuestion[""HowDoesXWork""]
        AdversarialReview[""ReviewMyCodeChanges""]
    end
    
    subgraph CodeEntitySpace[""CodeEntitySpace""]
        HowSkill[""pstack/skills/how/SKILL.md""]
        WhySkill[""pstack/skills/why/SKILL.md""]
        InterrogateSkill[""pstack/skills/interrogate/SKILL.md""]
        ExplainerPrompt[""pstack/skills/how/references/explainer-prompt.md""]
        ReviewerPrompt[""pstack/skills/interrogate/references/reviewer-prompt.md""]
    end

    LeadAgent -->|Triggers| HowSkill
    LeadAgent -->|Triggers| WhySkill
    LeadAgent -->|Triggers| InterrogateSkill
    
    HowSkill -->|Loads| ExplainerPrompt
    InterrogateSkill -->|Spawns| ReviewerPrompt
```
*Figure 1: Analytical Skills Bridge from Natural Language to Code Entities.*

Sources: [pstack/skills/how/SKILL.md:1-36](), [pstack/skills/why/SKILL.md:1-74](), [pstack/skills/interrogate/SKILL.md:1-31]()

---

## Execution and Orchestration Engines (`arena`, `swarm`, `figure-it-out`)

### Arena
`arena` fans out $N$ parallel candidate attempts at a task, picks a base, and grafts the strongest parts of the losers into it [pstack/skills/arena/SKILL.md:7-10]().
*   **Phase A (Frame)**: Derives evaluation rubrics and selects runner models from `~/.cursor/rules/pstack-models.mdc` [pstack/skills/arena/SKILL.md:11-19]().
*   **Phase B (Fan out)**: Launches candidates in parallel worktrees [pstack/skills/arena/SKILL.md:21-25]().
*   **Phase C (Cross-judge)**: Uses an independent model family to score criteria and recommend a base [pstack/skills/arena/SKILL.md:27-29]().
*   **Phase D-F (Pick, Graft, Verify)**: Selects the winning base, manually folds in valuable ideas from losing candidates, and verifies the output [pstack/skills/arena/SKILL.md:31-48]().

### Swarm
`swarm` fans out $N$ parallel workers to cover slices or race identical briefs, aggregating results into a unified report [pstack/skills/swarm/SKILL.md:7-17](). Workers execute via `subagent_type: generalPurpose` and `environment: "cloud"` [pstack/skills/swarm/SKILL.md:25-28]().

### Figure-it-out
A meta-playbook used when a task matches no narrower playbook. It structures custom execution phases, defining falsifiable completion predicates and sequencing riskiest unknowns first [pstack/skills/figure-it-out/SKILL.md:1-12]().

Sources: [pstack/skills/arena/SKILL.md:1-48](), [pstack/skills/swarm/SKILL.md:1-41](), [pstack/skills/figure-it-out/SKILL.md:1-52]()

---

## Audit, Memory, and Reflection (`reflect`, `show-me-your-work`, `recall`)

### Reflect (Skill Self-Mutation)
The `reflect` skill mines active conversation transcripts under `agent-transcripts/` using three parallel review lenses (Judgment, Tooling, Divergent) and routes durable learnings into skill edits [pstack/skills/reflect/SKILL.md:7-51]().

### Show-me-your-work (Audit Trail)
This skill maintains a reviewable decision log in TSV format (`ts`, `phase`, `decision`, `why`, `evidence`, `result`) for unattended or long-running tasks [pstack/skills/show-me-your-work/SKILL.md:7-23](). It utilizes `scripts/log.sh` for safe appending and sanitization [pstack/skills/show-me-your-work/scripts/log.sh:1-42]().

### Audit Trail System Architecture: Natural Language Space to Code Entity Space
The following diagram links audit logs and transcripts to script implementations and verification paths.

```mermaid
graph LR
    subgraph NaturalLanguageSpace[""NaturalLanguageSpace""]
        PlainDecision[""PlaintextDecisionAndWhy""]
        EvidencePointer[""EvidencePointerCommitOrFile""]
        PredicateResult[""PredicateResultTestsGreen""]
    end

    subgraph CodeEntitySpace[""CodeEntitySpace""]
        LogScript[""pstack/skills/show-me-your-work/scripts/log.sh""]
        Template[""pstack/skills/show-me-your-work/references/decision-log-template.tsv""]
        AuditFile[""decisions.tsvWorkingAuditTrail""]
        TranscriptDir[""agentTranscriptsDir""]
    end

    PlainDecision -->|Appended via| LogScript
    EvidencePointer -->|Appended via| LogScript
    PredicateResult -->|Appended via| LogScript
    Template -->|Initializes| AuditFile
    LogScript -->|Writes Row| AuditFile
    AuditFile -->|Audited Against| TranscriptDir
```
*Figure 2: Audit and Reflection Bridge from Natural Language Decision Logs to Execution Scripts.*

Sources: [pstack/skills/reflect/SKILL.md:1-69](), [pstack/skills/show-me-your-work/SKILL.md:1-82](), [pstack/skills/show-me-your-work/scripts/log.sh:1-42]()

---

## Verification, Quality, and Correctness Skills

pstack includes specialized verification workflows and quality enforcers:

*   **Blast Radius (`blast-radius`)**: Identifies what a change breaks downstream before shipping [pstack/skills/blast-radius/SKILL.md:1-50]().
*   **Correct (`correct`)**: Eliminates recurring agent mistakes by targeting root causes across structural boundaries [pstack/skills/correct/SKILL.md:1-32]().
*   **Sharpen (`sharpen`)**: Refines implementation edges and tightens verification constraints.
*   **No Comments (`no-comments`)**: Strips unnecessary or redundant comments before review [pstack/skills/no-comments/SKILL.md:1-20]().
*   **Test-Driven Development (`tdd`)**: Enforces writing failing tests before implementation code [pstack/skills/tdd/SKILL.md:1-10]().

Sources: [pstack/skills/blast-radius/SKILL.md:1-50](), [pstack/skills/correct/SKILL.md:1-32](), [pstack/skills/no-comments/SKILL.md:1-20](), [pstack/skills/tdd/SKILL.md:1-10]()

---

## Code Quality, Style, and Utility Skills

*   **TypeScript Best Practices (`typescript-best-practices`)**: Enforces strict typing rules including discriminated unions, branded types, constructive modeling, avoiding `as` casts, and boundary schema validation [pstack/skills/typescript-best-practices/SKILL.md:1-31]().
*   **Unslop (`unslop`)**: Systematically strips AI-speak, superficial `-ing` phrases, and sycophantic phrasing from prose surfaces.
*   **Setup-Pstack (`setup-pstack`)**: Configures model overrides and reasoning budgets per role by writing `~/.cursor/rules/pstack-models.mdc` [pstack/skills/setup-pstack/SKILL.md:1-78]().
*   **Technical Writing (`technical-writing`)**: Enforces high-signal documentation standards for RFCs, readmes, and design docs.
*   **Teach, Automate-Me, and Make Bot UI (`teach`, `automate-me`, `make-bot-ui`)**: Utility skills for generating learning paths, recurring automation tasks, and user interface elements for bots.

Sources: [pstack/skills/typescript-best-practices/SKILL.md:1-31](), [pstack/skills/setup-pstack/SKILL.md:1-78]()

---

