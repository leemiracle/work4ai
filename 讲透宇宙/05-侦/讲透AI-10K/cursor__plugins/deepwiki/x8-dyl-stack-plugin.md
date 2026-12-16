<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page Dyl Stack Plugin · fetched 2026-11-19 -->

# Dyl Stack Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cursor-team-kit/.cursor-plugin/plugin.json](cursor-team-kit/.cursor-plugin/plugin.json)
- [cursor-team-kit/README.md](cursor-team-kit/README.md)
- [cursor-team-kit/agents/ci-watcher.md](cursor-team-kit/agents/ci-watcher.md)
- [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md](cursor-team-kit/agents/thermo-nuclear-code-quality-review.md)
- [cursor-team-kit/skills/control-cli/SKILL.md](cursor-team-kit/skills/control-cli/SKILL.md)
- [cursor-team-kit/skills/control-ui/SKILL.md](cursor-team-kit/skills/control-ui/SKILL.md)
- [cursor-team-kit/skills/fix-ci/SKILL.md](cursor-team-kit/skills/fix-ci/SKILL.md)
- [cursor-team-kit/skills/get-pr-comments/SKILL.md](cursor-team-kit/skills/get-pr-comments/SKILL.md)
- [cursor-team-kit/skills/loop-on-ci/SKILL.md](cursor-team-kit/skills/loop-on-ci/SKILL.md)
- [cursor-team-kit/skills/review-and-ship/SKILL.md](cursor-team-kit/skills/review-and-ship/SKILL.md)
- [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md](cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md)
- [cursor-team-kit/skills/verify-this/SKILL.md](cursor-team-kit/skills/verify-this/SKILL.md)
- [cursor-team-kit/skills/what-did-i-get-done/SKILL.md](cursor-team-kit/skills/what-did-i-get-done/SKILL.md)

</details>



## Purpose and Scope

The `dyl-stack` plugin provides a personal agent workflow style layered on top of the rigorous execution foundations established by `pstack`, `cursor-team-kit`, and `thermos`. It extends core orchestration mechanics with specialized developer workflows, strict root-cause analysis gates, visual design integration via Figma, paste-ready code review tooling, and automated PR hardening. This page documents the architecture, component behaviors, dependency structures, and execution flows of the `dyl-stack` plugin within the Cursor plugins marketplace.

Sources: [`pstack/.cursor-plugin/plugin.json:1-31`()](pstack/.cursor-plugin/plugin.json:1-31), [`cursor-team-kit/README.md:1-53`()](cursor-team-kit/README.md:1-53)

---

## Architectural Dependencies and Foundation

`dyl-stack` depends directly on three foundational plugin systems in the repository:
1. **`pstack`**: Supplies the core agent execution modes (`/poteto-mode`), multi-model review panels (`/interrogate`), structural reflection (`/reflect`), and architectural design flows (`/architect`) [pstack/skills/poteto-mode/SKILL.md:1-37](), [pstack/skills/interrogate/SKILL.md:1-31](), [pstack/skills/reflect/SKILL.md:1-50](), [pstack/skills/architect/SKILL.md:1-30]().
2. **`cursor-team-kit`**: Supplies team control surfaces (`control-cli`, `control-ui`), compiler verification (`check-compiler-errors`), and slop removal (`deslop`) [cursor-team-kit/README.md:1-35]().
3. **`thermos`**: Supplies high-strictness code quality reviews and parallel subagent safety auditing [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-23]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    A["User Request / Task"] --> B["dyl-mode Orchestrator"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    B --> C["poteto-mode SKILL.md"]
    B --> D["deslop SKILL.md"]
    B --> E["dyl-agent Subagent"]
    C --> F["interrogate SKILL.md"]
    D --> G["check-compiler-errors"]
    end

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
*Figure 1: Bridging Natural Language Space to Code Entity Space for Plugin Dependencies*

Sources: [`pstack/.cursor-plugin/plugin.json:1-31`()](pstack/.cursor-plugin/plugin.json:1-31), [`cursor-team-kit/README.md:1-35`()](cursor-team-kit/README.md:1-35), [`cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-24`()](cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-24)

---

## Core Components

### `dyl-mode`
`dyl-mode` is the primary orchestrator skill of the stack. It enforces strict root-cause gating, execution under **The Algorithm**, merge validation gates, and live UI proof verification. It intercepts non-trivial tasks and routes them through deterministic validation steps before allowing commits or PR submissions [cursor-team-kit/skills/verify-this/SKILL.md:1-58]().

### `dyl-review`
`dyl-review` generates paste-ready code review comments structured with clear `🟢` (approve/minor), `🟡` (consider), and `🔴` (blocker/act on) verdicts. It enforces pragmatic evaluation matching lead judgment frameworks found in upstream review skills [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:71-88]().

### `dyl-ready-pr`
`dyl-ready-pr` performs deep code inspections to push an in-flight branch to merge-ready status. It checks compilation errors, applies slop reduction, verifies test suites, and cleans up commit histories [cursor-team-kit/skills/review-and-ship/SKILL.md:1-20]().

### `build-figma`
`build-figma` manages visual intake by consuming Figma node IDs, mapping design system tokens to code components, and invoking a visual judge subagent to ensure pixel-exact UI equivalence [cursor-team-kit/skills/control-ui/SKILL.md:1-30]().

### `principle-the-algorithm`
`principle-the-algorithm` is a core rule definition enforcing iterative elimination of hypotheses. It mandates that agents prove or disprove root causes before writing remediation code, preventing trial-and-error code churn [cursor-team-kit/skills/verify-this/SKILL.md:18-27]().

### `dyl-agent`
`dyl-agent` is the specialized subagent runtime spawned by `dyl-stack` components. It operates with custom system prompts tuned for high-rigor refactoring, rigorous test verification, and strict adherence to domain models [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-23]().

Sources: [`cursor-team-kit/skills/verify-this/SKILL.md:1-58`()](cursor-team-kit/skills/verify-this/SKILL.md:1-58), [`cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-24`()](cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-24)

---

## Execution Flow and Gating Architecture

The following data flow outlines how tasks transition from natural language prompts through `dyl-stack` gates, leveraging `pstack` and `cursor-team-kit` routines.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    IN["/dyl-mode Feature Request"] --> P1["1. Parse Intent & Domain Model"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    P1 --> S1["architect SKILL.md"]
    S1 --> S2["build-figma Node Intake"]
    S2 --> S3["check-compiler-errors"]
    S3 --> S4["dyl-ready-pr Verification"]
    S4 --> OUT["Merge-Ready PR & Live UI Proof"]
    end

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
*Figure 2: Execution Flow from Natural Language Prompt to Merge-Ready Artifact*

Sources: [`cursor-team-kit/README.md:25-35`()](cursor-team-kit/README.md:25-35), [`cursor-team-kit/skills/review-and-ship/SKILL.md:1-20`()](cursor-team-kit/skills/review-and-ship/SKILL.md:1-20)

---

## Component Integration Reference

| Component | Type | Primary Dependency | Role & Execution Target |
|---|---|---|---|
| `dyl-mode` | Skill (Mode) | `pstack/poteto-mode` [pstack/skills/poteto-mode/SKILL.md:1-10]() | Root-cause gating, execution algorithm enforcement, and live UI proof verification |
| `dyl-review` | Skill | `pstack/interrogate` [pstack/skills/interrogate/SKILL.md:1-10]() | Generates structured review comments with `🟢`/`🟡`/`🔴` verdicts |
| `dyl-ready-pr` | Skill | `cursor-team-kit/review-and-ship` [cursor-team-kit/README.md:15-20]() | Deep branch review to achieve merge-ready status |
| `build-figma` | Skill | `pstack/arena` [pstack/skills/arena/SKILL.md:1-10]() | Figma node intake, token mapping, and visual judge validation |
| `principle-the-algorithm` | Rule / Principle | `pstack` core principles [pstack/skills/poteto-mode/SKILL.md:38-55]() | Enforces systematic hypothesis testing over trial-and-error |
| `dyl-agent` | Subagent | `pstack` subagent runtime [pstack/skills/poteto-mode/SKILL.md:50-60]() | Executes specialized tasks under strict architectural constraints |

Sources: [`cursor-team-kit/README.md:15-35`()](cursor-team-kit/README.md:15-35), [`cursor-team-kit/skills/review-and-ship/SKILL.md:1-20`()](cursor-team-kit/skills/review-and-ship/SKILL.md:1-20)

---

