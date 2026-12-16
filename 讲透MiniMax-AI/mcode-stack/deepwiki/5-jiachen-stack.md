<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mcode-stack · page 5 Jiachen Stack · fetched 2026-12-14 -->

# Jiachen Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/jiachen/.claude-plugin/plugin.json](stacks/jiachen/.claude-plugin/plugin.json)
- [stacks/jiachen/.codex-plugin/plugin.json](stacks/jiachen/.codex-plugin/plugin.json)
- [stacks/jiachen/.minimax-plugin/plugin.json](stacks/jiachen/.minimax-plugin/plugin.json)
- [stacks/jiachen/README.md](stacks/jiachen/README.md)
- [stacks/jiachen/WORKFLOW.md](stacks/jiachen/WORKFLOW.md)
- [stacks/jiachen/icon.png](stacks/jiachen/icon.png)
- [stacks/jiachen/skills/lifting-loops/.gitignore](stacks/jiachen/skills/lifting-loops/.gitignore)
- [stacks/jiachen/skills/lifting-loops/SKILL.md](stacks/jiachen/skills/lifting-loops/SKILL.md)
- [stacks/jiachen/skills/lifting-loops/references/ledger.md](stacks/jiachen/skills/lifting-loops/references/ledger.md)

</details>



The `jiachen` stack is an engineering productivity and content-generation stack maintained by Jiachen from the MiniMax Code team [stacks/jiachen/README.md:3-7](). It bridges the gap between repetitive agent-human interactions and automated workflows, featuring tools to systematically eliminate manual intervention loops and a pipeline for generating high-quality technical content and vertical videos [stacks/jiachen/README.md:3-5](). 

For full installation commands across Claude Code, Codex, and MiniMax Code, see the stack README [stacks/jiachen/README.md:7-38]().

Sources: [stacks/jiachen/README.md:1-38]()

---

## Plugin Manifests and Cross-Runtime Architecture

The stack is packaged for distribution across multiple agent runtimes using dedicated plugin manifests. It registers two primary skills: `lifting-loops` and `making-content` [stacks/jiachen/.minimax-plugin/plugin.json:1-21]().

```mermaid
graph TD
    sub5[""JiachenStack""] --> Minimax[""MiniMaxPlugin""]
    sub5 --> Claude[""ClaudePlugin""]
    sub5 --> Codex[""CodexPlugin""]

    Minimax --> MinimaxJson[""stacks/jiachen/.minimax-plugin/plugin.json""]
    Claude --> ClaudeJson[""stacks/jiachen/.claude-plugin/plugin.json""]
    Codex --> CodexJson[""stacks/jiachen/.codex-plugin/plugin.json""]

    MinimaxJson --> SkillsReg[""skills/lifting-loops/SKILL.md & skills/making-content/SKILL.md""]
```
*Figure 1: Cross-runtime plugin manifest architecture mapping natural language interaction entry points to concrete skill code entities.*

Sources: [stacks/jiachen/.minimax-plugin/plugin.json:1-21](), [stacks/jiachen/.claude-plugin/plugin.json:1-11](), [stacks/jiachen/.codex-plugin/plugin.json:1-25]()

---

## Workflow Philosophy and Daily Integration

The operational philosophy of the stack is documented in `WORKFLOW.md`, detailing how engineering tasks are structured—from planning before touching code to automated loop lifting [stacks/jiachen/WORKFLOW.md:1-56]().

```mermaid
graph TD
    TaskStart[""EngineeringTask""] --> PlanPass[""PlanFirstThenDecide""]
    PlanPass --> Repro[""ReproduceBeforeFixing""]
    Repro --> Delivery[""DeliveredMeansReadyToMerge""]
    Delivery --> LoopReview[""LiftingLoopsSession""]
    LoopReview --> ArtifactCreation[""NewSkillOrScript""]
```
*Figure 2: Daily engineering workflow transitioning from task planning to loop detection and automated artifact generation.*

Sources: [stacks/jiachen/WORKFLOW.md:1-56]()

---

## 5.1 lifting-loops Skill

The `lifting-loops` skill detects instances where human operators act as manual steps for agents (e.g., retrying, judging output, approving, carrying context, or starting tasks by hand) and turns them into durable automated fixes [stacks/jiachen/skills/lifting-loops/SKILL.md:1-4](). It operates across session, batch, and apply modes, maintaining a gitignored ledger under a private directory [stacks/jiachen/skills/lifting-loops/references/ledger.md:1-16]().

For detailed coverage of ledger formats, role classifications (Retry, Judge, Approve, Carry, Trigger, Stand in), scheduling configurations, and the `digest.py` scanning script, see [lifting-loops Skill](#5.1).

Sources: [stacks/jiachen/skills/lifting-loops/SKILL.md:1-40](), [stacks/jiachen/skills/lifting-loops/references/ledger.md:1-20]()

---

## 5.2 making-content Pipeline

The `making-content` skill handles text rewriting to remove AI phrasing styles, generates Xiaohongshu (小红书) image posts from scratch, and compiles material into 60–180 second vertical videos complete with real sources, text-to-speech voiceovers, and captions [stacks/jiachen/README.md:42-45]().

For detailed specifications on the underlying Python scripts (`render.py`, `capture.py`, `timeline.py`, `tts.py`, `lint.py`, `fetch_assets.py`, `compositor.html`), text-density lint rules, and evaluation templates, see [making-content Pipeline](#5.2).

Sources: [stacks/jiachen/README.md:39-55](), [stacks/jiachen/skills/making-content/SKILL.md:1-10]()

---

