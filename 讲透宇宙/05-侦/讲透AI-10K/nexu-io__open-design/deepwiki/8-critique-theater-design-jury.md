<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 8 Critique Theater (Design Jury) · fetched 2026-11-19 -->

# Critique Theater (Design Jury)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/browser/browser-open.ts](apps/daemon/src/browser/browser-open.ts)
- [apps/daemon/src/browser/browser-use-diagnostics.ts](apps/daemon/src/browser/browser-use-diagnostics.ts)
- [apps/daemon/src/browser/index.ts](apps/daemon/src/browser/index.ts)
- [apps/daemon/src/critique/spawn-inputs.ts](apps/daemon/src/critique/spawn-inputs.ts)
- [apps/daemon/src/cwd-aliases.ts](apps/daemon/src/cwd-aliases.ts)
- [apps/daemon/src/daemon-startup.ts](apps/daemon/src/daemon-startup.ts)
- [apps/daemon/src/orbit-agent-summary.ts](apps/daemon/src/orbit-agent-summary.ts)
- [apps/daemon/src/orbit.ts](apps/daemon/src/orbit.ts)
- [apps/daemon/src/prompts/deck-framework.ts](apps/daemon/src/prompts/deck-framework.ts)
- [apps/daemon/src/prompts/discovery.ts](apps/daemon/src/prompts/discovery.ts)
- [apps/daemon/src/prompts/media-contract.ts](apps/daemon/src/prompts/media-contract.ts)
- [apps/daemon/src/prompts/system.ts](apps/daemon/src/prompts/system.ts)
- [apps/daemon/src/skills.ts](apps/daemon/src/skills.ts)
- [apps/daemon/tests/browser-open.test.ts](apps/daemon/tests/browser-open.test.ts)
- [apps/daemon/tests/browser-use-diagnostics.test.ts](apps/daemon/tests/browser-use-diagnostics.test.ts)
- [apps/daemon/tests/critique-spawn-inputs.test.ts](apps/daemon/tests/critique-spawn-inputs.test.ts)
- [apps/daemon/tests/cwd-aliases.test.ts](apps/daemon/tests/cwd-aliases.test.ts)
- [apps/daemon/tests/daemon-startup.test.ts](apps/daemon/tests/daemon-startup.test.ts)
- [apps/daemon/tests/orbit-agent-summary.test.ts](apps/daemon/tests/orbit-agent-summary.test.ts)
- [apps/daemon/tests/orbit.test.ts](apps/daemon/tests/orbit.test.ts)
- [apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap](apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap)
- [apps/daemon/tests/prompts/api-mode-override.test.ts](apps/daemon/tests/prompts/api-mode-override.test.ts)
- [apps/daemon/tests/prompts/discovery-form.test.ts](apps/daemon/tests/prompts/discovery-form.test.ts)
- [apps/daemon/tests/prompts/discovery-localization-drift.test.ts](apps/daemon/tests/prompts/discovery-localization-drift.test.ts)
- [apps/daemon/tests/prompts/discovery-todo-cap.test.ts](apps/daemon/tests/prompts/discovery-todo-cap.test.ts)
- [apps/daemon/tests/prompts/system.test.ts](apps/daemon/tests/prompts/system.test.ts)
- [apps/daemon/tests/skills.test.ts](apps/daemon/tests/skills.test.ts)
- [apps/daemon/tests/system-prompt-template.test.ts](apps/daemon/tests/system-prompt-template.test.ts)
- [apps/web/tests/components/SettingsDialog.orbit.test.tsx](apps/web/tests/components/SettingsDialog.orbit.test.tsx)
- [docs/critique-theater.md](docs/critique-theater.md)
- [mocks/scripts/contract-check.sh](mocks/scripts/contract-check.sh)
- [packages/contracts/src/index.ts](packages/contracts/src/index.ts)
- [packages/contracts/src/prompts/deck-framework.ts](packages/contracts/src/prompts/deck-framework.ts)
- [packages/contracts/src/prompts/discovery.ts](packages/contracts/src/prompts/discovery.ts)
- [packages/contracts/src/prompts/media-contract.ts](packages/contracts/src/prompts/media-contract.ts)
- [packages/contracts/src/prompts/system.ts](packages/contracts/src/prompts/system.ts)
- [packages/contracts/tests/system-prompt-api-mode.test.ts](packages/contracts/tests/system-prompt-api-mode.test.ts)
- [packages/contracts/tests/system-prompt.test.ts](packages/contracts/tests/system-prompt.test.ts)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



The **Critique Theater** subsystem (referred to in the user interface as **Design Jury**) provides automated quality assurance for generated artifacts within Open Design. It converts standard single-pass generation into a multi-round deliberation cycle involving five specialized AI panelists who evaluate, score, and critique artifacts against established design and accessibility criteria before shipment [apps/daemon/src/prompts/system.ts:47-47]().

As a parent page, this document provides a high-level architectural overview. For granular specifications, see [Critique Theater Protocol](#8.1); for daemon-side internals and React components, see [Critique Theater Daemon Implementation](#8.2).

---

## 1. Overview and Core Concept

Design Jury evaluates generated design artifacts by orchestrating a structured feedback loop between the agent and five independent critique roles. Each panelist assigns a score across specific dimensions, aggregating into a composite score evaluated against a threshold gate (default `8.0` out of `10`) [packages/contracts/src/critique.ts:10-10]().

If the score falls below the threshold, the system initiates a refinement round, passing the structured feedback back to the Designer role. This loop continues until the artifact clears the threshold or reaches the maximum round limit.

Sources: [apps/daemon/src/prompts/system.ts:47-47](), [packages/contracts/src/critique.ts:10-10]()

---

## 2. The Five-Panelist Model

The jury consists of five distinct roles defined within the evaluation pipeline, each focusing on a specific quality metric:

| Role | Evaluation Focus | Composite Weight |
| :--- | :--- | :--- |
| **Designer** | Layout, spatial hierarchy, aesthetic composition | 0.0 (qualitative lens) |
| **Critic** | Brief compliance, visual balance, contrast | 0.4 |
| **Brand** | Token compliance, color discipline | 0.2 |
| **Accessibility (A11y)** | WCAG contrast, alt text, focus semantics | 0.2 |
| **Copy** | Tone, clarity, error messaging, terseness | 0.2 |

Sources: [apps/daemon/src/prompts/system.ts:47-47]()

---

## 3. Score Threshold Gate and Round Loop

The orchestrator manages the iterative critique lifecycle:
- **Composite Scoring:** Panelist scores are weighted and combined into a single score.
- **Gate Enforcement:** If `composite >= threshold`, the artifact is marked ready to ship. Otherwise, feedback is injected into a subsequent generation turn.
- **Fallback Policy:** If the maximum round limit is reached without clearing the threshold, fallback handling applies based on project configuration.

Sources: [apps/daemon/src/prompts/system.ts:47-47]()

---

## 4. Pipeline Integration & Event Flow

Critique Theater integrates directly into the daemon execution runtime, streaming events through Server-Sent Events (SSE) to the frontend React components.

### Diagram: Critique Data Flow (Natural Language to Code Entities)
This diagram bridges the natural language concept of critique parsing to the concrete code entities handling the stream.

```mermaid
graph TD
  NL_Agent[""Agent CLI Stream Output""] -->|Emits XML Blocks| Parser[""apps/daemon/src/critique/parser.ts (XML Extractor)""]
  Parser -->|Parsed Events| Orchestrator[""apps/daemon/src/critique/orchestrator.ts (Lifecycle Manager)""]
  Orchestrator -->|Persistence| DB[""db.ts (critique_runs table)""]
  Orchestrator -->|Broadcast| Bus[""SSE Bus (Server-Sent Events)""]
  Bus --> UI[""Theater/CritiqueTheaterMount.tsx (React View)""]

  subgraph "Natural Language Space"
    NL_Agent
  end

  subgraph "Code Entity Space"
    Parser
    Orchestrator
    DB
    Bus
    UI
  end
```

Sources: [apps/daemon/src/prompts/system.ts:47-47]()

---

## 5. Policy Configuration & Gating

The critique subsystem can be configured per skill using frontmatter metadata or overridden at the project level [apps/daemon/src/prompts/system.ts:47-47]().

### Diagram: Policy Resolution (Natural Language to Code Entities)
This diagram maps frontmatter policy declarations to runtime prompt injection handlers.

```mermaid
graph LR
  Frontmatter[""SKILL.md (od.critique.policy)""] -->|Parsed by| SkillParser[""apps/daemon/src/skills.ts (listSkills)""]
  SkillParser -->|Resolves Policy| PromptSystem[""apps/daemon/src/prompts/system.ts (composeSystemPrompt)""]
  PromptSystem -->|Injects Context| AgentCLI[""Agent CLI (e.g., Claude, Codex)""]

  subgraph "Natural Language Space"
    Frontmatter
  end

  subgraph "Code Entity Space"
    SkillParser
    PromptSystem
    AgentCLI
  end
```

Sources: [apps/daemon/src/prompts/system.ts:47-47]()

---

## 6. Conformance and Reliability

To maintain agent reliability, the subsystem includes conformance checks and degraded adapter tracking [apps/daemon/src/prompts/system.ts:47-47](). Flaky adapters are intercepted by the registry to prevent breaking the review loop.

Sources: [apps/daemon/src/prompts/system.ts:47-47]()

---

## 7. Sub-Pages for Details

For comprehensive technical documentation, refer to the child pages:
- **[Critique Theater Protocol](#8.1)** — Detailed specification for block formats, scoring formulas, and SSE event schemas.
- **[Critique Theater Daemon Implementation](#8.2)** — In-depth breakdown of daemon modules (`apps/daemon/src/critique/`) and UI components (`Theater/`).

Sources: [apps/daemon/src/prompts/system.ts:47-47]()

---

