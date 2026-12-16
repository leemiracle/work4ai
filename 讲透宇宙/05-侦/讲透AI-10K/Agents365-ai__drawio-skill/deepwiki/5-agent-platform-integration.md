<!-- source: DeepWiki mcp.deepwiki.com · repo Agents365-ai/drawio-skill · page 5 Agent Platform Integration · fetched 2026-11-19 -->

# Agent Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [agents/openai.yaml](agents/openai.yaml)

</details>



The `drawio-skill` is designed as a multi-platform utility that adheres to the [Agent Skills](https://agentskills.io) specification. It enables AI coding agents to generate, export, and refine professional diagrams using the `draw.io` ecosystem. By leveraging a single `SKILL.md` definition alongside platform-specific metadata, it maintains feature parity across six major agent environments [README.md:20-31]().

### Platform Interoperability Overview

The integration strategy distinguishes between "Native Skill" platforms (which parse `SKILL.md` directly) and "Codex-style" platforms (which require sidecar configuration). The skill supports proactive triggers and iterative feedback loops regardless of the host platform [README.md:37-53]().

#### System-to-Code Mapping: Integration Architecture

The following diagram illustrates how the `drawio-skill` codebase bridges the gap between different agent platform expectations and the underlying diagram generation logic.

**Agent Platform Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        Agent["AI Agent (Claude/Hermes/Claw)"]
    end

    subgraph "Integration Layer (Code Entity Space)"
        SKILL_MD["SKILL.md (Frontmatter)"]
        OPENAI_YAML["agents/openai.yaml"]
        
        subgraph "Platform Targets"
            CLAUDE["~/.claude/skills/"]
            OPENCODE["~/.config/opencode/skills/"]
            HERMES["~/.hermes/skills/"]
            CLAW["~/.openclaw/skills/"]
        end
    end

    subgraph "Core Logic"
        GEN_LOGIC["Diagram Generation Pipeline"]
    end

    User --> Agent
    Agent --> SKILL_MD
    Agent --> OPENAI_YAML
    
    SKILL_MD --> CLAUDE
    SKILL_MD --> OPENCODE
    SKILL_MD --> HERMES
    SKILL_MD --> CLAW
    
    OPENAI_YAML --> CODEX["OpenAI Codex"]
    
    CLAUDE --> GEN_LOGIC
    OPENCODE --> GEN_LOGIC
    HERMES --> GEN_LOGIC
    CLAW --> GEN_LOGIC
    CODEX --> GEN_LOGIC
```
Sources: [README.md:20-31](), [agents/openai.yaml:1-20]()

---

### Supported Platforms

The skill is compatible with the following environments, each utilizing specific installation paths and metadata namespaces defined within the repository.

| Platform | Integration Method | Configuration File |
| :--- | :--- | :--- |
| **Claude Code** | Native SKILL.md | `SKILL.md` [README.md:26]() |
| **Opencode** | Native SKILL.md | `SKILL.md` [README.md:27]() |
| **OpenClaw / ClawHub** | Metadata Namespace | `SKILL.md` (frontmatter) [README.md:28]() |
| **Hermes Agent** | Metadata Namespace | `SKILL.md` (frontmatter) [README.md:29]() |
| **OpenAI Codex** | Sidecar Configuration | `agents/openai.yaml` [README.md:30]() |

#### 1. Claude Code, Opencode & OpenClaw
These platforms primarily rely on the `SKILL.md` file. The integration includes specialized frontmatter for dependency gating (using `anyBins` to check for `drawio`) and installation hooks. Opencode specifically provides cross-compatibility by reading from Claude Code's default skill directories [README_CN.md:162]().

For detailed installation paths and metadata field definitions (such as `metadata.openclaw` and `metadata.hermes`), see **[Claude Code, Opencode & OpenClaw Integration](#5.1)**.

#### 2. OpenAI Codex & Sidecar Config
OpenAI Codex uses a dedicated sidecar file, `agents/openai.yaml`, to define the tool's interface. This file specifies the `display_name`, `brand_color` (#F08705), and `policy` for implicit invocation [agents/openai.yaml:1-7](). Unlike the markdown-based platforms, this configuration explicitly lists capabilities like "Self-check exported images" and "Browser fallback" to inform the model's tool-use behavior [agents/openai.yaml:13-15]().

For details on the sidecar schema and capability mapping, see **[OpenAI Codex & agents/openai.yaml](#5.2)**.

---

### Cross-Platform Capability Mapping

The following diagram maps high-level platform features to the specific files and configuration blocks that enable them within the `drawio-skill` repository.

**Capability-to-Entity Mapping**
```mermaid
graph LR
    subgraph "Capabilities"
        AUTO_FIX["Self-Check & Auto-Fix"]
        PROACTIVE["Proactive Triggers"]
        EXPORT["CLI Export (PNG/SVG)"]
        FALLBACK["Browser Fallback"]
    end

    subgraph "Code Entities"
        SMD_FM["SKILL.md Frontmatter"]
        SMD_INST["SKILL.md Instructions"]
        OY_CAP["agents/openai.yaml:capabilities"]
        OY_POL["agents/openai.yaml:policy"]
    end

    AUTO_FIX --- SMD_INST
    AUTO_FIX --- OY_CAP
    
    PROACTIVE --- OY_POL
    PROACTIVE --- SMD_FM
    
    EXPORT --- SMD_INST
    EXPORT --- OY_CAP
    
    FALLBACK --- SMD_INST
    FALLBACK --- OY_CAP
```
Sources: [README.md:40-52](), [agents/openai.yaml:6-16]()

### Installation Summary
Installation typically involves cloning the repository into a platform-specific hidden directory (e.g., `~/.claude/skills/` or `~/.hermes/skills/design/`) [README_CN.md:220-226](). The skill then becomes available to the agent, providing it with the `drawio` toolset.

Sources: [README.md:20-31](), [README_CN.md:140-228](), [agents/openai.yaml:1-20]()

---

