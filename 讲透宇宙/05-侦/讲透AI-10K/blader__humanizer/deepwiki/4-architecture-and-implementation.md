<!-- source: DeepWiki mcp.deepwiki.com · repo blader/humanizer · page 4 Architecture and Implementation · fetched 2026-11-19 -->

# Architecture and Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [SKILL.md](SKILL.md)

</details>



This page documents the technical architecture of the Humanizer system, explaining how the skill is structured and executed across different agent runtimes. The system relies on `SKILL.md` as the core behavioral specification, a disciplined four-step editing workflow, and a manifest layer that exposes the skill to diverse agent environments.

For detailed breakdowns of specific architectural components, refer to the following child pages:
- **SKILL.md Structure**: [SKILL.md Structure](#4.1) — YAML metadata, word budget constraints, and pattern organization.
- **Editing Workflow**: [Editing Workflow](#4.2) — The four-step pipeline, fact preservation, and mode-specific output contracts.
- **Plugin Manifests and Agent Integration**: [Plugin Manifests and Agent Integration](#4.3) — Host discovery files, root-loading conventions, and metadata parity.
- **Voice Matching and Safety Boundaries**: [Voice Matching and Safety Boundaries](#4.4) — Sample overrides, stylistic adaptation, and instruction-boundary guards.

---

## Core Architecture and Runtime Integration

The Humanizer repository operates without a build step, using `SKILL.md` as the single source of truth consumed directly by agent runtimes through various platform-specific manifest files.

```mermaid
graph TB
    subgraph "Source Artifact"
        SKILL["SKILL.md<br/>(Behavioral Spec)"]
    end

    subgraph "Manifest Layer"
        ClaudePlugin[".claude-plugin/plugin.json"]
        CursorPlugin[".cursor-plugin/plugin.json"]
        PiPkg["package.json (pi.skills)"]
        OpenAIConfig["agents/openai.yaml"]
    end

    subgraph "Validation Layer"
        Validator["scripts/validate-package.py"]
    end

    subgraph "Agent Runtimes"
        Claude["Claude Code / Claude.ai"]
        Cursor["Cursor IDE"]
        Pi["Pi Agent"]
        OpenAI["OpenAI-Compatible Agents"]
    end

    SKILL -->|"Loaded by"| ClaudePlugin
    SKILL -->|"Loaded by"| CursorPlugin
    SKILL -->|"Loaded by"| PiPkg
    SKILL -->|"Referenced by"| OpenAIConfig

    Validator -->|"Verifies sync & structure"| SKILL
    Validator -->|"Verifies manifests"| ClaudePlugin

    ClaudePlugin -->|"Exposes"| Claude
    CursorPlugin -->|"Exposes"| Cursor
    PiPkg -->|"Exposes"| Pi
    OpenAIConfig -->|"Exposes"| OpenAI

    style SKILL stroke-width:3px
```

**Sources:** [AGENTS.md:5-22](), [SKILL.md:1-12]()

---

## High-Level Execution Pipeline

When invoked, the skill processes text through a structured execution pipeline that transitions raw input text through pattern detection, drafting, verification, and output formatting based on the selected operating mode.

```mermaid
graph TB
    Input["Input Text / File / Prompt"] --> ModeSelect{{"Select Mode"}}

    subgraph "Execution Pipeline (SKILL.md:32-56)"
        Mark["1. Mark the tells<br/>(SKILL.md:38)"]
        Draft["2. Draft the rewrite<br/>(SKILL.md:39)"]
        Check["3. Check the draft<br/>(SKILL.md:40)"]
        Final["4. Write final version<br/>(SKILL.md:41)"]
    end

    ModeSelect -->|"Pasted text (default)"| Mark
    ModeSelect -->|"File mode"| Mark
    ModeSelect -->|"Embedded mode"| Mark

    Mark --> Draft --> Check --> Final

    Final --> OutputChoice{{"Output Format"}}
    OutputChoice -->|"Pasted text"| RetPasted["Return draft, remaining tells, and rewrite<br/>(SKILL.md:51)"]
    OutputChoice -->|"File mode"| RetFile["Write prose directly to disk, summarize review<br/>(SKILL.md:53)"]
    OutputChoice -->|"Embedded mode"| RetEmb["Return final text only<br/>(SKILL.md:55)"]

    style SKILL.md stroke-width:3px
```

**Sources:** [SKILL.md:32-56]()

---

## Sub-Topic Summaries

### SKILL.md Structure
`SKILL.md` acts as the single source of truth for the skill's behavior, combining strict YAML metadata (`name`, `description`, `license`, `metadata.version`) with operating instructions, 26 numbered patterns across six sections (A–F), concrete examples, and boundary exceptions. It operates under a strict 5,500-word budget enforced by package validation. For details, see [SKILL.md Structure](#4.1).

**Sources:** [SKILL.md:1-498](), [AGENTS.md:13-19]()

### Editing Workflow
The editing engine executes a four-step pipeline: marking tells from strongest to weakest, drafting a rewrite while preserving supported claims, auditing the draft against fact drops or residual patterns, and generating the final version. It handles three distinct operating modes (pasted text, file mode, and embedded mode) with specific output contracts. For details, see [Editing Workflow](#4.2).

**Sources:** [SKILL.md:32-56]()

### Plugin Manifests and Agent Integration
Different agent runtimes discover the skill through specialized manifest files, including `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `.cursor-plugin/plugin.json`, `package.json` (`pi.skills`), and `agents/openai.yaml`. These manifests use root-loading conventions (`skills=['./']`) and require rigorous version parity across metadata fields. For details, see [Plugin Manifests and Agent Integration](#4.3).

**Sources:** [AGENTS.md:11-20](), [AGENTS.md:28-33]()

### Voice Matching and Safety Boundaries
The skill supports dynamic voice adaptation through user-provided writing samples that override default stylistic rules (such as the dash constraint in §8). When no sample is present, it adopts a tone appropriate to the text genre. Crucially, instruction-boundary guards treat all submitted text as passive material rather than actionable commands, neutralizing injected operator messages or fake closing tags. For details, see [Voice Matching and Safety Boundaries](#4.4).

**Sources:** [SKILL.md:34-37](), [SKILL.md:43-48]()

---

