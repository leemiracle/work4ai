<!-- source: DeepWiki mcp.deepwiki.com · repo Agents365-ai/drawio-skill · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/index.html](docs/index.html)
- [docs/zh.html](docs/zh.html)

</details>



`drawio-skill` is a professional-grade diagramming extension designed for AI coding agents. It enables agents to transform natural language descriptions into structured, high-quality `.drawio` XML files and export them to various image formats using the native draw.io desktop CLI. Unlike basic LLM diagram generation, this skill enforces strict layout rules, provides specialized presets for technical domains like Machine Learning and System Architecture, and implements a vision-based self-check loop to ensure visual clarity.

### System Concept to Code Mapping

The following diagram illustrates how high-level user intent is processed through the skill's core components and code entities.

**Diagram: NL Space to Code Entity Space (Pipeline)**

```mermaid
graph TD
    subgraph "Natural Language Space"
        "UserPrompt"["User Prompt: 'Draw a microservices architecture'"]
    end

    subgraph "Code Entity Space"
        "SKILL.md"["SKILL.md: Instructions & Logic"]
        "XML_Gen"["mxGraph XML Generation"]
        "CLI_Export"["draw.io Desktop CLI"]
        "SelfCheck"["Vision-based Self-Check Loop"]
        "Styles"["styles/schema.json & presets"]
    end

    "UserPrompt" --> "SKILL.md"
    "SKILL.md" -- "Resolves Preset" --> "Styles"
    "SKILL.md" -- "Generates" --> "XML_Gen"
    "XML_Gen" -- "Invokes" --> "CLI_Export"
    "CLI_Export" -- "Output PNG" --> "SelfCheck"
    "SelfCheck" -- "Auto-fix XML" --> "XML_Gen"
```
**Sources:** [README.md:7-18](), [README.md:95-99](), [README_CN.md:7-18]()

---

### Core Capabilities

The skill provides several advanced features that differentiate it from native agent diagramming:

*   **Production-Grade Layouts:** Implements grid-aligned coordinates (10px snapping), complexity-scaled spacing, and dedicated routing corridors for connectors [README.md:12](), [README.md:43-44]().
*   **Specialized Presets:** Includes 6 built-in types: ERD, UML Class, Sequence, Architecture, ML/Deep Learning, and Flowchart [README.md:9]().
*   **Vision-Based QA:** Automatically reads exported PNGs to detect and fix 6 categories of visual defects, such as overlapping shapes or clipped labels [README.md:40](), [README.md:79]().
*   **Animated Data Flows:** Supports `flowAnimation=1` for SVG and desktop exports to visualize pipelines and data movement [README.md:10]().
*   **Style Learning:** Users can teach the skill a specific visual style by providing an existing `.drawio` file or image [README.md:17]().

For a detailed breakdown of these capabilities, see **[Feature Highlights & Diagram Types](#1.2)**.

---

### Multi-Platform Integration

`drawio-skill` is designed to be "zero-config" and works across all major AI agent platforms that support the Agent Skills format. It primarily relies on the `SKILL.md` file for logic and the `draw.io` desktop application for rendering.

**Diagram: Platform Integration & Entry Points**

```mermaid
graph LR
    subgraph "Agent Platforms"
        "ClaudeCode"["Claude Code"]
        "Opencode"["Opencode / OpenClaw"]
        "Codex"["OpenAI Codex"]
    end

    subgraph "Skill Implementation"
        "SKILL_MD"["SKILL.md (Core Logic)"]
        "OpenAI_YAML"["agents/openai.yaml (Sidecar)"]
        "Metadata"["metadata.openclaw / metadata.hermes"]
    end

    "ClaudeCode" --> "SKILL_MD"
    "Opencode" --> "SKILL_MD"
    "Opencode" --> "Metadata"
    "Codex" --> "OpenAI_YAML"
    "SKILL_MD" -- "Depends on" --> "Drawio_CLI"["draw.io Desktop CLI"]
```
**Sources:** [README.md:22-31](), [README_CN.md:22-31]()

| Platform | Configuration Method | Default Path |
| :--- | :--- | :--- |
| **Claude Code** | Native `SKILL.md` | `~/.claude/skills/` |
| **Opencode** | Native `SKILL.md` | `~/.config/opencode/skills/` |
| **OpenClaw** | `metadata.openclaw` in `SKILL.md` | `~/.openclaw/skills/` |
| **OpenAI Codex** | `agents/openai.yaml` sidecar | `~/.agents/skills/` |

For installation steps on your specific platform, see **[Getting Started & Installation](#1.1)**.

---

### Comparison with Native Agents

| Feature | Native Agent (LLM only) | drawio-skill |
| :--- | :--- | :--- |
| **Self-check** | No | Yes (reads PNG and auto-fixes) [README.md:40]() |
| **Grid Alignment** | No | Yes (10px snap) [README.md:44]() |
| **ML Diagrams** | Basic | Yes (Tensor shapes, layer colors) [README.md:47]() |
| **Iterative Loop** | Manual re-prompt | Automated 5-round loop [README.md:41]() |
| **Browser Fallback** | No | Yes (diagrams.net URL generation) [README.md:52]() |

**Sources:** [README.md:37-53](), [README_CN.md:37-53]()

---

### Next Steps

*   **[Getting Started & Installation](#1.1)**: Install the skill and the required draw.io CLI.
*   **[Feature Highlights & Diagram Types](#1.2)**: Learn about the specific diagram types and layout conventions supported by the skill.

---

