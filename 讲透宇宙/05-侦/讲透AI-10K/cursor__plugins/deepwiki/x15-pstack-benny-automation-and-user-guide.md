<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page pstack Benny Automation and User Guide · fetched 2026-11-19 -->

# pstack Benny Automation and User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/pstack/claude-code/README.md](harness/pstack/claude-code/README.md)
- [harness/pstack/claude-code/docs/guide/10-recipes-and-pitfalls.md](harness/pstack/claude-code/docs/guide/10-recipes-and-pitfalls.md)
- [harness/pstack/claude-code/skills/ketchup-video/SKILL.md](harness/pstack/claude-code/skills/ketchup-video/SKILL.md)
- [harness/pstack/claude-code/skills/ketchup/SKILL.md](harness/pstack/claude-code/skills/ketchup/SKILL.md)
- [harness/pstack/claude-code/skills/poteto-help/SKILL.md](harness/pstack/claude-code/skills/poteto-help/SKILL.md)
- [harness/pstack/claude-code/skills/poteto-help/references/recipes.md](harness/pstack/claude-code/skills/poteto-help/references/recipes.md)
- [pstack/README.md](pstack/README.md)
- [pstack/docs/guide/01-setup.md](pstack/docs/guide/01-setup.md)
- [pstack/docs/guide/02-poteto-mode.md](pstack/docs/guide/02-poteto-mode.md)
- [pstack/docs/guide/03-understand.md](pstack/docs/guide/03-understand.md)
- [pstack/docs/guide/04-design.md](pstack/docs/guide/04-design.md)
- [pstack/docs/guide/05-build-and-clean.md](pstack/docs/guide/05-build-and-clean.md)
- [pstack/docs/guide/06-verify-and-ship.md](pstack/docs/guide/06-verify-and-ship.md)
- [pstack/docs/guide/08-principles.md](pstack/docs/guide/08-principles.md)
- [pstack/docs/guide/09-make-it-yours.md](pstack/docs/guide/09-make-it-yours.md)
- [pstack/docs/guide/10-recipes-and-pitfalls.md](pstack/docs/guide/10-recipes-and-pitfalls.md)
- [pstack/docs/guide/README.md](pstack/docs/guide/README.md)
- [pstack/skills/ketchup-video/SKILL.md](pstack/skills/ketchup-video/SKILL.md)
- [pstack/skills/ketchup/SKILL.md](pstack/skills/ketchup/SKILL.md)
- [pstack/skills/poteto-help/SKILL.md](pstack/skills/poteto-help/SKILL.md)
- [pstack/skills/poteto-help/references/recipes.md](pstack/skills/poteto-help/references/recipes.md)

</details>



This page documents the **Benny automation system** within pstack—a specialized subsystem for Slack-driven issue triage and autonomous reproduction-and-fix workflows—and the **pstack User Guide**, a ten-chapter operational framework for agentic software development, alongside poteto-help recipes and prompting references.

---

## 1. Benny Automation Architecture and Implementation

Benny bridges external triggers (such as Slack issue reports) with autonomous engineering pipelines. It handles issue classification, deduplication, cause tracing, and controlled reproduction-and-fix loops while enforcing strict safety boundaries, adapter interfaces, and configuration rules [pstack/automations/benny/README.md:1-23]().

### 1.1 Triage and Reproduction Pipeline

The automation relies on two primary skills: `triage-issue-reports` and `reproduce-and-fix-issues`. The triage skill acts as the entry point for Slack triggers, freezing source coordinates (`SOURCE_THREAD_TS`) to prevent message drift and thread fragmentation [pstack/automations/benny/skills/triage-issue-reports/SKILL.md:13-43]().

The following diagram bridges natural language Slack interactions to the concrete code entities and scripts executing the pipeline.

```mermaid
graph TD
    SlackTrigger["Slack User Trigger"] --> TriageSkill["pstack/automations/benny/skills/triage-issue-reports/SKILL.md"]
    TriageSkill --> FreezeCoords["Freeze SOURCE_THREAD_TS"]
    FreezeCoords --> TraceCause["Trace Cause & Inspect Attachments"]
    TraceCause --> Classify["Classify Report & Dedupe"]
    Classify --> FixSkill["pstack/automations/benny/skills/reproduce-and-fix-issues/SKILL.md"]
    FixSkill --> ControlAdapter["pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md"]
    ControlAdapter --> FeatureMap["pstack/automations/benny/skills/reproduce-and-fix-issues/references/feature-map.example.md"]
    FeatureMap --> PostVerdict["Post Slack Thread Verdict & Tracker Issue"]
```
Sources: [pstack/automations/benny/README.md:1-23](), [pstack/automations/benny/skills/triage-issue-reports/SKILL.md:13-66](), [pstack/automations/benny/skills/reproduce-and-fix-issues/SKILL.md:1-20]()

### 1.2 Configuration, Feature Maps, and Control Adapters

Benny relies on explicit configuration schemas and strict adapter contracts to interact safely with host applications.

| System Component | File Path / Code Entity | Role and Responsibilities |
|:---|:---|:---|
| **Benny Setup** | `pstack/automations/benny/skills/setup-benny/SKILL.md` | Configures environment, Slack API scopes, tracker credentials, and routing rules [pstack/automations/benny/skills/setup-benny/SKILL.md:1-20]() |
| **Configuration** | `pstack/automations/benny/README.md` (referencing `configuration.example.yaml`) | Defines Slack channels, issue tracker IDs, and routing maps [pstack/automations/benny/README.md:21-21]() |
| **Control Adapter** | `pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md` | Enforces a strict contract for app launch, UI driving, state inspection, screenshots, and cleanup [pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md:11-126]() |
| **Feature Map** | `pstack/automations/benny/skills/reproduce-and-fix-issues/references/feature-map.example.md` | Indexes app behavior and expected proofs for verification [pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md:7-8]() |

*   **Safety & Fail-Closed Behavior**: Reproduction and fix workflows must fail closed if the control adapter or feature map is incomplete or fails its pre-flight checks [pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md:9-10]().
*   **Verification Gates**: Before automation runs are enabled, the environment must clear a setup verification check (capturing screenshots and recording clips via `control-adapter.md`) [pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md:157-169]().

Sources: [pstack/automations/benny/README.md:1-23](), [pstack/automations/benny/skills/setup-benny/SKILL.md:1-20](), [pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md:1-169]()

---

## 2. pstack Ten-Chapter User Guide Overview

The pstack User Guide provides a ten-chapter operational framework for agentic software development, moving engineers from basic setup to autonomous overnight execution [pstack/docs/guide/README.md:1-18]().

### 2.1 Core Workflow and Routing (Chapters 1–4)

The following diagram bridges natural language prompt inputs to the underlying pstack setup and routing code entities.

```mermaid
graph LR
    UserPrompt["Natural Language Prompt"] --> GuideRoot["pstack/docs/guide/README.md"]
    GuideRoot --> Setup["pstack/docs/guide/01-setup.md (pstack/skills/setup-pstack/SKILL.md)"]
    GuideRoot --> Route["pstack/docs/guide/02-poteto-mode.md (pstack/skills/poteto-mode/SKILL.md)"]
    GuideRoot --> Understand["pstack/docs/guide/03-understand.md (pstack/skills/how, why, teach)"]
    GuideRoot --> Design["pstack/docs/guide/04-design.md (pstack/skills/architect, arena)"]
```
Sources: [pstack/docs/guide/README.md:1-18](), [pstack/docs/guide/01-setup.md:1-28](), [pstack/docs/guide/02-poteto-mode.md:1-29](), [pstack/docs/guide/03-understand.md:1-35](), [pstack/docs/guide/04-design.md:1-30]()

*   **Chapter 1 (Setup)**: Installs pstack via `/add-plugin pstack` and configures model reasoning budgets and roles using [`pstack/skills/setup-pstack/SKILL.md`](), writing `~/.cursor/rules/pstack-models.mdc` [pstack/docs/guide/01-setup.md:7-24]().
*   **Chapter 2 (Routing)**: Routes goals through [`pstack/skills/poteto-mode/SKILL.md`](), matching natural language prompts to one of 23 playbooks while maintaining task context [pstack/docs/guide/02-poteto-mode.md:3-29]().
*   **Chapter 3 (Understanding Code)**: Employs read-only investigations, `/how` (runtime tracing), `/why` (history and MCP queries), and `/teach` before touching code [pstack/docs/guide/03-understand.md:5-43]().
*   **Chapter 4 (Design)**: Establishes boundaries via `/architect`, fans out parallel proposals with `/arena`, and challenges designs with `/interrogate` before implementation locks in [pstack/docs/guide/04-design.md:3-69]().

Sources: [pstack/docs/guide/01-setup.md:1-39](), [pstack/docs/guide/02-poteto-mode.md:1-85](), [pstack/docs/guide/03-understand.md:1-44](), [pstack/docs/guide/04-design.md:1-71]()

### 2.2 Execution and Verification (Chapters 5–6)

*   **Chapter 5 (Build and Clean)**: Executes build playbooks, enforces TDD with `/tdd`, slashes slop with `/deslop` and `/unslop`, and strips narrating comments using `/no-comments` [pstack/docs/guide/05-build-and-clean.md:1-78]().
*   **Chapter 6 (Verify and Ship)**: Enforces the "Prove It Works" principle. Uses [`pstack/skills/create-verification-skill/SKILL.md`]Bloom to generate project-local test harnesses (`verify-<app>`), vets metrics with [`pstack/skills/benchmark-checklist/SKILL.md`](), and drives PRs to merge [pstack/docs/guide/06-verify-and-ship.md:1-62]().

Sources: [pstack/docs/guide/05-build-and-clean.md:1-79](), [pstack/docs/guide/06-verify-and-ship.md:1-75]()

### 2.3 Advanced Operations and Adaptation (Chapters 7–10)

*   **Chapter 7 (Overnight Runs)**: Establishes the Overnight Contract (checkable finish condition, isolated worktree, and decision logs via `/show-me-your-work` tracking rows in `decisions.tsv`) to safely run tasks while away [pstack/docs/guide/07-overnight.md:1-60](). Scaled via `Autopilot-full`, `Autopilot-stack`, and `Orchestrate` playbooks [pstack/docs/guide/07-overnight.md:72-88]().
*   **Chapter 8 (Principles Steering)**: Directs agents mid-task by citing any of the 24 principles (e.g., `Laziness Protocol`, `Subtract Before You Add`, `Prove It Works`) [pstack/docs/guide/08-principles.md:1-68]().
*   **Chapter 9 (Make It Yours)**: Customizes workflows via `/automate-me` (mining history to build a personal mode), `/reflect` (capturing session lessons), `/correct` (fixing repeat mistakes in the repo structure), and blind evaluation via the `Eval playbook` [pstack/docs/guide/09-make-it-yours.md:1-90]().
*   **Chapter 10 (Recipes and Pitfalls)**: Collects proven prompt snippets and highlights common pitfalls (such as enumerating skills in prompts or trusting unvetted numbers) [pstack/docs/guide/10-recipes-and-pitfalls.md:1-150]().

Sources: [pstack/docs/guide/07-overnight.md:1-102](), [pstack/docs/guide/08-principles.md:1-70](), [pstack/docs/guide/09-make-it-yours.md:1-95](), [pstack/docs/guide/10-recipes-and-pitfalls.md:1-156]()

---

## 3. Poteto-Help Recipes and Prompting References

When engineers are unsure which skill or playbook fits a task, pstack provides the [`pstack/skills/poteto-help/SKILL.md`] skill [pstack/docs/guide/README.md:20-26](). Typing `/poteto-help` with a question returns an explanatory answer, a ready-to-send prompt, and links to the underlying source documentation without executing actions automatically [pstack/docs/guide/README.md:26-26]().

Common prompt recipes categorized by phase include:
*   **Understanding**: `/poteto-help which skill should i use to review this branch?` or `/poteto-mode investigate why <symptom>. give me what we know, what data you used, and your best hypotheses. don't change any code yet.` [pstack/docs/guide/README.md:23-23](), [pstack/skills/poteto-help/references/recipes.md:8-8]()
*   **Building**: `/poteto-mode <symptom>. repro first, then fix and verify.` or `/poteto-mode add <behavior>. <current output> stays byte-identical. verify both.` [pstack/skills/poteto-help/references/recipes.md:16-19]()
*   **Designing**: `/poteto-mode we need <feature>. /architect it first, and answer open questions with prototypes. let me review before proceeding.` [pstack/skills/poteto-help/references/recipes.md:26-26]()
*   **Reviewing**: `/interrogate the whole branch, but skeptically. don't change anything yet. no nitpicks unless it's a real bug or regression.` [pstack/skills/poteto-help/references/recipes.md:34-34]()

Sources: [pstack/docs/guide/README.md:20-26](), [pstack/skills/poteto-help/references/recipes.md:1-47]()

---

