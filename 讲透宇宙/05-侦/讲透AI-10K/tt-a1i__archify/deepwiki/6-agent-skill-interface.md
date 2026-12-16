<!-- source: DeepWiki mcp.deepwiki.com · repo tt-a1i/archify · page 6 Agent Skill Interface · fetched 2026-11-19 -->

# Agent Skill Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_ZH.md](README_ZH.md)
- [ROADMAP.md](ROADMAP.md)
- [archify.zip](archify.zip)
- [archify/SKILL.md](archify/SKILL.md)

</details>



The Agent Skill Interface specifies how Archify is used as a skill by Large Language Models (LLMs) or automated agents to generate interactive diagrams. This interface bridges human intent expressed in natural language or Mermaid syntax and Archify’s typed JSON Intermediate Representation (IR) for rendering validated, theme-aware, richly interactive visuals. It governs the prompt contract (via `SKILL.md`), diagram type selection, input dialects, core authoring principles including the **Cardinal Rule** for CSS semantics, and the self-review validation checklist.

This page is a parent overview linking down to detailed child pages covering diagram type guidance, validator hints, integration with orchestration harnesses, and community ecosystem plugins.

---

## The SKILL.md Contract

The operation of Archify as an LLM skill is centered in the [`archify/SKILL.md`](archify/SKILL.md) file. This document acts as the authoritative agent prompt contract, describing:

- How agents interpret user requests and select diagram types.
- The fast authoring path for high-quality candidate JSON generation.
- The CLI evaluation pipeline: validation, delivery with quality profiles, evidence inclusion, and the repair flow.
- Update awareness semantics for safe maintenance.

Agents are directed to produce fully formed JSON candidates *before* textual exposition or coordinate planning, adhering strictly to schema constraints and authoring defaults. The contract explicitly supports 10 diagram types covering architecture, workflows, sequences, data-flows, lifecycles, ERDs, class diagrams, trees, timelines, and waterfalls—all with typed JSON IR, interactive SVG, dark/light themes, optional motion, and export capabilities.

The local working directory layout maintains each candidate in its own timestamped `.archify/<type>-<slug>-<YYYYMMDD-HHMMSS>/` folder, enabling history preservation and incremental repair runs.

**Fast authoring path summary:**

1. Identify requested diagram type from natural language or Mermaid syntax.
2. Reference exact schema and example for that diagram mode.
3. Author complete JSON candidate early and directly.
4. Run `finalize` CLI commands with `--quality showcase` to validate and produce deliverables.
5. If validation errors occur, engage in repair guided by structured diagnostic receipts.

Detailed authoring rules for complex types like ERD emphasize a schema-first, domain-classified layout with strict grid coordinates and full key annotations.

Sources: [`archify/SKILL.md:10-46,18-46,28-45`]()  

---

## Diagram Type Selection

Archify supports these 10 diagram types, each optimized for distinct visual semantics and validated coordinate rules:

| Request Phrase / Mermaid Type  | Archify Mode   | Description                                |
|-------------------------------|----------------|--------------------------------------------|
| "System architecture", "Cloud" / `flowchart`      | `architecture` | Structural components, deplyoment, boundaries  |
| "Approval flow", "Runbook" / `graph`              | `workflow`     | Stepwise process with lanes and phases         |
| "Call chain", "Interaction" / `sequenceDiagram`  | `sequence`     | Participant lifelines and message exchanges     |
| "Data pipeline", "ETL", "Lineage"                 | `dataflow`     | Data movement through stages and transformations |
| "State machine", "Status" / `stateDiagram`        | `lifecycle`    | Object states, transitions, and terminal states  |
| "Database schema", "ERD"                           | `erd`          | Entities, attributes, and relationships          |
| "Class diagram", "Interface"                       | `class`        | Classes, interfaces, inheritance, implementations |
| "Module hierarchy", "Tree"                         | `tree`         | Hierarchical dependency or containment structures |
| "Event timeline"                                   | `timeline`     | Events sequenced on a temporal axis              |
| "Request waterfall", "Latency spans"              | `waterfall`    | Temporal spans showing request timing and latency |

Agents map natural language triggers or Mermaid diagram types precisely to these modes to ensure semantic correctness and optimal layout outcomes.

**Trigger to mode mapping diagram:**

```mermaid
graph TD
  NL1["'System Architecture' or flowchart"] --> Arch["architecture"]
  NL2["'Approval Flow' or graph"] --> WF["workflow"]
  NL3["'Call Chain' or sequenceDiagram"] --> SEQ["sequence"]
  NL4["'Data Pipeline' or ETL"] --> DF["dataflow"]
  NL5["'State Machine' or stateDiagram"] --> LC["lifecycle"]
  NL6["'ERD', 'Database schema'"] --> ERD["erd"]
  NL7["'Class diagram', 'Interface'"] --> CL["class"]
  NL8["'Hierarchy' or 'Tree'"] --> TR["tree"]
  NL9["'Event Timeline'"] --> TL["timeline"]
  NL10["'Request Waterfall' or Latency spans"] --> WFALL["waterfall"]
```

For comprehensive decision criteria, examples, and a use-case mapping table from `SKILL.md`, see the child page [Diagram Type Selection Guide](#6.1).

Sources: [`archify/SKILL.md:28-37,57-74`]()  

---

## Input Dialects

Archify accepts two main input dialects from agents:

### Natural Language to Typed JSON IR

Agents convert ambiguous, freeform user descriptions into structured, typed JSON representations that explicitly encode node identities, spatial coordinates, labels, and relationship properties. This conversion embodies Archify’s key philosophy of **spatial narrative**—the agent is responsible for selecting a primary left-to-right main path with concise branching, leaving room for labeled relationships and clear reader cognition.

### Mermaid to Archify Semantic IR

When provided Mermaid diagrams, agents extract only the connectivity and state-machine or flow semantics, ignoring Mermaid-specific styling or automatic layout. The focus is on mapping Mermaid topology to Archify’s clean semantic diagram types, such as `architecture`, `workflow`, or `sequence`, followed by agent-driven placement and route definition.

Sources: [`archify/SKILL.md:67-74,77`]()  

---

## The Cardinal Rule: Semantic CSS Classes ≠ Hardcoded Colors

To maintain seamless support for:

- The built-in light/dark theme toggle.
- Export to SVG/PNG/WebM with theme-switch persistence.
- Reader-side interactivity and CSS variable theming.

Agents **must not hardcode explicit color values** (e.g., `fill="#ff0000"` or inline `style="color:red"`). Instead, they **must use the semantic CSS classes** provided by Archify's design system to express component roles, e.g.:

| Natural Language Concept        | Archify CSS Class         |
|--------------------------------|--------------------------|
| Database or Storage             | `.c-database`             |
| Web Application Firewall (WAF) | `.c-security`             |
| Frontend UI (React, Mobile App)| `.c-frontend`             |
| Message Bus (Kafka, PubSub)     | `.c-messagebus`           |

**Agent Semantic Mapping Diagram:**

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_DB["'Database' / 'Storage'"]
        NL_SEC["'WAF' / 'Firewall'"]
        NL_FE["'React' / 'Mobile App'"]
        NL_MSG["'Kafka' / 'PubSub'"]
    end

    subgraph "Code Entity Space (CSS Classes)"
        C_DB[".c-database"]
        C_SEC[".c-security"]
        C_FE[".c-frontend"]
        C_MSG[".c-messagebus"]
    end

    NL_DB --> C_DB
    NL_SEC --> C_SEC
    NL_FE --> C_FE
    NL_MSG --> C_MSG
```

This approach ensures visual consistency across themes and allows the viewer to override coloring dynamically as set in the CSS variables.

Sources: [`archify/SKILL.md:78`]()  

---

## Validation and Self-Review Checklist

Archify’s CLI emits structured **Actionable Validator Hints** whenever validation or layout rules are violated. These diagnostics include fully annotated JSON paths, severity levels, exact failure reasons, and structured repair suggestions to guide automated or manual fixes.

The typical agent self-review pipeline is:

```mermaid
flowchart LR
    AgentWritesJSON["Agent produces JSON candidate"] --> Validate["bin/archify.mjs validate --json"]
    Validate -- "Success" --> Deliver["bin/archify.mjs deliver --json"]
    Validate -- "Failure diagnostic + supportedFixes" --> Repair["Agent applies structured RepairReceipt"]
    Repair --> AgentWritesJSON
    Deliver --> Artifact["HTML + SVG artifact production"]
```

Agents must ensure these invariants before delivering final diagrams:

- **One clear main path:** Side branches must connect to the nearest main path node to preserve clarity.
- **No literal colors:** Use semantic CSS classes instead of hardcoded colors to maintain theme coherence.
- **Update awareness:** Agents should check for new Archify versions (`scripts/check-update.mjs`) but never replace user tasks with update flows.

Self-repair rounds proceed until all validation gates pass and a `showcase`-quality artifact safely delivers.

For in-depth explanation of validation messages, repair receipts, and CLI gating, see the child page [Actionable Validator Hints](#6.2).

Sources: [`archify/SKILL.md:24-41,39-46`]()  

---

## Related Sub-pages

- [Diagram Type Selection Guide](#6.1) — Detailed guidance and recipes for selecting among types including architecture, workflow, sequence, dataflow, lifecycle, ERD, class, tree, timeline, and waterfall diagrams with exemplars and use-case mappings.

- [Actionable Validator Hints](#6.2) — Comprehensive overview of Archify’s LLM-oriented structured error reporting, one-pass repair receipts, JSON path annotations, and support for automated fixes.

- [DeepSeek Harness Integration](#6.3) — Documentation of the @tt-a1i/archify-dsh integration, including plugin architecture, acceptance tests, Skill-only bundles, release-source staging, and resolve-cli workflows for orchestrated deployments.

- [Hermes Agent and Community Packages](#6.4) — Details on the Python Hermes agent plugin contract, community-managed package registries with schema.json and archify-dsh.json, and the validation tooling for community-contributed packages.

---

This overview bridges from natural language user queries through agent-codified JSON IR to artifact finalization, illustrating how the Archify Skill operates as a powerful diagram authoring interface for LLM-powered orchestration.

# End of Section 6: Agent Skill Interface

---

### Sources:

- `archify/SKILL.md:1-46,28-45,57-78`  
- `README.md:59-78`  
- `README_EN.md:59-78`  
- `CHANGELOG.md:5-46`

---

